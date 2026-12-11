// debug_page.mjs - evalua una expresion en el simulador (depuracion). Uso: node debug_page.mjs "<js>" [captura.png]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'
const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const server = spawn('npm', ['run', 'preview', '--', '--port', '4174', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
const url = 'http://127.0.0.1:4174/'
for (let i = 0; i < 120; i++) {
  try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
  await sleep(500)
}
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1600,900'], defaultViewport: { width: 1600, height: 900 } })
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => console.log('PAGEERROR', String(e)))
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4, { timeout: 300000, polling: 500 })
  await sleep(800)
  const steps = process.argv[2].split(';;')
  for (const s of steps) {
    if (s.startsWith('wait:')) { await sleep(Number(s.slice(5))); continue }
    if (s.startsWith('shot:')) { await page.screenshot({ path: ROOT + '/07_tests/screens/' + s.slice(5) }); continue }
    const r = await page.evaluate(s)
    console.log(JSON.stringify(r, null, 1))
  }
} finally {
  await browser.close()
  spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
}
