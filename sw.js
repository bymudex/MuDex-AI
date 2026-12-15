const C='mudex-v23',STATIC=['./','manifest.webmanifest','icon-192.png','icon-512.png','icon-maskable-192.png','icon-maskable-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(STATIC.map(u=>c.add(new Request(u,{cache:'reload'})).catch(()=>{})))))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const put=(r,res)=>{if(res&&res.ok&&res.status===200&&res.type==='basic'){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp)).catch(()=>{})}return res};
self.addEventListener('fetch',e=>{const r=e.request;
if(r.method!=='GET'||r.headers.has('range'))return;
const u=new URL(r.url);
if(u.origin!==location.origin){
/* مكتبات فك الضغط وPDF ثقيلة: كاش أولًا فلا تُحمَّل كل مرة (وتعمل بدون نت بعد أول استخدام) */
if(/(cdn\.jsdelivr\.net\/npm\/(7z-wasm|jszip)|unpkg\.com\/7z-wasm|cdnjs\.cloudflare\.com\/ajax\/libs\/(jszip|pdf\.js))/.test(r.url)){e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp)).catch(()=>{})}return res})))}
return}
/* نماذج الذكاء الاصطناعي الكبيرة: من الكاش أولًا فلا تُحمَّل كل مرة */
if(/\.onnx$/i.test(u.pathname)){e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>put(r,res))));return}
e.respondWith(fetch(r,{cache:'no-store'}).then(res=>put(r,res)).catch(()=>caches.match(r).then(m=>m||(r.mode==='navigate'?caches.match('./'):undefined)||Response.error())))});
