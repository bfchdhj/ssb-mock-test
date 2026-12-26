import { useState } from 'react'
import type { Analysis } from '../api'

const priorityCls: Record<string, string> = {
  High: 'bg-red-50 text-red-800 border-red-200',
  Medium: 'bg-amber-50 text-amber-900 border-amber-200',
  Low: 'bg-slate-50 text-slate-700 border-slate-200',
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="card p-5 sm:p-6">
      <h3 className="mb-3 font-bold text-navy-900">{title}</h3>
      {children}
    </section>
  )
}

export default function AnalysisView({ analysis, bySyllabus = false }: { analysis: Analysis; bySyllabus?: boolean }) {
  const [revealed, setRevealed] = useState<Record<number, boolean>>({})
  return (
    <div className="space-y-4">
      <Section title="Performance summary">
        <p className="text-[15px] leading-relaxed text-slate-700">{analysis.summary}</p>
        {analysis.exam_strategy?.length > 0 && (
          <>
            <h4 className="mt-4 mb-1 text-sm font-semibold">Exam strategy</h4>
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-700">
              {analysis.exam_strategy.map((s, i) => <li key={i}>{s}</li>)}
            </ul>
          </>
        )}
      </Section>

      {/* The syllabus check above already shows strong and weak units. */}
      {!bySyllabus && <div className="grid gap-4 md:grid-cols-2">
        <Section title="✔ Strong subjects">
          {analysis.strong_subjects.length === 0 ? <p className="text-sm text-slate-500">No subject reached 70% mastery yet – keep practising.</p> : (
            <ul className="space-y-2 text-sm">
              {analysis.strong_subjects.map((s) => (
                <li key={s.subject} className="flex justify-between gap-2"><span className="font-medium">{s.subject}</span><span className="text-slate-600">{s.mastery}% · {s.comment}</span></li>
              ))}
            </ul>
          )}
        </Section>
        <Section title="✖ Weak subjects">
          {analysis.weak_subjects.length === 0 ? <p className="text-sm text-slate-500">No subject is below 50% mastery. Well done!</p> : (
            <ul className="space-y-2 text-sm">
              {analysis.weak_subjects.map((s) => (
                <li key={s.subject} className="flex justify-between gap-2"><span className="font-medium">{s.subject}</span><span className="text-slate-600">{s.mastery}% · {s.comment}</span></li>
              ))}
            </ul>
          )}
        </Section>
      </div>}

      <Section title="Topics with the most mistakes">
        {analysis.top_mistake_topics.length === 0 ? <p className="text-sm text-slate-500">No mistakes – excellent!</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs text-slate-500 uppercase"><tr><th className="py-1.5">Topic</th><th>{bySyllabus ? 'Syllabus unit' : 'Subject'}</th><th className="text-right">Wrong</th><th className="text-right">Skipped</th><th className="text-right">Mastery</th></tr></thead>
              <tbody>
                {analysis.top_mistake_topics.map((t) => (
                  <tr key={t.subject + t.topic} className="border-t border-slate-100">
                    <td className="py-1.5 font-medium">{t.topic}</td><td className="text-slate-600">{t.subject}</td>
                    <td className="text-right tabular-nums">{t.mistakes}</td><td className="text-right tabular-nums">{t.skipped}</td>
                    <td className="text-right tabular-nums">{t.mastery}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Section>

      {analysis.improvement_topics.length > 0 && (
        <Section title="Recommended topics to improve">
          <ul className="space-y-2">
            {analysis.improvement_topics.map((t, i) => (
              <li key={i} className="flex flex-wrap items-start gap-2 text-sm">
                {t.priority && <span className={`rounded border px-1.5 py-0.5 text-xs font-semibold ${priorityCls[t.priority] ?? priorityCls.Low}`}>{t.priority}</span>}
                <span className="font-medium">{t.topic}</span>
                {t.subject && <span className="text-slate-500">({t.subject})</span>}
                {t.reason && <span className="w-full text-slate-600 sm:w-auto sm:flex-1">– {t.reason}</span>}
              </li>
            ))}
          </ul>
        </Section>
      )}

      <Section title="Personalised 7-day study plan">
        <ol className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {analysis.study_plan.map((d, i) => (
            <li key={i} className="rounded-xl border border-slate-200 bg-gradient-to-b from-slate-50 to-white p-4">
              <div className="chip mb-2 bg-navy-900 font-bold text-gold-300">{d.day}</div>
              <div className="mb-1 font-medium">{d.focus}</div>
              <ul className="list-disc space-y-0.5 pl-4 text-xs text-slate-600">{d.tasks?.map((t, j) => <li key={j}>{t}</li>)}</ul>
            </li>
          ))}
        </ol>
      </Section>

      {analysis.practice_questions.length > 0 && (
        <Section title="Additional practice questions">
          <ol className="space-y-4">
            {analysis.practice_questions.map((q, i) => (
              <li key={i} className="rounded-xl border border-slate-200 p-4 text-sm">
                <div className="mb-1 flex flex-wrap gap-2 text-xs text-slate-500">
                  {q.topic && <span className="rounded bg-slate-100 px-1.5 py-0.5">{q.topic}</span>}
                  {q.source && <span className="rounded bg-brand-50 px-1.5 py-0.5 text-brand-700">{q.source}</span>}
                </div>
                <p className="font-medium">{i + 1}. {q.question}</p>
                <ul className="mt-1 grid gap-1 sm:grid-cols-2">
                  {q.options.map((o, j) => <li key={j} className="text-slate-700"><b>{'ABCDE'[j]}.</b> {o}</li>)}
                </ul>
                {q.answer && (revealed[i] ? (
                  <p className="mt-2 rounded bg-green-50 p-2 text-green-900">Answer: <b>{q.answer}</b>{q.explanation ? ` – ${q.explanation}` : ''}</p>
                ) : (
                  <button className="mt-2 text-xs font-semibold text-brand-600 hover:underline" onClick={() => setRevealed({ ...revealed, [i]: true })}>Show answer</button>
                ))}
              </li>
            ))}
          </ol>
        </Section>
      )}
    </div>
  )
}
