'use client'

import { useEffect, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import api from '@/lib/api'

export default function VerifyEmailPage() {
  const params = useSearchParams()

  const [loading, setLoading] = useState(true)
  const [success, setSuccess] = useState(false)
  const [message, setMessage] = useState('')

  useEffect(() => {
    const verify = async () => {
      const token = params.get('token')

      if (!token) {
        setMessage('Invalid verification link')
        setLoading(false)
        return
      }

      try {
        const res = await api.post(
          '/auth/verify-email',
          { token }
        )

        setSuccess(true)
        setMessage(res.data.message)

      } catch (err: any) {
        setMessage(
          err?.response?.data?.detail ||
          'Verification failed'
        )
      } finally {
        setLoading(false)
      }
    }

    verify()
  }, [params])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="bg-white p-8 rounded-xl shadow-md w-full max-w-md">

        <h1 className="text-2xl font-bold mb-4">
          Email Verification
        </h1>

        {loading ? (
          <p>Verifying...</p>
        ) : (
          <>
            <p className="mb-4">
              {message}
            </p>

            {success && (
              <Link
                href="/login"
                className="bg-blue-600 text-white px-4 py-2 rounded"
              >
                Go To Login
              </Link>
            )}
          </>
        )}

      </div>
    </div>
  )
}