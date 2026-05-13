import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Search, Filter, CheckCircle, XCircle, MessageSquare } from 'lucide-react'
import toast from 'react-hot-toast'
import api, { getErrorMessage } from '@/lib/api'
import { Card, CardBody } from '@/components/ui/Card'
import { Table, Thead, Tbody, Th, Td, Tr } from '@/components/ui/Table'
import Button from '@/components/ui/Button'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function AllLeaves() {
  const qc = useQueryClient()
  const [status, setStatus] = useState('')
  const [year, setYear] = useState(new Date().getFullYear())
  const [actionModal, setActionModal] = useState(null) // { app, action }
  const [comment, setComment] = useState('')

  const { data: apps = [], isLoading } = useQuery({
    queryKey: ['all-leaves', status, year],
    queryFn: () => api.get('/leave-applications/', { params: { status: status || undefined, year } }).then(r => r.data),
  })

  const approveMut = useMutation({
    mutationFn: ({ id, action, comment }) => api.post(`/leave-applications/${id}/approve`, { action, comment }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['all-leaves'] })
      toast.success('Done')
      setActionModal(null); setComment('')
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">All Leave Applications</h1>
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
        </div>
      </div>

      <Card>
        {isLoading ? (
          <div className="flex justify-center py-16"><Spinner size={28} /></div>
        ) : (
          <Table>
            <Thead>
              <tr>
                <Th>App #</Th><Th>Employee</Th><Th>Leave Type</Th>
                <Th>From</Th><Th>To</Th><Th>Days</Th>
                <Th>Status</Th><Th>Actions</Th>
              </tr>
            </Thead>
            <Tbody>
              {apps.length === 0 ? (
                <Tr><Td colSpan={8} className="text-center py-10 text-gray-400">No applications found</Td></Tr>
              ) : apps.map(a => (
                <Tr key={a.id}>
                  <Td className="font-mono text-xs text-gray-500">{a.application_number}</Td>
                  <Td>
                    <p className="font-semibold text-gray-800 dark:text-gray-200">{a.employee?.full_name}</p>
                    <p className="text-xs text-gray-400">{a.employee?.employee_id}</p>
                  </Td>
                  <Td>
                    <span className="flex items-center gap-1.5 text-sm">
                      <span className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: a.leave_type?.color }} />
                      {a.leave_type?.name}
                    </span>
                  </Td>
                  <Td className="whitespace-nowrap text-sm">{formatDate(a.from_date)}</Td>
                  <Td className="whitespace-nowrap text-sm">{formatDate(a.to_date)}</Td>
                  <Td className="text-center font-bold text-gray-700 dark:text-gray-300">{a.total_days}</Td>
                  <Td><Badge status={a.status}>{a.status}</Badge></Td>
                  <Td>
                    {a.status === 'pending' && (
                      <div className="flex items-center gap-1">
                        <button onClick={() => setActionModal({ app: a, action: 'approve' })}
                          className="p-1.5 rounded-lg hover:bg-emerald-50 text-gray-400 hover:text-emerald-600 transition-colors">
                          <CheckCircle size={15} />
                        </button>
                        <button onClick={() => setActionModal({ app: a, action: 'reject' })}
                          className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
                          <XCircle size={15} />
                        </button>
                      </div>
                    )}
                  </Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        )}
      </Card>

      {/* Approve/Reject modal */}
      <Modal open={!!actionModal} onClose={() => { setActionModal(null); setComment('') }}
        title={actionModal?.action === 'approve' ? 'Approve Leave' : 'Reject Leave'} size="sm">
        <div className="space-y-4">
          <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl text-sm">
            <p className="font-semibold text-gray-800 dark:text-white">{actionModal?.app?.employee?.full_name}</p>
            <p className="text-gray-500">{actionModal?.app?.leave_type?.name} · {actionModal?.app?.total_days} days</p>
            <p className="text-gray-500">{formatDate(actionModal?.app?.from_date)} → {formatDate(actionModal?.app?.to_date)}</p>
            <p className="mt-2 text-gray-600">{actionModal?.app?.reason}</p>
          </div>
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">
              Comment {actionModal?.action === 'reject' ? '(Required for rejection)' : '(Optional)'}
            </label>
            <textarea
              className="input-base resize-none" rows={3}
              placeholder="Add a comment…"
              value={comment} onChange={e => setComment(e.target.value)}
            />
          </div>
          <div className="flex gap-3">
            <Button
              onClick={() => approveMut.mutate({ id: actionModal.app.id, action: actionModal.action, comment })}
              loading={approveMut.isPending}
              variant={actionModal?.action === 'approve' ? 'success' : 'danger'}
              className="flex-1"
            >
              {actionModal?.action === 'approve' ? 'Approve' : 'Reject'}
            </Button>
            <Button type="button" variant="secondary" onClick={() => setActionModal(null)}>Cancel</Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
