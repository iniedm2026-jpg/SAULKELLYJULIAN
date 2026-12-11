// esquina_barandales.mjs - capturas cenitales del encuentro miter y separaciones medidas entre los extremos de los
// barandales de ambas hojas (interior y exterior) a lo largo del recorrido. Unidades: metros del modelo.
// Uso: node 07_tests/esquina_barandales.mjs <url> <carpeta_salida> <prefijo>
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import fs from 'fs'
const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const [url, out, tag] = process.argv.slice(2)
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'], defaultViewport: { width: 1400, height: 900 }, protocolTimeout: 600000 })
const p = await b.newPage()
await p.goto(url)
await p.waitForFunction(() => window.__sim && window.__sim.getState().twinReady, { timeout: 300000 })
await p.evaluate(() => window.__sim.setState({ mainMenu: false, uiCompact: true }))
const rows = []
for (const [e, lab] of [[0, 'retraido'], [0.25, '25'], [0.5, '50'], [0.75, '75'], [0.925, '92_5'], [1, 'extendido']]) {
  const r = await p.evaluate((e) => {
    const s = window.__sim, T = s.THREE, M = s.machine, n = s.lock.n, d = s.lock.d
    s.cmd.stop()
    M.poseMaster(e)
    const find = (nm) => M.parts.find((q) => q.userData.inventorName === nm)
    // distancia firmada al plano de encuentro del punto del tubo mas cercano (positiva = cruza a la otra hoja)
    const smax = (q) => { let m = -Infinity; const v = new T.Vector3(); q.traverse((o) => { if (!o.isMesh) return; const P = o.geometry.attributes.position; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); m = Math.max(m, v.dot(n) - d) } }); return m }
    const si = smax(find('17750 TUBO INOX  MITER UP 4X2 BP TEST_MIR1:1'))
    const so = smax(find('17750 TUBO INOX  MITER UP 4X2 BP TEST:2'))
    const rail = M.parts.find((q) => /TUBO INOX 4X2X20 BP1:1$/.test(q.userData.inventorName)), grid = M.parts.find((q) => /GRID BP:1$/.test(q.userData.inventorName))
    const h = new T.Box3().setFromObject(rail).max.y - new T.Box3().setFromObject(grid).max.y
    return { e, altura_barandal_m: +h.toFixed(3), interior_separacion_m: +(-2 * si).toFixed(3), exterior_separacion_m: +(-2 * so).toFixed(3), interior_al_eje_m: +(-si).toFixed(3), exterior_al_eje_m: +(-so).toFixed(3) }
  }, e)
  rows.push(r)
  if (['retraido', '50', 'extendido'].includes(lab)) {
    await p.evaluate(() => { const s = window.__sim, T = s.THREE; const m = new T.Vector3(0.3, 0.9, -9.95); s.run('viewTo', new T.Vector3(m.x - 0.6, 5.2, m.z + 1.2), m, 0.01) })
    await new Promise((r) => setTimeout(r, 1800))
    await p.screenshot({ path: `${out}/${tag}_esquina_${lab}.png` })
  }
}
console.log(JSON.stringify(rows, null, 1))
fs.writeFileSync(`${out}/${tag}_esquina_mediciones.json`, JSON.stringify({ nota: 'separacion = distancia entre los extremos simetricos de ambas hojas medida perpendicular al plano de encuentro (eje de la esquina); negativa = los tubos se cruzan', filas: rows }, null, 1))
await b.close()
