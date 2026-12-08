/* Lets the soundboard open without internet. The page itself is always fetched fresh when online;
   songs, pictures and PDFs are kept by the "Save offline" button in the page. */
const SHELL='sb-shell-v1',MEDIA='sb-media-v1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(SHELL).then(c=>c.addAll(['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'])).catch(()=>{}).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==SHELL&&n!==MEDIA).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
 e.respondWith(u.pathname.includes('/media/')?media(r):shell(r))});
async function shell(r){const c=await caches.open(SHELL);
 try{const n=await fetch(r);if(n.ok)c.put(r,n.clone());return n}
 catch(e){return (await c.match(r,{ignoreSearch:true}))||(r.mode==='navigate'?((await c.match('index.html'))||(await c.match('./'))):null)||Response.error()}}
/* serves saved files, including the partial (Range) requests that audio and video players make */
async function media(r){const hit=await (await caches.open(MEDIA)).match(r.url);if(!hit)return fetch(r);
 const rg=r.headers.get('range');if(!rg)return hit;
 const buf=await hit.arrayBuffer(),len=buf.byteLength,m=/bytes=(\d*)-(\d*)/.exec(rg)||[];
 const s=m[1]?+m[1]:0,e=m[2]?Math.min(+m[2],len-1):len-1;
 if(s>=len)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+len}});
 return new Response(buf.slice(s,e+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'application/octet-stream','Content-Range':`bytes ${s}-${e}/${len}`,'Content-Length':String(e-s+1)}})}
