import { useEffect, useState } from 'react'
import { adminToken, api, type Health } from '../api'
import { ErrorBox } from './ui'

/** Asks for the admin token (stored for this browser tab only) before showing admin pages. */
export default function AdminGate({ children }: { children: React.ReactNode }) {
  const [ok, setOk] = useState<boolean | null>(adminToken.get() ? null : false)
  const [token, setToken] = useState('')
  const [error, setError] = useState('')
  const [health, setHealth] = useState<Health | null>(null)

  useEffect(() => {
    api.health().then(setHealth).catch(() => {})
    if (adminToken.get()) api.admin.login().then(() => setOk(true)).catch(() => { adminToken.clear(); setOk(false) })
  }, [])

  async function login(e: React.FormEvent) {
    e.preventDefault()
    adminToken.set(token)
    try { await api.admin.login(); setOk(true); setError('') } catch (err) { adminToken.clear(); setError((err as Error).message) }
  }

  if (ok === null) return null
  if (!ok) {
    return (
      <main className="mx-auto max-w-md px-4 py-10">
        <form onSubmit={login} className="card space-y-4 p-6">
          <h1 className="text-xl font-bold">Admin sign-in</h1>
          <p className="text-sm text-slate-600">Enter the admin token configured in <code>backend/.env</code> (<code>ADMIN_TOKEN</code>).</p>
          {health?.default_admin_token && (
            <p className="rounded bg-amber-50 p-2 text-xs text-amber-900">The server is using the default token <code>change-me</code>. Set your own <code>ADMIN_TOKEN</code> before sharing this app.</p>
          )}
          <input type="password" className="input" autoComplete="current-password" value={token} onChange={(e) => setToken(e.target.value)} placeholder="Admin token" />
          {error && <ErrorBox message={error} />}
          <button className="btn-primary w-full" disabled={!token}>Sign in</button>
        </form>
      </main>
    )
  }
  return <>{children}</>
}
