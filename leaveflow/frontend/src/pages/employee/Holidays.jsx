import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { CalendarCheck } from 'lucide-react'
import api from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import Spinner from '@/components/ui/Spinner'
import { formatDate } from '@/lib/utils'

const TYPE_COLORS = {
  national: 'bg-red-100 text-red-700',
  state:    'bg-orange-100 text-orange-700',
  company:  'bg-blue-100 text-blue-700',
  optional: 'bg-gray-100 text-gray-600',
}

export default function Holidays() {
  const [year, setYear] = useState(new Date().getFullYear())

  const { data: holidays = [], isLoading } = useQuery({
    queryKey: ['holidays', year],
    queryFn: () => api.get('/holidays/', { params: { year } }).then(r => r.data),
  })

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">Holiday Calendar</h1>
          <p className="text-gray-500 text-sm">{holidays.length} holidays in {year}</p>
        </div>
        <select className="input-base w-32" value={year} onChange={e => setYear(+e.target.value)}>
          {[2024, 2025, 2026].map(y => <option key={y} value={y}>{y}</option>)}
        </select>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-16"><Spinner size={28} /></div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {holidays.map(h => (
            <div key={h.id} className="card p-4 flex items-center gap-4 hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-2xl bg-emerald-100 dark:bg-emerald-900/30 flex items-center justify-center shrink-0">
                <CalendarCheck size={20} className="text-emerald-600" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-bold text-gray-800 dark:text-white">{h.name}</p>
                <p className="text-sm text-gray-500">{formatDate(h.date)}</p>
                <div className="mt-1.5 flex items-center gap-2">
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${TYPE_COLORS[h.holiday_type] || 'bg-gray-100'}`}>
                    {h.holiday_type}
                  </span>
                  {h.is_optional && (
                    <span className="text-xs px-2 py-0.5 rounded-full font-medium bg-yellow-100 text-yellow-700">Optional</span>
                  )}
                </div>
              </div>
            </div>
          ))}
          {holidays.length === 0 && (
            <div className="col-span-3 text-center py-16 text-gray-400">No holidays for {year}</div>
          )}
        </div>
      )}
    </div>
  )
}
