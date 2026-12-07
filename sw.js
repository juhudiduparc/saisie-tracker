// Changer V à chaque publication (et APP_V dans index.html, même valeur) pour que les téléphones récupèrent la nouvelle version.
const V='tracker-offline-v16';
// Fichiers de l'application : retéléchargés à chaque version (légers).
const APP=['./','index.html','config.json','ou.json','dhis2-logic.json','manifest.webmanifest','google-config.json','icon.svg','icon-192.png','icon-512.png'];
// Bibliothèques : ne changent pas d'une version à l'autre, recopiées depuis l'ancien cache si présentes.
const LIBS=['lib/xlsx.full.min.js','lib/exceljs.min.js','lib/tesseract.min.js','lib/worker.min.js','lib/core/tesseract-core-simd-lstm.wasm.js','lib/core/tesseract-core-lstm.wasm.js','lib/lang/fra-traineddata-gz.b64.txt','lib/chars-model.json','lib/lexique-watsa.json','lib/modeles-cousp.json'];
async function fromOld(url){for(const k of await caches.keys()){if(k===V)continue;const r=await (await caches.open(k)).match(url);if(r)return r}return null}
self.addEventListener('install',e=>{e.waitUntil((async()=>{const c=await caches.open(V);
  await c.addAll(APP); // indispensable : échec = on garde l'ancienne version
  for(const f of LIBS){try{const old=await fromOld(new URL(f,self.registration.scope).href);if(old){await c.put(f,old);continue}await c.add(f)}catch(err){/* sera récupéré à la première utilisation */}}
  await self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  // Google (connexion, Drive, Sheets) : jamais mis en cache ni intercepté.
  if(u.origin!==location.origin)return;
  // Réglage Google : réseau d'abord pour prendre en compte un identifiant ajouté après l'installation.
  if(u.pathname.endsWith('/google-config.json')){e.respondWith(fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res}).catch(()=>caches.match(r,{ignoreSearch:true})));return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok&&new URL(r.url).origin===location.origin){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res}).catch(()=>caches.match('index.html'))))});
self.addEventListener('message',e=>{if(e.data&&e.data.type==='version'&&e.ports&&e.ports[0])e.ports[0].postMessage(V)});
