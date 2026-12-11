/**
 * Provenance.tsx - the provenance and verification page.
 *
 * The repository ships a manifest of SHA-256 digests. This page does not trust
 * the numbers printed in the documentation: it recomputes the digest of every
 * file the laboratory actually serves and resolves every claim of the claims
 * registry against the pinned protocol, right here in the browser.
 */

import { useEffect, useMemo, useState } from 'react';
import { Card, Chip, GateChip, Segmented, Stat } from '../ui/controls';
import { useI18n } from '../i18n';
import { PROTOCOL_RAW, STUDIES } from '../data/studies';
import { sha256Bytes, sha256Text } from '../core/sha256';
import { fmtNum } from '../core/format';

const theoryEn = import.meta.glob('../content/theory/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
const theoryRu = import.meta.glob('../content/theory/ru/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
const docsEn = import.meta.glob('../content/docs/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
import claimsRaw from '../content/docs/CLAIMS.json?raw';

interface Claim {
  id: string;
  doc: string;
  label: string;
  protocol: string;
  pointer: string;
  expected: number;
  tol: number;
}

const CLAIMS = (JSON.parse(claimsRaw) as { claims: Claim[] }).claims;

function base(): string {
  const b = import.meta.env.BASE_URL;
  return b.endsWith('/') ? b : b + '/';
}

function fileOf(path: string): string {
  const parts = path.split('/');
  return parts[parts.length - 1];
}

/** Raw text of the files that are bundled into the laboratory. */
function bundledText(): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [key, value] of Object.entries(PROTOCOL_RAW)) out['data/' + key + '.json'] = value;
  for (const [key, value] of Object.entries(theoryEn)) out['theory/' + fileOf(key)] = value;
  for (const [key, value] of Object.entries(theoryRu)) out['theory/ru/' + fileOf(key)] = value;
  for (const [key, value] of Object.entries(docsEn)) out['docs/' + fileOf(key)] = value;
  out['docs/CLAIMS.json'] = claimsRaw;
  return out;
}

function resolvePointer(obj: unknown, pointer: string): unknown {
  let cur: unknown = obj;
  for (const key of pointer.split('.')) {
    if (cur === null || cur === undefined) return undefined;
    if (Array.isArray(cur)) {
      const idx = Number(key);
      if (!Number.isInteger(idx)) return undefined;
      cur = cur[idx];
      continue;
    }
    if (typeof cur === 'object' && key in (cur as Record<string, unknown>)) {
      cur = (cur as Record<string, unknown>)[key];
      continue;
    }
    return undefined;
  }
  return cur;
}

type FileState = 'pending' | 'verified' | 'mismatch' | 'absent';

interface FileRow {
  path: string;
  expected: string;
  computed: string | null;
  state: FileState;
  bytes: number;
}

interface ClaimRow {
  claim: Claim;
  actual: number | null;
  deviation: number | null;
  pass: boolean;
}

export function Provenance() {
  const { t, lang } = useI18n();
  const [files, setFiles] = useState<FileRow[]>([]);
  const [manifestCount, setManifestCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [claimFilter, setClaimFilter] = useState('all');

  useEffect(() => {
    let alive = true;
    (async () => {
      const text = await fetch(base() + 'MANIFEST.sha256').then((r) => r.text());
      const entries: { hash: string; path: string }[] = [];
      for (const line of text.split('\n')) {
        const trimmed = line.trim();
        if (!trimmed) continue;
        const parts = trimmed.split('  ');
        if (parts.length < 2) continue;
        entries.push({ hash: parts[0], path: parts.slice(1).join('  ').trim() });
      }
      const bundled = bundledText();
      const rows: FileRow[] = entries.map((entry) => ({
        path: entry.path,
        expected: entry.hash,
        computed: null,
        state: bundled[entry.path] !== undefined || entry.path.startsWith('assets/') ? 'pending' : 'absent',
        bytes: 0,
      }));
      if (!alive) return;
      setFiles(rows);
      setManifestCount(entries.length);

      const digests = await Promise.all(
        entries.map(async (entry, index) => {
          if (bundled[entry.path] !== undefined) {
            const raw = bundled[entry.path];
            return { index, computed: sha256Text(raw), bytes: new TextEncoder().encode(raw).length };
          }
          if (entry.path.startsWith('assets/')) {
            const url = base() + 'figures/' + entry.path.slice('assets/'.length);
            try {
              const buffer = await fetch(url).then((r) => (r.ok ? r.arrayBuffer() : null));
              if (buffer) return { index, computed: sha256Bytes(new Uint8Array(buffer)), bytes: buffer.byteLength };
            } catch {
              return { index, computed: null, bytes: 0 };
            }
          }
          return { index, computed: null, bytes: 0 };
        }),
      );
      if (!alive) return;
      setFiles((prev) =>
        prev.map((row, index) => {
          const found = digests.find((d) => d.index === index);
          if (!found || found.computed === null) return { ...row, state: row.state === 'pending' ? 'absent' : row.state };
          return {
            ...row,
            computed: found.computed,
            bytes: found.bytes,
            state: found.computed === row.expected ? 'verified' : 'mismatch',
          };
        }),
      );
      setLoading(false);
    })().catch(() => {
      if (alive) setLoading(false);
    });
    return () => {
      alive = false;
    };
  }, []);

  const claimRows = useMemo<ClaimRow[]>(() => {
    const protocols = new Map<string, Record<string, unknown>>();
    for (const study of STUDIES) protocols.set(study.file.replace('.json', ''), study.data);
    return CLAIMS.map((claim) => {
      const data = protocols.get(claim.protocol);
      let actual: number | null = null;
      if (data) {
        const value = resolvePointer(data, claim.pointer);
        if (typeof value === 'number') actual = value;
        else if (Array.isArray(value) && typeof value[0] === 'number') actual = value[0] as number;
      }
      const deviation =
        actual === null
          ? null
          : claim.expected === 0
            ? Math.abs(actual)
            : Math.abs(actual - claim.expected) / Math.abs(claim.expected);
      const pass = deviation !== null && deviation <= claim.tol;
      return { claim, actual, deviation, pass };
    });
  }, []);

  const verified = files.filter((f) => f.state === 'verified').length;
  const mismatch = files.filter((f) => f.state === 'mismatch').length;
  const absent = files.filter((f) => f.state === 'absent').length;
  const pending = files.filter((f) => f.state === 'pending').length;
  const claimsPassed = claimRows.filter((c) => c.pass).length;

  const visibleFiles = files.filter((f) => {
    if (filter === 'all') return true;
    if (filter === 'served') return f.state !== 'absent';
    return f.state === filter;
  });

  const visibleClaims = claimRows.filter((c) => {
    if (claimFilter === 'all') return true;
    if (claimFilter === 'failed') return !c.pass;
    return c.claim.protocol === claimFilter;
  });

  const protocols = useMemo(() => {
    const set = new Set<string>();
    for (const c of claimRows) set.add(c.claim.protocol);
    return Array.from(set).sort();
  }, [claimRows]);

  return (
    <>
      <div className='page-head'>
        <div className='eyebrow'>research_col_smar / research_b_bridge</div>
        <h1>{t('prov.title')}</h1>
        <p>{t('prov.sub')}</p>
      </div>

      <div className='grid g5' style={{ marginBottom: 'var(--sp-4)' }}>
        <Stat label={t('prov.manifest')} value={manifestCount} note='MANIFEST.sha256' />
        <Stat label={t('prov.verified')} value={verified} tone='good' note='sha-256 matched' />
        <Stat label={t('prov.mismatch')} value={mismatch} tone={mismatch ? 'bad' : 'accent'} note='digest differs' />
        <Stat label={t('prov.absent')} value={absent} tone='warm' note='not served by the app' />
        <Stat
          label={t('prov.claims')}
          value={claimsPassed + ' / ' + claimRows.length}
          tone={claimsPassed === claimRows.length ? 'good' : 'bad'}
          note='registry within tolerance'
        />
      </div>

      <div className='grid g2'>
        <Card
          title={t('prov.manifest')}
          sub='The browser hashes every served file and compares it with the pinned digest of the repository manifest.'
        >
          <div className='row wrap' style={{ marginBottom: 10 }}>
            <Segmented
              value={filter}
              onChange={setFilter}
              options={[
                { value: 'all', label: t('gal.all') },
                { value: 'served', label: t('prov.files') },
                { value: 'verified', label: t('prov.verified') },
                { value: 'mismatch', label: t('prov.mismatch') },
                { value: 'absent', label: t('prov.absent') },
              ]}
            />
            <span className='tiny muted'>
              {visibleFiles.length}
              {pending ? ' · ' + pending + ' ' + t('prov.pending') : ''}
            </span>
          </div>
          {loading && !manifestCount ? (
            <div className='muted small'>{t('common.loading')}</div>
          ) : (
            <div className='scroll-x' style={{ maxHeight: 430, overflowY: 'auto' }}>
              <table className='data'>
                <thead>
                  <tr>
                    <th>{t('prov.files')}</th>
                    <th>pinned</th>
                    <th>recomputed</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {visibleFiles.map((f) => (
                    <tr key={f.path}>
                      <td
                        className='mono'
                        style={{
                          fontSize: 11,
                          maxWidth: 210,
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                        }}
                        title={f.path}
                      >
                        {f.path}
                      </td>
                      <td className='mono tiny nowrap'>{f.expected.slice(0, 12)}</td>
                      <td className='mono tiny nowrap'>{f.computed ? f.computed.slice(0, 12) : '-'}</td>
                      <td className='right'>
                        {f.state === 'verified' ? (
                          <Chip tone='good'>{t('prov.verified')}</Chip>
                        ) : f.state === 'mismatch' ? (
                          <Chip tone='bad'>{t('prov.mismatch')}</Chip>
                        ) : f.state === 'pending' ? (
                          <Chip tone='accent'>{t('prov.pending')}</Chip>
                        ) : (
                          <Chip tone='warn'>{t('prov.absent')}</Chip>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <p className='tiny muted' style={{ marginTop: 12, marginBottom: 0 }}>
            {lang === 'ru'
              ? 'Файлы data/, theory/, docs/ встроены в сборку и хешируются из памяти; фигуры assets/ загружаются по сети и хешируются по их байтам. Каталоги code/, engine/ и push_packages/ приложение не обслуживает.'
              : 'The files of data/, theory/ and docs/ are bundled into the build and hashed from memory; the figures of assets/ are fetched over the network and hashed from their bytes. The code/, engine/ and push_packages/ trees are not served by the application.'}
          </p>
        </Card>

        <Card
          title={t('prov.claims')}
          sub='Every printed number of the module is resolved inside its protocol and compared with the documented value.'
        >
          <div className='row wrap' style={{ marginBottom: 10 }}>
            <select className='select' value={claimFilter} onChange={(e) => setClaimFilter(e.target.value)}>
              <option value='all'>{t('prov.allProtocols')}</option>
              <option value='failed'>{t('prov.failedOnly')}</option>
              {protocols.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
            <span className='tiny muted'>
              {visibleClaims.length} / {claimRows.length}
            </span>
          </div>
          <div className='scroll-x' style={{ maxHeight: 430, overflowY: 'auto' }}>
            <table className='data'>
              <thead>
                <tr>
                  <th>{t('prov.claim')}</th>
                  <th>{t('common.value')}</th>
                  <th>{t('prov.tolerance')}</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {visibleClaims.map((row) => (
                  <tr key={row.claim.id}>
                    <td>
                      <div className='small'>{row.claim.label}</div>
                      <div className='mono tiny muted'>{row.claim.id}</div>
                    </td>
                    <td className='mono tiny nowrap'>
                      {row.actual === null ? '-' : fmtNum(row.actual, 6)}
                      <div className='muted'>doc: {fmtNum(row.claim.expected, 6)}</div>
                    </td>
                    <td className='mono tiny nowrap'>
                      {row.deviation === null ? '-' : fmtNum(row.deviation, 6)}
                      <div className='muted'>tol {fmtNum(row.claim.tol, 4)}</div>
                    </td>
                    <td className='right'>
                      <GateChip pass={row.pass} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>
    </>
  );
}
