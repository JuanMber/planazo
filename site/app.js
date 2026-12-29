const $=q=>document.querySelector(q), modal=$('dialog')
const icon=n=>`<svg aria-hidden="true"><use href="icons.svg#${n}"/></svg>`
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const read=(k,d)=>JSON.parse(localStorage.getItem('planazo-'+k))??d
const write=(k,v)=>localStorage.setItem('planazo-'+k,JSON.stringify(v))
const nav=['Explorar','Guardados','Historial'], windows=['Hoy','Este finde','Próxima semana','Puentes y vacaciones']
const cats=['Aire libre y naturaleza','Cine y espectáculos','Museos y talleres','Animales','Deporte','Gratis']
const icons=['trees','drama','palette','paw-print','bike','ticket']
const localNow=()=>new Date().toLocaleString('sv-SE',{timeZone:'Europe/Madrid'})
const today=localNow().slice(0,10), date=d=>new Date(d+'T12:00Z'), iso=d=>d.toISOString().slice(0,10)
const shift=(day,n)=>iso(new Date(+date(day)+86400000*n))
const fmt=(d,options)=>date(d).toLocaleDateString('es',{...options,timeZone:'UTC'})
const week=(date(today).getUTCDay()+6)%7
const sat=shift(today,5-week+(week===6&&localNow().slice(11,13)>=19?7:0))
let ranges=[[today,today],[sat,shift(sat,1)],[shift(today,7-week),shift(today,13-week)],[today,shift(today,14)]]
let ages=read('ages',[7]),saved=read('saved',{}),visited=read('visited',{}),filters={},tab=0,win=1,expanded=-1,db,all=[],visible=[]
const cities={
 madrid:{name:'Madrid',center:'Sol',lat:40.417,lon:-3.704},
 valencia:{name:'Valencia',center:'la plaza del Ayuntamiento',lat:39.470,lon:-0.377},
 donostia:{name:'San Sebastián',center:'el Ayuntamiento',lat:43.3213,lon:-1.985}
}
let city=read('city','madrid')
if(!Object.hasOwn(cities,city)) city='madrid'
const madridGuides=$('.guides').innerHTML
const tourismVLC='https://www.visitvalencia.com/sites/default/files/media/downloadable-file/files/guia-peque%C3%B1os-turistas-es.pdf'
const tourismSS='https://sansebastianturismoa.eus/'
const localGuides={
 valencia:[
  ['La Filmoteca · Menuda Filmo','https://ivc.gva.es/es/audiovisuales/ciclo-2091/menuda-filmo-nadal'],
  ['Ayuntamiento · Agenda de la ciudad','https://www.valencia.es/cas/agenda-de-la-ciudad'],
  ['L’ETNO','https://letno.dival.es/es'],
  ['Visit València · Guía familiar',tourismVLC],
  ['Escalante Centre Teatral','https://escalantecentreteatral.dival.es/programacion/temporada-actual'],
  ['CaixaForum València','https://caixaforum.org/es/valencia'],
  ['IVC · Datos abiertos','https://dadesobertes.gva.es/es/dataset/cul-agc-ivc'],
  ['IVAM · Actividades','https://ivam.es/es/actividades/']
 ],
 donostia:[
  ['Gabonak Zuretzat · Actividades infantiles','https://www.donostia.eus/es/gobierno-administracion/estructura-municipal/areas-organismos-municipales/servicio-promocion-social-educacion/area-juventud/programas/gabonak-zuretzat-haurrak'],
  ['Donostia Kultura · Teatro infantil','https://www.donostiakultura.eus/es/infantil/teatro-infantil'],
  ['San Sebastián Turismo',tourismSS],
  ['Fundación Cristina Enea','https://www.cristinaenea.eus/es/agenda'],
  ['Kutxa Fundazioa','https://kutxafundazioa.eus/es/agenda'],
  ['Kulturklik · Agenda cultural','https://opendata.euskadi.eus/catalogo/-/kulturklik-agenda-cultural/']
 ]
}
function showCity(){
 const name=cities[city].name
 document.title='Planazo · '+name+' en familia'
 document.body.dataset.city=city
 const guides=$('.guides')
 if(city==='madrid') guides.innerHTML=madridGuides
 else guides.innerHTML=`<summary>Más guías de ${name}</summary>`+
   localGuides[city].map(([label,url])=>`<a href="${url}" target="_blank" rel="noopener">${label} ↗</a>`).join('')
}
function localPlans(start,end){
 const plans=[]
 function add(id,title,venue,img,lat,lon,desc,link,cat=0){
  if(id==='fossils' || id==='olla'){
   let open=start
   const closed=id==='olla'?['01-01','01-06','12-24','12-25','12-31']:['01-01','01-06','05-01','12-25']
   while(open<=end && (closed.includes(open.slice(5)) || (id==='fossils' && date(open).getUTCDay()===1))) open=shift(open,1)
   if(open>end) return
  }
  const free=cat===0||cat===4
  const sourceName=link.includes('www.valencia.es/')?'Ayuntamiento de València':
   link.includes('donostia.eus/')?'Ayuntamiento de San Sebastián':
   link.includes('santelmomuseoa')?'Museo San Telmo':
   free?(city==='valencia'?'Visit València':'San Sebastián Turismo'):title
  plans.push({id:city+'-'+id,city,title,venue,img,lat,lon,desc,link,sourceName,cat:cats[cat],
   day:start,end,lo:0,hi:17,reviewed:'29 dic 2026',outside:free||['bioparc','igeldo','olla'].includes(id),
   price:free?0:null,flex:free,checkHours:!free,walk:free})
 }
 if(city==='valencia'){
  add('fallas','Los ninots del Museo Fallero','Plaza de Monteolivete','craft',39.458,-0.356,'Buscad las figuras que se salvaron del fuego y elegid vuestra favorita.','https://cultural.valencia.es/es/museu/museo-fallero/',2)
  add('fossils','Fósiles y esqueletos','Museo de Ciencias Naturales','science',39.481,-0.369,'Buscad el esqueleto del megaterio en los Jardines de Viveros. Cierra los lunes y algunos festivos.','https://www.valencia.es/cas/infociudad/-/asset_publisher/DFHqZCbLF0Iv/content/infociudad-museo-de-ciencias-naturales',2)
  add('ciencia','Experimenta en el Museu de les Ciències','Ciutat de les Arts i les Ciències','science',39.456,-0.353,'Exposiciones interactivas para experimentar en familia. Consultad qué talleres requieren entrada adicional.','https://cac.es/visita-con-ninos/',2)
  add('olla','Observación de aves en el Racó de l’Olla','Parque Natural de la Albufera','bird',39.333,-0.314,'Centro de interpretación y observatorios. De 9 a 14 h con cierres festivos.','https://www.valencia.es/es/-/infociudad-centro-de-interpretaci%C3%B3n-rac%C3%B3-de-l-olla-parque-natural-de-la-albufera',3)
  add('gulliver','Parque Gulliver','Jardín del Turia','play',39.462,-0.36,'Explorad los toboganes del gigante. Consultad el horario y los posibles cierres por lluvia.',tourismVLC)
  add('cabecera','El lago de Cabecera','Parque de Cabecera','park',39.478,-0.408,'Un paseo alrededor del lago con parada en el barco pirata. El alquiler de barcas se paga aparte.',tourismVLC)
  add('malvarrosa','Paseo por la Malvarrosa','Paseo marítimo','sea',39.478,-0.324,'Recorred la playa y buscad las zonas de juego junto al paseo.',tourismVLC)
  add('turia','En bici por el Turia','Puente de las Flores','bike',39.471,-0.363,'Ruta con vuestras bicis por los caminos del antiguo cauce.','https://blog.visitvalencia.com/jardin-del-turia-el-corazon-verde-de-valencia',4)
  add('ocean','Oceanogràfic','Ciutat de les Arts i les Ciències','fish',39.453,-0.348,'Recorred los acuarios y el túnel submarino. Consultad los precios para vuestra fecha.','https://www.oceanografic.org/planifica-tu-visita/tarifas-y-horarios/',3)
  add('bioparc','BIOPARC Valencia','Avenida Pío Baroja','animals',39.479,-0.407,'Descubrid las especies de la sabana y los bosques de Madagascar.','https://bioparcvalencia.es/prepara-tu-visita/agenda-bioparc/',3)
  add('ivam','IVAM','Guillem de Castro, 118','art',39.48,-0.383,'Consultad la programación de talleres y visitas familiares para elegir sesión y edad.','https://ivam.es/es/actividades/',2)
 }else{
  add('igeldo','Funicular y atracciones de Igeldo','Plaza del Funicular','play',43.32,-2.004,'Subid en funicular al mirador. El parque y el funicular tienen calendarios distintos. Consultad el día de la visita.','https://www.monteigueldo.es/organiza-tu-visita/',1)
  add('telmo','San Telmo en familia','Plaza Zuloaga','art',43.325,-1.985,'Seguid el recorrido para familias del museo con el cuaderno de actividades de Lino. Consultad horarios y tarifas.','https://www.santelmomuseoa.eus/uploads/Actividades/Familias/FAMILIAS_Y_MUSEO_Lino_es.pdf',2)
  add('urgull','Subida al monte Urgull','Parte Vieja','coast',43.325,-1.988,'Subid por los caminos del monte hasta las fortificaciones y los miradores de la bahía.','https://donostia.eus/es/como-es-ciudad/parques-jardines/parque-urgull')
  add('aiete','El estanque de Aiete','Parque de Aiete','park',43.305,-1.99,'Explorad el jardín del palacio y buscad la cascada y la gruta.',tourismSS+'parques-y-jardines/parque-de-aiete/')
  add('ametza','El fuerte de Ametzagaina','Parque de Ametzagaina','trees',43.306,-1.951,'Pasead por el bosque hasta los restos del fuerte.','https://www.donostia.eus/es/como-es-ciudad/parques-jardines/parque-ametzagaina')
  add('enea','Parque Cristina Enea','Egia','trees',43.313,-1.976,'Seguid el camino del estanque y buscad los pavos reales.',tourismSS+'hacer/planes-san-sebastian/rutas-a-pie/parque-cristina-enea/')
  add('concha','Paseo de La Concha','Bahía de La Concha','coast',43.316,-1.987,'Pasead junto a la barandilla blanca con vistas a la isla de Santa Clara.',tourismSS+'hacer/playas/')
  add('ondarreta','Playa de Ondarreta','Antiguo','sea',43.317,-2.004,'Recorred el paseo junto a los jardines y la playa.',tourismSS+'hacer/playas/playa-ondarreta/')
  add('peine','Peine del Viento','Paseo Eduardo Chillida','art',43.322,-2.006,'Buscad las esculturas de Chillida en las rocas. Respetad los cierres por oleaje.',tourismSS+'hacer/esculturas-al-aire-libre/peine-del-viento/')
  add('aquarium','Aquarium de San Sebastián','Puerto','fish',43.323,-1.992,'Descubrid la vida del Cantábrico y recorred el túnel de cristal.','https://aquariumss.com/',3)
  add('eureka','Eureka! Zientzia Museoa','Miramon','science',43.289,-1.988,'Museo interactivo. Las sesiones de planetario tienen horarios y tarifas propios.','https://www.eurekamuseoa.eus/es/prepara-tu-visita/horarios-y-tarifas',2)
 }
 return plans
}

