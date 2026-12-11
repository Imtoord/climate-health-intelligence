import {OFFLINE_CACHE,OFFLINE_PREFIX,PUBLIC_ASSETS,publicAsset} from './pwa-assets.js';
self.addEventListener('install',event=>{
 event.waitUntil((async()=>{
  const cache=await caches.open(OFFLINE_CACHE);
  await cache.addAll(PUBLIC_ASSETS.map(path=>new Request(path,{cache:'reload',credentials:'omit',redirect:'error'})));
 })());
});
self.addEventListener('activate',event=>{
 event.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith(OFFLINE_PREFIX)&&key!==OFFLINE_CACHE)await caches.delete(key);
  await self.clients.claim();
 })());
});
self.addEventListener('fetch',event=>{
 const request=event.request;
 if(!publicAsset(request.url,request.method,self.location.origin))return;
 if(request.headers.has('Authorization')||request.headers.has('Range'))return;
 event.respondWith((async()=>{
  // No runtime writes or caching of requests, responses, data or user identity.
  const cached=await caches.match(request,{cacheName:OFFLINE_CACHE});
  return cached||fetch(request,{cache:'no-store'});
 })());
});
