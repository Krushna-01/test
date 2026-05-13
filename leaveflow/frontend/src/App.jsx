import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from '@/contexts/AuthContext'
import AppShell from '@/components/layout/AppShell'

// Pages
import Login              from '@/pages/Login'
import AdminDashboard     from '@/pages/admin/AdminDashboard'
import EmployeeManagement from '@/pages/admin/EmployeeManagement'
import LeaveTypes         from '@/pages/admin/LeaveTypes'
import HolidayCalendar    from '@/pages/admin/HolidayCalendar'
import Reports            from '@/pages/admin/Reports'
import Departments        from '@/pages/admin/Departments'
import AllLeaves          from '@/pages/admin/AllLeaves'
import EmployeeDashboard  from '@/pages/employee/EmployeeDashboard'
import ApplyLeave         from '@/pages/employee/ApplyLeave'
import MyLeaves           from '@/pages/employee/MyLeaves'
import LeaveBalance       from '@/pages/employee/LeaveBalance'
import Holidays           from '@/pages/employee/Holidays'
import ManagerDashboard   from '@/pages/manager/ManagerDashboard'
import Approvals          from '@/pages/manager/Approvals'
import HRDashboard        from '@/pages/hr/HRDashboard'

const ROLE_HOME = {
  admin: '/admin', hr: '/hr', manager: '/manager', employee: '/employee',
}

function PrivateRoute({ children, roles }) {
  const { user, isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user?.role)) return <Navigate to={ROLE_HOME[user?.role] || '/employee'} replace />
  return children
}

function AppRoutes() {
  const { user, isAuthenticated } = useAuth()

  return (
    <Routes>
      <Route path="/login" element={
        isAuthenticated ? <Navigate to={ROLE_HOME[user?.role] || '/employee'} replace /> : <Login />
      } />

      <Route element={<PrivateRoute><AppShell /></PrivateRoute>}>
        {/* Admin routes */}
        <Route path="/admin" element={<PrivateRoute roles={['admin']}><AdminDashboard /></PrivateRoute>} />
        <Route path="/admin/employees" element={<PrivateRoute roles={['admin']}><EmployeeManagement /></PrivateRoute>} />
        <Route path="/admin/leave-types" element={<PrivateRoute roles={['admin', 'hr']}><LeaveTypes /></PrivateRoute>} />
        <Route path="/admin/holidays" element={<PrivateRoute roles={['admin', 'hr']}><HolidayCalendar /></PrivateRoute>} />
        <Route path="/admin/reports" element={<PrivateRoute roles={['admin']}><Reports /></PrivateRoute>} />
        <Route path="/admin/departments" element={<PrivateRoute roles={['admin']}><Departments /></PrivateRoute>} />
        <Route path="/admin/leaves" element={<PrivateRoute roles={['admin', 'hr']}><AllLeaves /></PrivateRoute>} />

        {/* HR routes */}
        <Route path="/hr" element={<PrivateRoute roles={['hr']}><HRDashboard /></PrivateRoute>} />
        <Route path="/hr/employees" element={<PrivateRoute roles={['hr']}><EmployeeManagement /></PrivateRoute>} />
        <Route path="/hr/leaves" element={<PrivateRoute roles={['hr']}><AllLeaves /></PrivateRoute>} />
        <Route path="/hr/reports" element={<PrivateRoute roles={['hr']}><Reports /></PrivateRoute>} />

        {/* Manager routes */}
        <Route path="/manager" element={<PrivateRoute roles={['manager']}><ManagerDashboard /></PrivateRoute>} />
        <Route path="/manager/approvals" element={<PrivateRoute roles={['manager', 'hr', 'admin']}><Approvals /></PrivateRoute>} />
        <Route path="/manager/team-calendar" element={<PrivateRoute roles={['manager']}><Approvals /></PrivateRoute>} />

        {/* Employee routes (all roles) */}
        <Route path="/employee" element={<EmployeeDashboard />} />
        <Route path="/employee/apply" element={<ApplyLeave />} />
        <Route path="/employee/my-leaves" element={<MyLeaves />} />
        <Route path="/employee/balance" element={<LeaveBalance />} />
        <Route path="/employee/holidays" element={<Holidays />} />
      </Route>

      <Route path="/" element={
        isAuthenticated
          ? <Navigate to={ROLE_HOME[user?.role] || '/employee'} replace />
          : <Navigate to="/login" replace />
      } />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  )
}
