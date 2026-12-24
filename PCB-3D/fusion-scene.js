import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { unpack,loadModel } from './model.js'
import { makeLoom } from './loom.js'
const V=T.Vector3
const unit=(...v)=>new V(...v).normalize()
const dirs={iso:[.54,-1,.8],top:[0,-.00001,1],bottom:[0,-.00001,-1],front:[0,-1,0],back:[0,1,0],left:[-1,0,0],right:[1,0,0]}
export const angles={iso:'Phối cảnh',front:'Mặt trước',back:'Mặt sau',top:'Mặt trên',bottom:'Mặt dưới',left:'Bên trái',right:'Bên phải'}
export const labels={Cover:'Nắp trên',Tray:'Khay máy',Front:'Tấm mặt trước',TFT:'Module TFT',LCD:'Màn hình LCD',EC11:'Encoder EC11',EncoderShaft:'Trục EC11',Dial:'Núm chỉnh',DialIndex:'Chỉ thị núm',Output:'Viền OUTPUT',OutputKey:'Nút OUTPUT',OutputBody:'Thân nút OUTPUT',Arm:'Công tắc ARM',ArmNut:'Đai ốc ARM',Lever:'Cần gạt ARM',Power:'Jack nguồn',PowerNut:'Đai ốc nguồn',HI:'Cọc HI',LO:'Cọc LO',HIBody:'Thân cọc HI',LOBody:'Thân cọc LO'}
for(let i=0;i<4;i++)labels['ScreenScrew'+i]='Vít màn hình '+(i+1)
const keyFor=name=>name==='Cover'?'lid':name==='Tray'||name.startsWith('Power')?'tray':'panel'

