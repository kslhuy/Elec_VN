/** LV10 S3 internal loom. X right / Y toward rear / Z up in assembly mm.
 * PCB origins use pad locations in the KiCad netlist. Panel tabs are nominal.
 * Each path begins at the insulation exit, not below the PCB. */
import * as T from 'three'

const V=T.Vector3
const palette={
 red:['Đỏ',0xd82518],black:['Đen',0x171c28],brown:['Nâu',0x905239],
 orange:['Cam',0xff7719],yellow:['Vàng',0xffc50c],green:['Lục',0x099762],
 blue:['Lam',0x165bd2],white:['Trắng',0xf1eee3],purple:['Tím',0x9353dc],
 gray:['Xám',0x8b9db4],cyan:['Xanh ngọc',0x00aebd]
}
export const branches={
 J1:'Nguồn DC',J4:'Màn hình TFT',J6:'Công tắc ARM',J7:'Cọc HI / LO',J8:'EC11 và OUTPUT'
}
const mapping={
 J1:[['Net-(D4-A)','red','Jack DC · tâm +','Power'],['GND','black','Jack DC · vỏ −','Power']],
 J4:[['+3V3','red','TFT · VCC'],['GND','black','TFT · GND'],['/TFT_CS_N','orange','TFT · CS'],
     ['/TFT_RST_N','yellow','TFT · RESET'],['/TFT_DC','green','TFT · DC'],['/TFT_MOSI','blue','TFT · MOSI'],
     ['/TFT_SCK','purple','TFT · SCK'],['+3V3','white','TFT · LED']],
 J6:[['+5V','orange','ARM · tiếp điểm 1','Arm'],['/K3_COIL_P','white','ARM · tiếp điểm 2','Arm']],
 J7:[['/OUT_HI','red','Cọc đỏ · HI','HIBody'],['GND','black','Cọc đen · LO','LOBody']],
 J8:[['GND','black','EC11 · C','EC11'],['/ENC_A','cyan','EC11 · A','EC11'],['/ENC_B','yellow','EC11 · B','EC11'],
     ['/ENC_SW','purple','EC11 · SW','EC11'],['/OUT_KEY','green','OUTPUT · NO','OutputBody'],['GND','gray','OUTPUT · COM','OutputBody']]
}
const wires={}
for(const [plug,rows] of Object.entries(mapping))rows.forEach(([net,key,label,target='TFT'],i)=>{
 const id=plug+'.'+(i+1), [color,hex]=palette[key]
 wires[id]={id,plug,net,color,hex,label,target}
})
wires['EC11.C']={id:'EC11.C',plug:'J8',net:'GND',color:'Đen',hex:0x171c28,label:'EC11 · C đến SW chung',target:'EC11'}
export {wires}

