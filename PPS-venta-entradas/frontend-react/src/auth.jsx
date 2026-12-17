import { createContext, useCallback, useContext, useEffect, useState } from 'react'

import { apiJson, clearTokens, isMobileMode, setTokens } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async () => {
    try {
      const me = await apiJson('/auth/me')
      setUser(me)
      return me
    } catch {
      setUser(null)
      return null
    }
  }, [])

  useEffect(() => {
    refresh().finally(() => setLoading(false))
  }, [refresh])

  const login = useCallback(
    async (username, password) => {
      const form = new URLSearchParams({ username, password })
      // Móvil: flujo Bearer (/auth/token devuelve access + refresh en el cuerpo).
      // Web: flujo por cookies HttpOnly (/auth/login las establece).
      const data = await apiJson(isMobileMode() ? '/auth/token' : '/auth/login', {
        method: 'POST',
        body: form,
      })
      if (isMobileMode() && data?.access_token) {
        setTokens(data.access_token, data.refresh_token)
      }
      return refresh()
    },
    [refresh],
  )

  const logout = useCallback(async () => {
    try {
      await apiJson('/auth/logout', { method: 'POST' })
    } finally {
      clearTokens()
      setUser(null)
    }
  }, [])

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, refresh }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth debe usarse dentro de <AuthProvider>')
  return ctx
}
