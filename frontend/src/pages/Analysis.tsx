import { Fragment, useMemo, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import raw from '../analysis.json'

/** Counted from the past papers by tools/analysis/build.py. */
type P = 'S' | 'E' | 'L' | 'P' | 'A'
type Priority = 'HIGH' | 'MEDIUM' | 'LOW'
type Counts = Record<P, number>
type Ref = { p: P; n: number }
type Paper = { id: P; year: number; name: string; post: string; questions: number; marks: number; each: number; wrong: number; key: string }
type Topic = {
  chapter: string; name: string; named: boolean; by: Counts; total: number; papers: number; marks: number; score: number
  priority: Priority; expected: number; importance: string; do?: string; risk?: string; list: { p: P; n: number; q: string; a: string }[]
}
type Repeat = { q: string; a: string; refs: Ref[]; times: number; papers: number; own: boolean }
type Data = {
  papers: Paper[]; topics: Topic[]; outside: { name: string; by: Counts; total: number }[]; outsideRisk: string
  repeated: Repeat[]; concepts: Repeat[]; outsideRepeats: { q: string; refs: Ref[] }[]
  rounds: { name: string; days: string; title: string; text: string; blocks: { days: string; title: string; topics: string[] }[] }[]
}

const D = raw as unknown as Data
const INK = '#14143a'
const MUTED = '#4d5078'
const COLOUR: Record<P, string> = { S: '#257de0', E: '#f47230', L: '#00b894', P: '#f2a600', A: '#ee7fac' }
const NAME = Object.fromEntries(D.papers.map((p) => [p.id, p.name])) as Record<P, string>
const CHAPTERS = [...new Set(D.topics.map((t) => t.chapter))]
const LEVELS: Priority[] = ['HIGH', 'MEDIUM', 'LOW']
const HEAT = ['#ffffff', '#e6f0fc', '#cfe2fa', '#b3d1f6', '#93bdf1']
const TONE: Record<Priority, { background: string; color: string }> = {
  HIGH: { background: INK, color: '#fff' }, MEDIUM: { background: '#ffd666', color: INK }, LOW: { background: '#e4e7f4', color: INK },
}
const by = (p: Priority) => D.topics.filter((t) => t.priority === p)

export default function Analysis() {
  const total = D.papers.reduce((n, p) => n + p.questions, 0)
  const inside = D.topics.reduce((n, t) => n + t.total, 0)
  return (
    <main className="mx-auto max-w-6xl space-y-12 px-4 py-10 sm:px-6">
      <header className="flex flex-col items-start gap-4">
        <h1 className="m-0" style={{ fontWeight: 800, fontSize: 'clamp(28px,4.2vw,44px)', lineHeight: 1.1 }}>Past paper analysis</h1>
        <p className="mb-0 max-w-3xl">
          Counted from {total} questions in your five past papers. {inside} of them fall in your Lab Assistant Zoology syllabus and are ranked here; {total - inside} are outside it.
        </p>
        <nav aria-label="Parts of this page" className="no-print flex flex-wrap gap-2">
          {[['lists', 'Three lists'], ['topics', 'Topic analysis'], ['repeats', 'Repeated questions'], ['later', 'Revise later'], ['table', 'Important topics table'], ['plan', 'Study plan'], ['papers', 'Papers and limits']].map(([h, t]) => (
            <a key={h} href={`#${h}`} className="bg-white px-4 py-2 text-sm font-semibold no-underline" style={{ borderRadius: 20, border: '2px solid #c6cbe6', color: INK }}>{t}</a>
          ))}
          <button type="button" className="btn-secondary text-sm" onClick={() => window.print()}>Print</button>
        </nav>
      </header>
      <ThreeLists />
      <TopicAnalysis />
      <Repeats />
      <Later />
      <ImportantTable />
      <Plan />
      <Papers />
    </main>
  )
}

function Part({ at, title, children }: { at: string; title: string; children: ReactNode }) {
  return (
    <section id={at} className="flex flex-col gap-5" style={{ scrollMarginTop: 24 }}>
      <h2 className="m-0 text-2xl">{title}</h2>
      {children}
    </section>
  )
}

function Tag({ p }: { p: Priority }) {
  return <span className="inline-block whitespace-nowrap px-2.5 py-0.5 text-xs font-bold" style={{ borderRadius: 10, ...TONE[p] }}>{p}</span>
}

const Asked = ({ refs }: { refs: Ref[] }) => <>{refs.map((r, i) => <Fragment key={r.p + r.n}>{i > 0 && ', '}<span className="whitespace-nowrap">{NAME[r.p]} Q{r.n}</span></Fragment>)}</>
const years = (t: Topic) => D.papers.filter((p) => t.by[p.id]).map((p) => p.year).join(', ') || 'Not asked'

/* ───────────── the three lists ───────────── */

function ThreeLists() {
  const box = 'card px-5 py-5'
  return (
    <Part at="lists" title="The three lists">
      <div className="grid gap-5 lg:grid-cols-3">
        <div className={box}>
          <h3 className="m-0 text-lg">Top important topics: study first</h3>
          <ol className="mb-0 mt-3 list-decimal space-y-2 pl-6">
            {by('HIGH').map((t) => <li key={t.name}><b>{t.name}</b><span className="block text-sm" style={{ color: MUTED }}>{t.total} questions in {t.papers} of 5 papers</span></li>)}
          </ol>
        </div>
        <div className={box}>
          <h3 className="m-0 text-lg">Repeated questions: practise these</h3>
          <ol className="mb-0 mt-3 list-decimal space-y-2 pl-6">
            {D.repeated.map((r) => <li key={r.q}>{r.q}: <b>{r.a}</b><span className="block text-sm" style={{ color: MUTED }}>Asked {r.times} times</span></li>)}
          </ol>
          <p className="mb-0 mt-3 text-sm">Then the <a href="#repeats">{D.concepts.length} repeated ideas</a>.</p>
        </div>
        <div className={box}>
          <h3 className="m-0 text-lg">Low priority topics: revise later</h3>
          <p className="mb-0 mt-2 text-sm" style={{ color: MUTED }}>Revise these last and briefly. Do not skip them.</p>
          <ol className="mb-0 mt-3 list-decimal space-y-2 pl-6">
            {by('LOW').map((t) => <li key={t.name}><b>{t.name}</b><span className="block text-sm" style={{ color: MUTED }}>{t.total ? `${t.total} question${t.total > 1 ? 's' : ''} in ${t.papers} of 5 papers` : 'Not asked, but named in the syllabus'}</span></li>)}
          </ol>
        </div>
      </div>
      <p className="m-0 px-5 py-4" style={{ borderRadius: 16, background: '#fff3c9' }}>
        These lists show what was asked before. No list can promise that a question will come in the next exam.
      </p>
    </Part>
  )
}

/* ───────────── graph and table ───────────── */

type Row = { key: string; name: string; sub?: string; by: Counts; total: number; marks: number; papers: number; priority?: Priority; topic?: Topic }

function TopicAnalysis() {
  const [view, setView] = useState<'graph' | 'table'>('graph')
  const [level, setLevel] = useState<'topic' | 'chapter'>('topic')
  const [chapter, setChapter] = useState('')
  const [priority, setPriority] = useState('')
  const [all, setAll] = useState(false)
  const [open, setOpen] = useState('')

  const rows = useMemo<Row[]>(() => {
    if (level === 'chapter') {
      return CHAPTERS.map((c) => {
        const ts = D.topics.filter((t) => t.chapter === c)
        const sum = Object.fromEntries(D.papers.map((p) => [p.id, ts.reduce((n, t) => n + t.by[p.id], 0)])) as Counts
        return { key: c, name: c, by: sum, total: ts.reduce((n, t) => n + t.total, 0), marks: ts.reduce((n, t) => n + t.marks, 0), papers: D.papers.filter((p) => sum[p.id]).length }
      }).sort((a, b) => b.total - a.total)
    }
    return D.topics.filter((t) => (!chapter || t.chapter === chapter) && (!priority || t.priority === priority))
      .map((t) => ({ key: t.name, name: t.name, sub: t.chapter, by: t.by, total: t.total, marks: t.marks, papers: t.papers, priority: t.priority, topic: t }))
      .sort((a, b) => b.total - a.total || b.marks - a.marks)
  }, [level, chapter, priority])
  const cut = level === 'topic' && !all && rows.length > 20
  const shown = cut ? rows.slice(0, 20) : rows

  return (
    <Part at="topics" title="Topic-wise analysis">
      <p className="m-0 max-w-3xl">Each bar is the number of questions asked. The colours show the paper and year. Open a topic to read its real questions and answers.</p>
      <div className="no-print flex flex-wrap items-end gap-4">
        <Switch label="View" value={view} options={[['graph', 'Graph'], ['table', 'Table']]} onChange={setView} />
        <Switch label="Count by" value={level} options={[['topic', 'Topic'], ['chapter', 'Chapter']]} onChange={(v) => { setLevel(v); setOpen('') }} />
        {level === 'topic' && <>
          <div><label className="label" htmlFor="chapter">Chapter</label>
            <select id="chapter" className="input" value={chapter} onChange={(e) => setChapter(e.target.value)}><option value="">All 19 chapters</option>{CHAPTERS.map((c) => <option key={c}>{c}</option>)}</select></div>
          <div><label className="label" htmlFor="priority">Priority</label>
            <select id="priority" className="input" value={priority} onChange={(e) => setPriority(e.target.value)}><option value="">All</option>{LEVELS.map((c) => <option key={c}>{c}</option>)}</select></div>
        </>}
      </div>
      <div className="card px-4 py-5 sm:px-6">
        {view === 'graph' ? <Bars rows={shown} open={open} setOpen={setOpen} /> : <CountTable rows={shown} open={open} setOpen={setOpen} />}
        {rows.length === 0 && <p className="m-0">No topic matches both choices. Choose another chapter or priority.</p>}
        {level === 'topic' && rows.length > 20 && (
          <button type="button" className="btn-secondary no-print mt-5" onClick={() => setAll(!all)}>{all ? 'Show the first 20 only' : `Show all ${rows.length} topics`}</button>
        )}
      </div>
      <details className="card px-5 py-4">
        <summary className="cursor-pointer font-bold">How the priority is decided</summary>
        <ul className="mb-0 mt-3 list-disc space-y-1 pl-5">
          <li>Score = marks of the topic in all five papers, with the marks in your own exam (Lab Assistant) counted twice.</li>
          <li><b>HIGH:</b> named in your syllabus, asked in at least 4 of 5 papers, score 14 or more.</li>
          <li><b>LOW:</b> score below 8.</li>
          <li><b>MEDIUM:</b> all others. A topic that the syllabus does not name is never HIGH.</li>
        </ul>
      </details>
    </Part>
  )
}

function Switch<T extends string>({ label, value, options, onChange }: { label: string; value: T; options: [T, string][]; onChange: (v: T) => void }) {
  return (
    <div role="group" aria-label={label}>
      <span className="label block">{label}</span>
      <div className="inline-flex bg-white p-1" style={{ borderRadius: 20, border: '2px solid #c6cbe6' }}>
        {options.map(([v, t]) => (
          <button key={v} type="button" aria-pressed={v === value} onClick={() => onChange(v)} className="px-4 py-1.5 text-sm font-semibold" style={{ borderRadius: 16, background: v === value ? INK : 'transparent', color: v === value ? '#fff' : INK }}>{t}</button>
        ))}
      </div>
    </div>
  )
}

function Bars({ rows, open, setOpen }: { rows: Row[]; open: string; setOpen: (k: string) => void }) {
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null)
  const max = Math.max(1, ...rows.map((r) => r.total))
  return (
    <div>
      <ul className="m-0 mb-5 flex list-none flex-wrap gap-x-5 gap-y-1 p-0 text-sm" aria-label="Colours">
        {D.papers.map((p) => <li key={p.id} className="flex items-center gap-2"><span style={{ width: 14, height: 14, borderRadius: 4, background: COLOUR[p.id] }} />{p.name}</li>)}
      </ul>
      <ul className="m-0 list-none space-y-1 p-0">
        {rows.map((r) => (
          <li key={r.key}>
            <button
              type="button" disabled={!r.topic || !r.total} aria-expanded={r.topic ? open === r.key : undefined} onClick={() => setOpen(open === r.key ? '' : r.key)}
              className="an-row grid w-full items-center gap-x-4 gap-y-1 px-2 py-1.5 text-left" style={{ borderRadius: 10, color: INK }}
              aria-label={`${r.name}: ${r.total} questions. ${D.papers.map((p) => `${p.name} ${r.by[p.id]}`).join(', ')}`}
            >
              <span className="flex flex-wrap items-center gap-2" style={{ lineHeight: 1.25 }}><span className="font-semibold">{r.name}</span>{r.priority && <Tag p={r.priority} />}</span>
              <span className="flex items-center gap-3">
                <span className="flex h-5 gap-[2px]" style={{ width: `calc((100% - 44px) * ${r.total / max})` }}>
                  {D.papers.filter((p) => r.by[p.id]).map((p, i, a) => (
                    <span
                      key={p.id} style={{ flex: r.by[p.id], background: COLOUR[p.id], borderRadius: i === a.length - 1 ? '0 4px 4px 0' : 0 }}
                      onMouseMove={(e) => setTip({ x: e.clientX, y: e.clientY, text: `${p.name}: ${r.by[p.id]} of ${p.questions} questions` })} onMouseLeave={() => setTip(null)}
                    />
                  ))}
                </span>
                <span className="font-bold tabular-nums">{r.total}</span>
              </span>
            </button>
            {open === r.key && r.topic && <Questions t={r.topic} />}
          </li>
        ))}
      </ul>
      {tip && <div role="presentation" className="pointer-events-none fixed z-50 px-3 py-1.5 text-sm font-semibold text-white" style={{ left: Math.min(tip.x + 14, innerWidth - 250), top: tip.y + 14, background: INK, borderRadius: 8 }}>{tip.text}</div>}
    </div>
  )
}

