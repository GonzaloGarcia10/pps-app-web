# Venta de Entradas — Backend + Frontend

Aplicación completa (API REST + interfaz web) desarrollada con FastAPI para la gestión y venta de entradas de eventos: teatro, cine, conciertos, deportes, congresos y más.

## Características

- Backend REST con FastAPI y SQLAlchemy
- Frontend server-rendered (Jinja2) con Bootstrap 5 y JavaScript
- SPA opcional en React (Vite + React Router) en `frontend-react/`, consume la misma API
- Autenticación JWT (registro y login de usuarios), tanto para la API (header `Authorization: Bearer`) como para el frontend (cookie `HttpOnly`)
- Páginas del frontend protegidas del lado del servidor (`/my-tickets`, `/admin`)
- Gestión de recintos (venues), eventos y asientos
- Compra y gestión de tickets en línea
- Estados de tickets: reservado, confirmado, cancelado, usado
- Tipos de eventos: cine, teatro, concierto, deporte, congreso, otro
- Panel de administración web para crear recintos, eventos y asientos
- **Versión móvil instalable (PWA)**: manifest, service worker con soporte offline y botón de instalación
- **App nativa Android (Capacitor)**: APK con auth Bearer, URL de API configurable y push **Firebase Cloud Messaging** (ver `FIREBASE.md`)

## Instalación

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

## Poblar con datos de ejemplo

```bash
python seed.py
```

Esto crea:
- Usuario administrador → **usuario: `admin` / contraseña: `admin123`**
- 7 recintos en Madrid y Barcelona (teatros, cines, auditorios, estadio y recinto ferial)
- 22 eventos próximos (teatro, cine, conciertos, deporte, congresos y otros) con precios realistas en euros
- Asientos de ejemplo para cada evento

El script es **idempotente**: si lo volvés a ejecutar, agrega solo lo que falte. Los eventos se
generan relativos a la fecha actual, por lo que siempre quedan en el futuro.

## Ejecución

```bash
uvicorn app.main:app --reload
```

Disponible en:

| URL | Descripción |
|---|---|
| `http://localhost:8000/` | Frontend — listado de eventos |
| `http://localhost:8000/login` | Inicio de sesión |
| `http://localhost:8000/register` | Registro de usuarios |
| `http://localhost:8000/my-tickets` | Mis tickets |
| `http://localhost:8000/admin` | Panel de administración (solo admin) |
| `http://localhost:8000/docs` | Documentación interactiva (Swagger UI) |
| `http://localhost:8000/redoc` | Documentación ReDoc |

### Ejecución con Docker Compose (entorno local = producción)

`docker-compose.yml` levanta los **dos servicios** tal como funcionan en
producción (Render): la app y una base de datos Postgres 18 real.

```
docker compose up -d
        ┌────────────────┐   ┌─────────────────┐
  :8010 │ app (FastAPI)  │──▶│ db (Postgres 18)│
        │ uvicorn :8000  │   │ :5432           │
        └────────────────┘   └─────────────────┘
```

```bash
docker compose up -d          # arranca todo (la app espera a que Postgres esté sano)
docker compose logs -f app    # ver logs
docker compose down           # parar
docker compose down -v        # parar + borrar los datos de la BD
```

> **Nota:** la imagen `app` copia el código en tiempo de build (`COPY . .`). Tras
> modificar código (frontend o backend), recrea el contenedor con
> `docker compose up -d --build app` para que `localhost:8010` sirva la versión
> nueva. Los datos no se pierden: viven en el volumen `db-data` del servicio `db`.

| Servicio | Detalle |
|---|---|
| `app` | Construido desde el `Dockerfile`; corre como usuario sin privilegios, autoseed con `SEED_ON_START=true` |
| `db` | `postgres:18` con volumen persistente (`db-data`); el app lo usa vía `DATABASE_URL=postgresql+psycopg://...@db:5432/...` |

Con el compose arriba, la app está en **`http://localhost:8010`** y la BD en
`localhost:5432` (usuario `ventaentradas_db_user`).

## Estructura del Proyecto

