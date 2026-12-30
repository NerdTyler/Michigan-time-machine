// Michigan Time Machine service worker: cache the app shell for
// installable/offline launch; map data stays network-first so era
// epochs, Port Huron sync and updates are never stale-faked.
const CACHE='mitm-shell-v1';
const SHELL=['./','index.html','parity.js','museum.js','manifest.webmanifest',
 'icon-192.png','icon-512.png','vendor/three.module.js','contributing.md'];
self.addEventListener('install',e=>{e.waitUntil(
 caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(
 caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k))))
 .then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(e.request.method!=='GET')return;
 if(u.pathname.includes('/data/')||u.pathname.endsWith('version.json')){
  e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));return}
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(hit=>
  hit||fetch(e.request).then(r=>{const copy=r.clone();
   caches.open(CACHE).then(c=>c.put(e.request,copy));return r})))});
