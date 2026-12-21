import { Fragment, useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api, fmt, formatDate, formatHMS, type HistoryRow } from '../api'
import { ScoreTrendChart } from '../components/charts'
import { EmptyState, ErrorBox, PageHeader, Spinner, StatTile } from '../components/ui'
import { IconChart, IconFile, IconTarget, IconUser } from '../components/icons'
import { NAME_KEY } from './Welcome'

export default function History() {
  const [params, setParams] = useSearchParams()
  const [name, setName] = useState(params.get('name') ?? localStorage.getItem(NAME_KEY) ?? '')
  const [rows, setRows] = useState<HistoryRow[] | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [compare, setCompare] = useState<string[]>([])
  const [open, setOpen] = useState<string | null>(null)

  const load = useCallback(async (n: string) => {
    if (!n.trim()) return
    setLoading(true); setError(''); setCompare([])
    try { setRows(await api.history(n.trim())) } catch (e) { setError((e as Error).message) } finally { setLoading(false) }
  }, [])

  useEffect(() => { if (name) load(name) }, []) // eslint-disable-line react-hooks/exhaustive-deps

  function search(e: React.FormEvent) {
    e.preventDefault()
    setParams({ name: name.trim() })
    load(name)
  }

  const toggleCompare = (id: string) =>
    setCompare((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c.slice(-1), id]))

  const trend = (rows ?? []).map((r, i) => ({
    label: `#${i + 1}`, percentage: r.percentage, score: r.score, max: r.total_questions,
    title: r.paper_title, date: formatDate(r.submitted_at),
  }))
  const best = rows?.length ? Math.max(...rows.map((r) => r.percentage)) : 0
  const avg = rows?.length ? rows.reduce((s, r) => s + r.percentage, 0) / rows.length : 0
  const cmp = (rows ?? []).filter((r) => compare.includes(r.id))

  return (
    <main className="mx-auto max-w-6xl animate-fade-up space-y-6 px-4 py-8">
      <PageHeader eyebrow="Progress" title="Test history" subtitle="Track your scores over time, compare tests and revisit your AI recommendations." />
      <form onSubmit={search} className="card flex flex-wrap items-end gap-3 p-5">
        <div className="min-w-60 flex-1">
          <label className="label" htmlFor="hname">Candidate name</label>
          <input id="hname" className="input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Enter the name you used for your tests" />
        </div>
        <button className="btn-primary" disabled={!name.trim()}>Show history</button>
      </form>

      {loading && <Spinner />}
      {error && <ErrorBox message={error} />}
      {rows && rows.length === 0 && !loading && <EmptyState icon={<IconUser className="h-6 w-6" />} title="No tests yet">No submitted tests were found for this name. Take a test from the home page and it will appear here.</EmptyState>}

      {rows && rows.length > 0 && (
        <>
          <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatTile icon={<IconFile className="h-5 w-5" />} tone="blue" label="Tests taken" value={rows.length} />
            <StatTile icon={<IconChart className="h-5 w-5" />} tone="violet" label="Latest" value={`${rows[rows.length - 1].percentage}%`} sub={rows[rows.length - 1].paper_title} />
            <StatTile icon={<IconTarget className="h-5 w-5" />} tone="green" label="Best" value={`${best}%`} />
            <StatTile icon={<IconChart className="h-5 w-5" />} tone="gold" label="Average" value={`${avg.toFixed(1)}%`} />
          </section>

          {rows.length > 1 && (
            <section className="card p-5">
              <h2 className="mb-1 text-lg font-bold">Score trend</h2>
              <p className="mb-3 text-sm text-slate-500">Percentage of maximum marks in each test, oldest first.</p>
              <ScoreTrendChart data={trend} />
            </section>
          )}

          <section className="card overflow-x-auto p-5">
            <h2 className="mb-1 text-lg font-bold">All attempts</h2>
            <p className="mb-3 text-sm text-slate-500">Tick two tests to compare them side by side.</p>
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="text-xs text-slate-500 uppercase">
                <tr><th className="w-8" /><th className="py-1.5">#</th><th>Test</th><th>Date</th><th className="text-right">Score</th><th className="text-right">%</th><th className="text-right">Accuracy</th><th className="text-right">Time</th><th /></tr>
              </thead>
              <tbody>
                {rows.map((r, i) => (
                  <Fragment key={r.id}>
                    <tr className="border-t border-slate-100 tabular-nums">
                      <td><input type="checkbox" aria-label={`Compare test ${i + 1}`} checked={compare.includes(r.id)} onChange={() => toggleCompare(r.id)} className="accent-brand-600" /></td>
                      <td className="py-2">{i + 1}</td>
                      <td className="font-medium">{r.paper_title}</td>
                      <td className="text-slate-600">{formatDate(r.submitted_at)}</td>
                      <td className="text-right">{fmt(r.score)} / {r.total_questions}</td>
                      <td className="text-right">{r.percentage}%</td>
                      <td className="text-right">{r.accuracy}%</td>
                      <td className="text-right">{formatHMS(r.time_taken_seconds)}</td>
                      <td className="text-right whitespace-nowrap">
                        <button className="mr-3 text-xs font-semibold text-brand-600 hover:underline" onClick={() => setOpen(open === r.id ? null : r.id)}>
                          {open === r.id ? 'Hide' : 'AI tips'}
                        </button>
                        <Link className="text-xs font-semibold text-brand-600 hover:underline" to={`/result/${r.id}`}>Full result</Link>
                      </td>
                    </tr>
                    {open === r.id && (
                      <tr>
                        <td colSpan={9} className="bg-slate-50 p-4">
                          {r.analysis_summary ? (
                            <>
                              <p className="mb-2 text-slate-700">{r.analysis_summary}</p>
                              {r.improvement_topics.length > 0 && (
                                <p className="text-xs text-slate-600"><b>Focus on:</b> {r.improvement_topics.map((t) => t.topic).join(', ')}</p>
                              )}
                            </>
                          ) : <p className="text-slate-500">No AI analysis saved yet – open the full result to generate it.</p>}
                        </td>
                      </tr>
                    )}
                  </Fragment>
                ))}
              </tbody>
            </table>
          </section>

          {cmp.length === 2 && <Comparison a={cmp[0]} b={cmp[1]} />}
        </>
      )}
    </main>
  )
}