function Questions({ t }: { t: Topic }) {
  return (
    <div className="mb-3 mt-1 px-4 py-4" style={{ borderRadius: 14, background: '#eef1fb' }}>
      <ul className="m-0 list-none space-y-2.5 p-0">
        {t.list.map((q) => <li key={q.p + q.n}><span className="text-sm" style={{ color: MUTED }}>{NAME[q.p]} Q{q.n}</span><br />{q.q} <b>{q.a}</b></li>)}
      </ul>
      <p className="mb-0 mt-3"><Link to={`/diagrams/zoology?chapter=${encodeURIComponent(t.chapter)}`} className="font-semibold">See the {t.chapter} diagrams</Link></p>
    </div>
  )
}

const TH = ({ children, num }: { children?: ReactNode; num?: boolean }) => <th scope="col" className={`whitespace-nowrap px-3 py-2 text-sm ${num ? 'text-center' : 'text-left'}`} style={{ borderBottom: `2px solid ${INK}` }}>{children}</th>
const cell = { borderBottom: '1px solid #e1e4f2' }

function CountTable({ rows, open, setOpen }: { rows: Row[]; open: string; setOpen: (k: string) => void }) {
  const topics = !!rows[0]?.topic
  return (
    <div className="overflow-x-auto" tabIndex={0} role="region" aria-label="Questions by year">
      <table className="w-full border-collapse">
        <thead><tr><TH>{topics ? 'Topic' : 'Chapter'}</TH>{D.papers.map((p) => <TH key={p.id} num>{p.year}</TH>)}<TH num>Total</TH><TH num>Papers</TH><TH num>Marks</TH>{topics && <TH>Priority</TH>}</tr></thead>
        <tbody>
          {rows.map((r) => [
            <tr key={r.key}>
              <th scope="row" className="px-3 py-2 text-left font-semibold" style={{ ...cell, minWidth: 190 }}>
                {r.topic && r.total ? <button type="button" className="text-left font-semibold underline" style={{ color: INK }} aria-expanded={open === r.key} onClick={() => setOpen(open === r.key ? '' : r.key)}>{r.name}</button> : r.name}
              </th>
              {D.papers.map((p) => <td key={p.id} className="px-3 py-2 text-center tabular-nums" style={{ ...cell, background: HEAT[Math.min(4, Math.ceil(r.by[p.id] / (topics ? 2 : 4)))], color: r.by[p.id] ? INK : '#767a9c' }}>{r.by[p.id]}</td>)}
              <td className="px-3 py-2 text-center font-bold tabular-nums" style={cell}>{r.total}</td>
              <td className="whitespace-nowrap px-3 py-2 text-center tabular-nums" style={cell}>{r.papers} of 5</td>
              <td className="px-3 py-2 text-center tabular-nums" style={cell}>{r.marks}</td>
              {r.priority && <td className="px-3 py-2" style={cell}><Tag p={r.priority} /></td>}
            </tr>,
            open === r.key && r.topic && <tr key={r.key + 'q'}><td colSpan={10} className="px-1"><Questions t={r.topic} /></td></tr>,
          ])}
        </tbody>
      </table>
      <p className="mb-0 mt-3 text-sm" style={{ color: MUTED }}>Darker blue means more questions in that paper. The 2018 paper had 165 questions, the others 100.</p>
    </div>
  )
}

