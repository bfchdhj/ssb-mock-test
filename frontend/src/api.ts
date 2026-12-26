// Typed client for the FastAPI backend.

export type Letter = 'A' | 'B' | 'C' | 'D' | 'E'
export const LETTERS: Letter[] = ['A', 'B', 'C', 'D', 'E']

/** File types accepted for an attached answer key. */
export const KEY_FILE_TYPES = '.pdf,.docx,.txt,.csv,.jpg,.jpeg,.png'

export interface TestSummary { id: number; title: string; exam: string; duration_minutes: number; question_count: number; max_marks: number }

export interface ExamQuestion { id: number; number: number; text: string; options: string[]; subject: string }

export interface AttemptState {
  id: string
  candidate_name: string
  status: 'in_progress' | 'submitted'
  paper: { id: number; title: string; duration_minutes: number }
  started_at: string
  deadline: string
  deadline_ts: number
  server_time_ts: number
  answers: Record<string, Letter>
  marked: number[]
  times: Record<string, number>
  questions: ExamQuestion[]
}

export interface Stat { total: number; correct: number; wrong: number; unanswered: number; score: number; accuracy: number; mastery: number }
export interface SubjectStat extends Stat { subject: string }
export interface TopicStat extends Stat { subject: string; topic: string }

export type Difficulty = '' | 'E' | 'M' | 'H'
export const DIFFICULTY: Record<Difficulty, string> = { '': '', E: 'Easy', M: 'Moderate', H: 'Difficult' }

export interface ReviewRow {
  question_id: number; number: number; text: string; options: string[]
  selected: Letter | null; correct_option: Letter | null
  outcome: 'correct' | 'wrong' | 'unanswered'; marks: number; subject: string; topic: string; marked: boolean
  explanation: string; explained_by: string; difficulty: Difficulty; seconds: number | null
}

export interface Analysis {
  summary: string
  overall_assessment: string
  strong_subjects: { subject: string; mastery: number; accuracy: number; comment: string }[]
  weak_subjects: { subject: string; mastery: number; accuracy: number; comment: string }[]
  top_mistake_topics: { subject: string; topic: string; mistakes: number; skipped: number; total: number; mastery: number }[]
  improvement_topics: { topic: string; subject?: string; reason?: string; priority?: string }[]
  study_plan: { day: string; focus: string; tasks: string[] }[]
  practice_questions: { topic?: string; question: string; options: string[]; answer?: string; explanation?: string; source?: string }[]
  exam_strategy: string[]
}

export interface SyllabusTopic { topic: string; total: number; correct: number; wrong: number; unanswered: number; mastery: number }
export interface SyllabusUnit extends Omit<SyllabusTopic, 'topic'> {
  unit: string; covers: string; marks_lost: number
  status: 'focus' | 'improve' | 'strong' | 'not_tested'; topics: SyllabusTopic[]
}
export interface Syllabus { exam: string; matched: number; total_questions: number; units: SyllabusUnit[] }

export interface Result {
  id: string; candidate_name: string
  paper: { id: number; title: string; duration_minutes: number; kind: 'paper' | 'daily' | 'practice' }
  previous: { id: string; title: string; submitted_at: string; percentage: number; accuracy: number } | null
  started_at: string; submitted_at: string; auto_submitted: boolean
  total_questions: number; correct: number; wrong: number; unanswered: number
  score: number; max_score: number; accuracy: number; percentage: number; time_taken_seconds: number
  subjects: SubjectStat[]; topics: TopicStat[]; review: ReviewRow[]
  syllabus: Syllabus | null
  analysis: Analysis | null; analysis_source: string | null; analysis_created_at: string | null
}

export interface HistoryRow {
  id: string; candidate_name: string; paper_id: number; paper_title: string; submitted_at: string
  total_questions: number; correct: number; wrong: number; unanswered: number; score: number; max_score: number
  accuracy: number; percentage: number; time_taken_seconds: number; auto_submitted: boolean
  subjects: SubjectStat[]; analysis_summary: string | null
  improvement_topics: Analysis['improvement_topics']; analysis_source: string | null
}

export interface AdminQuestion {
  id?: number; number?: number; text: string; options: string[]
  correct_option: Letter | null; subject: string; topic: string
  explanation?: string; difficulty?: Difficulty
}

export interface DailyUnit {
  unit: string; covers: string; revise: string; in_paper: number
  total: number; correct: number; wrong: number; unanswered: number; mastery: number; status: SyllabusUnit['status']
}
export interface Daily {
  exam: string; date: string; questions: number; duration_minutes: number; max_marks: number; streak: number
  today: { status: 'new' | 'in_progress' | 'submitted'; attempt_id: string | null; sets: number }
  bank: { facts: number; seen: number; to_retry: number }
  tests: { id: string; title: string; submitted_at: string; score: number; max_score: number; accuracy: number; percentage: number }[]
  units: DailyUnit[]; weak: string[]
  plan: { day: string; focus: string; units: string[]; tasks: string[] }[]
}

export interface PaperSummary {
  id: number; title: string; exam: string; duration_minutes: number; status: 'draft' | 'published'
  source_filename: string | null; created_at: string; question_count: number
  missing_answers: number; attempt_count: number
}

export interface PaperDetail extends PaperSummary {
  extraction_notes: string[]; subjects: string[]; questions: AdminQuestion[]
}

export interface Health {
  status: string
  ocr: { tesseract: boolean }
  ai: { available: boolean; model: string; model_installed: boolean }
  default_admin_token: boolean
}

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) { super(message); this.status = status }
}

