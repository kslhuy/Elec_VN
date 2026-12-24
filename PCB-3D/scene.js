import * as T from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { loadModel } from './model.js'

const V = T.Vector3, Q = T.Quaternion
const X = new V(1,0,0), Y = new V(0,1,0), Z = new V(0,0,1)
const axis = (v, a) => new Q().setFromAxisAngle(v,a)
const poses = {
  iso: axis(Y,.36).multiply(axis(X,-.84)),
  top: axis(X,-Math.PI/2),
  bottom: axis(Y,Math.PI).multiply(axis(X,Math.PI/2)),
  edge: new Q()
}

function makeShadow() {
  const c = document.createElement('canvas')
  c.width = 1024
  c.height = 680
  const ctx = c.getContext('2d')
  ctx.filter = 'blur(26px)'
  ctx.fillStyle = '#1d3346'
  ctx.fillRect(115,93,794,494)
  const mat = new T.MeshBasicMaterial({ map:new T.CanvasTexture(c), side:T.DoubleSide, transparent:true, depthWrite:false })
  const plane = new T.Mesh(new T.PlaneGeometry(1,1), mat)
  plane.rotation.x = -Math.PI/2
  plane.renderOrder = -1
  return plane
}

// A soft contact shadow at the board surface, fading as parts are lifted.
function contactMap(parts, board) {
  const c = document.createElement('canvas')
  const pixels = 8
  c.width = board.width*pixels
  c.height = board.height*pixels
  const ctx = c.getContext('2d')
  ctx.fillStyle = '#08161c'
  ctx.filter = 'blur(6px)'
  for (const part of parts.values()) {
    for (const child of part.children) {
      const box = new T.Box3().setFromObject(child)
      if (box.min.y > 4) continue
      const size = box.getSize(new V())
      ctx.fillRect(c.width/2 + box.min.x*pixels, c.height/2 + box.min.z*pixels, size.x*pixels, size.z*pixels)
    }
  }
  return new T.CanvasTexture(c)
}

function drawAxes(canvas, orientation) {
  const ctx = canvas.getContext('2d')
  ctx.clearRect(0,0,180,180)
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.font = 'bold 21px Arial'
  const axes = [[X,'X','#e55a5e'],[Z.clone().negate(),'Y','#19a36b'],[Y,'Z','#3880ef']]
    .map(([v,text,color]) => ({ v:v.clone().applyQuaternion(orientation), text, color }))
    .sort((a,b) => a.v.z-b.v.z)
  const labels = []
  for (const {v,text,color} of axes) {
    let x = 90 + 70*v.x, y = 90 - 70*v.y
    for (const other of labels) {
      const dx = x - other.x, dy = y - other.y, d = Math.hypot(dx,dy)
      if (d < 39) {
        x = other.x + 39*(d ? dx/d : 1)
        y = other.y + 39*(d ? dy/d : 0)
      }
    }
    x = T.MathUtils.clamp(x,18,162)
    y = T.MathUtils.clamp(y,18,162)
    labels.push({x,y})
    ctx.strokeStyle = ctx.fillStyle = color
    ctx.lineWidth = 4
    ctx.beginPath()
    ctx.moveTo(90,90)
    ctx.lineTo(x,y)
    ctx.stroke()
    ctx.beginPath()
    ctx.arc(x,y,17,0,Math.PI*2)
    ctx.fill()
    ctx.fillStyle = 'white'
    ctx.fillText(text,x,y+1)
  }
  if (axes.every(a => Math.abs(a.v.z) < .94)) {
    ctx.fillStyle = '#66788d'
    ctx.beginPath()
    ctx.arc(90,90,6,0,Math.PI*2)
    ctx.fill()
  }
}

