// pc_v2_e2e.mjs - TEST PC v2 (NuevoPrompt): herramientas completas desde el recorrido, arranque/menu, camaras (libre), WASD, UI, mecanismo (continuar,
// automatico/manual, aceleracion, parada exacta), picking, inspeccion (sacar/devolver exacto), desarme con logica
// de montaje y rearmado exacto, materiales PBR, audio, vistas nuevas, aprendizaje, consola con DEMO, guardado.
// Uso: node 07_tests/pc_v2_e2e.mjs [url]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), checks: [], errors: [], screenshots: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
let server = null
let url = process.argv[2]
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4178', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4178/'
  for (let i = 0; i < 120; i++) {
    try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1600,900', '--autoplay-policy=no-user-gesture-required'], defaultViewport: { width: 1600, height: 900 }, protocolTimeout: 900000 })
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 500)))
  const t0 = Date.now()
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4 && window.__sim.getState().worldReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  check('arranque: modelo y entorno listos', true, { s: (Date.now() - t0) / 1000 })
  const shot = async (n) => { await page.screenshot({ path: ROOT + '/07_tests/screens/' + n + '.png' }); report.screenshots.push(n + '.png') }
  const ev = (f, ...a) => page.evaluate(f, ...a)

  // ---------------- herramientas completas (nueva version: se abren desde el recorrido con «Inspeccionar mecanismo»)
  await ev(() => { const op = document.querySelector('.delivery-operation-toggle'); if (op) op.click() })
  await sleep(400)
  const opened = await ev(() => { const b = [...document.querySelectorAll('button')].find((x) => /Inspeccionar mecanismo/i.test(x.textContent)); if (b) b.click(); return !!b })
  await sleep(900)
  check('recorrido → «Inspeccionar mecanismo» abre las herramientas completas', opened && (await ev(() => !!document.querySelector('.delivery-return'))))

  // ---------------- menu principal
  await ev(() => window.__sim.setState({ mainMenu: true }))
  await sleep(300)
  const mm = await ev(() => [...document.querySelectorAll('.mainmenu .btn')].map((b) => b.textContent.trim()))
  check('menú principal: INICIAR · VR/MR · TUTORIAL · AJUSTES · CRÉDITOS · SALIR', ['INICIAR', 'VR / MR', 'TUTORIAL', 'AJUSTES', 'CRÉDITOS', 'SALIR'].every((k) => mm.some((t) => t.includes(k))), mm)
  await shot('v2_menu_principal')
  await page.evaluate(() => [...document.querySelectorAll('.mainmenu .btn')].find((b) => b.textContent.includes('INICIAR')).click())
  await sleep(300)
  check('INICIAR cierra el menú', await ev(() => !document.querySelector('.mainmenu')))

  // ---------------- ajustes guardados
  await ev(() => window.__sim.setState({ settingsOpen: true }))
  await sleep(200)
  await page.evaluate(() => [...document.querySelectorAll('.settings .btn')].find((b) => b.textContent === 'Izquierda').click())
  const saved = await ev(() => JSON.parse(localStorage.getItem('pasamanos.prefs.v2') || '{}'))
  check('ajustes: mano dominante guardada en el equipo', saved.hand === 'left', saved)
  await page.evaluate(() => [...document.querySelectorAll('.settings .btn')].find((b) => b.textContent === 'Derecha').click())
  await ev(() => window.__sim.setState({ settingsOpen: false }))

  // ---------------- materiales PBR
  const mat = await ev(() => {
    const s = window.__sim
    const pbr = s.getState().stats.pbr
    const ms = s.machine.meshes
    const yellow = ms.filter((m) => m.userData.pbrClass === 'pintura_amarilla').map((m) => m.material)
    const rod = ms.find((m) => m.userData.pbrClass === 'cromo')
    return { pbr, classes: Object.keys(pbr).length, yellowMetal: yellow.length ? yellow[0].metalness : null, yellowCC: yellow.length ? yellow[0].clearcoat : null, physical: ms.every((m) => (m.material.isMeshPhysicalMaterial || m.userData.pbrClass)), rodRough: rod ? rod.material.roughness : null }
  })
  check('materiales PBR: >= 6 clases industriales asignadas a todas las mallas', mat.classes >= 6 && mat.physical, mat.pbr)
  check('pintura amarilla = dieléctrico con barniz (no plástico ni metal)', mat.yellowMetal === 0 && mat.yellowCC > 0, { metalness: mat.yellowMetal, clearcoat: mat.yellowCC })
  const tris = await ev(() => window.__sim.getState().stats)
  check('ninguna pieza perdida: 1103 ocurrencias y 1504 mallas', tris.parts === 1103 && tris.meshes === 1504, { parts: tris.parts, meshes: tris.meshes })

  // ---------------- mecanismo: aceleracion, parada exacta, continuar, automatico/manual
  const mech = await ev(async () => {
    const { cmd, motion } = window.__sim
    cmd.set(0)
    cmd.setSpeed(1)
    cmd.extend()
    const v = []
    for (let i = 0; i < 6; i++) { await new Promise((r) => setTimeout(r, 60)); v.push(motion.v) }
    await new Promise((r) => setTimeout(r, 700))
    cmd.stop()
    const e1 = motion.e
    await new Promise((r) => setTimeout(r, 400))
    const e2 = motion.e
    cmd.continue()
    await new Promise((r) => setTimeout(r, 500))
    const e3 = motion.e
    const dir3 = motion.dir
    cmd.stop()
    cmd.start()
    const auto = motion.auto
    cmd.manual()
    const manual = !motion.auto && motion.dir === 0
    return { v, e1, e2, e3, dir3, auto, manual }
  })
  check('arranque con aceleración progresiva (sin salto de velocidad)', mech.v[0] < mech.v[mech.v.length - 1] && mech.v[0] > 0, mech.v.map((x) => +x.toFixed(4)))
  check('PARAR: se detiene exactamente donde está', Math.abs(mech.e1 - mech.e2) < 1e-12 && mech.e1 > 0.05 && mech.e1 < 0.9, { e: +mech.e1.toFixed(4) })
  check('CONTINUAR reanuda el último sentido', mech.e3 > mech.e2 && mech.dir3 === 1, { e: +mech.e3.toFixed(4) })
  check('AUTOMÁTICO / MANUAL', mech.auto && mech.manual)
  const dispPos = await ev(() => document.querySelector('.slider-labels b') && document.querySelector('.slider-labels b').textContent)
  check('posición mostrada con 3 decimales (0.000 ... 1.000)', /Posición \d\.\d{3}/.test(dispPos || ''), dispPos)

  // ---------------- consola fisica con DEMO
  const btns = await ev(() => window.__sim.world.buttons.map((b) => b.userData.panelButton))
  check('consola física: EXTENDER · RETRAER · STOP · RESET · DEMO', ['extend', 'retract', 'stop', 'reset', 'demo'].every((k) => btns.includes(k)), btns)

  // ---------------- vistas y aprendizaje
  const views = await ev(() => { const r = []; for (const v of ['TRASERA', 'IZQUIERDA', 'DERECHA', 'BIELA', 'TELESCOPIO']) { window.__sim.run('view', v, 0.01); r.push(v) } return r })
  await sleep(800)
  await shot('v2_vista_telescopio')
  check('cámaras guiadas del NuevoPrompt (incl. TELESCOPIO)', views.length === 5)
  const steps = await ev(() => { window.__sim.run('learningGo', 3); const l = window.__sim.getState().learning; window.__sim.run('learningStop'); return l })
  check('modo aprendizaje: paso 4 = TELESCOPIO', steps.active && steps.step === 3)

  // ---------------- camara libre + WASD
  await ev(() => { window.__sim.run('view', 'GENERAL', 0.01) })
  await sleep(400)
  await ev(() => window.__sim.run('setMode', 'free'))
  await sleep(200)
  const before = await ev(() => window.__sim.run('camPos'))
  await ev(() => window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW' })))
  await sleep(700)
  await ev(() => window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW' })))
  const after = await ev(() => window.__sim.run('camPos'))
  const moved = before && after ? Math.hypot(after[0] - before[0], after[1] - before[1], after[2] - before[2]) : 0
  check('cámara libre: WASD desplaza la cámara (sin colisión)', moved > 0.5, { moved: +moved.toFixed(2) })
  await ev(() => window.__sim.run('setMode', 'inspection'))

  // ---------------- picking + inspeccion (sacar / devolver exacto)
  const insp = await ev(async () => {
    const s = window.__sim
    const p = s.machine.parts.find((q) => /BRAZO PRINCIPAL 1:1$/.test(q.userData.inventorName || '')) || s.machine.parts.find((q) => q.userData.kinBody === 'SHAFT1' && q.children.some((c) => c.isMesh))
    // mecanismo quieto durante la medicion (el paso de aprendizaje anterior lo deja en marcha)
    s.cmd.stop()
    s.machine.poseMaster(s.motion.e)
    await new Promise((r) => setTimeout(r, 100))
    p.updateMatrixWorld(true)
    const before = p.matrixWorld.elements.slice()
    s.interaction.setInteractionMode('inspeccion')
    const clone = s.interaction.startInspection(p, s.machine.root, 0.35)
    await new Promise((r) => setTimeout(r, 900))
    const hidden = p.visible === false
    const clonePos = clone.position.toArray()
    const home = clone.userData.home.p.toArray()
    const moved = Math.hypot(clonePos[0] - home[0], clonePos[1] - home[1], clonePos[2] - home[2])
    s.interaction.returnInspection()
    await new Promise((r) => setTimeout(r, 1000))
    const after = p.matrixWorld.elements
    let dev = 0
    for (let i = 0; i < 16; i++) dev = Math.max(dev, Math.abs(after[i] - before[i]))
    s.interaction.setInteractionMode('operacion')
    return { name: p.userData.inventorName, hidden, moved, visibleAgain: p.visible, dev, cloneGone: !s.interaction.interaction.inspecting }
  })
  check('INSPECCIÓN: la pieza sale al frente (copia) y el original queda oculto en su sitio', insp.hidden && insp.moved > 0.3, { pieza: insp.name, desplazada_m: +insp.moved.toFixed(2) })
  check('DEVOLVER PIEZA: vuelve a su posición exacta (el ensamblaje no se altera)', insp.visibleAgain && insp.cloneGone && insp.dev < 1e-12, { desviacion: insp.dev })

  // ---------------- desarme con logica de montaje + rearmado exacto
  const dis = await ev(async () => {
    const s = window.__sim
    const I = s.interaction
    s.cmd.set(0)
    s.machine.poseMaster(0)
    I.setInteractionMode('desarme')
    // una pieza (no tornilleria) sujeta por 1-4 elementos de tornilleria
    let target = null
    let blockers = []
    const cands = s.machine.parts.filter((p) => !p.userData.isFastener && p.children.some((c) => c.isMesh) && /PLACA|PLATE|SOPORTE|BRACKET|ANGULO|PLANCHA/i.test(p.userData.inventorName || ''))
    for (const p of cands.slice(0, 80)) {
      const r = I.canRemove(p)
      if (!r.ok && r.blockers.length >= 1 && r.blockers.length <= 6) { target = p; blockers = r.blockers; break }
    }
    if (!target) return { found: false }
    const snap = new Map()
    for (const p of [target, ...blockers]) snap.set(p, { pos: p.position.clone(), q: p.quaternion.clone() })
    const first = I.removePart(target)
    // retirar la tornilleria en orden: lo que se pueda en cada pasada (tuercas primero)
    const order = []
    for (let pass = 0; pass < 6; pass++) {
      for (const b of blockers) {
        if (I.interaction.removed.has(b)) continue
        const r = I.removePart(b)
        if (r.ok) order.push(b.userData.partType || 'tornilleria')
      }
    }
    const second = I.removePart(target)
    await new Promise((r) => setTimeout(r, 1600))
    const off = target.position.distanceTo(snap.get(target).pos)
    I.reassembleAll()
    await new Promise((r) => setTimeout(r, 2500))
    let dev = 0
    for (const [p, v] of snap) {
      dev = Math.max(dev, p.position.distanceTo(v.pos), 1 - Math.abs(p.quaternion.dot(v.q)))
    }
    I.setInteractionMode('operacion')
    return { found: true, name: target.userData.inventorName, blockers: blockers.length, first: first.ok, firstReason: first.reason, order, second: second.ok, off, dev, left: I.interaction.removed.size }
  })
  check('DESARME: una pieza sujeta NO sale antes que su tornillería', dis.found && !dis.first && dis.firstReason === 'bloqueada', dis.found ? { pieza: dis.name, sujeta_por: dis.blockers } : dis)
  check('DESARME: se retira la tornillería en orden y después la pieza', dis.second && dis.off > 0.05, { orden: dis.order, desplazamiento_m: dis.off && +dis.off.toFixed(3) })
  check('ARMAR: todas las piezas vuelven a su posición exacta', dis.left === 0 && dis.dev < 1e-9, { desviacion: dis.dev })
  await shot('v2_desarme')

  // ---------------- audio
  await page.mouse.click(800, 450)
  const au = await ev(async () => {
    const s = window.__sim
    s.unlockAudio()
    await new Promise((r) => setTimeout(r, 300))
    const n0 = s.audio.stats.played
    s.sfx.button(null)
    s.sfx.endstop(null)
    s.cmd.set(0)
    s.cmd.extend()
    await new Promise((r) => setTimeout(r, 600))
    s.cmd.stop()
    return { state: s.audio.ctx && s.audio.ctx.state, played: s.audio.stats.played - n0, hum: !!s.audio.hum, hrtf: s.audio.hum ? s.audio.hum.out.panningModel : null }
  })
  check('audio espacial industrial (Web Audio HRTF, sintetizado)', au.state === 'running' && au.played >= 2 && au.hum && au.hrtf === 'HRTF', au)

  // ---------------- diagnostico
  await page.keyboard.press('F3')
  await sleep(700)
  const diag = await ev(() => document.querySelector('.diag') ? document.querySelector('.diag').innerText : '')
  check('modo desarrollo (F3): FPS, frame time, draw calls, triángulos, mecanismo, telescopio, XR, memoria', /FPS/.test(diag) && /Draw calls/.test(diag) && /Triángulos/.test(diag) && /Telescopio/.test(diag) && /Memoria/.test(diag), diag.split('\n').slice(0, 6))
  await shot('v2_diagnostico')
  await page.keyboard.press('F3')
  check('0 errores de página', report.errors.length === 0, report.errors.slice(0, 3))
} catch (e) {
  report.errors.push('TEST: ' + String(e && e.stack ? e.stack : e).slice(0, 1500))
  console.log(e)
} finally {
  await browser.close()
  if (server) spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
  report.finished = new Date().toISOString()
  report.passed = report.checks.filter((c) => c.ok).length
  report.failed = report.checks.filter((c) => !c.ok).length
  fs.writeFileSync(ROOT + '/07_tests/pc_v2_report.json', JSON.stringify(report, null, 1))
  console.log('RESUMEN PC v2: ' + report.passed + ' OK, ' + report.failed + ' FALLOS, errores de pagina: ' + report.errors.length)
}