const parkUrl='https://www.esmadrid.com/informacion-turistica/'
function permanent(){
 const [start,end]=ranges[win]
 if(city!=='madrid') return localPlans(start,end)
 const parks=[
 ['rio','Toboganes de Madrid Río','Arganzuela','play','madrid-rio',40.396,-3.708,'Recorred las zonas infantiles junto al río. Hay toboganes, columpios y caminos para pasear.'],
 ['lago','Ruta por la Casa de Campo','Lago de la Casa de Campo','trees','casa-de-campo',40.417,-3.735,'Dad una vuelta al lago y buscad el embarcadero. Podéis llegar en metro hasta Lago.'],
 ['retiro','Paseo por El Retiro','Estanque Grande','park','parque-del-retiro',40.417,-3.684,'Buscad las esfinges del monumento a Alfonso XII y rodead el Estanque Grande. Las barcas se pagan aparte.'],
 ['bici','En bici por Madrid Río','Puente de Segovia','bike','madrid-rio',40.414,-3.721,'Ruta libre junto al río con vuestras propias bicis.']
 ].map(([id,title,venue,img,path,lat,lon,desc])=>({id,title,venue,img,link:parkUrl+path,lat,lon,desc,cat:cats[id==='bici'?4:0],lo:0,hi:17,price:0,outside:true,flex:true,day:start,end,walk:true}))
 let open=start
 while(open<=end&&(date(open).getUTCDay()===1||['01-01','01-06','05-01','12-25'].includes(open.slice(5))))open=shift(open,1)
 if(open<=end)parks.push({id:'museo',title:'Museo de Ciencias Naturales',venue:'Paseo de la Castellana',img:'animals',cat:cats[2],day:open,time:'10:00',lo:0,hi:17,price:14+3.5*ages.filter(a=>a>=4).length,lat:40.44,lon:-3.69,walk:true,link:'https://www.mncn.csic.es/es/visitanos/localizacion-y-horario',desc:'Descubrid fósiles y animales. Hora sugerida. Estimación para dos adultos a 7 € y menores desde 4 años a 3,50 €. Consultad excepciones y descuentos.'})
 return parks
}
function dist(p){
 if(!p.lat||!p.lon) return null
 const {lat,lon}=cities[city]
 return Math.hypot((p.lat-lat)*111,(p.lon-lon)*111*Math.cos(lat*Math.PI/180))
}
const km=p=>dist(p)==null?'':dist(p).toFixed(1).replace('.',',')+' km'
const age=p=>p.lo?(p.hi===17?p.lo+'+ años':p.lo+'–'+p.hi+' años'):'Familiar'
const when=p=>p.checkHours?'Consultar días y horarios':p.flex?(p.day===p.end?fmt(p.day,{day:'numeric',month:'short'}):fmt(p.day,{day:'numeric',month:'short'})+' – '+fmt(p.end,{day:'numeric',month:'short'}))+' · A tu aire':fmt(p.day,{weekday:'short',day:'numeric',month:'short'}).replace(/^./,a=>a.toUpperCase())+' · '+(p.time||'Ver horario')
function familyPrice(p){
 if(p.id.startsWith('madrid-dino-arte-')&&ages.length>3) return null
 if(p.adultRate!=null){
  return 2*p.adultRate+ages.reduce((total,age)=>total+(age<p.childLimit?p.childRate:p.olderRate),0)
 }
 if(p.ticket) return p.ticket*(2+ages.length)
 if(p.id==='donostia-eureka') return 20+7*ages.filter(n=>n>=4).length
 if(p.minTicket) return p.minTicket*(2+ages.filter(age=>age>=2).length)
 return p.price
}
const price=p=>p.minTicket?'Desde '+familyPrice(p)+' €':familyPrice(p)===0?'Gratis':familyPrice(p)==null?'Consultar':familyPrice(p).toLocaleString('es')+' € / familia'
function match(p){
 const f=filters,[a,b]=ranges[win]
 return p.day>=a&&p.day<=b&&p.day>=today&&!(p.day===today&&p.time&&p.time<localNow().slice(11,16)&&p.id!=='museo')&&ages.every(n=>n>=p.lo&&n<=p.hi)
 &&(!+f.hour||p.flex||p.time&&(+f.hour===1?p.time<'14:00':p.time>='16:30'))
 &&(!+f.zone||!!p.outside===(+f.zone===1))
 &&(!+f.cost||familyPrice(p)!=null&&familyPrice(p)<=[0,0,20,40][f.cost])
 &&(!+f.distance||dist(p)!=null&&dist(p)<=[0,2,5,10][f.distance])
 &&(!f.walk||p.walk)&&(!f.free||p.flex)
}
const priority=['50149587','rio','50513166','lago','retiro','50492785','50477223','50487204','50486477','museo']
function rank(p){
 if(p.flex||p.checkHours||p.id==='museo') return 50
 if(!p.time) return 40
 if(p.city) return 0
 if(p.guide) return 7.5
 return priority.includes(p.id)?priority.indexOf(p.id):30
}
function go(n){tab=n;expanded=-1;render();window.scrollTo(0,0)}
function change(i){if(i===3)return holiday();win=i;go(0)}
const parkSources={
 valencia:'https://opendata.vlci.valencia.es/dataset/zones-jocs-infantils-zona-juegos-infantiles',
 donostia:'https://www.donostia.eus/datosabiertos/dataset/zona_juegos'
}
function openPlaygrounds(){
 show('Zonas de juego',`
 <label>Busca por nombre o calle<input type="search" id="parkSearch" placeholder="Escribe para filtrar"></label>
 <p id="parkTotal" role="status"></p><div id="parkResults"></div>
 <a href="${parkSources[city]}" rel="noopener" target="_blank">Datos abiertos municipales ↗</a>`)
 const parks=db.playgrounds[city].slice().sort((a,b)=>dist(a)-dist(b))
 const clean=value=>value.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim()
 function update(){
  const query=clean($('#parkSearch').value)
  const matches=parks.filter(p=>clean(p.title+' '+p.venue).includes(query))
  $('#parkTotal').textContent=matches.length+' puntos · Distancia desde '+cities[city].center
  $('#parkResults').innerHTML=matches.map(p=>`<a href="https://www.google.com/maps/search/?api=1&query=${p.lat},${p.lon}" target="_blank" rel="noopener">
   <span>${esc(p.title)}<small>${esc(p.venue)} · ${km(p)}</small></span>${icon('map-pin')}</a>`).join('')
 }
 $('#parkSearch').oninput=update
 update()
}