/* ───────────── repeats ───────────── */

function Repeats() {
  return (
    <Part at="repeats" title="Repeated questions">
      <h3 className="m-0 text-lg">Same question, asked again</h3>
      <p className="m-0 max-w-3xl">These {D.repeated.length} questions came back in the same or nearly the same words with the same answer. Learn them word for word.</p>
      <RepeatTable rows={D.repeated} head={['Question', 'Answer']} />
      <h3 className="m-0 pt-3 text-lg">Same idea, different words</h3>
      <p className="m-0 max-w-3xl">These {D.concepts.length} ideas came in two or more papers. Learn the idea, not the sentence.</p>
      <RepeatTable rows={D.concepts} head={['Idea', 'What to learn']} />
      <details className="card px-5 py-4">
        <summary className="cursor-pointer font-bold">Repeated in other papers, but outside your syllabus</summary>
        <ul className="mb-0 mt-3 list-disc space-y-1 pl-5">{D.outsideRepeats.map((r) => <li key={r.q}><b>{r.q}:</b> <Asked refs={r.refs} /></li>)}</ul>
      </details>
    </Part>
  )
}

function RepeatTable({ rows, head }: { rows: Repeat[]; head: [string, string] }) {
  return (
    <div className="card overflow-x-auto px-3 py-3 sm:px-5" tabIndex={0} role="region" aria-label={head[0]}>
      <table className="w-full border-collapse">
        <thead><tr><TH>{head[0]}</TH><TH>{head[1]}</TH><TH num>Times</TH><TH>Where</TH></tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.q}>
              <th scope="row" className="px-3 py-2.5 text-left align-top font-semibold" style={{ ...cell, minWidth: 190 }}>{r.q}</th>
              <td className="px-3 py-2.5 align-top" style={{ ...cell, minWidth: 200 }}>{r.a}</td>
              <td className="px-3 py-2.5 text-center align-top font-bold tabular-nums" style={cell}>{r.times}</td>
              <td className="px-3 py-2.5 align-top text-sm" style={{ ...cell, minWidth: 180 }}><Asked refs={r.refs} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/* ───────────── revise later ───────────── */

function Later() {
  return (
    <Part at="later" title="Revise later, and the risk">
      <p className="m-0 max-w-3xl">These topics were asked least. Give them less time, but do not skip any chapter: all 19 chapters gave at least one question in your own exam. That includes the four small chapters on this list (Porifera, Coelenterata, Annelida and Mollusca).</p>
      <div className="grid gap-4 md:grid-cols-2">
        {by('LOW').map((t) => (
          <article key={t.name} className="card px-5 py-4">
            <h3 className="m-0 text-base font-bold">{t.name}</h3>
            <p className="mb-2 mt-0 text-sm" style={{ color: MUTED }}>{t.chapter}. {t.total ? `Asked ${t.total} time${t.total > 1 ? 's' : ''}: ${years(t)}` : 'Not asked in these papers'}</p>
            <p className="m-0"><b>Risk:</b> {t.risk}</p>
            <p className="mb-0 mt-1"><b>At least learn:</b> {t.do!.replace(/^Learn (.)/, (_, c: string) => c.toUpperCase())}</p>
          </article>
        ))}
      </div>
      <h3 className="m-0 pt-3 text-lg">Outside your syllabus</h3>
      <p className="m-0 max-w-3xl">{D.outsideRisk}</p>
      <div className="card overflow-x-auto px-3 py-3 sm:px-5" tabIndex={0} role="region" aria-label="Outside the syllabus">
        <table className="w-full border-collapse">
          <thead><tr><TH>Area</TH>{D.papers.map((p) => <TH key={p.id} num>{p.year}</TH>)}<TH num>Total</TH></tr></thead>
          <tbody>{D.outside.map((o) => (
            <tr key={o.name}><th scope="row" className="px-3 py-2 text-left font-semibold" style={{ ...cell, minWidth: 210 }}>{o.name}</th>
              {D.papers.map((p) => <td key={p.id} className="px-3 py-2 text-center tabular-nums" style={cell}>{o.by[p.id]}</td>)}
              <td className="px-3 py-2 text-center font-bold tabular-nums" style={cell}>{o.total}</td></tr>
          ))}</tbody>
        </table>
      </div>
    </Part>
  )
}

/* ───────────── important topics table ───────────── */

function ImportantTable() {
  return (
    <Part at="table" title="Important topics table">
      <p className="m-0 max-w-3xl">
        Frequency, years and priority are history. <b>Expected importance is a prediction:</b> it mixes your own exam (60%) with the other four papers (40%). It is an estimate, not a promise.
      </p>
      <div className="card overflow-x-auto px-3 py-3 sm:px-5" tabIndex={0} role="region" aria-label="Important topics">
        <table className="w-full border-collapse">
          <thead><tr><TH>Chapter / Topic</TH><TH>Frequency</TH><TH>Years asked</TH><TH>Expected importance</TH><TH>Priority</TH></tr></thead>
          <tbody>{D.topics.map((t) => (
            <tr key={t.name}>
              <th scope="row" className="px-3 py-2.5 text-left align-top font-normal" style={{ ...cell, minWidth: 210 }}>
                <b>{t.name}</b>{!t.named && ' *'}<span className="block text-sm" style={{ color: MUTED }}>{t.chapter}</span></th>
              <td className="px-3 py-2.5 align-top" style={{ ...cell, minWidth: 125 }}>{t.total} question{t.total === 1 ? '' : 's'}<span className="block text-sm" style={{ color: MUTED }}>{t.papers} of 5 papers</span></td>
              <td className="px-3 py-2.5 align-top" style={{ ...cell, minWidth: 120 }}>{years(t)}</td>
              <td className="px-3 py-2.5 align-top" style={{ ...cell, minWidth: 140 }}>{t.importance}<span className="block text-sm" style={{ color: MUTED }}>{t.expected >= 0.5 && t.named ? `about ${Math.round(t.expected)} in 100` : t.named ? 'less than 1 in 100' : 'not named in the syllabus'}</span></td>
              <td className="px-3 py-2.5 align-top" style={cell}><Tag p={t.priority} /></td>
            </tr>
          ))}</tbody>
        </table>
        <p className="mb-0 mt-3 text-sm" style={{ color: MUTED }}>* Your syllabus does not name this topic, but it lies close to a chapter that it names.</p>
      </div>
    </Part>
  )
}

/* ───────────── study plan ───────────── */

function Plan() {
  const pr = Object.fromEntries(D.topics.map((t) => [t.name, t.priority]))
  const top = by('HIGH').slice(0, 5)
  return (
    <Part at="plan" title="Smart study plan">
      <p className="m-0 max-w-3xl"><b>Give the most time to:</b> {top.map((t) => t.name.toLowerCase()).join(', ')}. These five topics gave {top.reduce((n, t) => n + t.by.A, 0)} of the 100 questions in your own exam.</p>
      <p className="m-0 max-w-3xl">This is a 28-day plan. If you have fewer days, keep the order and shorten each round.</p>
      <ol className="m-0 list-none space-y-4 p-0">
        {D.rounds.map((r) => (
          <li key={r.name} className="card px-5 py-5 sm:px-6">
            <h3 className="m-0 text-lg">{r.name}: {r.title}</h3>
            <p className="m-0 text-sm font-semibold" style={{ color: MUTED }}>{r.days}</p>
            <p className="mb-0 mt-2 max-w-3xl">{r.text}</p>
            {r.blocks.length > 0 && (
              <dl className="mb-0 mt-4 grid gap-x-6 gap-y-4 md:grid-cols-2">
                {r.blocks.map((b) => (
                  <div key={b.days + b.title}><dt className="font-bold">{b.days}: {b.title}</dt>
                    <dd className="m-0 mt-1.5 flex flex-wrap gap-1.5">{b.topics.map((t) => <span key={t} className="px-2.5 py-1 text-sm" style={{ borderRadius: 10, ...(pr[t] === 'HIGH' ? { background: '#dfe3f6' } : { background: '#f3f4fa' }) }}>{t}</span>)}</dd></div>
                ))}
              </dl>
            )}
          </li>
        ))}
      </ol>
      <p className="no-print m-0 flex flex-wrap gap-3">
        <Link to="/daily" className="btn-primary no-underline">Daily test and chapter practice</Link>
        <Link to="/diagrams/zoology" className="btn-secondary no-underline">Diagrams</Link>
      </p>
    </Part>
  )
}

/* ───────────── papers and limits ───────────── */

function Papers() {
  return (
    <Part at="papers" title="Papers used, and limits">
      <div className="card overflow-x-auto px-3 py-3 sm:px-5" tabIndex={0} role="region" aria-label="Papers used">
        <table className="w-full border-collapse">
          <thead><tr><TH>Paper</TH><TH num>Questions</TH><TH num>Marks</TH><TH>Right / wrong</TH><TH>Answer key</TH></tr></thead>
          <tbody>{[...D.papers].reverse().map((p) => (
            <tr key={p.id}><th scope="row" className="px-3 py-2.5 text-left font-normal" style={{ ...cell, minWidth: 220 }}><b>{p.name}</b><span className="block text-sm" style={{ color: MUTED }}>{p.post}</span></th>
              <td className="px-3 py-2.5 text-center tabular-nums" style={cell}>{p.questions}</td><td className="px-3 py-2.5 text-center tabular-nums" style={cell}>{p.marks}</td>
              <td className="whitespace-nowrap px-3 py-2.5" style={cell}>+{p.each} / −{p.wrong}</td><td className="px-3 py-2.5" style={{ ...cell, minWidth: 150 }}>{p.key}</td></tr>
          ))}</tbody>
        </table>
      </div>
      <ul className="m-0 max-w-3xl list-disc space-y-2 pl-5">
        <li>All five papers were read in full. None is missing or unreadable.</li>
        <li>Only one paper is from your own exam. The other four are harder teacher and lecturer papers of the same Board.</li>
        <li>The papers are from five separate years, not five years in a row. The years 2016, 2018 and 2021 are written on the covers by hand. The Lab Assistant and PGT covers show no year.</li>
        <li>Each question was put under one topic by reading it. A few could fit two topics, so a count can differ by one or two.</li>
        <li>The Paramecium and Porifera MCQ files are practice sets, not exam papers. They have no exam year, so they are not counted here.</li>
        <li>The answers of the three lecturer papers were worked out and may contain mistakes.</li>
      </ul>
    </Part>
  )
}
