const $=q=>document.querySelector(q), modal=$('dialog')
const paths={
 all:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 fork:'M3 3v6q0 3 3 3t3-3V3M6 3v18M20 21V3Q14 5 14 14h6',
 beer:'M4 8v11q0 2 2 2h9q2 0 2-2V8M17 10h3q2 0 2 2v3q0 2-2 2h-3M8 11v6M13 11v6M4 8C0 7 2 1 6 3Q10-1 13 3C18 1 21 7 17 8Z',
 martini:'M3 4h18l-9 10zM12 14v7M7 21h10M7 8h10',
 music:'M9 18V5l12-3v13M9 18a3 3 0 1 1-3-3h3M21 15a3 3 0 1 1-3-3h3',
 search:'M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0M16 16l6 6',
 spark:'M10 1Q11 11 20 12Q11 13 10 23Q9 13 0 12Q9 11 10 1M20 0L21 4L25 5L21 6L20 10L19 6L15 5L19 4Z'
}
const icon=k=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+(paths[k]?'<path d="'+paths[k]+'"/>':'<use href="icons.svg#'+k+'"/>')+'</svg>'
const cats=['Todo','Restaurantes','Bares','Copas','Discotecas','Eventos'],symbols=['all','fork','beer','martini','music','calendar-days']
const tabs=['Explorar','Guardados','Historial'], memory=k=>JSON.parse(localStorage.getItem('can-'+k)||'null'), save=(k,v)=>localStorage.setItem('can-'+k,JSON.stringify(v))
let city=memory('city')||'M',age=memory('age')||'0',likes=memory('likes')||[],past=memory('past')||[],data=[],tab=0,cat=0,slide=0,feature=[],installPrompt
const picker=(id,ic,val,cb)=>{
 const el=$(id),s=el.querySelector('select')
 s.value=val
 el.insertAdjacentHTML('beforeend',icon(ic)+'<span></span>'+icon('chevron-down'))
 const label=()=>el.querySelector('span').textContent=s.selectedOptions[0].text
 label();s.onchange=()=>{label();cb(s.value)}
}
const localNow=()=>new Date().toLocaleString('sv-SE',{timeZone:'Europe/Madrid'}).replace(' ','T').slice(0,16)
const date=p=>p.date?new Date(p.date).toLocaleDateString('es',{day:'numeric',month:'short'})+' · '+p.date.slice(-5):''
const simple=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
function reset(){slide=cat=0;$('#cats').scrollLeft=0;$('#finder').hidden=true;$('input').value='';render();window.scrollTo(0,0)}
function go(n){tab=n;reset()}
picker('#location','map-pin',city,v=>{city=v;save('city',v);reset()})
picker('#age','users-round',age,v=>{age=v;save('age',v);slide=0;render()})
$('#brand').onclick=()=>go(0)
$('#search').innerHTML=icon('search')
$('#search').onclick=()=>{$('#finder').hidden=false;$('input').focus()}
$('#clear').onclick=()=>{$('#finder').hidden=true;$('input').value='';render()}
$('input').oninput=render
function heart(p){
 const on=likes.includes(p.id)
 return '<button class="round '+(on?'saved':'')+'" aria-pressed="'+on+'" aria-label="'+(on?'Quitar de guardados':'Guardar')+' '+p.name+'" onclick="toggle('+p.n+')">'+icon('heart')+'</button>'
}
function toggle(n){
 const id=data[n].id
 likes=likes.includes(id)?likes.filter(x=>x!==id):[id,...likes]
 save('likes',likes);render()
 if(modal.open)detail(n)
}
function hero(){
 const p=feature[slide],h=$('#hero')
 h.hidden=tab!==0||!p||cat!==0||!!$('input').value
 if(h.hidden)return
 h.innerHTML=`<img src="img/${p.pic}.webp" alt=""><div><div class="label">${icon('spark')} Selección Canallita</div><h1>${p.name}</h1>
 <p>${icon('map-pin')}${p.zone} &nbsp;·&nbsp; ${p.tag}</p>
 <div class="heroActions"><button class="cta" onclick="detail(${p.n})">Ver plan ${icon('arrow-up-right')}</button>${heart(p)}</div></div>
 <div class="controls"><span>0${slide+1} / 0${feature.length}</span><button aria-label="Anterior" class="round" onclick="step(-1)">${icon('chevron-left')}</button><button class="round" aria-label="Siguiente" onclick="step(1)">${icon('chevron-right')}</button></div>`
}
function step(n){slide=(slide+n+feature.length)%feature.length;render()}
function render(){
 $('#studio').hidden=tab!==0
 $('nav').innerHTML=tabs.map((t,i)=>`<button onclick="go(${i})" class="${i===tab?'active':''}">${icon(['compass','heart','history'][i])}${t}</button>`).join('')
 $('#cats').innerHTML=cats.map((c,i)=>`<button aria-pressed="${i===cat}" class="${i===cat?'active':''}" onclick="cat=${i};render()">${icon(symbols[i])}${c}</button>`).join('')
 const list=tab===1?likes:past
 let rows=data.filter(p=>p.city===city&&(!tab||list.includes(p.id))&&(!p.date||p.date>=localNow()||tab===2))
 if(tab)rows.sort((a,b)=>list.indexOf(a.id)-list.indexOf(b.id))
 else if(age!=='0')rows.sort((a,b)=>Number(b.ages.includes(age))-Number(a.ages.includes(age)))
 feature=rows.filter(p=>!p.date).slice(0,3)
 hero()
 $('#age').style.display=tab?'none':''
 if(!$('#hero').hidden)rows.push(...rows.splice(rows.indexOf(feature[slide]),1))
 const query=simple($('input').value.trim())
 rows=rows.filter(p=>(cat===0||cat===p.c)&&simple([p.name,p.zone,p.tag,p.desc].join(' ')).includes(query))
 if(cat===5&&!tab)rows.sort((a,b)=>a.date.localeCompare(b.date))
 const place=$('#location span').textContent
 $('#count').title=age==='0'?'':'La edad orienta el orden de los planes'
 $('h2').textContent=tab?tabs[tab]+' en '+place:query?'Resultados':cat?cats[cat]+' en '+place:age==='0'?'Lo mejor de '+place:'Para ti en '+place
 $('#count').textContent=rows.length+' plan'+(rows.length===1?'':'es')
 $('#cards').innerHTML=rows.map(p=>`<article><button onclick="detail(${p.n})"><figure><img src="img/${p.pic}.webp" alt=""><span>${icon(symbols[p.c])}${['','Restaurante','Bar','Copas','Discoteca','Evento'][p.c]}</span></figure><h3>${p.name}</h3>
 <p>${icon(p.date?'calendar-days':'map-pin')}${p.date?date(p):p.zone} · ${p.date?p.zone:p.tag}</p></button>${heart(p)}</article>`).join('')||'<div class="empty"><p>'+(query||cat?'No hay coincidencias con estos filtros.':tab===1?'Guarda tus favoritos con el corazón.':tab===2?'Abre un plan para verlo aquí.':'No hay planes disponibles.')+'</p><button class="pill active" onclick="go(0)">Explorar todos</button></div>'
}
function show(html){
 modal.innerHTML='<button aria-label="Cerrar" class="round close" onclick="modal.close()">'+icon('x')+'</button>'+html
 if(!modal.open)modal.showModal()
 modal.scrollTop=0
}
modal.onclick=e=>{if(e.target===modal&&e.clientX<modal.getBoundingClientRect().left)modal.close()}
function credit(p){
 if(p.source==='madrid-open')return 'Ayuntamiento de Madrid · <a target="_blank" rel="noopener" href="https://datos.madrid.es/dataset/206974-0-agenda-eventos-culturales-100/information">Agenda municipal</a> · <a href="https://creativecommons.org/licenses/by/4.0/deed.es" target="_blank" rel="noopener">CC BY 4.0</a>. Selección y adaptación de Canallita.'+(p.updated?' Actualización de origen '+p.updated+'.':'')+' Consulta '+p.reviewed+'.'
 if(!p.reviewed)return 'Consulta la fuente para confirmar la información.'
 return 'Selección de Canallita · '+(p.link.includes('instagram.com')?'Perfil del local':'Fuente directa')+' · '+p.reviewed.split('-').reverse().join('/')
}
function detail(n){
 const p=data[n],where=$('#location span').textContent
 past=[p.id,...past.filter(id=>p.id!==id)].slice(0,80);save('past',past)
 const map='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent((p.date?p.zone:p.name)+' '+where)
 const msg='¿Nos apuntamos? '+p.name+' · '+p.zone+', '+where+' '+date(p)+'\n'+p.link+'\nMás planes en '+new URL('./',location.href)
 show(`<img src="img/${p.pic}.webp" alt=""><div class="box"><h2>${p.name}</h2><small>${p.zone} · ${where} · ${p.tag}</small>${p.date?'<strong>'+date(p)+' · '+p.date.slice(0,4)+'</strong>':''}<p>${p.desc}</p>
 <small>${credit(p)}<br>Foto ilustrativa. Consulta disponibilidad${p.c===4?' y condiciones de acceso':''} en origen.</small>
 <a class="cta" target="_blank" rel="noopener" href="${p.link}">Ver ${p.date?'evento':p.link.includes('instagram.com')?'perfil en Instagram':'web del local'} ${icon('arrow-up-right')}</a>
 <div class="between"><a target="_blank" rel="noopener" href="${map}">${icon('map-pin')} Mapa</a><a target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(msg)}">${icon('share-2')} WhatsApp</a>${heart(p)}</div></div>`)
}
$('#info').onclick=()=>{
 show(`<div class="box"><h2>Cómo elegimos</h2><p>Buscamos lugares con una propuesta reconocible, desde una barra de pintxos hasta una sala de baile. Revisamos la ubicación y la oferta del local antes de recomendarlo. Las fichas enlazan con el establecimiento o el organizador.</p><p>La edad cambia el orden según nuestra sugerencia de ambiente. Puedes ver todos los planes. Cada sala fija sus condiciones de acceso.</p><p>Wikidata aporta sugerencias para revisión editorial. Solo la agenda abierta del Ayuntamiento de Madrid puede añadir eventos de forma automática. Los eventos se ocultan al comenzar. Confirma los datos antes de salir.</p><small>Sin posiciones de pago. <a href="https://www.wikidata.org/wiki/Wikidata:Licensing" target="_blank" rel="noopener">Wikidata · CC0</a>. Fotos ilustrativas de <a href="fotos.txt">Unsplash</a>. Las preferencias se guardan en este dispositivo.</small></div>`)
 showStudio(modal.querySelector('.box'))
}
const embedded=window.parent!==window
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone
const installURL=new URL('./',location.href).href
let installedHere=standalone&&!embedded
function hideInstall(){
 installedHere=true
 installPrompt=null
 document.querySelectorAll('#install,.apps button').forEach(button=>button.remove())
}
function installHelp(title='Instalar Canallita',note=''){
 const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1)
 const steps=ios?'En Safari, pulsa <b>Compartir</b> y elige <b>Añadir a pantalla de inicio</b>.':'En Chrome, abre el menú <b>⋮</b> y elige <b>Añadir a pantalla de inicio</b>. Si aparece <b>Instalar aplicación</b>, selecciónalo y confirma.'
 show(`<div class="box" id="installHelp"><h2>${title}</h2>
 ${note?'<p role="status">'+note+'</p>':''}
 ${embedded?'<p>Para tener un icono independiente, abre primero Canallita en el navegador.</p><a class="cta" target="_blank" rel="noopener" href="'+installURL+'">Abrir en el navegador '+icon('arrow-up-right')+'</a>':''}
 <p>${steps}</p>
 <small>Si no ves esa opción, copia el enlace y ábrelo en una pestaña normal del navegador.</small>
 <button class="pill" id="copyInstall">Copiar enlace</button></div>`)
 $('#copyInstall').onclick=async e=>{
   const button=e.currentTarget
   try{await navigator.clipboard.writeText(installURL);button.textContent='Enlace copiado'}
   catch{
     const input=document.createElement('input')
     input.readOnly=true
     input.value=installURL
     input.setAttribute('aria-label','Enlace de Canallita')
     button.replaceWith(input)
     input.select()
   }
 }
}
async function requestInstallation(){
 if(installedHere)return
 const event=installPrompt
 if(embedded||!event)return installHelp()
 installPrompt=null
 // Mantener una vía manual visible incluso si Chrome no resuelve la solicitud.
 installHelp('Instalar Canallita','Si Chrome muestra una solicitud, pulsa Instalar. Si no aparece, sigue estos pasos.')
 const panel=$('#installHelp')
 try{
   const result=await event.prompt()
   const choice=result?.outcome?result:await event.userChoice
   if(!modal.open||$('#installHelp')!==panel)return
   if(choice?.outcome==='accepted'){
     panel.innerHTML='<h2>Solicitud aceptada</h2><p role="status">Chrome está preparando la instalación de Canallita.</p>'
   }else installHelp('Instalación pendiente','Puedes instalar Canallita más adelante desde el menú del navegador.')
 }catch{
   if(modal.open&&$('#installHelp')===panel)installHelp('Instalar Canallita','El navegador no ha podido abrir la instalación automática.')
 }
}
if(installedHere)hideInstall()
else{
 document.querySelectorAll('#install,.apps button').forEach(button=>button.onclick=requestInstallation)
 window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e})
 window.addEventListener('appinstalled',()=>{
   hideInstall()
   if(modal.open&&$('#installHelp'))$('#installHelp').innerHTML='<h2>Canallita instalada</h2><p>Ya puedes abrirla desde el menú de aplicaciones.</p>'
 })
}
if('serviceWorker' in navigator)navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{
 let controlled=navigator.serviceWorker.controller?.scriptURL===new URL('sw.js',location.href).href
 const prompt=()=>{if(!r.waiting||!r.active)return;$('#update').hidden=false;$('#update button').onclick=()=>r.waiting.postMessage('install')}
 prompt()
 r.onupdatefound=()=>{const worker=r.installing;worker.onstatechange=()=>{if(worker.state==='installed'&&r.active)prompt()}}
 navigator.serviceWorker.oncontrollerchange=()=>{if(controlled)location.reload();controlled=true}
 const checkUpdate=()=>r.update().catch(()=>{})
 setInterval(checkUpdate,300000)
 window.addEventListener('focus',checkUpdate)
}).catch(console.warn)
async function load(){
 try{const rows=await(await fetch('planes.json',{cache:'no-store'})).json()
 data=rows.map((p,n)=>({...p,n,id:p.city+p.name+(p.date||'')}));render()}
 catch{if(!data.length)$('#cards').innerHTML='<button onclick="load()">Reintentar carga</button>'}
}
load()
setInterval(()=>{if(!modal.open)load()},900000)
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!modal.open)load()})
