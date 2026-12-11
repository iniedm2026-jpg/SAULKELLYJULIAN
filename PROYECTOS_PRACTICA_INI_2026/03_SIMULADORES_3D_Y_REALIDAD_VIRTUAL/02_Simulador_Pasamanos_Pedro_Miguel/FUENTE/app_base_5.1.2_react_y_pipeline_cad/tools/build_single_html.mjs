// Uso: node tools/build_single_html.mjs 06_web/dist <salida.html> [--videos-dentro]
// Empaqueta 06_web/dist en un unico HTML autocontenido (sin servidor, sin red): programa, estilos, modelo, datos,
// guia, inventario de la visita y fotografias van dentro del archivo. Los videos de referencia (pesados) se copian
// a la carpeta "referencias" junto al HTML y se reproducen desde ahi con rutas relativas; con --videos-dentro
// tambien van dentro del HTML y el archivo funciona solo, sin carpetas al lado.
import fs from 'fs'
import path from 'path'

const args = process.argv.slice(2)
const videosDentro = args.includes('--videos-dentro')
const [dist, out] = args.filter((a) => !a.startsWith('--'))
if (!dist || !out) throw new Error('uso: node tools/build_single_html.mjs <dist> <salida.html> [--videos-dentro]')
const rd = (p) => fs.readFileSync(path.join(dist, p))
const exists = (p) => fs.existsSync(path.join(dist, p))
const html = rd('index.html').toString('utf8')

const js = html.match(/<script type="module" crossorigin src="\.\/(assets\/[^"]+\.js)"><\/script>/)[1]
const css = html.match(/<link rel="stylesheet" crossorigin href="\.\/(assets\/[^"]+\.css)">/)[1]

// recursos que la aplicacion pide por URL relativa
const assets = [
  ['models/pasamanos_simulator.glb', 'model/gltf-binary'],
  ['data/functions.json', 'application/json'],
  ['data/kinematics.json', 'application/json'],
  ['data/components.json', 'application/json'],
  ['guia.html', 'text/html;charset=utf-8'],
]
for (const [p] of assets) if (!exists(p)) throw new Error('falta ' + p)
for (const opt of [['models/pasamanos_lod.bin', 'application/octet-stream'], ['inventario-visita.json', 'application/json'], ['data/encajes.json', 'application/json']]) if (exists(opt[0])) assets.push(opt)
// fotografias y posteres de la visita (los videos quedan fuera)
const videos = []
if (exists('referencias')) {
  for (const f of fs.readdirSync(path.join(dist, 'referencias')).sort()) {
    if (/\.(jpe?g|png|webp)$/i.test(f)) assets.push(['referencias/' + f, /\.png$/i.test(f) ? 'image/png' : /\.webp$/i.test(f) ? 'image/webp' : 'image/jpeg'])
    else if (/\.(mp4|webm|m4v)$/i.test(f)) {
      if (videosDentro) assets.push(['referencias/' + f, /\.webm$/i.test(f) ? 'video/webm' : 'video/mp4'])
      else videos.push('referencias/' + f)
    }
  }
}

// texto seguro dentro de <script>: evita cierres y comentarios HTML prematuros
const safeScript = (s) => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--')

const blobs = assets
  .map(([p, type], i) => `<script type="application/octet-stream" id="asset-${i}" data-path="${p}" data-type="${type}">${rd(p).toString('base64')}</script>`)
  .join('\n')

const boot = `
(function () {
  var index = null, cache = {}, urls = {}
  function entry(rel) {
    if (!index) {
      index = {}
      var nodes = document.querySelectorAll('script[data-path]')
      for (var i = 0; i < nodes.length; i++) index[nodes[i].getAttribute('data-path')] = nodes[i]
    }
    rel = decodeURIComponent(String(rel).split('#')[0].split('?')[0]).replace(/^\\.\\//, '')
    if (index[rel]) return index[rel]
    for (var p in index) if (rel.slice(-(p.length + 1)) === '/' + p) return index[p]
    return null
  }
  function bytes(node) {
    var id = node.id
    if (!cache[id]) {
      var b = atob(node.textContent.trim()), u = new Uint8Array(b.length)
      for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i)
      cache[id] = u
    }
    return cache[id]
  }
  function blobURL(node) {
    if (!urls[node.id]) urls[node.id] = URL.createObjectURL(new Blob([bytes(node)], { type: node.getAttribute('data-type') }))
    return urls[node.id]
  }
  // fotos incluidas -> URL interna; videos -> ruta relativa junto al HTML
  window.__visitAsset = function (p) {
    var node = p ? entry(p) : null
    return node ? blobURL(node) : p
  }
  var nativeFetch = window.fetch.bind(window)
  window.fetch = function (input, init) {
    var u = typeof input === 'string' ? input : (input && input.url) || String(input)
    var node = entry(u)
    if (node) {
      var b = bytes(node)
      return Promise.resolve(new Response(b, { status: 200, headers: { 'Content-Type': node.getAttribute('data-type'), 'Content-Length': String(b.length) } }))
    }
    return nativeFetch(input, init)
  }
  var nativeOpen = window.open.bind(window)
  window.open = function (u, target, features) {
    var node = u ? entry(u) : null
    return nativeOpen(node ? blobURL(node) : u, target, features)
  }
})()
`

const page = html
  .replace(/\s*<script type="module" crossorigin src="[^"]+"><\/script>/, '')
  .replace(/\s*<link rel="stylesheet" crossorigin href="[^"]+">/, '')
  .replace('</head>', () => `    <style>\n${rd(css).toString('utf8')}\n</style>\n    <script>${boot}</script>\n  </head>`)
  .replace('</body>', () => `${blobs}\n<script type="module">\n${safeScript(rd(js).toString('utf8'))}\n</script>\n  </body>`)

fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true })
fs.writeFileSync(out, page)
// videos junto al HTML
if (videos.length) {
  const refDir = path.join(path.dirname(path.resolve(out)), 'referencias')
  fs.mkdirSync(refDir, { recursive: true })
  for (const v of videos) fs.copyFileSync(path.join(dist, v), path.join(refDir, path.basename(v)))
}
console.log(out, (fs.statSync(out).size / 1048576).toFixed(1) + ' MB', '·', assets.length, 'recursos incluidos ·', videosDentro ? 'videos dentro del HTML' : videos.length + ' videos en referencias/')