const sessions=new Map()
function groupSessions(plans){
 sessions.clear()
 const groups=new Map()
 for(const plan of plans){
  const key=JSON.stringify([plan.title,plan.venue,plan.link,plan.lo,plan.hi,plan.price,plan.desc])
  if(!groups.has(key)) groups.set(key,[])
  groups.get(key).push(plan)
 }
 return Array.from(groups.values(),group=>{
  if(group.length>1){
   group.sort((a,b)=>(a.day+a.time).localeCompare(b.day+b.time))
   group.forEach(p=>sessions.set(p.id,group))
  }
  return group.find(p=>saved[p.id])||group[0]
 })
}
function choosePass(n,index){
 visible[n]=sessions.get(visible[n].id)[index]
 document.querySelectorAll('.s'+n).forEach(btn=>{btn.closest('article').outerHTML=card(visible[n])})
 detail(n)
}
function passPicker(p,n){
 const passes=sessions.get(p.id)
 if(!passes||tab) return ''
 return `<label>Elige tu pase<select onchange="choosePass(${n},this.selectedIndex)">
 ${passes.map(item=>`<option ${item.id===p.id?'selected':''}>${esc(when(item))}</option>`).join('')}</select></label>
 <button class="pill" onclick="toggle(${n});detail(${n})">${icon('heart')} ${saved[p.id]?'Quitar de guardados':'Guardar este pase'}</button>`
}

