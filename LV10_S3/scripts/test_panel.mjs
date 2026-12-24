import { chromium } from '../../PCB-3D/node_modules/playwright-core/index.mjs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']})
const out=fileURLToPath(new URL('../07_3D/Case/',import.meta.url))
try{
 const page=await browser.newPage({viewport:{width:1200,height:1000}})
 const errors=[]
 page.on('pageerror',e=>{console.error(e);errors.push(e.message)})
 page.on('console',m=>{if(m.type()==='error')console.error(m.text())})
 await page.goto(new URL('../Thu-may.html',import.meta.url).href)
 await page.screenshot({path:out+'Panel.png',fullPage:true})
 const screen=()=>page.locator('#lcd').textContent()
 assert.match(await screen(),/440 Hz.*OFF.*3\.000000/)
 async function hold(){
  const b=page.locator('#hold');await b.hover();await page.mouse.down();await page.waitForTimeout(880);await page.mouse.up()
 }
 await hold();assert.match(await screen(),/ON/)
 await page.fill('#ref','2.985');await page.fill('#dut','3');await page.click('#check')
 assert.match(await screen(),/\+0.503%/)
 await page.click('#push');await page.click('#minus')
 assert.match(await screen(),/439 Hz.*OFF.*3\.000000/)
 await page.click('#arm');await hold();assert.match(await screen(),/FAULT/)
 await page.click('#reset');await page.click('#minus');await page.click('#push')
 await page.click('#minus');assert.match(await screen(),/DC.*-- Hz/)
 for(const n of [10,45,60,440,1500,2000]){
   await page.click('#presets button[value="'+n+'"]');assert.match(await screen(),new RegExp('AC.*'+n+' Hz.*OFF'))
 }
 await page.click('#push');await page.click('#plus');assert.match(await screen(),/2000 Hz/)
 await page.fill('#frequency','1789');await page.click('#apply');assert.match(await screen(),/1789 Hz/)
 for(const n of ['0','9','2001','2.5','']){
  await page.fill('#frequency',n);await page.click('#apply')
  assert.match(await screen(),/1789 Hz/)
  assert.ok(await page.locator('#invalid').textContent())
 }
 console.log('PASS · demo, start, REF, DUT, auto-off, ARM, reset, AC/DC, presets, frequency limits')
 await page.goto(new URL('../07_3D/Case/Lap-rap-3D.html',import.meta.url).href)
 await page.waitForSelector('body[data-ready="true"]')
 await page.screenshot({path:out+'Case.png'})
 await page.click('#spread')
 assert.equal(await page.locator('#amount').textContent(),'100%')
 await page.screenshot({path:out+'Exploded.png'})
 await page.click('#top');assert.equal(await page.locator('#lid').isChecked(),false)
 await page.uncheck('#wires');assert.equal(await page.locator('#wires').isChecked(),false)
 await page.check('#wires')
 await page.click('#front');assert.equal(await page.locator('#lid').isChecked(),true)
 for(const name of ['Front','Legend']){
   await page.goto(new URL('../07_3D/Case/'+name+'.svg',import.meta.url).href)
   assert.equal(await page.locator('svg').count(),1)
   assert.equal(await page.locator('circle').count(),9)
   assert.equal(await page.locator('parsererror').count(),0)
   await page.locator('svg').screenshot({path:out+name+'.png'})
 }
 assert.deepEqual(errors,[])
 console.log('PASS · case inspector, exploded and top views')
}finally{await browser.close()}
