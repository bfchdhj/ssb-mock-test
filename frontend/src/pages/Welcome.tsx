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
      const attempt = await api.startAttempt(testId, cleanName)
      localStorage.setItem(NAME_KEY, cleanName)
      navigate(`/exam/${attempt.id}`, { state: attempt })
    } catch (err) {
      setError((err as Error).message)
      setStarting(false)
    }
  }

  return (
    <>
      {/* ── Yellow hero ───────────────────────────────────── */}
      <section style={{ background: '#FFC21A' }}>
        <div className="mx-auto max-w-5xl px-6 py-14 flex flex-wrap items-center gap-14">

          {/* Left: headline + CTA */}
          <div className="flex-1" style={{ minWidth: 0, flexBasis: 480 }}>
            <h1
              className="m-0 leading-none tracking-tight"
              style={{
                fontFamily: "'Unbounded','Arial Black',sans-serif",
                fontWeight: 800,
                fontSize: 'clamp(32px,4.4vw,60px)',
                letterSpacing: '-0.02em',
                color: '#14143a',
              }}
            >
              Welcome,<br />future officer.
            </h1>
            <p className="mt-5 text-lg font-medium" style={{ color: '#14143a', maxWidth: 460 }}>
              Attempt an SSB-style mock test under real exam conditions, then get an AI-powered analysis of your strengths and a personalised study plan.
            </p>
            <a
              href="#start-form"
              className="mt-7 inline-flex items-center gap-4 no-underline"
              style={{
                minHeight: 68,
                padding: '0 36px',
                borderRadius: 34,
                background: '#2036d6',
                color: '#fff',
                fontSize: 19,
                fontWeight: 700,
                fontFamily: "'Figtree',sans-serif",
                textDecoration: 'none',
              }}
            >
              Start your test
              <svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                <path d="M4 12h16M13 5l7 7-7 7" />
              </svg>
            </a>
          </div>

          {/* Right: tilted sample question cards */}
          <div className="flex-1 flex flex-col gap-5" style={{ minWidth: 0, flexBasis: 380 }}>
            <div
              className="bg-white px-7 py-6"
              style={{ borderRadius: 28, transform: 'rotate(-2.5deg)', alignSelf: 'flex-start', width: '88%' }}
            >
              <div className="font-medium text-base" style={{ color: '#14143a' }}>
                Up 20%, then down 20%. Where does the price end up?
              </div>
              <div className="mt-3 flex flex-wrap items-baseline gap-x-5 gap-y-1" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20 }}>
                <s style={{ textDecorationThickness: 3, textDecorationColor: '#D9480F', color: '#14143a' }}>The same</s>
                <span style={{ color: '#2036d6' }}>4% lower</span>
              </div>
            </div>

            <div
              className="px-7 py-6"
              style={{ borderRadius: 28, transform: 'rotate(2deg)', alignSelf: 'flex-end', width: '88%', background: '#ff8a3d' }}
            >
              <div className="font-medium text-base" style={{ color: '#14143a' }}>
                Out at 20 km/h, back at 30 km/h. Average speed?
              </div>
              <div className="mt-3 flex flex-wrap items-baseline gap-x-5 gap-y-1" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20, color: '#14143a' }}>
                <s style={{ textDecorationThickness: 3 }}>25 km/h</s>
                <span>24 km/h</span>
              </div>
            </div>

            <div
              className="px-7 py-6"
              style={{ borderRadius: 28, transform: 'rotate(-1.5deg)', alignSelf: 'flex-start', width: '88%', background: '#2036d6', color: '#fff' }}
            >
              <div className="font-medium text-base">
                Two coins, at least one head. Chance both are heads?
              </div>
              <div className="mt-3 flex flex-wrap items-baseline gap-x-5 gap-y-1" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20 }}>
                <s style={{ textDecorationThickness: 3, textDecorationColor: '#ff8a3d' }}>1 in 4</s>
                <span style={{ color: '#ffc21a' }}>1 in 3</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Main: form + instructions ─────────────────────── */}
      <main className="mx-auto max-w-5xl px-6 py-14 flex flex-wrap gap-14">

        {/* Entry form */}
        <section id="start-form" style={{ flex: '1 1 360px', minWidth: 0 }}>
          <h2
            className="m-0 mb-6"
            style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 26, lineHeight: 1.25, color: '#14143a' }}
          >
            Candidate entry
          </h2>
          <form onSubmit={start} className="card p-8 space-y-6">
            <div>
              <label className="label" htmlFor="name">Full name</label>
              <input
                id="name"
                className="input"
                autoComplete="name"
                maxLength={60}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Arjun Singh"
              />
              {name && !nameValid && (
                <p className="mt-1.5 text-sm text-critical">Enter at least 2 letters (letters, spaces, . ' - only).</p>
              )}
            </div>

            <div>
              <span className="label">Select test</span>
              {!tests && !error && <Spinner />}
              {tests?.length === 0 && (
                <p className="rounded-2xl p-4 text-base" style={{ background: '#fff9e6', color: '#7c5b00' }}>
                  No tests published yet. An admin can upload a PDF in the{' '}
                  <Link className="font-semibold" to="/admin">Admin</Link> area.
                </p>
              )}
              <div className="space-y-3">
                {tests?.map((t) => (
                  <label
                    key={t.id}
                    className="flex cursor-pointer items-center gap-3 p-4 transition-all duration-150"
                    style={{
                      borderRadius: 18,
                      border: `2px solid ${testId === t.id ? '#2036d6' : '#e2e5f7'}`,
                      background: testId === t.id ? '#eef1fb' : '#fff',
                    }}
                  >
                    <input type="radio" name="test" checked={testId === t.id} onChange={() => setTestId(t.id)} className="accent-brand-600" />
                    <span className="flex-1 min-w-0">
                      <span className="block font-semibold text-brand-900 truncate">{t.title}</span>
                      <span className="text-sm block mt-0.5" style={{ color: '#4d5078' }}>
                        {t.question_count} questions · {t.duration_minutes} min · max {t.max_marks} marks
                      </span>
                    </span>
                  </label>
                ))}
              </div>
            </div>

            {error && <ErrorBox message={error} />}

            <button
              type="submit"
              disabled={!nameValid || !selected || starting}
              className="w-full flex items-center justify-center gap-3"
              style={{
                minHeight: 60,
                borderRadius: 30,
                background: (!nameValid || !selected || starting) ? '#b2bcee' : '#2036d6',
                color: '#fff',
                fontSize: 17,
                fontWeight: 700,
                border: 'none',
                cursor: (!nameValid || !selected || starting) ? 'not-allowed' : 'pointer',
                transition: 'background .15s',
                fontFamily: "'Figtree',sans-serif",
              }}
            >
              {starting ? (
                <>
                  <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
                  Starting…
                </>
              ) : (
                <>
                  Start Test
                  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M4 12h16M13 5l7 7-7 7" />
                  </svg>
                </>
              )}
            </button>
          </form>
        </section>

        {/* Instructions */}
        <section style={{ flex: '999 1 420px', minWidth: 0 }}>
          <h2
            className="m-0 mb-6"
            style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 26, lineHeight: 1.25, color: '#14143a' }}
          >
            How it works
          </h2>
          <div className="space-y-4">
            {[
              ['The timer starts', 'The countdown begins only when you click Start Test — take your time filling in the form above.'],
              ['Navigate freely', '8 questions per page. Use Next, Previous and Preview to jump to any question.'],
              ['Marking scheme', '+1.5 for a correct answer, −0.5 for a wrong one, 0 for unanswered.'],
              ['Auto-save', 'Your answers are saved every few seconds. A warning appears when 5 minutes remain.'],
              ['Auto-submit', 'The test submits automatically when the timer hits zero.'],
            ].map(([title, body], i) => (
              <div key={i} className="card px-6 py-5 flex gap-5 items-start">
                <span
                  className="shrink-0 grid place-items-center text-white text-sm font-black"
                  style={{
                    width: 36,
                    height: 36,
                    borderRadius: 10,
                    background: '#2036d6',
                    fontFamily: "'Unbounded',sans-serif",
                  }}
                >
                  {i + 1}
                </span>
                <div>
                  <div className="font-semibold" style={{ color: '#14143a' }}>{title}</div>
                  <div className="text-sm mt-1" style={{ color: '#4d5078' }}>{body}</div>
                </div>
              </div>
            ))}
          </div>
        </section>
      </main>
    </>
  )
}
