const $=id=>document.getElementById(id), v=id=>Number($(id).value)
const fmt=(n,d=2)=>n.toLocaleString('pl-PL',{maximumFractionDigits:d})
const num=n=>Number(n.toFixed(4))
const url=s=>'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s)

// Each page stores positions, never the artwork of the editable project.
let activeName=data.name
let page=0
let reference=null
const layouts=data.pages.map(()=>[0,1,2,3,-1,4,5,6,7])
const pages=data.pages.map(({title},i)=>{
 const b=document.createElement('button')
 b.textContent=title
 b.dataset.page=i
 $('pages').append(b)
 return b
})
$('pages').hidden=pages.length===1
function setReference(next){
 if(reference)URL.revokeObjectURL(reference.src)
 reference=next
 $('clear').hidden=!next
 $('notice').hidden=!next
 $('notice').textContent=next?'Porównujesz '+next.name+'. Ten plik służy wyłącznie do porównania.':''
 showPage(page)
}
$('choose').onclick=()=>$('reference').click()
$('clear').onclick=()=>setReference(null)
$('reference').onchange=async e=>{
 const file=e.target.files[0]
 if(!file)return
 e.target.value=''
 const img=new Image()
 // Decode as an isolated image. Never insert file markup into the editor.
 img.src=URL.createObjectURL(file.slice(0,file.size,'image/svg+xml'))
 try{
   await img.decode()
   setReference({src:img.src,name:file.name.replace(/\.svg$/i,'')})
 }catch{
   URL.revokeObjectURL(img.src)
   $('notice').hidden=false
   $('notice').textContent='Nie udało się otworzyć obrazu. Wybierz poprawny plik SVG.'
 }
}

function showPage(n){
 page=n
 const refs=data.pages[n].refs.filter(item=>item.name!==activeName)
 const order=layouts[n]
 pages.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===page)))
 $('apps').replaceChildren(...order.map((index,i)=>{
   const tile=document.createElement('button'),img=new Image(),label=document.createElement('span')
   const live=index===-1
   const ref=index===1&&reference ? reference : refs[index]
   if(!live&&!ref){
     tile.disabled=true
     tile.style.visibility='hidden'
     return tile
   }
   img.alt=''
   if(live)img.id='menuClock'
   img.src=live?$('actual').src:ref.src
   label.textContent=live?activeName:ref.name
   tile.append(img,label)
   tile.title=live?'Pokaż powiększenie':('Zamień z projektem · '+label.textContent)
   tile.setAttribute('aria-label',live?activeName+' · pokaż powiększenie':tile.title)
   tile.onclick=()=>{
     if(live){setView(false);$('showDetail').focus({preventScroll:true});return}
     const old=order.indexOf(-1)
     order[old]=index
     order[i]=-1
     showPage(page)
     $('apps').children[i].focus({preventScroll:true})
   }
   return tile
 }))
}
function setView(menu){
 $('menu').hidden=!menu
 $('detail').hidden=menu
 $('showMenu').setAttribute('aria-pressed',String(menu))
 $('showDetail').setAttribute('aria-pressed',String(!menu))
}
$('showMenu').onclick=()=>setView(true)
$('showDetail').onclick=()=>setView(false)
$('labels').onchange=()=>$('apps').classList.toggle('compact',!$('labels').checked)
pages.forEach((b,i)=>b.onclick=()=>showPage(i))
const canvas=document.createElement('canvas')
canvas.width=canvas.height=648
const ctx=canvas.getContext('2d',{willReadFrequently:true})
let seq=0
function coverage(src,measure=false){
 const id=++seq,img=new Image(648,648)
 img.onload=()=>{
  if(id!==seq)return
  ctx.clearRect(0,0,648,648);ctx.drawImage(img,0,0,648,648)
  const data=measure?ctx.getImageData(0,0,648,648).data:ctx.getImageData(80,80,488,488).data
  if(measure)measure(data)
  let ink=0
  for(let i=3;i<data.length;i+=4)ink+=data[i]
  $('mass').textContent='Czerń znaku · '+fmt(ink*100/(255*648*648),1)+'% kafla'
 }
 img.src=src
}
