// generar_encajes.mjs - precalcula los puntos de encaje de las lineas guia del desarme (render/OriginLines.jsx):
// para cada pieza, la pieza donde encaja (contacto geometrico real con la maquina armada) y el punto de encaje en
// cada una. Se guarda en 06_web/public/data/encajes.json; el simulador lo carga y no tiene que calcularlo (en el
// visor tardaria minutos). Hay que regenerarlo si cambia el modelo (pasamanos_simulator.glb).
// Uso (con 06_web compilado):  node tools/generar_encajes.mjs [url]   (por defecto levanta vite preview)
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const OUT = ROOT + '/06_web/public/data/encajes.json'
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p))
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

let server = null
let url = process.argv[2]
if (!url) {
  server = spawn(process.execPath, [ROOT + '/06_web/node_modules/vite/bin/vite.js', 'preview', '--port', '4177', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web' })
  url = 'http://127.0.0.1:4177/'
  for (let i = 0; i < 120; i++) {
    try {
      if ((await fetch(url)).ok) break
    } catch (e) {
      /* esperando */
    }
    await sleep(500)
  }
}
// sin el archivo anterior, para que se calcule de nuevo
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1280,720'], protocolTimeout: 1800000 })
try {
  const page = await browser.newPage()
  await page.setRequestInterception(true)
  page.on('request', (r) => (r.url().endsWith('/data/encajes.json') ? r.respond({ status: 404, body: '' }) : r.continue()))
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await page.waitForFunction(() => window.__sim && window.__sim.originLines && (window.__sim.originLines.budget = 400) && window.__sim.originLines.ready, { timeout: 600000, polling: 500 })
  const t0 = Date.now()
  await page.waitForFunction(() => window.__sim.originLines.contacts, { timeout: 1800000, polling: 1000 })
  const data = await page.evaluate(() => ({ ...window.__sim.originLines.export(), estadisticas: window.__sim.originLines.stats, generado: new Date().toISOString() }))
  fs.writeFileSync(OUT, JSON.stringify(data))
  console.log(`encajes: ${data.n} piezas, ${data.piezas.filter((p) => p.h >= 0).length} con anfitriona, ${Math.round((Date.now() - t0) / 1000)} s -> ${OUT}`)
} finally {
  await browser.close()
  if (server) server.kill()
}