function render(){
 showCity()
 $('nav').innerHTML=nav.map((v,i)=>`<button class="${i===tab?'active':''}" onclick="go(${i})">${icon(['compass','heart','history'][i])}${v}</button>`).join('')
 $('#family').innerHTML=icon('map-pin')+cities[city].name+'<span>'+icon('users-round')+(ages.length>2?ages.length+' peques':ages.join(', '))+' '+(ages.length>2?'':ages.length===1&&ages[0]===1?'año':'años')+'</span>'+icon('chevron-down')
 const [a,b]=ranges[win], long=d=>fmt(d,{day:'numeric',month:'long'})
 const range=a===b?long(a): (a.slice(0,7)===b.slice(0,7)?+a.slice(8):long(a))+(shift(a,1)===b?' y ':' – ')+long(b)
 $('#hero').innerHTML=`<h1>${tab?nav[tab]:['¿Qué hacemos hoy?','¿Qué hacemos este finde?','La próxima semana','Días de vacaciones'][win]}</h1><p>${icon(tab?['','heart','history'][tab]:'calendar-days')}${tab?tab===1?'Tus planes favoritos':'Planes que ya habéis hecho':range+' de '+b.slice(0,4)}</p>`
 const active=Object.values(filters).filter(v=>v!=='0').length
 $('#bar').innerHTML=tab?'':`<div class="tabs">${windows.map((w,i)=>`<button class="${win===i?'active':''}" onclick="change(${i})">${w}</button>`).join('')}</div><button aria-label="Filtros" class="pill ${active?'active':''}" onclick="filterDialog()">${icon('sliders-horizontal')}Filtros ${active||''}</button>`
 $('.tabs .active')?.scrollIntoView({inline:'nearest',block:'nearest'})
 if(!db)return
 sessions.clear()
 const agenda=city==='madrid'?db.items:db.cities?.[city]
 all=[...permanent(),...(agenda||[])].sort((a,b)=>rank(a)-rank(b)||a.day.localeCompare(b.day))
 visible=tab?Object.values(tab===1?saved:visited).filter(p=>(p.city||'madrid')===city).reverse().map(p=>all.find(x=>x.id===p.id)||p):groupSessions(all.filter(match))
 const parkButton=db.playgrounds?.[city]?.length && !tab && expanded===-1
   ? `<button class="parkButton" onclick="openPlaygrounds()">${icon('map-pin')} Zonas de juego en ${cities[city].name} ${icon('chevron-right')}</button>` : ''
 let html=''
 if(tab)html=visible.length?'<div class="grid">'+visible.map(card).join('')+'</div>':''
 else [1,2,0,3,4,5].forEach(i=>{
 const c=cats[i]
 if(expanded!==-1&&expanded!==i)return
 const group=visible.filter(p=>p.cat===c||i===5&&p.price===0||i===3&&['animals','bird'].includes(p.img))
 if(!group.length)return
 const grid=expanded===i
 html+=`<section><div class="heading"><span class="badge b${i}">${icon(icons[i])}</span><h2>${c}</h2><button class="more" onclick="expanded=${grid?-1:i};render();window.scrollTo(0,0)">${grid?'Volver':'Ver todos'}</button>${!grid&&group.length>1?[-1,1].map(n=>`<button class="circle" aria-label="${n<0?'Anterior':'Siguiente'}" onclick="slide(this,${n})">${icon('chevron-'+(n<0?'left':'right'))}</button>`).join(''):''}</div><div class="${grid?'grid':'rail'}">${group.map(card).join('')}</div></section>`
 })
 $('#rows').innerHTML=html||`<div class="empty">${['No hay planes para esta selección.','Pulsa el corazón de un plan para guardarlo aquí.','Marca «Ya fuimos» en un plan para recordarlo aquí.'][tab]}<button class="pill" onclick="filters={};go(0)">${tab?'Explorar planes':'Quitar filtros'}</button></div>`
 if((!agenda||db.unavailable?.includes(city))&&!tab) $('#rows').insertAdjacentHTML('afterbegin','<p>Una fuente de la agenda está temporalmente sin verificar.</p>')
 if(parkButton) $('#rows').insertAdjacentHTML('afterbegin',parkButton)
 document.querySelectorAll('.rail').forEach(el=>{el.onscroll=()=>arrows(el);arrows(el)})
}
function arrows(el){let [left,right]=el.previousElementSibling.querySelectorAll('.circle');if(left){left.disabled=el.scrollLeft<2;right.disabled=el.scrollWidth-el.clientWidth-el.scrollLeft<2;left.hidden=right.hidden=el.scrollWidth<=el.clientWidth+2}}
function slide(btn,n){let el=btn.parentNode.nextElementSibling;el.scrollBy({left:n*(el.firstChild.offsetWidth+20),behavior:'smooth'})}
window.onresize=()=>document.querySelectorAll('.rail').forEach(arrows)
function card(p){
 const n=visible.indexOf(p)
 return `<article onclick="detail(${n})"><img loading="lazy" class="photo" src="img/${p.img}.webp" alt=""><span class="tag">${age(p)}</span><button aria-label="Guardar ${esc(p.title)}" aria-pressed="${!!saved[p.id]}" class="save s${n} ${saved[p.id]?'saved':''}" onclick="event.stopPropagation();toggle(${n})">${icon('heart')}</button>
 ${sessions.has(p.id)?`<button class="passCount" onclick="event.stopPropagation();detail(${n})">${sessions.get(p.id).length} pases</button>`:''}
 <div class="body"><button><h3>${esc(p.title)}</h3></button><div class="meta">${icon('calendar-days')}${when(p)}</div><div class="meta">${icon('map-pin')}<span>${esc(p.venue||cities[city].name)}</span>${km(p)?' ·&nbsp;'+km(p).replace(' ','&nbsp;'):''}</div>
 <div class="bottom"><strong class="${p.price===0?'free':''}">${price(p)}</strong><a onclick="event.stopPropagation()" target="_blank" rel="noopener" href="${esc(p.link)}">Más info ${icon('arrow-up-right')}</a></div></div></article>`
}
function toggle(n){
 const p=visible[n]
 if(saved[p.id])delete saved[p.id];else saved[p.id]=p
 write('saved',saved)
 if(tab===1)return render()
 document.querySelectorAll('.s'+n).forEach(b=>{b.classList.toggle('saved');b.setAttribute('aria-pressed',!!saved[p.id])})
}
function show(title,html){modal.innerHTML=`<button class="circle" aria-label="Cerrar" onclick="modal.close()">${icon('x')}</button><h2>${esc(title)}</h2>`+html;modal.showModal();modal.scrollTop=0}
modal.onclick=e=>{if(e.target===modal&&e.clientX<modal.getBoundingClientRect().left)modal.close()}
const stamp=()=>new Date(db.checked).toLocaleString('es',{timeZone:'Europe/Madrid',dateStyle:'medium',timeStyle:'short'})
function detail(n){
 const p=visible[n],msg=p.title+' · '+when(p)+' · '+p.link
 show(p.title,`<img src="img/${p.img}.webp" alt=""><strong>${age(p)} · ${price(p)}</strong>
 <p>${when(p)}<br>${esc(p.venue||cities[city].name)} ${km(p)?' · '+km(p)+' de '+cities[city].center:''}</p>
 ${passPicker(p,n)}
 <p>${esc(p.desc)}</p><p>${p.reservation?'Reserva previa. ':''}${!p.age?'Edad orientativa. ':''}Confirma horarios y disponibilidad en origen.</p>
 ${p.minTicket?'<p>Precio mínimo por familia con dos adultos. Desde '+p.minTicket+' € por persona. Menores de 2 años gratis sin butaca.</p>':''}
 <small>${esc(sourceLabel(p))}</small>
 ${p.review?`<a class="review" target="_blank" rel="noopener" href="${esc(p.review)}">Reseña de ${esc(p.guide)} ${icon('arrow-up-right')}</a>`:''}
 <a class="cta" target="_blank" rel="noopener" href="${esc(p.link)}">Ver fuente oficial ${icon('arrow-up-right')}</a><div class="actions"><a target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(msg)}">${icon('share-2')} WhatsApp</a><button onclick="visit(${n})">${icon('check')}${visited[p.id]?'Quitar del historial':'Ya fuimos'}</button></div>`)
}
function visit(n){const p=visible[n];if(visited[p.id])delete visited[p.id];else visited[p.id]=p;write('visited',visited);modal.close();render()}
function familyDialog(){
 const options=Object.entries(cities).map(([id,c])=>
   `<option value="${id}" ${city===id?'selected':''}>${c.name}</option>`
 ).join('')
 show('Ciudad y familia',`<label>Ciudad<select id="city">${options}</select></label>
 <p>Elige las edades de tus peques para ver planes compatibles con todos.</p><div id="ages"></div><button onclick="addAge(5)">${icon('plus')} Añadir peque</button><button class="cta" onclick="saveFamily()">Guardar cambios</button><small>Estos datos solo se guardan en este dispositivo.</small>`)
 ages.forEach(addAge)
}
function addAge(a){
 $('#ages').insertAdjacentHTML('beforeend',`<div class="actions" style="margin-bottom:18px"><select aria-label="Edad" style="width:76%">${Array.from({length:18},(_,i)=>`<option value="${i}" ${i===a?'selected':''}>${i===0?'Menos de un año':i===1?'1 año':i+' años'}</option>`).join('')}</select><button aria-label="Quitar" onclick="if($('#ages').children.length>1)this.parentNode.remove()">${icon('trash-2')}</button></div>`)
}
function saveFamily(){
 city=$('#city').value
 write('city',city)
 ages=Array.from(document.querySelectorAll('#ages select'),s=>+s.value);write('ages',ages);modal.close();go(0)}
