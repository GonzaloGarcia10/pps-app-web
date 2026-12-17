# 🔥 Firebase — Notificaciones push (Fase 3)

La app móvil integra **Firebase Cloud Messaging (FCM)** como plataforma de desarrollo móvil de
respaldo (lo que pide el enunciado): notificaciones push en Android mediante el plugin oficial de
la comunidad [`@capacitor-firebase/messaging`](https://capawesome.io/blog/how-to-use-firebase-in-a-capacitor-app/)
(v9, compatible con Capacitor ≥ 9).

## Estado actual (sin configurar Firebase)

La app **compila e instala sin** proyecto Firebase: el plugin Gradle `google-services` solo se
aplica si existe `frontend-react/android/app/google-services.json` (comprobación en
`android/app/build.gradle`). Sin ese archivo, la pantalla **⚙️ Conexión** muestra
"⚠️ Firebase no configurado" y todo lo demás funciona con normalidad.

## Configuración (≈10 minutos, requiere cuenta de Google)

### 1. Crear el proyecto Firebase

1. Entra en <https://console.firebase.google.com> → **"Añadir proyecto"**.
2. Nombre sugerido: `pps-venta-entradas`. Google Analytics puedes desactivarlo (no es necesario
   para push).

### 2. Añadir la app Android

1. Dentro del proyecto: **"Añadir app" → icono Android**.
2. **Nombre del paquete**: `com.gonzalogarcia.entradas`
   (debe coincidir EXACTO; está en `frontend-react/android/app/build.gradle` → `applicationId`).
3. Apodo: el que quieras (p. ej. "Entradas").
4. SHA-1 / certificado de depuración: **puedes saltártelo** (no es necesario para el push básico
   de FCM).
5. Descarga el archivo **`google-services.json`**.

### 3. Colocar el archivo

Cópialo a:

```
PPS-venta-entradas/frontend-react/android/app/google-services.json
```

Puedes commitearlo al repo sin problema: las claves de configuración de Firebase son
identificadores de app, no secretos (la seguridad real vive en las reglas y la consola de
Firebase).

### 4. Recompilar la APK

```bash
cd PPS-venta-entradas/frontend-react
VITE_API_BASE=http://10.0.2.2:8010 npm run build   # o la URL de tu API (ver README)
npx cap sync android
cd android && ./gradlew assembleDebug
```

Al existir el JSON, el plugin `google-services` se aplicará automáticamente y la APK llevará
Firebase real dentro.

### 5. Activar el push en el móvil

1. Instala la nueva APK y abre la app.
2. Ve a **⚙️ Conexión** → sección **"📬 Notificaciones push (Firebase)"**.
3. Pulsa **"📬 Activar notificaciones"** y concede el permiso que pide Android 13+.
4. La pantalla mostrará tu **token FCM** → cópialo (botón "Copiar").

### 6. Enviar un push de prueba desde la consola

1. Firebase Console → tu proyecto → sección **Cloud Messaging** (Messaging).
2. **"Enviar mensaje" / "Nueva campaña"**.
3. Tipo: *mensaje de notificación*; título: `🎟️ Entradas` y el texto que quieras.
4. Destinatarios: **dispositivo específico** → pega el token FCM que copiaste.
5. Enviar → en segundos la notificación aparece en la bandeja del móvil (con el icono blanco de
   entrada que genera la app).

## Qué se integró (detalle técnico)

| Pieza | Archivo | Función |
|---|---|---|
| Plugin nativo | `@capacitor-firebase/messaging` (npm) | Puente con FCM en Android |
| Módulo JS | `frontend-react/src/firebase.js` | Estado, permisos y token; se carga solo en nativo (import dinámico) |
| UI | `frontend-react/src/pages/Settings.jsx` | Sección push en ⚙️ Conexión: activar + ver/copiar token FCM |
| Gradle | `android/app/build.gradle` | Aplica `google-services` solo si existe el JSON |
| Manifest | `android/app/src/main/AndroidManifest.xml` | Icono de notificación push (`default_notification_icon`) |
| Icono push | `android/app/src/main/res/drawable-*/push_icon.png` | Entrada blanca sobre transparente (recomendación FCM) |

En la **web** no pasa nada: `firebase.js` detecta que no es plataforma nativa y el plugin nunca
se carga (los tests y el build web quedan intactos).

## Notas de seguridad

- El push es **opt-in**: el usuario lo activa desde la app y concede el permiso del sistema.
- La autenticación sigue siendo la de tu propio backend (FastAPI + JWT Bearer); Firebase no la
  sustituye, actúa como **plataforma de respaldo móvil** (notificaciones), como pide el enunciado.
- `usesCleartextTraffic` sigue siendo solo para desarrollo; con la API en HTTPS (Render) no es
  necesario.

## Ideas ampliables (post-entrega)

- **Topics por categoría**: suscribir push a `conciertos`, `deportes`… y lanzar campañas por
  tipología de evento (`subscribeToTopic` ya lo expone el plugin).
- **Recordatorios**: guardar el token FCM en el backend y enviar un push 1 día antes de cada
  evento comprado (requiere cuenta de servicio de Firebase).
- **Analytics / Crashlytics**: otros plugins del mismo ecosistema (`@capacitor-firebase/analytics`,
  `@capacitor-firebase/crashlytics`) para medir uso y fallos en producción.