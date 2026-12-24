/** Build an offline assembly inspector from the CadQuery GLB without touching the original solids. */
import {build} from '../../../PCB-3D/node_modules/esbuild/lib/main.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const bytes=readFileSync('LV10_S3_Case.glb')
const offset=20+bytes.readUInt32LE(12)
const gltf=JSON.parse(bytes.toString('utf8',20,offset))
function accessor(id){
  const a=gltf.accessors[id],view=gltf.bufferViews[a.bufferView]
  const ctor=({5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
  const elements=a.count*(a.type==='VEC3'?3:1)
  return new ctor(bytes.buffer,bytes.byteOffset+offset+8+(view.byteOffset||0)+(a.byteOffset||0),elements)
}
const metadata=[],blocks=[]
for(const {name,mesh} of gltf.nodes.slice(1)){
  const faces=gltf.meshes[mesh].primitives
  const vertices=faces.reduce((n,f)=>n+accessor(f.attributes.POSITION).length,0)
  const count=faces.reduce((n,f)=>n+accessor(f.indices).length,0)
  const points=new Float32Array(vertices),normals=new Float32Array(vertices),indices=new Uint32Array(count)
  let vi=0,ii=0
  for(const f of faces){
    assert.equal(f.mode,4)
    const p=accessor(f.attributes.POSITION)
    points.set(p,vi)
    normals.set(accessor(f.attributes.NORMAL),vi)
    for(const id of accessor(f.indices))indices[ii++]=vi/3+id
    vi+=p.length
  }
  const rgb=gltf.materials[faces[0].material].pbrMetallicRoughness.baseColorFactor
  metadata.push({name,vertices,count,rgb})
  for(const arr of [points,normals,indices])blocks.push(Buffer.from(arr.buffer))
}
const [source]=JSON.parse(readFileSync('../PCB-3D.html','utf8').match(/id="catalog">(.+?)<\/script>/)[1])
const nets=Object.fromEntries(Object.entries(source.nets).map(([key,n])=>[key,{pads:n.pads.filter(p=>/^J[14678]$/.test(p[10]))}]).filter(([,n])=>n.pads.length))
const html=readFileSync('viewer-template.txt','utf8')
const js=await build({stdin:{contents:html.split('<script type="module">')[1].split('</script>')[0],resolveDir:process.cwd()},bundle:true,write:false,format:'iife',minify:true})
const fit=readFileSync('Fit.txt','utf8')
const license=readFileSync('../../../PCB-3D/node_modules/three/LICENSE','utf8')
const result=html.split('<script type="module">')[0].replace('BOARD_LABEL',fit.includes('LAYOUT ONLY')?'Tạm dùng bo trần danh định':'Bo từ mô hình STEP của KiCad')+
  '<!-- '+license+' -->\n<script id="data" type="application/json">'+JSON.stringify({metadata,nets,blob:gzipSync(Buffer.concat(blocks)).toString('base64')})+'</script>\n<script>'+js.outputFiles[0].text.replaceAll('</script>','<\\/script>')+'</script></body></html>'
writeFileSync('Lap-rap-3D.html',result)
console.log('3D viewer:',metadata.length,'parts,',result.length,'bytes')
