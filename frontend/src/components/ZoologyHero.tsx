import { Link } from 'react-router-dom'
const DISPLAY = "'Unbounded','Arial Black',sans-serif"

const FACTS = [
  { q: 'What does Paramecium swim with?', wrong: 'Flagella', right: 'Cilia', bg: '#fff', ink: '#14143a', mark: '#0f7a55', turn: -1.5 },
  { q: 'How many chambers are in a frog’s heart?', wrong: 'Four', right: 'Three', bg: '#ff8a3d', ink: '#14143a', mark: '#14143a', turn: 1.2 },
  { q: 'Which moth gives eri silk?', wrong: 'Bombyx', right: 'Philosamia', bg: '#ffc21a', ink: '#14143a', mark: '#14143a', turn: -1 },
]

export default function ZoologyHero() {
  return (
    <section style={{ background: '#0f4a38', color: '#fff', overflow: 'hidden' }}>
      <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-14 gap-y-10 px-6 pt-14 pb-10">
        <div style={{ flex: '1 1 440px', minWidth: 0 }}>
          <h1 className="m-0" style={{ fontFamily: DISPLAY, fontWeight: 800, fontSize: 'clamp(32px,4.4vw,58px)', lineHeight: 1.08, letterSpacing: '-0.02em' }}>
            Welcome,<br />future <span style={{ color: '#ffc21a' }}>zoologist.</span>
          </h1>
          <p className="mt-5 text-lg font-medium" style={{ color: '#d9efe5', maxWidth: 460 }}>
            Take timed SSB mock tests with exam marking. Then see which Zoology syllabus units to focus on, from Paramecium to the pancreas.
          </p>
          <a
            href="#start-form"
            className="mt-7 inline-flex items-center gap-4"
            style={{ minHeight: 64, padding: '0 34px', borderRadius: 32, background: '#ffc21a', color: '#14143a', fontSize: 19, fontWeight: 700, textDecoration: 'none' }}
          >
            Start your test
            <svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><path d="M4 12h16M13 5l7 7-7 7" /></svg>
          </a>
          <div className="mt-5">
            <Link to="/daily" style={{ color: '#ffc21a', fontSize: 18, fontWeight: 600, textUnderlineOffset: 5 }}>
              Take today's 100 new questions
            </Link>
          </div>
        </div>
        <div style={{ flex: '1 1 340px', minWidth: 0, maxWidth: 440, margin: '0 auto' }}><Paramecium /></div>
      </div>

      <ul className="m-0 mx-auto grid max-w-5xl list-none gap-5 px-6 pb-14 md:grid-cols-3">
        {FACTS.map((f) => (
          <li key={f.q} className="px-6 py-5" style={{ borderRadius: 24, background: f.bg, color: f.ink, transform: `rotate(${f.turn}deg)` }}>
            <div className="text-base font-medium">{f.q}</div>
            <div className="mt-2 flex flex-wrap items-baseline gap-x-4" style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 18 }}>
              <s style={{ textDecorationThickness: 3, opacity: 0.75 }}>{f.wrong}</s>
              <span style={{ color: f.mark }}>{f.right}</span>
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}

/** Cell outline around (0,0): blunt front end on the left, pointed rear on the right. */
const outline = (t: number, grow = 0) => {
  const x = -Math.cos(t) * (128 + grow)
  const y = Math.sin(t) * ((50 + grow) * (1 - 0.2 * (-Math.cos(t))))
  return [x, y] as const
}
const BODY = Array.from({ length: 72 }, (_, i) => outline((i / 72) * 2 * Math.PI).map((n) => n.toFixed(1)).join(',')).join(' ')
const CILIA = Array.from({ length: 64 }, (_, i) => {
  const t = (i / 64) * 2 * Math.PI
  const [x1, y1] = outline(t)
  const [x2, y2] = outline(t + 0.05, 13)
  return `M${x1.toFixed(1)} ${y1.toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}`
}).join('')

function Vacuole({ x }: { x: number }) {
  const rays = Array.from({ length: 8 }, (_, i) => {
    const a = (i / 8) * 2 * Math.PI
    return `M${(Math.cos(a) * 11).toFixed(1)} ${(Math.sin(a) * 11).toFixed(1)}L${(Math.cos(a) * 19).toFixed(1)} ${(Math.sin(a) * 19).toFixed(1)}`
  }).join('')
  return (
    <g transform={`translate(${x} -16)`}>
      <circle r="8" fill="#fff" stroke="#1c6fae" strokeWidth="2.5" />
      <path d={rays} stroke="#1c6fae" strokeWidth="2.5" strokeLinecap="round" />
    </g>
  )
}

/** Paramecium as seen through a microscope, with its main parts named. */
function Paramecium() {
  return (
    <svg viewBox="0 0 400 400" role="img" aria-label="Labelled drawing of a Paramecium under a microscope" style={{ width: '100%', height: 'auto', display: 'block' }}>
      <circle cx="200" cy="200" r="194" fill="#0a3528" />
      <circle cx="200" cy="200" r="180" fill="#dff5ea" />
      <g fill="#b9e3cf"><circle cx="92" cy="118" r="9" /><circle cx="312" cy="296" r="12" /><circle cx="128" cy="318" r="6" /><circle cx="284" cy="78" r="6" /></g>
      <g transform="translate(200 205) rotate(-14)">
        <path d={CILIA} stroke="#0f7a55" strokeWidth="2.5" strokeLinecap="round" />
        <polygon points={BODY} fill="#8fd6b4" stroke="#0f4a38" strokeWidth="4" strokeLinejoin="round" />
        <path d="M-62 49C-50 26-28 14-6 16" fill="none" stroke="#0f4a38" strokeWidth="5" strokeLinecap="round" />
        <Vacuole x={-74} /><Vacuole x={76} />
        <ellipse cx="6" cy="-10" rx="27" ry="14" fill="#7a3ea1" />
        <circle cx="10" cy="11" r="6" fill="#d9480f" />
        <g fill="#e8a13a"><circle cx="44" cy="20" r="7" /><circle cx="62" cy="10" r="5" /><circle cx="28" cy="28" r="5" /></g>
      </g>
      <g stroke="#14143a" strokeWidth="1.8" fill="none">
        <path d="M203 194L212 122" /><path d="M124 206L112 150" /><path d="M163 238L150 288" /><path d="M282 224L288 262" />
      </g>
      <g fontFamily="'Figtree',sans-serif" fontWeight="700" fontSize="15" fill="#14143a" textAnchor="middle">
        <text x="216" y="114">Macronucleus</text>
        <text x="112" y="126">Contractile</text><text x="112" y="143">vacuole</text>
        <text x="146" y="305">Oral groove</text>
        <text x="290" y="279">Cilia</text>
      </g>
    </svg>
  )
}
