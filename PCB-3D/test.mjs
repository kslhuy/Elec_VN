import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import { unpack, loadModel } from './model.js'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const url = new URL('../LV10_S3/07_3D/PCB-3D.html',import.meta.url)
const html = readFileSync(url,'utf8')
const catalog = JSON.parse(html.match(/id="catalog">(.+?)<\/script>/)[1])
assert.equal(catalog.length,1)
const [b] = catalog
assert.equal(b.file,'LV10_S3')
const partCount = 135
{
  assert.deepEqual([b.width,b.height,b.layers,Object.keys(b.parts).length],[140,90,4,partCount])
  const bytes = await unpack(b.data)
  const model = loadModel(bytes,b)
  assert.equal(model.parts.size,Object.keys(b.parts).length)
  const raw=readFileSync('../'+b.folder+'/01_KiCad/'+b.file+'.kicad_pcb')
  assert.equal(b.digest,createHash('sha256').update(raw).digest('hex'))
  const nets=Object.values(b.nets)
  for(const [kind,token] of [['paths','segment'],['vias','via']])
    assert.equal(nets.flatMap(n=>n[kind]).length,raw.toString().replaceAll('\r','').split('\n\t('+token+'\n').length-1)
  {
    const out=b.nets['/OUT_HI']
    assert.deepEqual(out.pads.find(p=>p[10]==='J7').slice(0,2),[39,38.5])
    assert.deepEqual(b.nets.GND.planes,[1,2])
    assert.equal(out.vias.length,2)
    assert.deepEqual(new Set(out.paths.map(p=>p[5])),new Set([0,3]))
    for(const plane of [-1,0,1,2,3]){
      model.display({parts:false,copper:true,plane,net:'/OUT_HI'},0)
      assert(model.trace.children.length>0)
      for (const item of model.trace.children){
        const box=item.geometry.boundingBox
        assert(box.min.x>20 && box.max.x<60 && box.min.z>6 && box.max.z<42)
        const y=box.min.y
        assert(Math.abs(y)<1.0)
        if(plane>=0)assert(Math.abs(y-box.max.y)<0.00001)
      }
    }
  }
  for(const name of Object.keys(b.nets)){
    model.display({parts:false,copper:true,plane:-1,net:name},0)
    assert(model.trace?.children.length>0,name)
  }
  model.display({parts:true,copper:true,plane:-1},0)
  assert(!model.trace)
  const mesh = model.surfaces.get('copper')[0]
  const ranges = mesh.userData.slices
  assert.equal(ranges.length,b.layers)
  assert.equal(ranges.reduce((n,r) => n+r.count,0),mesh.geometry.index.count)
  let previousY = Infinity
  for (const slice of ranges) {
    const geo = mesh.geometry
    let minY = Infinity, maxY = -Infinity
    for (let i=slice.start;i<slice.start+slice.count;i++) {
      const y = geo.attributes.position.getY(geo.index.getX(i))
      minY = Math.min(minY,y)
      maxY = Math.max(maxY,y)
    }
    assert(maxY<previousY && maxY>minY)
    previousY = minY
  }
  model.dispose()
  console.log(b.name + ' · geometry OK')
}

const browser = await chromium.launch({ channel:process.env.BROWSER || 'chrome', headless:true,
  args:['--enable-unsafe-swiftshader'] })
