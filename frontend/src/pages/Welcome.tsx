import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, type TestSummary } from '../api'
import { ErrorBox, Spinner } from '../components/ui'
import ZoologyHero from '../components/ZoologyHero'

export const NAME_KEY = 'ssb-candidate-name'
const EXAM_KEY = 'ssb-exam'
const TESTS_PER_PAGE = 3
const NAME_RE = /^[A-Za-z][A-Za-z .'-]{1,59}$/

export default function Welcome() {
  const navigate = useNavigate()
  const [tests, setTests] = useState<TestSummary[] | null>(null)
  const [exams, setExams] = useState<string[]>([])
  const [exam, setExam] = useState('')
  const [page, setPage] = useState(0)
  const [testId, setTestId] = useState<number | null>(null)
  const [name, setName] = useState(() => localStorage.getItem(NAME_KEY) ?? '')
  const [error, setError] = useState('')
  const [starting, setStarting] = useState(false)

  useEffect(() => {
    Promise.all([api.exams(), api.tests()])
      .then(([names, all]) => {
        const saved = localStorage.getItem(EXAM_KEY) ?? ''
        const first = names.includes(saved) ? saved : names[0] ?? ''
        setExams(names); setTests(all); setExam(first)
        setTestId(all.find((t) => t.exam === first)?.id ?? null)
      })
      .catch((e) => setError(e.message))
  }, [])

  const cleanName = name.replace(/\s+/g, ' ').trim()
  const nameValid = NAME_RE.test(cleanName)
  const examTests = tests?.filter((t) => t.exam === exam)
  const selected = examTests?.find((t) => t.id === testId)
  const pages = Math.max(1, Math.ceil((examTests?.length ?? 0) / TESTS_PER_PAGE))
  const pageTests = examTests?.slice(page * TESTS_PER_PAGE, (page + 1) * TESTS_PER_PAGE)

  function goToPage(next: number) {
    setPage(next)
    setTestId(examTests?.[next * TESTS_PER_PAGE]?.id ?? null) // never leave a hidden test selected
  }

  function chooseExam(name: string) {
    setExam(name)
    setPage(0)
    localStorage.setItem(EXAM_KEY, name)
    setTestId(tests?.find((t) => t.exam === name)?.id ?? null)
  }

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
      <ZoologyHero />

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
              <label className="label" htmlFor="exam">Exam paper</label>
              <select id="exam" className="input" value={exam} disabled={!exams.length} onChange={(e) => chooseExam(e.target.value)}>
                {exams.map((x) => <option key={x} value={x}>{x}</option>)}
              </select>
            </div>

            <div>
              <span className="label">Select test</span>
              {!tests && !error && <Spinner />}
              {examTests?.length === 0 && (
                <p className="rounded-2xl p-4 text-base" style={{ background: '#fff9e6', color: '#7c5b00' }}>
                  No tests published for {exam} yet. An admin can upload a PDF in the{' '}
                  <Link className="font-semibold" to="/admin">Admin</Link> area.
                </p>
              )}
              <div className="space-y-3">
                {pageTests?.map((t) => (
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
              {pages > 1 && (
                <nav className="mt-4 flex items-center justify-between" aria-label="More tests">
                  <PageArrow label="Previous tests" disabled={page === 0} onClick={() => goToPage(page - 1)} path="M20 12H5M11 5l-7 7 7 7" />
                  <span className="text-sm font-semibold tabular-nums" style={{ color: '#4d5078' }} aria-live="polite">
                    {pageTests!.length > 1 ? `${page * TESTS_PER_PAGE + 1}–${page * TESTS_PER_PAGE + pageTests!.length}` : examTests!.length} of {examTests!.length} tests
                  </span>
                  <PageArrow label="Next tests" disabled={page === pages - 1} onClick={() => goToPage(page + 1)} path="M4 12h15M13 5l7 7-7 7" />
                </nav>
              )}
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
              ['Syllabus check', 'Zoology results show which syllabus units to focus on, improve and keep up.'],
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

function PageArrow({ label, disabled, onClick, path }: { label: string; disabled: boolean; onClick: () => void; path: string }) {
  return (
    <button
      type="button"
      aria-label={label}
      disabled={disabled}
      onClick={onClick}
      className="grid place-items-center"
      style={{ width: 48, height: 48, borderRadius: 24, border: 'none', background: disabled ? '#e2e5f7' : '#0f4a38', color: disabled ? '#7a7ea6' : '#fff', cursor: disabled ? 'not-allowed' : 'pointer' }}
    >
      <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d={path} /></svg>
    </button>
  )
}