function decal(group,w,h,x,y,z,paint){
 const canvas=document.createElement('canvas')
 canvas.width=w*12; canvas.height=h*12
 const ctx=canvas.getContext('2d');ctx.scale(12,12);paint(ctx)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
 const o=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}))
 o.rotation.x=Math.PI/2;o.position.set(x,y,z);o.userData.ink=true
 group.add(o)
}
function printPanel(panel){
 decal(panel,210,82,105,2.13,41,c=>{
  function txt(s,x,z,h=3){c.font='bold '+h+'px Arial';c.textAlign='center';c.fillText(s,x,82-z)}
  c.fillStyle='#53f4d3';txt('LV10  S3',26,71.5,5.2)
  c.fillStyle='#edf6fc';txt('VOLTAGE    SOURCE',70,71.5,3.35)
  txt('DC ±10 V    /    AC 10 V RMS',59,10,3.3)
  txt('ADJUST',125,71.5,3.5);txt('PUSH TO SELECT',125,24,2.7)
  txt('SAFE',112,15);txt('ARM',138,15);txt('OUTPUT',174,71.5,3.5)
  txt('HOLD ON   /   TAP OFF',174,43,2.5)
  txt('HI',163,33);txt('LO',185,33);txt('HIGH Z   ≥ 1 MΩ',174,10,2.7)
  c.strokeStyle='#c9dde9';c.lineWidth=.44;c.translate(125,36)
  for(let i=-13;i<=13;i++){c.save();c.rotate(i*Math.PI/18);c.beginPath();c.moveTo(0,-17);c.lineTo(0,i%3?-18:-19.5);c.stroke();c.restore()}
 })
 decal(panel,57.6,43.2,59,2.4,41,c=>{
  c.fillStyle='#051621';c.fillRect(0,0,58,44)
  const rows=[' AC   440 Hz   ×1   OFF','+3.000000 V',' MARK    STEP 1mV',' TONE  HzSTEP 1Hz',' REF --    MON --',' DUT --        --']
  c.fillStyle='#10394e';c.fillRect(0,0,58,7)
  rows.forEach((line,i)=>{c.font='bold '+(i===1?7.3:3.7)+'px Consolas,monospace';c.fillStyle=['#e7f7ff','#55f0db','#ffcb67','#ffcb67','#deeaf0','#deeaf0'][i];c.fillText(line,1.1,i*7.2+5.6)})
 })
 decal(panel,10,10,174,-3.55,57,c=>{
   c.strokeStyle='white';c.lineWidth=.72;c.lineCap='round';c.beginPath();c.arc(5,5,3.45,-.95,Math.PI+.95);c.stroke()
   c.beginPath();c.moveTo(5,1.25);c.lineTo(5,4.7);c.stroke()
 })
}
function shadow(){
 const canvas=document.createElement('canvas')
 canvas.width=900; canvas.height=690
 const c=canvas.getContext('2d')
 c.fillStyle='#162c43';c.filter='blur(38px)';c.fillRect(133,126,634,438)
 const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),opacity:.22,transparent:true,depthWrite:false}))
 m.renderOrder=-4;return m
}
function compass(el,cam,onView){
 const context=el.getContext('2d')
 let faces=[],hover=null
 const point=e=>{const b=el.getBoundingClientRect();return [248*(e.clientX-b.left)/b.width,238*(e.clientY-b.top)/b.height]}
 const hit=e=>faces.find(f=>context.isPointInPath(f.path,...point(e)))?.key
 el.onclick=e=>onView(hit(e)||'iso')
 el.onpointermove=e=>{hover=hit(e);draw()}
 el.onpointerleave=()=>{hover=null;draw()}
 function draw(){
  const inv=cam.quaternion.clone().invert()
  const project=v=>{v.applyQuaternion(inv);return [124+v.x*68,119-v.y*68]}
  context.clearRect(0,0,248,238)
  context.lineWidth=2.3;context.strokeStyle='#8397ad';context.lineJoin='round'
  faces=[]
  for(const [key,title] of Object.entries({top:'TRÊN',front:'TRƯỚC',bottom:'DƯỚI',back:'SAU',right:'PHẢI',left:'TRÁI'})){
    const normal=unit(...dirs[key])
    const shade=normal.clone().applyQuaternion(inv).z
    if(shade<.0001)continue
    const up=key==='top'?new V(0,1,0):key==='bottom'?new V(0,-1,0):new V(0,0,1)
    const right=new V().crossVectors(up,normal)
    const corner=(a,b)=>project(normal.clone().addScaledVector(right,a).addScaledVector(up,b))
    const p=corner(-1,1),q=corner(1,1),r=corner(-1,-1)
    const path=new Path2D();path.moveTo(...p);path.lineTo(...q);path.lineTo(...corner(1,-1));path.lineTo(...r);path.closePath()
    context.fillStyle=hover===key?'#aff0dc':(key==='top'?'#fff':key==='right'||key==='left'?'#cad7e4':'#e6edf5')
    context.fill(path);context.stroke(path);faces.push({key,path})
    if(shade<.23)continue
    context.save()
    context.transform((q[0]-p[0])/136,(q[1]-p[1])/136,(r[0]-p[0])/136,(r[1]-p[1])/136,...p)
    context.font='bold 26px Arial';context.textAlign='center';context.fillStyle='#334b65';context.fillText(title,68,78)
    context.restore()
  }
 }
 return draw
}
export async function createScene(payload,onPick,onDirection,onMove,hover){
 const canvas=document.getElementById('view')
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(26,1,1,5000)
 const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'})
 renderer.setPixelRatio(Math.min(devicePixelRatio,2))
 camera.up.set(0,0,1);camera.position.set(310,-395,440)
 const controls=new OrbitControls(camera,canvas)
 controls.minDistance=9;controls.maxDistance=3300
 controls.zoomToCursor=true;controls.screenSpacePanning=true;controls.autoRotateSpeed=1.1
 const pm=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
 scene.environment=pm.fromScene(room,.04).texture;scene.environmentIntensity=.55
 pm.dispose();room.dispose()
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 scene.add(new T.HemisphereLight(0xf1f7ff,0xb5c6d8,.94))
 for(const [x,y,z,i] of [[-120,-270,600,2.42],[150,220,120,1.18],[-200,120,-80,.65]]){
   const light=new T.DirectionalLight(0xfffcf6,i);light.position.set(x,y,z);scene.add(light)
   if(z===600){
     light.castShadow=true;light.target.position.set(105,70,28);scene.add(light.target)
     light.shadow.mapSize.set(innerWidth<800?1024:2048,innerWidth<800?1024:2048)
     Object.assign(light.shadow.camera,{left:-166,right:166,top:254,bottom:-175,near:310,far:1050})
     light.shadow.camera.updateProjectionMatrix()
     light.shadow.bias=-.00048;light.shadow.normalBias=.28
   }
 }
 const groups={tray:new T.Group(),lid:new T.Group(),panel:new T.Group(),pcb:new T.Group()}
 const shade=shadow()
 scene.add(...Object.values(groups),shade)
 const [shell,glb]=await Promise.all([unpack(payload.blob),unpack(payload.board.data)])
 const board=loadModel(glb,payload.board)
 const loom=makeLoom(payload.board.nets)
 scene.add(loom.root)
 const pieces=new Map(),targets=[...loom.targets]
 let off=0
 function array(Type,len){const a=new Type(shell,off,len);off+=4*len;return a}
 for(const {name,vertices,count,rgb} of payload.shell){
   const g=new T.BufferGeometry()
   g.setAttribute('position',new T.BufferAttribute(array(Float32Array,vertices),3))
   g.setAttribute('normal',new T.BufferAttribute(array(Float32Array,vertices),3))
   g.setIndex(new T.BufferAttribute(array(Uint32Array,count),1))
   const steel=/^Screen|^Dial$|Nut|^Lever|^Output$/.test(name)
   const m=new T.MeshStandardMaterial({color:new T.Color(...rgb),side:T.DoubleSide,metalness:steel?.72:.11,roughness:steel?.31:.69})
   m.forceSinglePass=true
   const part=new T.Mesh(g,m)
   part.receiveShadow=true;part.castShadow=true
   part.userData.id=name;part.name=name
   groups[keyFor(name)].add(part);pieces.set(name,part);targets.push(part)
 }
 printPanel(groups.panel)
 // The substrate centroid of the KiCad model is the origin. Map +Y up
 // to enclosure +Z up and +Z (toward the front edge) to enclosure -Y.
 const datum=new T.Group();datum.add(board.root)
 datum.rotation.x=Math.PI/2
 const solid=board.surfaces.get('PCB')[0]
 const bounds=new T.Box3().setFromObject(solid)
 datum.position.set(105,86,16-bounds.min.y)
 groups.pcb.add(datum);groups.pcb.updateMatrixWorld(true)
 const located=new T.Box3().setFromObject(solid)
 for(const [a,b] of [[located.min.x,35],[located.max.x,175],[located.min.y,41],[located.max.y,131],[located.min.z,16]]){
   if(Math.abs(a-b)>.01)throw Error('Sai vị trí đế PCB '+a+' / '+b)
 }
 canvas.dataset.alignment='ok'
 for(const [ref,part] of board.parts){
   pieces.set(ref,part)
   part.traverse(o=>{if(o.isMesh){o.userData.id=ref;targets.push(o)}})
 }
 // An opaque substrate occludes components on the opposite side.
 targets.push(...board.surfaces.get('PCB'))
 let active=[],flags,frameId=0,last=0,previous,pose='iso'
 const cube=compass(document.getElementById('cube'),camera,view)
 function draw(){
   shade.visible=camera.position.z>shade.position.z && (groups.tray.visible||groups.pcb.visible)
   renderer.render(scene,camera);cube()
 }
 function request(){if(!frameId)frameId=requestAnimationFrame(t=>{
   frameId=0
   if(controls.autoRotate){controls.update(Math.min(.08,(t-last)/1000));last=t;request()}
   draw()
 })}
 controls.addEventListener('change',request)
 controls.addEventListener('start',()=>{onMove();previous=camera.position.clone().sub(controls.target).normalize()})
 controls.addEventListener('end',()=>{
   if(previous?.distanceTo(camera.position.clone().sub(controls.target).normalize())>.002){pose='iso';onDirection(pose)}
 })
 function clearTint(){
   for(const [o,old] of active){for(const m of [o.material].flat())m.dispose();o.material=old}
   active=[]
 }
 function tint(id){
   clearTint()
   pieces.get(id)?.traverse(o=>{
     if(!o.isMesh)return
     active.push([o,o.material])
     const copy=m=>{const a=m.clone();a.emissive.set('#009c88');a.emissiveIntensity=.85;return a}
     o.material=Array.isArray(o.material)?o.material.map(copy):copy(o.material)
   })
 }
 function update(s){
   flags=s
   clearTint()
   for(const [id,g] of Object.entries(groups))g.visible=s[id]
   const gap=s.spread/100
   groups.lid.position.set(0,60*gap,160*gap)
   groups.panel.position.y=-85*gap
   groups.pcb.position.z=93*gap
   for(const [name,part] of pieces){
     if(name.startsWith('Power'))part.position.set(0,31*gap,93*gap)
     if(!Object.hasOwn(labels,name))continue
     const transparent=s.ghost && ['Tray','Cover','Front'].includes(name)
     const m=part.material
     part.castShadow=!transparent
     m.transparent=transparent;m.opacity=transparent?.17:1;m.depthWrite=!transparent
     part.renderOrder=transparent?3:0
   }
   groups.panel.children.filter(o=>o.userData.ink).forEach(o=>o.visible=!s.ghost)
   board.display(s,0)
   loom.update(s,gap)
   canvas.dataset.leads=[...loom.leads.values()].filter(l=>l.bundle.visible).length
   tint(s.part)
   const base=s.tray?[105,73,-.4,300,229]:[105,86,groups.pcb.position.z+7,203,142]
   shade.position.set(...base.slice(0,3));shade.scale.set(base[3],base[4],1)
   scene.updateMatrixWorld(true)
   renderer.shadowMap.needsUpdate=true
   request()
 }
 function frame(target,vector,inspection=false){
   scene.updateMatrixWorld(true)
   const box=new T.Box3()
   function add(g){
     g?.traverseVisible(o=>{
       if(!o.isMesh||o.userData.ink)return
       if(!o.geometry.boundingBox)o.geometry.computeBoundingBox()
       box.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld))
     })
   }
   if(target)add(target)
   else Object.values(groups).forEach(add)
   if(box.isEmpty())return
   const center=box.getCenter(new V())
   const dir=vector||camera.position.clone().sub(controls.target).normalize()
   camera.position.copy(center).addScaledVector(dir,500)
   camera.lookAt(center)
   const q=camera.quaternion.clone().invert()
   const f=Math.tan(camera.fov*Math.PI/360)
   const e=box.getSize(new V()).multiplyScalar(.5)
   let dist=0
   const detail=target||inspection
   const marginX=detail&&innerWidth>880?.64:.90, marginY=target?.63:inspection&&innerWidth<=880?.44:Math.min(.86,Math.max(.54,1-142/canvas.clientHeight))
   for(const x of [-e.x,e.x])for(const y of [-e.y,e.y])for(const z of [-e.z,e.z]){
     const v=new V(x,y,z).applyQuaternion(q)
     dist=Math.max(dist,v.z+Math.max(Math.abs(v.x)/(f*camera.aspect*marginX),Math.abs(v.y)/(f*marginY)))
   }
   dist=T.MathUtils.clamp(dist,22,3200)
   const shiftX=detail&&innerWidth>880&&canvas.clientWidth>600?.28:0
   const shiftY=detail&&innerWidth<=880?.39:.07
   center.add(new V(-shiftX*dist*f*camera.aspect,-shiftY*dist*f,0).applyQuaternion(camera.quaternion))
   controls.target.copy(center)
   camera.position.copy(center).addScaledVector(dir,dist)
   controls.update();request()
 }
 function view(key){
   onMove()
   pose=key;onDirection(key)
   const a=key==='iso'?(flags.spread?[.72,-1,.68]:flags.lid?[.55,-1,.57]:flags.tray?[.45,-1,1.04]:[.38,-1,1.47]):dirs[key]
   frame(null,unit(...a))
 }
 function resize(){
   const ratio=camera.aspect
   camera.aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight)
   camera.updateProjectionMatrix()
   renderer.setSize(canvas.clientWidth,canvas.clientHeight,false)
   if(flags&&Math.abs(camera.aspect-ratio)>.03)frame()
   request()
 }
 new ResizeObserver(resize).observe(canvas)
 resize()
 const ray=new T.Raycaster()
 function pick(e){
   const b=canvas.getBoundingClientRect()
   ray.setFromCamera(new T.Vector2(2*(e.clientX-b.left)/b.width-1,1-2*(e.clientY-b.top)/b.height),camera)
   const hit=ray.intersectObjects(targets.filter(o=>{
     if(flags.ghost&&['Tray','Cover','Front'].includes(o.name))return false
     for(let p=o;p;p=p.parent)if(!p.visible)return false
     return true
   }),false)[0]
   return hit?.object.userData.id||null
 }
 let start=null,hoverFrame=0
 canvas.addEventListener('pointerdown',e=>{start=e.isPrimary&&e.button===0?e:null;hover()})
 canvas.addEventListener('pointerup',e=>{
   if(start&&e.pointerId===start.pointerId&&Math.hypot(e.clientX-start.clientX,e.clientY-start.clientY)<5)onPick(pick(e))
   start=null
 })
 canvas.addEventListener('pointermove',e=>{
   if(e.buttons||e.pointerType!=='mouse'||controls.autoRotate||hoverFrame)return
   hoverFrame=requestAnimationFrame(()=>{hoverFrame=0;hover(pick(e),e)})
 })
 canvas.addEventListener('pointerleave',()=>{cancelAnimationFrame(hoverFrame);hoverFrame=0;hover()})
 return {
   view,update,fit:()=>frame(),loomView:()=>{
     onDirection('iso')
     frame(null,unit(.10,-.38,1),true)
   },focus:()=>{
     if(flags.wire){
       onDirection('iso')
       const {bundle,w}=loom.leads.get(flags.wire)
       const axis={J1:[-.5,-.45,1],J4:[-.55,.48,1],J6:[.5,-.2,1],J7:[-.65,-.20,1],J8:[.6,.45,1]}
       frame(bundle,unit(...axis[w.plug]))
       return
     }
     const internal=flags.net||board.parts.has(flags.part)
     const covered=groups.tray.visible||groups.panel.visible||groups.lid.visible
     if(internal&&covered){
       onDirection('iso')
       frame(flags.net?board.trace:pieces.get(flags.part),unit(.18,-.36,1))
     }else frame(flags.net?board.trace:pieces.get(flags.part))
   },
   pan:yes=>{controls.mouseButtons.LEFT=yes?T.MOUSE.PAN:T.MOUSE.ROTATE;controls.touches.ONE=yes?T.TOUCH.PAN:T.TOUCH.ROTATE;canvas.style.cursor=yes?'move':'grab'},
   auto:yes=>{controls.autoRotate=yes;last=performance.now();if(yes){onDirection('iso');request()}},
   zoom:amount=>{
     const delta=camera.position.clone().sub(controls.target).multiplyScalar(amount)
     camera.position.copy(controls.target).add(delta);controls.update();request()
   },
   screenshot:()=>{draw();return canvas.toDataURL('image/png')},
   camera:()=>[...camera.position.toArray(),...controls.target.toArray(),camera.aspect].map(x=>+x.toFixed(4)),
   restore:v=>{
     camera.position.fromArray(v);controls.target.fromArray(v,3)
     if(camera.aspect<v[6])camera.position.sub(controls.target).multiplyScalar(v[6]/camera.aspect).add(controls.target)
     controls.update();request()
   },
   length:id=>loom.leads.get(id)?.w.length,
   group:keyFor
 }
}
