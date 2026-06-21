import { NavLink, Route, Routes } from 'react-router-dom'
import { AdminDashboardPage } from './pages/AdminDashboardPage'
import { CustomerChatPage } from './pages/CustomerChatPage'

export default function App() {
  return (
    <div className="min-h-screen bg-mist px-4 py-6 text-ink md:px-8">
      <div className="mx-auto max-w-7xl">
        <header className="mb-6 rounded-[2rem] bg-white/80 p-4 shadow-panel backdrop-blur">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-[0.22em] text-coral">
                AI Customer Support Agent
              </p>
              <h1 className="m-0 text-2xl font-semibold tracking-tight">Refund Intelligence Hub</h1>
            </div>
            <nav className="flex gap-3">
              <NavItem to="/">Customer Chat</NavItem>
              <NavItem to="/admin">Admin Dashboard</NavItem>
            </nav>
          </div>
        </header>

        <Routes>
          <Route path="/" element={<CustomerChatPage />} />
          <Route path="/admin" element={<AdminDashboardPage />} />
        </Routes>
      </div>
    </div>
  )
}

type NavItemProps = {
  to: string
  children: string
}

function NavItem({ to, children }: NavItemProps) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `rounded-full px-4 py-2 text-sm font-semibold transition ${
          isActive ? 'bg-ink text-white' : 'bg-mist text-slate-600 hover:bg-slate-200'
        }`
      }
    >
      {children}
    </NavLink>
  )
}