export function buildPaths(nets){
 const pads={}
 for(const [key,n] of Object.entries(nets))for(const p of n.pads){
   const id=p[10]+'.'+p[11]
   if(!Object.hasOwn(wires,id))continue
   if(key!==wires[id].net)throw Error('Sai chân '+id)
   pads[id]=[105+p[0],86-p[1]]
 }
 const result=[]
 for(const w of Object.values(wires)){
  const {id,plug}=w
  const i=Number(id.slice(-1))-1
  const [x,y]=id==='EC11.C'?[0,0]:pads[id]
  let pts,radius=.63
  if(plug==='J1'){
    // Rear screw terminals. Preserve the screwdriver corridor over the screws.
    radius=.91
    pts=[[x,y+6.9,21.34],[x,135,21.34],[x,138,23.5],[x,138.9,28.5],
      [x+1.8,135.5,33.5],[x+3,126,36.5],[x+3,115,36],[x+2,107,39.5],
      [x+1,106,46],[x+1,111.5,49.8],[x+1,116,49]]
  }else if(plug==='J4'){
    // Eight insulated conductors, gradually roll the row for the display pin strip.
    const k=i-3.5,z=43+k*2.54
    pts=[[x,y,30.5],[x,y,36],[x-.6,y-1-k*.4,42+k*.7],[x-4,47-k*1.1,51+k*1.5],
      [44+k*1.55,45-k*1.9,55+k*1.45],[35+k*.42,43-k*1.85,51.5+k*2.24],
      [29,39.5,44+k*2.54],[28,34,z],[28,27.5,z]]
  }else if(plug==='J6'){
    const k=i-.5
    radius=.69
    pts=[[x,y,30.5],[x,y,35],[x+1,107,40+k*2.4],[169,102+k,43+k*1.9],
      [176+k*1.8,91,43.5+k],[178+k*1.85,70,42],[174+k*2.8,56-k*1.8,40-k*1.2],
      [163,51-k*2,39-k*1.25],[144,50-k*2,39-k],[133+k*1.3,49-k*2.4,35-k],
      [125+k*4,43,27],[125+k*4,39,19],[125+k*4,37,16],[125+k*4,35,16]]
  }else if(plug==='J7'){
    radius=.76
    // Short paired output below the digital harness, then fan out to two posts.
    pts=[[x,y-6.9,21.34],[x,37,21.34],[x,31,20.4-i*1.3],[x+1,26+i*2,16.3-i*1.3],
      [151+i*1.5,24+i*2.5,12+i*.45],[155,26+i*.5,10+i*2.6],
      [159,30-i*1.6,11+i*2.5],
      ...(!i?[[161.7,38.6,13],[163,41.2,19],[163,39,24],[163,33.4,24]]:
        [[164,30,13],[170,32,9.6],[179,36,10],[185,41,15],[185,40,23],[185,33.4,24]])]
  }else if(id==='EC11.C'){
    pts=[[126,27.6,40],[126,32,40],[126.5,35.7,42],[129,37,46],[130,35,51],[130,31,52],[130,27.6,52]]
  }else{
    const k=i-2.5
    pts=[[x,y,30.5],[x,y,36.4],[x+1,116,43+k*.4],[60+k*2.12,108+k*.6,49+k*.7],
      [67+k*1.7,94+k,48+k*.7],[73+k*1.5,80+k,44+k*.62],
      [81+k*1.14,67+k*1.5,43+k*.65],[94+k*.8,58+k*1.84,45.5+k*.72]]
    if(i<4){
      const u=[124.1,120,130,120][i],z=[40,40,40,52][i]
      pts.push([105+k*.9,53+k*1.7,46+k*1.8],[111+k*.85,48+k,47+k*3.15],[u,38,z+1],[u,32,z],[u,27.6,z])
    }else{
      const u=174+(i-4.5)*6
      pts.push([113,58+k*1.8,51+k],[134,60+k*1.9,55+k],[154,57+k*2,59+k],
        [u-4,53+k*1.4,59],[u,46,57],[u,40,57],[u,36.6,57])
    }
  }
  // Rounded B-spline through control polygons. Preserve insertion tangents.
  const ctrl=pts.map(p=>new V(...p))
  const line=[ctrl[0]]
  for(let j=1;j<ctrl.length-1;j++){
    for(let k=0;k<5;k++){
      const t=k/5
      line.push(ctrl[j-1].clone().lerp(ctrl[j],(1+t)/2).lerp(ctrl[j].clone().lerp(ctrl[j+1],t/2),t))
    }
  }
  line.push(ctrl.at(-1).clone().lerp(ctrl.at(-2),.5),ctrl.at(-1))
  for(let iter=0;iter<24;iter++){
    const last=line.slice()
    for(let k=1;k<line.length-1;k++)line[k]=last[k-1].clone().lerp(last[k+1],.5).lerp(last[k],.38)
  }
  const curve=new T.CatmullRomCurve3(line)
  curve.arcLengthDivisions=500
  const length=curve.getLength()
  result.push({...w,curve,radius,length})
 }
 return result
}

// Connector solids and sleeves share the same parametric end coordinates as the wires.
// Box dimensions are XYZ. Cylinders run along the indicated axis.
export function fittings(w){
 const result=[]
 const [x,y,z]=w.curve.points[0].toArray()
 const [u,v,t]=w.curve.points.at(-1).toArray()
 const dark=0x1b2029,brass=0xbf8b42,metal=0xa4acb4
 const add=(type,side,c,p,d)=>result.push({type,side,c,p,d})
 if(w.id!=='EC11.C'){
   if(w.plug==='J7'||w.plug==='J1'){
     const dir=w.plug==='J7'?-1:1
     add('y',0,metal,[x,y-dir*3.8,z],[.62,4.7])
     add('y',0,w.hex,[x,y-dir*1.15,z],[1.05,2.32])
     add('y',0,dark,[x,y-dir*.18,z],[1.08,.36])
   }else{
     add('box',0,dark,[x,y,25.32],[2.51,2.5,10.36])
     add('box',0,0x2b3038,[x,y,29.04],[2.47,2.82,1.35])
     add('z',0,0x10131a,[x,y,30.51],[.92,.2])
     for(const side of [1,-1])add('box',0,brass,[x,y+side*1.258,26.2],[.85,.025,1.5])
     if(w.id.endsWith('.1'))add('box',0,0xeeeeee,[x,y-1.427,29.04],[1,.04,.56])
   }
 }
 if(w.plug==='J4'){
   add('box',1,0x171e26,[u,18.52,t],[2.75,2.04,2.51])
   add('box',1,0x292e37,[u,23.52,t],[2.52,7.96,2.49])
   add('y',1,dark,[u,v,t],[.9,.24])
   add('box',1,brass,[u+1.27,24,t],[.04,1.36,.82])
 }else{
   const a=w.id==='EC11.C'?[x,y,z]:null
   if(a)add('box',1,brass,[125.05,21.2,40],[3,1.6,1.1])
   const base={J1:123,J7:28.4,J6:28.4,J8:w.target==='EC11'?20.4:30.4}[w.plug]
   for(const [px,py,pz] of [[u,v,t],...(a?[a]:[])]){
     const len=Math.abs(py-base),sign=Math.sign(py-base)
     const r=w.plug==='J7'?1.21:w.plug==='J1'?1.3:w.target==='EC11'?.87:1.02
     add('y',1,brass,[px,base+sign*len*.24,pz],[r*.63,len*.48])
     add('y',1,dark,[px,py-sign*len*.34,pz],[r,len*.68])
     add('y',1,w.hex,[px,py-sign*.92,pz],[r+.05,.76])
     if(w.plug==='J7'){
       add('y',1,brass,[px,base+.55,pz],[4.1,1.1])
       add('y',1,metal,[px,base+1.5,pz],[2.35,1])
     }
   }
 }
 return result
}

