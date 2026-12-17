import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { getApiBase, setApiBase } from '../api'
import { useAuth } from '../auth'
import { enablePush, getPushStatus } from '../firebase'

// Pantalla "Conexión": solo útil en la app móvil (Capacitor), donde la URL
// de la API no puede ser relativa. Permite apuntar la app a otro backend
// (emulador, otra máquina de la red local, producción en Render…) sin
// recompilar. Al guardar, la sesión guardada se invalida a propósito.
export default function Settings() {
  const { refresh } = useAuth()
  const navigate = useNavigate()
  const [url, setUrl] = useState(getApiBase())
  const [saved, setSaved] = useState(false)

  // --- Firebase push ---
  const [push, setPush] = useState(null)
  const [pushBusy, setPushBusy] = useState(false)
  const [pushMsg, setPushMsg] = useState(null)

  useEffect(() => {
    let active = true
    getPushStatus().then((status) => {
      if (active) setPush(status)
    })
    return () => {
      active = false
    }
  }, [])

  const handleEnablePush = async () => {
    setPushBusy(true)
    setPushMsg(null)
    try {
      const token = await enablePush()
      setPush((prev) => ({ ...prev, permission: 'granted', token }))
      setPushMsg({
        type: 'success',
        text: '✅ Notificaciones activadas. Copia el token para enviar pushes de prueba desde la consola de Firebase (ver FIREBASE.md).',
      })
    } catch (err) {
      setPushMsg({
        type: 'danger',
        text: `${err.message}. Comprueba que google-services.json está en android/app/ y que recompilaste la app (FIREBASE.md).`,
      })
    } finally {
      setPushBusy(false)
    }
  }

  const handleCopyToken = async () => {
    if (!push?.token) return
    try {
      await navigator.clipboard.writeText(push.token)
      setPushMsg({ type: 'success', text: 'Token copiado al portapapeles.' })
    } catch {
      setPushMsg({ type: 'warning', text: 'No se pudo copiar: selecciona el texto manualmente.' })
    }
  }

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

            {push?.supported && (
              <>
                <hr className="my-4" />
                <h5 className="fw-bold">📬 Notificaciones push (Firebase)</h5>
                {!push.configured && (
                  <div className="alert alert-warning small mb-2" role="alert">
                    ⚠️ Firebase no está configurado en esta compilación. Añade tu{' '}
                    <code>google-services.json</code> en <code>android/app/</code> y
                    recompila siguiendo <strong>FIREBASE.md</strong>.
                  </div>
                )}
                {push.configured && (
                  <>
                    <p className="text-muted small mb-2">
                      Permiso de notificaciones:{' '}
                      {push.permission === 'granted'
                        ? '✅ concedido'
                        : push.permission === 'denied'
                          ? '🚫 denegado (actívalo en los ajustes de Android)'
                          : '⏳ pendiente'}
                    </p>
                    {push.token ? (
                      <div className="input-group input-group-sm mb-2">
                        <span className="input-group-text">Token FCM</span>
                        <input
                          readOnly
                          className="form-control font-monospace text-muted"
                          style={{ fontSize: '.7rem' }}
                          value={push.token}
                          onFocus={(e) => e.target.select()}
                        />
                        <button
                          className="btn btn-outline-secondary btn-sm"
                          type="button"
                          onClick={handleCopyToken}
                        >
                          Copiar
                        </button>
                      </div>
                    ) : (
                      <button
                        className="btn btn-primary w-100"
                        type="button"
                        disabled={pushBusy}
                        onClick={handleEnablePush}
                      >
                        {pushBusy ? 'Activando…' : '📬 Activar notificaciones'}
                      </button>
                    )}
                  </>
                )}
                {pushMsg && (
                  <div className={`alert alert-${pushMsg.type} small mb-0 mt-2`} role="status">
                    {pushMsg.text}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}