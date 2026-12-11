// telescope_view.mjs - capturas del telescopio del barandal (misma zona que telescopiomal.png) en varias
// posiciones del mecanismo. Uso: node 07_tests/telescope_view.mjs <prefijo> [url]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const prefix = process.argv[2] || 'tele'
let url = process.argv[3]
let server = null
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4175', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4175/'
  for (let i = 0; i < 120; i++) {
    try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1400,800'], defaultViewport: { width: 1400, height: 800 } })
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => console.log('PAGEERROR', String(e)))
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4, { timeout: 300000, polling: 500 })
  await page.evaluate(() => window.__sim.setState({ uiCompact: true }))
  await sleep(800)
  for (const [e, tag] of [[0, '000'], [0.5, '050'], [1, '100']]) {
    const info = await page.evaluate((e) => {
      const s = window.__sim
      s.cmd.stop()
      s.cmd.set(e)
      const T = s.machine.parts.find((p) => p.userData.inventorKey === '10')
      const V = T.position.constructor
      const box = new s.machine.bbox.constructor().setFromObject(T)
      const c = box.getCenter(new V())
      // vista lateral desde el exterior del lado L, algo por encima (como telescopiomal.png)
      s.run('viewTo', c.clone().add(new V(-1.25, 0.28, 0.55)), c.clone().add(new V(0, -0.05, 0.1)), 0.01)
      return { e, center: c.toArray().map((x) => +x.toFixed(3)), rail: s.getState().railHeight }
    }, e)
    await sleep(1600)
    await page.screenshot({ path: ROOT + '/07_tests/screens/' + prefix + '_' + tag + '.png' })
    console.log(JSON.stringify(info))
  }
} finally {
  await browser.close()
  if (server) spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
}
