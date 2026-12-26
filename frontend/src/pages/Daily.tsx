import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, fmt, formatDate, type Daily as DailyData, type DailyUnit } from '../api'
import { ScoreTrendChart } from '../components/charts'
import { ErrorBox, Spinner } from '../components/ui'
import { NAME_KEY } from './Welcome'

const DISPLAY = "'Unbounded','Arial Black',sans-serif"
const NAME_RE = /^[A-Za-z][A-Za-z .'-]{1,59}$/
const STATUS: Record<DailyUnit['status'], { label: string; bar: string; bg: string; ink: string }> = {
  focus: { label: 'Focus', bar: '#dc2626', bg: '#fef2f2', ink: '#991b1b' },
  improve: { label: 'Improve', bar: '#d97706', bg: '#fffbeb', ink: '#7c4a03' },
  strong: { label: 'Strong', bar: '#059669', bg: '#ecfdf5', ink: '#065f46' },
  not_tested: { label: 'Not tested yet', bar: '#c6cbe6', bg: '#eef1fb', ink: '#4d5078' },
}
const ORDER: DailyUnit['status'][] = ['focus', 'improve', 'not_tested', 'strong']

export default function Daily() {
  const navigate = useNavigate()
  const [typed, setTyped] = useState(() => localStorage.getItem(NAME_KEY) ?? '')
  const [name, setName] = useState(typed)
  const [data, setData] = useState<DailyData | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const load = useCallback((who: string) => {
    api.daily(who).then((d) => { setData(d); setError('') }).catch((e) => setError(e.message))
  }, [])
  useEffect(() => { if (name) load(name) }, [name, load])

  function saveName(e: React.FormEvent) {
    e.preventDefault()
    const clean = typed.replace(/\s+/g, ' ').trim()
    if (!NAME_RE.test(clean)) return setError('Enter your name with letters only (at least 2 letters).')
    localStorage.setItem(NAME_KEY, clean)
    setError(''); setData(null); setTyped(clean); setName(clean)
  }

  async function start(begin: () => Promise<{ id: string }>) {
    if (busy) return
    setBusy(true); setError('')
    try {
      navigate(`/exam/${(await begin()).id}`)
    } catch (e) {
      setError((e as Error).message); setBusy(false)
    }
  }

  const last = data?.tests.at(-1)
  const before = data?.tests.at(-2)
  const units = data && [...data.units].sort((a, b) =>
    ORDER.indexOf(a.status) - ORDER.indexOf(b.status) || b.in_paper * (100 - b.mastery) - a.in_paper * (100 - a.mastery))

  return (
    <main className="mx-auto max-w-5xl space-y-10 px-6 py-10">
      <section className="px-7 py-8 sm:px-10 sm:py-10" style={{ borderRadius: 32, background: '#0f4a38', color: '#fff' }}>
        <h1 className="m-0" style={{ fontFamily: DISPLAY, fontWeight: 800, fontSize: 'clamp(30px,4.5vw,48px)', lineHeight: 1.1 }}>
          {name && data ? `${name.split(' ')[0]}, today's 100` : "Today's 100"}
        </h1>
        <p className="mb-0 mt-4 max-w-2xl" style={{ fontSize: 19 }}>
          New questions every day from all 19 chapters of your Zoology syllabus, with an explanation for every answer. Your weak chapters get more questions.
        </p>

        {!name && (
          <form onSubmit={saveName} className="mt-7 flex flex-wrap items-end gap-3">
            <div style={{ flex: '1 1 260px', maxWidth: 380 }}>
              <label htmlFor="dname" className="mb-1.5 block text-base font-semibold">Your name</label>
              <input id="dname" className="input" value={typed} maxLength={60} autoComplete="name" onChange={(e) => setTyped(e.target.value)} />
            </div>
            <BigButton>Continue</BigButton>
          </form>
        )}

        {data && (
          <>
            <p className="mb-0 mt-3 font-semibold" style={{ color: '#ffc21a' }}>
              {data.questions} questions, {data.duration_minutes} minutes, {fmt(data.max_marks)} marks. +1.5 for right, −0.5 for wrong.
            </p>
            <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-4">
              {data.today.status === 'submitted' ? (
                <>
                  <BigButton onClick={() => navigate(`/result/${data.today.attempt_id}`)}>See today's result</BigButton>
                  <TextButton disabled={busy} onClick={() => start(() => api.startDaily(name, true))}>Take another set of 100</TextButton>
                </>
              ) : (
                <BigButton disabled={busy} onClick={() => start(() => api.startDaily(name))}>
                  {busy ? 'Preparing…' : data.today.status === 'in_progress' ? 'Continue my test' : 'Start today\'s test'}
                </BigButton>
              )}
              <TextButton onClick={() => { setName(''); setData(null) }}>Not {name}?</TextButton>
            </div>
          </>
        )}
        {error && <div className="mt-5 max-w-xl"><ErrorBox message={error} /></div>}
      </section>

      {name && !data && !error && <Spinner />}

      {data && units && (
        <>
          <section>
            <Heading>Your progress</Heading>
            {!last ? (
              <p className="m-0">Your scores will be shown here after your first daily test.</p>
            ) : (
              <div className="grid items-start gap-6 md:grid-cols-[1fr_260px]">
                <div className="card p-5">
                  <ScoreTrendChart data={data.tests.map((t, i) => ({
                    label: `Test ${i + 1}`, title: t.title, percentage: t.percentage, score: t.score, max: t.max_score, date: formatDate(t.submitted_at),
                  }))} />
                </div>
                <dl className="m-0 space-y-4">
                  <Figure value={`${last.percentage}%`} label={before ? compare(last.percentage, before.percentage) : 'in your first daily test'} />
                  <Figure value={`${data.streak}`} label={data.streak === 1 ? 'day in a row' : 'days in a row'} />
                  <Figure value={`${data.bank.seen}`} label={`of ${data.bank.facts} facts asked so far`} />
                </dl>
              </div>
            )}
          </section>

          <section>
            <Heading>Your study plan</Heading>
            <p className="mb-5 mt-0">
              {data.tests.length ? 'Chapters with the most marks to gain come first. The plan changes after every test.' : 'Until your first test, the plan follows the marks each chapter carried in the last Lab Assistant paper.'}
            </p>
            <ol className="m-0 grid list-none gap-4 p-0 md:grid-cols-2">
              {data.plan.map((d, i) => (
                <li key={d.day} className={`card p-6 ${i === 0 ? 'md:col-span-2' : ''}`} style={i === 0 ? { background: '#ffc21a' } : undefined}>
                  <div className="font-semibold">{d.day}</div>
                  <div className="mt-1" style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 18 }}>{d.focus}</div>
                  <ul className="mb-0 mt-3 list-disc space-y-1.5 pl-5 text-base">{d.tasks.map((t) => <li key={t}>{t}</li>)}</ul>
                </li>
              ))}
            </ol>
          </section>

          <section>
            <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
              <div>
                <Heading>All 19 chapters</Heading>
                <p className="m-0">From all your Zoology tests. Every practice set has 50 questions and takes about 60 minutes.</p>
              </div>
              <div className="flex flex-wrap gap-3">
                <button className={data.weak.length ? 'btn-secondary' : 'btn-primary'} style={{ minHeight: 56, borderRadius: 28 }} disabled={busy}
                  onClick={() => start(() => api.startPractice(name, { whole_syllabus: true }))}>Practise whole syllabus</button>
                {data.weak.length > 0 && (
                  <button className="btn-primary" disabled={busy} onClick={() => start(() => api.startPractice(name))}>Practise my weak chapters</button>
                )}
              </div>
            </div>
            <ul className="m-0 grid list-none gap-4 p-0 md:grid-cols-2">
              {units.map((u) => {
                const s = STATUS[u.status]
                return (
                  <li key={u.unit} className="card flex flex-col p-5">
                    <div className="flex flex-wrap items-start justify-between gap-x-3 gap-y-1.5">
                      <span className="font-bold">{u.unit}</span>
                      <span className="shrink-0 px-3 py-0.5 text-sm font-semibold" style={{ borderRadius: 14, background: s.bg, color: s.ink }}>{u.status === 'not_tested' && u.total ? 'Too few questions yet' : s.label}</span>
                    </div>
                    <div className="mt-3" style={{ height: 10, borderRadius: 5, background: '#eef1fb' }}>
                      <div style={{ height: 10, borderRadius: 5, width: `${u.mastery}%`, background: s.bar }} />
                    </div>
                    <div className="mb-3 mt-2 text-base" style={{ color: '#4d5078' }}>
                      {u.total ? `${u.correct} of ${u.total} correct (${Math.round(u.mastery)}%). Revise: ${u.revise}` : u.covers}
                    </div>
                    <button className="btn-secondary mt-auto self-start" disabled={busy} aria-label={`Practise ${u.unit}`} onClick={() => start(() => api.startPractice(name, { unit: u.unit }))}>Practise 50 questions</button>
                  </li>
                )
              })}
            </ul>
          </section>
        </>
      )}
    </main>
  )
}

