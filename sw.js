/* Offline support. build.py fills in FILES (path: content hash) and writes sw.js.
   Every file is saved once and checked against its hash; an update only downloads files that changed. */
const FILES = {
 "index.html": "83ee5165c7f4",
 "manifest.webmanifest": "4781dbda1314",
 "fonts/bangers.woff2": "a858ef919a0f",
 "icon-180.png": "5c0b6839c482",
 "icon-192.png": "536baa2aa103",
 "icon-512.png": "47f17cab600e",
 "music/arena.mp3": "bb92d038f50e",
 "music/below.mp3": "44736c0dac25",
 "music/descent.mp3": "5b9bedd490cd",
 "music/empusa.mp3": "819f5ccf0e37",
 "music/gaze.mp3": "9aad72b5a71d",
 "music/giant.mp3": "35f2e0198b7e",
 "music/hour.mp3": "bd11b10d62e2",
 "music/hungers.mp3": "cd308c3beaeb",
 "music/labyrinth.mp3": "92947d0eb145",
 "music/march.mp3": "2d2cafae348a",
 "music/styx.mp3": "2ea6c0576594",
 "music/wrath.mp3": "6d9f12e005e5"
};
const CACHE = 'hook-of-tartarus';
const key = p => new URL(p + '?h=' + FILES[p], self.registration.scope).href;
const hash = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 12);

async function save(c, p) {
  if (await c.match(key(p))) return;
  const r = await fetch(key(p), { cache: 'reload' });
  if (!r.ok) throw new Error(p + ' ' + r.status);
  const body = await r.arrayBuffer();
  if (await hash(body) !== FILES[p]) throw new Error(p + ' is not the expected version yet');
  await c.put(key(p), new Response(body, { headers: { 'Content-Type': r.headers.get('Content-Type') || '' } }));
}
/* all or nothing: if one file fails, the old version stays in use and the browser tries again next time */
self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE);
  await Promise.all(Object.keys(FILES).map(p => save(c, p)));
  await self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE), keep = new Set(Object.keys(FILES).map(key));
  for (const r of await c.keys()) if (!keep.has(r.url)) await c.delete(r);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), base = new URL(self.registration.scope);
  if (e.request.method !== 'GET' || u.origin !== base.origin || !u.pathname.startsWith(base.pathname)) return;
  const p = u.pathname.slice(base.pathname.length) || 'index.html';
  if (!FILES[p]) return;
  e.respondWith((async () => (await (await caches.open(CACHE)).match(key(p))) || fetch(e.request))());
});
