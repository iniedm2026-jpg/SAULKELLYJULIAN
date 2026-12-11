// web_e2e.mjs - prueba automatizada del simulador en Chrome (puppeteer-core, navegador local).
// Uso: node 07_tests/web_e2e.mjs [url]   (si no se da url, levanta 'vite preview' en 06_web)
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'
import path from 'path'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const OUT = ROOT + '/07_tests'
const SHOTS = OUT + '/screens'
fs.mkdirSync(SHOTS, { recursive: true })
const CHROME = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
].find((p) => fs.existsSync(p))

const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), browser: CHROME, checks: [], console: [], errors: [], screenshots: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}

let server = null
let url = process.argv[2]
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4173', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4173/'
  // esperar a que el servidor responda de verdad (sondeo HTTP)
  for (let i = 0; i < 120; i++) {
    try {
      const r = await fetch(url)
      if (r.ok) break
    } catch (e) {
      /* aun no escucha */
    }
    await sleep(500)
  }
}

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--window-size=1600,900'],
  defaultViewport: { width: 1600, height: 900 },
  protocolTimeout: 600000,
})
try {
  const page = await browser.newPage()
  page.on('console', (m) => {
    const t = m.type()
    if (t === 'error' || t === 'warning') report.console.push({ type: t, text: m.text().slice(0, 400) })
  })
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 600)))
  const t0 = Date.now()
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4 && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  const loadS = (Date.now() - t0) / 1000
  const info = await page.evaluate(() => {
    const s = window.__sim.getState()
    return { stats: s.stats, gl: (() => { const c = document.querySelector('canvas'); const g = c.getContext('webgl2'); const d = g && g.getExtension('WEBGL_debug_renderer_info'); return d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : 'n/a' })() }
  })
  report.renderer = info.gl
  check('GLB cargado y escena lista', true, { seconds: loadS, ...info.stats })
  check('todas las piezas presentes (>= 1000 ocurrencias con geometria)', info.stats.meshes >= 1000, info.stats.meshes)
  await sleep(1500)
  const shot = async (name) => {
    const p = SHOTS + '/' + name + '.png'
    await page.screenshot({ path: p })
    report.screenshots.push(path.basename(p))
  }
  await page.evaluate(() => window.__sim.run('view', 'GENERAL', 0.1))
  await sleep(1200)
  await shot('01_general_retraido')

  // ------------------------------------------------ operacion: extender / parar / continuar / retraer
  // (el recorrido arranca con el barandal extendido: la prueba parte de la posicion retraida)
  await page.evaluate(() => window.__sim.cmd.set(0))
  await sleep(300)
  await page.evaluate(() => window.__sim.cmd.extend())
  await sleep(1800)
  await page.evaluate(() => window.__sim.cmd.stop())
  const mid = await page.evaluate(() => window.__sim.motion.e)
  await sleep(700)
  const mid2 = await page.evaluate(() => window.__sim.motion.e)
  check('PARAR detiene en posicion intermedia', mid > 0.2 && mid < 0.8 && Math.abs(mid - mid2) < 1e-9, { e: mid })
  await shot('02_detenido_a_mitad')
  await page.evaluate(() => window.__sim.cmd.extend())
  await sleep(4200)
  const full = await page.evaluate(() => ({ e: window.__sim.motion.e, a: window.__sim.getState().arm1Deg, L: window.__sim.getState().cylLengthCm }))
  check('EXTENDER continua desde la posicion detenida hasta 100 %', full.e >= 0.999, full)
  await page.evaluate(() => window.__sim.run('view', 'FRONTAL', 0.1))
  await sleep(1200)
  await shot('03_extendido_frontal')
  await page.evaluate(() => { window.__sim.cmd.setSpeed(2); window.__sim.cmd.retract() })
  await sleep(2600)
  const back = await page.evaluate(() => window.__sim.motion.e)
  check('RETRAER a velocidad 2x', back <= 0.001, { e: back })
  await page.evaluate(() => window.__sim.cmd.setSpeed(1))

  // ------------------------------------------------ cinematica: barrido y coherencia de articulaciones
  const sweep = await page.evaluate(() => {
    const { machine, cmd } = window.__sim
    const out = []
    for (let i = 0; i <= 20; i++) {
      const e = i / 20
      machine.mech._last = null
      const st = machine.mech.solve(machine.mech.cylFromMaster(e))
      out.push(st ? { e, ok: Number.isFinite(st.d1) && Number.isFinite(st.d2), d1: st.d1, d2: st.d2 } : { e, ok: false })
    }
    cmd.set(0)
    return out
  })
  check('barrido 0..100 % sin NaN ni singularidades (solver JS)', sweep.every((r) => r.ok), sweep.filter((r) => !r.ok).length)

  // ------------------------------------------------ seleccion de una pieza pequena (tuerca)
  const sel = await page.evaluate(() => {
    const { machine, run, getState } = window.__sim
    const nut = machine.parts.find((p) => p.userData.partType === 'tuerca')
    run('selectPart', nut)
    return getState().selected
  })
  check('seleccion de tuerca con nombre original y archivo', sel && sel.name && sel.file, sel && { name: sel.name, file: sel.file, type: sel.type, parent: sel.parent })
  await page.evaluate(() => window.__sim.run('focusSelected'))
  await sleep(1500)
  await shot('04_tuerca_seleccionada')
  const selArm = await page.evaluate(() => {
    const { machine, run, getState } = window.__sim
    const p = machine.parts.find((q) => q.userData.kinBody === 'SHAFT1' && q.userData.partType === 'brazo_principal')
    run('selectPart', p)
    return getState().selected
  })
  check('informacion de articulacion (brazo principal)', selArm && selArm.joint && selArm.joint.dof === 1, selArm && selArm.joint)
  await page.evaluate(() => window.__sim.run('clearSelection'))

  // ------------------------------------------------ desarmado nivel 3 y armado exacto
  await page.evaluate(() => { window.__sim.setState({ explodeLevel: 3 }); window.__sim.run('view', 'ISOMÉTRICA', 0.1) })
  await sleep(3500)
  await shot('05_desarmado_nivel3')
  const exp = await page.evaluate(() => {
    const { machine } = window.__sim
    let moved = 0
    for (const p of machine.parts) if (p.userData.restPos && p.position.distanceTo(p.userData.restPos) > 1e-4) moved++
    return moved
  })
  check('desarmado: piezas desplazadas (incluida tornilleria)', exp > 500, exp)
  await page.evaluate(() => window.__sim.setState({ explodeLevel: 0 }))
  await sleep(4500)
  const dev = await page.evaluate(() => {
    const { machine } = window.__sim
    let m = 0
    let q = 0
    for (const p of machine.parts) {
      if (!p.userData.restPos) continue
      m = Math.max(m, p.position.distanceTo(p.userData.restPos))
      const a = p.quaternion, b = p.userData.restQuat
      q = Math.max(q, Math.abs(a.x - b.x), Math.abs(a.y - b.y), Math.abs(a.z - b.z), Math.abs(a.w - b.w))
    }
    return { maxPosDev: m, maxQuatDev: q }
  })
  check('ARMAR restaura exactamente las transformaciones originales', dev.maxPosDev < 1e-9 && dev.maxQuatDev < 1e-12, dev)

  // ------------------------------------------------ modos de camara
  for (const [m, n] of [['first', '06_primera_persona'], ['third', '07_tercera_persona'], ['second', '08_segunda_persona']]) {
    await page.evaluate((mm) => window.__sim.run('setMode', mm), m)
    await sleep(1800)
    const st = await page.evaluate(() => ({ mode: window.__sim.getState().cameraMode, p: window.__sim.player.pos.toArray(), g: window.__sim.player.onGround }))
    check('modo ' + m + ' activo (jugador en el suelo)', st.mode === m && st.g, st)
    await shot(n)
  }
  // caminar hacia adelante en 1a persona
  await page.evaluate(() => window.__sim.run('setMode', 'first'))
  await sleep(500)
  const p0 = await page.evaluate(() => window.__sim.player.pos.toArray())
  await page.keyboard.down('KeyW')
  await sleep(1500)
  await page.keyboard.up('KeyW')
  const p1 = await page.evaluate(() => window.__sim.player.pos.toArray())
  const walked = Math.hypot(p1[0] - p0[0], p1[2] - p0[2])
  check('WASD: el jugador camina', walked > 0.5, { walked })
  // ------------------------------------------------ fisica del personaje y vidas
  const holdKey = async (code, ms) => {
    await page.evaluate((c) => window.dispatchEvent(new KeyboardEvent('keydown', { code: c })), code)
    await sleep(ms)
    await page.evaluate((c) => window.dispatchEvent(new KeyboardEvent('keyup', { code: c })), code)
  }
  await page.evaluate(() => { const s = window.__sim; s.cmd.set(1); s.run('restartGame'); s.player.pos.set(0, 0.4, -4); s.player.vel.set(0, 0, 0); s.player.yaw = 0 })
  await sleep(1000)
  const onDeck = await page.evaluate(() => ({ y: window.__sim.player.pos.y, g: window.__sim.player.onGround }))
  check('personaje apoyado sobre la rejilla de la pasarela', onDeck.g && Math.abs(onDeck.y - 0.08) < 0.05, onDeck)
  await holdKey('KeyD', 2500)
  const side = await page.evaluate(() => window.__sim.player.pos.x)
  check('colision: el barandal elevado impide salir de la pasarela', side < 0.3, { x: side })
  await page.evaluate(() => { const s = window.__sim; s.player.pos.set(0, 0.3, -2); s.player.vel.set(0, 0, 0); s.player.yaw = 0 })
  await sleep(500)
  await holdKey('KeyW', 3000)
  const along = await page.evaluate(() => window.__sim.player.pos.z)
  check('camina a lo largo de la pasarela sin atascarse', along < -5.5, { z: along })
  // nueva version: el terreno exterior esta a nivel de la coronacion; se entra a la plataforma de acceso caminando
  // desde el vial (marco local de la esclusa: -Z hacia la plataforma de acceso)
  const stair = await page.evaluate(() => {
    const s = window.__sim
    const L = s.world.layout
    const k = s.lock
    s.player.pos.set(k.stairX - 3, L.landing + 0.05, -k.halfWidth - 16).applyMatrix4(k.frame)
    s.player.vel.set(0, 0, 0)
    s.player.yaw = k.yaw + Math.PI
    return L.landing
  })
  await sleep(800)
  await holdKey('KeyW', 4300)
  const up = await page.evaluate(() => { const s = window.__sim; const q = s.player.pos.clone().applyMatrix4(s.lock.inv); return { y: s.player.pos.y, z: +q.z.toFixed(2), lives: s.getState().lives } })
  check('del vial exterior a la plataforma de acceso caminando, a nivel', Math.abs(up.y - stair) < 0.1 && up.z > -(await page.evaluate(() => window.__sim.lock.halfWidth)) - 12 && up.lives === 3, up)
  await page.evaluate(() => { const s = window.__sim; s.player.pos.set(2.2, 0.4, -4); s.player.vel.set(0, 0, 0) })
  await sleep(2500)
  const fell = await page.evaluate(() => ({ lives: window.__sim.getState().lives, falls: window.__sim.getState().falls, y: window.__sim.player.pos.y }))
  check('caida fuera de la pasarela resta una vida y reaparece en lugar seguro', fell.lives === 2 && fell.falls === 1 && fell.y > -1, fell)
  await shot('12_vidas')
  await page.evaluate(() => window.__sim.run('restartGame'))
  await sleep(300)
  check('reiniciar partida restaura las vidas', (await page.evaluate(() => window.__sim.getState().lives)) === 3)
  const fn = await page.evaluate(() => {
    const { machine, run, getState } = window.__sim
    const p = machine.parts.find((q) => q.userData.partType === 'vastago' || /Hydraulic Cylinders/.test(q.userData.inventorName || ''))
    run('selectPart', p)
    const s = getState().selected
    run('clearSelection')
    return s && s.function
  })
  check('cada pieza muestra su funcion (vastago del cilindro)', fn && /actuador/.test(fn.function), fn && fn.function.slice(0, 90))
  const fnAll = await page.evaluate(() => {
    const { machine } = window.__sim
    const f = machine.functions || {}
    const miss = machine.parts.filter((p) => !f[p.userData.inventorKey]).length
    return { total: machine.parts.length, sinFuncion: miss }
  })
  check('todas las piezas tienen funcion descrita', fnAll.sinFuncion === 0, fnAll)

  // consola fisica
  await page.evaluate(() => { window.__sim.cmd.set(0); window.__sim.run('respawn'); window.__sim.run('pressPanel', 'extend') })
  await sleep(1000)
  const pan = await page.evaluate(() => window.__sim.motion.dir)
  check('consola fisica: EXTENDER', pan === 1, pan)
  await page.evaluate(() => window.__sim.run('pressPanel', 'stop'))

  // ------------------------------------------------ demostracion completa (fases)
  await page.evaluate(() => window.__sim.run('demoStart'))
  const labels = new Set()
  for (let i = 0; i < 40; i++) {
    await sleep(700)
    const d = await page.evaluate(() => window.__sim.getState().demo)
    if (d.label) labels.add(d.label)
    if (!d.active) break
    if (i === 14) await shot('09_demostracion')
  }
  check('demostracion completa ejecuta varias fases', labels.size >= 5, [...labels])
  await page.evaluate(() => window.__sim.run('demoStop'))

  // ------------------------------------------------ rayos X y corte
  await page.evaluate(() => { window.__sim.run('view', 'GENERAL', 0.1); window.__sim.setState({ xray: true }) })
  await sleep(1500)
  await shot('10_rayos_x')
  await page.evaluate(() => window.__sim.setState({ xray: false, clip: { enabled: true, axis: 'x', value: 0 } }))
  await sleep(1200)
  await shot('11_corte')
  await page.evaluate(() => window.__sim.setState({ clip: { enabled: false, axis: 'x', value: 0 } }))
  // rendimiento aproximado (fps en este equipo)
  const fps = await page.evaluate(() => new Promise((res) => {
    let n = 0
    const t0 = performance.now()
    const f = () => { n++; if (performance.now() - t0 < 3000) requestAnimationFrame(f); else res(n / 3) }
    requestAnimationFrame(f)
  }))
  report.fps_headless = fps
  check('render activo (fps medidos en navegador headless)', fps > 1, fps)
} catch (e) {
  report.errors.push('TEST: ' + String(e && e.stack ? e.stack : e).slice(0, 1200))
  console.error(e)
} finally {
  await browser.close()
  if (server) spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
  report.finished = new Date().toISOString()
  report.pageErrors = report.errors.length
  report.passed = report.checks.filter((c) => c.ok).length
  report.failed = report.checks.filter((c) => !c.ok).length
  fs.writeFileSync(OUT + '/web_e2e_report.json', JSON.stringify(report, null, 1))
  console.log('RESUMEN: ' + report.passed + ' OK, ' + report.failed + ' FALLOS, errores de pagina: ' + report.errors.length)
}
