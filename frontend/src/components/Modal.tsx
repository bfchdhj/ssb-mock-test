import { useEffect, useRef } from 'react'

export default function Modal({ open, title, onClose, children, wide = false }: {
  open: boolean; title: string; onClose?: () => void; children: React.ReactNode; wide?: boolean
}) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!open) return
    ref.current?.focus()
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose?.() }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])
  if (!open) return null
  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center p-0 sm:items-center sm:p-4"
      style={{ background: 'rgba(20,20,58,0.6)', backdropFilter: 'blur(4px)' }}
      onClick={onClose}
    >
      <div
        ref={ref}
        tabIndex={-1}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={`max-h-[90vh] w-full overflow-y-auto bg-white p-6 outline-none ${wide ? 'sm:max-w-3xl' : 'sm:max-w-md'}`}
        style={{ borderRadius: '28px 28px 28px 28px', boxShadow: '0 20px 60px rgba(20,20,58,.18)' }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-5 flex items-start justify-between gap-4">
          <h2 className="text-xl font-bold" style={{ color: '#14143a', fontFamily: "'Unbounded',sans-serif", fontWeight: 600 }}>{title}</h2>
          {onClose && (
            <button
              onClick={onClose}
              className="rounded-xl p-1.5 transition-colors"
              style={{ color: '#4d5078' }}
              aria-label="Close"
            >
              ✕
            </button>
          )}
        </div>
        {children}
      </div>
    </div>
  )
}
