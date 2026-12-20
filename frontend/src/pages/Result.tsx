import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, fmt, formatDate, formatHMS, LETTERS, type Result } from '../api'
import AnalysisView from '../components/AnalysisView'
import { SubjectBreakdownChart } from '../components/charts'
import { COLORS } from '../components/colors'
import { ErrorBox, Spinner, StatTile } from '../components/ui'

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

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-sm text-slate-500">Result · {result.paper.title}</p>
          <h1 className="text-2xl font-bold">{result.candidate_name}</h1>
          <p className="text-sm text-slate-500">
            Submitted {formatDate(result.submitted_at)}{result.auto_submitted && ' · auto-submitted when time expired'}
          </p>
        </div>
        <div className="no-print flex gap-2">
          <button className="btn-secondary" onClick={() => window.print()}>Download / Print</button>
          <Link className="btn-secondary" to={`/history?name=${encodeURIComponent(result.candidate_name)}`}>My history</Link>
          <Link className="btn-primary" to="/">New test</Link>
        </div>
      </div>

      {/* Hero number + tiles */}
      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="card bg-brand-800 p-5 text-white sm:col-span-2 lg:col-span-1 lg:row-span-2">
          <div className="text-xs font-medium tracking-wide text-brand-100 uppercase">Final score</div>
          <div className="mt-1 text-5xl font-bold tabular-nums">{fmt(result.score)}<span className="text-2xl text-brand-100"> / {result.max_score}</span></div>
          <div className="mt-2 text-sm text-brand-100">{result.percentage}% of maximum marks</div>
          <div className="mt-4 text-xs text-brand-100">Correct − (Wrong × 0.5) = {result.correct} − ({result.wrong} × 0.5)</div>
        </div>
        <StatTile label="Total questions" value={result.total_questions} />
        <StatTile label="Correct" value={<span className="text-good-text">{result.correct}</span>} sub={`+${result.correct} marks`} />
        <StatTile label="Wrong" value={<span className="text-red-700">{result.wrong}</span>} sub={`−${fmt(result.wrong * 0.5)} marks`} />
        <StatTile label="Unanswered" value={result.unanswered} sub="0 marks" />
        <StatTile label="Accuracy" value={`${result.accuracy}%`} sub="correct ÷ attempted" />
        <StatTile label="Time taken" value={formatHMS(result.time_taken_seconds)} sub={`of ${formatHMS(result.paper.duration_minutes * 60)}`} />
      </section>

      {/* Performance chart + table view */}
      <section className="card p-5">
        <h2 className="mb-1 font-semibold">Subject-wise performance</h2>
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
          <h2 className="text-xl font-bold">AI performance analysis</h2>
          <div className="no-print flex items-center gap-2 text-xs text-slate-500">
            {result.analysis_source && (
              <span className={`rounded-full px-2 py-0.5 ${fromOllama ? 'bg-brand-50 text-brand-700' : 'bg-slate-100'}`}>
                {fromOllama ? `Local AI · ${result.analysis_source.replace('ollama:', '')}` : 'Offline rule-based analysis (Ollama not running)'}
              </span>
            )}
            {result.analysis && <button className="btn-secondary py-1 text-xs" disabled={analysing} onClick={() => runAnalysis(true)}>Regenerate</button>}
          </div>
        </div>
        {analysing && <div className="card"><Spinner label="The local AI is analysing your answers… this can take up to a minute on a CPU." /></div>}
        {analysisError && <ErrorBox message={analysisError} />}
        {result.analysis && !analysing && <AnalysisView analysis={result.analysis} />}
      </section>

      {/* Answer review */}
      <section className="card p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold">Answer review</h2>
          <div className="no-print flex flex-wrap gap-1" role="tablist">
            {(['all', 'correct', 'wrong', 'unanswered', 'marked'] as Filter[]).map((f) => (
              <button key={f} role="tab" aria-selected={filter === f} onClick={() => setFilter(f)}
                className={`rounded-md px-2.5 py-1 text-xs font-semibold capitalize ${filter === f ? 'bg-brand-600 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>
                {f === 'marked' ? 'Marked for review' : f}
              </button>
            ))}
          </div>
        </div>
        {rows.length === 0 && <p className="text-sm text-slate-500">No questions in this category.</p>}
        <ol className="space-y-3">
          {rows.map((r) => (
            <li key={r.question_id} className="rounded-lg border border-slate-200 p-3 text-sm">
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
                    <li key={L} className={`rounded px-2 py-1 ${isCorrect ? 'bg-green-50 text-green-900' : isChosen ? 'bg-red-50 text-red-900' : ''}`}>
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
