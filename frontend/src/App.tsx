import { lazy, Suspense } from 'react'
import { NavLink, Route, Routes, useLocation } from 'react-router-dom'
import Welcome from './pages/Welcome'
import Exam from './pages/Exam'
import { Spinner } from './components/ui'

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
        `rounded-md px-3 py-1.5 text-sm font-medium ${isActive ? 'bg-white/15 text-white' : 'text-brand-100 hover:text-white'}`
      }
    >
      {children}
    </NavLink>
  )
}

export default function App() {
  const inExam = useLocation().pathname.startsWith('/exam/')
  return (
    <div className="min-h-screen">
      {!inExam && (
        <header className="no-print bg-brand-800 text-white">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
            <NavLink to="/" className="flex items-center gap-2 font-bold tracking-wide">
              <span aria-hidden className="grid h-8 w-8 place-items-center rounded-md bg-white text-brand-800">★</span>
              SSB Mock Test
            </NavLink>
            <nav className="flex gap-1">
              <NavItem to="/">Take Test</NavItem>
              <NavItem to="/history">History</NavItem>
              <NavItem to="/admin">Admin</NavItem>
            </nav>
          </div>
        </header>
      )}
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
  )
}
