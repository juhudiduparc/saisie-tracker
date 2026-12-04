const V='tracker-offline-v2';
const FILES=['./','index.html','config.json','ou.json','dhis2-logic.json','manifest.webmanifest','icon.svg','icon-192.png','icon-512.png','lib/xlsx.full.min.js','lib/tesseract.min.js','lib/worker.min.js','lib/core/tesseract-core-simd-lstm.wasm.js','lib/core/tesseract-core-lstm.wasm.js','lib/lang/fra-traineddata-gz.b64.txt'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok&&new URL(r.url).origin===location.origin){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res}).catch(()=>caches.match('index.html'))))});
