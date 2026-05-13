import { cn } from '@/lib/utils'
import { TrendingUp } from 'lucide-react'

export function Card({ children, className, ...props }) {
  return (
    <div className={cn('card', className)} {...props}>
      {children}
    </div>
  )
}

export function CardHeader({ children, className }) {
  return (
    <div className={cn('flex items-center justify-between px-5 py-4 border-b border-gray-100 dark:border-gray-800', className)}>
      {children}
    </div>
  )
}

export function CardBody({ children, className }) {
  return <div className={cn('p-5', className)}>{children}</div>
}

export function StatCard({ title, value, subtitle, icon: Icon, color = 'primary', trend }) {
  const colors = {
    primary: { bg: 'bg-primary-50 dark:bg-primary-900/20', icon: 'text-primary-600', text: 'text-primary-600' },
    green:   { bg: 'bg-emerald-50 dark:bg-emerald-900/20', icon: 'text-emerald-600', text: 'text-emerald-600' },
    yellow:  { bg: 'bg-yellow-50 dark:bg-yellow-900/20',   icon: 'text-yellow-600',  text: 'text-yellow-600'  },
    red:     { bg: 'bg-red-50 dark:bg-red-900/20',         icon: 'text-red-600',     text: 'text-red-600'     },
    purple:  { bg: 'bg-purple-50 dark:bg-purple-900/20',   icon: 'text-purple-600',  text: 'text-purple-600'  },
    blue:    { bg: 'bg-blue-50 dark:bg-blue-900/20',       icon: 'text-blue-600',    text: 'text-blue-600'    },
  }
  const c = colors[color] || colors.primary
  return (
    <div className="card p-5 flex items-start gap-4">
      <div className={cn('w-12 h-12 rounded-2xl flex items-center justify-center shrink-0', c.bg)}>
        {Icon && <Icon size={22} className={c.icon} />}
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm text-gray-500 dark:text-gray-400 font-medium">{title}</p>
        <p className="text-2xl font-bold text-gray-900 dark:text-white mt-0.5">{value ?? '—'}</p>
        {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
      </div>
      {trend !== undefined && (
        <div className={cn('flex items-center gap-1 text-xs font-semibold', trend >= 0 ? 'text-emerald-600' : 'text-red-500')}>
          <TrendingUp size={13} />
          {Math.abs(trend)}%
        </div>
      )}
    </div>
  )
}
