// Firebase Cloud Messaging (notificaciones push) para la app móvil nativa.
//
// Solo se activa dentro de Capacitor (nativo): en la web este módulo no hace
// nada (el import del plugin es dinámico y nunca se carga).
//
// Requiere un google-services.json real en android/app/ (ver FIREBASE.md).
// Si no existe, Firebase no llega a inicializarse y las llamadas fallan:
// la UI muestra "no configurado" y el resto de la app funciona con normalidad.

import { Capacitor } from '@capacitor/core'

let messaging = null

async function getMessaging() {
  if (!Capacitor.isNativePlatform()) return null
  if (!messaging) {
    const mod = await import('@capacitor-firebase/messaging')
    messaging = mod.FirebaseMessaging
  }
  return messaging
}

/**
 * Estado del push en este dispositivo:
 * { supported, configured, permission, token }
 *  - supported:  corre en app nativa (no en web)
 *  - configured: Firebase inicializado (google-services.json presente)
 *  - permission: 'granted' | 'denied' | 'prompt' | 'unsupported'
 *  - token:      token FCM si hay permiso concedido
 */
export async function getPushStatus() {
  const fm = await getMessaging()
  if (!fm) {
    return {
      supported: Capacitor.isNativePlatform(),
      configured: false,
      permission: 'unsupported',
      token: null,
    }
  }
  try {
    const perm = await fm.checkPermissions()
    let token = null
    if (perm.receive === 'granted') {
      try {
        token = (await fm.getToken()).token
      } catch {
        token = null
      }
    }
    return { supported: true, configured: true, permission: perm.receive, token }
  } catch {
    // Firebase no está inicializado (falta google-services.json o es inválido)
    return { supported: true, configured: false, permission: 'unsupported', token: null }
  }
}

/** Pide el permiso de notificaciones y devuelve el token FCM del dispositivo. */
export async function enablePush() {
  const fm = await getMessaging()
  if (!fm) throw new Error('Push solo disponible en la app móvil nativa')
  const perm = await fm.requestPermissions()
  if (perm.receive !== 'granted') {
    throw new Error('Permiso de notificaciones denegado')
  }
  const { token } = await fm.getToken()
  return token
}