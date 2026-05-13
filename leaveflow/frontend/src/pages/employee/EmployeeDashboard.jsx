import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { CalendarCheck, Clock, FileText, TrendingUp, ArrowRight } from 'lucide-react'
import api from '@/lib/api'
import { Card, CardHeader, CardBody, StatCard } from '@/components/ui/Card'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function EmployeeDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['employee-dashboard'],
    queryFn: () => api.get('/dashboard/employee').then(r => r.data),
    refetchInterval: 60_000,
  })

  if (isLoading) return <div className="flex items-center justify-center h-64"><Spinner size={32} /></div>

  const { employee, leave_balances, recent_leaves, upcoming_leaves, pending_count, upcoming_holidays } = data || {}

  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div className="bg-gradient-to-r from-primary-600 to-purple-700 rounded-3xl p-6 text-white">
        <p className="text-primary-200 text-sm font-medium">Good day,</p>
        <h1 className="text-2xl font-black mt-0.5">{employee?.full_name}</h1>
        <p className="text-primary-200 text-sm mt-1">{employee?.designation} · {employee?.department}</p>
        <div className="flex gap-3 mt-4">
          <Link to="/employee/apply"
            className="inline-flex items-center gap-2 px-4 py-2 bg-white/20 hover:bg-white/30 rounded-xl text-sm font-semibold transition-colors">
            <FileText size={15} /> Apply Leave
          </Link>
          <Link to="/employee/balance"
            className="inline-flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-xl text-sm font-semibold transition-colors">
            <TrendingUp size={15} /> View Balance
          </Link>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard title="Pending Applications" value={pending_count || 0} icon={Clock} color="yellow" />
        <StatCard title="Upcoming Leaves"      value={upcoming_leaves?.length || 0} icon={CalendarCheck} color="blue" />
        <StatCard title="Leave Types Available" value={leave_balances?.filter(b => b.available > 0).length || 0} icon={TrendingUp} color="green" />
      </div>

      {/* Leave balances */}
      <Card>
        <CardHeader>
          <h2 className="font-bold text-gray-800 dark:text-white">Leave Balance — {new Date().getFullYear()}</h2>
          <Link to="/employee/balance" className="text-sm text-primary-600 hover:underline flex items-center gap-1">
            View all <ArrowRight size={13} />
          </Link>
        </CardHeader>
        <CardBody>
          <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-3">
            {(leave_balances || []).slice(0, 8).map((b, i) => (
              <div key={i} className="p-3.5 rounded-2xl border border-gray-100 dark:border-gray-800 hover:border-gray-200 dark:hover:border-gray-700 transition-colors">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold px-2 py-0.5 rounded-lg text-white" style={{ backgroundColor: b.color }}>
                    {b.code}
                  </span>
                  <span className="text-xs text-gray-400">{b.used}/{b.total} used</span>
                </div>
                <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">{b.leave_type}</p>
                <p className="text-2xl font-black text-gray-900 dark:text-white">{b.available}</p>
                <p className="text-xs text-gray-400">days available</p>
                {/* Progress bar */}
                <div className="mt-2 h-1.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{ width: `${b.total > 0 ? Math.min((b.used / b.total) * 100, 100) : 0}%`, backgroundColor: b.color }}
                  />
                </div>
              </div>
            ))}
          </div>
        </CardBody>
      </Card>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Recent leaves */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white">Recent Applications</h2>
            <Link to="/employee/my-leaves" className="text-sm text-primary-600 hover:underline flex items-center gap-1">
              View all <ArrowRight size={13} />
            </Link>
          </CardHeader>
          <CardBody className="space-y-2.5">
            {(recent_leaves || []).length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-6">No leave applications yet</p>
            ) : recent_leaves.map(a => (
              <div key={a.id} className="flex items-center gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-800 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors">
                <div className="w-2 h-8 rounded-full shrink-0" style={{ backgroundColor: a.color }} />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-gray-800 dark:text-gray-100">{a.leave_type}</p>
                  <p className="text-xs text-gray-400">{formatDate(a.from_date)} → {formatDate(a.to_date)} · {a.total_days} days</p>
                </div>
                <Badge status={a.status}>{a.status}</Badge>
              </div>
            ))}
          </CardBody>
        </Card>

        {/* Upcoming holidays */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <CalendarCheck size={16} className="text-emerald-500" /> Upcoming Holidays
            </h2>
          </CardHeader>
          <CardBody className="space-y-2.5">
            {(upcoming_holidays || []).length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-6">No upcoming holidays</p>
            ) : upcoming_holidays.map((h, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-emerald-50 dark:bg-emerald-900/20">
                <div className="w-10 h-10 rounded-xl bg-emerald-100 dark:bg-emerald-900/30 flex items-center justify-center shrink-0">
                  <CalendarCheck size={16} className="text-emerald-600" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-gray-800 dark:text-gray-100">{h.name}</p>
                  <p className="text-xs text-gray-400">{formatDate(h.date)} · {h.type}</p>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>
      </div>
    </div>
  )
}
