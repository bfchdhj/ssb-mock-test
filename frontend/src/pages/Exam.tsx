import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, api, formatHMS, LETTERS, type AttemptState, type Letter } from '../api'
import Modal from '../components/Modal'
import { ErrorBox, Spinner } from '../components/ui'
import { Emblem, IconAlert, IconArrowLeft, IconArrowRight, IconCheck, IconClock, IconFlag, IconGrid, IconX } from '../components/icons'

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
  const progress = questions.length ? (answeredCount / questions.length) * 100 : 0

  const palette = (
    <Palette
      questions={questions} answers={answers} marked={marked} page={page}
      onJump={(p, n) => changePage(p, n)}
    />
  )

  return (
    <div className="min-h-screen pb-28 lg:pb-10">
      {/* ------------------------------------------------ sticky header */}
      <header className="sticky top-0 z-30 bg-navy-900 text-white shadow-lg shadow-navy-950/20">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3">
          <div className="flex min-w-0 items-center gap-3">
            <Emblem className="hidden h-9 w-9 shrink-0 sm:block" />
            <div className="min-w-0">
              <div className="truncate font-display font-bold">{attempt.paper.title}</div>
              <div className="flex items-center gap-2 truncate text-xs text-slate-300">
                <span className="truncate">{attempt.candidate_name}</span>
                <span aria-hidden className="text-slate-500">•</span>
                <span aria-live="polite" className="shrink-0">
                  {saveStatus === 'saving' && 'Saving…'}
                  {saveStatus === 'saved' && <span className="text-emerald-300">✓ Saved</span>}
                  {saveStatus === 'offline' && <span className="text-amber-300">Offline – saved on this device</span>}
                  {saveStatus === 'idle' && 'Auto-save on'}
                </span>
              </div>
            </div>
          </div>
          <div
            className={`flex items-center gap-2 rounded-xl px-3 py-1.5 font-mono text-lg font-bold tabular-nums ring-1 sm:text-2xl ${lowTime ? 'bg-red-600 ring-4 ring-red-500/40' : 'bg-white/10 ring-white/15'}`}
            role="timer" aria-label={`Time remaining ${formatHMS(remaining)}`}
          >
            <IconClock className={`h-5 w-5 ${lowTime ? '' : 'text-gold-300'}`} />
            {formatHMS(remaining)}
          </div>
        </div>
        <div className="h-1 bg-white/10" aria-hidden>
          <div className="h-full bg-gradient-to-r from-gold-400 to-gold-500 transition-[width] duration-500" style={{ width: `${progress}%` }} />
        </div>
        {lowTime && remaining > 0 && (
          <div className="flex items-center justify-center gap-2 bg-red-600 px-4 py-1.5 text-center text-sm font-medium" role="alert">
            <IconAlert className="h-4 w-4" /> Less than 5 minutes left – the test submits automatically at 00:00:00.
          </div>
        )}
      </header>

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 lg:grid-cols-[minmax(0,1fr)_300px]">
        {/* ---------------------------------------------------- questions */}
        <main className="space-y-4">
          <div className="flex items-center justify-between text-sm">
            <span className="font-semibold text-slate-700">Page {page + 1} <span className="font-normal text-slate-400">of {pageCount}</span></span>
            <span className="text-slate-500">Questions {page * PER_PAGE + 1}–{page * PER_PAGE + pageQuestions.length} of {questions.length}</span>
          </div>

          {pageQuestions.map((q) => {
            const selected = answers[q.id]
            const isMarked = marked.includes(q.id)
            return (
              <fieldset key={q.id} id={`q-${q.number}`} className={`card scroll-mt-32 p-4 transition sm:p-6 ${isMarked ? 'ring-2 ring-violet-400' : ''}`} disabled={locked}>
                <legend className="sr-only">Question {q.number}</legend>
                <div className="mb-4 flex items-start gap-3">
                  <span className={`grid h-9 min-w-9 shrink-0 place-items-center rounded-xl px-2 font-display text-sm font-bold ${selected ? 'bg-navy-900 text-gold-300' : 'bg-slate-100 text-slate-700'}`}>{q.number}</span>
                  <p className="flex-1 pt-1.5 text-[15px] leading-relaxed font-medium whitespace-pre-line sm:text-base">{q.text}</p>
                  <span className="chip hidden shrink-0 bg-slate-100 text-slate-600 sm:inline-flex">{q.subject}</span>
                </div>
                <div className="grid gap-2.5 sm:grid-cols-2">
                  {q.options.map((opt, i) => {
                    const letter = LETTERS[i]
                    const active = selected === letter
                    return (
                      <label key={letter} className={`group flex cursor-pointer items-start gap-3 rounded-xl border p-3.5 text-sm transition ${active ? 'border-brand-500 bg-brand-50 ring-1 ring-brand-500' : 'border-slate-200 hover:border-brand-200 hover:bg-slate-50'}`}>
                        <input type="radio" className="sr-only" name={`q-${q.id}`} checked={active} onChange={() => choose(q.id, letter)} />
                        <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg border text-xs font-bold transition ${active ? 'border-brand-600 bg-brand-600 text-white' : 'border-slate-300 text-slate-600 group-hover:border-brand-300'}`}>{letter}</span>
                        <span className="pt-1">{opt}</span>
                      </label>
                    )
                  })}
                </div>
                <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3 text-sm">
                  <button type="button" onClick={() => toggleMark(q.id)} aria-pressed={isMarked}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-medium transition ${isMarked ? 'bg-violet-100 text-violet-800' : 'text-slate-600 hover:bg-slate-100'}`}>
                    <IconFlag className="h-4 w-4" /> {isMarked ? 'Marked for review' : 'Mark for review'}
                  </button>
                  {selected && (
                    <button type="button" onClick={() => choose(q.id, null)} className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 font-medium text-slate-600 hover:bg-slate-100">
                      <IconX className="h-4 w-4" /> Clear response
                    </button>
                  )}
                  <span className="chip ml-auto bg-slate-100 text-slate-500 sm:hidden">{q.subject}</span>
                </div>
              </fieldset>
            )
          })}
        </main>

        {/* --------------------------------------------- desktop palette */}
        <aside className="hidden lg:block">
          <div className="card sticky top-28 p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="font-bold">Question palette</h2>
              <span className="text-xs text-slate-500">{answeredCount}/{questions.length}</span>
            </div>
            {palette}
          </div>
        </aside>
      </div>

      {/* ---------------------------------------------------- bottom bar */}
      <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-200 bg-white/95 backdrop-blur" aria-label="Question navigation">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-2 px-4 py-3">
          <button className="btn-secondary" disabled={page === 0 || locked} onClick={() => changePage(page - 1)} aria-label="Previous">
            <IconArrowLeft className="h-4 w-4" /> <span className="hidden sm:inline">Previous</span>
          </button>
          <div className="hidden items-center gap-1.5 md:flex" aria-hidden>
            {Array.from({ length: pageCount }, (_, p) => (
              <span key={p} className={`h-1.5 rounded-full transition-all ${p === page ? 'w-6 bg-brand-600' : 'w-1.5 bg-slate-300'}`} />
            ))}
          </div>
          <div className="flex gap-2">
          <button className="btn-secondary" disabled={locked} onClick={() => setShowPreview(true)}>
            <IconGrid className="h-4 w-4" /> Preview
          </button>
          {isLastPage ? (
            <button className="btn-success whitespace-nowrap" disabled={locked} onClick={() => setShowConfirm(true)}>
              <IconCheck className="h-4 w-4" /> Submit Test
            </button>
          ) : (
            <button className="btn-primary" disabled={locked} onClick={() => changePage(page + 1)}>
              <span>Next</span> <IconArrowRight className="h-4 w-4" />
            </button>
          )}
          </div>
        </div>
      </nav>

      {/* ------------------------------------------------------- preview */}
      <Modal open={showPreview} title="Question overview" onClose={() => setShowPreview(false)} wide>
        {palette}
        <p className="mt-4 text-xs text-slate-500">Tip: the Submit Test button is on the last page.</p>
      </Modal>

      {/* -------------------------------------------------- confirm submit */}
      <Modal open={showConfirm && !submitting} title="Submit your test?" onClose={() => setShowConfirm(false)}>
        <dl className="mb-4 grid grid-cols-3 gap-2 text-center">
          <div className="rounded-xl bg-emerald-50 p-3"><dt className="text-xs text-emerald-700">Answered</dt><dd className="font-display text-2xl font-bold">{answeredCount}</dd></div>
          <div className="rounded-xl bg-slate-100 p-3"><dt className="text-xs text-slate-600">Unanswered</dt><dd className="font-display text-2xl font-bold">{questions.length - answeredCount}</dd></div>
          <div className="rounded-xl bg-violet-50 p-3"><dt className="text-xs text-violet-700">Marked</dt><dd className="font-display text-2xl font-bold">{marked.length}</dd></div>
        </dl>
        <p className="mb-5 text-sm text-slate-600">Once submitted, you cannot change your answers.</p>
        <div className="flex justify-end gap-2">
          <button className="btn-secondary" onClick={() => setShowConfirm(false)}>Go back</button>
          <button className="btn-success" onClick={() => { setShowConfirm(false); submit(false) }}>Yes, submit</button>
        </div>
      </Modal>

      <Modal open={showWarning && !submitting} title="5 minutes remaining" onClose={() => setShowWarning(false)}>
        <div className="mb-5 flex gap-3 rounded-xl bg-amber-50 p-3 text-sm text-amber-900">
          <IconAlert className="mt-0.5 h-5 w-5 shrink-0" />
          Review your marked questions now. The test will be submitted automatically when the timer reaches 00:00:00.
        </div>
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

function Palette({ questions, answers, marked, page, onJump }: {
  questions: AttemptState['questions']; answers: Record<string, Letter>; marked: number[]; page: number
  onJump: (page: number, questionNumber: number) => void
}) {
  const answered = questions.filter((q) => answers[q.id]).length
  const pageCount = Math.ceil(questions.length / PER_PAGE)
  return (
    <div>
      <div className="mb-4 grid grid-cols-3 gap-2 text-xs">
        <Legend className="border-emerald-600 bg-emerald-600 text-white" label="Answered" count={answered} />
        <Legend className="border-slate-300 bg-white" label="Not answered" count={questions.length - answered} />
        <Legend className="border-violet-500 bg-violet-100 text-violet-900" label="Marked" count={marked.length} icon />
      </div>
      <div className="max-h-[52vh] space-y-3 overflow-y-auto pr-1">
        {Array.from({ length: pageCount }, (_, p) => (
          <div key={p}>
            <div className={`mb-1.5 text-[11px] font-semibold tracking-wide uppercase ${p === page ? 'text-brand-600' : 'text-slate-400'}`}>Page {p + 1}</div>
            <div className="grid grid-cols-8 gap-1.5 lg:grid-cols-4">
              {questions.slice(p * PER_PAGE, p * PER_PAGE + PER_PAGE).map((q) => {
                const isAnswered = !!answers[q.id]
                const isMarked = marked.includes(q.id)
                const cls = isAnswered ? 'border-emerald-600 bg-emerald-600 text-white' : isMarked ? 'border-violet-500 bg-violet-100 text-violet-900' : 'border-slate-300 bg-white text-slate-700 hover:border-brand-400'
                return (
                  <button
                    key={q.id}
                    onClick={() => onJump(p, q.number)}
                    className={`relative h-9 rounded-lg border text-sm font-semibold transition hover:-translate-y-px ${cls} ${isMarked && isAnswered ? 'ring-2 ring-violet-500 ring-offset-1' : ''}`}
                    aria-label={`Question ${q.number}: ${isAnswered ? 'answered' : 'not answered'}${isMarked ? ', marked for review' : ''}`}
                  >
                    {q.number}
                    {isMarked && <IconFlag className="absolute -top-1.5 -right-1.5 h-3.5 w-3.5 rounded-full bg-violet-600 p-0.5 text-white" />}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function Legend({ className, label, count, icon }: { className: string; label: string; count: number; icon?: boolean }) {
  return (
    <span className="flex flex-col items-center gap-1 rounded-lg bg-slate-50 px-1 py-2 text-center text-slate-600">
      <span className={`inline-grid h-5 w-5 place-items-center rounded border ${className}`}>{icon ? <IconFlag className="h-3 w-3" /> : null}</span>
      <span className="leading-tight">{label}</span>
      <span className="font-display text-sm font-bold text-slate-900">{count}</span>
    </span>
  )
}
