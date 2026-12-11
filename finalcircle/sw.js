// オフラインでも起動できるようにゲーム本体・モデル・テクスチャ・three.js をキャッシュする
const CACHE='finalcircle-v10';
const FILES=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png',
 'models/Soldier.json','models/Soldier_lo.json','models/anims_sol.json',
 'models/gun_ar.json','models/gun_dmr.json','models/gun_sg.json','models/gun_smg.json','models/gun_sr.json',
 'tex/asphalt.jpg','tex/bark.jpg','tex/brick.jpg','tex/camo.jpg','tex/concrete.jpg','tex/corr.jpg','tex/corr_n.jpg','tex/crate.jpg','tex/dirt.jpg','tex/dirt_n.jpg','tex/grass.jpg','tex/grass_n.jpg','tex/leaves.png','tex/macro.jpg','tex/metal.jpg','tex/paving.jpg','tex/pine.png','tex/plaster.jpg','tex/rock.jpg','tex/rock_n.jpg','tex/roofm.jpg','tex/sand.jpg','tex/sandbag.jpg','tex/shingle.jpg','tex/soil.jpg','tex/stone.jpg','tex/water_n.jpg','tex/wood.jpg',
 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/utils/SkeletonUtils.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/RGBELoader.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/objects/Sky.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/CopyShader.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/LuminosityHighPassShader.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/EffectComposer.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/RenderPass.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/ShaderPass.js',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/UnrealBloomPass.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
// まずネット、だめならキャッシュ（更新がすぐ反映されるように）
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
 e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put(e.request,cp));return r;}).catch(()=>caches.match(e.request)));});
