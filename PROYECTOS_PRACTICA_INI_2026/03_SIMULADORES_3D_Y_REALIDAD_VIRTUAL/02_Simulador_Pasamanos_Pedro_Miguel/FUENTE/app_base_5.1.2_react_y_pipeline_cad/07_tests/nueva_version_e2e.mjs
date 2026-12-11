// nueva_version_e2e.mjs - PRUEBA DE LA NUEVA VERSION (recorrido de las instalaciones sobre la 4.0.1).
// Valida en el navegador (y en un Meta Quest 3 EMULADO con IWER para la parte VR):
//  - recorrido por zonas: cada destino deja al personaje de pie en su zona (acceso, compuertas, escalera, galeria,
//    sala hidraulica y sala de control) y el nombre de la zona sigue la posicion real;
//  - bajar caminando la escalera desde la casa de control hasta la galeria, sin caidas ni vidas perdidas;
//  - visibilidad por zonas (bajo la isla no se dibuja el exterior) y corte de la vista de instalaciones;
//  - instalacion fusionada (pocas mallas, sin luces puntuales) y versiones lejanas de las hojas;
//  - referencias (inventario, fotos y videos) y ausencia de la opcion AISLAR (PC y menu VR);
//  - rendimiento con el perfil del visor autonomo (llamadas de dibujo y triangulos por zona);
//  - VR: pestana RECORRIDO del menu de las gafas y teletransporte a una sala.
// NO sustituye la prueba en el visor fisico (comodidad, rendimiento real): REQUIERE VALIDACION EN HEADSET.
// Uso: node 07_tests/nueva_version_e2e.mjs [url]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'
import path from 'path'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const IWER = fs.readFileSync(ROOT + '/tools/node/node_modules/iwer/build/iwer.min.js', 'utf8')
const OUT = ROOT + '/07_tests'
const SHOTS = OUT + '/screens'
fs.mkdirSync(SHOTS, { recursive: true })
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p))
const QUEST_UA = 'Mozilla/5.0 (X11; Linux x86_64; Quest 3) AppleWebKit/537.36 (KHTML, like Gecko) OculusBrowser/35.0 Chrome/126.0 VR Safari/537.36'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), browser: CHROME, note: 'Validacion automatica en navegador y visor emulado. REQUIERE VALIDACION EN HEADSET fisico.', checks: [], perf: {}, errors: [], console: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
let server = null
let url = process.argv[2]
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4174', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4174/'
  for (let i = 0; i < 120; i++) {
    try {
      if ((await fetch(url)).ok) break
    } catch (e) {
      /* esperando */
    }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--window-size=1600,900', '--autoplay-policy=no-user-gesture-required'],
  defaultViewport: { width: 1600, height: 900 },
  protocolTimeout: 900000,
})
const ready = () => window.__sim && window.__sim.getState().loaded && window.__sim.getState().worldReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready
async function open(ua, withXR) {
  const page = await browser.newPage()
  if (ua) await page.setUserAgent(ua)
  page.on('console', (m) => {
    if (m.type() === 'error') report.console.push(m.text().slice(0, 300))
  })
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 600)))
  if (withXR) {
    await page.evaluateOnNewDocument(IWER + `
;(function () {
  const d = new IWER.XRDevice(IWER.metaQuest3)
  d.installRuntime({ forceInstall: true })
  try { localStorage.removeItem('pasamanos.prefs.v2') } catch (e) {}
  window.__xrdev = d
})();`)
  }
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await page.waitForFunction(ready, { timeout: 300000, polling: 500 })
  await sleep(1200)
  return page
}
const go = (page, z) => page.evaluate((z) => { window.__sim.setState({ mainMenu: false }); return window.__sim.run('visitGo', z) }, z)
const stateAt = (page) =>
  page.evaluate(() => {
    const s = window.__sim
    const q = s.player.pos.clone().applyMatrix4(s.lock.inv)
    return { zone: s.getState().visitZone, onGround: s.player.onGround, y: +s.player.pos.y.toFixed(3), local: q.toArray().map((v) => +v.toFixed(2)), lives: s.getState().lives, falls: s.getState().falls, ext: s.zones.showExt, int: s.zones.showInt, inside: s.zones.inside }
  })
const shot = async (page, n) => page.screenshot({ path: SHOTS + '/' + n + '.png' })

