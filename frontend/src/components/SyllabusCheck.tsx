import { fmt, type Syllabus, type SyllabusUnit } from '../api'

const GROUPS: { status: SyllabusUnit['status']; title: string; help: string; bar: string; bg: string; ink: string }[] = [
  { status: 'focus', title: 'Focus on these first', help: 'Below 50% correct', bar: '#dc2626', bg: '#fef2f2', ink: '#991b1b' },
  { status: 'improve', title: 'Improve these', help: '50% to 69% correct', bar: '#d97706', bg: '#fffbeb', ink: '#7c4a03' },
  { status: 'strong', title: 'Strong', help: '70% or more correct', bar: '#059669', bg: '#ecfdf5', ink: '#065f46' },
]

export default function SyllabusCheck({ syllabus }: { syllabus: Syllabus }) {
  const notTested = syllabus.units.filter((u) => u.status === 'not_tested')
  return (
    <section className="card p-7">
      <h2 className="m-0 mb-1" style={{ fontFamily: "'Unbounded',sans-serif", fontWeight: 600, fontSize: 20, color: '#14143a' }}>
        Syllabus check
      </h2>
      <p className="mb-5 text-sm" style={{ color: '#4d5078' }}>
        {syllabus.matched} of {syllabus.total_questions} questions matched to the {syllabus.exam} syllabus. Units that cost you the most marks come first.
      </p>

      <div className="space-y-6">
        {GROUPS.map((g) => {
          const units = syllabus.units.filter((u) => u.status === g.status).sort((a, b) => b.marks_lost - a.marks_lost)
          if (!units.length) return null
          return (
            <div key={g.status}>
              <h3 className="mb-3 flex flex-wrap items-baseline gap-2 text-base font-bold" style={{ color: '#14143a' }}>
                <span className="px-3 py-1 text-sm" style={{ borderRadius: 20, background: g.bg, color: g.ink }}>{g.title} ({units.length})</span>
                <span className="text-xs font-medium" style={{ color: '#4d5078' }}>{g.help}</span>
              </h3>
              <ul className="grid gap-3 md:grid-cols-2">
                {units.map((u) => <Unit key={u.unit} u={u} bar={g.bar} />)}
              </ul>
            </div>
          )
        })}

        {notTested.length > 0 && (
          <div>
            <h3 className="mb-3 text-base font-bold" style={{ color: '#14143a' }}>
              <span className="px-3 py-1 text-sm" style={{ borderRadius: 20, background: '#eef1fb', color: '#4d5078' }}>Not in this test ({notTested.length})</span>
            </h3>
            <ul className="space-y-1.5 text-sm" style={{ color: '#4d5078' }}>
              {notTested.map((u) => <li key={u.unit}><b style={{ color: '#14143a' }}>{u.unit}:</b> {u.covers}</li>)}
            </ul>
          </div>
        )}
      </div>
    </section>
  )
}

function Unit({ u, bar }: { u: SyllabusUnit; bar: string }) {
  const weak = u.topics.filter((t) => t.wrong + t.unanswered > 0)
  return (
    <li className="p-4" style={{ borderRadius: 18, border: '1px solid #e2e5f7' }}>
      <div className="flex items-baseline justify-between gap-3">
        <span className="font-semibold" style={{ color: '#14143a' }}>{u.unit}</span>
        <span className="shrink-0 text-sm font-semibold tabular-nums" style={{ color: '#4d5078' }}>{u.correct} of {u.total}</span>
      </div>
      <div className="mt-2" style={{ height: 8, borderRadius: 4, background: '#eef1fb' }}>
        <div style={{ height: 8, borderRadius: 4, width: `${u.mastery}%`, background: bar }} />
      </div>
      <p className="mt-2 text-xs" style={{ color: '#4d5078' }}>
        {u.marks_lost > 0 ? `${fmt(u.marks_lost)} marks lost` : 'Full marks'}{u.total < 3 ? ' · only a few questions, so treat this as a hint' : ''}
      </p>
      {u.topics.length > 1 && weak.length > 0 ? (
        <ul className="mt-2 space-y-1 text-sm" style={{ color: '#14143a' }}>
          {weak.map((t) => (
            <li key={t.topic} className="flex justify-between gap-3">
              <span>{t.topic}</span><span className="shrink-0 tabular-nums" style={{ color: '#4d5078' }}>{t.correct} of {t.total}</span>
            </li>
          ))}
        </ul>
      ) : weak.length > 0 && <p className="mt-2 text-sm" style={{ color: '#14143a' }}>Revise: {weak[0].topic === u.unit ? u.covers : weak[0].topic}</p>}
    </li>
  )
}
