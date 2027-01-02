(()=>{
 const bar=document.querySelector('.apps')
 const link=bar.querySelector('a')
 const installed=matchMedia('(display-mode: standalone)').matches||navigator.standalone
 // Mantener la navegación dentro de la ventana instalada aunque cambie el ámbito.
 if(window.parent!==window&&window.name==='planazo-view'){
   link.onclick=e=>{e.preventDefault();parent.postMessage('volver',location.origin)}
 }else if(installed){
   let frame
   function close(){
     if(!frame)return
     frame.remove()
     frame=null
     document.body.style.overflow=''
     link.focus()
   }
   link.onclick=e=>{
     e.preventDefault()
     if(frame)return
     frame=document.createElement('iframe')
     frame.title=link.textContent
     frame.name='planazo-view'
     frame.src=link.href
     frame.style.cssText='position:fixed;inset:0;width:100%;height:100%;border:0;z-index:100;background:white'
     document.body.style.overflow='hidden'
     document.body.append(frame)
     history.pushState({view:true},'')
     frame.focus()
   }
   addEventListener('popstate',close)
   addEventListener('message',e=>{
     if(e.origin===location.origin&&e.source===frame?.contentWindow&&e.data==='volver'){
       if(history.state?.view)history.back()
       else close()
     }
   })
 }
 if(installed||window.parent!==window)bar.querySelector('button')?.remove()
 else addEventListener('appinstalled',()=>bar.querySelector('button')?.remove())
})()

// El pie mantiene su espacio mientras la firma está en el diálogo informativo.
function showStudio(container){
 const slot=document.getElementById('studio')
 const seal=slot.querySelector('.astravon-studio')
 container.append(seal)
 container.closest('dialog').addEventListener('close',()=>slot.append(seal),{once:true})
}
