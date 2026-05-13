import { useQuery } from '@tanstack/react-query'
import { Users, CalendarOff, Clock, BarChart3 } from 'lucide-react'
import api from '@/lib/api'
import { StatCard, Card, CardHeader, CardBody } from '@/components/ui/Card'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function HRDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['admin-dashboard'],
    queryFn: () => api.get('/dashboard/admin').then(r => r.data),
    refetchInterval: 60_000,
  })

  if (isLoading) return <div className="flex items-center justify-center h-64"><Spinner size={32} /></div>

  const { stats, recent_applications, upcoming_holidays } = data || {}

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">HR Dashboard</h1>
        <p className="text-gray-500 text-sm">Manage employee leave and approvals</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard title="Total Employees"   value={stats?.total_employees}   icon={Users}      color="primary" />
        <StatCard title="On Leave Today"    value={stats?.on_leave_today}    icon={CalendarOff} color="red"    />
        <StatCard title="Pending Approvals" value={stats?.pending_approvals} icon={Clock}       color="yellow" />
        <StatCard title="Leave Types"       value={stats?.total_leave_types} icon={BarChart3}   color="purple" />
      </div>

      <Card>
        <CardHeader>
          <h2 className="font-bold text-gray-800 dark:text-white">Recent Leave Applications</h2>
        </CardHeader>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 dark:bg-gray-800/50">
              <tr>
                {['#', 'Employee', 'Leave Type', 'Dates', 'Days', 'Status'].map(h => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {(recent_applications || []).map(a => (
                <tr key={a.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                  <td className="px-4 py-3.5 font-mono text-xs text-gray-500">{a.application_number}</td>
                  <td className="px-4 py-3.5 font-medium text-gray-800 dark:text-gray-200">{a.employee_name}</td>
                  <td className="px-4 py-3.5 text-gray-600 dark:text-gray-400">{a.leave_type}</td>
                  <td className="px-4 py-3.5 text-xs text-gray-500">{formatDate(a.from_date)} — {formatDate(a.to_date)}</td>
                  <td className="px-4 py-3.5 text-center font-bold">{a.total_days}</td>
                  <td className="px-4 py-3.5"><Badge status={a.status}>{a.status}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  )
}
