/* Garde la page d'accueil sur le téléphone pour l'ouvrir sans réseau.
   Avec du réseau, la version en ligne est toujours prise en premier. */
const CACHE = 'accueil-v2';
const FICHIERS = ['./', 'index.html', 'config.js', 'icone-enqueteur.svg', 'icone-enqueteur-180.png', 'manifest-enqueteur.webmanifest', 'icone-enqueteur-192.png', 'icone-enqueteur-512.png'];
const RACINE = new URL('./', self.location).pathname;
const ACCUEIL = FICHIERS.map(f => new URL(f, self.location).pathname);

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  // Seuls les fichiers de la page d'accueil sont concernés.
  if (e.request.method !== 'GET' || u.origin !== self.location.origin || !ACCUEIL.includes(u.pathname)) return;
  e.respondWith(
    fetch(e.request).then(r => {
      if (r.ok) { const copie = r.clone(); caches.open(CACHE).then(c => c.put(u.pathname, copie)); }
      return r;
    }).catch(() => caches.match(u.pathname).then(r => r || caches.match(RACINE + 'index.html')))
  );
});
