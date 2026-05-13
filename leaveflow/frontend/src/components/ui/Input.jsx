import { forwardRef } from 'react'
import { cn } from '@/lib/utils'

const Input = forwardRef(({ label, error, className, ...props }, ref) => (
  <div className="flex flex-col gap-1.5">
    {label && <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide">{label}</label>}
    <input
      ref={ref}
      className={cn(
        'input-base',
        error && 'border-red-400 focus:ring-red-300',
        className,
      )}
      {...props}
    />
    {error && <p className="text-xs text-red-500">{error}</p>}
  </div>
))
Input.displayName = 'Input'
export default Input
