// Cliente API de la app "Entradas".
//
// Tiene dos modos de funcionamiento:
//  - WEB (por defecto): mismo origen (/api/v1) y sesión mediante cookies
//    HttpOnly gestionadas por el servidor. El refresco del access token
//    usa POST /auth/refresh (cookie).
//  - MÓVIL (Capacitor): la app corre en un origen local (capacitor://localhost),
//    donde las cookies SameSite no funcionarían cross-origin. En este modo se
//    usa una URL absoluta de la API (variable de build VITE_API_BASE, editable
//    en tiempo real desde la pantalla "Conexión") y autenticación Bearer:
//    login en POST /auth/token, refresco en POST /auth/token/refresh y tokens
//    guardados en el almacenamiento privado de la app (localStorage del WebView).

const ENV_API_BASE = (import.meta.env.VITE_API_BASE || '').replace(/\/+$/, '')

const BASE_KEY = 'entradas.api_base'
const ACCESS_KEY = 'entradas.access_token'
const REFRESH_KEY = 'entradas.refresh_token'

function storage() {
  try {
    return typeof localStorage !== 'undefined' ? localStorage : null
  } catch {
    return null
  }
}

/** URL base de la API: override en tiempo real > env de build > '' (mismo origen). */
export function getApiBase() {
  const ls = storage()
  const override = ls ? ls.getItem(BASE_KEY) : null
  if (override) return override.replace(/\/+$/, '')
  return ENV_API_BASE
}

/** true cuando la API es absoluta (modo móvil, auth Bearer). */
export function isMobileMode() {
  return /^https?:\/\//i.test(getApiBase())
}

function apiUrl(path) {
  return `${getApiBase()}/api/v1${path}`
}

export function getAccessToken() {
  const ls = storage()
  return ls ? ls.getItem(ACCESS_KEY) : null
}

export function setTokens(accessToken, refreshToken) {
  const ls = storage()
  if (!ls) return
  if (accessToken) ls.setItem(ACCESS_KEY, accessToken)
  if (refreshToken) ls.setItem(REFRESH_KEY, refreshToken)
}

export function clearTokens() {
  const ls = storage()
  if (!ls) return
  ls.removeItem(ACCESS_KEY)
  ls.removeItem(REFRESH_KEY)
}

/** Cambia la URL base de la API (pantalla Conexión). Invalida la sesión guardada. */
export function setApiBase(url) {
  const ls = storage()
  if (!ls) return
  clearTokens()
  const clean = (url || '').trim().replace(/\/+$/, '')
  if (clean) ls.setItem(BASE_KEY, clean)
  else ls.removeItem(BASE_KEY)
}

async function rawFetch(path, { body, headers, ...options } = {}) {
  const finalHeaders = { ...(headers || {}) }
  if (body && !(body instanceof URLSearchParams)) {
    finalHeaders['Content-Type'] = 'application/json'
  }
  const mobile = isMobileMode()
  const token = mobile ? getAccessToken() : null
  if (token) finalHeaders.Authorization = `Bearer ${token}`
  return fetch(apiUrl(path), {
    credentials: mobile ? 'omit' : 'same-origin',
    body,
    headers: finalHeaders,
    ...options,
  })
}

let refreshPromise = null

// Refresco móvil: rota el refresh token vía /auth/token/refresh y guarda el
// nuevo par. Devuelve false si no hay refresh token o la API lo rechaza.
async function refreshMobileToken() {
  const ls = storage()
  const refreshToken = ls ? ls.getItem(REFRESH_KEY) : null
  if (!refreshToken) return false
  try {
    const res = await fetch(apiUrl('/auth/token/refresh'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })
    if (!res.ok) return false
    const data = await res.json()
    setTokens(data.access_token, data.refresh_token)
    return true
  } catch {
    return false
  }
}

// fetch con cookies de sesión (web) o token Bearer (móvil) y refresco
// automático del access token. Si una request devuelve 401, intenta refrescar
// una sola vez (compartido entre llamadas concurrentes) y reintenta la request
// original. En modo móvil, si el refresh token también es inválido se limpian
// los tokens y la app volverá a pedir login.
export async function apiFetch(path, options = {}) {
  let res = await rawFetch(path, options)

  if (res.status === 401 && !path.startsWith('/auth/')) {
    if (isMobileMode()) {
      refreshPromise = refreshPromise || refreshMobileToken()
      try {
        const refreshed = await refreshPromise
        if (refreshed) {
          res = await rawFetch(path, options)
        } else {
          clearTokens()
        }
      } finally {
        refreshPromise = null
      }
    } else {
      refreshPromise = refreshPromise || rawFetch('/auth/refresh', { method: 'POST' })
      try {
        const refreshed = await refreshPromise
        if (refreshed.ok) {
          res = await rawFetch(path, options)
        }
      } finally {
        refreshPromise = null
      }
    }
  }

  return res
}

// Igual que apiFetch pero parsea JSON y lanza Error con el "detail" si falla
export async function apiJson(path, options) {
  const res = await apiFetch(path, options)
  let data = null
  try {
    data = await res.json()
  } catch {
    data = null
  }
  if (!res.ok) {
    const detail = data?.detail
    throw new Error(typeof detail === 'string' ? detail : `Error ${res.status}`)
  }
  return data
}