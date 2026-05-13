import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Edit2, Trash2, Check, X } from 'lucide-react'
import toast from 'react-hot-toast'
import { useForm } from 'react-hook-form'
import api, { getErrorMessage } from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Select from '@/components/ui/Select'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

const COLORS = ['#6366f1','#ef4444','#f59e0b','#10b981','#8b5cf6','#ec4899','#3b82f6','#06b6d4','#dc2626','#7c3aed','#6b7280','#f43f5e']

export default function LeaveTypes() {
  const qc = useQueryClient()
  const [showModal, setShowModal] = useState(false)
  const [editItem, setEditItem] = useState(null)
  const { register, handleSubmit, reset, watch, setValue, formState: { errors } } = useForm({
    defaultValues: { color: '#6366f1', is_paid: true, carry_forward: false, document_required: false, auto_approval: false }
  })

  const { data: items = [], isLoading } = useQuery({
    queryKey: ['leave-types'],
    queryFn: () => api.get('/leave-types/', { params: { include_inactive: true } }).then(r => r.data),
  })

  const saveMut = useMutation({
    mutationFn: (d) => editItem
      ? api.put(`/leave-types/${editItem.id}`, d).then(r => r.data)
      : api.post('/leave-types/', d).then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['leave-types'] })
      toast.success(editItem ? 'Leave type updated' : 'Leave type created')
      setShowModal(false); setEditItem(null); reset()
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  const deleteMut = useMutation({
    mutationFn: (id) => api.delete(`/leave-types/${id}`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['leave-types'] }); toast.success('Deactivated') },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  function openCreate() {
    setEditItem(null)
    reset({ color: '#6366f1', is_paid: true, carry_forward: false, document_required: false, auto_approval: false, max_days_per_year: 0, min_service_months: 0 })
    setShowModal(true)
  }

  function openEdit(item) {
    setEditItem(item)
    reset({ ...item })
    setShowModal(true)
  }

  const BoolBadge = ({ v }) => v
    ? <span className="inline-flex items-center gap-1 text-xs text-emerald-600"><Check size={11} /> Yes</span>
    : <span className="inline-flex items-center gap-1 text-xs text-gray-400"><X size={11} /> No</span>

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">Leave Types</h1>
          <p className="text-gray-500 text-sm">Configure leave categories and their settings</p>
        </div>
        <Button onClick={openCreate}><Plus size={16} /> Add Leave Type</Button>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-16"><Spinner size={28} /></div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {items.map(lt => (
            <Card key={lt.id} className={!lt.is_active ? 'opacity-60' : ''}>
              <CardBody>
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl flex items-center justify-center text-white font-bold text-sm shrink-0" style={{ backgroundColor: lt.color }}>
                      {lt.code}
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900 dark:text-white">{lt.name}</h3>
                      <p className="text-xs text-gray-400">{lt.description || 'No description'}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-1">
                    <button onClick={() => openEdit(lt)} className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400 hover:text-primary-600 transition-colors">
                      <Edit2 size={13} />
                    </button>
                    {lt.is_active && (
                      <button onClick={() => window.confirm('Deactivate this leave type?') && deleteMut.mutate(lt.id)}
                        className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
                        <Trash2 size={13} />
                      </button>
                    )}
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Max Days/Year</p>
                    <p className="font-bold text-gray-800 dark:text-white">{lt.max_days_per_year}</p>
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Paid</p>
                    <BoolBadge v={lt.is_paid} />
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Carry Forward</p>
                    <BoolBadge v={lt.carry_forward} />
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Doc Required</p>
                    <BoolBadge v={lt.document_required} />
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Auto Approve</p>
                    <BoolBadge v={lt.auto_approval} />
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 rounded-lg px-3 py-2">
                    <p className="text-gray-400">Status</p>
                    <span className={`font-semibold ${lt.is_active ? 'text-emerald-600' : 'text-red-400'}`}>
                      {lt.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                </div>

                {lt.applicable_gender && (
                  <div className="mt-2 px-2 py-1 bg-pink-50 dark:bg-pink-900/20 rounded-lg text-xs text-pink-600 text-center">
                    Applicable for: <span className="font-semibold capitalize">{lt.applicable_gender}</span> employees only
                  </div>
                )}
              </CardBody>
            </Card>
          ))}
        </div>
      )}

      <Modal open={showModal} onClose={() => { setShowModal(false); setEditItem(null) }}
        title={editItem ? 'Edit Leave Type' : 'New Leave Type'} size="lg">
        <form onSubmit={handleSubmit(d => saveMut.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Name *" {...register('name', { required: 'Required' })} error={errors.name?.message} />
            <Input label="Code *" placeholder="e.g. VL, SL" {...register('code', { required: 'Required' })} error={errors.code?.message} />
          </div>
          <Input label="Description" {...register('description')} />
          <div className="grid grid-cols-3 gap-4">
            <Input label="Max Days/Year" type="number" step="0.5" {...register('max_days_per_year', { valueAsNumber: true })} />
            <Input label="Max Consecutive Days" type="number" step="0.5" {...register('max_consecutive_days', { valueAsNumber: true })} />
            <Input label="Min Service (months)" type="number" {...register('min_service_months', { valueAsNumber: true })} />
          </div>

          {/* Color picker */}
          <div>
            <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-2">Color</label>
            <div className="flex flex-wrap gap-2">
              {COLORS.map(c => (
                <button key={c} type="button" onClick={() => setValue('color', c)}
                  className={`w-8 h-8 rounded-lg transition-all ${watch('color') === c ? 'ring-2 ring-offset-2 ring-gray-400 scale-110' : ''}`}
                  style={{ backgroundColor: c }} />
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Select label="Applicable Gender" {...register('applicable_gender')}>
              <option value="">All Genders</option>
              <option value="male">Male Only</option>
              <option value="female">Female Only</option>
            </Select>
            <Input label="Carry Forward Max Days" type="number" step="0.5" {...register('max_carry_forward_days', { valueAsNumber: true })} />
          </div>

          <div className="grid grid-cols-2 gap-3">
            {[
              { key: 'is_paid',          label: 'Paid Leave'          },
              { key: 'carry_forward',    label: 'Allow Carry Forward'  },
              { key: 'document_required',label: 'Document Required'   },
              { key: 'auto_approval',    label: 'Auto Approval'        },
            ].map(({ key, label }) => (
              <label key={key} className="flex items-center gap-3 px-4 py-3 bg-gray-50 dark:bg-gray-800 rounded-xl cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors">
                <input type="checkbox" {...register(key)} className="w-4 h-4 accent-primary-600 rounded" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{label}</span>
              </label>
            ))}
          </div>

          <div className="flex gap-3 pt-2">
            <Button type="submit" loading={saveMut.isPending} className="flex-1">
              {editItem ? 'Update' : 'Create Leave Type'}
            </Button>
            <Button type="button" variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
