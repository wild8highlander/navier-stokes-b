/**
 * controls.tsx - the instrument controls of the laboratory.
 *
 * Sliders, switches and segmented pickers are the primary interface of the
 * explorers: they are designed to be dragged with the mouse, to read out
 * their value in monospace, and to stay legible at a glance.
 */

import type { ReactNode } from 'react';

export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  unit,
  format,
  onChange,
  log,
  hint,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  unit?: string;
  format?: (v: number) => string;
  onChange: (v: number) => void;
  log?: boolean;
  hint?: string;
}) {
  const toSlider = (v: number) => (log ? Math.log10(v) : v);
  const fromSlider = (v: number) => (log ? 10 ** v : v);
  const sv = toSlider(value);
  const pct = ((sv - toSlider(min)) / (toSlider(max) - toSlider(min))) * 100;
  return (
    <div className='slider-row'>
      <div className='slider-head'>
        <span>{label}</span>
        <span className='val'>
          {format ? format(value) : value.toFixed(3)}
          {unit ? <span className='muted'> {unit}</span> : null}
        </span>
      </div>
      <input
        className='slider'
        type='range'
        min={toSlider(min)}
        max={toSlider(max)}
        step={step}
        value={sv}
        style={{ ['--fill' as string]: pct + '%' }}
        onChange={(e) => onChange(fromSlider(Number(e.target.value)))}
      />
      {hint ? <div className='tiny muted'>{hint}</div> : null}
    </div>
  );
}

export function Segmented({
  options,
  value,
  onChange,
}: {
  options: { value: string; label: string }[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className='seg'>
      {options.map((o) => (
        <button
          key={o.value}
          className={o.value === value ? 'on' : ''}
          onClick={() => onChange(o.value)}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

export function Switch({
  checked,
  onChange,
  label,
}: {
  checked: boolean;
  onChange: (v: boolean) => void;
  label?: string;
}) {
  return (
    <button className='row' onClick={() => onChange(!checked)} style={{ gap: 9 }}>
      <span className={'switch' + (checked ? ' on' : '')} />
      {label ? <span className='small dim'>{label}</span> : null}
    </button>
  );
}

export function Stat({
  label,
  value,
  unit,
  note,
  tone = 'accent',
}: {
  label: string;
  value: ReactNode;
  unit?: string;
  note?: ReactNode;
  tone?: 'accent' | 'warm' | 'good' | 'bad';
}) {
  return (
    <div className={'stat ' + tone}>
      <span className='stat-label'>{label}</span>
      <span className='stat-value'>
        {value}
        {unit ? <span className='stat-unit'>{unit}</span> : null}
      </span>
      {note ? <div className='stat-note'>{note}</div> : null}
    </div>
  );
}

export function Panel({
  title,
  right,
  children,
  tight,
}: {
  title: string;
  right?: ReactNode;
  children: ReactNode;
  tight?: boolean;
}) {
  return (
    <div className='panel'>
      <div className='panel-head'>
        <span>{title}</span>
        <span className='spacer' />
        {right}
      </div>
      <div className={'panel-body' + (tight ? ' tight' : '')}>{children}</div>
    </div>
  );
}

export function Card({
  title,
  sub,
  right,
  children,
  className,
}: {
  title?: string;
  sub?: string;
  right?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={'card' + (className ? ' ' + className : '')}>
      {title ? (
        <div className='card-head'>
          <h3>{title}</h3>
          <span className='spacer' />
          {right}
        </div>
      ) : null}
      <div className='card-pad'>
        {sub ? <p className='card-sub'>{sub}</p> : null}
        {children}
      </div>
    </div>
  );
}

export function Chip({
  children,
  tone = 'default',
  title,
}: {
  children: ReactNode;
  tone?: 'default' | 'good' | 'bad' | 'warn' | 'accent' | 'warm';
  title?: string;
}) {
  return (
    <span className={'chip ' + (tone === 'default' ? '' : tone)} title={title}>
      {children}
    </span>
  );
}

export function GateChip({ pass }: { pass: boolean }) {
  return (
    <Chip tone={pass ? 'good' : 'bad'}>
      <i className='dot' />
      {pass ? 'PASS' : 'FAIL'}
    </Chip>
  );
}
