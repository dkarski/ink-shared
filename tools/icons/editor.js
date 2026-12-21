// Only serialize the small path vocabulary understood by the vector exporter.
const ns='http://www.w3.org/2000/svg'
const attrs={
 d:/^[Mm][MmLlHhVvCcSsQqTtAaZz0-9eE+.,\s-]+$/,
 fill:/^(none|#000|#000000)$/, stroke:/^(none|#000|#000000)$/,
 'stroke-width':/^(?:\d+\.?\d*|\.\d+)$/,
 'fill-rule':/^(evenodd|nonzero)$/,
 'stroke-linecap':/^(butt|square|round)$/, 'stroke-linejoin':/^(round|bevel|miter)$/
}
function validTransform(text){
 const ops=text.match(/(?:scale|translate|rotate)\([0-9+.,\s-]+\)/g)||[]
 if(!ops.length||ops.join('').replace(/\s/g,'')!==text.replace(/\s/g,''))return false
 return ops.every(op=>{
   const args=op.slice(op.indexOf('(')+1,-1).trim().split(/[ ,\s]+/).map(Number)
   if(!args.every(Number.isFinite))return false
   if(op.startsWith('rotate'))return [1,3].includes(args.length)
   return args.length<=2&&(!op.startsWith('scale')||(args[0]!==0&&Math.abs(args[0])===Math.abs(args.at(-1))))
 })
}
function parseIcon(text){
 const fail=reason=>{throw Error(reason)}
 if(/<!DOCTYPE|<\?/i.test(text.replace(/^\s*<\?xml [^?]*\?>/,'')))fail('Użyj prostego SVG bez dodatkowych deklaracji.')
 const doc=new DOMParser().parseFromString(text,'image/svg+xml'),root=doc.documentElement
 if(root.nodeName!=='svg'||root.namespaceURI!==ns||root.getAttribute('viewBox')!=='0 0 81 81'||
    ['width','height'].some(a=>root.getAttribute(a)!=='81')||
    [...root.attributes].some(a=>!['xmlns','width','height','viewBox'].includes(a.name)))
   fail('Wymagany jest SVG 81 × 81 z viewBox="0 0 81 81".')
 const frame=root.firstElementChild
 if(!frame||frame.nodeName!=='path'||frame.getAttribute('d')!==data.frame||
    frame.getAttribute('fill-rule')!=='evenodd'||frame.hasAttribute('transform')||
    frame.hasAttribute('stroke')||frame.getAttribute('fill')==='none'||root.children.length<2)
   fail('Pierwszą ścieżką musi być ramka z szablonu. Dodaj znak za nią.')
 for(const el of root.querySelectorAll('*')){
   if(el.namespaceURI!==ns||!['path','g'].includes(el.nodeName)||
      (el.nodeName==='path'&&(!el.hasAttribute('d')||el.children.length)))
     fail('Zostaw tylko grupy i ścieżki. Zamień tekst i figury na ścieżki.')
   for(const a of el.attributes){
     if(a.name==='transform'&&el.nodeName==='g'&&validTransform(a.value))continue
     if(!Object.hasOwn(attrs,a.name)||!attrs[a.name].test(a.value))fail('Nieobsługiwany atrybut lub wartość: '+a.name)
   }
 }
 // Ignore comments, whitespace and text nodes, including any editor metadata.
 for(const el of [root,...root.querySelectorAll('*')]){
   for(const node of [...el.childNodes])if(node.nodeType!==1)node.remove()
 }
 return root
}
const designs=data.designs
let original,bounds
function addOption(name){
 const option=document.createElement('option')
 option.textContent=name
 $('chooseDesign').append(option)
}
function selectDesign(index){
 const {name,svg}=designs[index]
 original=parseIcon(svg)
 activeName=name
 $('chooseDesign').selectedIndex=index
 $('problem').hidden=true
 $('fixed').src=url(new XMLSerializer().serializeToString(original))
 reset()
 showPage(page)
}
function reset(){
 for(const id of ['scale','x','y'])$(id).value=$(id).defaultValue
 $('lock').checked=true
 render()
}
function adjustContours(el,scale,width,stroke,widths){
 const factor=$('lock').checked?v('scale'):1
 for(const m of (el.getAttribute('transform')||'').matchAll(/scale\(\s*([-+.\d]+)/g))scale*=Math.abs(Number(m[1]))
 if(el.hasAttribute('stroke-width')){
   width=Number(el.getAttribute('stroke-width'))/factor
   el.setAttribute('stroke-width',num(width))
 }
 stroke=el.getAttribute('stroke')||stroke
 if(el.nodeName==='path'&&stroke!=='none'){
   if(width===null){
     width=1/factor
     el.setAttribute('stroke-width',num(width))
   }
   widths.add(num(scale*width))
 }
 for(const child of el.children)adjustContours(child,scale,width,stroke,widths)
}
function build(){
 const root=original.cloneNode(true),group=root.ownerDocument.createElementNS(ns,'g')
 const k=v('scale'),dx=v('x'),dy=v('y'),widths=new Set()
 const glyphs=[...root.children].slice(1)
 for(const glyph of glyphs)adjustContours(glyph,k,null,'none',widths)
 if(k!==1||dx||dy){
   group.setAttribute('transform','translate('+num(40.5*(1-k)+dx)+' '+num(40.5*(1-k)+dy)+') scale('+k+')')
   group.append(...glyphs)
   root.append(group)
 }
 const serialize=()=>new XMLSerializer().serializeToString(root)
 const svg=serialize()
 root.firstElementChild.remove()
 return {svg,art:serialize(),widths}
}
function displayMetrics(pixels,widths,passes){
 let l=648,r=0,t=648,b=0
 for(let i=3;i<pixels.length;i+=4){
   if(pixels[i]<128)continue
   const x=(i>>2)%648,y=Math.floor(i/2592)
   l=Math.min(l,x);r=Math.max(r,x+1);t=Math.min(t,y);b=Math.max(b,y+1)
 }
 const empty=r<=l,clipped=l===0||t===0||r===648||b===648
 const w=(r-l)/8,h=(b-t)/8,x=(l+r)/16-40.5,y=(t+b)/16-40.5
 bounds=empty||clipped?null:{w,h,x,y}
 // Remeasure after fitting. With locked strokes, bounds are not proportional to scale.
 if(passes&&bounds){
   const old=[v('scale'),v('x'),v('y')]
   const extent=Math.max(w,h)
   const k=old[0]*40/extent
   $('scale').value=k
   for(const [id,delta] of [['x',x],['y',y]]){
     $(id).value=(v(id)-delta)*v('scale')/old[0]
   }
   if(v('scale')!==old[0]||v('x')!==old[1]||v('y')!==old[2]){
     render(passes-1)
     return
   }
 }
 $('mw').textContent=empty?'—':fmt(w,1)+' j.'
 $('mh').textContent=empty?'—':fmt(h,1)+' j.'
 $('strokes').textContent=widths.size?[...new Set([...widths].map(w=>fmt(w)))].join(' / ')+' j.':'—'
 $('offset').textContent=empty?'':'Przesunięcie środka · X '+fmt(x,1)+' j. · Y '+fmt(y,1)+' j.'
 const warnings=[]
 if(l<164||t<164||r>484||b>484)warnings.push('Znak wychodzi poza siatkę.')
 if([...widths].some(s=>Math.abs(s-2.5)>.05))warnings.push('Kontur różni się od 2,5 j.')
 if(Math.max(Math.abs(x),Math.abs(y))>2)warnings.push('Sprawdź położenie środka.')
 $('feedback').textContent=empty?'Brak widocznego znaku.':clipped?'Znak dochodzi do krawędzi. Zmniejsz skalę.':warnings.join(' ')||'Znak mieści się w siatce.'
 $('feedback').classList.toggle('warning',empty||clipped||warnings.length>0)
 $('fit').disabled=$('center').disabled=!bounds
 if(bounds)$('save').href=$('actual').src
}
function render(passes=0){
 const {svg,art,widths}=build()
 bounds=null
 $('fit').disabled=$('center').disabled=true
 $('save').removeAttribute('href')
 $('actual').src=$('big').src=url(svg)
 if($('menuClock'))$('menuClock').src=$('actual').src
 $('save').download=activeName+'-wariant.svg'
 $('scaleValue').textContent=fmt(v('scale')*100,1)+'%'
 for(const id of ['x','y'])$(id+'Value').textContent=fmt(v(id),1)+' j.'
 coverage(url(art),pixels=>displayMetrics(pixels,widths,passes))
}
$('center').onclick=()=>{
 if(!bounds)return
 for(const id of ['x','y'])$(id).value=v(id)-bounds[id]
 render()
}
$('fit').onclick=()=>{
 if(!bounds)return
 render(4)
}
$('open').onclick=()=>$('source').click()
$('source').onchange=async e=>{
 const file=e.target.files[0]
 if(!file)return
 e.target.value=''
 try{
   const svg=await file.text()
   parseIcon(svg)
   const name=file.name.replace(/\.svg$/i,'')
   designs.push({name,svg})
   addOption(name)
   selectDesign(designs.length-1)
 }catch(error){
   $('problem').hidden=false
   $('problem').textContent=error.message
 }
}
$('guides').onchange=()=>document.querySelector('.preview').classList.toggle('guides',$('guides').checked)
$('chooseDesign').onchange=e=>selectDesign(e.target.selectedIndex)
$('reset').onclick=reset
for(const id of ['scale','x','y','lock'])$(id).oninput=()=>render()
for(const item of designs)addOption(item.name)
selectDesign(0)
if(data.pages[0].refs.length===0)setView(false)
