import * as THREE from 'three'
import { makeTrace } from './traces.js'

export async function unpack(data) {
  const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(data)
    : Uint8Array.from(atob(data), c => c.charCodeAt(0))
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
}

// KiCad 10 exports thousands of tiny triangle sets, one per CAD face.
// Combine faces of each mesh by material, retaining separate part transforms.
function readMesh(gltf, binary, mesh, copperLayers) {
  const attr = id => {
    const a = gltf.accessors[id]
    const v = gltf.bufferViews[a.bufferView]
    const offset = binary.byteOffset + (v.byteOffset || 0) + (a.byteOffset || 0)
    const Type = { 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }[a.componentType]
    if (v.byteStride && v.byteStride !== 12) throw Error('Unexpected GLB vertex stride')
    return new Type(binary.buffer, offset, a.count * (a.type === 'VEC3' ? 3 : 1))
  }
  const groups = new Map()
  let floats = 0, indices = 0
  // KiCad groups all the track and zone faces in one mesh. Its copper sheets
  // are separate solids at distinct heights, with no vias in this mesh.
  const heights = new Map()
  let levels
  if (copperLayers) {
    const y = face => gltf.accessors[face.attributes.POSITION]
    const tops = mesh.primitives.map(y).filter(a => a.max[1]-a.min[1] > .00001)
    // Half-micron midplanes such as 1527.5 µm may straddle integer
    // rounding boundaries in a float GLB. Quantize at 0.1 µm instead.
    levels = [...new Set(tops.map(a => Math.round((a.max[1]+a.min[1])*5e6)/10))].sort((a,b) => b-a)
    if (levels.length !== copperLayers) throw Error('Không xác định được các lớp đồng')
    for (const face of mesh.primitives) {
      const a = y(face), mid = (a.max[1]+a.min[1])*500000
      heights.set(face,levels.findIndex(n => Math.abs(mid-n)<25))
    }
  }
  for (const face of mesh.primitives) {
    floats += gltf.accessors[face.attributes.POSITION].count * 3
    indices += gltf.accessors[face.indices].count
    const key = copperLayers ? heights.get(face) : face.material
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key).push(face)
  }
  const geom = new THREE.BufferGeometry()
  const position = new Float32Array(floats), normal = new Float32Array(floats)
  const index = floats / 3 > 65535 ? new Uint32Array(indices) : new Uint16Array(indices)
  let vertex = 0, cursor = 0
  const slices = []
  for (const [key, faces] of groups) {
    const start = cursor
    for (const face of faces) {
      const p = attr(face.attributes.POSITION)
      position.set(p, vertex * 3)
      normal.set(attr(face.attributes.NORMAL), vertex * 3)
      for (const i of attr(face.indices)) index[cursor++] = i + vertex
      vertex += p.length / 3
    }
    geom.addGroup(start, cursor - start, geom.groups.length)
    if (copperLayers) slices[key] = { start, count:cursor-start, y:levels[key]/1000 }
  }
  geom.setAttribute('position', new THREE.BufferAttribute(position, 3))
  geom.setAttribute('normal', new THREE.BufferAttribute(normal, 3))
  geom.setIndex(new THREE.BufferAttribute(index, 1))
  geom.computeBoundingBox()
  return { geom, ids: [...groups.keys()], slices }
}

function partMaterial(base) {
  const color = new THREE.Color().fromArray(base)
  const metal = base[0] > 0.4
  return new THREE.MeshStandardMaterial({
    color, side: THREE.DoubleSide, metalness: metal ? .62 : .04, roughness: metal ? .39 : .72
  })
}

function surfaceMaterial(layer) {
  // The mask is translucent in KiCad. Tint the copper underneath, so the routes
  // remain visible through the green finish even with a large ground plane.
  const props = {
    PCB: { color: 0x163e35, roughness: .86 },
    pad: { color: 0xe6c079, metalness: .6, roughness: .32 },
    copper: { color: 0x168551, roughness: .65 },
    via: { color: 0xc7904e, metalness: .4 },
    soldermask: { color: 0x005438, transparent: true, opacity: .35, depthWrite: false, roughness: .72 },
    silkscreen: { color: 0xfafff7, roughness: .72 }
  }
  return new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, ...props[layer] })
}

