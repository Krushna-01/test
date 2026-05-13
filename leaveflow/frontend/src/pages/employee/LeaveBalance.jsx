import { useQuery } from '@tanstack/react-query'
import api from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import Spinner from '@/components/ui/Spinner'

export default function LeaveBalance() {
  const [year, setYear] = [new Date().getFullYear(), () => {}]

  const { data, isLoading } = useQuery({
    queryKey: ['employee-dashboard'],
    queryFn: () => api.get('/dashboard/employee').then(r => r.data),
  })

  const balances = data?.leave_balances || []

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-black text-gray-900 dark:text-white">Leave Balance</h1>
        <p className="text-gray-500 text-sm">Your leave entitlements for {new Date().getFullYear()}</p>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-16"><Spinner size={28} /></div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {balances.map((b, i) => {
            const pct = b.total > 0 ? Math.min((b.used / b.total) * 100, 100) : 0
            return (
              <Card key={i}>
                <CardBody>
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <span className="inline-block px-3 py-1 text-xs font-bold text-white rounded-lg mb-1" style={{ backgroundColor: b.color }}>
                        {b.code}
                      </span>
                      <h3 className="font-bold text-gray-800 dark:text-white">{b.leave_type}</h3>
                    </div>
                    <div className="text-right">
                      <span className="text-3xl font-black text-gray-900 dark:text-white">{b.available}</span>
                      <p className="text-xs text-gray-400">available</p>
                    </div>
                  </div>

                  {/* Progress */}
                  <div className="mb-4">
                    <div className="h-2.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                      <div className="h-full rounded-full transition-all duration-500"
                        style={{ width: `${pct}%`, backgroundColor: b.color }} />
                    </div>
                    <div className="flex justify-between text-xs text-gray-400 mt-1.5">
                      <span>{b.used} used</span>
                      <span>{b.total} total</span>
                    </div>
                  </div>

                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="bg-gray-50 dark:bg-gray-800 rounded-xl py-2">
                      <p className="text-xs text-gray-400">Entitled</p>
                      <p className="font-bold text-gray-800 dark:text-white">{b.total}</p>
                    </div>
                    <div className="bg-red-50 dark:bg-red-900/20 rounded-xl py-2">
                      <p className="text-xs text-red-400">Used</p>
                      <p className="font-bold text-red-600">{b.used}</p>
                    </div>
                    <div className="bg-blue-50 dark:bg-blue-900/20 rounded-xl py-2">
                      <p className="text-xs text-blue-400">Carry Fwd</p>
                      <p className="font-bold text-blue-600">{b.carried_forward}</p>
                    </div>
                  </div>
                </CardBody>
              </Card>
            )
          })}
          {balances.length === 0 && (
            <div className="col-span-3 text-center py-16 text-gray-400">No leave balances found</div>
          )}
        </div>
      )}
    </div>
  )
}
