
'use client'

import { useState } from 'react'
import api from '@/lib/api'
import { GoogleLogin } from '@react-oauth/google'

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleLogin(
    e: React.FormEvent<HTMLFormElement>
  ) {
    e.preventDefault()

    setLoading(true)
    setError('')

    try {
      const response = await api.post(
        '/auth/login',
        {
          email,
          password,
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
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
          'Login failed'
      )
    } finally {
      setLoading(false)
    }
  }

  async function handleGoogleLogin(
    credentialResponse: any
  ) {
    try {
      setError('')

      const response = await api.post(
        '/auth/google',
        {
          credential:
            credentialResponse.credential,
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
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
          'Google login failed'
      )
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-md bg-white rounded-xl shadow-lg p-8">
        <h1 className="text-3xl font-bold text-center mb-2">
          NeuroLearn AI
        </h1>

        <p className="text-center text-gray-500 mb-6">
          Sign in to continue
        </p>

        <div className="flex justify-center mb-4">
          <GoogleLogin
            onSuccess={handleGoogleLogin}
            onError={() =>
              setError(
                'Google login failed'
              )
            }
          />
        </div>

        <div className="relative my-4">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t" />
          </div>

          <div className="relative flex justify-center text-sm">
            <span className="bg-white px-2 text-gray-500">
              OR
            </span>
          </div>
        </div>

        <form
          onSubmit={handleLogin}
          className="space-y-4"
        >
          <div>
            <label className="block text-sm font-medium mb-1">
              Email
            </label>

            <input
              type="email"
              value={email}
              placeholder="Enter your email"
              onChange={(e) =>
                setEmail(e.target.value)
              }
              className="w-full border rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">
              Password
            </label>

            <input
              type="password"
              value={password}
              placeholder="Enter your password"
              onChange={(e) =>
                setPassword(e.target.value)
              }
              className="w-full border rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            />
          </div>
          <div className="text-right">
  <a
    href="/forgot-password"
    className="text-sm text-blue-600 hover:underline"
  >
    Forgot Password?
  </a>
</div>

          {error && (
            <div className="text-red-500 text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition disabled:opacity-50"
          >
            {loading
              ? 'Logging in...'
              : 'Login'}
          </button>
        </form>

        <p className="text-center text-sm text-gray-500 mt-6">
          Don't have an account?{' '}
          <a
            href="/register"
            className="text-blue-600 hover:underline"
          >
            Register
          </a>
        </p>
      </div>
    </div>
  )
}
