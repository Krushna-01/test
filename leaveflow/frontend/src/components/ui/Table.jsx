import { cn } from '@/lib/utils'

export function Table({ children, className }) {
  return (
    <div className="overflow-x-auto">
      <table className={cn('w-full text-sm', className)}>{children}</table>
    </div>
  )
}

export function Thead({ children }) {
  return <thead className="bg-gray-50 dark:bg-gray-800/50">{children}</thead>
}

export function Tbody({ children }) {
  return <tbody className="divide-y divide-gray-100 dark:divide-gray-800">{children}</tbody>
}

export function Th({ children, className }) {
  return (
    <th className={cn('px-4 py-3 text-left text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide whitespace-nowrap', className)}>
      {children}
    </th>
  )
}

export function Td({ children, className, ...props }) {
  return (
    <td className={cn('px-4 py-3.5 text-gray-700 dark:text-gray-300', className)} {...props}>
      {children}
    </td>
  )
}

export function Tr({ children, className, onClick }) {
  return (
    <tr
      onClick={onClick}
      className={cn(
        'transition-colors hover:bg-gray-50 dark:hover:bg-gray-800/50',
        onClick && 'cursor-pointer',
        className,
      )}
    >
      {children}
    </tr>
  )
}