```
app/
├── api/
│   ├── deps.py              # Dependencias (auth, db)
│   └── v1/
│       ├── auth.py          # Autenticación y registro
│       ├── venues.py        # Recintos
│       ├── events.py        # Eventos
│       ├── seats.py         # Asientos
│       ├── tickets.py       # Tickets/Compras
│       └── api.py           # Router principal
├── core/
│   ├── config.py            # Configuración
│   └── security.py          # JWT y encriptación
├── db/
│   ├── base.py              # Base SQLAlchemy
│   └── session.py           # Sesión DB
├── models/                  # Modelos SQLAlchemy
├── schemas/                 # Esquemas Pydantic
├── web.py                   # Rutas del frontend (Jinja2)
└── main.py                  # Aplicación principal
frontend/
├── templates/               # Plantillas HTML (Jinja2)
└── static/
    ├── css/style.css
    └── js/                  # Lógica del frontend
frontend-react/              # SPA opcional en React (Vite)
tests/                       # Tests con pytest
seed.py                      # Script de datos de ejemplo
```

## Endpoints principales

| Método | Endpoint | Descripción | Auth |
|---|---|---|---|
| GET | `/health` | Health check | No |
| POST | `/api/v1/auth/register` | Registrar usuario | No |
| POST | `/api/v1/auth/login` | Login web (OAuth2, cookies) | No |
| POST | `/api/v1/auth/token` | Login móvil (OAuth2, devuelve ambos tokens) | No |
| POST | `/api/v1/auth/token/refresh` | Refresco de tokens para clientes móviles | No |
| POST | `/api/v1/auth/refresh` | Refresco de sesión web (cookie) | No |
| POST | `/api/v1/auth/logout` | Cerrar sesión (borra cookie) | No |
| GET | `/api/v1/auth/me` | Usuario actual | Usuario |
| GET | `/api/v1/venues/` | Listar recintos | No |
| POST | `/api/v1/venues/` | Crear recinto | Admin |
| GET | `/api/v1/events/` | Listar eventos | No |
| GET | `/api/v1/events/{id}` | Obtener evento | No |
| POST | `/api/v1/events/` | Crear evento | Admin |
| GET | `/api/v1/seats/event/{id}/available` | Asientos disponibles | No |
| POST | `/api/v1/seats/bulk` | Crear asientos en lote | Admin |
| POST | `/api/v1/tickets/purchase` | Comprar ticket | Usuario |
| GET | `/api/v1/tickets/my-tickets` | Mis tickets | Usuario |
| PUT | `/api/v1/tickets/{id}/confirm` | Confirmar ticket | Usuario |
| PUT | `/api/v1/tickets/{id}/cancel` | Cancelar ticket | Usuario |
| DELETE | `/api/v1/tickets/{id}` | Eliminar ticket cancelado | Usuario |

## Autenticación

La app usa **JWT** en tres modalidades:

- **API / Swagger / tests**: header `Authorization: Bearer <token>`.
- **Frontend web**: el login guarda el JWT en una **cookie `HttpOnly`** (`access_token`), que el
  navegador envía automáticamente. JavaScript no puede leer el token (mitiga XSS).
- **App móvil (Capacitor)**: en el WebView las cookies `SameSite` no funcionarían cross-origin,
  así que la app usa el flujo Bearer: `POST /auth/token` devuelve `access_token` + `refresh_token`
  en el cuerpo, la app los guarda en su almacenamiento privado y los envía en `Authorization`.
  El refresco rota el refresh token (`POST /auth/token/refresh`). El flujo por cookies de la web
  no se ve afectado (el refresh token nunca se expone en el login web).

Rutas del frontend protegidas **del lado del servidor** (`app/web.py`):

- `/my-tickets` → si no hay sesión, redirige a `/login?next=/my-tickets`.
- `/admin` → si no hay sesión redirige a `/login?next=/admin`; si el usuario no es admin, redirige a `/`.

El logout (`POST /api/v1/auth/logout`) elimina la cookie.

## Uso del frontend

1. Ejecutar `python seed.py` y luego `uvicorn app.main:app --reload`.
2. Abrir `http://localhost:8000`.
3. Iniciar sesión como `admin` / `admin123` para crear recintos, eventos y asientos desde el panel **Admin**.
4. Registrarse como usuario normal para comprar entradas desde la página de cada evento.

## 📱 Versión móvil (PWA)

La web es una **Progressive Web App**: se puede instalar en el móvil (Android e iOS) desde el
navegador y funciona como una app más, con icono propio, pantalla completa y soporte offline
básico. Reutiliza el 100% del frontend (mismo estilo, mismos componentes), tal y como pide el
enfoque híbrido.

