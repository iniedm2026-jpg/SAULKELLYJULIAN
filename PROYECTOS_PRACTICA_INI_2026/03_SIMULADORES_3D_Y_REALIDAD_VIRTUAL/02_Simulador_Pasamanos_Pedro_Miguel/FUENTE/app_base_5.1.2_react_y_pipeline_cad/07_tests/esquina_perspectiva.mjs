// esquina_perspectiva.mjs - vista en perspectiva del encuentro de barandales (como la captura de referencia)
// Uso: node 07_tests/esquina_perspectiva.mjs <url> <archivo.png> [e]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const [url, png, e = '1'] = process.argv.slice(2)
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'], defaultViewport: { width: 1400, height: 900 }, protocolTimeout: 600000 })
const p = await b.newPage()
await p.goto(url)
await p.waitForFunction(() => window.__sim && window.__sim.getState().twinReady, { timeout: 300000 })
await p.evaluate((e) => {
  const s = window.__sim, T = s.THREE
  s.setState({ mainMenu: false, uiCompact: true })
  s.cmd.stop()
  s.machine.poseMaster(+e)
  const M = new T.Vector3(0.3, 1.0, -9.95)
  const ex = new T.Vector3().setFromMatrixColumn(s.lock.frame, 0)
  const apex = Math.sign(ex.dot(new T.Vector3(0, 0, -1))) || 1
  const cam = M.clone().addScaledVector(ex, -apex * 2.6).add(new T.Vector3(0, 1.9, 0))
  s.run('viewTo', cam, M.clone().addScaledVector(ex, apex * 1.5).setY(0.7), 0.01)
}, e)
await new Promise((r) => setTimeout(r, 2000))
await p.screenshot({ path: png })
await b.close()
