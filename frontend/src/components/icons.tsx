// Small inline icon set (24px grid, stroke-based) so the app needs no icon dependency.
type P = { className?: string }
const base = (d: React.ReactNode, { className = 'h-5 w-5' }: P) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden>{d}</svg>
)

export const IconClock = (p: P) => base(<><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></>, p)
export const IconCheck = (p: P) => base(<path d="m5 12.5 4.5 4.5L19 7.5" />, p)
export const IconX = (p: P) => base(<path d="M6 6l12 12M18 6 6 18" />, p)
export const IconMinus = (p: P) => base(<path d="M6 12h12" />, p)
export const IconFlag = (p: P) => base(<><path d="M5 21V4" /><path d="M5 4h11l-2 4 2 4H5" /></>, p)
export const IconGrid = (p: P) => base(<><rect x="4" y="4" width="6" height="6" rx="1.5" /><rect x="14" y="4" width="6" height="6" rx="1.5" /><rect x="4" y="14" width="6" height="6" rx="1.5" /><rect x="14" y="14" width="6" height="6" rx="1.5" /></>, p)
export const IconArrowLeft = (p: P) => base(<path d="M19 12H5m6-6-6 6 6 6" />, p)
export const IconArrowRight = (p: P) => base(<path d="M5 12h14m-6-6 6 6-6 6" />, p)
export const IconTarget = (p: P) => base(<><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="5" /><circle cx="12" cy="12" r="1" /></>, p)
export const IconList = (p: P) => base(<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01" />, p)
export const IconSparkle = (p: P) => base(<><path d="M12 3l1.8 4.9L18.7 9.7l-4.9 1.8L12 16.4l-1.8-4.9L5.3 9.7l4.9-1.8z" /><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z" /></>, p)
export const IconUpload = (p: P) => base(<><path d="M12 15V4m-4 4 4-4 4 4" /><path d="M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" /></>, p)
export const IconFile = (p: P) => base(<><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z" /><path d="M14 3v5h5M9 13h6M9 17h4" /></>, p)
export const IconChart = (p: P) => base(<path d="M4 20V10m6 10V4m6 16v-7m4 7H3" />, p)
export const IconUser = (p: P) => base(<><circle cx="12" cy="8" r="4" /><path d="M4 21a8 8 0 0 1 16 0" /></>, p)
export const IconBook = (p: P) => base(<><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z" /><path d="M4 19V5M8 7h7" /></>, p)
export const IconShield = (p: P) => base(<><path d="M12 3 5 6v5c0 4.5 3 8.3 7 10 4-1.7 7-5.5 7-10V6z" /><path d="m9 12 2 2 4-4" /></>, p)
export const IconPrinter = (p: P) => base(<><path d="M7 8V3h10v5" /><rect x="4" y="8" width="16" height="9" rx="2" /><path d="M7 14h10v7H7z" /></>, p)
export const IconRefresh = (p: P) => base(<><path d="M20 11a8 8 0 0 0-14.9-3M4 13a8 8 0 0 0 14.9 3" /><path d="M4 4v4h4M20 20v-4h-4" /></>, p)
export const IconTrash = (p: P) => base(<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" />, p)
export const IconPlus = (p: P) => base(<path d="M12 5v14M5 12h14" />, p)
export const IconAlert = (p: P) => base(<><path d="M12 3 2 20h20z" /><path d="M12 10v4M12 17h.01" /></>, p)
export const IconLogout = (p: P) => base(<><path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3" /><path d="M10 16l-4-4 4-4M6 12h10" /></>, p)

/** Original app insignia: a shield with a star over crossed chevrons. */
export function Emblem({ className = 'h-9 w-9' }: P) {
  return (
    <svg viewBox="0 0 40 40" className={className} aria-hidden>
      <defs>
        <linearGradient id="emb-g" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f3d98b" />
          <stop offset="1" stopColor="#c99a1f" />
        </linearGradient>
      </defs>
      <path d="M20 2 5 7.5v10.2C5 27.4 11.4 35.3 20 38c8.6-2.7 15-10.6 15-20.3V7.5z" fill="url(#emb-g)" />
      <path d="M20 5.3 8 9.7v8c0 7.8 5 14.3 12 16.8 7-2.5 12-9 12-16.8v-8z" fill="#0b1633" />
      <path d="m20 9.5 2.2 4.6 5 .6-3.7 3.4 1 5-4.5-2.5-4.5 2.5 1-5-3.7-3.4 5-.6z" fill="url(#emb-g)" />
      <path d="M12 26.5l8-3.6 8 3.6M13.5 30.5l6.5-2.9 6.5 2.9" stroke="url(#emb-g)" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}
