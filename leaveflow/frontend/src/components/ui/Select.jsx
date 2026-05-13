import { forwardRef } from 'react'
import { cn } from '@/lib/utils'

const Select = forwardRef(({ label, error, children, className, ...props }, ref) => (
  <div className="flex flex-col gap-1.5">
    {label && <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide">{label}</label>}
    <select
      ref={ref}
      className={cn('input-base appearance-none cursor-pointer', error && 'border-red-400', className)}
      {...props}
    >
      {children}
    </select>
    {error && <p className="text-xs text-red-500">{error}</p>}
  </div>
))
Select.displayName = 'Select'
export default Select
