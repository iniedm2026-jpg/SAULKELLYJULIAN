// armar_entrega.mjs - arma la carpeta de entrega de la nueva version junto a fuente\:
//   PASAMANOS_NUEVA_VERSION.html (+ referencias\ con los videos), INICIAR_PASAMANOS_NUEVA_VERSION.bat,
//   INSTALAR_EN_QUEST.bat, LEEME.txt, platform-tools\ y MANIFIESTO.json (tamano y SHA-256 de cada archivo).
// El APK se genera aparte con tools\android\build_apk.ps1 (-Out ..\PASAMANOS_NUEVA_VERSION.apk -KeyDir <clave>).
// Uso: node tools/entrega/armar_entrega.mjs [carpeta de entrega]   (por defecto, la carpeta que contiene fuente\)
import { fileURLToPath } from 'url'
import { execFileSync } from 'child_process'
import crypto from 'crypto'
import fs from 'fs'
import path from 'path'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')
const OUT = path.resolve(process.argv[2] || path.join(ROOT, '..'))
const dist = path.join(ROOT, '06_web', 'dist')
if (!fs.existsSync(path.join(dist, 'index.html'))) throw new Error('falta 06_web/dist (npm run build)')

// 1. HTML unico (los videos de referencia quedan en referencias\ junto al HTML)
execFileSync(process.execPath, [path.join(ROOT, 'tools', 'build_single_html.mjs'), dist, path.join(OUT, 'PASAMANOS_NUEVA_VERSION.html')], { stdio: 'inherit' })
// 2. lanzador, instalador y LEEME
for (const f of ['INICIAR_PASAMANOS_NUEVA_VERSION.bat', 'INSTALAR_EN_QUEST.bat', 'LEEME.txt']) fs.copyFileSync(path.join(HERE, f), path.join(OUT, f))
// 3. adb oficial para el instalador
const pt = path.join(ROOT, 'tools', 'android', 'sdk', 'platform-tools')
fs.mkdirSync(path.join(OUT, 'platform-tools'), { recursive: true })
for (const f of ['adb.exe', 'AdbWinApi.dll', 'AdbWinUsbApi.dll', 'NOTICE.txt', 'source.properties']) if (fs.existsSync(path.join(pt, f))) fs.copyFileSync(path.join(pt, f), path.join(OUT, 'platform-tools', f))
// 4. manifiesto de la entrega (sin la carpeta fuente ni los archivos de trabajo)
const SKIP = new Set(['fuente', 'trabajo', 'ejemplo_chatgpt', 'respaldo_5.0', 'PASAMANOS_ENTREGA.zip', 'prompt.txt', 'MANIFIESTO.json'])
const files = []
;(function walk(dir, rel) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!rel && SKIP.has(e.name)) continue
    const p = path.join(dir, e.name)
    const r = rel ? rel + '/' + e.name : e.name
    if (e.isDirectory()) walk(p, r)
    else files.push([r, p])
  }
})(OUT, '')
const manifest = {
  producto: 'Simulador del pasamanos - recorrido de las instalaciones',
  version: '5.1.2',
  generado: new Date().toISOString(),
  archivos: files.sort((a, b) => a[0].localeCompare(b[0])).map(([r, p]) => ({ archivo: r, bytes: fs.statSync(p).size, sha256: crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex') })),
}
fs.writeFileSync(path.join(OUT, 'MANIFIESTO.json'), JSON.stringify(manifest, null, 2))
console.log('entrega en', OUT, '·', manifest.archivos.length, 'archivos en el manifiesto')
