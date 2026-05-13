import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Download, BarChart3, FileSpreadsheet, TrendingUp } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import api from '@/lib/api'
import { Card, CardHeader, CardBody } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'

export default function Reports() {
  const [year, setYear] = useState(new Date().getFullYear())
  const [reportType, setReportType] = useState('leave-summary')
  const [downloading, setDownloading] = useState(false)

  const { data: monthlyData, isLoading: mlLoading } = useQuery({
    queryKey: ['monthly-summary', year],
    queryFn: () => api.get('/reports/monthly-summary', { params: { year } }).then(r => r.data),
  })

  const { data: leaveSummary, isLoading: lsLoading } = useQuery({
    queryKey: ['leave-summary', year],
    queryFn: () => api.get('/reports/leave-summary', { params: { year } }).then(r => r.data),
  })

  const { data: balanceData, isLoading: blLoading } = useQuery({
    queryKey: ['leave-balance-report', year],
    queryFn: () => api.get('/reports/leave-balance', { params: { year } }).then(r => r.data),
  })

  async function downloadExcel() {
    setDownloading(true)
    try {
      const res = await api.get('/reports/export/excel', {
        params: { year, report_type: reportType },
        responseType: 'blob',
      })
      const url = URL.createObjectURL(new Blob([res.data]))
      const a = document.createElement('a')
      a.href = url
      a.download = `leaveflow_${reportType}_${year}.xlsx`
      a.click()
      URL.revokeObjectURL(url)
    } catch {
      alert('Download failed')
    } finally {
      setDownloading(false)
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-black text-gray-900 dark:text-white">Reports</h1>
          <p className="text-gray-500 text-sm">Analyze leave trends and export data</p>
        </div>
        <div className="flex items-center gap-3">
          <select className="input-base w-32" value={year} onChange={e => setYear(+e.target.value)}>
            {[2023, 2024, 2025, 2026].map(y => <option key={y} value={y}>{y}</option>)}
          </select>
          <select className="input-base w-44" value={reportType} onChange={e => setReportType(e.target.value)}>
            <option value="leave-summary">Leave Summary</option>
            <option value="leave-balance">Leave Balance</option>
          </select>
          <Button onClick={downloadExcel} loading={downloading} variant="success">
            <FileSpreadsheet size={16} /> Export Excel
          </Button>
        </div>
      </div>

      {/* Monthly chart */}
      <Card>
        <CardHeader>
          <h2 className="font-bold text-gray-800 dark:text-white flex items-center gap-2">
            <TrendingUp size={16} className="text-primary-500" /> Monthly Leave Applications — {year}
          </h2>
        </CardHeader>
        <CardBody>
          {mlLoading ? <div className="flex justify-center py-12"><Spinner size={24} /></div> : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={monthlyData?.monthly_data} barSize={32}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12 }} />
                <Bar dataKey="applications" fill="#6366f1" radius={[6, 6, 0, 0]} name="Applications" />
                <Bar dataKey="total_days" fill="#a5b4fc" radius={[6, 6, 0, 0]} name="Total Days" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </CardBody>
      </Card>

      {/* Leave summary table */}
      <Card>
        <CardHeader>
          <h2 className="font-bold text-gray-800 dark:text-white">Employee Leave Summary — {year}</h2>
        </CardHeader>
        {lsLoading ? (
          <div className="flex justify-center py-12"><Spinner size={24} /></div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50">
                <tr>
                  {['Employee ID', 'Name', 'Department', 'Designation', 'Total Days'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {(leaveSummary?.records || []).length === 0 ? (
                  <tr><td colSpan={5} className="py-10 text-center text-gray-400">No data for {year}</td></tr>
                ) : (leaveSummary?.records || []).map((r, i) => (
                  <tr key={i} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                    <td className="px-4 py-3 font-mono text-xs text-primary-600">{r.employee_id}</td>
                    <td className="px-4 py-3 font-semibold text-gray-800 dark:text-gray-200">{r.full_name}</td>
                    <td className="px-4 py-3 text-gray-500">{r.department}</td>
                    <td className="px-4 py-3 text-gray-500">{r.designation}</td>
                    <td className="px-4 py-3 font-bold text-primary-600">{r.total_days}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      {/* Balance report */}
      <Card>
        <CardHeader>
          <h2 className="font-bold text-gray-800 dark:text-white">Leave Balance Report — {year}</h2>
        </CardHeader>
        {blLoading ? (
          <div className="flex justify-center py-12"><Spinner size={24} /></div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50">
                <tr>
                  {['Employee', 'Department', 'Leave Type', 'Entitled', 'Used', 'Available', 'Carry Fwd'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {(balanceData?.records || []).length === 0 ? (
                  <tr><td colSpan={7} className="py-10 text-center text-gray-400">No balance data</td></tr>
                ) : (balanceData?.records || []).slice(0, 50).map((r, i) => (
                  <tr key={i} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                    <td className="px-4 py-3 font-semibold text-gray-800 dark:text-gray-200">{r.full_name}</td>
                    <td className="px-4 py-3 text-gray-500">{r.department}</td>
                    <td className="px-4 py-3 text-gray-600">{r.leave_type}</td>
                    <td className="px-4 py-3 text-center">{r.total_entitled}</td>
                    <td className="px-4 py-3 text-center text-red-500 font-medium">{r.used}</td>
                    <td className="px-4 py-3 text-center text-emerald-600 font-bold">{r.available}</td>
                    <td className="px-4 py-3 text-center text-blue-500">{r.carried_forward}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  )
}
