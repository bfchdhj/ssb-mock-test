import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, fmt, formatDate, formatHMS, LETTERS, type Result } from '../api'
import AnalysisView from '../components/AnalysisView'
import { SubjectBreakdownChart } from '../components/charts'
import { COLORS } from '../components/colors'
import { ErrorBox, PageHeader, ScoreRing, Spinner, StatTile } from '../components/ui'
import { IconChart, IconCheck, IconClock, IconList, IconMinus, IconPrinter, IconRefresh, IconSparkle, IconTarget, IconX } from '../components/icons'

type Filter = 'all' | 'correct' | 'wrong' | 'unanswered' | 'marked'

export default function ResultPage() {
  const { attemptId = '' } = useParams()
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState('')
  const [analysing, setAnalysing] = useState(false)
  const [analysisError, setAnalysisError] = useState('')
  const [filter, setFilter] = useState<Filter>('wrong')
  const requested = useRef(false)

  const runAnalysis = useCallback(async (regenerate: boolean) => {
    setAnalysing(true)
    setAnalysisError('')
    try {
      const a = await api.analysis(attemptId, regenerate)
      setResult((r) => r && { ...r, analysis: a.analysis, analysis_source: a.source, analysis_created_at: a.created_at })
    } catch (e) {
      setAnalysisError((e as Error).message)
    } finally {
      setAnalysing(false)
    }
  }, [attemptId])

  useEffect(() => {
    api.result(attemptId).then((r) => {
      setResult(r)
      if (!r.analysis && !requested.current) { requested.current = true; runAnalysis(false) }
    }).catch((e) => setError(e.message))
  }, [attemptId, runAnalysis])

  if (error) return <main className="mx-auto max-w-xl p-6"><ErrorBox message={error} /></main>
  if (!result) return <Spinner label="Calculating your result…" />

  const rows = result.review.filter((r) => filter === 'all' || (filter === 'marked' ? r.marked : r.outcome === filter))
  const fromOllama = result.analysis_source?.startsWith('ollama')
  const band =
    result.percentage >= 75 ? { label: 'Excellent', cls: 'bg-emerald-400/15 text-emerald-200 ring-1 ring-emerald-300/30' }
    : result.percentage >= 55 ? { label: 'Good', cls: 'bg-sky-400/15 text-sky-200 ring-1 ring-sky-300/30' }
    : result.percentage >= 35 ? { label: 'Average – keep going', cls: 'bg-amber-400/15 text-amber-200 ring-1 ring-amber-300/30' }
    : { label: 'Needs work', cls: 'bg-red-400/15 text-red-200 ring-1 ring-red-300/30' }

  return (
    <main className="mx-auto max-w-6xl animate-fade-up space-y-6 px-4 py-8">
      <PageHeader
        eyebrow={`Result · ${result.paper.title}`}
        title={result.candidate_name}
        subtitle={<>Submitted {formatDate(result.submitted_at)}{result.auto_submitted && ' · auto-submitted when time expired'}</>}
        actions={<>
          <button className="btn-secondary" onClick={() => window.print()}><IconPrinter className="h-4 w-4" /> Download / Print</button>
          <Link className="btn-secondary" to={`/history?name=${encodeURIComponent(result.candidate_name)}`}><IconChart className="h-4 w-4" /> My history</Link>
          <Link className="btn-primary" to="/">New test</Link>
        </>}
      />

      {/* Hero score */}
      <section className="grid gap-4 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)]">
        <div className="relative overflow-hidden rounded-3xl bg-navy-900 p-6 text-white shadow-(--shadow-lift) sm:p-8">
          <div aria-hidden className="pointer-events-none absolute inset-0 bg-[radial-gradient(500px_260px_at_0%_0%,rgb(58_104_216/0.4),transparent_70%),radial-gradient(400px_200px_at_100%_100%,rgb(212_167_44/0.18),transparent_70%)]" />
          <div className="relative flex flex-col items-center gap-6 sm:flex-row sm:items-center">
            <ScoreRing value={result.percentage}>
              <div>
                <div className="font-display text-4xl font-extrabold tabular-nums">{fmt(result.score)}</div>
                <div className="text-xs text-slate-300">out of {result.max_score}</div>
              </div>
            </ScoreRing>
            <div className="text-center sm:text-left">
              <div className="eyebrow text-gold-300">Final score</div>
              <div className="mt-1 font-display text-3xl font-extrabold">{result.percentage}%</div>
              <span className={`chip mt-2 ${band.cls}`}>{band.label}</span>
              <p className="mt-4 text-sm text-slate-300">
                Correct − (Wrong × 0.5) = {result.correct} − ({result.wrong} × 0.5) = <b className="text-white">{fmt(result.score)}</b>
              </p>
            </div>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-2 xl:grid-cols-3">
          <StatTile icon={<IconList className="h-5 w-5" />} tone="blue" label="Total questions" value={result.total_questions} />
          <StatTile icon={<IconCheck className="h-5 w-5" />} tone="green" label="Correct" value={result.correct} sub={`+${result.correct} marks`} />
          <StatTile icon={<IconX className="h-5 w-5" />} tone="red" label="Wrong" value={result.wrong} sub={`−${fmt(result.wrong * 0.5)} marks`} />
          <StatTile icon={<IconMinus className="h-5 w-5" />} tone="slate" label="Unanswered" value={result.unanswered} sub="0 marks" />
          <StatTile icon={<IconTarget className="h-5 w-5" />} tone="gold" label="Accuracy" value={`${result.accuracy}%`} sub="correct ÷ attempted" />
          <StatTile icon={<IconClock className="h-5 w-5" />} tone="violet" label="Time taken" value={formatHMS(result.time_taken_seconds)} sub={`of ${formatHMS(result.paper.duration_minutes * 60)}`} />
        </div>
      </section>

      {/* Performance chart + table view */}
      <section className="card p-5">
        <h2 className="mb-1 text-lg font-bold">Subject-wise performance</h2>
        <p className="mb-3 text-sm text-slate-500">Questions per subject, split by outcome.</p>
        <SubjectBreakdownChart subjects={result.subjects} />
        <details className="mt-3">
          <summary className="cursor-pointer text-sm font-medium text-brand-600">Show as table</summary>
          <div className="mt-2 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs text-slate-500 uppercase"><tr><th className="py-1.5">Subject</th><th className="text-right">Qs</th><th className="text-right">Correct</th><th className="text-right">Wrong</th><th className="text-right">Unanswered</th><th className="text-right">Score</th><th className="text-right">Accuracy</th></tr></thead>
              <tbody>
                {result.subjects.map((s) => (
                  <tr key={s.subject} className="border-t border-slate-100 tabular-nums">
                    <td className="py-1.5 font-medium">{s.subject}</td><td className="text-right">{s.total}</td><td className="text-right">{s.correct}</td>
                    <td className="text-right">{s.wrong}</td><td className="text-right">{s.unanswered}</td><td className="text-right">{fmt(s.score)}</td><td className="text-right">{s.accuracy}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>

      {/* AI analysis */}
      <section className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="flex items-center gap-2 text-xl font-bold"><span className="grid h-8 w-8 place-items-center rounded-lg bg-navy-900 text-gold-300"><IconSparkle className="h-4 w-4" /></span>AI performance analysis</h2>
          <div className="no-print flex items-center gap-2 text-xs text-slate-500">
            {result.analysis_source && (
              <span className={`rounded-full px-2 py-0.5 ${fromOllama ? 'bg-brand-50 text-brand-700' : 'bg-slate-100'}`}>
                {fromOllama ? `Local AI · ${result.analysis_source.replace('ollama:', '')}` : 'Offline rule-based analysis (Ollama not running)'}
              </span>
            )}
            {result.analysis && <button className="btn-secondary py-1.5 text-xs" disabled={analysing} onClick={() => runAnalysis(true)}><IconRefresh className="h-3.5 w-3.5" /> Regenerate</button>}
          </div>
        </div>
        {analysing && <div className="card"><Spinner label="The local AI is analysing your answers… this can take up to a minute on a CPU." /></div>}
        {analysisError && <ErrorBox message={analysisError} />}
        {result.analysis && !analysing && <AnalysisView analysis={result.analysis} />}
      </section>

      {/* Answer review */}
      <section className="card p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold">Answer review</h2>
          <div className="no-print flex flex-wrap gap-1" role="tablist">
            {(['all', 'correct', 'wrong', 'unanswered', 'marked'] as Filter[]).map((f) => (
              <button key={f} role="tab" aria-selected={filter === f} onClick={() => setFilter(f)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold capitalize transition ${filter === f ? 'bg-navy-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>
                {f === 'marked' ? 'Marked for review' : f}
              </button>
            ))}
          </div>
        </div>
        {rows.length === 0 && <p className="text-sm text-slate-500">No questions in this category.</p>}
        <ol className="space-y-3">
          {rows.map((r) => (
            <li key={r.question_id} className="rounded-xl border border-slate-200 p-4 text-sm">
              <div className="mb-1 flex flex-wrap items-center gap-2">
                <Outcome outcome={r.outcome} />
                <span className="text-xs text-slate-500">{r.subject} · {r.topic}</span>
                {r.marked && <span className="text-xs text-violet-700">⚑ marked</span>}
                <span className="ml-auto text-xs font-semibold tabular-nums">{r.marks > 0 ? '+' : ''}{r.marks}</span>
              </div>
              <p className="font-medium whitespace-pre-line">{r.number}. {r.text}</p>
              <ul className="mt-2 grid gap-1 sm:grid-cols-2">
                {r.options.map((o, i) => {
                  const L = LETTERS[i]
                  const isCorrect = L === r.correct_option
                  const isChosen = L === r.selected
                  return (
                    <li key={L} className={`rounded-lg px-2.5 py-1.5 ${isCorrect ? 'bg-green-50 text-green-900' : isChosen ? 'bg-red-50 text-red-900' : ''}`}>
                      <b>{L}.</b> {o} {isCorrect && '✓ correct'} {isChosen && !isCorrect && '✗ your answer'} {isChosen && isCorrect && '(your answer)'}
                    </li>
                  )
                })}
              </ul>
            </li>
          ))}
        </ol>
      </section>
    </main>
  )
}

function Outcome({ outcome }: { outcome: 'correct' | 'wrong' | 'unanswered' }) {
  const map = {
    correct: { icon: '✓', label: 'Correct', color: COLORS.correct },
    wrong: { icon: '✗', label: 'Wrong', color: COLORS.wrong },
    unanswered: { icon: '–', label: 'Unanswered', color: '#666666' },
  }[outcome]
  return (
    <span className="inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-semibold" style={{ borderColor: map.color, color: outcome === 'correct' ? '#006c10' : outcome === 'wrong' ? '#b42324' : '#444' }}>
      {map.icon} {map.label}
    </span>
  )
}