function compare(now: number, then: number) {
  const d = Math.round((now - then) * 10) / 10
  return d > 0 ? `in your last test, up ${d} points` : d < 0 ? `in your last test, down ${-d} points` : 'in your last test, same as before'
}

function Heading({ children }: { children: React.ReactNode }) {
  return <h2 className="mb-3 mt-0" style={{ fontFamily: DISPLAY, fontWeight: 600, fontSize: 26 }}>{children}</h2>
}

function Figure({ value, label }: { value: string; label: string }) {
  return (
    <div className="flex flex-col-reverse">
      <dt className="text-base" style={{ color: '#4d5078' }}>{label}</dt>
      <dd className="m-0 tabular-nums" style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: 32, lineHeight: 1.2 }}>{value}</dd>
    </div>
  )
}

function BigButton({ children, disabled, onClick }: { children: React.ReactNode; disabled?: boolean; onClick?: () => void }) {
  return (
    <button type={onClick ? 'button' : 'submit'} disabled={disabled} onClick={onClick}
      style={{ minHeight: 60, padding: '0 32px', borderRadius: 30, border: 'none', background: '#ffc21a', color: '#14143a', fontSize: 18, fontWeight: 700, cursor: disabled ? 'wait' : 'pointer' }}>
      {children}
    </button>
  )
}

function TextButton({ children, disabled, onClick }: { children: React.ReactNode; disabled?: boolean; onClick: () => void }) {
  return (
    <button type="button" disabled={disabled} onClick={onClick} className="underline"
      style={{ minHeight: 44, border: 'none', background: 'transparent', color: '#fff', fontSize: 17, fontWeight: 600, textUnderlineOffset: 5, cursor: 'pointer' }}>
      {children}
    </button>
  )
}