// Exploded positions are illustrative. Keep both ends attached, including
// the detached rear jack, and recompute circular sections along the new path.
export function makeLoom(nets,rise=93,pull=85){
 const root=new T.Group(), leads=new Map(),targets=[]
 const paths=buildPaths(nets)
 const group=()=>new T.Group()
 let prevGap=-1
 for(const w of paths){
   const bundle=group(),ends=[group(),group()]
   bundle.name=w.id
   root.add(bundle);bundle.add(...ends)
   function mesh(geo,c,parent){
     const metal=c===0xbf8b42||c===0xa4acb4
     const mat=new T.MeshStandardMaterial({color:c,roughness:metal?.33:.54,metalness:metal?.66:.035})
     mat.userData.color=c
     const o=new T.Mesh(geo,mat)
     o.userData.id=w.id
     o.castShadow=o.receiveShadow=true
     parent.add(o);targets.push(o)
     return o
   }
   for(const {type,side,c,p,d} of fittings(w)){
     const geo=type==='box'?new T.BoxGeometry(...d):new T.CylinderGeometry(d[0],d[0],d[1],16)
     if(type==='z')geo.rotateX(Math.PI/2)
     mesh(geo,c,ends[side]).position.set(...p)
   }
   const count=Math.max(48,Math.ceil(w.length*.94))
   const tube=mesh(new T.TubeGeometry(w.curve,count,w.radius,12),w.hex,bundle)
   const edge=new T.Mesh(tube.geometry,new T.ShaderMaterial({
     vertexShader:`void main(){
       gl_Position=projectionMatrix*modelViewMatrix*vec4(position+.20*normal,1.0);
     }`,
     fragmentShader:`void main(){gl_FragColor=vec4(.06,.93,.80,1.0);}`,
     side:T.BackSide
   }))
   edge.visible=false
   bundle.add(edge)
   const rest=w.curve.getSpacedPoints(count)
   leads.set(w.id,{w,tube,edge,bundle,ends,rest,count})
 }
 function update(s,gap){
   const enabled=s.wires&&s.pcb&&s.parts
   root.visible=enabled
   for(const {w,tube,edge,bundle,ends,rest,count} of leads.values()){
     const rear=w.plug==='J1'
     bundle.visible=enabled&&(rear?s.tray:s.panel)
     if(prevGap!==gap){
       ends[0].position.z=gap*rise
       ends[1].position.set(0,gap*(rear?31:-pull),rear?gap*rise:0)
       if(prevGap!==-1||gap){
         const curve=!gap?w.curve:new T.CatmullRomCurve3(rest.map((p,j)=>{
           const t=w.id==='EC11.C'?1:T.MathUtils.smoothstep(j/count,.13,.87)
           return p.clone().addScaledVector(ends[0].position,1-t).addScaledVector(ends[1].position,t)
         }))
         tube.geometry.dispose()
         tube.geometry=new T.TubeGeometry(curve,count,w.radius,12)
       }
     }
     const on=s.wire? s.wire===w.id : s.net? s.net===w.net :
       s.part&&(w.plug===s.part||w.target===s.part)
     edge.geometry=tube.geometry
     edge.visible=!!(on&&(s.wire||s.net))
     const fade=!!s.wire&&!on
     bundle.traverse(o=>{
       if(!o.isMesh||o===edge)return
       const m=o.material
       m.color.set(m.userData.color)
       if(fade)m.color.multiplyScalar(.28)
       m.emissive.set(on?(o===tube?w.hex:0x18bfa4):0x000000)
       m.emissiveIntensity=on?.33:0
     })
   }
   prevGap=gap
 }
 return {root,targets,leads,update}
}
