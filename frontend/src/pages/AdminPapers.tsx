import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { adminToken, api, formatDate, type Health, type PaperSummary } from '../api'
import AdminGate from '../components/AdminGate'
import { EmptyState, ErrorBox, PageHeader, Spinner } from '../components/ui'
import { IconFile, IconLogout, IconPlus, IconUpload } from '../components/icons'

export default function AdminPapers() {
  return <AdminGate><PapersInner /></AdminGate>
}

function PapersInner() {
  const navigate = useNavigate()
  const [papers, setPapers] = useState<PaperSummary[] | null>(null)
  const [health, setHealth] = useState<Health | null>(null)
  const [error, setError] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState('')
  const [duration, setDuration] = useState(60)
  const [forceOcr, setForceOcr] = useState(false)
  const [keyText, setKeyText] = useState('')
  const [uploading, setUploading] = useState(false)

  const refresh = () => api.admin.papers().then(setPapers).catch((e) => setError(e.message))
  useEffect(() => { refresh(); api.health().then(setHealth).catch(() => {}) }, [])

  async function upload(e: React.FormEvent) {
    e.preventDefault()
    if (!file) return
    setUploading(true); setError('')
    const form = new FormData()
    form.append('file', file)
    form.append('title', title)
    form.append('duration_minutes', String(duration))
    form.append('force_ocr', String(forceOcr))
    form.append('answer_key_text', keyText)
    try {
      const paper = await api.admin.upload(form)
      navigate(`/admin/papers/${paper.id}`)
    } catch (err) { setError((err as Error).message) } finally { setUploading(false) }
  }

  async function createBlank() {
    try {
      const p = await api.admin.create(title || 'Untitled paper', duration)
      navigate(`/admin/papers/${p.id}`)
    } catch (err) { setError((err as Error).message) }
  }

  async function act(fn: () => Promise<unknown>) {
    setError('')
    try { await fn(); await refresh() } catch (err) { setError((err as Error).message) }
  }

  return (
    <main className="mx-auto max-w-6xl animate-fade-up space-y-6 px-4 py-8">
      <PageHeader eyebrow="Admin" title="Question papers" subtitle="Upload PDF papers, review the extracted questions and publish tests."
        actions={<button className="btn-ghost text-xs" onClick={() => { adminToken.clear(); location.reload() }}><IconLogout className="h-4 w-4" /> Sign out</button>} />

      {health && (
        <div className="flex flex-wrap gap-2 text-xs">
          <span className={`rounded-full px-2.5 py-1 ${health.ocr.tesseract ? 'bg-green-50 text-green-800' : 'bg-amber-50 text-amber-900'}`}>
            {health.ocr.tesseract ? '✓ Tesseract OCR available' : '⚠ Tesseract not found – scanned PDFs cannot be read'}
          </span>
          <span className={`rounded-full px-2.5 py-1 ${health.ai.available && health.ai.model_installed ? 'bg-green-50 text-green-800' : 'bg-amber-50 text-amber-900'}`}>
            {health.ai.available
              ? health.ai.model_installed ? `✓ Ollama ready (${health.ai.model})` : `⚠ Ollama running but model missing – run: ollama pull ${health.ai.model}`
              : '⚠ Ollama not running – analysis will use the offline rule-based mode'}
          </span>
        </div>
      )}

      <form onSubmit={upload} className="card grid gap-4 p-5 md:grid-cols-2">
        <div className="md:col-span-2"><h2 className="flex items-center gap-2 text-lg font-bold"><span className="grid h-8 w-8 place-items-center rounded-lg bg-brand-50 text-brand-700"><IconUpload className="h-4 w-4" /></span>Upload a PDF question paper</h2>
          <p className="text-sm text-slate-500">Questions and options are extracted automatically (OCR is used for scanned pages). You can review everything before publishing.</p></div>
        <div>
          <span className="label">PDF file (max 20 MB)</span>
          <label htmlFor="pdf" className={`flex cursor-pointer items-center gap-3 rounded-xl border-2 border-dashed p-4 transition ${file ? 'border-brand-400 bg-brand-50/60' : 'border-slate-300 hover:border-brand-300 hover:bg-slate-50'}`}>
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-white text-brand-600 shadow-sm"><IconFile className="h-5 w-5" /></span>
            <span className="min-w-0 text-sm">
              <span className="block truncate font-semibold">{file ? file.name : 'Choose a PDF file'}</span>
              <span className="text-xs text-slate-500">{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : 'Text or scanned PDFs are both supported'}</span>
            </span>
          </label>
          <input id="pdf" type="file" accept="application/pdf,.pdf" className="sr-only" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </div>
        <div className="grid grid-cols-3 gap-3">
          <div className="col-span-2"><label className="label" htmlFor="title">Title</label><input id="title" className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. NDA GAT Mock 1" /></div>
          <div><label className="label" htmlFor="dur">Minutes</label><input id="dur" type="number" min={1} max={600} className="input" value={duration} onChange={(e) => setDuration(Number(e.target.value))} /></div>
        </div>
        <div className="md:col-span-2">
          <label className="label" htmlFor="key">Answer key (optional)</label>
          <textarea id="key" rows={2} className="input font-mono" value={keyText} onChange={(e) => setKeyText(e.target.value)} placeholder="1-A, 2-C, 3-B …  (you can also add it later, or include an 'Answer Key' section in the PDF)" />
        </div>
        <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={forceOcr} onChange={(e) => setForceOcr(e.target.checked)} className="accent-brand-600" /> Force OCR on every page (for poor-quality PDFs)</label>
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={createBlank}><IconPlus className="h-4 w-4" /> Blank paper</button>
          <button className="btn-primary" disabled={!file || uploading}>{uploading ? 'Extracting… (OCR can take a while)' : <><IconUpload className="h-4 w-4" /> Upload & extract</>}</button>
        </div>
      </form>

      {error && <ErrorBox message={error} />}
      {!papers ? <Spinner /> : (
        <section className="card overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="bg-slate-50 text-[11px] tracking-wide text-slate-500 uppercase">
              <tr><th className="px-4 py-2">Title</th><th>Status</th><th className="text-right">Questions</th><th className="text-right">No answer</th><th className="text-right">Attempts</th><th>Created</th><th className="px-4 text-right">Actions</th></tr>
            </thead>
            <tbody>
              {papers.length === 0 && <tr><td colSpan={7} className="p-4"><EmptyState icon={<IconFile className="h-6 w-6" />} title="No papers yet">Upload a PDF question paper above to create your first test.</EmptyState></td></tr>}
              {papers.map((p) => (
                <tr key={p.id} className="border-t border-slate-100">
                  <td className="px-4 py-3 font-medium"><Link to={`/admin/papers/${p.id}`} className="hover:underline">{p.title}</Link><div className="text-xs text-slate-500">{p.duration_minutes} min{p.source_filename ? ` · ${p.source_filename}` : ''}</div></td>
                  <td><span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${p.status === 'published' ? 'bg-green-50 text-green-800' : 'bg-slate-100 text-slate-700'}`}>{p.status === 'published' ? '● Published' : '○ Draft'}</span></td>
                  <td className="text-right tabular-nums">{p.question_count}</td>
                  <td className={`text-right tabular-nums ${p.missing_answers ? 'font-semibold text-amber-700' : ''}`}>{p.missing_answers}</td>
                  <td className="text-right tabular-nums">{p.attempt_count}</td>
                  <td className="text-slate-600">{formatDate(p.created_at)}</td>
                  <td className="space-x-2 px-4 text-right whitespace-nowrap">
                    <Link className="text-xs font-semibold text-brand-600 hover:underline" to={`/admin/papers/${p.id}`}>{p.status === 'draft' ? 'Review & edit' : 'View'}</Link>
                    {p.status === 'draft'
                      ? <button className="text-xs font-semibold text-green-700 hover:underline" onClick={() => act(() => api.admin.publish(p.id))}>Publish</button>
                      : p.attempt_count === 0 && <button className="text-xs font-semibold text-slate-600 hover:underline" onClick={() => act(() => api.admin.unpublish(p.id))}>Unpublish</button>}
                    {p.attempt_count === 0 && (
                      <button className="text-xs font-semibold text-red-700 hover:underline" onClick={() => confirm(`Delete "${p.title}"?`) && act(() => api.admin.remove(p.id))}>Delete</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </main>
  )
}
