import { lazy, Suspense } from 'react'
import { NavLink, Route, Routes, useLocation } from 'react-router-dom'
import DiagramsMenu from './components/DiagramsMenu'
import Welcome from './pages/Welcome'
import Exam from './pages/Exam'
import { Spinner } from './components/ui'

const ResultPage   = lazy(() => import('./pages/Result'))
const Daily        = lazy(() => import('./pages/Daily'))
const Analysis     = lazy(() => import('./pages/Analysis'))
const Diagrams     = lazy(() => import('./pages/Diagrams'))
const History      = lazy(() => import('./pages/History'))
const AdminPapers  = lazy(() => import('./pages/AdminPapers'))
const AdminPaperEdit = lazy(() => import('./pages/AdminPaperEdit'))

function NavItem({ to, children }: { to: string; children: React.ReactNode }) {
  return (
    <NavLink
      to={to}
      end={to === '/'}
      className={({ isActive }) =>
        isActive
          ? 'flex items-center px-5 py-2 rounded-full bg-brand-900 text-white text-sm font-semibold'
          : 'flex items-center px-5 py-2 rounded-full text-brand-900 text-sm font-semibold hover:bg-black/10 transition-colors'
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
        <header className="no-print" style={{ background: '#FFC21A' }}>
          <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-6 py-5">
            <NavLink
              to="/"
              className="text-brand-900 no-underline"
              style={{ fontFamily: "'Unbounded', 'Arial Black', sans-serif", fontWeight: 800, fontSize: 22 }}
            >
              SSB Mock Test
            </NavLink>
            <nav className="flex gap-2 flex-wrap">
              <NavItem to="/">Home</NavItem>
              <NavItem to="/daily">Daily Test</NavItem>
              <DiagramsMenu />
              <NavItem to="/analysis">Analysis</NavItem>
              <NavItem to="/history">History</NavItem>
              <NavItem to="/admin">Admin</NavItem>
            </nav>
          </div>
        </header>
      )}
      <Suspense fallback={<Spinner />}>
        <Routes>
          <Route path="/"                        element={<Welcome />} />
          <Route path="/exam/:attemptId"         element={<Exam />} />
          <Route path="/result/:attemptId"       element={<ResultPage />} />
          <Route path="/daily"                   element={<Daily />} />
          <Route path="/analysis"                element={<Analysis />} />
          <Route path="/diagrams/:id?"           element={<Diagrams />} />
          <Route path="/history"                 element={<History />} />
          <Route path="/admin"                   element={<AdminPapers />} />
          <Route path="/admin/papers/:paperId"   element={<AdminPaperEdit />} />
          <Route path="*" element={<p className="p-10 text-center text-brand-900/50">Page not found.</p>} />
        </Routes>
      </Suspense>
    </div>
  )
}
