const CACHE='tracker-v2';
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['./','index.html','manifest.webmanifest','icon.svg'])));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(clients.claim());});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(u.pathname.endsWith('data/latest.json'))return;e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));});
