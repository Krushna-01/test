import { useQuery } from '@tanstack/react-query'
import {
  Users, CalendarOff, Clock, Layers, TrendingUp,
  CalendarCheck, Building2, AlertCircle,
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, Legend,
} from 'recharts'
import api from '@/lib/api'
import { StatCard, Card, CardHeader, CardBody } from '@/components/ui/Card'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function AdminDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['admin-dashboard'],
    queryFn: () => api.get('/dashboard/admin').then((r) => r.data),
    refetchInterval: 60_000,
  })

  if (isLoading) return (
    <div className="flex items-center justify-center h-64"><Spinner size={32} /></div>
  )

  const { stats, monthly_stats, leave_breakdown, department_stats, recent_applications, upcoming_holidays } = data || {}

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Admin Dashboard</h1>
        <p className="text-gray-500 text-sm mt-0.5">Overview of your organization's leave status</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard title="Total Employees"    value={stats?.total_employees}    icon={Users}        color="primary" />
        <StatCard title="On Leave Today"     value={stats?.on_leave_today}     icon={CalendarOff}  color="red"     />
        <StatCard title="Pending Approvals"  value={stats?.pending_approvals}  icon={Clock}        color="yellow"  />
        <StatCard title="Leave Types Active" value={stats?.total_leave_types}  icon={Layers}       color="purple"  />
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {/* Monthly bar chart */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <TrendingUp size={16} className="text-primary-500" /> Monthly Leave Applications
            </h2>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={monthly_stats} barSize={28}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Bar dataKey="count" fill="#6366f1" radius={[6, 6, 0, 0]} name="Applications" />
              </BarChart>
            </ResponsiveContainer>
          </CardBody>
        </Card>

        {/* Leave type pie */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white">Leave by Type</h2>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie
                  data={leave_breakdown?.filter(d => d.count > 0)}
                  cx="50%" cy="50%" innerRadius={55} outerRadius={90}
                  dataKey="count" nameKey="name"
                >
                  {leave_breakdown?.filter(d => d.count > 0).map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Legend iconType="circle" iconSize={10} wrapperStyle={{ fontSize: 11 }} />
              </PieChart>
            </ResponsiveContainer>
          </CardBody>
        </Card>
      </div>

      {/* Bottom row */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {/* Recent applications */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white">Recent Leave Applications</h2>
          </CardHeader>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50">
                <tr>
                  {['#', 'Employee', 'Leave Type', 'Dates', 'Days', 'Status'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide whitespace-nowrap">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {(recent_applications || []).map((a) => (
                  <tr key={a.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                    <td className="px-4 py-3.5 font-mono text-xs text-gray-500">{a.application_number}</td>
                    <td className="px-4 py-3.5 font-medium text-gray-800 dark:text-gray-200">{a.employee_name}</td>
                    <td className="px-4 py-3.5 text-gray-600 dark:text-gray-400">{a.leave_type}</td>
                    <td className="px-4 py-3.5 text-gray-500 text-xs whitespace-nowrap">{formatDate(a.from_date)} — {formatDate(a.to_date)}</td>
                    <td className="px-4 py-3.5 text-center font-semibold text-gray-700 dark:text-gray-300">{a.total_days}</td>
                    <td className="px-4 py-3.5"><Badge status={a.status}>{a.status}</Badge></td>
                  </tr>
                ))}
                {!recent_applications?.length && (
                  <tr><td colSpan={6} className="py-8 text-center text-sm text-gray-400">No recent applications</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </Card>

        {/* Upcoming holidays */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <CalendarCheck size={16} className="text-emerald-500" /> Upcoming Holidays
            </h2>
          </CardHeader>
          <CardBody className="space-y-3">
            {(upcoming_holidays || []).length === 0 && (
              <p className="text-sm text-gray-400 text-center py-4">No upcoming holidays</p>
            )}
            {(upcoming_holidays || []).map((h, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-800">
                <div className="w-10 h-10 rounded-xl bg-emerald-100 dark:bg-emerald-900/30 flex items-center justify-center shrink-0">
                  <CalendarCheck size={16} className="text-emerald-600" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-gray-800 dark:text-white">{h.name}</p>
                  <p className="text-xs text-gray-400">{formatDate(h.date)} · {h.type}</p>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>
      </div>

      {/* Department stats */}
      {department_stats?.some(d => d.count > 0) && (
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <Building2 size={16} className="text-blue-500" /> Department Leave Statistics (This Year)
            </h2>
          </CardHeader>
          <CardBody>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={department_stats} barSize={24}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="department" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Leave Days" />
              </BarChart>
            </ResponsiveContainer>
          </CardBody>
        </Card>
      )}
    </div>
  )
}