const ADMIN_KEY = 'ssb-admin-token'
export const adminToken = {
  get: () => sessionStorage.getItem(ADMIN_KEY) ?? '',
  set: (t: string) => sessionStorage.setItem(ADMIN_KEY, t),
  clear: () => sessionStorage.removeItem(ADMIN_KEY),
}

async function request<T>(path: string, init: RequestInit = {}, admin = false): Promise<T> {
  const headers = new Headers(init.headers)
  if (init.body && !(init.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  if (admin) headers.set('X-Admin-Token', adminToken.get())
  const res = await fetch(path, { ...init, headers })
  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const body = await res.json()
      if (typeof body.detail === 'string') message = body.detail
      else if (Array.isArray(body.detail)) message = body.detail.map((d: { msg: string }) => d.msg.replace(/^Value error, /, '')).join('; ')
    } catch { /* not JSON */ }
    throw new ApiError(res.status, message)
  }
  return res.json() as Promise<T>
}

const json = (body: unknown) => JSON.stringify(body)

/** What the candidate has done so far: answers, marks for review and seconds spent on each question. */
export interface Work { answers: Record<string, Letter>; marked: number[]; times: Record<string, number> }

export const api = {
  health: () => request<Health>('/api/health'),
  exams: () => request<string[]>('/api/exams'),
  tests: () => request<TestSummary[]>('/api/tests'),
  startAttempt: (paper_id: number, candidate_name: string) =>
    request<AttemptState>('/api/attempts', { method: 'POST', body: json({ paper_id, candidate_name }) }),
  attempt: (id: string) => request<AttemptState>(`/api/attempts/${id}`),
  saveAnswers: (id: string, body: Work) =>
    request<{ saved_at: string; answered: number }>(`/api/attempts/${id}/answers`, { method: 'PUT', body: json(body) }),
  submit: (id: string, body: Work, auto: boolean) =>
    request<{ status: string; duplicate: boolean }>(`/api/attempts/${id}/submit`, { method: 'POST', body: json({ ...body, auto }), keepalive: true }),
  daily: (name: string) => request<Daily>(`/api/daily?name=${encodeURIComponent(name)}`),
  startDaily: (candidate_name: string, another = false) =>
    request<AttemptState>('/api/daily/start', { method: 'POST', body: json({ candidate_name, another }) }),
  /** 50 questions: one chapter, all chapters, or (nothing chosen) the weakest chapters. */
  startPractice: (candidate_name: string, pick: { unit?: string; whole_syllabus?: boolean } = {}) =>
    request<AttemptState>('/api/practice/start', { method: 'POST', body: json({ candidate_name, ...pick }) }),
  result: (id: string) => request<Result>(`/api/attempts/${id}/result`),
  analysis: (id: string, regenerate = false) =>
    request<{ analysis: Analysis; source: string; created_at: string }>(`/api/attempts/${id}/analysis?regenerate=${regenerate}`, { method: 'POST' }),
  explain: (id: string, questionId: number) =>
    request<{ explanation: string; explained_by: string }>(`/api/attempts/${id}/questions/${questionId}/explain`, { method: 'POST' }),
  history: (name: string) => request<HistoryRow[]>(`/api/history?name=${encodeURIComponent(name)}`),

  admin: {
    login: () => request<{ ok: boolean }>('/api/admin/login', { method: 'POST' }, true),
    papers: () => request<PaperSummary[]>('/api/admin/papers', {}, true),
    paper: (id: number) => request<PaperDetail>(`/api/admin/papers/${id}`, {}, true),
    create: (title: string, duration_minutes: number, exam: string) =>
      request<PaperDetail>('/api/admin/papers', { method: 'POST', body: json({ title, duration_minutes, exam }) }, true),
    upload: (form: FormData) => request<PaperDetail>('/api/admin/papers/upload', { method: 'POST', body: form }, true),
    update: (id: number, body: { title: string; duration_minutes: number; questions: AdminQuestion[] }) =>
      request<PaperDetail>(`/api/admin/papers/${id}`, { method: 'PUT', body: json(body) }, true),
    moveToExam: (id: number, exam: string) =>
      request<PaperSummary>(`/api/admin/papers/${id}/exam`, { method: 'PUT', body: json({ exam }) }, true),
    answerKeyText: (id: number, text: string) =>
      request<KeyReport>(`/api/admin/papers/${id}/answer-key/text`, { method: 'POST', body: json({ text }) }, true),
    answerKeyFile: (id: number, form: FormData) =>
      request<KeyReport>(`/api/admin/papers/${id}/answer-key`, { method: 'POST', body: form }, true),
    retag: (id: number) => request<PaperDetail>(`/api/admin/papers/${id}/retag`, { method: 'POST' }, true),
    publish: (id: number) => request<PaperDetail>(`/api/admin/papers/${id}/publish`, { method: 'POST' }, true),
    unpublish: (id: number) => request<PaperDetail>(`/api/admin/papers/${id}/unpublish`, { method: 'POST' }, true),
    remove: (id: number) => request<{ ok: boolean }>(`/api/admin/papers/${id}`, { method: 'DELETE' }, true),
  },
}

export interface KeyReport { applied: number; invalid: number[]; unmatched: number[]; paper: PaperDetail }

// ---------------------------------------------------------------- formatting

export function formatHMS(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds))
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60
  return [h, m, sec].map((n) => String(n).padStart(2, '0')).join(':')
}

export function formatDate(iso: string | null): string {
  if (!iso) return '-'
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

export const fmt = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(1))
