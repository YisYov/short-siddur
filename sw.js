// מטמון תחילה (cache-first). כל שינוי בקבצים: להעלות את מספר הגרסה ב-CACHE.
const CACHE='short-siddur-v15';
const FILES=['./','index.html','manifest.webmanifest','havinenu/','havinenu/index.html','havinenu/iyun/','havinenu/iyun/index.html',
 'assets/panels.js','assets/GuttmanKeren.ttf','assets/frl400.woff','assets/frl500.woff',
 'assets/icon-192.png','assets/icon-512.png','assets/maskable-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==CACHE).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>{
  const net=fetch(e.request.url,{cache:'no-cache'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(CACHE).then(c=>c.put(e.request,cp))}return res}).catch(()=>r);
  return r||net;
 }));
});
