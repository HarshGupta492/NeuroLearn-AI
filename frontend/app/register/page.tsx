'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'
import axios from 'axios'
import { GoogleLogin } from '@react-oauth/google'

export default function RegisterPage() {
  const router = useRouter()

  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] =
    useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleRegister(
    e: React.FormEvent
  ) {
    e.preventDefault()

    setError('')

    if (password !== confirmPassword) {
      setError('Passwords do not match')
      return
    }

    setLoading(true)

    try {
      await api.post('/auth/register', {
        full_name: fullName,
        email,
        password,
      })

      router.push(
        `/check-email?email=${encodeURIComponent(
          email
        )}`
      )
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
          'Registration failed'
      )
    } finally {
      setLoading(false)
    }
  }

  async function handleGoogleLogin(
    credential: string
  ) {
    try {
      const response = await api.post(
        '/auth/google',
        {
          credential,
        }
      )

      localStorage.setItem(
        'access_token',
        response.data.access_token
      )

      localStorage.setItem(
        'refresh_token',
        response.data.refresh_token
      )

      window.location.href = '/dashboard'
    } catch {
      setError('Google signup failed')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">

      <div className="w-full max-w-md bg-white rounded-xl shadow-lg p-8">

        <h1 className="text-3xl font-bold text-center mb-2">
          Create Account
        </h1>

        <p className="text-center text-gray-500 mb-6">
          Join NeuroLearn AI
        </p>

        <form
          onSubmit={handleRegister}
          className="space-y-4"
        >

          <input
            type="text"
            placeholder="Full Name"
            value={fullName}
            onChange={(e) =>
              setFullName(e.target.value)
            }
            className="w-full border rounded-lg px-4 py-2"
            required
          />

          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) =>
              setEmail(e.target.value)
            }
            className="w-full border rounded-lg px-4 py-2"
            required
          />

          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
            className="w-full border rounded-lg px-4 py-2"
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
            className="w-full border rounded-lg px-4 py-2"
            required
                  />
                  <p className="text-xs text-gray-500">
  Password must be at least 8 characters.
</p>

          {error && (
            <p className="text-red-500 text-sm">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 rounded-lg"
          >
            {loading
              ? 'Creating Account...'
              : 'Create Account'}
          </button>

        </form>

        <div className="my-6 text-center">
  <div className="text-gray-400 mb-3">
    ───── OR ─────
  </div>
</div>

        <div className="flex justify-center">
         <GoogleLogin
  text="signup_with"
  shape="rectangular"
  theme="outline"
  size="large"
  onSuccess={(credentialResponse) => {
    if (credentialResponse.credential) {
      handleGoogleLogin(
        credentialResponse.credential
      )
    }
  }}
  onError={() =>
    setError(
      'Google signup failed'
    )
  }
/>
        </div>

        <p className="text-center text-sm text-gray-500 mt-6">
          Already have an account?{' '}
          <Link
            href="/login"
            className="text-blue-600 hover:underline"
          >
            Login
          </Link>
        </p>

      </div>
    </div>
  )
}