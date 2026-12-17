import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { getApiBase, setApiBase } from '../api'
import { useAuth } from '../auth'

// Pantalla "Conexión": solo útil en la app móvil (Capacitor), donde la URL
// de la API no puede ser relativa. Permite apuntar la app a otro backend
// (emulador, otra máquina de la red local, producción en Render…) sin
// recompilar. Al guardar, la sesión guardada se invalida a propósito.
export default function Settings() {
  const { refresh } = useAuth()
  const navigate = useNavigate()
  const [url, setUrl] = useState(getApiBase())
  const [saved, setSaved] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setApiBase(url)
    setSaved(true)
    await refresh()
    navigate('/')
  }

  return (
    <div className="row justify-content-center">
      <div className="col-md-8 col-lg-6">
        <div className="card auth-card">
          <div className="card-header">
            <h4>🔌 Conexión con la API</h4>
          </div>
          <div className="card-body p-4">
            <p className="text-muted small">
              URL base del backend al que se conecta esta app. Ejemplos:
            </p>
            <ul className="text-muted small">
              <li>
                <code>http://10.0.2.2:8010</code> — emulador Android con la app en Docker
                en tu Mac (10.0.2.2 es el host visto desde el emulador).
              </li>
              <li>
                <code>http://192.168.x.x:8010</code> — móvil en la misma WiFi que el
                equipo con Docker (usa la IP local de tu Mac).
              </li>
              <li>
                <code>https://tu-app.onrender.com</code> — producción (HTTPS).
              </li>
            </ul>
            <form onSubmit={handleSubmit}>
              <div className="mb-3">
                <label className="form-label" htmlFor="apiBaseInput">
                  URL de la API
                </label>
                <input
                  className="form-control"
                  id="apiBaseInput"
                  type="url"
                  value={url}
                  onChange={(e) => {
                    setUrl(e.target.value)
                    setSaved(false)
                  }}
                  placeholder="http://192.168.1.100:8010"
                  required
                />
              </div>
              <button type="submit" className="btn btn-primary w-100">
                Guardar y reconectar
              </button>
            </form>
            {saved && (
              <div className="alert alert-success mt-3 mb-0" role="status">
                ✅ URL guardada. Inicia sesión de nuevo: la sesión anterior se
                invalidó al cambiar de servidor.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}