### Cómo instalarla

- **Android (Chrome/Edge):** abrir la web → menú ⋮ → *"Instalar app"* (o el botón **📲 Instalar app**
  que aparece en la barra de navegación cuando el navegador lo permite).
- **iOS (Safari):** abrir la web → botón *Compartir* → *"Añadir a pantalla de Inicio"*.

### Piezas

| Archivo | Rol |
|---|---|
| `frontend/static/manifest.webmanifest` | Manifiesto PWA (nombre, iconos, color de tema, pantalla completa) |
| `frontend/static/sw.js` | Service worker: cache de assets y páginas |
| `frontend/static/js/pwa.js` | Registro del SW, botón "Instalar app" e indicador offline |
| `frontend/static/icons/` | Iconos 180/192/512 px (+ versión *maskable* para Android) |
| `app/web.py` | Sirve `/manifest.webmanifest` y `/sw.js` desde la raíz (scope completo) |

### Estrategia de caché del service worker

- **`/api/...` → nunca se cachea** (siempre red): los datos de eventos, butacas y entradas
  están siempre frescos.
- **`/static/...` → cache-first** con revalidación: las URLs llevan `?v=<timestamp>`
  (cache-busting), así cualquier cambio se propaga solo.
- **Páginas HTML → network-first** con fallback a la última versión guardada: la app abre
  aunque no haya conexión (mostrando un aviso "📡 Sin conexión").

> La PWA requiere **HTTPS o localhost** para que los navegadores habiliten el service worker.
> En Render (HTTPS) funciona directamente.

### Hoja de ruta móvil

1. ✅ **Fase 1 — PWA**: instalación, offline básico y mejoras visuales móvil.
2. ✅ **Fase 2 — APK nativa con Capacitor** (sección siguiente): shell Android nativo que
   reutiliza la SPA React, con auth Bearer y URL de API configurable.
3. ✅ **Fase 3 — Firebase Cloud Messaging**: push para Android con
   [`@capacitor-firebase/messaging`](FIREBASE.md) (guía de configuración paso a paso en
   `FIREBASE.md`; la app compila y funciona incluso sin configurar el proyecto Firebase).

### Fase 2 — App nativa Android (Capacitor)

`frontend-react/android/` es un **proyecto Android nativo** (Gradle + Android SDK) generado con
[Capacitor](https://capacitorjs.com): envuelve la SPA React (`webDir: dist`) en un shell nativo
que se compila a **APK instalable**. Es el enfoque híbrido que pide el enunciado: se reutiliza
el frontend web tal cual y se compila con herramientas de desarrollo móvil (Gradle/SDK, el mismo
entorno que Android Studio).

#### Autenticación en móvil

En el WebView las cookies `SameSite` no funcionarían contra una API remota, así que la app usa el
flujo **Bearer** con endpoints dedicados (`app/api/v1/auth.py`):

- `POST /api/v1/auth/token` → devuelve `access_token` + `refresh_token` en el cuerpo (sin cookies).
- `POST /api/v1/auth/token/refresh` → rota el refresh token y emite un nuevo par.
- `frontend-react/src/api.js` detecta automáticamente el modo: si la URL de la API es absoluta
  (modo móvil) usa Bearer + tokens en el almacenamiento del WebView; si es relativa (web) usa
  cookies `HttpOnly` como antes. Los tests del flujo web garantizan que no se expone el refresh
  token (`tests/test_mobile_auth.py`).

#### Pantalla "Conexión" (⚙️)

La URL de la API se fija en el build (`VITE_API_BASE`) y puede **cambiarse en tiempo real** desde
la pantalla ⚙️ Conexión de la app (útil para apuntar al emulador, a la red local o a producción
sin recompilar). Al cambiarla, la sesión guardada se invalida.

#### Compilar la APK

Requisitos: JDK 17+ (tenéis OpenJDK 21), Android SDK con `platforms;android-37.0` y
`build-tools;37.0.0` (Cmdline Tools), y Node 18+.

```bash
cd frontend-react

# 1) Build de la SPA en modo móvil (la URL por defecto es la del emulador Android;
#    usad la URL de Render o la IP local de vuestro Mac si probáis en un móvil físico)
VITE_API_BASE=http://10.0.2.2:8010 npm run build

# 2) Sincronizar la web con el proyecto nativo
npx cap sync android

# 3) Compilar la APK debug
cd android && ./gradlew assembleDebug
# → android/app/build/outputs/apk/debug/app-debug.apk
```

Si Gradle no encuentra el SDK: `export ANDROID_HOME=~/Library/Android/sdk` (o cread
`android/local.properties` con `sdk.dir=...`; ya está ignorado por git).

#### Instalar en un móvil

1. **Con USB**: activar "Depuración USB" en el móvil → `adb install -r app-debug.apk`.
2. **Sin USB**: copiar la APK al móvil (Drive/AirDrop/cable) y abrirla; Android pedirá permitir
   "instalar apps de orígenes desconocidos" para esa app.
3. Abrir la app → pantalla **⚙️ Conexión** → poner la URL de la API (p. ej. `http://IP-del-Mac:8010`
   con `docker compose up -d` en el Mac, o la URL de Render) → iniciar sesión.

#### Notas de seguridad

- `usesCleartextTraffic="true"` en el manifest solo permite http:// en desarrollo (emulador/red
  local). En producción la API es **HTTPS** (Render) y el flag podría quitarse.
