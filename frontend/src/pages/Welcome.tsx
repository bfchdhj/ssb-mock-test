import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, type TestSummary } from '../api'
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
      navigate(`/exam/${attempt.id}`, { state: attempt })
    } catch (err) {
      setError((err as Error).message)
      setStarting(false)
    }
  }

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-8 lg:grid-cols-5">
      <section className="lg:col-span-3">
        <h1 className="text-3xl font-bold text-brand-800 sm:text-4xl">Welcome, future officer.</h1>
        <p className="mt-3 max-w-xl text-slate-600">
          Attempt an SSB-style written mock test under real exam conditions, then get an
          AI-powered analysis of your strengths, weak topics and a personalised study plan.
        </p>
        <div className="card mt-6 p-5">
          <h2 className="font-semibold">Instructions</h2>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
            <li>The timer starts only when you click <b>Start Test</b>.</li>
            <li>8 questions are shown per page. Use <b>Next</b>, <b>Previous</b> and <b>Preview</b> to move around.</li>
            <li>Marking: <b className="text-good-text">+1</b> for correct, <b className="text-red-700">−0.5</b> for wrong, <b>0</b> for unanswered.</li>
            <li>Your answers are saved automatically. You will see a warning when 5 minutes remain.</li>
            <li>The test is submitted automatically when time runs out. Answers cannot be changed after submission.</li>
          </ul>
        </div>
      </section>

      <section className="lg:col-span-2">
        <form onSubmit={start} className="card space-y-4 p-5">
          <h2 className="text-lg font-semibold">Candidate entry</h2>
          <div>
            <label className="label" htmlFor="name">Full name</label>
            <input
              id="name" className="input" autoComplete="name" maxLength={60} value={name}
              onChange={(e) => setName(e.target.value)} placeholder="e.g. Arjun Singh"
            />
            {name && !nameValid && <p className="mt-1 text-xs text-red-700">Enter at least 2 letters (letters, spaces, . ' - only).</p>}
          </div>

          <div>
            <span className="label">Select test</span>
            {!tests && !error && <Spinner />}
            {tests?.length === 0 && (
              <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-900">
                No tests are published yet. An administrator can upload a PDF paper in the <Link className="underline" to="/admin">Admin</Link> area.
              </p>
            )}
            <div className="space-y-2">
              {tests?.map((t) => (
                <label key={t.id} className={`flex cursor-pointer items-center gap-3 rounded-lg border p-3 ${testId === t.id ? 'border-brand-600 bg-brand-50' : 'border-slate-200'}`}>
                  <input type="radio" name="test" checked={testId === t.id} onChange={() => setTestId(t.id)} className="accent-brand-600" />
                  <span className="flex-1">
                    <span className="block font-medium">{t.title}</span>
                    <span className="text-xs text-slate-500">{t.question_count} questions · {t.duration_minutes} min · max {t.max_marks} marks</span>
                  </span>
                </label>
              ))}
            </div>
          </div>

          {error && <ErrorBox message={error} />}
          <button className="btn-primary w-full py-3 text-base" disabled={!nameValid || !selected || starting}>
            {starting ? 'Starting…' : 'Start Test'}
          </button>
        </form>
      </section>
    </main>
  )
}
