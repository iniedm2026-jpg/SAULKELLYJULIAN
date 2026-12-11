// web_xr_e2e.mjs - TEST VR / MR v2 con un Meta Quest 3 EMULADO (IWER, Meta, MIT; inyectado solo en esta prueba).
// Valida la LOGICA: sesion, INICIO, tracking 6DOF / room-scale con colision, locomocion (stick, giro, teletransporte),
// vidas, menu ergonomico (lado dominante, angulos, zona muerta, minimizado), rayos, consola pulsada fisicamente,
// agarre directo/rayo + inspeccion + devolucion exacta, desarme con desenroscado por giro de muneca, manos
// (hand-tracking), Mixed Reality (passthrough, colocar, rotar, maqueta, anclar) y salida.
// NO sustituye la prueba en el visor fisico (comodidad, rendimiento, tracking real): REQUIERE VALIDACION EN HEADSET.
// Uso: node 07_tests/web_xr_e2e.mjs [url]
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
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), browser: CHROME, emulator: 'IWER 2.5.0 · metaQuest3', note: 'Validacion de logica con visor emulado. REQUIERE VALIDACION EN HEADSET fisico.', checks: [], console: [], errors: [], screenshots: [] }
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
    try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--window-size=1600,900'].concat(url.startsWith('https') ? ['--ignore-certificate-errors'] : []),
  defaultViewport: { width: 1600, height: 900 },
  protocolTimeout: 900000,
})
try {
  const page = await browser.newPage()
  page.on('console', (m) => { const t = m.type(); if (t === 'error') report.console.push({ type: t, text: m.text().slice(0, 300) }) })
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 600)))
  await page.evaluateOnNewDocument(IWER + `
;(function () {
  const d = new IWER.XRDevice(IWER.metaQuest3)
  d.installRuntime({ forceInstall: true })
  try { localStorage.removeItem('pasamanos.prefs.v2') } catch (e) {}
  window.__xrdev = d
})();`)
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4 && window.__sim.getState().worldReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  await sleep(1000)
  const shot = async (n) => { const p = SHOTS + '/' + n + '.png'; await page.screenshot({ path: p }); report.screenshots.push(path.basename(p)) }
  const info = () => page.evaluate(() => window.__sim.run('xrInfo'))
  const dev = (js) => page.evaluate(js)
  const ev = (f, ...a) => page.evaluate(f, ...a)
  const stick = async (hand, x, y, ms) => { await dev(`window.__xrdev.controllers.${hand}.updateAxes('thumbstick', ${x}, ${y})`); await sleep(ms); await dev(`window.__xrdev.controllers.${hand}.updateAxes('thumbstick', 0, 0)`) }
  const btn = async (hand, id, ms = 120) => { await dev(`window.__xrdev.controllers.${hand}.updateButtonValue('${id}', 1)`); await sleep(ms); await dev(`window.__xrdev.controllers.${hand}.updateButtonValue('${id}', 0)`); await sleep(150) }
  // orienta un mando (espacio del visor = local del rig) hacia un punto del mundo
  const aim = (hand, js) => page.evaluate((hand, js) => {
    const s = window.__sim
    const tgt = new Function('s', js)(s)
    const rig = s.xr.rig
    rig.updateMatrixWorld()
    const local = rig.worldToLocal(tgt.clone())
    const c = window.__xrdev.controllers[hand]
    const p = c.position
    const d = new s.THREE.Vector3(local.x - p.x, local.y - p.y, local.z - p.z).normalize()
    const q = new s.THREE.Quaternion().setFromUnitVectors(new s.THREE.Vector3(0, 0, -1), d)
    c.quaternion.set(q.x, q.y, q.z, q.w)
    return local.toArray()
  }, hand, js)
  const btnOn = (panelVar, id) => `
    const P = s.xr.${panelVar}
    P.mesh.updateMatrixWorld()
    const b = P.buttons.find((q) => q.id === '${id}')
    if (!b) throw new Error('boton ${id} no encontrado')
    const u = (b.x + b.w / 2) / P.w, v = 1 - (b.y + b.h / 2) / P.h
    const g = P.mesh.geometry.parameters
    return P.mesh.localToWorld(new s.THREE.Vector3((u - 0.5) * g.width, (v - 0.5) * g.height, 0))`
  const pressBtn = async (panelVar, id, hand = 'right') => {
    await aim(hand, btnOn(panelVar, id))
    await sleep(250)
    const I = await info()
    await btn(hand, 'trigger')
    await sleep(250)
    return I.hover
  }

  check('visor WebXR (Quest 3 emulado) detectado', (await ev(() => window.__sim.getState().xrSupported)) === true)

  // ------------------------------------------------ INICIO (pantalla limpia antes de la simulacion)
  await ev(() => { window.__sim.run('setMode', 'first'); window.__sim.run('respawn') })
  await sleep(500)
  await ev(() => window.__sim.run('enterVR'))
  await page.waitForFunction(() => window.__sim.getState().xr === true, { timeout: 30000, polling: 200 })
  await sleep(1500)
  let I = await info()
  check('sesión inmersiva iniciada (immersive-ar = passthrough disponible)', I.presenting && I.isPresenting && I.sessionMode === 'immersive-ar' && I.canPassthrough, { mode: I.sessionMode, floor: I.floorType })
  check('INICIO: pantalla limpia (sin máquina) con ENTORNO + AJUSTES + INICIAR', I.phase === 'lobby' && I.lobbyOpen && (await ev(() => window.__sim.machine.root.visible === false)))
  const lobbyBtns = await ev(() => window.__sim.xr.lobbyPanel.buttons.map((b) => b.id))
  check('INICIO: NUEVO ESCANEO · USAR ESCANEO EXISTENTE · CONTINUAR SIN ESCANEO · calidad · altura · mano · locomoción · passthrough', ['scan_new', 'scan_existing', 'scan_none', 'q_MEDIA', 'h_fit', 'hand_right', 'loc_smooth', 'env_pass', 'lobby_start'].every((k) => lobbyBtns.includes(k)), lobbyBtns.length)
  await shot('xr2_01_inicio')
  const hv = await pressBtn('lobbyPanel', 'scan_none')
  check('rayo del mando sobre un botón del INICIO (resalta y pulsa)', hv.some((h) => h && h.endsWith(':scan_none')), hv)
  await pressBtn('lobbyPanel', 'env_virtual')
  await pressBtn('lobbyPanel', 'loc_smooth')
  await pressBtn('lobbyPanel', 'lobby_start')
  await sleep(800)
  I = await info()
  check('INICIAR SIMULACIÓN: máquina y esclusa visibles, menú minimizado (⚙)', I.phase === 'sim' && I.miniOpen && !I.menuOpen && I.envMode === 'virtual' && (await ev(() => window.__sim.machine.root.visible)), { phase: I.phase, mini: I.miniOpen })

  // ------------------------------------------------ tracking 6DOF / room-scale
  const hd = await ev(() => ({ head: window.__sim.run('xrInfo').head, feet: window.__sim.player.pos.toArray() }))
  check('1ª persona: ojos a la altura real del visor sobre los pies', Math.abs(hd.head[0] - hd.feet[0]) < 0.05 && Math.abs(hd.head[2] - hd.feet[2]) < 0.05 && hd.head[1] - hd.feet[1] > 1.3, hd)
  const tr = (await info()).tracking
  check('seguimiento: cabeza 6DOF + mandos', /6DOF/.test(tr || '') && /mandos 2/.test(tr || ''), tr)
  const y0h = await ev(() => window.__sim.run('xrInfo').head[1])
  await dev(`window.__xrdev.position.set(window.__xrdev.position.x, 1.0, window.__xrdev.position.z)`)
  await sleep(400)
  const y1h = await ev(() => ({ head: window.__sim.run('xrInfo').head[1], crouch: window.__sim.player.crouch }))
  check('agacharse físicamente baja la altura virtual (y el cuerpo)', y0h - y1h.head > 0.4 && y1h.crouch, { antes: +y0h.toFixed(2), ahora: +y1h.head.toFixed(2) })
  await dev(`window.__xrdev.position.set(window.__xrdev.position.x, 1.6, window.__xrdev.position.z)`)
  await sleep(700)
  const p0 = await ev(() => window.__sim.player.pos.toArray())
  await stick('left', 0, -1, 1500)
  await sleep(300)
  const p1 = await ev(() => window.__sim.player.pos.toArray())
  check('stick izquierdo: camina hacia donde miras', Math.hypot(p1[0] - p0[0], p1[2] - p0[2]) > 0.8, { m: +Math.hypot(p1[0] - p0[0], p1[2] - p0[2]).toFixed(2) })
  const yA = (await info()).rigYaw
  await stick('right', 1, 0, 250)
  await sleep(200)
  check('giro por pasos (30°)', Math.abs(Math.abs((await info()).rigYaw - yA) - Math.PI / 6) < 1e-6)
  await ev(() => { window.__sim.xr.rigYaw = 0 })
  await ev(() => { const s = window.__sim; s.cmd.set(1); s.run('restartGame'); s.player.pos.set(0, 0.4, -4); s.player.vel.set(0, 0, 0) })
  await sleep(1200)
  const onDeck = await ev(() => ({ y: window.__sim.player.pos.y, g: window.__sim.player.onGround }))
  check('VR: apoyado sobre la rejilla de la pasarela', onDeck.g && Math.abs(onDeck.y - 0.08) < 0.05, onDeck)
  await stick('left', 1, 0, 2500)
  check('VR: el barandal elevado impide salir de la pasarela', (await ev(() => window.__sim.player.pos.x)) < 0.3)
  await ev(() => { const s = window.__sim; s.player.pos.set(0, 0.3, -4); s.player.vel.set(0, 0, 0) })
  await sleep(600)
  const hx0 = await dev(`window.__xrdev.position.x`)
  for (let i = 0; i < 50; i++) { await dev(`window.__xrdev.position.set(${hx0 + (i + 1) * 0.04}, 1.6, window.__xrdev.position.z)`); await sleep(40) }
  await sleep(300)
  const room = await ev(() => ({ x: window.__sim.player.pos.x, head: window.__sim.run('xrInfo').head }))
  check('ROOM-SCALE: caminar físicamente desplaza y colisiona (la escena empuja)', room.x < 0.3 && room.x > 0.05 && Math.abs(room.head[0] - room.x) < 0.06, { x: +room.x.toFixed(3) })
  await dev(`window.__xrdev.position.set(${hx0}, 1.6, window.__xrdev.position.z)`)
  await sleep(300)
  await ev(() => { const s = window.__sim; s.player.pos.set(2.2, 0.4, -4); s.player.vel.set(0, 0, 0) })
  await sleep(2500)
  const fell = await ev(() => ({ lives: window.__sim.getState().lives, falls: window.__sim.getState().falls }))
  check('VR: caerse de la pasarela resta una vida', fell.lives === 2 && fell.falls === 1, fell)
  await ev(() => window.__sim.run('xrPress', 'restart'))
  await sleep(300)

  // ------------------------------------------------ MENU ergonomico
  await btn('left', 'x-button')
  await sleep(800)
  I = await info()
  const geo = await ev(() => {
    const s = window.__sim
    const I = s.run('xrInfo')
    const h = I.headLocal
    const m = I.menuLocal
    const d = [m[0] - h[0], m[1] - h[1], m[2] - h[2]]
    const horiz = Math.hypot(d[0], d[2])
    const down = (Math.atan2(-d[1], horiz) * 180) / Math.PI
    // cabeza mirando a -Z (sin girar): lateral positivo = derecha
    const side = (Math.atan2(d[0], -d[2]) * 180) / Math.PI
    return { down, side, dist: Math.hypot(...d) }
  })
  check('menú abierto con X: abajo (15–30°) y al lado dominante derecho (20–35°), no en el centro', I.menuOpen && geo.down >= 15 && geo.down <= 30 && geo.side >= 20 && geo.side <= 35, { abajo_deg: +geo.down.toFixed(1), lado_deg: +geo.side.toFixed(1), dist_m: +geo.dist.toFixed(2) })
  const my0 = (await info()).menuYaw
  const setHeadYaw = (deg) => dev(`(() => { const a = ${deg} * Math.PI / 180; window.__xrdev.quaternion.set(0, Math.sin(a / 2), 0, Math.cos(a / 2)) })()`)
  await setHeadYaw(20)
  await sleep(900)
  const my1 = (await info()).menuYaw
  check('zona muerta: girar poco la cabeza (20°) NO mueve el menú', Math.abs(my1 - my0) < 0.02, { delta_deg: +(((my1 - my0) * 180) / Math.PI).toFixed(2) })
  await setHeadYaw(70)
  await sleep(300)
  const my2 = (await info()).menuYaw
  await sleep(2200)
  const my3 = (await info()).menuYaw
  check('girar mucho (70°): el menú se reposiciona lentamente (suavizado)', my2 - my0 < 0.8 && Math.abs(my3 - (70 * Math.PI) / 180) < 0.1, { a_0_3s_deg: +(((my2 - my0) * 180) / Math.PI).toFixed(1), a_2_5s_deg: +((my3 * 180) / Math.PI).toFixed(1) })
  await setHeadYaw(0)
  await sleep(2500)
  const tabs = await ev(() => window.__sim.xr.menu.buttons.filter((b) => b.id.startsWith('tab_')).map((b) => b.id))
  check('secciones: MECANISMO · INSPECCIÓN · VISTA · ENTORNO · SISTEMA', ['tab_mech', 'tab_insp', 'tab_view', 'tab_env', 'tab_sys'].every((k) => tabs.includes(k)), tabs)
  await shot('xr2_02_menu')
  await ev(() => { window.__sim.cmd.set(0); window.__sim.cmd.stop() })
  await pressBtn('menu', 'extend')
  check('menú (rayo): EXTENDER', (await ev(() => window.__sim.motion.dir)) === 1)
  await pressBtn('menu', 'stop')
  check('menú (rayo): STOP exacto', (await ev(() => window.__sim.motion.dir)) === 0)
  await pressBtn('menu', 'hide')
  I = await info()
  check('OCULTAR minimiza el menú a ⚙', !I.menuOpen && I.miniOpen)
  await pressBtn('miniPanel', 'menu_open')
  check('⚙ vuelve a abrir el menú', (await info()).menuOpen)
  await pressBtn('menu', 'hide')

  // ------------------------------------------------ consola: pulsar FISICAMENTE el boton con el mando
  await ev(() => { const s = window.__sim; s.cmd.set(0); s.run('respawn') })
  await sleep(1200)
  const pokes0 = (await info()).stats.pokes
  // la punta del mando (7 cm delante del agarre) sobre el boton: se corrige la posicion en 4 pasos
  await dev(`window.__xrdev.controllers.right.position.set(0.25, 1.2, -0.45); window.__xrdev.controllers.right.quaternion.set(0, 0, 0, 1)`)
  for (let it = 0; it < 4; it++) {
    await sleep(250)
    await ev(() => {
      const s = window.__sim
      const V = s.THREE.Vector3
      const b = s.world.buttons.find((q) => q.userData.panelButton === 'extend')
      const w = b.getWorldPosition(new V())
      const k = s.xr.ctrls.find((q) => q.handed === 'right')
      const tip = k.grip.localToWorld(new V(0, -0.01, -0.07))
      const rig = s.xr.rig
      rig.updateMatrixWorld()
      const dl = rig.worldToLocal(w.clone()).sub(rig.worldToLocal(tip.clone()))
      const c = window.__xrdev.controllers.right
      c.position.set(c.position.x + dl.x, c.position.y + dl.y, c.position.z + dl.z)
    })
  }
  await sleep(700)
  check('consola física pulsada con la mano/mando (sin rayo)', (await info()).stats.pokes > pokes0 && (await ev(() => window.__sim.motion.dir)) === 1)
  await ev(() => { window.__sim.cmd.stop(); window.__xrdev.controllers.right.position.set(0.25, 1.4, -0.35) })
  await sleep(400)

  // ------------------------------------------------ AGARRE + INSPECCION (rayo) + DEVOLVER exacto
  await ev(() => { window.__sim.interaction.setInteractionMode('inspeccion'); window.__sim.cmd.set(0); window.__sim.machine.poseMaster(0); window.__sim.run('xrPress', 'mode_inspection') })
  await sleep(400)
  const tgtKey = await ev(() => { const p = window.__sim.machine.parts.find((q) => /BRAZO PRINCIPAL 1:1$/.test(q.userData.inventorName || '')); return p.userData.inventorKey })
  // rig (vuelo, quieto) a 1,1 m de la pieza mirando hacia ella (-X)
  const frontOf = (k) => ev((k) => { const s = window.__sim; const p = s.machine.parts.find((q) => q.userData.inventorKey === k); const c = new s.THREE.Box3().setFromObject(p).getCenter(new s.THREE.Vector3()); s.xr.rigYaw = Math.PI / 2; s.xr.rig.position.set(c.x + 1.1, c.y - 1.5, c.z) }, k)
  await frontOf(tgtKey)
  await dev(`window.__xrdev.quaternion.set(0, 0, 0, 1); window.__xrdev.controllers.right.position.set(0.2, 1.35, -0.3)`)
  await sleep(800)
  const before = await ev((k) => window.__sim.machine.parts.find((q) => q.userData.inventorKey === k).matrixWorld.elements.slice(), tgtKey)
  await aim('right', `const p = s.machine.parts.find((q) => q.userData.inventorKey === '${tgtKey}'); return new s.THREE.Box3().setFromObject(p).getCenter(new s.THREE.Vector3())`)
  await sleep(300)
  await dev(`window.__xrdev.controllers.right.updateButtonValue('squeeze', 1)`)
  await sleep(900)
  I = await info()
  const held = I.holds.includes('inspect')
  await dev(`window.__xrdev.controllers.right.position.set(0.1, 1.5, -0.25)`)
  await sleep(400)
  const insp = await ev(() => { const i = window.__sim.interaction.interaction.inspecting; return i ? { name: i.part.userData.inventorName, hidden: !i.part.visible, parent: i.clone.parent && i.clone.parent.type } : null })
  check('AGARRE por rayo (botón lateral) en INSPECCIÓN: la pieza viene a la mano; el original queda en su sitio', held && insp && insp.hidden, insp)
  await dev(`window.__xrdev.controllers.right.updateButtonValue('squeeze', 0)`)
  await sleep(300)
  await shot('xr2_03_inspeccion')
  await ev(() => window.__sim.run('xrPress', 'returnPart'))
  await sleep(1100)
  const after = await ev((k) => ({ m: window.__sim.machine.parts.find((q) => q.userData.inventorKey === k).matrixWorld.elements.slice(), vis: window.__sim.machine.parts.find((q) => q.userData.inventorKey === k).visible, gone: !window.__sim.interaction.interaction.inspecting }), tgtKey)
  let dev1 = 0
  for (let i = 0; i < 16; i++) dev1 = Math.max(dev1, Math.abs(after.m[i] - before[i]))
  check('DEVOLVER PIEZA: regresa exactamente a su posición original', after.vis && after.gone && dev1 < 1e-12, { desviacion: dev1 })

  // ------------------------------------------------ DESARME: desenroscar girando la muneca
  const nut = await ev(() => {
    const s = window.__sim
    s.interaction.setInteractionMode('desarme')
    const I = s.interaction
    const cands = s.machine.parts.filter((p) => p.userData.isFastener && /tuerca/.test(p.userData.partType || '') && p.children.some((c) => c.isMesh))
    for (const p of cands) if (I.canRemove(p).ok) return p.userData.inventorKey
    return null
  })
  await frontOf(nut)
  await sleep(600)
  // AGARRE DIRECTO: la mano (agarre del mando) sobre la tuerca
  for (let it = 0; it < 4; it++) {
    await ev((k) => {
      const s = window.__sim
      const V = s.THREE.Vector3
      const p = s.machine.parts.find((q) => q.userData.inventorKey === k)
      const w = new s.THREE.Box3().setFromObject(p).getCenter(new V())
      const kk = s.xr.ctrls.find((q) => q.handed === 'right')
      const g = kk.grip.getWorldPosition(new V())
      const rig = s.xr.rig
      rig.updateMatrixWorld()
      const dl = rig.worldToLocal(w.clone()).sub(rig.worldToLocal(g.clone()))
      const c = window.__xrdev.controllers.right
      c.position.set(c.position.x + dl.x, c.position.y + dl.y, c.position.z + dl.z)
    }, nut)
    await sleep(250)
  }
  const nutBefore = await ev((k) => { const p = window.__sim.machine.parts.find((q) => q.userData.inventorKey === k); return { pos: p.position.toArray(), q: p.quaternion.toArray() } }, nut)
  await dev(`window.__xrdev.controllers.right.updateButtonValue('squeeze', 1)`)
  await sleep(400)
  I = await info()
  const unscrewing = I.holds.includes('unscrew')
  // girar la muneca alrededor del eje del tornillo: 5 vueltas en pasos de 20°
  await ev(async (k) => {
    const s = window.__sim
    const p = s.machine.parts.find((q) => q.userData.inventorKey === k)
    const axW = p.userData.fastAxis.clone().applyQuaternion(p.getWorldQuaternion(new s.THREE.Quaternion())).normalize()
    const rig = s.xr.rig
    const axL = axW.clone().transformDirection(new s.THREE.Matrix4().copy(rig.matrixWorld).invert()).normalize()
    const c = window.__xrdev.controllers.right
    const q0 = new s.THREE.Quaternion(c.quaternion.x, c.quaternion.y, c.quaternion.z, c.quaternion.w)
    for (let i = 1; i <= 90; i++) {
      const q = new s.THREE.Quaternion().setFromAxisAngle(axL, ((i * 20) * Math.PI) / 180).multiply(q0)
      c.quaternion.set(q.x, q.y, q.z, q.w)
      await new Promise((r) => setTimeout(r, 30))
    }
  }, nut)
  await sleep(300)
  I = await info()
  const rem = await ev((k) => { const s = window.__sim; const p = s.machine.parts.find((q) => q.userData.inventorKey === k); const r = s.interaction.removalOf(p); return { progress: r ? r.progress : 0, removed: s.getState().removedCount } }, nut)
  check('DESARME: tomar la tuerca y GIRAR la muñeca la desenrosca (rotación + traslación axial)', unscrewing && rem.progress >= 1 && I.holds.includes('free'), { progreso: rem.progress, sujecion: I.holds })
  await dev(`window.__xrdev.controllers.right.updateButtonValue('squeeze', 0)`)
  await sleep(300)
  await ev(() => window.__sim.run('xrPress', 'assemble'))
  await sleep(2500)
  const nutAfter = await ev((k) => { const p = window.__sim.machine.parts.find((q) => q.userData.inventorKey === k); return { pos: p.position.toArray(), q: p.quaternion.toArray(), removed: window.__sim.getState().removedCount } }, nut)
  const nd = Math.max(...nutAfter.pos.map((v, i) => Math.abs(v - nutBefore.pos[i])), ...nutAfter.q.map((v, i) => Math.abs(Math.abs(v) - Math.abs(nutBefore.q[i]))))
  check('ARMAR (menú VR): la tuerca vuelve exactamente a su sitio', nutAfter.removed === 0 && nd < 1e-9, { desviacion: nd })
  await ev(() => window.__sim.interaction.setInteractionMode('operacion'))

  // ------------------------------------------------ teletransporte y giro continuo
  await ev(() => { window.__sim.run('xrPress', 'mode_first'); window.__sim.run('xrPress', 'locomotion', 'teleport+room'); window.__sim.run('respawn') })
  await sleep(1200)
  const tp0 = await ev(() => window.__sim.player.pos.toArray())
  await dev(`(() => { const c = window.__xrdev.controllers.left; c.position.set(-0.2, 1.3, -0.3); const a = -0.35; c.quaternion.set(Math.sin(a/2), 0, 0, Math.cos(a/2)) })()`)
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, -1)`)
  await sleep(600)
  const arcVis = await ev(() => { const I = window.__sim.run('xrInfo'); return I.stats.teleports })
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, 0)`)
  await sleep(700)
  const tp1 = await ev(() => ({ p: window.__sim.player.pos.toArray(), n: window.__sim.run('xrInfo').stats.teleports }))
  const tpd = await ev(() => ({ aim: window.__sim.xr.stats.tpAim, last: window.__sim.xr.stats.tpLast }))
  check('TELETRANSPORTE: arco + soltar el stick = salto a superficie transitable', tp1.n > arcVis && Math.hypot(tp1.p[0] - tp0[0], tp1.p[2] - tp0[2]) > 1, { m: +Math.hypot(tp1.p[0] - tp0[0], tp1.p[2] - tp0[2]).toFixed(2), ...tpd })
  await ev(() => { const s = window.__sim; s.save.savePrefs({ turn: 'smooth', locomotion: 'smooth+room' }); s.run('xrPress', 'locomotion', 'smooth+room') })
  await ev(() => { const s = window.__sim; const x = s.run('xrInfo'); void x })
  await ev(() => window.__sim.run('xrPress', 'turn'))
  const turnPref = (await info()).prefs.turn

  // ------------------------------------------------ manos (hand-tracking)
  await dev(`window.__xrdev.primaryInputMode = 'hand'`)
  await sleep(1200)
  I = await info()
  check('HAND TRACKING: las manos sustituyen a los mandos (modelo de articulaciones)', I.isHand.every(Boolean) && I.hands.includes('left') && I.hands.includes('right'), I.isHand)
  const sel0 = I.stats.selects
  await dev(`window.__xrdev.hands.right.updatePinchValue(1)`)
  await sleep(300)
  await dev(`window.__xrdev.hands.right.updatePinchValue(0)`)
  await sleep(300)
  check('pellizco (pinch) = seleccionar / pulsar', (await info()).stats.selects > sel0)
  await shot('xr2_04_manos')
  await dev(`window.__xrdev.primaryInputMode = 'controller'`)
  await sleep(1200)

  // ------------------------------------------------ MIXED REALITY: passthrough + colocar + rotar + maqueta + anclar
  await ev(() => window.__sim.run('xrPress', 'togglePassthrough'))
  await sleep(1200)
  I = await info()
  check('MR: passthrough activo (entorno virtual oculto, fondo transparente)', I.mr && I.envMode === 'passthrough' && I.placeOpen && (await ev(() => window.__sim.world.envGroup ? !window.__sim.world.envGroup.visible : true)), { mr: I.mr, fase: I.mrPhase })
  await dev(`(() => { const c = window.__xrdev.controllers.right; c.position.set(0.2, 1.3, -0.3); const a = -0.6; c.quaternion.set(Math.sin(a/2), 0, 0, Math.cos(a/2)) })()`)
  await sleep(700)
  I = await info()
  const H = I.mrH
  const base = await ev(() => {
    const s = window.__sim
    const bb = s.machine.bbox
    const W0 = new s.THREE.Vector3((bb.min.x + bb.max.x) / 2, bb.min.y, (bb.min.z + bb.max.z) / 2)
    const rig = s.xr.rig
    rig.updateMatrixWorld()
    return rig.worldToLocal(W0.clone()).toArray()
  })
  check('COLOCAR MÁQUINA: la base sigue la retícula sobre el suelo de la habitación (escala real 1:1)', Math.abs(H[1]) < 0.02 && Math.hypot(base[0] - H[0], base[1] - H[1], base[2] - H[2]) < 0.01 && I.rigScale === 1, { H: H.map((v) => +v.toFixed(2)), escala: I.rigScale })
  await btn('right', 'trigger')
  const yawA = (await info()).rigYaw
  await ev(() => window.__sim.run('xrPress', 'place_rotL'))
  await sleep(200)
  const yawB = (await info()).rigYaw
  check('ROTAR antes de confirmar (15°)', Math.abs(yawB - yawA - Math.PI / 12) < 1e-6 && (await info()).mrPhase === 'adjust')
  await ev(() => window.__sim.run('xrPress', 'place_scale'))
  await sleep(300)
  check('modo MAQUETA educativa 1:10 separado (explícito)', (await info()).rigScale === 10)
  // FINAL2: la maqueta muestra la compuerta completa (dos hojas) centrada en el encuentro miter
  const pairAt = () => ev(() => {
    const s = window.__sim
    const bb = s.machine.bbox
    const W0 = new s.THREE.Vector3((bb.min.x + bb.max.x) / 2, bb.min.y, (bb.min.z + bb.max.z) / 2)
    const mid = W0.clone().lerp(W0.clone().applyMatrix4(s.lock.R), 0.5).setY(bb.min.y)
    const rig = s.xr.rig
    rig.updateMatrixWorld()
    return { twin: !!(s.twin.root && s.twin.root.visible), mid: rig.worldToLocal(mid).toArray() }
  })
  const maq = await pairAt()
  const Hm = (await info()).mrH
  check('MAQUETA 1:10: compuerta completa (dos hojas) centrada en el encuentro miter', maq.twin && Math.hypot(maq.mid[0] - Hm[0], maq.mid[1] - Hm[1], maq.mid[2] - Hm[2]) < 0.01, { segundaHoja: maq.twin })
  await shot('xr2_05b_maqueta_dos_hojas')
  await ev(() => window.__sim.run('xrPress', 'place_scale'))
  await sleep(300)
  check('escala real 1:1 en MR: se coloca la hoja original (la segunda queda oculta)', !(await pairAt()).twin && (await info()).rigScale === 1)
  await shot('xr2_05_mr_colocacion')
  await ev(() => window.__sim.run('xrPress', 'place_confirm'))
  await sleep(1200)
  I = await info()
  const saved = await ev(() => JSON.parse(localStorage.getItem('pasamanos.prefs.v2') || '{}'))
  check('CONFIRMAR: máquina anclada espacialmente y colocación guardada', I.mrPhase === 'anchored' && !I.placeOpen && saved.mrPlacement && (saved.mrAnchor || I.canAnchors === false), { ancla: !!saved.mrAnchor, anclas: I.canAnchors, error: I.stats.anchorError })
  await ev(() => window.__sim.run('xrPress', 'togglePassthrough'))
  await sleep(1000)
  I = await info()
  check('volver al entorno virtual (esclusa) desde MR', !I.mr && I.envMode === 'virtual' && I.rigScale === 1)

  // ------------------------------------------------ rendimiento en la sesion emulada y salida
  const fr = await ev(async () => { const a = window.__sim.run('xrInfo').stats.frames; await new Promise((r) => setTimeout(r, 3000)); return (window.__sim.run('xrInfo').stats.frames - a) / 3 })
  report.fps_xr_emulado = fr
  check('bucle XR activo (frames/s en emulación headless)', fr > 1, +fr.toFixed(1))
  report.turnPref = turnPref
  await ev(() => window.__sim.run('exitVR'))
  await page.waitForFunction(() => window.__sim.getState().xr === false, { timeout: 20000, polling: 200 })
  await sleep(600)
  I = await info()
  check('salir: cámara de vuelta a la escena normal', !I.presenting && I.cameraParent === null)
  check('0 errores de página', report.errors.length === 0, report.errors.slice(0, 3))
} catch (e) {
  report.errors.push('TEST: ' + String(e && e.stack ? e.stack : e).slice(0, 1500))
  console.log(e)
} finally {
  await browser.close()
  if (server) spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
  report.finished = new Date().toISOString()
  report.pageErrors = report.errors.length
  report.passed = report.checks.filter((c) => c.ok).length
  report.failed = report.checks.filter((c) => !c.ok).length
  fs.writeFileSync(OUT + (url.startsWith('https') ? '/web_xr_e2e_https_report.json' : '/web_xr_e2e_report.json'), JSON.stringify(report, null, 1))
  console.log('RESUMEN XR: ' + report.passed + ' OK, ' + report.failed + ' FALLOS, errores de pagina: ' + report.errors.length)
}