- Los tokens viven en el `localStorage` del WebView (sandbox privado de la app, no accesible
  desde otras apps ni desde la web). Mejora futura: almacenamiento cifrado con
  `@capacitor/preferences` + keystore, o `Capacitor SecureStorage`.
- El refresh token rota en cada uso (igual que el flujo web por cookies).

## Frontend React (SPA)

Además del frontend Jinja (server-rendered) descrito arriba, el proyecto incluye una **SPA en React**
en `frontend-react/` (Vite + React + React Router + Bootstrap). Consume la misma API y usa la misma
cookie `HttpOnly` para la sesión.

### Requisitos
- Node.js 18+ y npm

### Desarrollo

1. Levantá el backend en el puerto 8000:
   ```bash
   uvicorn app.main:app --reload
   ```
2. En otra terminal, instalá dependencias y arrancá Vite (puerto 5173):
   ```bash
   cd frontend-react
   npm install
   npm run dev
   ```
3. Abrí `http://localhost:5173`.

Vite hace **proxy** de `/api` hacia `http://127.0.0.1:8000`, así que las cookies de sesión viajan
como mismo origen (no hay problemas de CORS).

### Build de producción

```bash
cd frontend-react
npm run build      # genera dist/
npm run preview    # sirve dist/ para probar
```

### Estructura

```
frontend-react/
├── index.html
├── vite.config.js        # proxy /api → backend
└── src/
    ├── main.jsx          # punto de entrada
    ├── App.jsx           # rutas (React Router)
    ├── api.js            # apiFetch / apiJson (cookies)
    ├── auth.jsx          # AuthContext (/auth/me, login, logout)
    ├── utils.js          # formatos € y fecha, iconos
    ├── style.css         # estilos (compartidos con el frontend Jinja)
    ├── components/       # Navbar, Footer, Layout, EventCard, ProtectedRoute
    └── pages/            # Home, EventDetail, MyTickets, Admin, Login, Register, NotFound
```

## Uso de la API (curl)

```bash
# Registro
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"test123"}'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=test123"

# Comprar un ticket (usar el token del login)
curl -X POST "http://localhost:8000/api/v1/tickets/purchase" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"seat_id":1}'
```

## Tests

```bash
pytest -v
```

### Tests funcionales (Playwright)

Pruebas e2e de la app web con navegador real. El fixture arranca un servidor
uvicorn contra un SQLite temporal con datos de ejemplo (`seed.py`) y prueba el
flujo completo de la interfaz:

| Test | Qué verifica |
|---|---|
| `test_home_shows_seeded_events` | La home lista los 23 eventos del seed |
| `test_home_filters_by_type` | Los filtros por tipo de evento |
| `test_home_navigation_links` | La navegación del navbar lleva a la home |
| `test_register_new_user_and_login` | Registro → login → navbar autenticada |
| `test_register_rejects_duplicate_email` | Registro con email repetido falla |
| `test_login_with_wrong_password_shows_error` | Login fallido muestra el error |
| `test_logout` | Logout limpia la sesión |
| `test_my_tickets_requires_login` | `/my-tickets` redirige a `/login` sin sesión |
| `test_admin_requires_admin_role` | `/admin` redirige a usuarios no admin |
| `test_admin_page_visible_for_admin` | El admin ve el panel con recintos |
| `test_event_page_shows_seats` | El detalle de evento pinta las 120 butacas |
| `test_purchase_ticket_and_show_in_my_tickets` | Compra completa: butaca → ticket visible |
| `test_purchase_requires_login` | Comprar sin sesión pide login |
| `test_cancel_ticket_frees_seat` | Cancelar libera la butaca para otra compra |

