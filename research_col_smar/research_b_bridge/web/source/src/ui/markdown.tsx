/**
 * markdown.tsx - a small renderer for the documents of the module.
 *
 * The theory notes are ordinary markdown with a little bit of mathematics;
 * this renderer covers headings, lists, tables, code blocks, quotes and inline
 * math (KaTeX), which is everything the documents of the repository use.
 */

import { useMemo } from 'react';
import katex from 'katex';

function inline(text: string): string[] {
  const out: string[] = [];
  let i = 0;
  let buffer = '';
  const flush = () => {
    if (buffer) {
      out.push(buffer);
      buffer = '';
    }
  };
  while (i < text.length) {
    const ch = text[i];
    if (ch === '$') {
      const end = text.indexOf('$', i + 1);
      if (end > i) {
        flush();
        const tex = text.slice(i + 1, end);
        try {
          out.push(katex.renderToString(tex, { throwOnError: false, displayMode: false }));
        } catch {
          out.push(tex);
        }
        i = end + 1;
        continue;
      }
    }
    if (ch === '`') {
      const end = text.indexOf('`', i + 1);
      if (end > i) {
        flush();
        out.push('<code>' + text.slice(i + 1, end) + '</code>');
        i = end + 1;
        continue;
      }
    }
    if (ch === '*' && text[i + 1] === '*') {
      const end = text.indexOf('**', i + 2);
      if (end > i) {
        flush();
        out.push('<strong>' + text.slice(i + 2, end) + '</strong>');
        i = end + 2;
        continue;
      }
    }
    if (ch === '[' ) {
      const m = /^\[([^\]]*)\]\(([^)]*)\)/.exec(text.slice(i));
      if (m) {
        flush();
        out.push('<a href="' + m[2] + '" target="_blank" rel="noreferrer">' + m[1] + '</a>');
        i += m[0].length;
        continue;
      }
    }
    buffer += ch;
    i++;
  }
  flush();
  return out;
}

function renderInline(text: string, key: string): JSX.Element {
  const parts = inline(text);
  return (
    <span key={key} dangerouslySetInnerHTML={{ __html: parts.join('') }} />
  );
}

export function Markdown({ source }: { source: string }) {
  const blocks = useMemo(() => {
    const lines = source.split('\n');
    const out: { kind: string; content: string[]; level?: number }[] = [];
    let i = 0;
    while (i < lines.length) {
      const line = lines[i];
      if (line.startsWith('```')) {
        const lang = line.slice(3).trim();
        const buf: string[] = [];
        i++;
        while (i < lines.length && !lines[i].startsWith('```')) {
          buf.push(lines[i]);
          i++;
        }
        i++;
        out.push({ kind: 'code', content: buf, level: lang ? 1 : 0 });
        continue;
      }
      if (/^\|/.test(line) && i + 1 < lines.length && /^\|[-: |]+\|$/.test(lines[i + 1])) {
        const header = line.split('|').slice(1, -1).map((c) => c.trim());
        i += 2;
        const rows: string[] = [];
        while (i < lines.length && /^\|/.test(lines[i])) {
          rows.push(lines[i]);
          i++;
        }
        out.push({ kind: 'table', content: [header.join('\u0001'), ...rows] });
        continue;
      }
      if (/^#{1,6} /.test(line)) {
        const level = line.match(/^#+/)![0].length;
        out.push({ kind: 'h', content: [line.slice(level + 1).trim()], level });
        i++;
        continue;
      }
      if (/^[-*] /.test(line)) {
        const buf: string[] = [];
        while (i < lines.length && /^[-*] /.test(lines[i])) {
          buf.push(lines[i].replace(/^[-*] /, ''));
          i++;
        }
        out.push({ kind: 'ul', content: buf });
        continue;
      }
      if (/^\d+\. /.test(line)) {
        const buf: string[] = [];
        while (i < lines.length && /^\d+\. /.test(lines[i])) {
          buf.push(lines[i].replace(/^\d+\. /, ''));
          i++;
        }
        out.push({ kind: 'ol', content: buf });
        continue;
      }
      if (line.startsWith('> ')) {
        const buf: string[] = [];
        while (i < lines.length && lines[i].startsWith('> ')) {
          buf.push(lines[i].slice(2));
          i++;
        }
        out.push({ kind: 'quote', content: buf });
        continue;
      }
      if (line.trim() === '---' || line.trim() === '***') {
        out.push({ kind: 'hr', content: [] });
        i++;
        continue;
      }
      if (line.trim() === '') {
        i++;
        continue;
      }
      const buf: string[] = [];
      while (
        i < lines.length &&
        lines[i].trim() !== '' &&
        !/^#{1,6} /.test(lines[i]) &&
        !lines[i].startsWith('```') &&
        !/^[-*] /.test(lines[i]) &&
        !/^\d+\. /.test(lines[i]) &&
        !lines[i].startsWith('> ') &&
        !/^\|/.test(lines[i])
      ) {
        buf.push(lines[i]);
        i++;
      }
      out.push({ kind: 'p', content: buf });
    }
    return out;
  }, [source]);

  return (
    <div className='prose'>
      {blocks.map((b, bi) => {
        const key = 'b' + bi;
        if (b.kind === 'h') {
          const Tag = ('h' + Math.min(b.level ?? 2, 4)) as 'h1' | 'h2' | 'h3' | 'h4';
          return <Tag key={key}>{renderInline(b.content[0], key + 'i')}</Tag>;
        }
        if (b.kind === 'p') {
          return <p key={key}>{renderInline(b.content.join(' '), key + 'i')}</p>;
        }
        if (b.kind === 'ul') {
          return (
            <ul key={key}>
              {b.content.map((c, ci) => (
                <li key={ci}>{renderInline(c, key + ci)}</li>
              ))}
            </ul>
          );
        }
        if (b.kind === 'ol') {
          return (
            <ol key={key}>
              {b.content.map((c, ci) => (
                <li key={ci}>{renderInline(c, key + ci)}</li>
              ))}
            </ol>
          );
        }
        if (b.kind === 'code') {
          return (
            <pre key={key}>
              <code>{b.content.join('\n')}</code>
            </pre>
          );
        }
        if (b.kind === 'quote') {
          return (
            <blockquote key={key}>
              {b.content.map((c, ci) => (
                <p key={ci} style={{ marginBottom: ci === b.content.length - 1 ? 0 : 8 }}>
                  {renderInline(c, key + ci)}
                </p>
              ))}
            </blockquote>
          );
        }
        if (b.kind === 'table') {
          const header = b.content[0].split('\u0001');
          const rows = b.content.slice(1).map((r) => r.split('|').slice(1, -1).map((c) => c.trim()));
          return (
            <table key={key}>
              <thead>
                <tr>
                  {header.map((h, hi) => (
                    <th key={hi}>{renderInline(h, key + 'h' + hi)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((r, ri) => (
                  <tr key={ri}>
                    {r.map((c, ci) => (
                      <td key={ci}>{renderInline(c, key + ri + ci)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          );
        }
        return <hr key={key} />;
      })}
    </div>
  );
}
