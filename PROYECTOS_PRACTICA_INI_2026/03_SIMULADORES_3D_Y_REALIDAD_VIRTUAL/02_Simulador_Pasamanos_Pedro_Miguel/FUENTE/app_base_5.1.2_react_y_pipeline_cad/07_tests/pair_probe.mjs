// pair_probe.mjs - localiza triangulos en interseccion entre dos piezas en una posicion del mecanismo.
// Uso: node 07_tests/pair_probe.mjs <claveA> <claveB> <e1,e2,...> [sync]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const [ka, kb, es, sync] = process.argv.slice(2)
const server = spawn('npm', ['run', 'preview', '--', '--port', '4177', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
const url = 'http://127.0.0.1:4177/'
for (let i = 0; i < 120; i++) { try { if ((await fetch(url)).ok) break } catch (e) {} await sleep(500) }
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11'] })
try {
  const page = await browser.newPage()
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.machine.poseMaster && window.__sim.machine.revealStage >= 4, { timeout: 300000, polling: 500 })
  for (const e of es.split(',').map(Number)) {
    const r = await page.evaluate((ka, kb, e, sync) => {
      const M = window.__sim.machine
      if (sync) M.mech.sync = sync
      M.poseMaster(e)
      const find = (k) => { const p = M.parts.find((q) => q.userData.inventorKey === k); const out = []; p.traverse((c) => c.isMesh && out.push(c)); return out }
      const A = find(ka), B = find(kb)
      const V = M.bbox.min.constructor, Mat = M.parts[0].matrixWorld.constructor
      const pts = []
      for (const a of A) for (const b of B) {
        const rel = new Mat().copy(a.matrixWorld).invert().multiply(b.matrixWorld)
        a.geometry.boundsTree.bvhcast(b.geometry.boundsTree, rel, {
          intersectsTriangles(t1, t2) {
            const c = new V().add(t1.a).add(t1.b).add(t1.c).divideScalar(3).applyMatrix4(a.matrixWorld)
            pts.push(c.toArray().map((x) => +(x * 100).toFixed(2)))
            return pts.length > 400
          },
        })
      }
      const st = M.state
      const mm = (i) => pts.length ? [Math.min(...pts.map((p) => p[i])), Math.max(...pts.map((p) => p[i]))] : null
      return { e, sync: M.mech.sync, n: pts.length, x_cm: mm(0), y_cm: mm(1), z_cm: mm(2), telescopeDy: st.telescopeDy, telescopeDz: st.telescopeDz }
    }, ka, kb, e, sync || '')
    console.log(JSON.stringify(r))
  }
} finally { await browser.close(); spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true }) }
