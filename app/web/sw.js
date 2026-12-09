'use strict';
// O manifesto versionado é produzido por construir_web.py. O runtime é preferencialmente local.
importScripts('./sw-manifest.js');
const PREFIX='taro-publico-'+encodeURIComponent(self.registration.scope)+'-';
const CACHE=PREFIX+self.TARO_CACHE_VERSION;
const assets=new Set(self.TARO_ASSETS.map(p=>new URL(p,self.registration.scope).href));
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(CACHE);await c.addAll([...assets]);await self.skipWaiting();})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith(PREFIX)&&k!==CACHE)await caches.delete(k);await self.clients.claim();})()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET')return;if(e.request.mode==='navigate'&&u.origin===location.origin&&u.pathname.startsWith(new URL(self.registration.scope).pathname)){e.respondWith(fetch(e.request).catch(()=>caches.match(new URL('index.html',self.registration.scope).href)));return;}if(u.pathname.endsWith('/release.json')||!assets.has(u.href))return;e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));});
