import { lazy, Suspense, useEffect, useMemo, useState } from 'react'
import { Link, Navigate, useLocation, useParams, useSearchParams } from 'react-router-dom'
import raw from '../diagrams.json'

/** Made by tools/diagrams/build.py. x, y = the part in the drawing; ly = height of its number in the margin. */
type Part = { name: string; text: string; x: number; y: number; side: string; ly?: number }
type Subject = 'Zoology' | 'Botany' | 'Chemistry'
type Diagram = { id: string; subject: Subject; unit: string; title: string; intro: string; note: string; w: number; h: number; art: string; parts: Part[] }

const ALL = raw as Diagram[]
const PeriodicTable = lazy(() => import('../components/PeriodicTable'))
const SUBJECTS: Record<string, { name: Subject; title: string; find: string; intro: (n: number, units: number) => string }> = {
  zoology: { name: 'Zoology', title: 'Zoology diagrams', find: 'nephron, mitochondria, spicules…', intro: (n, u) => `${n} labelled diagrams for all ${u} chapters of the Lab Assistant Zoology syllabus. Open one to see what each part is and what it does.` },
  botany: { name: 'Botany', title: 'Botany diagrams', find: 'xylem, stigma, endosperm…', intro: (n) => `${n} labelled diagrams of plants. Open one to see what each part is and what it does.` },
  chemistry: { name: 'Chemistry', title: 'Chemistry and periodic table', find: 'burette, proton, salt bridge…', intro: (n) => `The periodic table with all 118 elements, and ${n} labelled diagrams.` },
}
const INK = '#14143a'

function useWide() {
  const query = '(min-width: 760px), print'
  const [wide, setWide] = useState(() => matchMedia(query).matches)
  useEffect(() => {
    const m = matchMedia(query)
    const on = () => setWide(m.matches)
    m.addEventListener('change', on)
    return () => m.removeEventListener('change', on)
  }, [])
  return wide
}

export default function Diagrams() {
  const { id } = useParams()
  const { search } = useLocation()
  const diagram = ALL.find((d) => d.id === id)
  if (diagram) return <Detail key={diagram.id} d={diagram} />
  if (id && SUBJECTS[id]) return <Gallery key={id} slug={id} />
  return <Navigate to={`/diagrams/zoology${search}`} replace />  // older links
}

