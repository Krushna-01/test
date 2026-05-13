import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, Users, Calendar, FileText, Settings, CalendarCheck,
  Clock, BarChart3, Bell, Building2, ShieldCheck, ClipboardList, X,
  LogOut, Briefcase,
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { cn } from '@/lib/utils'

const NAV = {
  admin: [
    { label: 'Dashboard',      icon: LayoutDashboard, to: '/admin' },
    { label: 'Employees',      icon: Users,           to: '/admin/employees' },
    { label: 'Leave Types',    icon: Briefcase,       to: '/admin/leave-types' },
    { label: 'Holidays',       icon: CalendarCheck,   to: '/admin/holidays' },
    { label: 'Leave Policy',   icon: ShieldCheck,     to: '/admin/policy' },
    { label: 'All Leaves',     icon: ClipboardList,   to: '/admin/leaves' },
    { label: 'Reports',        icon: BarChart3,       to: '/admin/reports' },
    { label: 'Departments',    icon: Building2,       to: '/admin/departments' },
  ],
  hr: [
    { label: 'Dashboard',      icon: LayoutDashboard, to: '/hr' },
    { label: 'Employees',      icon: Users,           to: '/hr/employees' },
    { label: 'Leave Types',    icon: Briefcase,       to: '/admin/leave-types' },
    { label: 'All Leaves',     icon: ClipboardList,   to: '/hr/leaves' },
    { label: 'Holidays',       icon: CalendarCheck,   to: '/admin/holidays' },
    { label: 'Reports',        icon: BarChart3,       to: '/hr/reports' },
  ],
  manager: [
    { label: 'Dashboard',      icon: LayoutDashboard, to: '/manager' },
    { label: 'My Leaves',      icon: Calendar,        to: '/employee/my-leaves' },
    { label: 'Apply Leave',    icon: FileText,        to: '/employee/apply' },
    { label: 'Approvals',      icon: Clock,           to: '/manager/approvals' },
    { label: 'Team Calendar',  icon: CalendarCheck,   to: '/manager/team-calendar' },
    { label: 'Leave Balance',  icon: BarChart3,       to: '/employee/balance' },
  ],
  employee: [
    { label: 'Dashboard',      icon: LayoutDashboard, to: '/employee' },
    { label: 'Apply Leave',    icon: FileText,        to: '/employee/apply' },
    { label: 'My Leaves',      icon: Calendar,        to: '/employee/my-leaves' },
    { label: 'Leave Balance',  icon: BarChart3,       to: '/employee/balance' },
    { label: 'Holidays',       icon: CalendarCheck,   to: '/employee/holidays' },
  ],
}

export default function Sidebar({ open, onClose }) {
  const { user, logout } = useAuth()
  const role = user?.role || 'employee'
  const nav = NAV[role] || NAV.employee

  return (
    <>
      {/* Backdrop */}
      {open && (
        <div className="fixed inset-0 z-40 bg-black/50 lg:hidden" onClick={onClose} />
      )}

      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-50 w-64 bg-white dark:bg-gray-900 border-r border-gray-100 dark:border-gray-800',
          'flex flex-col transition-transform duration-200',
          'lg:translate-x-0 lg:static lg:z-auto',
          open ? 'translate-x-0' : '-translate-x-full',
        )}
      >
        {/* Logo */}
        <div className="flex items-center justify-between h-16 px-5 border-b border-gray-100 dark:border-gray-800 shrink-0">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 bg-gradient-to-br from-primary-500 to-purple-600 rounded-xl flex items-center justify-center">
              <CalendarCheck size={16} className="text-white" />
            </div>
            <span className="text-lg font-black text-gray-900 dark:text-white tracking-tight">LeaveFlow</span>
          </div>
          <button onClick={onClose} className="lg:hidden p-1.5 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-800">
            <X size={16} className="text-gray-500" />
          </button>
        </div>

        {/* User pill */}
        <div className="px-4 py-3 border-b border-gray-100 dark:border-gray-800 shrink-0">
          <div className="flex items-center gap-3 px-3 py-2.5 rounded-xl bg-primary-50 dark:bg-primary-900/20">
            <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center text-white text-sm font-bold shrink-0">
              {(user?.full_name || user?.email || 'U')[0].toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-gray-800 dark:text-white truncate">
                {user?.full_name || user?.email}
              </p>
              <p className="text-xs text-primary-600 dark:text-primary-400 capitalize font-medium">{role}</p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-0.5">
          {nav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to !== '/admin' && item.to !== '/hr' && item.to !== '/manager' && item.to !== '/employee'}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary-600 text-white shadow-sm'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white',
                )
              }
            >
              <item.icon size={17} />
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* Logout */}
        <div className="px-3 py-3 border-t border-gray-100 dark:border-gray-800 shrink-0">
          <button
            onClick={logout}
            className="flex items-center gap-3 w-full px-3.5 py-2.5 rounded-xl text-sm font-medium text-gray-600 dark:text-gray-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-900/20 transition-colors"
          >
            <LogOut size={17} />
            Sign Out
          </button>
        </div>
      </aside>
    </>
  )
}
