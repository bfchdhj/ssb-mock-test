import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { KEY_FILE_TYPES, api, LETTERS, type AdminQuestion, type Letter, type PaperDetail } from '../api'
import AdminGate from '../components/AdminGate'
import { ErrorBox, Spinner } from '../components/ui'

export default function AdminPaperEdit() {
  return <AdminGate><EditInner /></AdminGate>
}

type Filter = 'all' | 'missing' | 'problems'

function EditInner() {
  const paperId = Number(useParams().paperId)
  const [paper, setPaper] = useState<PaperDetail | null>(null)
  const [title, setTitle] = useState('')
  const [duration, setDuration] = useState(60)
  const [questions, setQuestions] = useState<AdminQuestion[]>([])
  const [dirty, setDirty] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [keyText, setKeyText] = useState('')
  const [filter, setFilter] = useState<Filter>('all')

  function load(p: PaperDetail) {
    setPaper(p); setTitle(p.title); setDuration(p.duration_minutes); setQuestions(p.questions); setDirty(false)
  }
  useEffect(() => { api.admin.paper(paperId).then(load).catch((e) => setError(e.message)) }, [paperId])

  const readOnly = paper?.status === 'published'

  async function run(fn: () => Promise<void>) {
    setBusy(true); setError(''); setNotice('')
    try { await fn() } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }

  const save = () => api.admin.update(paperId, { title, duration_minutes: duration, questions }).then(load)

  const onSave = () => run(async () => { await save(); setNotice('Changes saved.') })
  const onPublish = () => run(async () => { if (dirty) await save()
    if (keyText.trim()) { load((await api.admin.answerKeyText(paperId, keyText)).paper); setKeyText('') }  // a pasted key that was not applied yet
    load(await api.admin.publish(paperId)); setNotice('Published! Candidates can now take this test.') })
  const onUnpublish = () => run(async () => load(await api.admin.unpublish(paperId)))
  const onRetag = () => run(async () => { if (dirty) await save(); load(await api.admin.retag(paperId)); setNotice('Subjects and topics re-detected.') })

  const applyKey = (file?: File) => run(async () => {
    if (dirty) await save()
    let report
    if (file) { const f = new FormData(); f.append('file', file); report = await api.admin.answerKeyFile(paperId, f) }
    else { report = await api.admin.answerKeyText(paperId, keyText); setKeyText('') }
    load(report.paper)
    const extra = [
      report.unmatched.length ? `no question numbered ${report.unmatched.slice(0, 15).join(', ')}` : '',
      report.invalid.length ? `answer letter has no matching option for Q${report.invalid.join(', Q')}` : '',
    ].filter(Boolean).join('; ')
    setNotice(`Applied ${report.applied} answers.${extra ? ' Skipped: ' + extra + '.' : ''}`)
  })

  function update(i: number, patch: Partial<AdminQuestion>) {
    setQuestions((qs) => qs.map((q, j) => (j === i ? { ...q, ...patch } : q)))
    setDirty(true)
  }
  function remove(i: number) {
    if (!confirm(`Delete question ${i + 1}?`)) return
    setQuestions((qs) => qs.filter((_, j) => j !== i)); setDirty(true)
  }
  function add() {
    setQuestions((qs) => [...qs, { text: '', options: ['', '', '', ''], correct_option: null, subject: 'General Knowledge', topic: 'General' }])
    setDirty(true); setFilter('all')
    requestAnimationFrame(() => window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' }))
  }

  if (error && !paper) return <main className="mx-auto max-w-xl p-6"><ErrorBox message={error} /></main>
  if (!paper) return <Spinner />

  const hasProblem = (q: AdminQuestion) => !q.text.trim() || q.options.length < 2 || q.options.some((o) => !o.trim())
  const missing = questions.filter((q) => !q.correct_option).length
  const problems = questions.filter(hasProblem).length
  const visible = questions.map((q, i) => [q, i] as const).filter(([q]) => filter === 'all' || (filter === 'missing' ? !q.correct_option : hasProblem(q)))

  return (
    <main className="mx-auto max-w-5xl animate-fade-up space-y-5 px-4 py-8 pb-28">
      <Link to="/admin" className="text-sm text-brand-600 hover:underline">← All papers</Link>

      <section className="card grid gap-4 p-5 sm:grid-cols-4">
        <div className="sm:col-span-3"><label className="label" htmlFor="t">Title</label>
          <input id="t" className="input" value={title} disabled={readOnly} onChange={(e) => { setTitle(e.target.value); setDirty(true) }} /></div>
        <div><label className="label" htmlFor="d">Duration (minutes)</label>
          <input id="d" type="number" min={1} max={600} className="input" value={duration} disabled={readOnly} onChange={(e) => { setDuration(Number(e.target.value)); setDirty(true) }} /></div>
        <div className="flex flex-wrap gap-2 text-xs sm:col-span-4">
          <span className="rounded-full bg-slate-100 px-2.5 py-1">{paper.exam}</span>
          <span className="rounded-full bg-slate-100 px-2.5 py-1">{questions.length} questions</span>
          <span className={`rounded-full px-2.5 py-1 ${missing ? 'bg-amber-50 text-amber-900' : 'bg-green-50 text-green-800'}`}>{missing ? `${missing} without correct answer` : '✓ All answers set'}</span>
          {problems > 0 && <span className="rounded-full bg-amber-50 px-2.5 py-1 text-amber-900">{problems} need fixing</span>}
          <span className={`rounded-full px-2.5 py-1 ${readOnly ? 'bg-green-50 text-green-800' : 'bg-slate-100'}`}>{readOnly ? '● Published (read-only)' : '○ Draft'}</span>
        </div>
        {paper.extraction_notes.length > 0 && (
          <ul className="list-disc space-y-0.5 rounded-lg bg-blue-50 p-3 pl-7 text-sm text-blue-900 sm:col-span-4">
            {paper.extraction_notes.map((n, i) => <li key={i}>{n}</li>)}
          </ul>
        )}
      </section>

      {!readOnly && (
        <section className="card space-y-3 p-5">
          <h2 className="text-lg font-bold">Answer key</h2>
          <p className="text-sm text-slate-500">Paste a key such as <code>1-A, 2-C, 3-B</code> (one per line also works), or attach a document: PDF, Word (.docx), photo, .txt or .csv. You can also set answers individually below.</p>
          <textarea rows={3} className="input font-mono" value={keyText} onChange={(e) => setKeyText(e.target.value)} placeholder="1-A 2-C 3-B 4-D …" />
          <div className="flex flex-wrap items-center gap-2">
            <button className="btn-primary" disabled={!keyText.trim() || busy} onClick={() => applyKey()}>Apply pasted key</button>
            <label className="btn-secondary cursor-pointer">
              Attach document
              <input type="file" accept={KEY_FILE_TYPES} className="sr-only" onChange={(e) => { const f = e.target.files?.[0]; if (f) applyKey(f); e.target.value = '' }} />
            </label>
          </div>
        </section>
      )}

      {notice && <div role="status" className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-900">{notice}</div>}
      {error && <ErrorBox message={error} />}

      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex gap-1" role="tablist">
          {([['all', `All (${questions.length})`], ['missing', `No answer (${missing})`], ['problems', `Needs fixing (${problems})`]] as [Filter, string][]).map(([f, label]) => (
            <button key={f} role="tab" aria-selected={filter === f} onClick={() => setFilter(f)} className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${filter === f ? 'bg-navy-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}`}>{label}</button>
          ))}
        </div>
        {!readOnly && <button className="btn-secondary text-xs" disabled={busy} onClick={onRetag}>Auto-detect subjects</button>}
      </div>

      <datalist id="subjects">{paper.subjects.map((s) => <option key={s} value={s} />)}</datalist>

      {visible.map(([q, i]) => (
        <article key={q.id ?? `new-${i}`} className={`card space-y-3 p-4 ${hasProblem(q) || !q.correct_option ? 'border-amber-300' : ''}`}>
          <div className="flex items-center justify-between">
            <span className="grid h-8 min-w-8 place-items-center rounded-lg bg-navy-900 px-2 font-display text-sm font-bold text-gold-300">{i + 1}</span>
            {!readOnly && <button className="text-xs font-semibold text-red-700 hover:underline" onClick={() => remove(i)}>Delete</button>}
          </div>
          <textarea rows={2} className="input" aria-label={`Question ${i + 1} text`} value={q.text} disabled={readOnly} onChange={(e) => update(i, { text: e.target.value })} placeholder="Question text" />
          <fieldset className="space-y-2">
            <legend className="mb-1 text-xs text-slate-500">Options – select the correct one</legend>
            {q.options.map((o, j) => (
              <div key={j} className="flex items-center gap-2">
                <label className="flex items-center gap-1.5 text-sm font-semibold" title="Correct answer">
                  <input type="radio" name={`correct-${i}`} className="accent-green-700" disabled={readOnly} checked={q.correct_option === LETTERS[j]} onChange={() => update(i, { correct_option: LETTERS[j] })} />
                  {LETTERS[j]}
                </label>
                <input className="input" aria-label={`Question ${i + 1} option ${LETTERS[j]}`} value={o} disabled={readOnly} onChange={(e) => update(i, { options: q.options.map((x, k) => (k === j ? e.target.value : x)) })} />
                {!readOnly && q.options.length > 2 && (
                  <button className="px-2 text-slate-400 hover:text-red-700" aria-label="Remove option" onClick={() => {
                    const options = q.options.filter((_, k) => k !== j)
                    const idx = q.correct_option ? LETTERS.indexOf(q.correct_option) : -1
                    const correct: Letter | null = idx === j ? null : idx > j ? LETTERS[idx - 1] : q.correct_option
                    update(i, { options, correct_option: correct })
                  }}>✕</button>
                )}
              </div>
            ))}
            {!readOnly && q.options.length < 5 && (
              <button className="text-xs font-semibold text-brand-600 hover:underline" onClick={() => update(i, { options: [...q.options, ''] })}>+ Add option</button>
            )}
          </fieldset>
          <div className="grid gap-2 sm:grid-cols-2">
            <div><label className="label text-xs">Subject</label><input list="subjects" className="input" value={q.subject} disabled={readOnly} onChange={(e) => update(i, { subject: e.target.value })} /></div>
            <div><label className="label text-xs">Topic</label><input className="input" value={q.topic} disabled={readOnly} onChange={(e) => update(i, { topic: e.target.value })} /></div>
          </div>
        </article>
      ))}

      {!readOnly && <button className="btn-secondary w-full border-dashed" onClick={add}>+ Add question</button>}

      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-2 px-4 py-3">
          <span className="text-sm text-slate-600">{dirty ? 'Unsaved changes' : readOnly ? 'Published papers are read-only.' : 'All changes saved'}</span>
          <div className="flex gap-2">
            {readOnly ? (
              paper.attempt_count === 0
                ? <button className="btn-secondary" disabled={busy} onClick={onUnpublish}>Unpublish to edit</button>
                : <span className="text-xs text-slate-500">{paper.attempt_count} candidate attempt(s) – locked</span>
            ) : (
              <>
                <button className="btn-secondary" disabled={busy || !dirty} onClick={onSave}>Save</button>
                <button className="btn-success" disabled={busy || questions.length === 0} onClick={onPublish}>Save & publish</button>
              </>
            )}
          </div>
        </div>
      </div>
    </main>
  )
}
