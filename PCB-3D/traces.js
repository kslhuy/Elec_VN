import * as T from 'three'

// Net highlighter in board-centred millimetres. Y is elevation, X/Z are KiCad X/Y.
// Copper levels come from the actual KiCad GLB, not an assumed symmetric stack.
export const traceColors=['#ffcc32','#ed79ff','#98ec64','#38e6ff']
export function layerColor(index,total) {
  return traceColors[index===total-1 ? 3 : index]
}

function roundedPath(w,h,r,path) {
  const a=w/2, b=h/2, k=Math.min(a,b,r)
  if(!k) return path.moveTo(-a,-b).lineTo(a,-b).lineTo(a,b).lineTo(-a,b).closePath()
  return path.moveTo(-a+k,-b).lineTo(a-k,-b)
    .absarc(a-k,-b+k,k,-Math.PI/2,0,false).lineTo(a,b-k)
    .absarc(a-k,b-k,k,0,Math.PI/2,false).lineTo(-a+k,b)
    .absarc(-a+k,b-k,k,Math.PI/2,Math.PI,false).lineTo(-a,-b+k)
    .absarc(-a+k,-b+k,k,Math.PI,1.5*Math.PI,false)
}

export function makeTrace(net, heights, plane) {
  const group=new T.Group()
  const chunks=new Map()
  const visible=i=>plane<0 || plane===i
  // Merge by material and draw priority. Only a few draw calls even on GND.
  function add(geo,color,priority) {
    const id=priority+color
    if(!chunks.has(id))chunks.set(id,{color,priority,vertices:[]})
    const vertices=chunks.get(id).vertices, p=geo.attributes.position, idx=geo.index
    for(let i=0;i<(idx?.count??p.count);i++){
      const j=idx?idx.getX(i):i
      vertices.push(p.getX(j),p.getY(j),p.getZ(j))
    }
    geo.dispose()
  }
  function face(x,z,w,h,r,rotation,level,dx,dz,color,priority) {
    const path=roundedPath(w,h,r,new T.Shape())
    if(dx && dz)path.holes.push(roundedPath(dx,dz,Math.min(dx,dz)/2,new T.Path()))
    const geo=new T.ShapeGeometry(path,5)
    geo.rotateZ(rotation).rotateX(Math.PI/2).translate(x,heights[level],z)
    add(geo,color,priority)
  }
  function pad(x,z,w,h,deg,r,dx,dz,a,b,color) {
    if(plane>=0 && (plane<a||plane>b))return
    const angle=-deg*Math.PI/180
    if(plane<0 && b!==a && dx && dz){
      const barrel=new T.CylinderGeometry(1,1,Math.abs(heights[a]-heights[b]),24,1,true)
      barrel.scale(dx/2,1,dz/2).rotateY(-angle).translate(x,(heights[a]+heights[b])/2,z)
      add(barrel,'#ffaa55',2)
    }
    for(const layer of new Set(plane<0?[a,b]:[plane])){
      face(x,z,w+.24,h+.24,r+.12,angle,layer,0,0,'#091d39',1)
      face(x,z,w,h,r,angle,layer,dx,dz,color,3)
      // Routed centre lines can terminate inside a plated hole. Mask them at
      // the drill, keeping vias and slotted through-hole pads easy to read.
      if(dx && dz)face(x,z,dx,dz,Math.min(dx,dz)/2,angle,layer,0,0,'#091d39',4)
    }
  }
  for(const [x,z,x1,z1,w,level] of net.paths){
    if(!visible(level))continue
    const len=Math.hypot(x1-x,z1-z), angle=Math.atan2(z1-z,x1-x)
    const route=(width,color,priority)=>face((x+x1)/2,(z+z1)/2,len+width,width,width/2,angle,level,0,0,color,priority)
    route(w+.25,'#091d39',1)
    route(w,layerColor(level,heights.length),2)
  }
  for(const [x,z,d,h,a,b] of net.vias)pad(x,z,d,d,0,d/2,h,h,a,b,'#ff76ad')
  for(const [x,z,w,h,angle,r,dx,dz,a,b] of net.pads)pad(x,z,w,h,angle,r,dx,dz,a,b,'#fff7d7')
  for(const {vertices,priority,color} of chunks.values()){
    if(!vertices.length)continue
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
    geo.computeBoundingBox()
    // Transparent pass gives a deliberate see-through highlight, including the far side.
    const mat=new T.MeshBasicMaterial({color,side:T.DoubleSide,transparent:true,depthTest:false,depthWrite:false})
    mat.forceSinglePass=true
    const mesh=new T.Mesh(geo,mat)
    mesh.renderOrder=priority+12
    group.add(mesh)
  }
  return group
}
