const key='canallita-BUILD_ID'
self.oninstall=e=>e.waitUntil((async()=>{
 const c=await caches.open(key)
 const plans=await(await fetch('planes.json',{cache:'reload'})).json()
 await c.addAll([...new Set(['./','index.html','../switch.js','app.js','style.css','icons.svg','logo.svg','astravon.svg','planes.json','app.webmanifest','normal.woff2','italic.woff2','../fonts/dm-sans-latin-wght-normal.woff2',...plans.map(p=>'img/'+p.pic+'.webp')])].map(path=>new Request(path,{cache:'reload'})))
})())
self.onactivate=e=>e.waitUntil((async()=>{
 for(const id of await caches.keys())if(id.startsWith('canallita-')&&id!==key)await caches.delete(id)
 await self.clients.claim()
})())
self.onmessage=e=>{if(e.data==='install')self.skipWaiting()}
self.onfetch=e=>{
 if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return
 e.respondWith((async()=>{
 const c=await caches.open(key),hit=await c.match(e.request)
 if(hit&&!e.request.url.endsWith('/planes.json'))return hit
 try{
 const res=await fetch(e.request)
 if(res.ok)await c.put(e.request,res.clone())
 return res.ok?res:hit||res
 }catch(err){if(hit)return hit;throw err}
 })())
}
