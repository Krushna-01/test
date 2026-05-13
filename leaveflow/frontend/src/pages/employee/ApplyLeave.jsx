import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { FileText, Upload, Calendar, Info } from 'lucide-react'
import toast from 'react-hot-toast'
import api, { getErrorMessage } from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import Select from '@/components/ui/Select'
import Spinner from '@/components/ui/Spinner'
import { formatDate } from '@/lib/utils'

export default function ApplyLeave() {
  const qc = useQueryClient()
  const navigate = useNavigate()
  const [docFile, setDocFile] = useState(null)
  const { register, handleSubmit, watch, formState: { errors } } = useForm()

  const selectedLeaveTypeId = watch('leave_type_id')
  const fromDate = watch('from_date')
  const toDate = watch('to_date')

  const { data: leaveTypes = [] } = useQuery({
    queryKey: ['leave-types'],
    queryFn: () => api.get('/leave-types/').then(r => r.data),
  })

  const { data: dashData } = useQuery({
    queryKey: ['employee-dashboard'],
    queryFn: () => api.get('/dashboard/employee').then(r => r.data),
  })

  const selectedLT = leaveTypes.find(lt => lt.id === +selectedLeaveTypeId)
  const balances = dashData?.leave_balances || []
  const selectedBalance = balances.find(b => b.code === selectedLT?.code)

  const applyMut = useMutation({
    mutationFn: (d) => api.post('/leave-applications/', d).then(r => r.data),
    onSuccess: async (data) => {
      // Upload document if selected
      if (docFile) {
        const form = new FormData()
        form.append('file', docFile)
        await api.post(`/leave-applications/${data.id}/document`, form, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
      }
      qc.invalidateQueries({ queryKey: ['employee-dashboard'] })
      qc.invalidateQueries({ queryKey: ['my-leaves'] })
      toast.success('Leave application submitted successfully!')
      navigate('/employee/my-leaves')
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  function onSubmit(d) {
    if (!d.leave_type_id) { toast.error('Please select a leave type'); return }
    if (!d.from_date || !d.to_date) { toast.error('Please select dates'); return }
    applyMut.mutate({
      leave_type_id: +d.leave_type_id,
      from_date: d.from_date,
      to_date: d.to_date,
      reason: d.reason,
    })
  }

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Apply for Leave</h1>
        <p className="text-gray-500 text-sm">Submit a new leave request</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Card>
          <CardHeader>
            <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
              <FileText size={16} className="text-primary-500" /> Leave Details
            </h2>
          </CardHeader>
          <CardBody className="space-y-4">
            {/* Leave type */}
            <div>
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Leave Type *</label>
              <select className="input-base" {...register('leave_type_id', { required: 'Required' })}>
                <option value="">— Select leave type —</option>
                {leaveTypes.map(lt => (
                  <option key={lt.id} value={lt.id}>{lt.name} ({lt.code})</option>
                ))}
              </select>
              {errors.leave_type_id && <p className="text-xs text-red-500 mt-1">{errors.leave_type_id.message}</p>}
            </div>

            {/* Selected LT info */}
            {selectedLT && (
              <div className="flex items-start gap-3 p-4 rounded-xl border border-primary-100 bg-primary-50 dark:bg-primary-900/20 dark:border-primary-900">
                <Info size={15} className="text-primary-600 mt-0.5 shrink-0" />
                <div className="flex-1 text-sm">
                  <div className="flex flex-wrap gap-3">
                    <span><span className="text-gray-500">Max days/year:</span> <strong>{selectedLT.max_days_per_year}</strong></span>
                    <span><span className="text-gray-500">Paid:</span> <strong>{selectedLT.is_paid ? 'Yes' : 'No'}</strong></span>
                    {selectedLT.document_required && (
                      <span className="text-yellow-600 font-semibold">⚠ Document required</span>
                    )}
                    {selectedLT.auto_approval && (
                      <span className="text-emerald-600 font-semibold">✓ Auto-approved</span>
                    )}
                  </div>
                  {selectedBalance && (
                    <div className="mt-2 pt-2 border-t border-primary-200 dark:border-primary-800">
                      <span className="text-gray-600">Your balance: </span>
                      <span className="font-bold text-primary-700">{selectedBalance.available} days available</span>
                      <span className="text-gray-400"> ({selectedBalance.used}/{selectedBalance.total} used)</span>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Dates */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">From Date *</label>
                <input type="date" className="input-base" {...register('from_date', { required: 'Required' })}
                  min={new Date().toISOString().split('T')[0]} />
                {errors.from_date && <p className="text-xs text-red-500 mt-1">{errors.from_date.message}</p>}
              </div>
              <div>
                <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">To Date *</label>
                <input type="date" className="input-base" {...register('to_date', { required: 'Required' })}
                  min={fromDate || new Date().toISOString().split('T')[0]} />
                {errors.to_date && <p className="text-xs text-red-500 mt-1">{errors.to_date.message}</p>}
              </div>
            </div>

            {/* Reason */}
            <div>
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Reason *</label>
              <textarea
                className="input-base resize-none" rows={3}
                placeholder="Please provide a reason for your leave request…"
                {...register('reason', { required: 'Reason is required' })}
              />
              {errors.reason && <p className="text-xs text-red-500 mt-1">{errors.reason.message}</p>}
            </div>

            {/* Document upload */}
            <div>
              <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">
                Supporting Document {selectedLT?.document_required ? '(Required)' : '(Optional)'}
              </label>
              <label className="flex items-center gap-3 px-4 py-3 border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-xl cursor-pointer hover:border-primary-400 transition-colors">
                <Upload size={16} className="text-gray-400" />
                <span className="text-sm text-gray-500">
                  {docFile ? docFile.name : 'Click to upload (PDF, JPG, PNG — max 5MB)'}
                </span>
                <input type="file" className="hidden" accept=".pdf,.jpg,.jpeg,.png"
                  onChange={e => setDocFile(e.target.files[0])} />
              </label>
            </div>
          </CardBody>
        </Card>

        <div className="flex gap-3">
          <Button type="submit" loading={applyMut.isPending} className="flex-1 py-3">
            Submit Leave Application
          </Button>
          <Button type="button" variant="secondary" onClick={() => navigate(-1)}>Cancel</Button>
        </div>
      </form>
    </div>
  )
}
