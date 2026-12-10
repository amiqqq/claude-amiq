// オフラインでも起動できるようにゲーム本体・モデル・three.js をキャッシュする
const CACHE='stormline-v11';
const FILES=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png',
 'models/Soldier.json','models/Soldier_lo.json','models/anims_sol.json',
 'models/gun_ar.json','models/gun_dmr.json','models/gun_sg.json','models/gun_smg.json','models/gun_sr.json',
 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/utils/SkeletonUtils.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
// まずネット、だめならキャッシュ（更新がすぐ反映されるように）
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
 e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put(e.request,cp));return r;}).catch(()=>caches.match(e.request)));});
