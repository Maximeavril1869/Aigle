/* Service worker Aigle : précache + stale-while-revalidate. */
const VERSION = 'v1.0.0';
const CACHE = 'aigle-' + VERSION;
/*LISTE*/const ASSETS = ['./', 'index.html', 'style.css', 'manifest.webmanifest', 'js/app.js', 'js/atlas.js', 'js/donnees.js', 'js/icones.js', 'js/panneaux.js', 'js/regles.js', 'js/rendu.js', 'js/son.js', 'img/cite.webp', 'img/gens.webp', 'img/ombres.webp', 'icons/apple-touch-icon.png', 'icons/icon-192.png', 'icons/icon-512.png'];/*FIN*/
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS.map((u) => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('aigle-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async (c) => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const net = fetch(e.request.mode === 'navigate' ? e.request.url : e.request, { cache: 'no-cache' }).then((r) => { if (r && r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
