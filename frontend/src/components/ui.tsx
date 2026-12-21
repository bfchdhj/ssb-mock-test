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
      <span className="mt-0.5 shrink-0">⚠</span>
      <span>{message}</span>
    </div>
  )
}

export function StatTile({ label, value, sub }: { label: string; value: React.ReactNode; sub?: string }) {
  return (
    <div className="card px-5 py-5">
      <div className="text-xs font-semibold tracking-wider uppercase" style={{ color: '#4d5078' }}>{label}</div>
      <div className="mt-2 text-3xl font-black tabular-nums" style={{ color: '#14143a', fontFamily: "'Unbounded',sans-serif" }}>{value}</div>
      {sub && <div className="mt-1 text-sm" style={{ color: '#4d5078' }}>{sub}</div>}
    </div>
  )
}
