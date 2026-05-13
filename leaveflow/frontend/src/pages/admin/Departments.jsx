import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2, Edit2, Building2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { useForm } from 'react-hook-form'
import api, { getErrorMessage } from '@/lib/api'
import { Card, CardHeader } from '@/components/ui/Card'
import { Table, Thead, Tbody, Th, Td, Tr } from '@/components/ui/Table'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

export default function Departments() {
  const qc = useQueryClient()
  const [showModal, setShowModal] = useState(false)
  const [editItem, setEditItem] = useState(null)
  const { register, handleSubmit, reset, formState: { errors } } = useForm()

  const { data = [], isLoading } = useQuery({
    queryKey: ['departments'],
    queryFn: () => api.get('/departments/').then(r => r.data),
  })

  const saveMut = useMutation({
    mutationFn: (d) => editItem
      ? api.put(`/departments/${editItem.id}`, d).then(r => r.data)
      : api.post('/departments/', d).then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['departments'] })
      toast.success(editItem ? 'Updated' : 'Created')
      setShowModal(false); setEditItem(null); reset()
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  const deleteMut = useMutation({
    mutationFn: (id) => api.delete(`/departments/${id}`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['departments'] }); toast.success('Deleted') },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  function openEdit(item) { setEditItem(item); reset(item); setShowModal(true) }
  function openCreate() { setEditItem(null); reset({}); setShowModal(true) }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Departments</h1>
        <Button onClick={openCreate}><Plus size={16} /> Add Department</Button>
      </div>

      <Card>
        {isLoading ? <div className="flex justify-center py-16"><Spinner size={28} /></div> : (
          <Table>
            <Thead><tr><Th>Name</Th><Th>Code</Th><Th>Description</Th><Th>Status</Th><Th>Actions</Th></tr></Thead>
            <Tbody>
              {data.length === 0 ? (
                <Tr><Td colSpan={5} className="text-center py-10 text-gray-400">No departments yet</Td></Tr>
              ) : data.map(d => (
                <Tr key={d.id}>
                  <Td>
                    <div className="flex items-center gap-2">
                      <Building2 size={14} className="text-primary-500 shrink-0" />
                      <span className="font-semibold text-gray-800 dark:text-gray-200">{d.name}</span>
                    </div>
                  </Td>
                  <Td><span className="font-mono text-xs text-gray-500">{d.code || '—'}</span></Td>
                  <Td className="text-gray-500 text-sm">{d.description || '—'}</Td>
                  <Td>
                    <span className={`text-xs font-medium ${d.is_active ? 'text-emerald-600' : 'text-red-400'}`}>
                      {d.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </Td>
                  <Td>
                    <div className="flex items-center gap-1">
                      <button onClick={() => openEdit(d)} className="p-1.5 rounded-lg hover:bg-primary-50 text-gray-400 hover:text-primary-600 transition-colors">
                        <Edit2 size={13} />
                      </button>
                      <button onClick={() => window.confirm(`Delete "${d.name}"?`) && deleteMut.mutate(d.id)}
                        className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
                        <Trash2 size={13} />
                      </button>
                    </div>
                  </Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        )}
      </Card>

      <Modal open={showModal} onClose={() => setShowModal(false)} title={editItem ? 'Edit Department' : 'New Department'} size="sm">
        <form onSubmit={handleSubmit(d => saveMut.mutate(d))} className="space-y-4">
          <Input label="Name *" {...register('name', { required: 'Required' })} error={errors.name?.message} />
          <Input label="Code" placeholder="e.g. ENG, HR" {...register('code')} />
          <Input label="Description" {...register('description')} />
          <div className="flex gap-3">
            <Button type="submit" loading={saveMut.isPending} className="flex-1">{editItem ? 'Update' : 'Create'}</Button>
            <Button type="button" variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
