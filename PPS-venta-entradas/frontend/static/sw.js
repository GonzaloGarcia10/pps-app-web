/* Service worker de la PWA "Entradas".
 *
 * Estrategia de cache (pensada para que los datos SIEMPRE estén frescos):
 *  - /api/...        → nunca se cachea (siempre red). Evita datos obsoletos
 *                      de eventos, butacas o entradas.
 *  - /static/...     → cache-first con revalidación en segundo plano.
 *                      Las URLs van con ?v=<timestamp> (cache-busting), así
 *                      que un cambio de archivo genera una URL nueva.
 *  - páginas HTML    → network-first con fallback a la última versión
 *                      guardada (permite abrir la app sin conexión).
 */

const VERSION = 'v1';
const STATIC_CACHE = `entradas-static-${VERSION}`;
const PAGES_CACHE = `entradas-pages-${VERSION}`;

const PRECACHE = [
    '/static/favicon.svg',
    '/static/icons/icon-180.png',
    '/static/icons/icon-192.png',
    '/static/icons/icon-512.png',
    '/static/icons/icon-maskable-512.png',
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(STATIC_CACHE)
            .then((cache) => cache.addAll(PRECACHE))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys()
            .then((keys) => Promise.all(
                keys
                    .filter((k) => k !== STATIC_CACHE && k !== PAGES_CACHE)
                    .map((k) => caches.delete(k))
            ))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    const { request } = event;
    if (request.method !== 'GET') return;

    const url = new URL(request.url);
    if (url.origin !== self.location.origin) return;

    // 1) API: siempre red, nunca caché.
    if (url.pathname.startsWith('/api/')) return;

    // 2) Assets estáticos: cache-first + revalidación en segundo plano.
    if (url.pathname.startsWith('/static/')) {
        event.respondWith(
            caches.match(request).then((cached) => {
                const network = fetch(request)
                    .then((response) => {
                        if (response.ok) {
                            const copy = response.clone();
                            caches.open(STATIC_CACHE).then((c) => c.put(request, copy));
                        }
                        return response;
                    })
                    .catch(() => cached);
                return cached || network;
            })
        );
        return;
    }

    // 3) Navegación (páginas HTML): network-first con fallback offline.
    if (request.mode === 'navigate') {
        event.respondWith(
            fetch(request)
                .then((response) => {
                    const copy = response.clone();
                    caches.open(PAGES_CACHE).then((c) => c.put(request, copy));
                    return response;
                })
                .catch(() =>
                    caches.match(request).then((cached) => cached || caches.match('/'))
                )
        );
    }
});