export function loadModel(bytes, board) {
  const jsonLength = new DataView(bytes).getUint32(12, true)
  const gltf = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 20, jsonLength)))
  const binary = new Uint8Array(bytes, 28 + jsonLength)
  const root = new THREE.Group(), parts = new Map(), surfaces = new Map()
  const materials = gltf.materials.map(m => partMaterial(m.pbrMetallicRoughness.baseColorFactor))
  const create = (id, ref) => {
    const node = gltf.nodes[id]
    let obj
    if (node.mesh !== undefined) {
      const mesh = gltf.meshes[node.mesh]
      const layer = ref ? null : mesh.name.split('_').pop()
      const { geom, ids, slices } = readMesh(gltf, binary, mesh, layer === 'copper' && board.layers)
      obj = new THREE.Mesh(geom, ref ? ids.map(i => materials[i]) : surfaceMaterial(layer))
      obj.userData.slices = slices
      obj.castShadow = Boolean(ref)
      obj.receiveShadow = true
      obj.userData.ref = ref
      if (!ref) {
        if (!surfaces.has(layer)) surfaces.set(layer, [])
        surfaces.get(layer).push(obj)
      }
    } else {
      obj = new THREE.Group()
      for (const child of node.children) obj.add(create(child, ref))
    }
    if (node.rotation) obj.quaternion.fromArray(node.rotation)
    if (node.translation) obj.position.fromArray(node.translation)
    if (node.scale) obj.scale.fromArray(node.scale)
    return obj
  }
  for (const id of gltf.nodes[0].children) {
    const node = gltf.nodes[id]
    const ref = Object.hasOwn(board.parts, node.name) ? node.name : null
    const obj = create(id, ref)
    if (ref) {
      if (!parts.has(ref)) {
        parts.set(ref, new THREE.Group())
        root.add(parts.get(ref))
      }
      parts.get(ref).add(obj)
    } else root.add(obj)
  }
  root.scale.setScalar(1000) // glTF metres to PCB millimetres
  root.updateMatrixWorld(true)
  const center = new THREE.Box3().setFromObject(surfaces.get('PCB')[0]).getCenter(new THREE.Vector3())
  root.position.copy(center).negate()
  root.updateMatrixWorld(true)

  const levels=surfaces.get('copper')[0].userData.slices.map(slice=>slice.y-center.y)
  let trace, activeNet, activePlane
  function highlight(name,plane) {
    if (name===activeNet && plane===activePlane) return
    if(trace) {
      root.remove(trace)
      for (const mesh of trace.children) {
        mesh.geometry.dispose()
        mesh.material.dispose()
      }
      trace=null
    }
    activeNet=name
    activePlane=plane
    if(!name || !Object.hasOwn(board.nets,name))return
    trace=makeTrace(board.nets[name],levels,plane)
    trace.position.copy(center).multiplyScalar(.001)
    trace.scale.setScalar(.001)
    root.add(trace)
  }
  function display(flags, lift) {
    highlight(flags.copper ? flags.net : null, flags.plane)
    for (const obj of parts.values()) {
      obj.visible = flags.parts
      obj.position.y = lift / 1000
    }
    for (const [layer, meshes] of surfaces) {
      for (const mesh of meshes) {
        mesh.visible = flags[layer] ?? flags.copper
        if (layer === 'pad' || layer === 'via') mesh.visible = flags.copper && flags.plane < 0
        if (layer === 'copper') {
          const range = mesh.userData.slices[flags.plane]
          mesh.geometry.setDrawRange(range?.start ?? 0,range?.count ?? Infinity)
          mesh.material.color.set(flags.soldermask ? 0x168551 : 0xd6863c)
          mesh.material.metalness = flags.soldermask ? .05 : .45
        }
        if (layer === 'PCB') mesh.material.color.set(flags.soldermask ? 0x003524 : 0x374251)
      }
    }
    root.updateMatrixWorld(true)
  }
  function dispose() {
    const all = new Set(materials)
    root.traverse(obj => {
      if (obj.isMesh) {
        obj.geometry.dispose()
        for (const mat of [obj.material].flat()) all.add(mat)
      }
    })
    for (const mat of all) mat.dispose()
  }
  return { root, parts, surfaces, display, dispose, get trace() { return trace } }
}
