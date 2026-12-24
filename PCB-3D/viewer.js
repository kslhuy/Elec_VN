import { icon } from './icons.js'
import { createViewer } from './scene.js'
import { unpack } from './model.js'
import { layerColor } from './traces.js'

const $ = id => document.getElementById(id)
const all = selector => [...document.querySelectorAll(selector)]
const boards = JSON.parse($('catalog').textContent)
$('catalog').remove()
const switches = all('[role="switch"]')
let plane = -1, previous
const flags = () => ({...Object.fromEntries(switches.map(s => [s.id,s.checked])), plane, net:$('net').value})
const views = all('[data-view]')
let viewer, current, bytes, selected, request = 0
for (const el of all('[data-icon]')) {
  el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon))
  if (el.title) el.setAttribute('aria-label',el.title)
}
function textWithIcon(id, text) {
  const el = $(id)
  el.replaceChildren(el.firstElementChild,document.createTextNode(text))
}
function drawer(open) {
  $('sidebar').classList.toggle('open',open)
  $('shade').hidden = !open
  $('menu').setAttribute('aria-expanded',open)
  if (open) $('closeMenu').focus()
}
$('menu').onclick = () => drawer(true)
$('shade').onclick = $('closeMenu').onclick = () => drawer(false)
$('help').onclick = () => $('guide').showModal()
$('closeHelp').onclick = () => $('guide').close()
$('guide').onclick = e => {
  if (e.target === $('guide')) {
    const r = $('guide').getBoundingClientRect()
    if (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) $('guide').close()
  }
}
const netLabel = name => name.replace(/^\//,'')
const numeric = (a,b) => netLabel(a).localeCompare(netLabel(b),'en',{numeric:true})
const layerList = layers => ['F.Cu',...Array.from({length:layers-2},(_,i) => 'In'+(i+1)+'.Cu'),'B.Cu']
let names=[],pinsByPart
function netOptions(board) {
  names=Object.keys(board.nets).sort(numeric)
  pinsByPart=new Map()
  $('net').replaceChildren(new Option('Chọn tín hiệu…',''))
  for(const name of names){
    const net=board.nets[name]
    $('net').add(new Option(netLabel(name),name))
    for(const pad of net.pads){
      const ref=pad[10],pin=pad[11]
      if(!pinsByPart.has(ref))pinsByPart.set(ref,new Map())
      pinsByPart.get(ref).set(pin,name)
    }
  }
  $('signalInfo').hidden=$('traceTag').hidden=$('clearTrace').hidden=true
}
function trace(name, zoom=false){
  const net=current.nets[name]
  $('net').value=name
  $('signalInfo').hidden=$('traceTag').hidden=$('clearTrace').hidden=!net
  if(net){
    $('copper').checked=true
    const length=net.paths.reduce((sum,[x,z,u,v])=>sum+Math.hypot(x-u,z-v),0)
    $('signal').textContent=netLabel(name)
    $('netStats').textContent=length.toFixed(2).replace('.',',')+' mm · '+net.vias.length+' via · '+net.pads.length+' pad'
    const layers=layerList(current.layers)
    const labels=layers.map((n,i)=>[n,layerColor(i,current.layers)]).filter((_,i)=>net.paths.some(p=>p[5]===i))
    if(net.pads.length)labels.push(['Pad','#fff7d7'])
    if(net.vias.length)labels.push(['Via','#ff76ad'])
    $('netLegend').replaceChildren(...labels.map(([text,color])=>{
      const s=document.createElement('span')
      s.textContent=text;s.style.setProperty('--net-color',color)
      return s
    }))
    $('netZones').textContent=net.planes.length?'Có vùng đồng ở '+net.planes.map(i=>layers[i]).join(', ')+'. Chỉ tô đoạn dây, via và pad.':''
    const pins=new Map(net.pads.map(p=>[p[10]+'.'+p[11],p[10]]))
    $('netPins').replaceChildren(...[...pins.keys()].sort(numeric).map(pin=>{
      const b=document.createElement('button'),ref=pins.get(pin)
      b.textContent=pin
      b.disabled=!current.parts[ref]
      b.title=current.parts[ref]?.value || 'Không có khối 3D riêng'
      b.onclick=()=>{drawer(false);select(ref,true)}
      return b
    }))
    if(zoom && plane>=0)setPlane(-1)
  }
  update()
  if(net && zoom)viewer?.focus(null,true)
}
$('net').onchange=()=>{drawer(false);trace($('net').value,true)}
$('focusNet').onclick=()=>trace($('net').value,true)
$('untrace').onclick=$('clearTrace').onclick=()=>trace('')
$('padNet').onchange=()=>{
  const name=$('padNet').value
  if(name){select(null);trace(name,true)}
}
function select(ref, focus = false) {
  selected = ref
  $('tooltip').hidden = true
  $('inspector').hidden = !ref
  if (ref) {
    if (plane >= 0) setPlane(-1)
    if (!$('parts').checked) {
      $('parts').checked = true
      update()
    }
    const part = current.parts[ref]
    $('ref').textContent = ref
    $('value').textContent = part.value
    $('package').textContent = part.footprint
    const pins=pinsByPart.get(ref)
    $('padNet').hidden=!pins?.size
    $('padNet').replaceChildren(new Option('Tô đường nối từ chân…',''))
    if(pins)for(const pin of [...pins.keys()].sort(numeric)){
      const name=pins.get(pin)
      $('padNet').add(new Option(pin+' · '+netLabel(name),name))
    }
  }
  viewer?.select(ref)
  if (focus && ref) viewer?.focus(ref)
}
$('focus').onclick = () => viewer?.focus(selected)
$('unselect').onclick = () => select(null)
function update() {
  const opts = flags(), offset = +$('lift').value
  if (!opts.parts && selected) select(null)
  $('lift').disabled = !opts.parts
  $('lift').style.setProperty('--progress',offset / .3 + '%')
  $('distance').value = offset + ' mm'
  viewer?.display(opts,offset)
}
function setPlane(index) {
  if (index >= 0) {
    if (plane < 0) previous = flags()
    for (const el of switches) el.checked = el.id === 'copper'
  } else if (previous) {
    for (const el of switches) el.checked = previous[el.id]
    previous = null
  }
  plane = index
  all('#planes button').forEach((b,i) => b.setAttribute('aria-pressed',i-1===plane))
  update()
}
function layerButtons(layers) {
  const names = ['Tất cả',...layerList(layers)]
  $('planes').replaceChildren()
  names.forEach((name,i) => {
    const button = document.createElement('button')
    button.textContent = name
    button.setAttribute('aria-pressed',i===0)
    button.onclick = () => setPlane(i-1)
    $('planes').append(button)
  })
}
$('traceOptions').onclick = () => {
  $('planes').hidden = !$('planes').hidden
  $('traceOptions').setAttribute('aria-expanded',!$('planes').hidden)
}
switches.forEach(el => el.onchange = () => {
  if(el.id==='copper' && !el.checked)trace('')
  if (el.id === 'copper' && plane >= 0) {
    setPlane(-1)
    el.checked = false
  }
  update()
})
$('lift').oninput = update
$('restore').onclick = () => {
  trace('')
  if (plane >= 0) setPlane(-1)
  switches.forEach(s => s.checked = true)
  $('lift').value = 0
  update()
}

const query = $('query'), results = $('results')
let cursor
function closeSearch() {
  query.value = ''
  query.blur()
  results.hidden = true
}
function search() {
  if (!current) return
  const norm = s => s.toLowerCase().replaceAll(/[\s_-]/g,'')
  const q = norm(query.value)
  const refs = Object.keys(current.parts).filter(ref => {
    const {value,footprint} = current.parts[ref]
    return [ref,value,footprint].some(v => norm(v).includes(q))
  }).sort((a,b) => Number(norm(b).startsWith(q))-Number(norm(a).startsWith(q)) || a.localeCompare(b,'en',{ numeric:true }))
  results.replaceChildren()
  for (const ref of refs) {
    const item = document.createElement('button')
    const code = document.createElement('strong')
    code.textContent = ref
    item.append(code,current.parts[ref].value)
    item.title = current.parts[ref].footprint
    item.onclick = () => {
      closeSearch()
      select(ref,true)
    }
    results.append(item)
  }
  const matches=names.filter(name=>norm(netLabel(name)).includes(q))
  for(const name of matches){
    const item=document.createElement('button'),code=document.createElement('strong')
    code.textContent='Net'
    item.append(code,netLabel(name))
    item.onclick=()=>{closeSearch();select(null);trace(name,true)}
    if(q && norm(netLabel(name))===q)results.prepend(item)
    else results.append(item)
  }
  if (!refs.length && !matches.length) {
    const p = document.createElement('p')
    p.textContent = 'Không tìm thấy linh kiện hoặc tín hiệu.'
    results.append(p)
  }
  cursor = 0
  if (refs.length || matches.length) results.firstElementChild.className = 'active'
  results.scrollTop = 0
  results.hidden = false
}
query.onfocus = query.oninput = search
query.onkeydown = e => {
  const items = all('#results button')
  if (e.key==='Escape') closeSearch()
  else if (e.key==='Enter') items[cursor]?.click()
  else if (items.length && ['ArrowDown','ArrowUp'].includes(e.key)) {
    e.preventDefault()
    items[cursor].className = ''
    cursor = (cursor + (e.key==='ArrowDown'?1:-1) + items.length) % items.length
    items[cursor].className = 'active'
    items[cursor].scrollIntoView({block:'nearest'})
  }
}
document.addEventListener('pointerdown', e => {
  if (!$('search').contains(e.target) && !results.hidden) closeSearch()
})
$('search').addEventListener('focusout', e => {
  if (!$('search').contains(e.relatedTarget)) results.hidden = true
})
function showProblem(error) {
  console.error(error)
  $('preview').src = current.thumb
  $('preview').hidden = false
  $('message').textContent = 'Không mở được mô hình 3D. Hãy dùng Chrome hoặc Edge có bật WebGL 2 và tăng tốc đồ họa.'
  $('message').hidden = false
  $('snapshot').disabled = true
}
async function openBoard(index) {
  drawer(false)
  closeSearch()
  const token = ++request
  const board = boards[index]
  if (plane >= 0) setPlane(-1)
  layerButtons(board.layers)
  current = board
  netOptions(board)
  select(null)
  $('title').textContent = board.name
  $('version').textContent = board.version || ''
  document.title = board.name + ' · PCB Viewer'
  textWithIcon('size',board.width + ' × ' + board.height + ' mm')
  textWithIcon('layers',board.layers + ' lớp')
  textWithIcon('quantity',Object.keys(board.parts).length + ' linh kiện')
  all('#boards button').forEach((b,i) => b.setAttribute('aria-current',i===index))
  $('message').textContent = 'Đang tải mô hình…'
  $('message').hidden = false
  $('preview').hidden = true
  $('canvas').style.visibility = 'hidden'
  $('download').disabled = $('snapshot').disabled = query.disabled = $('net').disabled = true
  try {
    const data = await unpack(board.data)
    if (token !== request) return
    bytes = data
    $('download').disabled = false
    viewer ??= createViewer($('canvas'), {
      view: name => views.forEach(b => b.setAttribute('aria-pressed',b.dataset.view===name)),
      spin: spinning => {
        $('rotate').setAttribute('aria-pressed',spinning)
        $('rotate').innerHTML = icon(spinning ? 'pause' : 'rotate')
        $('rotate').title = spinning ? 'Dừng xoay (Space)' : 'Tự xoay (Space)'
        $('rotate').setAttribute('aria-label',$('rotate').title)
      },
      choose: ref => select(ref),
      hover: (ref,x,y) => {
        const tip = $('tooltip')
        tip.hidden = !ref
        if (!ref || !current.parts[ref]) return
        tip.textContent = ref + ' · ' + current.parts[ref].value
        tip.style.left = x + 'px'
        tip.style.top = y + 'px'
      }
    })
    viewer.show(bytes,board,flags(),+$('lift').value)
    $('message').hidden = true
    $('canvas').style.visibility = ''
    $('snapshot').disabled = query.disabled = $('net').disabled = false
  } catch (error) {
    if (token===request) showProblem(error)
  }
}
$('count').textContent = boards.length
boards.forEach((board,i) => {
  const button = document.createElement('button')
  button.innerHTML = `<img alt=""><span><strong></strong><small></small></span>${icon('check')}`
  button.querySelector('img').src = board.thumb
  button.querySelector('strong').textContent = board.name
  button.querySelector('small').textContent = board.width + ' × ' + board.height + ' mm'
  button.onclick = () => openBoard(i)
  $('boards').append(button)
})
views.forEach(btn => btn.onclick = () => viewer?.fit(btn.dataset.view))
$('in').onclick = () => viewer?.zoomBy(1.3)
$('out').onclick = () => viewer?.zoomBy(1/1.3)
$('fit').onclick = () => viewer?.fit()
$('rotate').onclick = () => viewer?.toggleSpin()
$('fullscreen').onclick = async () => {
  if (document.fullscreenElement) await document.exitFullscreen()
  else await document.documentElement.requestFullscreen()
}
document.onfullscreenchange = () => {
  const full = Boolean(document.fullscreenElement)
  $('fullscreen').innerHTML = icon(full?'collapse':'expand')
  $('fullscreen').title = full ? 'Thoát toàn màn hình (F)' : 'Toàn màn hình (F)'
  $('fullscreen').setAttribute('aria-label',$('fullscreen').title)
}
function download(blob, filename) {
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href),10000)
}
$('download').onclick = () => download(new Blob([bytes],{type:'model/gltf-binary'}),current.file + '.glb')
$('snapshot').onclick = async () => {
  const name = current.file + '.png'
  const png = await viewer?.snapshot()
  if (png) download(png,name)
}
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || $('guide').open || e.target === query || e.target.matches('select')) return
  const key = e.key.toLowerCase()
  if (key==='escape') {
    drawer(false)
    closeSearch()
    if(selected)select(null)
    else trace('')
  } else if (key==='/') {
    e.preventDefault()
    query.focus()
  } else if (key===' ' && !e.target.matches('input, button')) {
    e.preventDefault()
    if (!e.repeat) $('rotate').click()
  } else if (key==='r') $('fit').click()
  else if (key==='f') $('fullscreen').click()
  else if (key==='+' || key==='=') $('in').click()
  else if (key==='-') $('out').click()
  else if (/^[1-4]$/.test(key)) views[Number(key)-1].click()
})
openBoard(0)