function filterDialog(){
 const select=(key,label,opts)=>`<label>${label}<select name="${key}">${opts.map((t,i)=>`<option value="${i}" ${+filters[key]===i?'selected':''}>${t}</option>`).join('')}</select></label>`
 show('Filtros',`<form onsubmit="event.preventDefault();filters=Object.fromEntries(new FormData(this));modal.close();go(0)">
 ${select('hour','Horario',['Todo el día','Mañana','Después de la siesta · desde las 16:30'])}
 ${select('zone','Espacio',['Todos','Exterior','Interior estimado'])}
 ${select('cost','Presupuesto familiar',['Sin límite','Solo gratis','Hasta 20 €','Hasta 40 €'])}
 ${select('distance','Distancia en línea recta desde '+cities[city].center,['Cualquiera','Hasta 2 km','Hasta 5 km','Hasta 10 km'])}
 <label><input type="checkbox" name="walk" ${filters.walk?'checked':''}> Acceso sin coche confirmado</label>
 <label><input type="checkbox" name="free" ${filters.free?'checked':''}> Solo sin reserva confirmada</label>
 <button class="cta">Aplicar filtros</button></form><button onclick="filters={};modal.close();go(0)">Limpiar filtros</button>`)
}
function holiday(){
 show('Puentes y vacaciones',`<form onsubmit="event.preventDefault();ranges[3]=[this.a.value,this.b.value];win=3;modal.close();go(0)"><label>Desde <input required name="a" type="date" min="${today}" value="${ranges[3][0]}" onchange="this.form.b.min=this.value"></label><label>Hasta <input required name="b" type="date" min="${ranges[3][0]}" value="${ranges[3][1]}"></label><button class="cta">Ver planes</button></form>`)
}
function sourceLabel(p){
 if(p.flex&&!p.city) return 'Turismo de Madrid · Consulta del 29 dic 2026'
 if(p.id==='museo') return 'MNCN · Consulta del 29 dic 2026'
 if(p.verified) return p.sourceName+' · Revisión con IA del '+fmt(p.verified,{day:'numeric',month:'short',year:'numeric'})
 if(p.reviewed) return p.sourceName+' · Revisión manual del '+p.reviewed
 const stale=Date.now()-Date.parse(db.checked)>43200000 || !all.some(item=>item.id===p.id)
 return (p.sourceName||'Ayuntamiento de Madrid')+' · '+(stale?'Sin verificar':'Datos del '+stamp())
}
function about(){
 show('Fuentes y transparencia',`
 ${city==='madrid'?`<p>Consultamos la agenda municipal y el calendario del Teatro de Títeres de El Retiro cada cuatro horas. Última actualización de la agenda: ${db?stamp():'pendiente'} (Madrid).</p>
 <div class="actions">
 <a href="https://datos.madrid.es/egob/catalogo/206974-0-agenda-eventos-culturales-100.json" target="_blank" rel="noopener">Ayuntamiento</a>
 <a href="https://teatrotiteresretiro.es/programacion/" target="_blank" rel="noopener">Teatro de Títeres</a></div>
 <p>Revisamos a mano los paseos de esMadrid, las sesiones de Matadero y del Museo Nacional de Ciencias Naturales y las funciones de Grupo Smedia.</p>`:`<p>${city==='valencia'?'Consultamos los datos abiertos del Institut Valencià de Cultura (CC BY) y revisamos talleres del IVAM y CaixaForum. Contrastamos el catálogo de Escalante con sesiones para público general revisadas a mano. Los paseos proceden de Visit València.':'Consultamos la agenda y la API de Kulturklik (Open Data Euskadi), revisamos talleres de Cristina Enea y contrastamos funciones con Donostia Kultura. Los paseos proceden de San Sebastián Turismo.'}</p>
 <p>Revisamos a mano los programas municipales y los planes permanentes. Los puntos de juego proceden del catálogo de datos abiertos de cada ayuntamiento.</p>
 <p>${db?.cities?.[city]&&!db.unavailable?.includes(city)?'Última consulta del catálogo · '+stamp():'Catálogo temporalmente sin verificar'}. Comprueba los horarios de las visitas permanentes con cada centro.</p>`}
 <p>Un agente de IA revisa también las agendas oficiales. Sus fichas indican la fecha de consulta. Las fotos son ilustrativas. Las edades y los espacios son orientativos. Calculamos la distancia desde ${cities[city].center} y el precio para dos adultos y tus peques.</p>
 <p>Planazo es gratis. Identificaremos cualquier enlace de afiliación o destacado de pago.</p>
 <a href="photos.txt" target="_blank">Fotos de Unsplash</a>`)
}
let installer,reg
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installer=e})
async function installApp(){if(installer){await installer.prompt();installer=null}else show('Instalar Planazo','<p>En Safari usa Compartir y «Añadir a pantalla de inicio». En Chrome, abre el menú y elige «Instalar aplicación» si está disponible.</p>')}
function upgrade(){if(reg?.waiting)reg.waiting.postMessage('install');else location.reload()}
if('serviceWorker' in navigator){
 let controlled=!!navigator.serviceWorker.controller
 navigator.serviceWorker.oncontrollerchange=()=>{if(controlled)location.reload();controlled=true}
 navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{
 reg=r
 const alert=()=>{$('aside').hidden=false}
 if(r.waiting)alert()
 r.onupdatefound=()=>{let w=r.installing;w.onstatechange=()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)alert()}}
 setInterval(()=>r.update().catch(()=>{}),300000)
 window.addEventListener('focus',()=>r.update().catch(()=>{}))
 }).catch(console.warn)
}
async function refresh(){
 if(localNow().slice(0,10)!==today)return location.reload()
 try{const data=await (await fetch('data.json',{cache:'no-store'})).json()
 if(data.checked!==db?.checked&&!modal.open){db=data;render()}}
 catch{if(!db)$('#rows').innerHTML='<button onclick="refresh()">No se pudo cargar la agenda. Reintentar</button>'}
}
render();refresh();setInterval(refresh,900000)
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()})
