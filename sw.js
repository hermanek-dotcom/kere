/* Service worker — díky němu jde aplikaci přidat na plochu telefonu
   a běží i bez signálu. Co jste si jednou prohlédli, zůstane v telefonu.

   Verzi zvyšte při každé změně index.html, jinak si prohlížeče nechají starou. */
const VERZE  = 'dendro-v2';
const SKRIN  = VERZE + '-skrin';   // samotná aplikace
const OBSAH  = VERZE + '-obsah';   // data okruhů a fotografie

const ZAKLAD = [
  './',
  './index.html',
  './okruhy.json',
  './manifest.json',
  './ikony/icon-192.png',
  './ikony/icon-512.png',
  './ikony/maskable-512.png',
  './ikony/apple-touch-icon.png',
  './ikony/favicon-32.png'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(SKRIN)
      .then(c => c.addAll(ZAKLAD))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(jmena => Promise.all(
        jmena.filter(j => j.indexOf(VERZE) !== 0).map(j => caches.delete(j))
      ))
      .then(() => self.clients.claim())
  );
});

/* data.json a okruhy.json: nejdřív síť, ať je seznam vždy aktuální;
   bez signálu se sáhne do zásoby */
function zeSite(req, skrin) {
  return fetch(req)
    .then(r => {
      if (r && r.ok) {
        const kopie = r.clone();
        caches.open(skrin).then(c => c.put(req, kopie));
      }
      return r;
    })
    .catch(() => caches.match(req).then(r => r || Promise.reject('offline')));
}

/* fotografie: nejdřív zásoba, ať je to svižné; na pozadí se obnoví */
function zeZasoby(req, skrin) {
  return caches.match(req).then(ulozene => {
    const stahuj = fetch(req)
      .then(r => {
        if (r && r.ok) {
          const kopie = r.clone();
          caches.open(skrin).then(c => c.put(req, kopie));
        }
        return r;
      })
      .catch(() => ulozene);
    return ulozene || stahuj;
  });
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // otevření stránky (i s ?okruh=…) — offline vrátíme uloženou aplikaci.
  // Povedené stažení rovnou obnoví uloženou kopii, takže offline verze
  // nezestárne, ani když se zapomene zvýšit VERZE.
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req)
        .then(r => {
          if (r && r.ok) {
            const kopie = r.clone();
            caches.open(SKRIN).then(c => c.put('./index.html', kopie));
          }
          return r;
        })
        .catch(() => caches.match('./index.html', { ignoreSearch: true }))
    );
    return;
  }

  if (/\.json($|\?)/.test(url.pathname)) {
    e.respondWith(zeSite(req, OBSAH));
    return;
  }

  if (/\.(jpg|jpeg|png|webp)$/i.test(url.pathname)) {
    e.respondWith(zeZasoby(req, OBSAH));
    return;
  }

  e.respondWith(zeZasoby(req, SKRIN));
});
