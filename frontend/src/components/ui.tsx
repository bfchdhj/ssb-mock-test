import { IconAlert } from './icons'

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-3 py-10 px-6" role="status" style={{ color: '#4d5078' }}>
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-brand-200 border-t-brand-600" />
      <span className="text-base font-medium">{label ?? 'Loading…'}</span>
    </div>
  )
}

export function ErrorBox({ message }: { message: string }) {
  return (
    <div role="alert" className="flex items-start gap-3 px-4 py-3 text-sm" style={{ borderRadius: 14, border: '2px solid #fecaca', background: '#fef2f2', color: '#991b1b' }}>
      <IconAlert className="mt-0.5 h-4 w-4 shrink-0" />
      <span>{message}</span>
    </div>
  )
}

const tones = {
  slate: 'bg-slate-100 text-slate-600',
  green: 'bg-emerald-50 text-emerald-700',
  red: 'bg-red-50 text-red-700',
  blue: 'bg-brand-50 text-brand-700',
  gold: 'bg-amber-50 text-amber-700',
  violet: 'bg-violet-50 text-violet-700',
}

export function StatTile({ label, value, sub, icon, tone = 'slate' }: {
  label: string; value: React.ReactNode; sub?: string; icon?: React.ReactNode; tone?: keyof typeof tones
}) {
  return (
    <div className="card px-5 py-5">
      <div className="flex items-start gap-3">
        {icon && <span className={`grid h-10 w-10 shrink-0 place-items-center rounded-xl ${tones[tone]}`}>{icon}</span>}
        <div className="min-w-0">
          <div className="text-xs font-semibold tracking-wider uppercase" style={{ color: '#4d5078' }}>{label}</div>
          <div className="mt-2 text-3xl font-black tabular-nums" style={{ color: '#14143a', fontFamily: "'Unbounded',sans-serif" }}>{value}</div>
          {sub && <div className="mt-1 text-sm" style={{ color: '#4d5078' }}>{sub}</div>}
        </div>
      </div>
    </div>
  )
}

export function PageHeader({ eyebrow, title, subtitle, actions }: {
  eyebrow?: string; title: React.ReactNode; subtitle?: React.ReactNode; actions?: React.ReactNode
}) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-4">
      <div className="min-w-0">
        {eyebrow && <div className="text-xs font-semibold tracking-widest uppercase" style={{ color: '#2036d6' }}>{eyebrow}</div>}
        <h1 className="mt-1 text-2xl font-extrabold sm:text-3xl" style={{ fontFamily: "'Unbounded',sans-serif", color: '#14143a' }}>{title}</h1>
        {subtitle && <p className="mt-1 text-sm" style={{ color: '#4d5078' }}>{subtitle}</p>}
      </div>
      {actions && <div className="no-print flex flex-wrap gap-2">{actions}</div>}
    </div>
  )
}

export function ScoreRing({ value, size = 148, stroke = 12, children }: {
  value: number; size?: number; stroke?: number; children?: React.ReactNode
}) {
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const pct = Math.max(0, Math.min(100, value))
  return (
    <div className="relative grid place-items-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90" aria-hidden>
        <circle cx={size / 2} cy={size / 2} r={r} stroke="rgb(255 255 255 / 0.12)" strokeWidth={stroke} fill="none" />
        <circle
          cx={size / 2} cy={size / 2} r={r} stroke="url(#ring-g)" strokeWidth={stroke} fill="none" strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - pct / 100)} style={{ transition: 'stroke-dashoffset 1s ease-out' }}
        />
        <defs>
          <linearGradient id="ring-g" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#ffc21a" />
            <stop offset="1" stopColor="#ff8a3d" />
          </linearGradient>
        </defs>
      </svg>
      <div className="absolute inset-0 grid place-items-center text-center">{children}</div>
    </div>
  )
}

export function EmptyState({ icon, title, children }: { icon: React.ReactNode; title: string; children?: React.ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-3xl border border-dashed px-6 py-10 text-center" style={{ borderColor: '#c6cbe6', background: 'rgba(255,255,255,0.6)' }}>
      <span className="grid h-12 w-12 place-items-center rounded-2xl" style={{ background: '#eef1fb', color: '#4d5078' }}>{icon}</span>
      <div className="font-semibold" style={{ fontFamily: "'Unbounded',sans-serif", color: '#14143a' }}>{title}</div>
      {children && <div className="max-w-sm text-sm" style={{ color: '#4d5078' }}>{children}</div>}
    </div>
  )
}
