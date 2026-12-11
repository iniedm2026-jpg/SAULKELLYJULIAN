// apk_server_e2e.mjs - prueba del servidor local de la app de Meta Quest (AssetServer) sirviendo desde el propio
// .apk con DesktopServe: pagina, programa, modelo, fotos y videos con peticiones parciales (Range), tal como los pide
// el reproductor de video del navegador del visor.
// Uso: node 07_tests/apk_server_e2e.mjs [http://localhost:8765/]
import fs from 'fs'
import { fileURLToPath } from 'url'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const base = process.argv[2] || 'http://localhost:8765/'
const report = { started: new Date().toISOString(), base, checks: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
const get = async (path, headers = {}) => {
  const r = await fetch(base + path, { headers })
  const body = new Uint8Array(await r.arrayBuffer())
  return { status: r.status, type: r.headers.get('content-type'), len: Number(r.headers.get('content-length')), range: r.headers.get('content-range'), accept: r.headers.get('accept-ranges'), body }
}

const index = await get('')
check('página principal', index.status === 200 && /text\/html/.test(index.type) && index.body.length > 300, { status: index.status, type: index.type })
const html = new TextDecoder().decode(index.body)
const js = (html.match(/src="\.?\/?(assets\/[^"]+\.js)"/) || [])[1]
const prog = await get(js)
check('programa (JavaScript)', prog.status === 200 && /javascript/.test(prog.type) && prog.body.length === prog.len, { archivo: js, bytes: prog.len })
const glb = await get('models/pasamanos_simulator.glb')
check('modelo GLB completo', glb.status === 200 && glb.body.length === glb.len && glb.len > 1e6, { bytes: glb.len, tipo: glb.type })
const lod = await get('models/pasamanos_lod.bin')
check('niveles de detalle (LOD)', lod.status === 200 && lod.body.length === lod.len, { bytes: lod.len })
const inv = await get('inventario-visita.json')
const list = JSON.parse(new TextDecoder().decode(inv.body))
check('inventario de la visita', inv.status === 200 && Array.isArray(list) && list.length > 50, list.length)
const photo = list.find((m) => /\.jpe?g$/i.test(m.file))
const ph = await get(photo.file)
check('foto de referencia (image/jpeg)', ph.status === 200 && /image\/jpeg/.test(ph.type) && ph.body.length === ph.len, { archivo: photo.file, bytes: ph.len })
const video = list.find((m) => /\.mp4$/i.test(m.file))
const head = await get(video.file, { Range: 'bytes=0-1023' })
const total = head.range ? Number(head.range.split('/')[1]) : 0
check('video: primer bloque con Range (206, video/mp4)', head.status === 206 && /video\/mp4/.test(head.type) && head.body.length === 1024 && /^bytes 0-1023\/\d+$/.test(head.range) && head.accept === 'bytes', { status: head.status, range: head.range, tipo: head.type })
const tail = await get(video.file, { Range: 'bytes=' + (total - 500) + '-' })
check('video: bloque final con Range abierto', tail.status === 206 && tail.body.length === 500 && tail.range === `bytes ${total - 500}-${total - 1}/${total}`, { range: tail.range })
const full = await get(video.file)
const mid = await get(video.file, { Range: 'bytes=100000-100099' })
check('video: el bloque intermedio coincide con el archivo completo', full.status === 200 && full.body.length === total && mid.body.every((b, i) => b === full.body[100000 + i]), { bytes: total })
const bad = await get(video.file, { Range: 'bytes=' + (total + 10) + '-' })
check('video: intervalo fuera del archivo -> 416', bad.status === 416, bad.status)
const miss = await get('no-existe.txt')
check('archivo inexistente -> 404', miss.status === 404, miss.status)
const trav = await get('..%2F..%2Fsecreto.txt')
check('rutas con .. rechazadas', trav.status === 404, trav.status)
const ok = report.checks.filter((c) => c.ok).length
report.summary = { ok, fail: report.checks.length - ok }
fs.writeFileSync(ROOT + '/07_tests/apk_server_report.json', JSON.stringify(report, null, 2))
console.log(`RESUMEN SERVIDOR APK: ${ok} OK, ${report.checks.length - ok} FALLOS`)
