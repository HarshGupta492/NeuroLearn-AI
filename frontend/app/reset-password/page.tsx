'use client'

import { useState } from 'react'
import { useSearchParams } from 'next/navigation'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'

export default function ResetPasswordPage() {
  const params = useSearchParams()
  const router = useRouter()

  const [password, setPassword] =
    useState('')

  const [confirmPassword,
    setConfirmPassword] =
    useState('')

  const [message, setMessage] =
    useState('')

  const [loading, setLoading] =
    useState(false)

  async function handleSubmit(
    e: React.FormEvent
  ) {
    e.preventDefault()

    if (
      password !== confirmPassword
    ) {
      setMessage(
        'Passwords do not match'
      )
      return
    }

    const token =
      params.get('token')

    if (!token) {
      setMessage(
        'Invalid token'
      )
      return
    }

    setLoading(true)

    try {
      const res = await api.post(
        '/auth/reset-password',
        {
          token,
          new_password: password,
        }
      )

      setMessage(
        res.data.message
      )

      setTimeout(() => {
        router.push('/login')
      }, 2000)

    } catch (err: any) {
      setMessage(
        err?.response?.data?.detail ||
        'Reset failed'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">

      <div className="bg-white p-8 rounded-xl shadow-md w-full max-w-md">

        <h1 className="text-2xl font-bold mb-4">
          Reset Password
        </h1>

        <form
          onSubmit={handleSubmit}
          className="space-y-4"
        >

          <input
            type="password"
            placeholder="New Password"
            value={password}
            onChange={(e) =>
              setPassword(
                e.target.value
              )
            }
            className="w-full border px-4 py-2 rounded"
            required
          />

          <input
            type="password"
            placeholder="Confirm Password"
            value={confirmPassword}
            onChange={(e) =>
              setConfirmPassword(
                e.target.value
              )
            }
            className="w-full border px-4 py-2 rounded"
            required
          />

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 rounded"
          >
            {loading
              ? 'Updating...'
              : 'Reset Password'}
          </button>

        </form>

        {message && (
          <p className="mt-4">
            {message}
          </p>
        )}

      </div>

    </div>
  )
}