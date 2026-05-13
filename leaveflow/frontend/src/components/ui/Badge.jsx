import { cn, STATUS_COLORS } from '@/lib/utils'

export default function Badge({ children, status, className, style }) {
  const base = 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border'
  const color = STATUS_COLORS[status] || 'bg-gray-100 text-gray-600 border-gray-200'
  return (
    <span className={cn(base, color, className)} style={style}>
      <span className={`w-1.5 h-1.5 rounded-full ${STATUS_COLORS[status]?.split(' ')[0] || 'bg-gray-400'}`} />
      {children}
    </span>
  )
}