function Gallery({ slug }: { slug: string }) {
  const S = SUBJECTS[slug]
  const mine = useMemo(() => ALL.filter((d) => d.subject === S.name), [S])
  const UNITS = useMemo(() => [...new Set(mine.map((d) => d.unit))], [mine])
  const [params, setParams] = useSearchParams()
  const [find, setFind] = useState('')
  const unit = UNITS.includes(params.get('chapter') ?? '') ? params.get('chapter')! : UNITS[0]
  const words = find.trim().toLowerCase()
  const shown = useMemo(() => words.length > 1
    ? mine.filter((d) => [d.title, d.unit, ...d.parts.map((p) => p.name)].some((t) => t.toLowerCase().includes(words)))
    : mine.filter((d) => d.unit === unit), [words, unit, mine])

  return (
    <main className={`mx-auto space-y-8 px-6 py-10 ${slug === 'chemistry' ? 'max-w-6xl' : 'max-w-5xl'}`}>
      <header>
        <h1 className="m-0" style={{ fontWeight: 800, fontSize: 'clamp(28px,4.2vw,44px)', lineHeight: 1.1 }}>{S.title}</h1>
        <p className="mb-0 mt-3 max-w-2xl">
          {S.intro(mine.length, UNITS.length)}
        </p>
      </header>

      {slug === 'chemistry' && <>
        <Suspense fallback={<div style={{ minHeight: 600 }} />}><PeriodicTable /></Suspense>
        <h2 className="pt-4 text-2xl">Chemistry diagrams</h2>
      </>}

      <div className="max-w-md">
        <label className="label" htmlFor="find">Find a part or diagram</label>
        <input id="find" className="input" type="search" placeholder={S.find} value={find} onChange={(e) => setFind(e.target.value)} />
      </div>

      {words.length < 2 && (
        <nav aria-label="Chapters" className="flex flex-wrap gap-2">
          {UNITS.map((u) => (
            <button
              key={u} type="button" aria-pressed={u === unit} onClick={() => setParams({ chapter: u }, { replace: true })}
              className="px-4 py-2 text-sm font-semibold"
              style={{ borderRadius: 20, border: `2px solid ${u === unit ? INK : '#c6cbe6'}`, background: u === unit ? INK : '#fff', color: u === unit ? '#fff' : INK }}
            >
              {u}
            </button>
          ))}
        </nav>
      )}

      <section aria-live="polite">
        <h2 className="m-0 mb-4 text-xl">{words.length > 1 ? `Results for “${find.trim()}”` : unit}</h2>
        {shown.length === 0 && <p>No diagram has a part with this name. Try another spelling or a shorter word.</p>}
        <ul className="m-0 grid list-none gap-5 p-0 sm:grid-cols-2 lg:grid-cols-3">
          {shown.map((d) => (
            <li key={d.id}>
              <Link to={`/diagrams/${d.id}`} className="card flex h-full flex-col no-underline transition-shadow hover:shadow-lift" style={{ color: INK, overflow: 'hidden' }}>
                <svg viewBox={`-6 -6 ${d.w + 12} ${d.h + 12}`} aria-hidden="true" style={{ height: 210, width: '100%', padding: 14 }} dangerouslySetInnerHTML={{ __html: d.art }} />
                <span className="block px-5 pb-5">
                  <span className="block font-bold" style={{ lineHeight: 1.3 }}>{d.title}</span>
                  <span className="block text-sm" style={{ color: '#4d5078' }}>
                    {words.length > 1 ? `${d.unit}, ` : ''}{d.parts.length} parts explained
                  </span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </main>
  )
}

function Detail({ d }: { d: Diagram }) {
  const wide = useWide()
  const [active, setActive] = useState<number | null>(null)
  const [quiz, setQuiz] = useState(false)
  const [open, setOpen] = useState<Set<number>>(new Set())
  useEffect(() => { window.scrollTo(0, 0) }, [])

  const same = ALL.filter((x) => x.subject === d.subject)
  const i = same.indexOf(d)
  const inline = d.parts.every((p) => p.side === 'I')
  const labels = wide && !inline
  const m = inline ? 14 : labels ? 240 : 38
  const width = d.w + 2 * m
  const hidden = (k: number) => quiz && !open.has(k)

  function pick(k: number) {
    setActive(k)
    if (quiz) setOpen((o) => new Set(o).add(k))
  }

  return (
    <main className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6">
      <Link to={`/diagrams/${d.subject.toLowerCase()}?chapter=${encodeURIComponent(d.unit)}`} className="no-print block w-fit font-semibold">← {d.unit} diagrams</Link>
      <header>
        <h1 className="m-0" style={{ fontWeight: 800, fontSize: 'clamp(24px,3.4vw,36px)', lineHeight: 1.15 }}>{d.title}</h1>
        <p className="mb-0 mt-3 max-w-3xl">{d.intro}</p>
      </header>

      <div className="no-print flex flex-wrap gap-3">
        <button type="button" className="btn-secondary" aria-pressed={quiz} onClick={() => { setQuiz(!quiz); setOpen(new Set()); setActive(null) }}>
          {quiz ? 'Show all names' : 'Hide names and test me'}
        </button>
        <button type="button" className="btn-secondary" onClick={() => window.print()}>Print</button>
      </div>

      <figure className="card px-2 py-5 sm:px-5" style={{ breakInside: 'avoid' }}>
        <svg
          viewBox={`${-m} -14 ${width} ${d.h + 28}`} role="group" aria-label={`Diagram: ${d.title}`} className={quiz ? 'dg dg-quiz' : 'dg'}
          style={{ display: 'block', margin: '0 auto', width: '100%', maxWidth: width * (inline ? 1.45 : 1.2) }}
        >
          <g dangerouslySetInnerHTML={{ __html: d.art }} />
          {d.parts.map((p, k) => <Leader key={p.name} part={p} n={k + 1} w={d.w} labels={labels} on={active === k} name={hidden(k) ? '?' : p.name} onPick={() => pick(k)} />)}
        </svg>
        <figcaption className="no-print mt-4 px-3" aria-live="polite">
          <div className="mx-auto max-w-2xl px-5 py-4" style={{ borderRadius: 16, background: '#eef1fb', minHeight: 92 }}>
            {active === null
              ? <p className="m-0" style={{ color: '#4d5078' }}>{quiz ? 'Say the name of a part to yourself, then tap its number to check.' : 'Tap a number in the diagram to read about that part.'}</p>
              : <><b>{active + 1}. {d.parts[active].name}</b><p className="m-0 mt-1">{d.parts[active].text}</p></>}
          </div>
        </figcaption>
      </figure>

      {d.note && <p className="px-5 py-4" style={{ borderRadius: 16, background: '#fff3c9' }}><b>Remember: </b>{d.note}</p>}

      <section>
        <h2 className="mb-4 mt-0 text-xl">All parts</h2>
        <ol className="m-0 grid list-none gap-3 p-0 md:grid-cols-2">
          {d.parts.map((p, k) => (
            <li key={p.name} className="flex" style={{ breakInside: 'avoid' }}>
              <button type="button" onClick={() => pick(k)} aria-pressed={active === k} className="flex w-full gap-3 bg-white px-4 py-3 text-left"
                style={{ borderRadius: 16, border: `2px solid ${active === k ? '#2036d6' : '#dfe3f3'}`, color: INK, cursor: 'pointer' }}>
                <span className="flex shrink-0 items-center justify-center text-sm font-bold text-white" style={{ width: 28, height: 28, borderRadius: 14, background: active === k ? '#2036d6' : INK }}>{k + 1}</span>
                {hidden(k)
                  ? <span className="self-center font-semibold" style={{ color: '#4d5078' }}>Tap to see the answer</span>
                  : <span><b className="block">{p.name}</b><span style={{ fontSize: 17 }}>{p.text}</span></span>}
              </button>
            </li>
          ))}
        </ol>
      </section>

      <nav aria-label="Other diagrams" className="no-print flex flex-wrap justify-between gap-3 pt-2">
        {i > 0 ? <Link className="btn-secondary no-underline" to={`/diagrams/${same[i - 1].id}`}>← {same[i - 1].title}</Link> : <span />}
        {i < same.length - 1 && <Link className="btn-secondary no-underline" to={`/diagrams/${same[i + 1].id}`}>{same[i + 1].title} →</Link>}
      </nav>
    </main>
  )
}

function Leader({ part: p, n, w, labels, on, name, onPick }: { part: Part; n: number; w: number; labels: boolean; on: boolean; name: string; onPick: () => void }) {
  const inside = p.side === 'I'
  const left = p.side === 'L'
  const cx = inside ? p.x : left ? -20 : w + 20
  const cy = inside ? p.y : p.ly!
  const colour = on ? '#2036d6' : INK
  return (
    <g
      role="button" tabIndex={0} aria-label={`${n}. ${name === '?' ? 'hidden name' : name}`} aria-pressed={on} className="dg-part"
      onClick={onPick} onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onPick() } }}
    >
      {!inside && <>
        <line x1={cx} y1={cy} x2={p.x} y2={p.y} stroke="#fff" strokeWidth={on ? 6 : 3.4} opacity={0.75} />
        <line x1={cx} y1={cy} x2={p.x} y2={p.y} stroke={colour} strokeWidth={on ? 3 : 1.4} />
        <circle cx={p.x} cy={p.y} r={on ? 6 : 3.6} fill={colour} stroke="#fff" strokeWidth={1.4} />
      </>}
      <circle cx={cx} cy={cy} r={20} fill="transparent" />
      <circle cx={cx} cy={cy} r={13} fill={colour} stroke="#fff" strokeWidth={1.5} />
      <text x={cx} y={cy + 5} fontSize={14.5} fontWeight={700} fill="#fff" textAnchor="middle">{n}</text>
      {labels && <text x={cx + (left ? -19 : 19)} y={cy + 5.5} fontSize={16.5} fontWeight={on ? 700 : 600} fill={colour} textAnchor={left ? 'end' : 'start'}>{name}</text>}
    </g>
  )
}
