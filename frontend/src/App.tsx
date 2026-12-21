import { lazy, Suspense } from 'react'
import { NavLink, Route, Routes, useLocation } from 'react-router-dom'
import Welcome from './pages/Welcome'
import Exam from './pages/Exam'
import { Spinner } from './components/ui'
import { Emblem } from './components/icons'

// Chart-heavy and admin pages are loaded on demand.
const ResultPage = lazy(() => import('./pages/Result'))
const History = lazy(() => import('./pages/History'))
const AdminPapers = lazy(() => import('./pages/AdminPapers'))
const AdminPaperEdit = lazy(() => import('./pages/AdminPaperEdit'))

function NavItem({ to, children }: { to: string; children: React.ReactNode }) {
  return (
    <NavLink
      to={to}
      end={to === '/'}
      className={({ isActive }) =>
        `rounded-lg px-3 py-1.5 text-sm font-medium transition ${isActive ? 'bg-white/12 text-white ring-1 ring-white/15' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`
      }
    >
      {children}
    </NavLink>
  )
}

export default function App() {
  const inExam = useLocation().pathname.startsWith('/exam/')
  return (
    <div className="flex min-h-screen flex-col">
      {!inExam && (
        <header className="no-print sticky top-0 z-40 border-b border-white/5 bg-navy-950 text-white">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-2.5">
            <NavLink to="/" className="flex items-center gap-2.5">
              <Emblem className="h-9 w-9" />
              <span className="leading-tight">
                <span className="block font-display text-[15px] font-bold tracking-wide">SSB Mock Test</span>
                <span className="block text-[11px] font-medium tracking-[0.18em] text-gold-400 uppercase">Prepare · Practise · Prevail</span>
              </span>
            </NavLink>
            <nav className="flex gap-1">
              <NavItem to="/">Take Test</NavItem>
              <NavItem to="/history">History</NavItem>
              <NavItem to="/admin">Admin</NavItem>
            </nav>
          </div>
        </header>
      )}
      <div className="flex-1">
        <Suspense fallback={<Spinner />}>
          <Routes>
            <Route path="/" element={<Welcome />} />
            <Route path="/exam/:attemptId" element={<Exam />} />
            <Route path="/result/:attemptId" element={<ResultPage />} />
            <Route path="/history" element={<History />} />
            <Route path="/admin" element={<AdminPapers />} />
            <Route path="/admin/papers/:paperId" element={<AdminPaperEdit />} />
            <Route path="*" element={<p className="p-8 text-center">Page not found.</p>} />
          </Routes>
        </Suspense>
      </div>
      {!inExam && (
        <footer className="no-print border-t border-slate-200 py-6 text-center text-xs text-slate-500">
          SSB Mock Test · runs entirely on your own computer · AI by Ollama
        </footer>
      )}
    </div>
  )
}