function Delta({ value, suffix = '', invert = false }: { value: number; suffix?: string; invert?: boolean }) {
  if (value === 0) return <span className="text-slate-500">no change</span>
  const good = invert ? value < 0 : value > 0
  return <span className={good ? 'text-good-text' : 'text-red-700'}>{good ? '▲' : '▼'} {value > 0 ? '+' : ''}{fmt(value)}{suffix}</span>
}

function Comparison({ a, b }: { a: HistoryRow; b: HistoryRow }) {
  const subjects = Array.from(new Set([...a.subjects, ...b.subjects].map((s) => s.subject))).sort()
  const metric = (label: string, x: number, y: number, suffix = '', invert = false) => (
    <tr className="border-t border-slate-100 tabular-nums">
      <td className="py-1.5 font-medium">{label}</td><td className="text-right">{fmt(x)}{suffix}</td><td className="text-right">{fmt(y)}{suffix}</td>
      <td className="text-right"><Delta value={Math.round((y - x) * 10) / 10} suffix={suffix} invert={invert} /></td>
    </tr>
  )
  return (
    <section className="card overflow-x-auto p-5">
      <h2 className="mb-3 text-lg font-bold">Comparison</h2>
      <table className="w-full min-w-[520px] text-left text-sm">
        <thead className="text-xs text-slate-500 uppercase">
          <tr><th className="py-1.5">Metric</th><th className="text-right">{a.paper_title}<br /><span className="normal-case">{formatDate(a.submitted_at)}</span></th><th className="text-right">{b.paper_title}<br /><span className="normal-case">{formatDate(b.submitted_at)}</span></th><th className="text-right">Change</th></tr>
        </thead>
        <tbody>
          {metric('Percentage', a.percentage, b.percentage, '%')}
          {metric('Accuracy', a.accuracy, b.accuracy, '%')}
          {metric('Correct', a.correct, b.correct)}
          {metric('Wrong', a.wrong, b.wrong, '', true)}
          {metric('Unanswered', a.unanswered, b.unanswered, '', true)}
          {subjects.map((s) => {
            const x = a.subjects.find((v) => v.subject === s)
            const y = b.subjects.find((v) => v.subject === s)
            return (
              <tr key={s} className="border-t border-slate-100 tabular-nums">
                <td className="py-1.5">{s} mastery</td>
                <td className="text-right">{x ? `${x.mastery}%` : '–'}</td>
                <td className="text-right">{y ? `${y.mastery}%` : '–'}</td>
                <td className="text-right">{x && y ? <Delta value={Math.round((y.mastery - x.mastery) * 10) / 10} suffix="%" /> : '–'}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </section>
  )
}
