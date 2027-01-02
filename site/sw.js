const cacheName='planazo-BUILD_ID'
self.oninstall=e=>e.waitUntil(caches.open(cacheName).then(cache=>cache.addAll(['./','index.html','switch.js','app.js','style.css','madrid.svg','icons.svg','logo.svg','astravon.svg','data.json','fonts/dm-sans-latin-wght-normal.woff2','fonts/nunito-latin-wght-normal.woff2'].map(path=>new Request(path,{cache:'reload'})))))
self.onmessage=e=>{if(e.data==='install')self.skipWaiting()}
self.onactivate=e=>e.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith('planazo-')&&key!==cacheName)await caches.delete(key)
 await self.clients.claim()
})())
self.onfetch=e=>{
 if(e.request.url.startsWith(self.registration.scope+"canallita/"))return
 if(!e.request.url.startsWith(self.registration.scope)||e.request.method!=='GET')return
 e.respondWith((async()=>{
 const cache=await caches.open(cacheName), hit=await cache.match(e.request)
 if(hit&&!e.request.url.endsWith('/data.json'))return hit
 try{
 const response=await fetch(e.request)
 if(response.ok){await cache.put(e.request,response.clone());return response}
 return hit||response
 }catch(err){if(hit)return hit;throw err}
 })())
}
