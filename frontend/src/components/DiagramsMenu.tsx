import { useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'

const ITEMS = [['/diagrams/zoology', 'Zoology'], ['/diagrams/botany', 'Botany'], ['/diagrams/chemistry', 'Chemistry']]

/** "Diagrams" in the top menu. Opens on mouse over, on a tap and with the keyboard. */
export default function DiagramsMenu() {
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const box = useRef<HTMLDivElement>(null)
  const button = useRef<HTMLButtonElement>(null)
  const timer = useRef(0)
  const here = pathname.startsWith('/diagrams')

  useEffect(() => { setOpen(false) }, [pathname])
  useEffect(() => {
    if (!open) return
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false) }
    document.addEventListener('pointerdown', away)
    return () => document.removeEventListener('pointerdown', away)
  }, [open])
  useEffect(() => () => clearTimeout(timer.current), [])

  const mouse = (e: React.PointerEvent, next: boolean) => {
    if (e.pointerType !== 'mouse') return
    clearTimeout(timer.current)
    if (next) setOpen(true)
    else timer.current = window.setTimeout(() => setOpen(false), 180)  // time to cross to the list
  }

  return (
    <div
      ref={box} className="relative" onPointerEnter={(e) => mouse(e, true)} onPointerLeave={(e) => mouse(e, false)}
      onBlur={(e) => { if (e.relatedTarget && !box.current?.contains(e.relatedTarget as Node)) setOpen(false) }}
      onKeyDown={(e) => {
        if (e.key === 'Escape') { setOpen(false); button.current?.focus() }
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault(); setOpen(true)
          requestAnimationFrame(() => {
            const links = [...(box.current?.querySelectorAll('a') ?? [])]
            const at = links.indexOf(document.activeElement as HTMLAnchorElement)
            links[(at + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length]?.focus()
          })
        }
      }}
    >
      <button
        ref={button} type="button" aria-expanded={open} aria-controls="diagrams-menu"
        onClick={(e) => setOpen((o) => ((e.nativeEvent as PointerEvent).pointerType === 'mouse' ? true : !o))}
        className={`flex items-center gap-2 rounded-full px-5 py-2 text-sm font-semibold transition-colors ${here ? 'bg-brand-900 text-white' : `text-brand-900 hover:bg-black/10 ${open ? 'bg-black/10' : ''}`}`}
      >
        Diagrams
        <svg width="10" height="7" viewBox="0 0 10 7" aria-hidden="true" style={{ transform: open ? 'rotate(180deg)' : undefined, transition: 'transform .15s' }}><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" /></svg>
      </button>
      {open && (
        <div id="diagrams-menu" className="absolute left-0 top-full z-40 pt-2 max-sm:left-auto max-sm:right-0">
          <ul className="m-0 list-none bg-white p-2 shadow-lift" style={{ borderRadius: 18, minWidth: 190 }}>
            {ITEMS.map(([to, name]) => (
              <li key={to}>
                <Link to={to} onClick={() => setOpen(false)} aria-current={pathname === to ? 'page' : undefined}
                  className="block px-4 py-2.5 font-semibold text-brand-900 no-underline hover:bg-[#eef1fb] focus-visible:bg-[#eef1fb]" style={{ borderRadius: 12, background: pathname === to ? '#eef1fb' : undefined }}>
                  {name}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
