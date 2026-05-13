import { format, formatDistanceToNow, parseISO } from 'date-fns'

export function formatDate(d) {
  if (!d) return '—'
  try { return format(typeof d === 'string' ? parseISO(d) : d, 'dd MMM yyyy') }
  catch { return d }
}

export function formatDateTime(d) {
  if (!d) return '—'
  try { return format(typeof d === 'string' ? parseISO(d) : d, 'dd MMM yyyy, hh:mm a') }
  catch { return d }
}

export function timeAgo(d) {
  if (!d) return ''
  try { return formatDistanceToNow(typeof d === 'string' ? parseISO(d) : d, { addSuffix: true }) }
  catch { return '' }
}

export const STATUS_COLORS = {
  pending:   'bg-yellow-100 text-yellow-700 border-yellow-200',
  approved:  'bg-green-100 text-green-700 border-green-200',
  rejected:  'bg-red-100 text-red-700 border-red-200',
  cancelled: 'bg-gray-100 text-gray-600 border-gray-200',
  withdrawn: 'bg-orange-100 text-orange-700 border-orange-200',
}

export const STATUS_DOTS = {
  pending:   'bg-yellow-400',
  approved:  'bg-green-500',
  rejected:  'bg-red-500',
  cancelled: 'bg-gray-400',
}

export const EMPLOYMENT_TYPES = [
  { value: 'full_time', label: 'Full Time' },
  { value: 'part_time', label: 'Part Time' },
  { value: 'contract',  label: 'Contract'  },
  { value: 'intern',    label: 'Intern'    },
]

export const ROLES = [
  { value: 'employee', label: 'Employee' },
  { value: 'manager',  label: 'Manager'  },
  { value: 'hr',       label: 'HR'       },
  { value: 'admin',    label: 'Admin'    },
]

export function cn(...classes) {
  return classes.filter(Boolean).join(' ')
}
