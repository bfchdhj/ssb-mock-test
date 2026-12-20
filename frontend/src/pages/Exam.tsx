import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, api, formatHMS, LETTERS, type AttemptState, type Letter } from '../api'
import Modal from '../components/Modal'
import { ErrorBox, Spinner } from '../components/ui'

const PER_PAGE = 8
const WARNING_SECONDS = 5 * 60
type SaveStatus = 'idle' | 'saving' | 'saved' | 'offline'

interface Backup { answers: Record<string, Letter>; marked: number[] }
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

  const offsetRef = useRef(0) // server clock minus local clock
  const warnedRef = useRef(false)
  const submittingRef = useRef(false)
  const autoFiredRef = useRef(false)
  const latest = useRef<Backup>({ answers: {}, marked: [] })
  useLayoutEffect(() => { latest.current = { answers, marked } }, [answers, marked])

  const goToResult = useCallback(() => {
    localStorage.removeItem(backupKey(attemptId))
    navigate(`/result/${attemptId}`, { replace: true })
  }, [attemptId, navigate])

  // ------------------------------------------------------------ load / resume
  useEffect(() => {
    api.attempt(attemptId).then((a) => {
      if (a.status === 'submitted') return goToResult()
      offsetRef.current = a.server_time_ts - Date.now()
      let restored: Backup = { answers: a.answers, marked: a.marked }
      try {
        const local = localStorage.getItem(backupKey(attemptId))
        if (local) { restored = JSON.parse(local); setDirty(1) } // push any unsynced local changes
      } catch { /* ignore corrupt backup */ }
      setAnswers(restored.answers ?? {})
      setMarked(restored.marked ?? [])
      setAttempt(a)
    }).catch((e) => setLoadError(e.message))
  }, [attemptId, goToResult])

  // ------------------------------------------------------------- submission
  const submit = useCallback(async (auto: boolean) => {
    if (submittingRef.current) return // prevents duplicate submissions
    submittingRef.current = true
    setSubmitting(auto ? 'auto' : 'manual')
    setSubmitError('')
    const { answers: a, marked: m } = latest.current
    for (let tries = 0; tries < (auto ? 4 : 1); tries++) {
      try {
        await api.submit(attemptId, a, m, auto)
        return goToResult()
      } catch (e) {
        if (e instanceof ApiError && e.status < 500) return goToResult()
        if (tries < 3 && auto) await new Promise((r) => setTimeout(r, 1500 * (tries + 1)))
        else setSubmitError((e as Error).message)
      }
    }
    submittingRef.current = false
    setSubmitting(false)
  }, [attemptId, goToResult])

  // ------------------------------------------------------------------ timer
  useEffect(() => {
    if (!attempt) return
    const tick = () => {
      const secs = Math.ceil((attempt.deadline_ts - (Date.now() + offsetRef.current)) / 1000)
      setRemaining(Math.max(0, secs))
      if (secs <= WARNING_SECONDS && secs > 0 && !warnedRef.current) {
        warnedRef.current = true
        setShowWarning(true)
      }
      if (secs <= 0 && !autoFiredRef.current) {
        autoFiredRef.current = true
        submit(true)
      }
    }
    tick()
    const id = window.setInterval(tick, 500)
    return () => window.clearInterval(id)
  }, [attempt, submit])

  // --------------------------------------------------------------- autosave
  useEffect(() => {
    if (!attempt || !dirty || submittingRef.current) return
    localStorage.setItem(backupKey(attemptId), JSON.stringify(latest.current))
    setSaveStatus('saving')
    const t = window.setTimeout(async () => {
      try {
        await api.saveAnswers(attemptId, latest.current.answers, latest.current.marked)
        setSaveStatus('saved')
      } catch (e) {
        if (e instanceof ApiError && e.status === 409) return goToResult() // already submitted
        setSaveStatus('offline')
        window.setTimeout(() => setDirty((d) => d + 1), 5000) // retry
      }
    }, 700)
    return () => window.clearTimeout(t)
  }, [dirty, attempt, attemptId, goToResult])

  // Warn before closing the tab during the exam.
  useEffect(() => {
    const handler = (e: BeforeUnloadEvent) => { if (!submittingRef.current) e.preventDefault() }
    window.addEventListener('beforeunload', handler)
    return () => window.removeEventListener('beforeunload', handler)
  }, [])

  const questions = useMemo(() => attempt?.questions ?? [], [attempt])
  const pageCount = Math.max(1, Math.ceil(questions.length / PER_PAGE))
  const pageQuestions = questions.slice(page * PER_PAGE, page * PER_PAGE + PER_PAGE)
  const answeredCount = questions.filter((q) => answers[q.id]).length
  const locked = !!submitting

  function choose(qid: number, letter: Letter | null) {
    if (locked) return
    setAnswers((prev) => {
      const next = { ...prev }
      if (letter) next[qid] = letter
      else delete next[qid]
      return next
    })
    setDirty((d) => d + 1)
  }

  function toggleMark(qid: number) {
    if (locked) return
    setMarked((prev) => (prev.includes(qid) ? prev.filter((x) => x !== qid) : [...prev, qid]))
    setDirty((d) => d + 1)
  }

  function changePage(p: number, focusQuestion?: number) {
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
    <div className="pb-28">
      {/* ------------------------------------------------ sticky header */}
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-3 px-4 py-2.5">
          <div className="min-w-0">
            <div className="truncate font-semibold">{attempt.paper.title}</div>
            <div className="truncate text-xs text-slate-500">
              {attempt.candidate_name} · {answeredCount}/{questions.length} answered ·{' '}
              <span aria-live="polite">
                {saveStatus === 'saving' && 'Saving…'}
                {saveStatus === 'saved' && '✓ Saved'}
                {saveStatus === 'offline' && <span className="text-amber-700">Offline – saved on this device</span>}
              </span>
            </div>
          </div>
          <div
            className={`rounded-lg px-3 py-1.5 text-center font-mono text-xl font-bold tabular-nums sm:text-2xl ${lowTime ? 'animate-pulse bg-red-600 text-white' : 'bg-brand-800 text-white'}`}
            role="timer" aria-label={`Time remaining ${formatHMS(remaining)}`}
          >
            {formatHMS(remaining)}
          </div>
        </div>
        {lowTime && remaining > 0 && (
          <div className="bg-red-50 py-1 text-center text-sm font-medium text-red-800" role="alert">
            ⚠ Less than 5 minutes remaining – the test will be submitted automatically at 00:00:00.
          </div>
        )}
      </header>

      {/* ------------------------------------------------------ questions */}
      <main className="mx-auto max-w-5xl space-y-4 px-4 py-5">
        <div className="flex items-center justify-between text-sm text-slate-600">
          <span>Page {page + 1} of {pageCount}</span>
          <span>Questions {page * PER_PAGE + 1}–{page * PER_PAGE + pageQuestions.length} of {questions.length}</span>
        </div>

        {pageQuestions.map((q) => {
          const selected = answers[q.id]
          const isMarked = marked.includes(q.id)
          return (
            <fieldset key={q.id} id={`q-${q.number}`} className={`card scroll-mt-28 p-4 sm:p-5 ${isMarked ? 'ring-2 ring-violet-400' : ''}`} disabled={locked}>
              <legend className="sr-only">Question {q.number}</legend>
              <div className="mb-3 flex flex-wrap items-start justify-between gap-2">
                <p className="flex-1 font-medium whitespace-pre-line">
                  <span className="mr-2 inline-grid h-7 min-w-7 place-items-center rounded-md bg-brand-50 px-1.5 text-sm font-bold text-brand-700">{q.number}</span>
                  {q.text}
                </p>
                <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600">{q.subject}</span>
              </div>
              <div className="grid gap-2 sm:grid-cols-2">
                {q.options.map((opt, i) => {
                  const letter = LETTERS[i]
                  const active = selected === letter
                  return (
                    <label key={letter} className={`flex cursor-pointer items-start gap-3 rounded-lg border p-3 text-sm transition ${active ? 'border-brand-600 bg-brand-50 ring-1 ring-brand-600' : 'border-slate-200 hover:bg-slate-50'}`}>
                      <input type="radio" className="sr-only" name={`q-${q.id}`} checked={active} onChange={() => choose(q.id, letter)} />
                      <span className={`grid h-6 w-6 shrink-0 place-items-center rounded-full border text-xs font-bold ${active ? 'border-brand-600 bg-brand-600 text-white' : 'border-slate-300 text-slate-600'}`}>{letter}</span>
                      <span className="pt-0.5">{opt}</span>
                    </label>
                  )
                })}
              </div>
              <div className="mt-3 flex flex-wrap gap-2 text-sm">
                <button type="button" onClick={() => toggleMark(q.id)} className={`rounded-md border px-3 py-1 ${isMarked ? 'border-violet-500 bg-violet-50 text-violet-800' : 'border-slate-300 text-slate-700 hover:bg-slate-50'}`} aria-pressed={isMarked}>
                  ⚑ {isMarked ? 'Marked for review' : 'Mark for review'}
                </button>
                {selected && (
                  <button type="button" onClick={() => choose(q.id, null)} className="rounded-md border border-slate-300 px-3 py-1 text-slate-700 hover:bg-slate-50">
                    Clear response
                  </button>
                )}
              </div>
            </fieldset>
          )
        })}
      </main>

      {/* ---------------------------------------------------- bottom bar */}
      <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-200 bg-white" aria-label="Question navigation">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-2 px-4 py-3">
          <button className="btn-secondary" disabled={page === 0 || locked} onClick={() => changePage(page - 1)}>← Previous</button>
          <button className="btn-secondary" disabled={locked} onClick={() => setShowPreview(true)}>Preview</button>
          {isLastPage ? (
            <button className="btn-success" disabled={locked} onClick={() => setShowConfirm(true)}>Submit Test</button>
          ) : (
            <button className="btn-primary" disabled={locked} onClick={() => changePage(page + 1)}>Next →</button>
          )}
        </div>
      </nav>

      {/* ------------------------------------------------------- preview */}
      <Modal open={showPreview} title="Question overview" onClose={() => setShowPreview(false)} wide>
        <div className="mb-4 flex flex-wrap gap-3 text-xs text-slate-700">
          <Legend className="border-green-700 bg-green-700 text-white" label={`Answered (${answeredCount})`} />
          <Legend className="border-slate-300 bg-white" label={`Not answered (${questions.length - answeredCount})`} />
          <Legend className="border-violet-500 bg-violet-100 text-violet-900" label={`Marked for review (${marked.length})`} icon />
        </div>
        {Array.from({ length: pageCount }, (_, p) => (
          <div key={p} className="mb-3">
            <div className="mb-1.5 text-xs font-semibold text-slate-500">Page {p + 1}</div>
            <div className="grid grid-cols-6 gap-2 sm:grid-cols-8">
              {questions.slice(p * PER_PAGE, p * PER_PAGE + PER_PAGE).map((q) => {
                const isAnswered = !!answers[q.id]
                const isMarked = marked.includes(q.id)
                const cls = isAnswered ? 'border-green-700 bg-green-700 text-white' : isMarked ? 'border-violet-500 bg-violet-100 text-violet-900' : 'border-slate-300 bg-white text-slate-700'
                return (
                  <button
                    key={q.id}
                    onClick={() => changePage(p, q.number)}
                    className={`relative h-10 rounded-md border text-sm font-semibold hover:opacity-80 ${cls} ${isMarked && isAnswered ? 'ring-2 ring-violet-500 ring-offset-1' : ''}`}
                    aria-label={`Question ${q.number}: ${isAnswered ? 'answered' : 'not answered'}${isMarked ? ', marked for review' : ''}`}
                  >
                    {q.number}
                    {isMarked && <span className="absolute -top-1.5 -right-1.5 text-xs" aria-hidden>⚑</span>}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
        <p className="mt-2 text-xs text-slate-500">Tip: the Submit Test button is on the last page.</p>
      </Modal>

      {/* -------------------------------------------------- confirm submit */}
      <Modal open={showConfirm && !submitting} title="Submit test?" onClose={() => setShowConfirm(false)}>
        <dl className="mb-4 grid grid-cols-3 gap-2 text-center">
          <div className="rounded-lg bg-slate-50 p-2"><dt className="text-xs text-slate-500">Answered</dt><dd className="text-xl font-bold">{answeredCount}</dd></div>
          <div className="rounded-lg bg-slate-50 p-2"><dt className="text-xs text-slate-500">Unanswered</dt><dd className="text-xl font-bold">{questions.length - answeredCount}</dd></div>
          <div className="rounded-lg bg-slate-50 p-2"><dt className="text-xs text-slate-500">Marked</dt><dd className="text-xl font-bold">{marked.length}</dd></div>
        </dl>
        <p className="mb-4 text-sm text-slate-600">Once submitted, you cannot change your answers.</p>
        <div className="flex justify-end gap-2">
          <button className="btn-secondary" onClick={() => setShowConfirm(false)}>Go back</button>
          <button className="btn-success" onClick={() => { setShowConfirm(false); submit(false) }}>Yes, submit</button>
        </div>
      </Modal>

      <Modal open={showWarning && !submitting} title="⚠ 5 minutes remaining" onClose={() => setShowWarning(false)}>
        <p className="mb-4 text-sm text-slate-700">Review your marked questions now. The test will be submitted automatically when the timer reaches 00:00:00.</p>
        <div className="flex justify-end"><button className="btn-primary" onClick={() => setShowWarning(false)}>Continue</button></div>
      </Modal>

      <Modal open={!!submitting || !!submitError} title={submitting === 'auto' ? "Time's up!" : 'Submitting…'}>
        {submitError ? (
          <div className="space-y-3">
            <ErrorBox message={`Could not submit: ${submitError}. Your answers are saved on this device.`} />
            <button className="btn-primary w-full" onClick={() => submit(submitting === 'auto')}>Try again</button>
          </div>
        ) : (
          <Spinner label={submitting === 'auto' ? 'Time is up. Submitting your answers…' : 'Submitting your answers…'} />
        )}
      </Modal>
    </div>
  )
}

function Legend({ className, label, icon }: { className: string; label: string; icon?: boolean }) {
  return (
    <span className="flex items-center gap-1.5">
      <span className={`inline-grid h-5 w-5 place-items-center rounded border text-[10px] ${className}`}>{icon ? '⚑' : ''}</span>
      {label}
    </span>
  )
}
