import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { unpack, loadModel } from './model.js'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const url = new URL('../Xem-3D.html',import.meta.url)
const html = readFileSync(url,'utf8')
const catalog = JSON.parse(html.match(/id="catalog">(.+?)<\/script>/)[1])
assert.equal(catalog.length,3)
const expected = [[140,90,2,103],[148,92,4,91],[106,68,4,46]]
for (const [i,b] of catalog.entries()) {
  assert.deepEqual([b.width,b.height,b.layers,Object.keys(b.parts).length],expected[i])
  const bytes = await unpack(b.data)
  const model = loadModel(bytes,b)
  assert.equal(model.parts.size,Object.keys(b.parts).length)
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
  page.setDefaultTimeout(8000)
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
  for (const [i,b] of catalog.entries()) {
    await loc('nav button').nth(i).click()
    await ready()
    assert.equal(await loc('#title').textContent(),b.name)
    assert.equal(await loc('#quantity').textContent(),expected[i][3]+' linh kiện')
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
  await loc('#query').fill('J3')
  await loc('#results button').first().click()
  assert.equal(await loc('#ref').textContent(),'J3')
  assert(await loc('#inspector').isVisible())
  assert.deepEqual(errors,[])
  console.log('Camera, fullscreen, mobile layout and offline loading OK')
} finally { await browser.close() }
