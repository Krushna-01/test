import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { CalendarCheck, Eye, EyeOff, LogIn } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { getErrorMessage } from '@/lib/api'

const DEMO_ACCOUNTS = [
  { role: 'Admin',    email: 'admin@leaveflow.com',    password: 'Admin@123'    },
  { role: 'HR',       email: 'hr@leaveflow.com',       password: 'HR@123456'    },
  { role: 'Manager',  email: 'manager@leaveflow.com',  password: 'Manager@123'  },
  { role: 'Employee', email: 'employee@leaveflow.com', password: 'Emp@123456'   },
]

const ROLE_ROUTES = {
  admin: '/admin', hr: '/hr', manager: '/manager', employee: '/employee',
}

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPwd, setShowPwd] = useState(false)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    if (!email || !password) { toast.error('Please enter email and password'); return }
    setLoading(true)
    try {
      const data = await login(email, password)
      toast.success(`Welcome back!`)
      navigate(ROLE_ROUTES[data.role] || '/employee')
    } catch (err) {
      toast.error(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  function fillDemo(acc) {
    setEmail(acc.email)
    setPassword(acc.password)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-600 via-primary-700 to-purple-800 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-3xl bg-white/20 backdrop-blur mb-4">
            <CalendarCheck size={30} className="text-white" />
          </div>
          <h1 className="text-3xl font-black text-white tracking-tight">LeaveFlow</h1>
          <p className="text-primary-200 mt-1 text-sm">Employee Leave Management System</p>
        </div>

        {/* Card */}
        <div className="bg-white dark:bg-gray-900 rounded-3xl shadow-2xl overflow-hidden">
          <div className="px-8 pt-8 pb-6">
            <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-1">Sign in to your account</h2>
            <p className="text-sm text-gray-500">Enter your credentials to continue</p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Email address</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  className="input-base"
                  autoFocus
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-gray-500 uppercase tracking-wide block mb-1.5">Password</label>
                <div className="relative">
                  <input
                    type={showPwd ? 'text' : 'password'}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    className="input-base pr-10"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPwd((v) => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                  >
                    {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full btn-primary py-3 flex items-center justify-center gap-2 mt-2"
              >
                {loading ? (
                  <><span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" /> Signing in…</>
                ) : (
                  <><LogIn size={16} /> Sign In</>
                )}
              </button>
            </form>
          </div>

          {/* Demo accounts */}
          <div className="border-t border-gray-100 dark:border-gray-800 px-8 py-5 bg-gray-50 dark:bg-gray-800/50">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-3">Quick access — demo accounts</p>
            <div className="grid grid-cols-2 gap-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.role}
                  onClick={() => fillDemo(acc)}
                  className="text-left px-3 py-2.5 rounded-xl bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 hover:border-primary-400 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-colors group"
                >
                  <p className="text-xs font-bold text-gray-700 dark:text-gray-200 group-hover:text-primary-700">{acc.role}</p>
                  <p className="text-[10px] text-gray-400 truncate">{acc.email}</p>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
