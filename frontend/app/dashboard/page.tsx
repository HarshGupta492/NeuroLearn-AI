'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'

import { useAuth } from '@/lib/auth-context'

export default function DashboardPage() {
  const { user, loading, logout } = useAuth()

  const router = useRouter()

  useEffect(() => {
    if (!loading && !user) {
      router.replace('/login')
    }
  }, [loading, user, router])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        Loading...
      </div>
    )
  }

  if (!user) return null

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-start mb-8">
          <div>
            <h1 className="text-3xl font-bold">
              Welcome, {user.full_name}
            </h1>

            <p className="text-gray-500 mt-2">
              {user.email}
            </p>

            <p className="text-sm text-blue-600 capitalize">
              {user.role}
            </p>
          </div>

          <button
            onClick={logout}
            className="bg-red-500 text-white px-4 py-2 rounded-lg hover:bg-red-600"
          >
            Logout
          </button>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          <div className="bg-white rounded-xl shadow p-6">
            <h2 className="font-semibold text-lg">
              Study Session
            </h2>

            <p className="text-gray-500 mt-2">
              Start AI focus tracking
            </p>

            <button
              onClick={() =>
                router.push('/dashboard/session')
              }
              className="mt-4 bg-blue-600 text-white px-5 py-2 rounded-lg hover:bg-blue-700"
            >
              Start Session
            </button>
          </div>

          <div className="bg-white rounded-xl shadow p-6">
            <h2 className="font-semibold text-lg">
              Focus Score
            </h2>

            <p className="text-4xl font-bold mt-3">
              --
            </p>

            <p className="text-gray-500 text-sm">
              Available after sessions
            </p>
          </div>

          <div className="bg-white rounded-xl shadow p-6">
            <h2 className="font-semibold text-lg">
              Sessions
            </h2>

            <p className="text-4xl font-bold mt-3">
              --
            </p>

            <p className="text-gray-500 text-sm">
              Coming from backend later
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}