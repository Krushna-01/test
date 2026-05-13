import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, XCircle, Eye } from 'lucide-react'
import { Link } from 'react-router-dom'
import toast from 'react-hot-toast'
import api, { getErrorMessage } from '@/lib/api'
import { Card } from '@/components/ui/Card'
import { Table, Thead, Tbody, Th, Td, Tr } from '@/components/ui/Table'
import Button from '@/components/ui/Button'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate, formatDateTime } from '@/lib/utils'

export default function MyLeaves() {
  const qc = useQueryClient()
  const [status, setStatus] = useState('')
  const [year, setYear] = useState(new Date().getFullYear())
  const [viewApp, setViewApp] = useState(null)
  const [cancelReason, setCancelReason] = useState('')
  const [cancelApp, setCancelApp] = useState(null)

  const { data: apps = [], isLoading } = useQuery({
    queryKey: ['my-leaves', status, year],
    queryFn: () => api.get('/leave-applications/', {
      params: { status: status || undefined, year }
    }).then(r => r.data),
  })

  const cancelMut = useMutation({
    mutationFn: ({ id, reason }) => api.post(`/leave-applications/${id}/cancel`, { reason }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['my-leaves'] })
      toast.success('Leave cancelled')
      setCancelApp(null); setCancelReason('')
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">My Leave Applications</h1>
          <p className="text-gray-500 text-sm">{apps.length} applications</p>
        </div>
        <div className="flex items-center gap-3">
          <select className="input-base w-36" value={status} onChange={e => setStatus(e.target.value)}>
            <option value="">All Status</option>
            {['pending','approved','rejected','cancelled'].map(s => (
              <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
            ))}
          </select>
          <select className="input-base w-28" value={year} onChange={e => setYear(+e.target.value)}>
            {[2023, 2024, 2025, 2026].map(y => <option key={y} value={y}>{y}</option>)}
          </select>
          <Link to="/employee/apply">
            <Button><Plus size={16} /> Apply Leave</Button>
          </Link>
        </div>
      </div>

      <Card>
        {isLoading ? (
          <div className="flex justify-center py-16"><Spinner size={28} /></div>
        ) : (
          <Table>
            <Thead>
              <tr>
                <Th>App #</Th><Th>Leave Type</Th>
                <Th>From</Th><Th>To</Th><Th>Days</Th>
                <Th>Status</Th><Th>Applied On</Th><Th>Actions</Th>
              </tr>
            </Thead>
            <Tbody>
              {apps.length === 0 ? (
                <Tr><Td colSpan={8} className="text-center py-10 text-gray-400">No applications found</Td></Tr>
              ) : apps.map(a => (
                <Tr key={a.id}>
                  <Td className="font-mono text-xs text-primary-600">{a.application_number}</Td>
                  <Td>
                    <span className="flex items-center gap-1.5 text-sm font-medium">
                      <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: a.leave_type?.color }} />
                      {a.leave_type?.name}
                    </span>
                  </Td>
                  <Td className="whitespace-nowrap text-sm">{formatDate(a.from_date)}</Td>
                  <Td className="whitespace-nowrap text-sm">{formatDate(a.to_date)}</Td>
                  <Td className="text-center font-bold text-gray-700 dark:text-gray-300">{a.total_days}</Td>
                  <Td><Badge status={a.status}>{a.status}</Badge></Td>
                  <Td className="text-xs text-gray-400 whitespace-nowrap">{formatDate(a.created_at)}</Td>
                  <Td>
                    <div className="flex items-center gap-1">
                      <button onClick={() => setViewApp(a)}
                        className="p-1.5 rounded-lg hover:bg-primary-50 text-gray-400 hover:text-primary-600 transition-colors">
                        <Eye size={14} />
                      </button>
                      {['pending', 'approved'].includes(a.status) && (
                        <button onClick={() => setCancelApp(a)}
                          className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
                          <XCircle size={14} />
                        </button>
                      )}
                    </div>
                  </Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        )}
      </Card>

      {/* Detail modal */}
      <Modal open={!!viewApp} onClose={() => setViewApp(null)} title="Leave Application Details">
        {viewApp && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              {[
                ['Application #', viewApp.application_number],
                ['Leave Type', viewApp.leave_type?.name],
                ['From Date', formatDate(viewApp.from_date)],
                ['To Date', formatDate(viewApp.to_date)],
                ['Total Days', viewApp.total_days],
                ['Status', viewApp.status],
              ].map(([label, value]) => (
                <div key={label} className="bg-gray-50 dark:bg-gray-800 rounded-xl px-4 py-3">
                  <p className="text-xs text-gray-400 mb-0.5">{label}</p>
                  <p className="font-semibold text-gray-800 dark:text-white capitalize">{value}</p>
                </div>
              ))}
            </div>
            <div className="bg-gray-50 dark:bg-gray-800 rounded-xl px-4 py-3">
              <p className="text-xs text-gray-400 mb-1">Reason</p>
              <p className="text-sm text-gray-700 dark:text-gray-300">{viewApp.reason}</p>
            </div>
            {viewApp.first_approver && (
              <div className="bg-gray-50 dark:bg-gray-800 rounded-xl px-4 py-3">
                <p className="text-xs text-gray-400 mb-1">Manager Approval</p>
                <p className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  {viewApp.first_approver.full_name} — <Badge status={viewApp.first_approver_status}>{viewApp.first_approver_status || 'Pending'}</Badge>
                </p>
                {viewApp.first_approver_comment && <p className="text-xs text-gray-500 mt-1">{viewApp.first_approver_comment}</p>}
              </div>
            )}
          </div>
        )}
      </Modal>

      {/* Cancel modal */}
      <Modal open={!!cancelApp} onClose={() => setCancelApp(null)} title="Cancel Leave Application" size="sm">
        <div className="space-y-4">
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Are you sure you want to cancel your <strong>{cancelApp?.leave_type?.name}</strong> from{' '}
            <strong>{formatDate(cancelApp?.from_date)}</strong> to <strong>{formatDate(cancelApp?.to_date)}</strong>?
          </p>
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Reason (Optional)</label>
            <textarea className="input-base resize-none" rows={2} value={cancelReason} onChange={e => setCancelReason(e.target.value)} />
          </div>
          <div className="flex gap-3">
            <Button
              variant="danger"
              loading={cancelMut.isPending}
              onClick={() => cancelMut.mutate({ id: cancelApp.id, reason: cancelReason })}
              className="flex-1"
            >Cancel Application</Button>
            <Button type="button" variant="secondary" onClick={() => setCancelApp(null)}>Keep It</Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
