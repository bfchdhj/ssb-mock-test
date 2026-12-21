import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, type TestSummary } from '../api'
import { Emblem, IconArrowRight, IconChart, IconCheck, IconClock, IconFile, IconFlag, IconMinus, IconSparkle, IconX } from '../components/icons'
import { ErrorBox, Spinner } from '../components/ui'

export const NAME_KEY = 'ssb-candidate-name'
const NAME_RE = /^[A-Za-z][A-Za-z .'-]{1,59}$/

export default function Welcome() {
  const navigate = useNavigate()
  const [tests, setTests] = useState<TestSummary[] | null>(null)
  const [testId, setTestId] = useState<number | null>(null)
  const [name, setName] = useState(() => localStorage.getItem(NAME_KEY) ?? '')
  const [error, setError] = useState('')
  const [starting, setStarting] = useState(false)

  useEffect(() => {
    api.tests()
      .then((t) => { setTests(t); if (t.length) setTestId(t[0].id) })
      .catch((e) => setError(e.message))
  }, [])

  const cleanName = name.replace(/\s+/g, ' ').trim()
  const nameValid = NAME_RE.test(cleanName)
  const selected = tests?.find((t) => t.id === testId)

  async function start(e: React.FormEvent) {
    e.preventDefault()
    if (!nameValid || !testId || starting) return
    setStarting(true)
    setError('')
    try {
      // The timer starts on the server at this moment.
      const attempt = await api.startAttempt(testId, cleanName)
      localStorage.setItem(NAME_KEY, cleanName)
      navigate(`/exam/${attempt.id}`)
    } catch (err) {
      setError((err as Error).message)
      setStarting(false)
    }
  }

  return (
    <main>
      {/* ---------------------------------------------------------------- hero */}
      <section className="relative overflow-hidden bg-navy-950 text-white">
        <div aria-hidden className="pointer-events-none absolute inset-0 bg-[radial-gradient(800px_400px_at_15%_0%,rgb(58_104_216/0.35),transparent_70%),radial-gradient(600px_300px_at_100%_100%,rgb(212_167_44/0.14),transparent_70%)]" />
        <div aria-hidden className="pointer-events-none absolute inset-0 opacity-[0.06] [background-image:linear-gradient(rgb(255_255_255)_1px,transparent_1px),linear-gradient(90deg,rgb(255_255_255)_1px,transparent_1px)] [background-size:44px_44px]" />
        <Emblem className="pointer-events-none absolute -right-16 -bottom-24 hidden h-[420px] w-[420px] opacity-[0.05] lg:block" />

        <div className="relative mx-auto grid max-w-6xl gap-10 px-4 pt-12 pb-16 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:pt-16 lg:pb-24">
          <div className="animate-fade-up">
            <span className="chip bg-white/10 text-gold-300 ring-1 ring-white/15">
              <IconSparkle className="h-3.5 w-3.5" /> AI-powered SSB written test practice
            </span>
            <h1 className="mt-5 text-4xl leading-[1.08] font-extrabold sm:text-5xl">
              Train like it's<br />
              <span className="bg-gradient-to-r from-gold-300 to-gold-500 bg-clip-text text-transparent">the real exam.</span>
            </h1>
            <p className="mt-5 max-w-lg text-base text-slate-300 sm:text-lg">
              Timed mock tests with SSB negative marking, instant results, and a personal
              AI mentor that shows exactly where to improve.
            </p>
            <ul className="mt-8 grid max-w-lg grid-cols-2 gap-3 text-sm">
              {[
                [<IconClock key="c" className="h-4 w-4" />, 'Real exam timer'],
                [<IconFlag key="f" className="h-4 w-4" />, 'Mark for review'],
                [<IconChart key="h" className="h-4 w-4" />, 'Subject-wise results'],
                [<IconSparkle key="s" className="h-4 w-4" />, 'Personal study plan'],
              ].map(([icon, text]) => (
                <li key={text as string} className="flex items-center gap-2.5 text-slate-200">
                  <span className="grid h-7 w-7 place-items-center rounded-lg bg-white/10 text-gold-300">{icon}</span>
                  {text}
                </li>
              ))}
            </ul>
          </div>

          {/* ------------------------------------------------------- entry card */}
          <form onSubmit={start} className="card animate-fade-up space-y-5 p-6 text-slate-900 shadow-(--shadow-lift) [animation-delay:80ms] sm:p-7">
            <div>
              <h2 className="text-xl font-bold">Candidate entry</h2>
              <p className="mt-0.5 text-sm text-slate-500">The timer starts only when you press Start Test.</p>
            </div>
            <div>
              <label className="label" htmlFor="name">Full name</label>
              <input
                id="name" className="input py-3 text-base" autoComplete="name" maxLength={60} value={name}
                onChange={(e) => setName(e.target.value)} placeholder="e.g. Arjun Singh"
              />
              {name && !nameValid && <p className="mt-1.5 text-xs text-red-700">Enter at least 2 letters (letters, spaces, . ' - only).</p>}
            </div>

            <div>
              <span className="label">Choose a test</span>
              {!tests && !error && <Spinner />}
              {tests?.length === 0 && (
                <p className="rounded-xl bg-amber-50 p-3 text-sm text-amber-900">
                  No tests are published yet. An administrator can upload a PDF paper in the <Link className="font-semibold underline" to="/admin">Admin</Link> area.
                </p>
              )}
              <div className="max-h-64 space-y-2 overflow-y-auto pr-1">
                {tests?.map((t) => {
                  const active = testId === t.id
                  return (
                    <label key={t.id} className={`flex cursor-pointer items-center gap-3 rounded-xl border p-3 transition ${active ? 'border-brand-500 bg-brand-50/70 ring-1 ring-brand-500' : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50'}`}>
                      <input type="radio" name="test" checked={active} onChange={() => setTestId(t.id)} className="sr-only" />
                      <span className={`grid h-10 w-10 shrink-0 place-items-center rounded-xl ${active ? 'bg-brand-600 text-white' : 'bg-slate-100 text-slate-500'}`}>
                        <IconFile className="h-5 w-5" />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate font-semibold">{t.title}</span>
                        <span className="text-xs text-slate-500">{t.question_count} questions · {t.duration_minutes} min · {t.max_marks} marks</span>
                      </span>
                      <span className={`grid h-5 w-5 place-items-center rounded-full border-2 ${active ? 'border-brand-600 bg-brand-600 text-white' : 'border-slate-300'}`}>
                        {active && <IconCheck className="h-3 w-3" />}
                      </span>
                    </label>
                  )
                })}
              </div>
            </div>

            {error && <ErrorBox message={error} />}
            <button className="btn-primary w-full py-3.5 text-base" disabled={!nameValid || !selected || starting}>
              {starting ? 'Starting…' : <>Start Test <IconArrowRight className="h-5 w-5" /></>}
            </button>
          </form>
        </div>
      </section>

      {/* ----------------------------------------------------- how it works */}
      <section className="mx-auto max-w-6xl px-4 py-14">
        <div className="grid gap-8 lg:grid-cols-[1fr_1fr]">
          <div>
            <div className="eyebrow text-brand-600">Instructions</div>
            <h2 className="mt-1 text-2xl font-extrabold">Before you begin</h2>
            <ol className="mt-6 space-y-4">
              {[
                ['Answer at your pace', '8 questions per page. Move with Next, Previous, or jump anywhere from the question palette.'],
                ['Your work is safe', 'Every answer is saved automatically. Refreshing the page will not lose anything.'],
                ['Watch the clock', 'You will be warned at 5 minutes. When time runs out, the test is submitted for you.'],
                ['Learn from the result', 'See your score instantly, then get a topic-wise AI analysis and a 7-day study plan.'],
              ].map(([title, text], i) => (
                <li key={title} className="flex gap-4">
                  <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-navy-900 font-display text-sm font-bold text-gold-300">{i + 1}</span>
                  <div>
                    <div className="font-semibold">{title}</div>
                    <p className="text-sm text-slate-600">{text}</p>
                  </div>
                </li>
              ))}
            </ol>
          </div>

          <div>
            <div className="eyebrow text-brand-600">Marking scheme</div>
            <h2 className="mt-1 text-2xl font-extrabold">Think before you guess</h2>
            <div className="mt-6 grid gap-3 sm:grid-cols-3">
              <MarkCard tone="green" icon={<IconCheck className="h-5 w-5" />} marks="+1" label="Correct" />
              <MarkCard tone="red" icon={<IconX className="h-5 w-5" />} marks="−0.5" label="Wrong" />
              <MarkCard tone="slate" icon={<IconMinus className="h-5 w-5" />} marks="0" label="Unanswered" />
            </div>
            <div className="card mt-3 p-4 text-sm text-slate-600">
              <span className="font-semibold text-slate-900">Final score</span> = Correct − (Wrong × 0.5).
              Two wrong guesses cancel one correct answer, so attempt a question when you can rule out at least two options.
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}

function MarkCard({ tone, icon, marks, label }: { tone: 'green' | 'red' | 'slate'; icon: React.ReactNode; marks: string; label: string }) {
  const cls = { green: 'bg-emerald-50 text-emerald-700', red: 'bg-red-50 text-red-700', slate: 'bg-slate-100 text-slate-600' }[tone]
  return (
    <div className="card flex items-center gap-3 p-4 sm:flex-col sm:items-start">
      <span className={`grid h-10 w-10 place-items-center rounded-xl ${cls}`}>{icon}</span>
      <div>
        <div className="font-display text-2xl font-extrabold tabular-nums">{marks}</div>
        <div className="text-sm text-slate-500">{label}</div>
      </div>
    </div>
  )
}
