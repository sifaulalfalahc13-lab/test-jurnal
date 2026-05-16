/* esefelFX v2.0 - Service Worker (Offline PWA) */

/*
  Strategies:
  - Cache First, Network Fallback
  - Self-destruct old caches on version update
*/

const APP_CACHE_VERSION = 'esefelfx-pwa-v2';
const CACHE_NAME = `esefelfx-cache-${APP_CACHE_VERSION}`;

// Files to pre-cache.
// Note: index.html must be served from same origin.
const PRECACHE_URLS = [
  './',
  './index.html',
  './mobile-only.css',
  // External libs are included for speed (cache via Cache API fetch).
  'https://cdn.tailwindcss.com',
  'https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js',
  'https://unpkg.com/lucide@latest'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE_NAME);
      await cache.addAll(PRECACHE_URLS.map((u) => new Request(u, { mode: 'no-cors' })));
      // Activate immediately
      self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys.map((key) => {
          if (key !== CACHE_NAME) return caches.delete(key);
          return Promise.resolve();
        })
      );
      self.clients.claim();
    })()
  );
});

async function cacheFirstNetworkFallback(request) {
  const cache = await caches.open(CACHE_NAME);

  const cachedResponse = await cache.match(request, { ignoreSearch: true });
  if (cachedResponse) return cachedResponse;

  try {
    // Network fetch, then cache it.
    const response = await fetch(request);
    if (response && response.ok) {
      // Cache the successful response for future.
      await cache.put(request, response.clone());
    }
    return response;
  } catch (err) {
    // If offline and not cached, fallback to index.html for navigation requests.
    if (request.mode === 'navigate') {
      const fallback = await cache.match('./index.html');
      if (fallback) return fallback;
    }
    throw err;
  }
}

self.addEventListener('fetch', (event) => {
  const { request } = event;

  // Only handle same-origin + known external scripts.
  // Allow the app to keep working with Python Flask endpoints as usual.
  const url = new URL(request.url);

  const isSameOrigin = url.origin === self.location.origin;
  const isPrecacheExternal =
    url.origin === 'https://cdn.tailwindcss.com' ||
    url.origin === 'https://cdn.jsdelivr.net' ||
    url.origin === 'https://unpkg.com';

  if (!isSameOrigin && !isPrecacheExternal) return;

  event.respondWith(cacheFirstNetworkFallback(request));

  // Background update: cache the newest version without blocking UI.
  event.waitUntil(
    (async () => {
      try {
        const cache = await caches.open(CACHE_NAME);
        const networkResponse = await fetch(request);
        if (networkResponse && networkResponse.ok) {
          await cache.put(request, networkResponse.clone());
        }
      } catch (_) {
        // ignore background update errors
      }
    })()
  );
});

