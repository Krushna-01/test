import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { CheckCircle, XCircle, Eye } from 'lucide-react'
import toast from 'react-hot-toast'
import api, { getErrorMessage } from '@/lib/api'
import { Card } from '@/components/ui/Card'
import { Table, Thead, Tbody, Th, Td, Tr } from '@/components/ui/Table'
import Button from '@/components/ui/Button'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'
import Badge from '@/components/ui/Badge'
import { formatDate } from '@/lib/utils'

export default function Approvals() {
  const qc = useQueryClient()
  const [actionModal, setActionModal] = useState(null)
  const [comment, setComment] = useState('')
  const [viewApp, setViewApp] = useState(null)

  const { data: pending = [], isLoading } = useQuery({
    queryKey: ['pending-for-me'],
    queryFn: () => api.get('/leave-applications/pending-for-me').then(r => r.data),
  })

  const { data: allTeam = [] } = useQuery({
    queryKey: ['team-leaves'],
    queryFn: () => api.get('/leave-applications/').then(r => r.data),
  })

  const approveMut = useMutation({
    mutationFn: ({ id, action, comment }) => api.post(`/leave-applications/${id}/approve`, { action, comment }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['pending-for-me'] })
      qc.invalidateQueries({ queryKey: ['team-leaves'] })
      qc.invalidateQueries({ queryKey: ['manager-dashboard'] })
      toast.success('Action completed')
      setActionModal(null); setComment('')
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Leave Approvals</h1>
        <p className="text-gray-500 text-sm">{pending.length} pending approvals</p>
      </div>

      {/* Pending approvals */}
      {pending.length > 0 && (
        <div className="space-y-3">
          <h2 className="font-bold text-gray-700 dark:text-gray-300">Requires Your Action</h2>
          {pending.map(a => (
            <div key={a.id} className="card p-4">
              <div className="flex items-start justify-between flex-wrap gap-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center text-primary-600 font-bold shrink-0">
                    {a.employee?.full_name?.[0]}
                  </div>
                  <div>
                    <p className="font-bold text-gray-800 dark:text-white">{a.employee?.full_name}</p>
                    <p className="text-sm text-gray-500">{a.employee?.employee_id} · {a.employee?.designation}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => setViewApp(a)}
                    className="p-2 rounded-xl border border-gray-200 hover:bg-gray-50 text-gray-500 transition-colors">
                    <Eye size={15} />
                  </button>
                  <Button size="sm" variant="success" onClick={() => setActionModal({ app: a, action: 'approve' })}>
                    <CheckCircle size={14} /> Approve
                  </Button>
                  <Button size="sm" variant="danger" onClick={() => setActionModal({ app: a, action: 'reject' })}>
                    <XCircle size={14} /> Reject
                  </Button>
                </div>
              </div>
              <div className="mt-3 pt-3 border-t border-gray-100 dark:border-gray-800 grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                <div>
                  <p className="text-xs text-gray-400">Leave Type</p>
                  <p className="font-semibold text-gray-700 dark:text-gray-300">{a.leave_type?.name}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-400">Period</p>
                  <p className="font-semibold text-gray-700 dark:text-gray-300">{formatDate(a.from_date)} — {formatDate(a.to_date)}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-400">Days</p>
                  <p className="font-semibold text-gray-700 dark:text-gray-300">{a.total_days}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-400">Applied On</p>
                  <p className="font-semibold text-gray-700 dark:text-gray-300">{formatDate(a.created_at)}</p>
                </div>
              </div>
              {a.reason && (
                <div className="mt-2 px-3 py-2 bg-gray-50 dark:bg-gray-800 rounded-lg text-xs text-gray-600 dark:text-gray-400">
                  <span className="font-medium">Reason: </span>{a.reason}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* All team leaves */}
      <div>
        <h2 className="font-bold text-gray-700 dark:text-gray-300 mb-3">Team Leave History</h2>
        <Card>
          {isLoading ? (
            <div className="flex justify-center py-12"><Spinner size={24} /></div>
          ) : (
            <Table>
              <Thead>
                <tr><Th>Employee</Th><Th>Leave Type</Th><Th>From</Th><Th>To</Th><Th>Days</Th><Th>Status</Th></tr>
              </Thead>
              <Tbody>
                {allTeam.length === 0 ? (
                  <Tr><Td colSpan={6} className="text-center py-8 text-gray-400">No team leaves</Td></Tr>
                ) : allTeam.map(a => (
                  <Tr key={a.id}>
                    <Td className="font-semibold text-gray-800 dark:text-gray-200">{a.employee?.full_name}</Td>
                    <Td>{a.leave_type?.name}</Td>
                    <Td>{formatDate(a.from_date)}</Td>
                    <Td>{formatDate(a.to_date)}</Td>
                    <Td className="text-center font-bold">{a.total_days}</Td>
                    <Td><Badge status={a.status}>{a.status}</Badge></Td>
                  </Tr>
                ))}
              </Tbody>
            </Table>
          )}
        </Card>
      </div>

      {/* Approve/Reject modal */}
      <Modal open={!!actionModal} onClose={() => setActionModal(null)}
        title={actionModal?.action === 'approve' ? 'Approve Leave Request' : 'Reject Leave Request'} size="sm">
        <div className="space-y-4">
          {actionModal?.app && (
            <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl">
              <p className="font-bold text-gray-800 dark:text-white">{actionModal.app.employee?.full_name}</p>
              <p className="text-sm text-gray-500">{actionModal.app.leave_type?.name} · {actionModal.app.total_days} days</p>
              <p className="text-sm text-gray-500">{formatDate(actionModal.app.from_date)} → {formatDate(actionModal.app.to_date)}</p>
              <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">{actionModal.app.reason}</p>
            </div>
          )}
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Comment</label>
            <textarea className="input-base resize-none" rows={3} value={comment} onChange={e => setComment(e.target.value)} />
          </div>
          <div className="flex gap-3">
            <Button
              loading={approveMut.isPending}
              variant={actionModal?.action === 'approve' ? 'success' : 'danger'}
              className="flex-1"
              onClick={() => approveMut.mutate({ id: actionModal.app.id, action: actionModal.action, comment })}
            >
              {actionModal?.action === 'approve' ? 'Approve' : 'Reject'}
            </Button>
            <Button type="button" variant="secondary" onClick={() => setActionModal(null)}>Cancel</Button>
          </div>
        </div>
      </Modal>

      {/* View detail modal */}
      <Modal open={!!viewApp} onClose={() => setViewApp(null)} title="Application Details">
        {viewApp && (
          <div className="space-y-3">
            {[
              ['Application #', viewApp.application_number],
              ['Employee', viewApp.employee?.full_name],
              ['Leave Type', viewApp.leave_type?.name],
              ['Period', `${formatDate(viewApp.from_date)} → ${formatDate(viewApp.to_date)}`],
              ['Total Days', viewApp.total_days],
              ['Reason', viewApp.reason],
            ].map(([l, v]) => (
              <div key={l} className="flex gap-2">
                <span className="text-xs font-semibold text-gray-400 w-32 shrink-0 mt-0.5">{l}</span>
                <span className="text-sm text-gray-700 dark:text-gray-300 flex-1">{v}</span>
              </div>
            ))}
          </div>
        )}
      </Modal>
    </div>
  )
}
