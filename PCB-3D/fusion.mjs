/** Compile the shareable assembly from both local viewers. Publish ONLY the static index. */
import { build } from 'esbuild'
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { gzipSync,gunzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>readFileSync(p,'utf8')
const path='../LV10_S3/07_3D/'
const [source]=JSON.parse(read(path+'PCB-3D.html').match(/id="catalog">(.+?)<\/script>/)[1])
const {parts,nets,data,layers,width,height}=source
assert.equal(source.digest,createHash('sha256').update(readFileSync('../LV10_S3/01_KiCad/LV10_S3.kicad_pcb')).digest('hex'))
assert.equal(Object.keys(parts).length,135)
assert.equal(layers,4)
const assembly=read(path+'Case/Lap-rap-3D.html')
const packed=JSON.parse(assembly.match(/id="data" type="application\/json">(.+?)<\/script>/)[1])
const raw=gunzipSync(Buffer.from(packed.blob,'base64'))
// Eliminate the static STEP proxy, replaced in the scene by the full KiCad model.
const shell=[],blocks=[]
let offset=0
for(const part of packed.metadata){
 const end=offset+4*(2*part.vertices+part.count)
 if(!part.name.startsWith('PCB_')){
   blocks.push(raw.subarray(offset,end))
   shell.push(part)
 }
 offset=end
}
assert.equal(offset,raw.length)
assert.equal(shell.length,25)
const payload={board:{parts,nets,layers,width,height,data},shell,blob:gzipSync(Buffer.concat(blocks),{level:9}).toString('base64')}
const font='node_modules/@fontsource-variable/inter/'
const fonts=read(font+'index.css').split(/\/\*.*?\*\//).filter(s=>/inter-(latin|vietnamese)-wght/.test(s))
 .join('').replace(/url\(\.\/([^)]+)\)/g,(_,f)=>'url(data:font/woff2;base64,'+readFileSync(font+f,'base64')+')')
const js=await build({absWorkingDir:process.cwd(),entryPoints:['fusion.js'],bundle:true,write:false,minify:true,target:'es2022',legalComments:'none'})
const html=read('fusion.html')
 .replace('/*css*/',()=>fonts+read('fusion.css'))
 .replace('/*data*/',()=>JSON.stringify(payload).replaceAll('<','\\u003c'))
 .replace('/*js*/',()=>js.outputFiles[0].text.replaceAll('</script>', '<\\/script>'))
 .replace('<!--licenses-->',()=> '<!--\n'+read('node_modules/three/LICENSE')+'\n'+read(font+'LICENSE')+'\n-->')
assert(!/[A-Z]:[\\/]Users[\\/]/i.test(html))
writeFileSync(path+'May-3D.html',html)
const dist='../sites/lv10-explorer/dist/'
mkdirSync(dist,{recursive:true})
writeFileSync(dist+'index.html',html)
console.log('LV10 S3 /',shell.length,'mechanical parts +',Object.keys(parts).length,'components +',Object.keys(nets).length,'nets /',Buffer.byteLength(html),'bytes')
