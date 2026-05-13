import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Search, Trash2, Edit2, UserCheck, UserX, Filter } from 'lucide-react'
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
import Badge from '@/components/ui/Badge'
import { formatDate, EMPLOYMENT_TYPES, ROLES } from '@/lib/utils'

export default function EmployeeManagement() {
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [deptFilter, setDeptFilter] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [editEmp, setEditEmp] = useState(null)

  const { data: employees = [], isLoading } = useQuery({
    queryKey: ['employees', search, deptFilter],
    queryFn: () => api.get('/employees/', { params: { search: search || undefined, department_id: deptFilter || undefined } }).then(r => r.data),
  })

  const { data: departments = [] } = useQuery({
    queryKey: ['departments'],
    queryFn: () => api.get('/departments/').then(r => r.data),
  })

  const { register, handleSubmit, reset, formState: { errors } } = useForm()

  const createMut = useMutation({
    mutationFn: (d) => editEmp
      ? api.put(`/employees/${editEmp.id}`, d).then(r => r.data)
      : api.post('/employees/', d).then(r => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['employees'] })
      toast.success(editEmp ? 'Employee updated' : 'Employee created')
      setShowModal(false)
      setEditEmp(null)
      reset()
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  const deactivateMut = useMutation({
    mutationFn: (id) => api.delete(`/employees/${id}`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['employees'] }); toast.success('Employee deactivated') },
    onError: (err) => toast.error(getErrorMessage(err)),
  })

  function openEdit(emp) {
    setEditEmp(emp)
    reset({
      full_name: emp.full_name,
      email: emp.email,
      phone: emp.phone || '',
      department_id: emp.department?.id || '',
      designation: emp.designation || '',
      reporting_manager_id: emp.reporting_manager?.id || '',
      employment_type: emp.employment_type,
      gender: emp.gender || '',
      role: emp.role || 'employee',
    })
    setShowModal(true)
  }

  function openCreate() {
    setEditEmp(null)
    reset()
    setShowModal(true)
  }

  const managers = employees.filter(e => e.role === 'manager' || e.role === 'admin')

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">Employees</h1>
          <p className="text-gray-500 text-sm">{employees.length} employees found</p>
        </div>
        <Button onClick={openCreate}><Plus size={16} /> Add Employee</Button>
      </div>

      {/* Filters */}
      <Card>
        <CardBody className="py-3">
          <div className="flex flex-wrap gap-3">
            <div className="relative flex-1 min-w-[200px]">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                className="input-base pl-9"
                placeholder="Search by name, email, ID…"
                value={search}
                onChange={e => setSearch(e.target.value)}
              />
            </div>
            <select
              className="input-base w-48"
              value={deptFilter}
              onChange={e => setDeptFilter(e.target.value)}
            >
              <option value="">All Departments</option>
              {departments.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </div>
        </CardBody>
      </Card>

      {/* Table */}
      <Card>
        {isLoading ? (
          <div className="flex justify-center py-16"><Spinner size={28} /></div>
        ) : (
          <Table>
            <Thead>
              <tr>
                <Th>Employee</Th>
                <Th>ID</Th>
                <Th>Department</Th>
                <Th>Designation</Th>
                <Th>Type</Th>
                <Th>Role</Th>
                <Th>Status</Th>
                <Th>Joined</Th>
                <Th>Actions</Th>
              </tr>
            </Thead>
            <Tbody>
              {employees.length === 0 ? (
                <Tr><Td colSpan={9} className="text-center py-10 text-gray-400">No employees found</Td></Tr>
              ) : employees.map(emp => (
                <Tr key={emp.id}>
                  <Td>
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center text-primary-600 text-xs font-bold shrink-0">
                        {emp.full_name[0]}
                      </div>
                      <div>
                        <p className="font-semibold text-gray-800 dark:text-gray-100">{emp.full_name}</p>
                        <p className="text-xs text-gray-400">{emp.email}</p>
                      </div>
                    </div>
                  </Td>
                  <Td><span className="font-mono text-xs text-primary-600">{emp.employee_id}</span></Td>
                  <Td>{emp.department?.name || '—'}</Td>
                  <Td className="text-gray-500">{emp.designation || '—'}</Td>
                  <Td>
                    <span className="text-xs bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded-lg capitalize">
                      {emp.employment_type.replace('_', ' ')}
                    </span>
                  </Td>
                  <Td>
                    <span className="text-xs bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400 px-2 py-0.5 rounded-lg capitalize">
                      {emp.role}
                    </span>
                  </Td>
                  <Td>
                    <span className={`inline-flex items-center gap-1 text-xs font-medium ${emp.is_active ? 'text-emerald-600' : 'text-red-500'}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${emp.is_active ? 'bg-emerald-500' : 'bg-red-400'}`} />
                      {emp.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </Td>
                  <Td>{formatDate(emp.joining_date)}</Td>
                  <Td>
                    <div className="flex items-center gap-1">
                      <button onClick={() => openEdit(emp)} className="p-1.5 rounded-lg hover:bg-primary-50 text-gray-400 hover:text-primary-600 transition-colors">
                        <Edit2 size={14} />
                      </button>
                      {emp.is_active && (
                        <button
                          onClick={() => window.confirm(`Deactivate ${emp.full_name}?`) && deactivateMut.mutate(emp.id)}
                          className="p-1.5 rounded-lg hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors"
                        >
                          <UserX size={14} />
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

      {/* Modal */}
      <Modal open={showModal} onClose={() => { setShowModal(false); setEditEmp(null); reset() }}
        title={editEmp ? 'Edit Employee' : 'Add New Employee'} size="lg">
        <form onSubmit={handleSubmit(d => createMut.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Full Name *" {...register('full_name', { required: 'Required' })} error={errors.full_name?.message} />
            <Input label="Email *" type="email" {...register('email', { required: 'Required' })} error={errors.email?.message} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Phone" {...register('phone')} />
            <Input label="Designation" {...register('designation')} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Select label="Department" {...register('department_id')}>
              <option value="">— Select Department —</option>
              {departments.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
            </Select>
            <Select label="Reporting Manager" {...register('reporting_manager_id')}>
              <option value="">— None —</option>
              {managers.map(m => <option key={m.id} value={m.id}>{m.full_name}</option>)}
            </Select>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Select label="Employment Type *" {...register('employment_type', { required: true })}>
              {EMPLOYMENT_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
            </Select>
            <Select label="Role *" {...register('role', { required: true })}>
              {ROLES.map(r => <option key={r.value} value={r.value}>{r.label}</option>)}
            </Select>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <Select label="Gender" {...register('gender')}>
              <option value="">— Select —</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
              <option value="other">Other</option>
            </Select>
            <Input label="Joining Date" type="date" {...register('joining_date')} />
          </div>
          {!editEmp && (
            <Input label="Password *" type="password" {...register('password', { required: 'Required' })}
              error={errors.password?.message} placeholder="Minimum 8 characters" />
          )}
          <div className="flex gap-3 pt-2">
            <Button type="submit" loading={createMut.isPending} className="flex-1">
              {editEmp ? 'Update Employee' : 'Create Employee'}
            </Button>
            <Button type="button" variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
