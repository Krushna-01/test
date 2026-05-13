import { Loader2 } from 'lucide-react'
import { cn } from '@/lib/utils'

export default function Spinner({ size = 24, className }) {
  return <Loader2 size={size} className={cn('animate-spin text-primary-500', className)} />
}
