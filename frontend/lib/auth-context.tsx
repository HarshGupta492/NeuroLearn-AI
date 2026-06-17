'use client'

import {
  createContext,
  useContext,
  useEffect,
  useState,
  ReactNode,
} from 'react'

import api from './api'

interface User {
  id: string
  email: string
  full_name: string
  role: string
}

interface AuthContextType {
  user: User | null
  loading: boolean
  logout: () => void
  setUser: (user: User | null) => void
}

const AuthContext =
  createContext<AuthContextType>({
    user: null,
    loading: true,
    logout: () => {},
    setUser: () => {},
  })

export function AuthProvider({
  children,
}: {
  children: ReactNode
}) {
  const [user, setUser] =
    useState<User | null>(null)

  const [loading, setLoading] =
    useState(true)

  useEffect(() => {
    const loadUser = async () => {
      try {
        const token =
          localStorage.getItem(
            'access_token'
          )

        if (!token) {
          setLoading(false)
          return
        }

        const response =
          await api.get('/auth/me')

        setUser(response.data)
      } catch (error) {
        localStorage.removeItem(
          'access_token'
        )

        localStorage.removeItem(
          'refresh_token'
        )

        setUser(null)
      } finally {
        setLoading(false)
      }
    }

    loadUser()
  }, [])

  const logout = () => {
    localStorage.removeItem(
      'access_token'
    )

    localStorage.removeItem(
      'refresh_token'
    )

    setUser(null)

    window.location.href =
      '/login'
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        logout,
        setUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () =>
  useContext(AuthContext)