try {
  const page = await browser.newPage({viewport:{width:1366,height:768},reducedMotion:'reduce',offline:true})
  const errors = []
  page.on('pageerror',e => errors.push(e.message))
  page.on('console',m => { if (m.type()==='error') errors.push(m.text()) })
  page.on('request',r => { if (/^https?:/.test(r.url())) errors.push(r.url()) })
  page.setDefaultTimeout(20000)
  const loc = s => page.locator(s)
  const click = s => loc(s).click()
  const ready = async () => {
    await loc('#canvas').waitFor({state:'visible'})
    await loc('#message').waitFor({state:'hidden'})
    await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))
  }
  const download = async id => {
    const [file] = await Promise.all([page.waitForEvent('download'),click(id)])
    return readFileSync(await file.path())
  }
  await page.goto(url.href)
  await ready()
  {
    await loc('nav button').first().click()
    await ready()
    assert.equal(await loc('#title').textContent(),b.name)
    assert.equal(await loc('#quantity').textContent(),partCount+' linh kiện')
    {
      await loc('#query').fill('OUT_HI')
      await page.keyboard.press('Enter')
      await ready()
      assert.equal(await loc('#signal').textContent(),'OUT_HI')
      assert.match(await loc('#netStats').textContent(),/2 via/)
      assert.match(await loc('#netPins').textContent(),/J7\.1/)
      await loc('#netPins button').filter({hasText:'J7.1'}).click()
      assert.equal(await loc('#ref').textContent(),'J7')
      await loc('#padNet').selectOption('GND')
      assert.match(await loc('#netZones').textContent(),/In1.Cu/)
      await click('#untrace')
      await click('#fit')
      assert(await loc('#signalInfo').isHidden())
    }
    assert.deepEqual(await download('#download'),Buffer.from(await unpack(b.data)))
    const shots = new Set()
    for (const view of ['top','bottom','edge','iso']) {
      await click('[data-view='+view+']')
      await ready()
      const png = await download('#snapshot')
      assert(png.length>10000 && png.toString('ascii',1,4)==='PNG')
      shots.add(png.toString('base64'))
    }
    assert.equal(shots.size,4)
    await click('#traceOptions')
    const planes = loc('#planes button')
    assert.equal(await planes.count(),b.layers+1)
    for (let j=1;j<=b.layers;j++) {
      await planes.nth(j).click()
      assert.equal(await loc('#PCB').isChecked(),false)
      assert.equal(await loc('#parts').isChecked(),false)
    }
    await planes.nth(0).click()
    await click('#traceOptions')
    assert(await loc('#PCB').isChecked())
    await click('#parts')
    assert(await loc('#lift').isDisabled())
    await loc('#query').fill('u2')
    await page.keyboard.press('Enter')
    await ready()
    assert(await loc('#parts').isChecked())
    assert.equal(await loc('#value').textContent(),b.parts.U2.value)
    await click('#unselect')
    const box = await loc('#canvas').boundingBox()
    await page.mouse.click(box.x+box.width/2,box.y+box.height/2)
    assert.equal(await loc('#ref').textContent(),'U2')
    assert(await loc('#inspector').isVisible())
    await page.keyboard.press('Escape')
    await click('#fit')
    await loc('#lift').press('End')
    assert.equal(await loc('#distance').textContent(),'30 mm')
    await click('#restore')
    await ready()
    assert.equal(await loc('#distance').textContent(),'0 mm')
    console.log(b.name+' · offline interactions OK')
  }
  const axis = () => loc('#axes').evaluate(c => c.toDataURL())
  const before = await axis()
  await page.mouse.move(740,430)
  await page.mouse.down()
  await page.mouse.move(830,470,{steps:4})
  await page.mouse.up()
  await ready()
  assert.notEqual(before,await axis())
  const oldScale = await loc('#scale div').getAttribute('style')
  await page.mouse.wheel(0,-400)
  await page.waitForTimeout(160)
  assert.notEqual(oldScale,await loc('#scale div').getAttribute('style'))
  await click('#rotate')
  await ready()
  const spinning = await axis()
  await page.waitForTimeout(150)
  assert.notEqual(spinning,await axis())
  await click('#rotate')
  await click('#fullscreen')
  await page.waitForFunction(() => document.fullscreenElement !== null)
  await click('#fullscreen')
  await page.waitForFunction(() => !document.fullscreenElement)
  await click('#help')
  assert(await loc('#guide').isVisible())
  await page.keyboard.press('Escape')
  await page.setViewportSize({width:390,height:844})
  await click('#menu')
  await loc('#boards button').first().click()
  await ready()
  assert.equal(await loc('#sidebar').isVisible(),false)
  await click('#query')
  await loc('#query').fill('U6')
  await loc('#results button').first().click()
  assert.equal(await loc('#ref').textContent(),'U6')
  assert(await loc('#inspector').isVisible())
  await page.reload()
  await ready()
  assert.equal(await loc('#count').textContent(),'1')
  await click('#menu')
  await loc('#net').selectOption('/DAC_SCK')
  await ready()
  assert.equal(await loc('#signal').textContent(),'DAC_SCK')
  assert.deepEqual(errors,[])
  console.log('Camera, fullscreen, mobile layout and offline loading OK')
} finally { await browser.close() }
