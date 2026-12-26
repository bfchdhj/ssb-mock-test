import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, api, formatHMS, LETTERS, type AttemptState, type Letter, type Work } from '../api'
import Modal from '../components/Modal'
import { ErrorBox, Spinner } from '../components/ui'

const PER_PAGE = 8
const WARNING_SECONDS = 5 * 60
type SaveStatus = 'idle' | 'saving' | 'saved' | 'offline'

const backupKey = (id: string) => `ssb-attempt-${id}`

export default function Exam() {
  const { attemptId = '' } = useParams()
  const navigate = useNavigate()

  const [attempt, setAttempt] = useState<AttemptState | null>(null)
  const [loadError, setLoadError] = useState('')
  const [answers, setAnswers] = useState<Record<string, Letter>>({})
  const [marked, setMarked] = useState<number[]>([])
  const [page, setPage] = useState(0)
  const [remaining, setRemaining] = useState<number | null>(null)
  const [saveStatus, setSaveStatus] = useState<SaveStatus>('idle')
  const [dirty, setDirty] = useState(0)
  const [showPreview, setShowPreview] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [showWarning, setShowWarning] = useState(false)
  const [submitting, setSubmitting] = useState<false | 'manual' | 'auto'>(false)
  const [submitError, setSubmitError] = useState('')

  const offsetRef = useRef(0)
  const warnedRef = useRef(false)
  const submittingRef = useRef(false)
  const autoFiredRef = useRef(false)
  const latest = useRef<Work>({ answers: {}, marked: [], times: {} })
  useLayoutEffect(() => { latest.current = { ...latest.current, answers, marked } }, [answers, marked])

  // Time per question. Eight questions share a page, so the time since the last action goes to the
  // question that is answered next; what is left over on a page is shared by its unanswered questions.
  const clockRef = useRef(0)
  const pageIdsRef = useRef<number[]>([])
  const creditTime = useCallback((qid?: number) => {
    const now = Date.now()
    const seconds = clockRef.current ? Math.max(0, (now - clockRef.current) / 1000) : 0
    clockRef.current = now
    const { times, answers: a } = latest.current
    const open = pageIdsRef.current.filter((id) => !a[id])
    const ids = qid ? [qid] : open.length ? open : pageIdsRef.current
    for (const id of ids) times[id] = Math.round(((times[id] ?? 0) + seconds / ids.length) * 10) / 10
  }, [])

  const goToResult = useCallback(() => {
    localStorage.removeItem(backupKey(attemptId))
    navigate(`/result/${attemptId}`, { replace: true })
  }, [attemptId, navigate])

  useEffect(() => {
    api.attempt(attemptId).then((a) => {
      if (a.status === 'submitted') return goToResult()
      offsetRef.current = a.server_time_ts - Date.now()
      let restored: Work = { answers: a.answers, marked: a.marked, times: a.times }
      try {
        const local = localStorage.getItem(backupKey(attemptId))
        if (local) { restored = JSON.parse(local); setDirty(1) }
      } catch { /* ignore */ }
      setAnswers(restored.answers ?? {})
      setMarked(restored.marked ?? [])
      latest.current = { answers: restored.answers ?? {}, marked: restored.marked ?? [], times: restored.times ?? {} }
      clockRef.current = Date.now()
      setAttempt(a)
    }).catch((e) => setLoadError(e.message))
  }, [attemptId, goToResult])

  const submit = useCallback(async (auto: boolean) => {
    if (submittingRef.current) return
    submittingRef.current = true
    setSubmitting(auto ? 'auto' : 'manual')
    setSubmitError('')
    creditTime()
    for (let tries = 0; tries < (auto ? 4 : 1); tries++) {
      try {
        await api.submit(attemptId, latest.current, auto)
        return goToResult()
      } catch (e) {
        if (e instanceof ApiError && e.status < 500) return goToResult()
        if (tries < 3 && auto) await new Promise((r) => setTimeout(r, 1500 * (tries + 1)))
        else setSubmitError((e as Error).message)
      }
    }
    submittingRef.current = false
    setSubmitting(false)
  }, [attemptId, goToResult, creditTime])

  useEffect(() => {
    if (!attempt) return
    const tick = () => {
      const secs = Math.ceil((attempt.deadline_ts - (Date.now() + offsetRef.current)) / 1000)
      setRemaining(Math.max(0, secs))
      if (secs <= WARNING_SECONDS && secs > 0 && !warnedRef.current) {
        warnedRef.current = true; setShowWarning(true)
      }
      if (secs <= 0 && !autoFiredRef.current) {
        autoFiredRef.current = true; submit(true)
      }
    }
    tick()
    const id = window.setInterval(tick, 500)
    return () => window.clearInterval(id)
  }, [attempt, submit])

  useEffect(() => {
    if (!attempt || !dirty || submittingRef.current) return
    localStorage.setItem(backupKey(attemptId), JSON.stringify(latest.current))
    setSaveStatus('saving')
    const t = window.setTimeout(async () => {
      try {
        await api.saveAnswers(attemptId, latest.current)
        setSaveStatus('saved')
      } catch (e) {
        if (e instanceof ApiError && e.status === 409) return goToResult()
        setSaveStatus('offline')
        window.setTimeout(() => setDirty((d) => d + 1), 5000)
      }
    }, 700)
    return () => window.clearTimeout(t)
  }, [dirty, attempt, attemptId, goToResult])

  useEffect(() => {
    const handler = (e: BeforeUnloadEvent) => { if (!submittingRef.current) e.preventDefault() }
    window.addEventListener('beforeunload', handler)
    return () => window.removeEventListener('beforeunload', handler)
  }, [])

  const questions = useMemo(() => attempt?.questions ?? [], [attempt])
  const pageCount = Math.max(1, Math.ceil(questions.length / PER_PAGE))
  const pageQuestions = questions.slice(page * PER_PAGE, page * PER_PAGE + PER_PAGE)
  useLayoutEffect(() => { pageIdsRef.current = questions.slice(page * PER_PAGE, (page + 1) * PER_PAGE).map((q) => q.id) }, [questions, page])
  const answeredCount = questions.filter((q) => answers[q.id]).length
  const locked = !!submitting

  function choose(qid: number, letter: Letter | null) {
    if (locked) return
    creditTime(qid)
    setAnswers((prev) => {
      const next = { ...prev }
      if (letter) next[qid] = letter; else delete next[qid]
      return next
    })
    setDirty((d) => d + 1)
  }

  function toggleMark(qid: number) {
    if (locked) return
    creditTime(qid)
    setMarked((prev) => (prev.includes(qid) ? prev.filter((x) => x !== qid) : [...prev, qid]))
    setDirty((d) => d + 1)
  }

  function changePage(p: number, focusQuestion?: number) {
    creditTime()
    setPage(p)
    setShowPreview(false)
    requestAnimationFrame(() => {
      if (focusQuestion) document.getElementById(`q-${focusQuestion}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
      else window.scrollTo({ top: 0, behavior: 'smooth' })
    })
  }

  if (loadError) return <main className="mx-auto max-w-xl p-6"><ErrorBox message={loadError} /></main>
  if (!attempt || remaining === null) return <Spinner label="Loading your test…" />

  const lowTime = remaining <= WARNING_SECONDS
  const isLastPage = page === pageCount - 1

  return (
    <div className="pb-28" style={{ background: '#eef1fb', minHeight: '100vh' }}>

      {/* ── Sticky header ─────────────────────────────────── */}
      <header
        className="sticky top-0 z-30"
        style={{
          background: lowTime ? '#dc2626' : '#14143a',
          borderBottom: '1px solid rgba(255,255,255,.1)',
        }}
      >
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-5 py-3">
          <div className="min-w-0">
            <div className="truncate font-bold text-white" style={{ fontSize: 15 }}>{attempt.paper.title}</div>
            <div className="truncate text-xs mt-0.5" style={{ color: 'rgba(255,255,255,.55)' }}>
              {attempt.candidate_name} ·{' '}
              <span style={{ color: 'rgba(255,255,255,.85)', fontWeight: 600 }}>{answeredCount}/{questions.length}</span> answered ·{' '}
              <span aria-live="polite">
                {saveStatus === 'saving'  && <span>Saving…</span>}
                {saveStatus === 'saved'   && <span style={{ color: '#6ee7b7' }}>✓ Saved</span>}
                {saveStatus === 'offline' && <span style={{ color: '#fbbf24' }}>Offline – saved on device</span>}
              </span>
            </div>
          </div>
          <div
            role="timer"
            aria-label={`Time remaining ${formatHMS(remaining)}`}
            className="font-mono font-black tabular-nums"
            style={{
              fontSize: 'clamp(20px,2.5vw,28px)',
              color: lowTime ? '#fff' : '#ffc21a',
              fontFamily: "'Unbounded','Arial Black',sans-serif",
              letterSpacing: '-0.01em',
            }}
          >
            {formatHMS(remaining)}
          </div>
        </div>
        {lowTime && remaining > 0 && (
          <div className="py-1.5 text-center text-xs font-semibold text-white/80" style={{ background: 'rgba(0,0,0,.2)' }} role="alert">
            ⚠ Less than 5 minutes remaining — test submits automatically at 00:00:00
          </div>
        )}
      </header>

      {/* ── Questions ─────────────────────────────────────── */}
      <main className="mx-auto max-w-5xl px-4 py-6 space-y-4">
        <div className="flex items-center justify-between text-xs font-semibold" style={{ color: '#4d5078' }}>
          <span>Page {page + 1} of {pageCount}</span>
          <span>Questions {page * PER_PAGE + 1}–{page * PER_PAGE + pageQuestions.length} of {questions.length}</span>
        </div>

        {pageQuestions.map((q) => {
          const selected = answers[q.id]
          const isMarked = marked.includes(q.id)
          return (
            <fieldset
              key={q.id}
              id={`q-${q.number}`}
              className="card scroll-mt-24 p-6"
              style={{ outline: isMarked ? '2px solid #ff8a3d' : 'none', outlineOffset: 2 }}
              disabled={locked}
            >
              <legend className="sr-only">Question {q.number}</legend>
              <div className="mb-4 flex flex-wrap items-start justify-between gap-2">
                <p className="flex-1 font-semibold whitespace-pre-line leading-relaxed" style={{ color: '#14143a', fontSize: 17 }}>
                  <span
                    className="mr-3 inline-grid place-items-center text-white text-xs font-black"
                    style={{
                      width: 30, height: 30, borderRadius: 8,
                      background: '#14143a',
                      fontFamily: "'Unbounded',sans-serif",
                      flexShrink: 0,
                      verticalAlign: 'middle',
                    }}
                  >
                    {q.number}
                  </span>
                  {q.text}
                </p>
                <span
                  className="text-xs font-semibold px-3 py-1"
                  style={{ borderRadius: 20, background: '#eef1fb', color: '#2036d6', border: '1px solid #b2bcee', flexShrink: 0 }}
                >
                  {q.subject}
                </span>
              </div>

              <div className="grid gap-2 sm:grid-cols-2">
                {q.options.map((opt, i) => {
                  const letter = LETTERS[i]
                  const active = selected === letter
                  return (
                    <label
                      key={letter}
                      className="flex cursor-pointer items-start gap-3 p-4 transition-all duration-150"
                      style={{
                        borderRadius: 16,
                        border: `2px solid ${active ? '#2036d6' : '#e2e5f7'}`,
                        background: active ? '#eef1fb' : '#fafbff',
                        fontSize: 16,
                      }}
                    >
                      <input type="radio" className="sr-only" name={`q-${q.id}`} checked={active} onChange={() => choose(q.id, letter)} />
                      <span
                        className="grid place-items-center shrink-0 text-xs font-black"
                        style={{
                          width: 28, height: 28, borderRadius: '50%',
                          border: `2px solid ${active ? '#2036d6' : '#c6cbe6'}`,
                          background: active ? '#2036d6' : 'transparent',
                          color: active ? '#fff' : '#4d5078',
                          fontFamily: "'Unbounded',sans-serif",
                        }}
                      >
                        {letter}
                      </span>
                      <span className="pt-0.5" style={{ color: '#14143a' }}>{opt}</span>
                    </label>
                  )
                })}
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => toggleMark(q.id)}
                  className="text-sm font-semibold px-4 py-1.5 transition-all duration-150"
                  style={{
                    borderRadius: 20,
                    border: `2px solid ${isMarked ? '#ff8a3d' : '#c6cbe6'}`,
                    background: isMarked ? '#fff4ee' : 'transparent',
                    color: isMarked ? '#c05000' : '#4d5078',
                  }}
                  aria-pressed={isMarked}
                >
                  ⚑ {isMarked ? 'Marked for review' : 'Mark for review'}
                </button>
                {selected && (
                  <button
                    type="button"
                    onClick={() => choose(q.id, null)}
                    className="text-sm font-medium px-4 py-1.5 transition-colors"
                    style={{ borderRadius: 20, border: '2px solid #c6cbe6', background: 'transparent', color: '#4d5078' }}
                  >
                    Clear response
                  </button>
                )}
              </div>
            </fieldset>
          )
        })}
      </main>

      {/* ── Bottom nav ────────────────────────────────────── */}
      <nav
        className="fixed inset-x-0 bottom-0 z-30"
        style={{ background: '#fff', borderTop: '1px solid #e2e5f7', boxShadow: '0 -4px 20px rgba(20,20,58,.06)' }}
        aria-label="Question navigation"
      >
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-2 whitespace-nowrap px-4 py-3 max-sm:[&>button]:!px-3.5">
          <button className="btn-secondary" disabled={page === 0 || locked} onClick={() => changePage(page - 1)}>← Previous</button>
          <button className="btn-secondary" disabled={locked} onClick={() => setShowPreview(true)}>Preview</button>
          {isLastPage
            ? <button className="btn-success" disabled={locked} onClick={() => setShowConfirm(true)}>Submit Test ✓</button>
            : <button className="btn-primary" disabled={locked} onClick={() => changePage(page + 1)} style={{ minHeight: 44, padding: '0 24px', borderRadius: 22 }}>Next →</button>
          }
        </div>
      </nav>

      {/* ── Preview modal ─────────────────────────────────── */}
      <Modal open={showPreview} title="Question overview" onClose={() => setShowPreview(false)} wide>
        <div className="mb-5 flex flex-wrap gap-3 text-xs font-semibold" style={{ color: '#4d5078' }}>
          <Legend bg="#14143a" color="#fff" label={`Answered (${answeredCount})`} />
          <Legend bg="#eef1fb" color="#14143a" label={`Not answered (${questions.length - answeredCount})`} />
          <Legend bg="#fff4ee" color="#c05000" label={`Marked (${marked.length})`} icon />
        </div>
        {Array.from({ length: pageCount }, (_, p) => (
          <div key={p} className="mb-4">
            <div className="mb-2 text-xs font-bold tracking-wider uppercase" style={{ color: '#4d5078' }}>Page {p + 1}</div>
            <div className="grid grid-cols-6 gap-2 sm:grid-cols-8">
              {questions.slice(p * PER_PAGE, p * PER_PAGE + PER_PAGE).map((q) => {
                const isAnswered = !!answers[q.id]
                const isMarked = marked.includes(q.id)
                return (
                  <button
                    key={q.id}
                    onClick={() => changePage(p, q.number)}
                    className="relative h-10 text-sm font-bold transition-all duration-150"
                    style={{
                      borderRadius: 12,
                      border: `2px solid ${isAnswered ? '#14143a' : isMarked ? '#ff8a3d' : '#c6cbe6'}`,
                      background: isAnswered ? '#14143a' : isMarked ? '#fff4ee' : '#fff',
                      color: isAnswered ? '#ffc21a' : isMarked ? '#c05000' : '#14143a',
                      fontFamily: "'Unbounded',sans-serif",
                      outline: isMarked && isAnswered ? '2px solid #ff8a3d' : 'none',
                      outlineOffset: 2,
                    }}
                    aria-label={`Q${q.number}: ${isAnswered ? 'answered' : 'not answered'}${isMarked ? ', marked' : ''}`}
                  >
                    {q.number}
                    {isMarked && <span className="absolute -top-1.5 -right-1.5 text-xs" aria-hidden>⚑</span>}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
        <p className="mt-3 text-xs" style={{ color: '#4d5078' }}>Tip: the Submit Test button is on the last page.</p>
      </Modal>

      {/* ── Confirm submit ────────────────────────────────── */}
      <Modal open={showConfirm && !submitting} title="Submit test?" onClose={() => setShowConfirm(false)}>
        <dl className="mb-5 grid grid-cols-3 gap-3 text-center">
          {[
            { label: 'Answered', val: answeredCount, bg: '#14143a', fg: '#ffc21a' },
            { label: 'Unanswered', val: questions.length - answeredCount, bg: '#eef1fb', fg: '#14143a' },
            { label: 'Marked', val: marked.length, bg: '#fff4ee', fg: '#c05000' },
          ].map(({ label, val, bg, fg }) => (
            <div key={label} className="p-3" style={{ borderRadius: 16, background: bg }}>
              <dt className="text-xs font-semibold" style={{ color: fg, opacity: .7 }}>{label}</dt>
              <dd className="text-2xl font-black mt-1" style={{ color: fg, fontFamily: "'Unbounded',sans-serif" }}>{val}</dd>
            </div>
          ))}
        </dl>
        <p className="mb-5 text-sm" style={{ color: '#4d5078' }}>Once submitted, you cannot change your answers.</p>
        <div className="flex justify-end gap-2">
          <button className="btn-secondary" onClick={() => setShowConfirm(false)}>Go back</button>
          <button className="btn-success" onClick={() => { setShowConfirm(false); submit(false) }}>Yes, submit ✓</button>
        </div>
      </Modal>

      <Modal open={showWarning && !submitting} title="⚠ 5 minutes remaining" onClose={() => setShowWarning(false)}>
        <p className="mb-5 text-sm" style={{ color: '#4d5078' }}>Review your marked questions now. The test submits automatically at 00:00:00.</p>
        <div className="flex justify-end">
          <button
            onClick={() => setShowWarning(false)}
            style={{ minHeight: 44, padding: '0 24px', borderRadius: 22, background: '#2036d6', color: '#fff', fontWeight: 700, border: 'none', cursor: 'pointer' }}
          >
            Continue →
          </button>
        </div>
      </Modal>

      <Modal open={!!submitting || !!submitError} title={submitting === 'auto' ? "Time's up!" : 'Submitting…'}>
        {submitError ? (
          <div className="space-y-4">
            <ErrorBox message={`Could not submit: ${submitError}. Your answers are saved on this device.`} />
            <button
              className="w-full"
              onClick={() => submit(submitting === 'auto')}
              style={{ minHeight: 48, borderRadius: 24, background: '#2036d6', color: '#fff', fontWeight: 700, border: 'none', cursor: 'pointer', fontSize: 15 }}
            >
              Try again
            </button>
          </div>
        ) : (
          <Spinner label={submitting === 'auto' ? 'Time is up. Submitting your answers…' : 'Submitting your answers…'} />
        )}
      </Modal>
    </div>
  )
}

function Legend({ bg, color, label, icon }: { bg: string; color: string; label: string; icon?: boolean }) {
  return (
    <span className="flex items-center gap-1.5 font-semibold">
      <span
        className="inline-grid place-items-center"
        style={{ width: 20, height: 20, borderRadius: 6, background: bg, color, fontSize: 10 }}
      >
        {icon ? '⚑' : ''}
      </span>
      {label}
    </span>
  )
}