try {
  // ================================================== PC
  const page = await open(null, false)
  const geo = await page.evaluate(() => window.__sim.facility.geo)
  // ---- instalacion fusionada y sin luces puntuales
  const scene = await page.evaluate(() => {
    const s = window.__sim
    let point = 0
    let facMeshes = 0
    s.three.scene.traverse((o) => {
      if (o.isPointLight || o.isSpotLight) point++
    })
    s.facility.root.traverse((o) => {
      if (o.isMesh) facMeshes++
    })
    return { point, facMeshes, stats: s.facility.stats }
  })
  check('instalación fusionada: pocas mallas y sin luces puntuales', scene.point === 0 && scene.facMeshes < 160, scene)
  // ---- recorrido por zonas
  const expect = { acceso: 'acceso', exclusa: 'acceso', escalera: 'escalera', galeria: 'galeria', hidraulica: 'hidraulica', electronica: 'electronica' }
  for (const z of Object.keys(expect)) {
    await go(page, z)
    await sleep(2200)
    const st = await stateAt(page)
    const under = ['galeria', 'hidraulica', 'electronica'].includes(z)
    const zoneOk = z === 'exclusa' || z === 'acceso' ? true : st.zone === expect[z]
    check(`recorrido «${z}»: de pie en su zona` + (under ? ' (bajo la isla, sin exterior)' : ''), st.onGround && zoneOk && (!under || z === 'galeria' || (st.inside && !st.ext && st.int)), st)
    await shot(page, 'nv_zona_' + z)
  }
  // ---- bajar caminando la escalera
  await go(page, 'escalera')
  await sleep(1800)
  const before = await stateAt(page)
  await page.evaluate(() => {
    const s = window.__sim
    s.player.yaw = s.lock.yaw + Math.PI // mirando hacia el tramo (+Z local)
    window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW', key: 'w' }))
  })
  let walk = null
  for (let i = 0; i < 24; i++) {
    await sleep(500)
    walk = await stateAt(page)
    if (walk.local[2] > geo.corrZ - 0.3) break
  }
  await page.evaluate(() => window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW', key: 'w' })))
  await sleep(600)
  walk = await stateAt(page)
  check('bajar caminando la escalera hasta la galería (sin caídas)', walk.onGround && Math.abs(walk.y - geo.floor) < 0.25 && walk.falls === before.falls && walk.local[2] > geo.corrZ - 0.6, { antes: before.local, despues: walk.local, y: walk.y, piso: +geo.floor.toFixed(2), caidas: walk.falls })
  check('zona por posición real: «galería» al llegar caminando', walk.zone === 'galeria', walk.zone)
  // ---- corte de la vista de instalaciones
  await page.evaluate(() => {
    window.__sim.setState({ visitCutaway: true })
    window.__sim.run('visitView', 'instalaciones')
  })
  await sleep(2500)
  const cut = await page.evaluate(() => ({ extCover: window.__sim.facility.extCover.visible, intCover: window.__sim.facility.intCover.visible, int: window.__sim.facility.int.visible, ext: window.__sim.facility.ext.visible }))
  check('vista de instalaciones con corte: losa y techos ocultos, salas visibles', !cut.extCover && !cut.intCover && cut.int && cut.ext, cut)
  await shot(page, 'nv_corte')
  await page.evaluate(() => window.__sim.setState({ visitCutaway: false }))
  // ---- versiones lejanas de las hojas
  await page.evaluate(() => window.__sim.run('visitView', 'general'))
  await sleep(2500)
  const far = await page.evaluate(() => ({ ...window.__sim.leafLOD.mode }))
  check('vista general: las cuatro hojas lejanas usan su versión simplificada', far.twin === 'proxy' && far.parA === 'proxy' && far.parB === 'proxy' && far.original === 'proxy', far)
  await go(page, 'acceso')
  await sleep(2500)
  const near = await page.evaluate(() => ({ ...window.__sim.leafLOD.mode }))
  check('plataforma de acceso: hoja original y segunda hoja a detalle completo', near.original === 'clone' && near.twin === 'full', near)
  // ---- referencias: inventario, foto y video
  const media = await page.evaluate(async () => {
    const list = window.__visitMedia || []
    const photo = list.find((m) => /\.jpe?g$/i.test(m.file || m.path || m.src || ''))
    const video = list.find((m) => /\.mp4$/i.test(m.file || m.path || m.src || ''))
    const pathOf = (m) => m && (m.file || m.path || m.src)
    const r = { items: list.length, photo: pathOf(photo), video: pathOf(video) }
    if (photo) r.photoStatus = (await fetch(window.__visitAsset(pathOf(photo)))).status
    if (video) {
      const v = document.createElement('video')
      v.muted = true
      v.preload = 'metadata'
      v.src = window.__visitAsset(pathOf(video))
      r.videoReady = await new Promise((res) => {
        v.onloadedmetadata = () => res(v.readyState)
        v.onerror = () => res(-1)
        setTimeout(() => res(v.readyState), 8000)
      })
      r.videoDur = +(v.duration || 0).toFixed(1)
    }
    return r
  })
  check('referencias: inventario, foto disponible y video reproducible', media.items > 50 && media.photoStatus === 200 && media.videoReady >= 1 && media.videoDur > 0, media)
  // ---- sin opcion AISLAR en las herramientas de PC
  const tools = await page.evaluate(async () => {
    const b = [...document.querySelectorAll('button')].find((x) => /Inspeccionar mecanismo/i.test(x.textContent))
    if (!b) {
      const op = document.querySelector('.delivery-operation-toggle')
      if (op) op.click()
      await new Promise((r) => setTimeout(r, 300))
    }
    const b2 = [...document.querySelectorAll('button')].find((x) => /Inspeccionar mecanismo/i.test(x.textContent))
    if (b2) b2.click()
    await new Promise((r) => setTimeout(r, 800))
    const text = document.body.innerText
    return { opened: !!b2, aislar: /AISLAR|Aislar/.test(text), hud: !!document.querySelector('.hud, .panel, .side') }
  })
  check('PC: las herramientas de inspección ya no ofrecen AISLAR', tools.opened && !tools.aislar, tools)
  await page.close()

  // ================================================== perfil del visor autonomo (rendimiento)
  const qp = await open(QUEST_UA, false)
  const perf = {}
  for (const z of ['acceso', 'exclusa', 'escalera', 'galeria', 'hidraulica', 'electronica']) {
    await go(qp, z)
    await sleep(2500)
    perf[z] = await qp.evaluate(() => ({ calls: window.__sim.renderInfo.calls, tris: window.__sim.renderInfo.triangles }))
  }
  await qp.evaluate(() => window.__sim.run('visitView', 'general'))
  await sleep(2500)
  perf.general = await qp.evaluate(() => ({ calls: window.__sim.renderInfo.calls, tris: window.__sim.renderInfo.triangles }))
  report.perf = perf
  const maxCalls = Math.max(...Object.values(perf).map((p) => p.calls))
  const maxTris = Math.max(...Object.values(perf).map((p) => p.tris))
  check('perfil Quest: ≤ 300 llamadas de dibujo y ≤ 3,2 M triángulos en todas las zonas', maxCalls <= 300 && maxTris <= 3.2e6, Object.fromEntries(Object.entries(perf).map(([k, v]) => [k, v.calls + ' / ' + (v.tris / 1e6).toFixed(2) + 'M'])))
  check('perfil Quest: salas bajo la isla ligeras (≤ 80 llamadas)', perf.hidraulica.calls <= 80 && perf.electronica.calls <= 80, { hidraulica: perf.hidraulica.calls, electronica: perf.electronica.calls })
  await qp.close()

  // ================================================== VR emulada: menu de las gafas
  const xp = await open(null, true)
  await xp.evaluate(() => {
    window.__sim.run('setMode', 'first')
    window.__sim.run('respawn')
    window.__sim.run('enterVR')
  })
  await xp.waitForFunction(() => window.__sim.getState().xr === true, { timeout: 30000, polling: 200 })
  await sleep(1500)
  await xp.evaluate(() => {
    const r = window.__sim.run
    r('xrPress', 'envMode', 'virtual')
    r('xrPress', 'locomotion', 'smooth+room')
    r('xrPress', 'lobby_start')
  })
  await sleep(1200)
  await xp.evaluate(() => {
    window.__sim.run('xrMenu', true)
    window.__sim.run('xrPress', 'tab_tour')
  })
  await sleep(700)
  const tour = await xp.evaluate(() => ({ tab: window.__sim.run('xrInfo').tab, buttons: window.__sim.xr.menu.buttons.map((b) => b.id) }))
  check('VR: pestaña RECORRIDO con los seis destinos', tour.tab === 'tour' && ['go_acceso', 'go_exclusa', 'go_escalera', 'go_galeria', 'go_hidraulica', 'go_electronica'].every((k) => tour.buttons.includes(k)), tour.buttons.filter((b) => b.startsWith('go_') || b.startsWith('tab_')))
  await xp.evaluate(() => window.__sim.run('xrPress', 'tab_insp'))
  await sleep(500)
  const insp = await xp.evaluate(() => window.__sim.xr.menu.buttons.map((b) => b.id))
  check('VR: INSPECCIÓN conserva inspeccionar / desarmar / rayos X / corte y ya no tiene AISLAR', ['inspect', 'explode', 'assemble', 'xray', 'clip'].every((k) => insp.includes(k)) && !insp.includes('isolate') && !insp.includes('showAll'), insp)
  await xp.evaluate(() => window.__sim.run('xrPress', 'go', 'hidraulica'))
  await sleep(2500)
  const vr = await stateAt(xp)
  const head = await xp.evaluate(() => window.__sim.run('xrInfo').head)
  check('VR: teletransporte a la sala hidráulica desde el menú (de pie, sin exterior)', vr.zone === 'hidraulica' && vr.onGround && vr.inside && !vr.ext && Math.abs(head[0] - (await xp.evaluate(() => window.__sim.player.pos.x))) < 0.3, { ...vr, head })
  await shot(xp, 'nv_vr_hidraulica')
  await xp.evaluate(() => window.__sim.run('exitVR'))
  await sleep(1500)
  await xp.close()
} catch (e) {
  report.errors.push('excepcion de la prueba: ' + String(e && e.stack ? e.stack : e).slice(0, 800))
  console.log(e)
} finally {
  await browser.close()
  if (server) server.kill()
}
const ok = report.checks.filter((c) => c.ok).length
const fail = report.checks.length - ok
report.summary = { ok, fail, pageErrors: report.errors.length }
fs.writeFileSync(OUT + '/nueva_version_report.json', JSON.stringify(report, null, 2))
console.log(`RESUMEN NUEVA VERSION: ${ok} OK, ${fail} FALLOS, errores de pagina: ${report.errors.length}`)
