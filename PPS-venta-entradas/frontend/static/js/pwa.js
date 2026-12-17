// Lógica PWA: registro del service worker, botón "Instalar app"
// e indicador de conexión. Todo es opcional y degradado: si el navegador
// no soporta algo, simplemente no aparece nada.

(function () {
    'use strict';

    // --- Registro del service worker (raíz /sw.js → scope "/") ---
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', function () {
            navigator.serviceWorker.register('/sw.js').catch(function () {
                /* sin SW la app sigue funcionando normal */
            });
        });
    }

    // --- Botón "Instalar app" (Chrome/Edge: beforeinstallprompt) ---
    var deferredPrompt = null;

    function setInstallButton(visible) {
        var nav = document.getElementById('installNav');
        if (nav) nav.classList.toggle('d-none', !visible);
    }

    window.addEventListener('beforeinstallprompt', function (e) {
        e.preventDefault();
        deferredPrompt = e;
        setInstallButton(true);
    });

    document.addEventListener('click', function (e) {
        var btn = e.target.closest ? e.target.closest('#installBtn') : null;
        if (!btn || !deferredPrompt) return;
        deferredPrompt.prompt();
        deferredPrompt.userChoice.then(function () {
            deferredPrompt = null;
            setInstallButton(false);
        });
    });

    window.addEventListener('appinstalled', function () {
        deferredPrompt = null;
        setInstallButton(false);
    });

    // --- Indicador offline/online ---
    function updateConnectionStatus() {
        var badge = document.getElementById('offlineBadge');
        if (badge) badge.classList.toggle('d-none', navigator.onLine);
    }
    window.addEventListener('online', updateConnectionStatus);
    window.addEventListener('offline', updateConnectionStatus);
    document.addEventListener('DOMContentLoaded', updateConnectionStatus);
})();