import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, fmt, formatDate, formatHMS, LETTERS, type Result } from '../api'
import AnalysisView from '../components/AnalysisView'
import { SubjectBreakdownChart } from '../components/charts'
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
    <main className="mx-auto max-w-5xl px-6 py-10 space-y-8">

      {/* ── Header ──────────────────────────────────────── */}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="text-sm font-semibold mb-1" style={{ color: '#4d5078' }}>
            Result · {result.paper.title}
          </div>
          <h1
            className="m-0"
            style={{ fontFamily: "'Unbounded','Arial Black',sans-serif", fontWeight: 800, fontSize: 'clamp(28px,3.5vw,42px)', color: '#14143a', letterSpacing: '-0.02em' }}
          >
            {result.candidate_name}
          </h1>
          <p className="mt-1 text-sm" style={{ color: '#4d5078' }}>
            Submitted {formatDate(result.submitted_at)}{result.auto_submitted && ' · auto-submitted when time expired'}
          </p>
        </div>
        <div className="no-print flex flex-wrap gap-2">
          <button className="btn-secondary" onClick={() => window.print()}>Print / Save PDF</button>
          <Link className="btn-secondary" to={`/history?name=${encodeURIComponent(result.candidate_name)}`}>My history</Link>
          <Link
            className="inline-flex items-center gap-2 font-semibold"
            to="/"
            style={{ minHeight: 44, padding: '0 20px', borderRadius: 22, background: '#2036d6', color: '#fff', textDecoration: 'none', fontSize: 15 }}
          >
            New test →
          </Link>
        </div>
      </div>

      {/* ── Score hero + stat tiles ───────────────────── */}
      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {/* Big score card */}
        <div
          className="p-7 sm:col-span-2 lg:col-span-1 lg:row-span-2"
          style={{ borderRadius: 24, background: '#14143a', color: '#fff' }}
        >
          <div className="text-xs font-bold tracking-widest uppercase" style={{ color: '#ffc21a', fontFamily: "'Figtree',sans-serif" }}>Final Score</div>
          <div
            className="mt-3 tabular-nums leading-none"
            style={{ fontFamily: "'Unbounded','Arial Black',sans-serif", fontWeight: 800, fontSize: 'clamp(48px,5vw,64px)', color: '#ffc21a' }}
          >
            {fmt(result.score)}
            <span style={{ fontSize: '0.42em', fontWeight: 600, color: 'rgba(255,255,255,.5)' }}> / {result.max_score}</span>
          </div>
          <div className="mt-3 text-sm font-semibold" style={{ color: 'rgba(255,255,255,.65)' }}>{result.percentage}% of maximum marks</div>
          <div
            className="mt-5 px-4 py-3 text-xs font-mono"
            style={{ borderRadius: 14, background: 'rgba(255,255,255,.08)', color: 'rgba(255,255,255,.5)' }}
          >
            ({result.correct} × 1.5) − ({result.wrong} × 0.5)
          </div>
        </div>

        <StatTile label="Total questions" value={result.total_questions} />
        <StatTile label="Correct"    value={<span style={{ color: '#059669' }}>{result.correct}</span>}  sub={`+${fmt(result.correct * 1.5)} marks`} />
        <StatTile label="Wrong"      value={<span style={{ color: '#dc2626' }}>{result.wrong}</span>}    sub={`−${fmt(result.wrong * 0.5)} marks`} />
        <StatTile label="Unanswered" value={result.unanswered}  sub="0 marks" />
        <StatTile label="Accuracy"   value={`${result.accuracy}%`} sub="correct ÷ attempted" />
        <StatTile label="Time taken" value={formatHMS(result.time_taken_seconds)} sub={`of ${formatHMS(result.paper.duration_minutes * 60)}`} />
      </section>

      {/* ── Chart ─────────────────────────────────────── */}
      <section className="card p-7">
        <h2 className="m-0 mb-1 font-bold" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20, color: '#14143a' }}>
          Subject-wise performance
        </h2>
        <p className="mb-5 text-sm" style={{ color: '#4d5078' }}>Questions per subject, split by outcome.</p>
        <SubjectBreakdownChart subjects={result.subjects} />
        <details className="mt-4">
          <summary className="cursor-pointer text-sm font-semibold select-none" style={{ color: '#2036d6' }}>Show as table ↓</summary>
          <div className="mt-3 overflow-x-auto" style={{ borderRadius: 16, border: '1px solid #e2e5f7' }}>
            <table className="w-full text-left text-sm">
              <thead style={{ background: '#f7f8fd' }}>
                <tr>
                  {['Subject','Qs','Correct','Wrong','Unanswered','Score','Accuracy'].map((h, i) => (
                    <th key={h} className="py-3 text-xs font-bold tracking-wider uppercase" style={{ padding: '12px 16px', color: '#4d5078', textAlign: i === 0 ? 'left' : 'right' }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.subjects.map((s) => (
                  <tr key={s.subject} style={{ borderTop: '1px solid #e2e5f7' }}>
                    <td className="font-semibold" style={{ padding: '12px 16px', color: '#14143a' }}>{s.subject}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', color: '#4d5078' }}>{s.total}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', color: '#059669', fontWeight: 600 }}>{s.correct}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', color: '#dc2626', fontWeight: 600 }}>{s.wrong}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', color: '#4d5078' }}>{s.unanswered}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', fontWeight: 700, color: '#14143a' }}>{fmt(s.score)}</td>
                    <td style={{ padding: '12px 16px', textAlign: 'right', color: '#2036d6', fontWeight: 700 }}>{s.accuracy}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>

      {/* ── AI analysis ───────────────────────────────── */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2
            className="m-0"
            style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 22, color: '#14143a' }}
          >
            AI analysis
          </h2>
          <div className="no-print flex items-center gap-2">
            {result.analysis_source && (
              <span
                className="text-xs font-semibold px-3 py-1"
                style={{
                  borderRadius: 20,
                  border: '1px solid',
                  borderColor: fromOllama ? '#b2bcee' : '#c6cbe6',
                  background: fromOllama ? '#eef1fb' : '#f7f8fd',
                  color: fromOllama ? '#2036d6' : '#4d5078',
                }}
              >
                {fromOllama ? `✦ Local AI · ${result.analysis_source.replace('ollama:', '')}` : 'Rule-based analysis'}
              </span>
            )}
            {result.analysis && (
              <button className="btn-secondary" style={{ minHeight: 36, padding: '0 16px', borderRadius: 18, fontSize: 13 }} disabled={analysing} onClick={() => runAnalysis(true)}>
                Regenerate ↺
              </button>
            )}
          </div>
        </div>
        {analysing && <div className="card"><Spinner label="The local AI is analysing your answers… this can take up to a minute on a CPU." /></div>}
        {analysisError && <ErrorBox message={analysisError} />}
        {result.analysis && !analysing && <AnalysisView analysis={result.analysis} />}
      </section>

      {/* ── Answer review ─────────────────────────────── */}
      <section className="card p-7">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <h2 className="m-0 font-bold" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20, color: '#14143a' }}>
            Answer review
          </h2>
          <div className="no-print flex flex-wrap gap-1.5" role="tablist">
            {(['all', 'correct', 'wrong', 'unanswered', 'marked'] as Filter[]).map((f) => (
              <button
                key={f}
                role="tab"
                aria-selected={filter === f}
                onClick={() => setFilter(f)}
                className="text-xs font-semibold capitalize px-3 py-1.5 transition-all duration-150"
                style={{
                  borderRadius: 20,
                  border: '2px solid',
                  borderColor: filter === f ? '#14143a' : '#c6cbe6',
                  background: filter === f ? '#14143a' : 'transparent',
                  color: filter === f ? '#ffc21a' : '#4d5078',
                }}
              >
                {f === 'marked' ? 'Marked' : f}
              </button>
            ))}
          </div>
        </div>
        {rows.length === 0 && <p className="text-sm py-6 text-center" style={{ color: '#4d5078' }}>No questions in this category.</p>}
        <ol className="space-y-3">
          {rows.map((r) => (
            <li key={r.question_id} className="p-5 text-sm" style={{ borderRadius: 18, border: '1px solid #e2e5f7' }}>
              <div className="mb-2 flex flex-wrap items-center gap-2">
                <Outcome outcome={r.outcome} />
                <span className="text-xs" style={{ color: '#4d5078' }}>{r.subject} · {r.topic}</span>
                {r.marked && <span className="text-xs font-semibold" style={{ color: '#c05000' }}>⚑ marked</span>}
                <span
                  className="ml-auto text-xs font-black tabular-nums"
                  style={{ color: r.marks > 0 ? '#059669' : r.marks < 0 ? '#dc2626' : '#4d5078', fontFamily: "'Unbounded',sans-serif" }}
                >
                  {r.marks > 0 ? '+' : ''}{r.marks}
                </span>
              </div>
              <p className="font-semibold whitespace-pre-line" style={{ color: '#14143a', fontSize: 15 }}>{r.number}. {r.text}</p>
              <ul className="mt-3 grid gap-1.5 sm:grid-cols-2">
                {r.options.map((o, i) => {
                  const L = LETTERS[i]
                  const isCorrect = L === r.correct_option
                  const isChosen  = L === r.selected
                  return (
                    <li
                      key={L}
                      className="px-3 py-2 text-sm"
                      style={{
                        borderRadius: 12,
                        border: `2px solid ${isCorrect ? '#6ee7b7' : isChosen ? '#fca5a5' : '#e2e5f7'}`,
                        background: isCorrect ? '#ecfdf5' : isChosen ? '#fef2f2' : '#fafbff',
                        color: isCorrect ? '#065f46' : isChosen ? '#991b1b' : '#4d5078',
                      }}
                    >
                      <b>{L}.</b> {o}{' '}
                      {isCorrect && <span className="font-bold">✓ correct</span>}
                      {isChosen && !isCorrect && <span className="font-bold">✗ your answer</span>}
                      {isChosen && isCorrect && <span className="font-semibold">(your answer)</span>}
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
    correct:    { icon: '✓', label: 'Correct',    bg: '#ecfdf5', color: '#065f46', border: '#6ee7b7' },
    wrong:      { icon: '✗', label: 'Wrong',       bg: '#fef2f2', color: '#991b1b', border: '#fca5a5' },
    unanswered: { icon: '–', label: 'Unanswered',  bg: '#f7f8fd', color: '#4d5078', border: '#c6cbe6' },
  }[outcome]
  return (
    <span
      className="inline-flex items-center gap-1 px-2.5 py-0.5 text-xs font-bold"
      style={{ borderRadius: 20, border: `1px solid ${map.border}`, background: map.bg, color: map.color }}
    >
      {map.icon} {map.label}
    </span>
  )
}
