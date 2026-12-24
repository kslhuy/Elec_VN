import {createScene,angles,labels} from './fusion-scene.js'
import {icon} from './icons.js'
import {wires,branches} from './loom.js'
const $=id=>document.getElementById(id)
const all=q=>[...document.querySelectorAll(q)]
const extra={
 cable:'<path d="M7 3v4m4-4v4M5 7h8v2a4 4 0 0 1-8 0zm4 6v4a4 4 0 0 0 8 0v-5m-2-4h4v4h-4zM17 8V5"/>',
 share:'<path d="m8 11 8-5m-8 7 8 5"/><circle cx="5" cy="12" r="3"/><circle cx="19" cy="5" r="3"/><circle cx="19" cy="19" r="3"/>',
 play:'<path d="m6 4 13 8-13 8z"/>',
 hand:'<path d="M7 12V5a1.6 1.6 0 0 1 3.2 0v6-8a1.6 1.6 0 0 1 3.2 0v8-6a1.6 1.6 0 0 1 3.2 0v7-4a1.6 1.6 0 0 1 3.2 0v7c0 10-10 9-13 5l-5-8c-1-2 1-3 2-2l3.2 3z"/>',
 eye:'<path d="M2 12Q12-4 22 12 12 28 2 12Z"/><circle cx="12" cy="12" r="3"/>',
 off:'<path d="m3 3 18 18M9 5a12 12 0 0 1 13 7l-3 4m-4 2Q8 21 2 12q1-3 4-5"/>',
 down:'<path d="m6 9 6 6 6-6"/>',
 collapseSide:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16m7-11-3 3 3 3"/>',
 ghost:'<path d="m3 7 9-5 9 5v10l-9 5-9-5z" /><path d="M3 7l9 5 9-5M12 12v10M3 17l9-5V2m0 10 9 5" stroke-dasharray="2 3"/>',
 lid:'<path d="m2 9 10-5 10 5-10 5zM2 9v4l10 6 10-6V9M12 14v5"/>',
 openbox:'<path d="m3 9 9-4 9 4-9 4zM3 9v8l9 5 9-5V9M12 13v9M3 5l9-4 9 4"/>',
 panel:'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M6 9h6v6H6z"/><circle cx="17" cy="12" r="1.7"/>',
 copy:'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>'
}
const svg=k=>Object.hasOwn(extra,k)?'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">'+extra[k]+'</svg>':icon(k)
for(const e of all('[data-i]')){
 e.insertAdjacentHTML('afterbegin',svg(e.dataset.i))
 if(e.title)e.setAttribute('aria-label',e.title)
}
function button(parent,label,fn,cls='',ic=''){
 const b=document.createElement('button')
 b.className=cls
 if(ic)b.innerHTML=svg(ic)
 b.append(label);b.onclick=fn;parent.append(b)
 return b
}
const pressed=(b,value)=>b.setAttribute('aria-pressed',String(value))
const mobile=matchMedia('(max-width:880px)')
function fold(v){document.querySelector('main').classList.toggle('fold',v);$('showMenu').setAttribute('aria-expanded',String(!v))}
fold(mobile.matches);mobile.onchange=()=>fold(mobile.matches)
$('showMenu').onclick=()=>fold(false)
$('hideMenu').onclick=()=>fold(true)
const payload=JSON.parse($('data').textContent)
$('data').remove()
const {parts,nets}=payload.board
const clean=n=>n.replace(/^\//,'')
const names={wires:'Dây kết nối',lid:'Nắp trên',panel:'Mặt điều khiển',pcb:'Bo mạch PCB',parts:'Linh kiện',silkscreen:'Chữ in',soldermask:'Lớp phủ hàn',PCB:'Lõi FR-4',copper:'Đường đồng',tray:'Khay máy'}
const layers={parts:'#526078',silkscreen:'#afbdc9',soldermask:'#16815d',PCB:'#677b90',copper:'#c78439'}
const rows={lid:'lid',panel:'panel',pcb:'chip',tray:'openbox'}
const defaults=()=>({mode:'open',lid:false,tray:true,panel:true,pcb:true,parts:true,copper:true,PCB:true,silkscreen:true,soldermask:true,plane:-1,spread:0,wires:true,wire:null,ghost:false,part:null,net:null})
let s=defaults(),scene,wiring=false,auto=false,angle='iso',toastTimer,pan=false
const delay=msg=>{clearTimeout(toastTimer);$('notice').textContent=msg;$('notice').hidden=false;toastTimer=setTimeout(()=>$('notice').hidden=true,2600)}
function spin(v){
 auto=v;scene?.auto(v);pressed($('auto'),v);$('auto').innerHTML=svg(v?'pause':'play');$('auto').title=v?'Dừng xoay':'Tự xoay (Space)'
}
function setPan(v){pan=v;scene.pan(v);pressed($('pan'),v);pressed($('orbit'),!v)}
function render(refit=false){
 s.mode=s.spread?'apart':!s.panel&&!s.tray&&!s.lid?'board':s.tray&&s.panel&&s.pcb?s.lid?'whole':'open':''
 scene.update(s)
 for(const b of all('[data-mode]'))pressed(b,b.dataset.mode===s.mode)
 for(const e of all('.row')){
   const k=e.dataset.layer,on=k==='wires'?s.wires&&s.parts&&s.pcb&&(s.tray||s.panel):s[k]
   e.classList.toggle('off',!on)
   const b=e.querySelector('.eye')
   b.innerHTML=svg(on?'eye':'off')
   b.title=(on?'Ẩn ':'Hiện ')+names[k]
   b.setAttribute('aria-label',b.title)
 }
 $('children').hidden=!s.pcb
 $('planes').hidden=!s.copper
 for(const b of all('#planes button'))pressed(b,+b.dataset.layer===s.plane)
 $('spread').value=s.spread;$('pct').value=s.spread+'%'
 $('spread').style.background='linear-gradient(to right,#00786e '+s.spread+'%,#dce4eb '+s.spread+'%)'
 $('ghost').disabled=!(s.lid||s.tray||s.panel)
 pressed($('ghost'),s.ghost)
 $('size').innerHTML=svg('ruler')+(s.tray||s.lid||s.panel?'210 × 146 × 82 mm':'140 × 90 × 1,6 mm')
 $('loom').classList.toggle('selected',!!s.wire||!!wiring)
 if(!s.part&&!s.net&&!wiring&&!s.wire)$('detail').hidden=true
 if(refit)scene.fit()
}
function mode(k){
 spin(false)
 wiring=false;s=defaults();s.mode=k
 if(k==='whole')s.lid=true
 if(k==='apart'){s.lid=true;s.spread=100}
 if(k==='board')s.panel=s.tray=false
 render()
 scene.view('iso')
 if(mobile.matches)fold(true)
}
function toggle(k){
 const v=!s[k]
 if(Object.hasOwn(rows,k)&&!v&&!Object.keys(rows).some(z=>z!==k&&s[z]))return delay('Giữ lại ít nhất một cụm để quan sát.')
 if(Object.hasOwn(layers,k)&&!v&&!Object.keys(layers).some(z=>z!==k&&s[z]))return delay('Giữ lại ít nhất một lớp của PCB.')
 s[k]=v
 if(s.wire||wiring){wiring=false;s.wire=null}
 if(k==='pcb'||k==='parts'||k==='copper'||(s.part&&scene.group(s.part)===k)){s.part=null;s.net=null}
 render(k==='lid'&&v||s.mode==='board')
}
function row(k,parent,ic){
 const div=document.createElement('div')
 div.className='row';div.dataset.layer=k;parent.append(div)
 const b=button(div,names[k],()=>toggle(k),'rowname',ic)
 if(!ic)b.style.setProperty('--tone',layers[k])
 button(div,'',()=>toggle(k),'eye','eye')
}
for(const [k,ic] of Object.entries(rows)){
 row(k,$('list'),ic)
 if(k==='pcb'){
  const sub=document.createElement('div');sub.id='children';$('list').append(sub)
  for(const k of Object.keys(layers))row(k,sub)
  const p=document.createElement('div');p.id='planes';sub.append(p)
  for(const [i,label] of ['Tất cả','F','In1','In2','B'].entries()){
    const b=button(p,label,()=>{
      s.plane=i-1
      if(s.plane>=0){wiring=false;s.wire=null;s.parts=s.soldermask=s.silkscreen=s.PCB=false;s.part=null}
      else s.parts=s.soldermask=s.silkscreen=s.PCB=true
      render()
    })
    b.dataset.layer=i-1
    b.title=['Đủ các lớp','Đồng mặt trên','GND bên trong 1','GND bên trong 2','Đồng mặt dưới'][i]
  }
 }
}
function prepareWires(){
 s.wires=s.pcb=s.parts=s.panel=s.tray=true
 if(!s.ghost)s.lid=false
 if(s.plane!==-1){s.plane=-1;s.copper=s.PCB=s.soldermask=s.silkscreen=true}
 s.part=s.net=null
}
function openWires(group='J4',fit=false){
 const wasBoard=s.mode==='board'
 prepareWires();s.wire=null;wiring=group
 select()
 if(wasBoard||fit)scene.loomView()
}
function chooseWire(id,zoom=false){
 prepareWires()
 wiring=false;s.wire=id
 select()
 if(zoom)scene.focus()
}
$('wiring').onclick=()=>openWires('J4',true)
$('wireEye').onclick=()=>{
 const enabled=s.wires&&s.pcb&&s.parts&&(s.tray||s.panel)
 if(!enabled){
   if(!s.pcb||!s.parts||!s.tray&&!s.panel)return openWires('J4',true)
   s.wires=true
 }else s.wires=false
 s.wire=null;wiring=false;render()
}
function harnessDetails(){
 const w=wires[s.wire],plug=w?.plug||wiring
 $('title').textContent=w?w.id+' · '+w.color:'Đấu dây trong máy'
 $('about').textContent=w?w.label+' · '+Math.round(scene.length(w.id))+' mm dây lộ khi lắp':plug+' · '+branches[plug]+' · Chọn dây để xem hai đầu.'
 const el=$('pins'),tools=$('wireActions')
 const tabs=document.createElement('div');tabs.className='wireTabs';el.append(tabs)
 for(const j of Object.keys(branches)){
   const tab=button(tabs,j,()=>openWires(j,true))
   tab.title=branches[j];pressed(tab,j===plug)
 }
 for(const x of Object.values(wires).filter(x=>x.plug===plug)){
   const b=button(el,x.id+'  ·  '+x.label,()=>chooseWire(x.id,true),'lead')
   b.style.setProperty('--wire','#'+x.hex.toString(16).padStart(6,'0'))
   b.title=x.color+' · '+clean(x.net);pressed(b,x===w)
 }
 if(w){
   const current=el.querySelector('.lead[aria-pressed=true]')
   el.scrollTop=current.offsetTop-el.offsetTop-42
   button(tools,'Tô mạch '+clean(w.net),()=>{route(w.net);scene.focus()},'','trace')
 }else button(tools,'Xem giắc '+plug,()=>{pick(plug);scene.focus()},'','chip')
}
function detail(){
 const id=s.part,net=s.net
 const el=$('detail'),pins=$('pins')
 el.hidden=!id&&!net&&!wiring&&!s.wire
 if(el.hidden)return
 pins.replaceChildren()
 $('wireActions').replaceChildren()
 $('focus').hidden=!!wiring
 el.classList.toggle('wiring',!!wiring||!!s.wire)
 if(wiring||s.wire)return harnessDetails()
 const title=$('title'),about=$('about')
 if(net){
   const n=nets[net]
   title.textContent=clean(net)
   const length=n.paths.reduce((t,[x,z,a,b])=>t+Math.hypot(x-a,z-b),0)
   about.textContent=length.toFixed(2).replace('.',',')+' mm đường mạch · '+n.vias.length+' via'+(n.planes.length?' · Có vùng đổ đồng':'')
   const unique=new Set(n.pads.map(p=>p[10]+'.'+p[11]))
   for(const p of unique)if(Object.hasOwn(parts,p.split('.')[0]))button(pins,p,()=>pick(p.split('.')[0]))
   for(const w of Object.values(wires).filter(x=>x.net===net))button($('wireActions'),w.id+' · '+w.label,()=>chooseWire(w.id,true),'','cable')
 }else if(Object.hasOwn(parts,id)){
   title.textContent=id+' · '+parts[id].value
   if(Object.hasOwn(branches,id))button($('wireActions'),'Xem dây '+id,()=>openWires(id,true),'','cable')
   about.textContent=parts[id].footprint.replaceAll('_',' ')
   const contacts=new Map()
   for(const [name,n] of Object.entries(nets))for(const p of n.pads)if(p[10]===id)contacts.set(p[11],name)
   for(const [p,name] of [...contacts].sort((a,b)=>+a[0]-b[0]))button(pins,p+' · '+clean(name),()=>route(name))
 }else{
   title.textContent=labels[id];about.textContent=names[scene.group(id)]+' · LV10 S3'
   const connection=Object.values(wires).find(w=>w.target===id||({HI:'HIBody',LO:'LOBody',OutputKey:'OutputBody',Dial:'EC11',Lever:'Arm',LCD:'TFT'})[id]===w.target)
   if(connection)button($('wireActions'),'Xem dây '+connection.plug,()=>openWires(connection.plug,true),'','cable')
 }
}
function select(){
 spin(false);hover()
 $('query').value='';$('results').hidden=true;$('query').blur()
 if(mobile.matches)fold(true)
 render();detail()
}
function pick(id){
 if(Object.hasOwn(wires,id))return chooseWire(id)
 s.wire=null;wiring=false
 s.net=null;s.part=id
 if(id&&Object.hasOwn(parts,id)){
   s.pcb=s.parts=true
   if(!s.ghost)s.lid=false
 }
 select()
}
function route(n){
 wiring=false;s.wire=null
 s.net=n;s.part=null;s.pcb=s.copper=true;s.plane=-1
 if(!s.ghost)s.lid=false
 select()
}
function hover(id,e){
 const t=$('tip');t.hidden=!id
 if(!id)return
 t.textContent=wires[id]?id+' · '+wires[id].label:labels[id]||id+' · '+parts[id]?.value
 t.style.left=Math.max(2,Math.min(e.clientX+15,innerWidth-t.offsetWidth-9))+'px'
 t.style.top=Math.min(e.clientY+13,innerHeight-t.offsetHeight-9)+'px'
}
const choices=[
 ...Object.values(wires).map(w=>({id:w.id,label:w.id,value:w.label,wire:true,hint:'Dây '+w.color})),
 ...Object.entries(parts).map(([id,p])=>({id,label:id,value:p.value,hint:p.footprint})),
 ...Object.keys(nets).map(id=>({id,label:clean(id),value:'Tín hiệu',net:true})),
 ...Object.entries(labels).map(([id,label])=>({id,label,value:'Cơ khí'}))
]
const norm=s=>s.toUpperCase().normalize('NFD').replace(/\p{M}/gu,'').replaceAll('Đ','D')
let selected=0
function search(){
 const r=$('results'),q=norm($('query').value.trim())
 const rank=x=>norm(x.label)===q?0:norm(x.label).startsWith(q)?1:2
 const data=q?choices.filter(c=>norm([c.id,c.label,c.value,c.hint].join(' ')).includes(q)).sort((a,b)=>rank(a)-rank(b)||a.label.localeCompare(b.label,'vi',{numeric:true})):choices.filter(c=>['U6','U2','/OUT_HI','/V_DRV','/DAC_SCK','J7','Dial'].includes(c.id))
 r.replaceChildren();r.hidden=false;selected=0
 for(const c of data){
  const b=button(r,c.label,()=>{
   if(c.wire)return chooseWire(c.id,true)
   if(c.net)route(c.id)
   else {
     if(Object.hasOwn(labels,c.id))s[scene.group(c.id)]=true
     pick(c.id)
   }
   requestAnimationFrame(()=>scene.focus())
  },'',c.wire?'cable':c.net?'trace':Object.hasOwn(parts,c.id)?'chip':'cube')
  const sm=document.createElement('small');sm.textContent=c.value;b.append(sm)
 }
 if(!data.length)r.textContent='Không có kết quả'
 else r.firstChild.className='current'
}
$('query').oninput=search
$('query').onfocus=search
$('query').onkeydown=e=>{
 const buttons=all('#results button')
 if(e.key==='Escape'){$('results').hidden=true;$('query').blur()}
 if(!buttons.length)return
 if(e.key==='Enter')buttons[selected].click()
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){
  e.preventDefault()
  buttons[selected].className=''
  selected=(selected+(e.key==='ArrowDown'?1:-1)+buttons.length)%buttons.length
  buttons[selected].className='current';buttons[selected].scrollIntoView({block:'nearest'})
 }
}
document.addEventListener('pointerdown',e=>{
 if(!e.target.closest('#find'))$('results').hidden=true
 if(!e.target.closest('#compass'))$('angles').hidden=true
 if(mobile.matches&&!e.target.closest('aside,#showMenu'))fold(true)
})
function direction(key){angle=key;$('direction').textContent=angles[key]}
for(const [k,v] of Object.entries(angles))button($('angles'),v,()=>{$('angles').hidden=true;scene.view(k)})
$('angle').onclick=()=>{$('angles').hidden=!$('angles').hidden;$('angle').setAttribute('aria-expanded',String(!$('angles').hidden))}
for(const b of all('[data-mode]'))b.onclick=()=>mode(b.dataset.mode)
$('reset').onclick=()=>{setPan(false);mode('open');if(location.hash)history.replaceState(null,'',location.href.split('#')[0])}
$('ghost').onclick=()=>{s.ghost=!s.ghost;render()}
$('spread').oninput=e=>{
 s.spread=+e.target.value
 if(s.spread&&s.mode!=='apart'){s.tray=s.panel=s.pcb=true;s.lid=!wiring&&!s.wire}
 s.mode=s.spread?'apart':s.lid?'whole':'open'
 render(true)
}
$('plus').onclick=()=>scene.zoom(.8)
$('minus').onclick=()=>scene.zoom(1.25)
$('auto').onclick=()=>spin(!auto)
$('pan').onclick=()=>setPan(true)
$('orbit').onclick=()=>setPan(false)
$('fit').onclick=()=>scene.fit()
$('close').onclick=()=>pick(null)
$('focus').onclick=()=>scene.focus()
$('info').onclick=()=>$('guide').showModal()
$('snap').onclick=()=>{
 const a=document.createElement('a');a.href=scene.screenshot();a.download='LV10-S3.png';a.click()
}
$('full').hidden=!document.fullscreenEnabled
$('full').onclick=async()=>{
 try{await(document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen())}
 catch{delay('Trình duyệt chưa cho phép toàn màn hình.')}
}
document.onfullscreenchange=()=>{$('full').innerHTML=svg(document.fullscreenElement?'collapse':'expand')}
for(const b of all('[data-dismiss]'))b.onclick=()=>b.closest('dialog').close()
function makeLink(){
 const code=btoa(JSON.stringify([{...s,branch:wiring},scene.camera(),angle])).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'')
 return location.href.split('#')[0]+'#v='+code
}
function restore(){
 const short=location.hash.slice(1)
 if(short==='wires'){
    mode('open');openWires('J4',true);return true
 }
 if(short.startsWith('wire=')&&Object.hasOwn(wires,short.slice(5))){
   mode('open');s.spread=22;chooseWire(short.slice(5),true);return true
 }
 if(['whole','open','apart','board'].includes(short)){mode(short);return true}
 if(short.startsWith('net=')){
   const key=Object.keys(nets).find(k=>clean(k)===short.slice(4))
   if(key){mode('board');scene.view('top');route(key);scene.focus();return true}
 }
 if(short.startsWith('part=')&&Object.hasOwn(parts,short.slice(5))){
   mode('board');pick(short.slice(5));scene.focus();return true
 }
 if(!location.hash.startsWith('#v='))return false
 try{
  const [raw,v,key]=JSON.parse(atob(location.hash.slice(3,1800).replaceAll('-','+').replaceAll('_','/')))
  if(!Array.isArray(v)||v.length!==7||!v.every(x=>Number.isFinite(x)&&Math.abs(x)<1e5)||v[6]<=0||v[6]>15||!Object.hasOwn(angles,key))throw Error()
  const next=defaults()
  for(const k in next)if(typeof next[k]==='boolean'&&typeof raw[k]==='boolean')next[k]=raw[k]
  if(!Object.keys(rows).some(k=>next[k]))throw Error()
  if(Number.isInteger(raw.spread)&&raw.spread>=0&&raw.spread<=100)next.spread=raw.spread
  if([-1,0,1,2,3].includes(raw.plane))next.plane=raw.plane
  if(['','open','whole','apart','board'].includes(raw.mode))next.mode=raw.mode
  if(typeof raw.part==='string'&&(Object.hasOwn(parts,raw.part)||Object.hasOwn(labels,raw.part)))next.part=raw.part
  if(typeof raw.net==='string'&&Object.hasOwn(nets,raw.net))next.net=raw.net
  if(typeof raw.wire==='string'&&Object.hasOwn(wires,raw.wire))next.wire=raw.wire
  wiring=typeof raw.branch==='string'&&Object.hasOwn(branches,raw.branch)?raw.branch:false
  s=next;spin(false);render();detail();direction(key);scene.restore(v)
  return true
 }catch{delay('Góc nhìn không hợp lệ. Đã mở cấu hình mặc định.');return false}
}
$('share').onclick=()=>{
 spin(false)
 const local=location.protocol==='file:'
 $('url').hidden=$('copy').hidden=local
 if(local)$('shareHint').textContent='Bạn đang xem ngoại tuyến. Có thể gửi tệp HTML này hoặc mở bản trực tuyến để sao chép góc nhìn.'
 else $('url').value=makeLink()
 $('shareBox').showModal()
}
$('copy').onclick=async()=>{
 const input=$('url');input.select()
 try{await navigator.clipboard.writeText(input.value)}
 catch{if(!document.execCommand('copy')){$('shareHint').textContent='Chọn liên kết và sao chép thủ công.';return}}
 $('shareBox').close();delay('Đã sao chép liên kết góc nhìn')
}
document.onkeydown=e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,textarea')||document.querySelector('dialog[open]')||!scene)return
 switch(e.key.toLowerCase()){
  case '/':e.preventDefault();fold(false);$('query').focus();break
  case 'escape':pick(null);$('angles').hidden=true;break
  case 'r':scene.fit();break
  case 'f':$('full').click();break
  case ' ':if(!e.target.matches('button')){e.preventDefault();spin(!auto)}break
 }
}
async function start(){
 document.body.inert=true
 scene=await createScene(payload,pick,direction,()=>spin(false),hover)
 payload.board.data=payload.blob=null
 document.body.inert=false
 if(!restore())mode('open')
 window.addEventListener('hashchange',()=>{if(!restore())mode('open')})
 $('loading').hidden=true;document.body.dataset.ready='true'
}
start().catch(e=>{
 document.body.inert=false
 $('loading').textContent='Không thể dựng mô hình. Kiểm tra WebGL 2 và mở lại bằng Chrome, Edge hoặc Safari mới.'
 console.error(e)
})
