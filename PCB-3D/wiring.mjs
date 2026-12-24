/** Rebuild wire schedule and nominal harness for the CAD exporter. */
import {buildPaths,fittings} from './loom.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
process.chdir(fileURLToPath(new URL('../LV10_S3/',import.meta.url)))
const [board]=JSON.parse(readFileSync('07_3D/PCB-3D.html','utf8').match(/id="catalog">(.+?)<\/script>/)[1])
assert.equal(createHash('sha256').update(readFileSync('01_KiCad/LV10_S3.kicad_pcb')).digest('hex'),board.digest)
const pins=Object.fromEntries([...readFileSync('05_Kiem_tra/Pinout.txt','utf8').matchAll(/^(J[14678]\.\d+)\s+(\S+)/gm)].map(([,id,net])=>[id,net]))
const paths=buildPaths(board.nets)
assert.equal(Object.keys(pins).length,20)
assert.equal(paths.length,21)
const lines=['Chân đầu,Tín hiệu PCB,Màu,Điểm nối phía vỏ,Đoạn tự do khi lắp (mm),Đường kính giả định (mm)']
const near=[]
let margin=Infinity,pair
const data=paths.map(w=>{
 const {curve,...item}=w
 const net=w.net.replace(/^\//,'')
 if(w.id!=='EC11.C'){
   assert.equal(pins[w.id],net,w.id)
   delete pins[w.id]
 }else assert.equal(net,'GND')
 // Formula-like labels are treated as text by spreadsheet programs.
 lines.push([w.id,net.startsWith('+')?"'"+net:net,w.color,w.label,w.length.toFixed(1),(w.radius*2).toFixed(2)].join(','))
 const sample=curve.getSpacedPoints(Math.ceil(w.length/.18))
 for(const b of near){
   let d2=Infinity
   for(const p of sample)for(const q of b.sample)d2=Math.min(d2,p.distanceToSquared(q))
   const gap=Math.sqrt(d2)-w.radius-b.radius
   if(gap<margin){margin=gap;pair=[w.id,b.id]}
 }
 near.push({id:w.id,radius:w.radius,sample})
 return {...item,points:curve.getSpacedPoints(Math.ceil(w.length/1.2)).map(p=>p.toArray()),fittings:fittings(w)}
})
assert.equal(Object.keys(pins).length,0)
const report=[
 'PASS 20/20 KiCad panel pins match Pinout.txt. Also included one local EC11 ground bridge.',
 'Wire centerlines sampled every <= 0.18 mm in assembled position. Excludes terminals and sleeves.',
 'Closest sampled insulation gap '+margin.toFixed(3)+' mm, between '+pair.join(' and ')+'.',
 'Nominal geometry only. No allowance for lead termination, cutting, service slack or tolerance.'
]
console.log(report.join('\n'))
assert(margin>0,'Check insulation interference')
writeFileSync('07_3D/Case/Wiring.json',JSON.stringify({pcb:board.digest,leads:data},(k,v)=>typeof v==='number'?+v.toFixed(5):v))
writeFileSync('02_Ho_so/Day-noi.csv','\ufeff'+lines.join('\r\n')+'\r\n')
writeFileSync('05_Kiem_tra/Wiring.txt',report.join('\n')+'\n')
