import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2, CalendarCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { useForm } from 'react-hook-form'
import api, { getErrorMessage } from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import { Table, Thead, Tbody, Th, Td, Tr } from '@/components/ui/Table'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Select from '@/components/ui/Select'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'
import { formatDate } from '@/lib/utils'

const TYPE_COLORS = {
  national: 'bg-red-100 text-red-700',
  state:    'bg-orange-100 text-orange-700',
  company:  'bg-blue-100 text-blue-700',
  optional: 'bg-gray-100 text-gray-600',
}

export default function HolidayCalendar() {
  const qc = useQueryClient()
  const [year, setYear] = useState(new Date().getFullYear())
  const [showModal, setShowModal] = useState(false)
  const { register, handleSubmit, reset } = useForm({ defaultValues: { holiday_type: 'national', is_optional: false } })

  const { data: holidays = [], isLoading } = useQuery({
    queryKey: ['holidays', year],
    queryFn: () => api.get('/holidays/', { params: { year } }).then(r => r.data),
  })

  const saveMut = useMutation({
    mutationFn: (d) => api.post('/holidays/', { ...d, year: parseInt(d.date?.split('-')[0]) }).then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['holidays'] })
      toast.success('Holiday added')
      setShowModal(false); reset()
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  const deleteMut = useMutation({
    mutationFn: (id) => api.delete(`/holidays/${id}`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['holidays'] }); toast.success('Holiday deleted') },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  const byType = holidays.reduce((acc, h) => {
    const t = h.holiday_type
    acc[t] = acc[t] || []
    acc[t].push(h)
    return acc
  }, {})

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">Holiday Calendar</h1>
          <p className="text-gray-500 text-sm">{holidays.length} holidays in {year}</p>
        </div>
        <div className="flex items-center gap-3">
          <select className="input-base w-32" value={year} onChange={e => setYear(+e.target.value)}>
            {[2023, 2024, 2025, 2026, 2027].map(y => <option key={y} value={y}>{y}</option>)}
          </select>
          <Button onClick={() => setShowModal(true)}><Plus size={16} /> Add Holiday</Button>
        </div>
      </div>

      {/* Summary badges */}
      <div className="flex flex-wrap gap-3">
        {Object.entries(byType).map(([type, list]) => (
          <div key={type} className={`px-4 py-2 rounded-xl text-sm font-semibold ${TYPE_COLORS[type] || 'bg-gray-100 text-gray-700'}`}>
            {type.charAt(0).toUpperCase() + type.slice(1)}: {list.length}
          </div>
        ))}
      </div>

      <Card>
        {isLoading ? (
          <div className="flex justify-center py-16"><Spinner size={28} /></div>
        ) : (
          <Table>
            <Thead>
              <tr>
                <Th>Date</Th>
                <Th>Holiday Name</Th>
                <Th>Type</Th>
                <Th>Optional</Th>
                <Th>Actions</Th>
              </tr>
            </Thead>
            <Tbody>
              {holidays.length === 0 ? (
                <Tr><Td colSpan={5} className="text-center py-10 text-gray-400">No holidays for {year}</Td></Tr>
              ) : holidays.map(h => (
                <Tr key={h.id}>
                  <Td className="font-semibold text-gray-800 dark:text-gray-200 whitespace-nowrap">{formatDate(h.date)}</Td>
                  <Td>
                    <div className="flex items-center gap-2">
                      <CalendarCheck size={14} className="text-emerald-500 shrink-0" />
                      {h.name}
                    </div>
                  </Td>
                  <Td>
                    <span className={`text-xs px-2.5 py-1 rounded-full font-medium ${TYPE_COLORS[h.holiday_type] || 'bg-gray-100'}`}>
                      {h.holiday_type}
                    </span>
                  </Td>
                  <Td>
                    <span className={`text-xs font-medium ${h.is_optional ? 'text-yellow-600' : 'text-gray-400'}`}>
                      {h.is_optional ? 'Optional' : 'Mandatory'}
                    </span>
                  </Td>
                  <Td>
                    <button
                      onClick={() => window.confirm(`Delete "${h.name}"?`) && deleteMut.mutate(h.id)}
                      className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors"
                    >
                      <Trash2 size={14} />
                    </button>
                  </Td>
                </Tr>
              ))}
            </Tbody>
          </Table>
        )}
      </Card>

      <Modal open={showModal} onClose={() => setShowModal(false)} title="Add Holiday" size="sm">
        <form onSubmit={handleSubmit(d => saveMut.mutate(d))} className="space-y-4">
          <Input label="Holiday Name *" placeholder="e.g. Republic Day" {...register('name', { required: true })} />
          <Input label="Date *" type="date" {...register('date', { required: true })} />
          <Select label="Type *" {...register('holiday_type', { required: true })}>
            <option value="national">National</option>
            <option value="state">State</option>
            <option value="company">Company</option>
            <option value="optional">Optional</option>
          </Select>
          <Input label="Description" {...register('description')} />
          <label className="flex items-center gap-3 px-4 py-3 bg-gray-50 rounded-xl cursor-pointer">
            <input type="checkbox" {...register('is_optional')} className="w-4 h-4 accent-primary-600" />
            <span className="text-sm font-medium text-gray-700">Optional Holiday</span>
          </label>
          <div className="flex gap-3 pt-1">
            <Button type="submit" loading={saveMut.isPending} className="flex-1">Add Holiday</Button>
            <Button type="button" variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
