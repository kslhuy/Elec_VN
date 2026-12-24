import { build } from 'esbuild'
import { existsSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { gzipSync } from 'node:zlib'
import { fileURLToPath } from 'node:url'
import { resolve, dirname } from 'node:path'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
mkdirSync('build', { recursive: true })
const cli = process.env.KICAD_CLI || (process.platform === 'win32'
  ? 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' : 'kicad-cli')
const python = process.env.KICAD_PYTHON || (process.platform === 'win32'
  ? resolve(dirname(cli),'python.exe') : 'python3')
const board = { folder: 'LV10_S3', file: 'LV10_S3', name: 'LV10 ESP32-S3', version: 'v2.0' }
const read = path => readFileSync(path, 'utf8')
const dataURI = (path, type) => 'data:' + type + ';base64,' + readFileSync(path).toString('base64')

// Read metadata from the KiCad 10 board used for the GLB export.
function metadata(pcb) {
  const parts = {}
  for (const fp of pcb.split(/\n\t\(footprint "/).slice(1)) {
    const ref = fp.match(/\(property "Reference" "([^"]+)"/)[1]
    const value = fp.match(/\(property "Value" "([^"]*)"/)[1]
    const footprint = fp.split('"')[0].split(':').pop()
    if (fp.includes('(model "')) parts[ref] = { value, footprint }
  }
  const points = pcb.split(/\n\t\(gr_(?:line|rect)\s/).slice(1)
    .map(s => s.split('\n\t)')[0]).filter(s => s.includes('(layer "Edge.Cuts")'))
    .flatMap(s => Array.from(s.matchAll(/\((?:start|end) ([\d.-]+) ([\d.-]+)\)/g), m => [+m[1], +m[2]]))
  const span = axis => {
    const coords = points.map(p => p[axis])
    return Math.max(...coords) - Math.min(...coords)
  }
  const layers = pcb.match(/^\s*\(\d+ "[^"]+\.Cu" (?:signal|power|mixed|jumper)/gm).length
  assert(points.length >= 2 && layers >= 2)
  return { width: span(0), height: span(1), layers, parts }
}

function exportModel(pcb, base) {
  const run = args => execFileSync(cli, ['pcb', ...args, resolve(pcb)], { stdio: 'inherit' })
  run(['export', 'glb', '-f', '--include-pads', '--include-silkscreen', '--include-soldermask',
    '--include-tracks', '--include-zones', '--include-inner-copper', '--cut-vias-in-body', '-o', base + '.glb'])
  run(['render', '--width', '300', '--height', '216', '--background', 'transparent',
    '--quality', 'high', '--zoom', '1.04', '--rotate', '322,0,336', '-o', base + '.png'])
}

function prepareBoard(board) {
  const pcb = resolve('..', board.folder, '01_KiCad', board.file + '.kicad_pcb')
  const base = 'build/' + board.file
  const digest = createHash('sha256').update(readFileSync(pcb)).digest('hex')
  const refresh = process.argv.includes('--export')
  const cache = base + '.sha256'
  if (refresh || !existsSync(cache) || read(cache)!==digest || !existsSync(base + '.glb') || !existsSync(base + '.png')) {
    exportModel(pcb, base)
    writeFileSync(cache, digest)
  }
  execFileSync(python, ['nets.py', pcb, base + '.nets.json'], {stdio:'inherit'})
  assert.equal(createHash('sha256').update(readFileSync(pcb)).digest('hex'),digest,'PCB đã thay đổi khi xuất mô hình')
  Object.assign(board, metadata(read(pcb)), {nets: JSON.parse(read(base + '.nets.json')), digest})
  const glb = readFileSync(base + '.glb')
  const gltf = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)))
  const refs = gltf.nodes[0].children.map(i => gltf.nodes[i]).filter(n => n.children).map(n => n.name)
  assert.deepEqual(new Set(refs), new Set(Object.keys(board.parts)), 'Thiếu mô hình 3D trong ' + board.name)
  board.thumb = dataURI(base + '.png', 'image/png')
  board.data = gzipSync(glb, { level: 7 }).toString('base64')
  console.log(board.name, board.width, '×', board.height, 'mm,', board.layers, 'lớp,', Object.keys(board.parts).length, 'linh kiện')
}

prepareBoard(board)
const font = 'node_modules/@fontsource-variable/inter/'
const fontCSS = read(font + 'index.css').split(/\/\*.*?\*\//).filter(s => /inter-(latin|vietnamese)-wght/.test(s))
  .join('').replace(/url\(\.\/([^)]+)\)/g, (_, f) => 'url(' + dataURI(font + f, 'font/woff2') + ')')
const js = await build({
  absWorkingDir: process.cwd(), entryPoints: ['viewer.js'], bundle: true, write: false, minify: true, target: 'es2022', legalComments: 'none'
})
const licenses = ['node_modules/three/LICENSE', font + 'LICENSE'].map(read).join('\n\n')
const render = catalog => read('page.html')
  .replace('/* styles */', () => fontCSS + read('style.css'))
  .replace('/* boards */', () => JSON.stringify(catalog).replaceAll('<', '\\u003c'))
  .replace('/* bundle */', () => js.outputFiles[0].text)
  .replace('<!-- licenses -->', () => '<!--\n' + licenses + '\n-->')
function saveViewer(path, catalog) {
  const output = render(catalog)
  writeFileSync(path, output)
  console.log(path, (Buffer.byteLength(output) / 1e6).toFixed(1), 'MB')
}
mkdirSync('../LV10_S3/07_3D',{recursive:true})
saveViewer('../LV10_S3/07_3D/PCB-3D.html', [board])