```bash
pip install -r e2e/requirements.txt
playwright install chromium
pytest e2e -v
```

### Test de estrés y anti-DDoS (Locust)

Repartidos entre **despliegue local** y **producción**:

- `stress/locustfile.py` — 3 perfiles de usuarios concurrentes (navegación,
  autenticación y compra de butacas con manejo de conflictos).
- `stress/ddos_attack.py` — simula ataques y verifica que la app siga
  disponible sin errores 5xx:
  - **Inundación del login** (brute force, ~1200 req/s sostenidos).
  - **Peticiones malformadas**: body de 5 MB, path traversal, método no
    permitido, SQLi en el login y content-type inválido.
  - **Slowloris**: 50 conexiones lentas que saturan workers.
- `stress/run_stress.sh` — orquesta todo: arranca el servidor local (SQLite +
  seed) si hace falta, corre Locust y luego las pruebas anti-DDoS.

```bash
pip install -r stress/requirements.txt

# Local (arranca la app solo si no está corriendo):
./stress/run_stress.sh                                  # 20 usuarios, 60 s
./stress/run_stress.sh http://127.0.0.1:8000 50 120 10  # 50 usuarios, 120 s

# Producción (Render) — plan free: duraciones cortas para no quemar la instancia
./stress/run_stress.sh https://tu-servicio.onrender.com 5 60 1
```

Resultado local de referencia (10 usuarios / 30 s): 238 peticiones, 0 fallos,
p95 < 35 ms; anti-DDoS: la app resiste ~1233 req/s de logins inválidos, las
peticiones malformadas y el slowloris sin dejar de responder.

### CI/CD — GitHub Actions

`.github/workflows/ci.yml` corre **automáticamente en cada push a `main` y en cada
Pull Request**, con 5 jobs en paralelo sobre un runner de GitHub:

| Job | Qué ejecuta | Suite |
|---|---|---|
| `backend` | `pip install -r requirements.txt` + `pytest tests/ -v` | 18 tests (13 API + 5 de dependencias) con FastAPI TestClient |
| `frontend` | `npm ci` + `npm test` (Vitest) | 13 tests de la SPA React (lógica pura + componentes con Testing Library) |
| `e2e` | `playwright install --with-deps chromium` + `pytest e2e -v` | 14 tests funcionales con navegador real (Playwright) |
| `dependencies` | `pip-audit` + `npm audit` | Auditoría de vulnerabilidades en dependencias Python y npm |
| `stress` (extra) | `./stress/run_stress.sh http://127.0.0.1:8000 8 20 4` | Locust + anti-DDoS con carga reducida |

- **Puerta de calidad**: el código llega a producción solo si pasa los 5 jobs.
- No requiere configuración: GitHub habilita Actions por defecto en el repo; cada
  corrida queda registrada con sus logs y resultados en la pestaña **Actions**.
- Cada job corre en un runner limpio y en paralelo (≈3-4 min la corrida completa).

### Análisis de dependencias (Dependabot + auditoría)

Además del job `dependencies` del CI, el repo incluye `.github/dependabot.yml`:

- **Dependabot** abre PRs automáticos cuando una dependencia tiene una
  vulnerabilidad conocida o una versión nueva (ecosistemas: `pip`, `npm`,
  `docker` y `github-actions`).
- El job `dependencies` del CI **falla** si `pip-audit` o `npm audit` encuentran
  vulnerabilidades de seguridad (nivel `high` en npm), actuando como barrera.
- Como resultado de esta auditoría se **retiró `python-jose`** (vulnerable a
  PYSEC-2026-4298 y PYSEC-2026-1325, sin corrección disponible) y se migró a
  **PyJWT**; y se actualizaron `react-router` y `vitest` a versiones sin
  vulnerabilidades conocidas.
