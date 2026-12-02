// Service worker Pengurus Kampung. Cap binaan diganti oleh tools/build.py.
// Tiada skipWaiting automatik: versi baru menunggu sampai pemain tekan butang atau tutup dan buka semula.
const BUILD = '__PWA_BUILD__';
const CACHE = 'pk-' + BUILD;
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('pk-') && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim()));
});

self.addEventListener('message', e => { if (e.data === 'SKIP_WAITING') self.skipWaiting(); });

self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.startsWith('/admin') || u.pathname.startsWith('/readme') || u.pathname.startsWith('/api/') || u.pathname.endsWith('/version.json') || u.pathname.endsWith('/sw.js')) return; // sentiasa rangkaian
  if (r.mode === 'navigate') {
    e.respondWith(caches.open(CACHE).then(c => c.match('index.html')).then(m => m || fetch(r)));
    return;
  }
  e.respondWith(caches.open(CACHE).then(c => c.match(r, { ignoreSearch: true })).then(m => m || fetch(r)));
});
