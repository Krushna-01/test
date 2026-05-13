import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Users, Clock, CalendarOff, CheckCircle, ArrowRight } from 'lucide-react'
import api from '@/lib/api'
import { StatCard, Card, CardHeader, CardBody } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function ManagerDashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['manager-dashboard'],
    queryFn: () => api.get('/dashboard/manager').then(r => r.data),
    refetchInterval: 60_000,
  })

  if (isLoading) return <div className="flex items-center justify-center h-64"><Spinner size={32} /></div>

  const { stats, team_on_leave, pending_applications } = data || {}

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Manager Dashboard</h1>
        <p className="text-gray-500 text-sm">Overview of your team's leave status</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard title="Team Size"        value={stats?.team_size}        icon={Users}      color="primary" />
        <StatCard title="On Leave Today"   value={stats?.on_leave_today}   icon={CalendarOff} color="red"    />
        <StatCard title="Pending Approvals" value={stats?.pending_approvals} icon={Clock}     color="yellow" />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Team on leave today */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white">Team on Leave Today</h2>
            <Link to="/manager/team-calendar">
              <Button size="sm" variant="ghost">View Calendar <ArrowRight size={13} /></Button>
            </Link>
          </CardHeader>
          <CardBody className="space-y-2.5">
            {(team_on_leave || []).length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-6">Everyone is at work today 🎉</p>
            ) : team_on_leave.map((t, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-800">
                <div className="w-9 h-9 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center text-primary-600 font-bold text-sm shrink-0">
                  {t.employee[0]}
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-gray-800 dark:text-gray-100 text-sm">{t.employee}</p>
                  <p className="text-xs text-gray-400">{t.leave_type} · {formatDate(t.from_date)} → {formatDate(t.to_date)}</p>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>

        {/* Pending approvals */}
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <Clock size={16} className="text-yellow-500" /> Pending Approvals
            </h2>
            <Link to="/manager/approvals">
              <Button size="sm" variant="ghost">View All <ArrowRight size={13} /></Button>
            </Link>
          </CardHeader>
          <CardBody className="space-y-2.5">
            {(pending_applications || []).length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-6">No pending approvals 🎉</p>
            ) : pending_applications.map((a, i) => (
              <div key={i} className="p-3.5 rounded-xl border border-yellow-100 bg-yellow-50 dark:bg-yellow-900/10 dark:border-yellow-900/30">
                <div className="flex items-start justify-between mb-1">
                  <p className="font-semibold text-gray-800 dark:text-gray-100 text-sm">{a.employee_name}</p>
                  <Badge status="pending">Pending</Badge>
                </div>
                <p className="text-xs text-gray-500">{a.leave_type} · {a.total_days} days</p>
                <p className="text-xs text-gray-400">{formatDate(a.from_date)} → {formatDate(a.to_date)}</p>
              </div>
            ))}
          </CardBody>
        </Card>
      </div>
    </div>
  )
}