export function createViewer(canvas, events) {
  const renderer = new T.WebGLRenderer({ canvas, antialias:true, alpha:true })
  const scene = new T.Scene()
  const camera = new T.OrthographicCamera(-1,1,1,-1,1,900)
  const room = new RoomEnvironment()
  const pmrem = new T.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(room,.04).texture
  scene.environmentIntensity = .36
  room.dispose()
  pmrem.dispose()
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate = false
  const key = new T.DirectionalLight(0xfffaf4,2.05)
  key.position.set(-70,145,40)
  key.castShadow = true
  key.shadow.mapSize.set(2048,2048)
  Object.assign(key.shadow.camera,{left:-104,right:104,top:104,bottom:-104,near:20,far:330})
  key.shadow.normalBias = .07
  key.shadow.bias = -.00018
  const rim = new T.DirectionalLight(0xdceaff,.83)
  rim.position.set(50,30,-85)
  const underside = new T.DirectionalLight(0xffffff,1.8)
  underside.position.set(-30,-110,20)
  const shadow = makeShadow()
  const contacts = new T.Mesh(new T.PlaneGeometry(1,1),
    new T.MeshBasicMaterial({ transparent:true, depthWrite:false }))
  contacts.rotation.x = -Math.PI/2
  contacts.position.y = .84
  contacts.renderOrder = 2
  scene.add(key, rim, underside, new T.HemisphereLight(0xf4faff,0xe3edff,.32),shadow,contacts)

  const target = new V(), orientation = poses.iso.clone()
  const axes = document.getElementById('axes')
  const scale = document.getElementById('scale')
  const ray = new T.Raycaster()
  let model, w, h, zoom = 1, homeZoom = 1, tween, frame, lastTime, spin = false
  let fitted = true, lastLift = 0
  let highlighted = [], pickable = []
  const schedule = () => { if (!frame) frame = requestAnimationFrame(draw) }

  function draw(now) {
    frame = null
    if (!model) return
    if (tween) {
      const t = Math.min(1, (now-tween.start) / 380)
      const a = t*t*(3-2*t)
      orientation.slerpQuaternions(tween.from,tween.to,a)
      target.lerpVectors(tween.before,tween.after,a)
      zoom = T.MathUtils.lerp(tween.old,tween.zoom,a)
      if (t >= 1) tween = null
    }
    if (spin && !tween) orientation.premultiply(axis(Y,Math.min((now-lastTime)/1000,.06)*.36))
    lastTime = now
    paint()
    if (tween || spin) schedule()
  }
  function paint() {
    camera.quaternion.copy(orientation)
    camera.position.set(0,0,420).applyQuaternion(orientation).add(target)
    camera.zoom = zoom
    camera.updateProjectionMatrix()
    const elevation = Z.clone().applyQuaternion(orientation).y
    const overlap = !fitted || spin
    canvas.parentElement.classList.toggle('free',overlap)
    shadow.position.y = elevation > 0 ? -6 : 6
    shadow.material.opacity = .32 * Math.min(1,Math.abs(elevation)*2)
    renderer.render(scene,camera)
    drawAxes(axes,orientation.clone().invert())
    const step = [0.1,.2,.5,1,2,5,10,20,50,100,200,500].find(n => n*zoom >= 45) || 500
    scale.firstElementChild.textContent = step.toLocaleString('vi-VN') + ' mm'
    scale.lastElementChild.style.width = step*zoom + 'px'
  }

  // Project the per-mesh bounds into the chosen camera, including tall parts.
  function bounds(group, q) {
    const inv = new T.Matrix4().makeRotationFromQuaternion(q.clone().invert())
    const box = new T.Box3(), m = new T.Matrix4()
    group.traverseVisible(obj => {
      if (!obj.isMesh) return
      m.multiplyMatrices(inv,obj.matrixWorld)
      box.union(obj.geometry.boundingBox.clone().applyMatrix4(m))
    })
    if (box.isEmpty()) return null
    return { center:box.getCenter(new V()).applyQuaternion(q), size:box.getSize(new V()) }
  }
  function move(q, point, level, animate) {
    if (animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      tween = { start:performance.now(), from:orientation.clone(), to:q.clone(), before:target.clone(),
        after:point, old:zoom, zoom:level }
    } else {
      tween = null
      orientation.copy(q)
      target.copy(point)
      zoom = level
    }
    schedule()
  }
  function setSpin(state) {
    if (spin === state) return
    spin = state
    events.spin(state)
    if (spin) {
      tween = null
      setView('iso')
      lastTime = performance.now()
      schedule()
    }
  }
  function setView(name) {
    events.view(name)
  }
  function fit(name, animate = true) {
    if (!model) return
    setSpin(false)
    const q = (poses[name] || orientation).clone()
    if (name) setView(name)
    const box = bounds(model.root,q)
    if (!box) return
    fitted = true
    const small = w <= 680
    const spaceX = small ? w*.89 : Math.min(w*.845,w-137)
    const spaceY = Math.max(h*.44,h-(h<=560 ? 120 : small ? 185 : h<780 ? 244 : 278))
    homeZoom = Math.min(spaceX/box.size.x,spaceY/box.size.y)
    const center = box.center
    if (h<=560) center.addScaledVector(Y.clone().applyQuaternion(q),-10/homeZoom)
    move(q,center,homeZoom,animate)
  }

  function resize() {
    const rect = canvas.getBoundingClientRect()
    w = rect.width
    h = rect.height
    if (!w || !h) return
    renderer.setPixelRatio(Math.min(2, Math.max(1.35, devicePixelRatio)))
    renderer.setSize(w,h,false)
    Object.assign(camera,{ left:-w/2, right:w/2, top:h/2, bottom:-h/2 })
    fit(null,false)
  }
  new ResizeObserver(resize).observe(canvas)
  resize()

  function select(ref) {
    for (const { obj, original } of highlighted) {
      for (const mat of obj.material) mat.dispose()
      obj.material = original
    }
    highlighted = []
    model?.parts.get(ref)?.traverse(obj => {
      if (!obj.isMesh) return
      highlighted.push({obj, original:obj.material})
      obj.material = obj.material.map(mat => {
        const clone = mat.clone()
        clone.emissive.set(0x166bff)
        clone.emissiveIntensity = .86
        return clone
      })
    })
    schedule()
  }
  function focus(ref,trace=false) {
    const group = trace ? model?.trace : model?.parts.get(ref)
    if (!group?.visible) return
    if (trace && !group.children.length) return
    setSpin(false)
    fitted = false
    const q = trace ? poses.top : Z.clone().applyQuaternion(orientation).y < .35 ? poses.iso : orientation
    if (trace) setView('top')
    if (q === poses.iso) setView('iso')
    const {center,size} = bounds(group,q)
    const level = trace ? Math.min(homeZoom*12,w*.72/size.x,h*.5/size.y)
      : Math.min(homeZoom*13, Math.max(homeZoom*1.6, Math.min(w*.45/size.x,h*.4/size.y)))
    move(q,center,level,true)
  }
  function display(flags, offset) {
    if (!model) return
    model.display(flags,offset)
    pickable = []
    model.root.traverseVisible(o => {
      if (o.isMesh && !o.material.transparent) pickable.push(o)
    })
    shadow.visible = flags.PCB && model.surfaces.get('PCB').some(o => o.visible)
    contacts.visible = flags.parts && flags.PCB && offset < 5
    contacts.material.opacity = .55/(1+offset)
    if (fitted && lastLift !== offset && !spin) fit(null,false)
    lastLift = offset
    renderer.shadowMap.needsUpdate = true
    schedule()
  }
  function show(bytes, board, flags, offset) {
    select(null)
    const next = loadModel(bytes, board)
    if (model) {
      scene.remove(model.root)
      model.dispose()
    }
    model = next
    scene.add(model.root)
    shadow.scale.set(board.width*1.31,board.height*1.4,1)
    contacts.scale.set(board.width,board.height,1)
    contacts.material.map?.dispose()
    contacts.material.map = contactMap(model.parts, board)
    display(flags,offset)
    fit('iso',false)
  }

  const screenVector = (x,y) => new V(x,-y,0).applyQuaternion(orientation)
  function zoomBy(factor, x = w/2, y = h/2) {
    tween = null
    fitted = false
    const next = T.MathUtils.clamp(zoom*factor,homeZoom*.22,homeZoom*28)
    target.addScaledVector(screenVector(x-w/2,y-h/2),1/zoom-1/next)
    zoom = next
    schedule()
  }
  const local = e => {
    const rect = canvas.getBoundingClientRect()
    return new T.Vector2(e.clientX-rect.left,e.clientY-rect.top)
  }
  function pick(p) {
    if (!model) return
    ray.setFromCamera({ x:p.x*2/w-1, y:1-p.y*2/h },camera)
    return ray.intersectObjects(pickable,false)[0]?.object.userData.ref
  }
  const pointers = new Map()
  let start, dragged, hoverFrame
  function hideHover() {
    cancelAnimationFrame(hoverFrame)
    canvas.style.cursor = ''
    events.hover(null)
  }
  canvas.addEventListener('pointerdown', e => {
    hideHover()
    canvas.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,local(e))
    start = local(e)
    dragged = pointers.size > 1 || e.button !== 0
    tween = null
    setSpin(false)
  })
  canvas.addEventListener('pointermove', e => {
    const pos = local(e), prev = pointers.get(e.pointerId)
    if (!prev) {
      if (e.pointerType !== 'mouse' || spin) return
      cancelAnimationFrame(hoverFrame)
      hoverFrame = requestAnimationFrame(() => {
        const ref = pick(pos)
        canvas.style.cursor = ref ? 'pointer' : ''
        events.hover(ref,Math.max(5,Math.min(w-172,pos.x+13)), Math.max(5,pos.y-37))
      })
      return
    }
    if (!dragged && pos.distanceTo(start)<4) return
    dragged = true
    fitted = false
    pointers.set(e.pointerId,pos)
    const delta = pos.clone().sub(prev)
    if (pointers.size > 1) {
      const other = [...pointers].find(([id]) => id!==e.pointerId)[1]
      const center = pos.clone().add(other).multiplyScalar(.5)
      zoomBy(pos.distanceTo(other)/Math.max(1,prev.distanceTo(other)),center.x,center.y)
      target.addScaledVector(screenVector(delta.x,delta.y),-.5/zoom)
    } else if (e.buttons & 6 || e.shiftKey) {
      target.addScaledVector(screenVector(delta.x,delta.y),-1/zoom)
    } else {
      const rate = 3.6/Math.max(360,Math.min(w,h))
      orientation.multiply(axis(Y,-delta.x*rate)).multiply(axis(X,-delta.y*rate)).normalize()
      setView('iso')
    }
    schedule()
  })
  canvas.addEventListener('pointerup',e => {
    pointers.delete(e.pointerId)
    if (!dragged && !pointers.size) events.choose(pick(local(e)))
  })
  canvas.addEventListener('lostpointercapture',e => pointers.delete(e.pointerId))
  canvas.addEventListener('pointerleave',hideHover)
  canvas.addEventListener('dblclick',e => {
    const ref = pick(local(e))
    if (ref) focus(ref)
    else fit()
  })
  canvas.addEventListener('wheel',e => {
    e.preventDefault()
    hideHover()
    const pos = local(e)
    zoomBy(Math.exp(-e.deltaY*(e.deltaMode ? .045 : .00155)),pos.x,pos.y)
  },{passive:false})
  canvas.addEventListener('contextmenu',e => e.preventDefault())
  function snapshot() {
    if (!model) return
    paint()
    return new Promise(resolve => canvas.toBlob(resolve,'image/png'))
  }
  return { show, display, select, focus, fit, zoomBy, snapshot, toggleSpin:() => setSpin(!spin) }
}
