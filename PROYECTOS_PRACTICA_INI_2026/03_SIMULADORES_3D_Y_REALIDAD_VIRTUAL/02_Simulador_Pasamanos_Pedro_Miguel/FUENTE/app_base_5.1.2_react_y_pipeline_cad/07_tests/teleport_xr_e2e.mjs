// teleport_xr_e2e.mjs - PRUEBA DEL TELETRANSPORTE EN VR (Meta Quest 3 emulado con IWER).
// El mando izquierdo se coloca justo encima del destino apuntando hacia abajo: el arco real del simulador cae en ese
// punto. Casos: hueco visual de la rejilla (hoja original y segunda hoja), agua, estructura del mecanismo, punto
// junto al barandal elevado (sin espacio para el usuario), apuntar al menu (sin conflicto) y apoyo continuo.
// Uso: node 07_tests/teleport_xr_e2e.mjs <url>
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import fs from 'fs'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const IWER = fs.readFileSync(ROOT + '/tools/node/node_modules/iwer/build/iwer.min.js', 'utf8')
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p))
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), emulator: 'IWER · metaQuest3', checks: [], errors: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
const url = process.argv[2]
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1400,800'], defaultViewport: { width: 1400, height: 800 }, protocolTimeout: 900000 })
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 500)))
  await page.evaluateOnNewDocument(IWER + `
;(function () {
  const d = new IWER.XRDevice(IWER.metaQuest3)
  d.installRuntime({ forceInstall: true })
  try { localStorage.removeItem('pasamanos.prefs.v2') } catch (e) {}
  window.__xrdev = d
})();`)
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await page.waitForFunction(() => window.__sim && window.__sim.nav && window.__sim.nav.ready && window.__sim.getState().twinReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  const ev = (f, ...a) => page.evaluate(f, ...a)
  const dev = (js) => page.evaluate(js)
  await ev(() => window.__sim.setState({ mainMenu: false }))
  await ev(() => {
    window.__sim.run('setMode', 'first')
    window.__sim.run('respawn')
  })
  await sleep(500)
  await ev(() => window.__sim.run('enterVR'))
  await page.waitForFunction(() => window.__sim.getState().xr === true, { timeout: 30000, polling: 200 })
  await sleep(1500)
  for (const [id, arg] of [['scan_none'], ['envMode', 'virtual'], ['lobby_start']]) {
    await ev((id, arg) => window.__sim.run('xrPress', id, arg), id, arg)
    await sleep(400)
  }
  await sleep(1200)
  await ev(() => {
    const s = window.__sim
    s.run('xrPress', 'mode_first')
    s.run('xrPress', 'locomotion', 'teleport+room')
    s.machine.poseMaster(0)
    s.run('respawn')
  })
  await sleep(1500)
  check('sesion VR emulada iniciada (1a persona, teletransporte)', await ev(() => window.__sim.xr.presenting && window.__sim.getState().cameraMode === 'first'))

  // apunta el arco al punto p (mundo) desde 1,2 m encima, mantiene el stick y lo suelta
  const tpTo = async (p, release = true) => {
    await ev((p) => {
      const s = window.__sim
      const T = s.THREE
      const rig = s.xr.rig
      rig.updateMatrixWorld()
      const local = rig.worldToLocal(new T.Vector3(p[0], p[1] + 1.2, p[2]))
      const c = window.__xrdev.controllers.left
      c.position.set(local.x, local.y, local.z)
      const a = -Math.PI / 2 // -Z del mando hacia abajo
      c.quaternion.set(Math.sin(a / 2), 0, 0, Math.cos(a / 2))
    }, p)
    const n0 = await ev(() => window.__sim.xr.stats.teleports || 0)
    await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, -1)`)
    await sleep(700)
    const aim = await ev(() => ({ aim: window.__sim.xr.stats.tpAim, valid: window.__sim.xr.stats.tpValid, active: window.__sim.xr.stats.tpActive }))
    if (release) {
      await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, 0)`)
      await sleep(900)
    }
    const after = await ev(() => ({ p: window.__sim.player.pos.toArray().map((v) => +v.toFixed(3)), n: window.__sim.xr.stats.teleports || 0, lives: window.__sim.getState().lives, ground: window.__sim.player.onGround }))
    return { ...aim, ...after, jumped: after.n > n0 }
  }

  // puntos de prueba: huecos visuales de la rejilla (un rayo vertical pasa entre las barras sin tocar el piso)
  const P = await ev(() => {
    const s = window.__sim
    const T = s.THREE
    const rc = new T.Raycaster()
    rc.layers.enable(30)
    const vis = s.machine.meshes.filter((m) => m.visible)
    const findHole = (zFrom, zTo) => {
      for (let z = zFrom; z > zTo; z -= 0.003) {
        for (const x of [0, 0.04, -0.04, 0.08]) {
          rc.set(new T.Vector3(x, 0.6, z), new T.Vector3(0, -1, 0))
          const h = rc.intersectObjects(vis, false)[0]
          if (!h || h.point.y < 0.0) {
            rc.set(new T.Vector3(x, 0.6, z), new T.Vector3(0, -1, 0))
            const hn = rc.intersectObjects(s.nav.meshes, false)[0]
            if (hn) return [x, hn.point.y, z]
          }
        }
      }
      return null
    }
    const holeA = findHole(-3.0, -5.0)
    const holeB0 = findHole(-5.5, -7.0)
    const holeB = holeB0 ? new T.Vector3(...holeB0).applyMatrix4(s.lock.R).toArray() : null
    // en la segunda hoja, el simetrico del hueco tambien es hueco (rayo contra sus mallas)
    let holeBisHole = false
    if (holeB) {
      rc.set(new T.Vector3(holeB[0], 0.6, holeB[2]), new T.Vector3(0, -1, 0))
      const h = rc.intersectObjects(s.twin.meshes, false)[0]
      holeBisHole = !h || h.point.y < 0.0
    }
    const water = new T.Vector3(18, -1.2, 0).applyMatrix4(s.lock.frame).toArray()
    const gate = [-1.0, -0.86, -3.0] // cubierta de la compuerta junto al mecanismo (fuera de la pasarela)
    const nearRail = [0.34, 0.085, -2.6]
    return { holeA, holeB, holeBisHole, water, gate, nearRail }
  })
  report.points = P
  check('se encontro un hueco visual de la rejilla en cada hoja', !!P.holeA && !!P.holeB && P.holeBisHole, P)

  // 1. hueco de la rejilla, hoja original
  let r = await tpTo(P.holeA)
  report.holeA = r
  check('TELETRANSPORTE a un hueco visual de la rejilla (hoja original): destino valido y salto', r.valid === true && r.jumped && Math.hypot(r.p[0] - P.holeA[0], r.p[2] - P.holeA[2]) < 0.1, r)
  await sleep(800)
  const stand = await ev(() => ({ y: +window.__sim.player.pos.y.toFixed(3), g: window.__sim.player.onGround }))
  check('apoyo continuo: el usuario queda sobre la superficie de la pasarela (no se hunde entre las barras)', stand.g && stand.y > 0.07 && stand.y < 0.11, stand)

  // 2. hueco de la rejilla, segunda hoja
  r = await tpTo(P.holeB)
  report.holeB = r
  check('TELETRANSPORTE a un hueco visual de la rejilla (segunda hoja)', r.valid === true && r.jumped && Math.hypot(r.p[0] - P.holeB[0], r.p[2] - P.holeB[2]) < 0.1, r)

  // 3. agua
  r = await tpTo(P.water)
  report.water = r
  check('destino sobre el AGUA rechazado (indicador rojo, sin salto)', r.valid === false && !r.jumped, r)

  // 4. estructura de la compuerta / mecanismo fuera de la pasarela
  r = await tpTo(P.gate)
  report.gate = r
  check('destino sobre la estructura del mecanismo (fuera de la pasarela) rechazado', r.valid === false && !r.jumped, r)

  // 5. junto al barandal elevado: no hay espacio para el usuario
  await ev(() => window.__sim.machine.poseMaster(1))
  await sleep(400)
  r = await tpTo(P.nearRail)
  report.nearRail = r
  check('destino pegado al barandal extendido rechazado (el usuario no cabe)', r.valid === false && !r.jumped, r)
  await ev(() => window.__sim.machine.poseMaster(0))
  await sleep(300)

  // 6. hueco entre la pasarela y el muro (fuera de la plataforma): sin superficie
  const gapPt = await ev(() => {
    const s = window.__sim
    // costado de la pasarela, 0,6 m fuera del barandal: sobre el agua/compuerta, sin superficie transitable
    return [0.9, 0.08, 2.0]
  })
  r = await tpTo(gapPt)
  check('fuera de la plataforma (costado de la pasarela) rechazado', r.valid === false && !r.jumped, r)

  // 7. sin parpadeo: con el destino fijo el indicador no cambia de estado
  await tpTo(P.holeA, true)
  await ev((p) => {
    const s = window.__sim
    const rig = s.xr.rig
    rig.updateMatrixWorld()
    const local = rig.worldToLocal(new s.THREE.Vector3(p[0] + 0.3, p[1] + 1.2, p[2] - 1.0))
    const c = window.__xrdev.controllers.left
    c.position.set(local.x, local.y, local.z)
  }, P.holeA)
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, -1)`)
  const flick = []
  for (let i = 0; i < 20; i++) {
    await sleep(60)
    flick.push(await ev(() => window.__sim.xr.stats.tpValid))
  }
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, 0)`)
  await sleep(600)
  const changes = flick.slice(1).filter((v, i) => v !== flick[i]).length
  check('indicador estable con el destino fijo (sin parpadeo)', changes === 0 && flick[0] !== undefined, { muestras: flick.length, cambios: changes, valido: flick[0] })

  // 8. sin conflicto con el menu: si el mando izquierdo apunta al panel, el stick no inicia el teletransporte
  await ev(() => window.__sim.run('xrPress', 'open'))
  await sleep(900)
  const menuAim = await ev(() => {
    const s = window.__sim
    const P = s.xr.menu
    if (!P || !P.mesh.visible) return { open: false }
    P.mesh.updateMatrixWorld()
    const tgt = P.mesh.localToWorld(new s.THREE.Vector3(0, 0, 0))
    const rig = s.xr.rig
    rig.updateMatrixWorld()
    const local = rig.worldToLocal(tgt.clone())
    const c = window.__xrdev.controllers.left
    const from = new s.THREE.Vector3(local.x - 0.05, local.y - 0.25, local.z + 0.45)
    c.position.set(from.x, from.y, from.z)
    const d = local.clone().sub(from).normalize()
    const q = new s.THREE.Quaternion().setFromUnitVectors(new s.THREE.Vector3(0, 0, -1), d)
    c.quaternion.set(q.x, q.y, q.z, q.w)
    return { open: true }
  })
  await sleep(300)
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, -1)`)
  await sleep(500)
  const menuTp = await ev(() => !!window.__sim.xr.stats.tpActive)
  await dev(`window.__xrdev.controllers.left.updateAxes('thumbstick', 0, 0)`)
  await sleep(400)
  check('apuntando al menu, el stick no inicia el teletransporte (sin conflicto)', menuAim.open && !menuTp, { menu: menuAim.open, apuntandoTeletransporte: menuTp })

  check('0 errores de pagina', report.errors.length === 0, report.errors)
} catch (e) {
  report.errors.push('EXCEPCION: ' + String(e && e.stack ? e.stack : e).slice(0, 800))
  check('ejecucion sin excepciones', false, String(e).slice(0, 300))
} finally {
  const ok = report.checks.filter((c) => c.ok).length
  report.summary = { ok, fail: report.checks.length - ok }
  fs.writeFileSync(ROOT + '/07_tests/teleport_xr_report.json', JSON.stringify(report, null, 1))
  console.log(`RESUMEN TELETRANSPORTE: ${ok} OK, ${report.checks.length - ok} FALLOS, errores de pagina: ${report.errors.length}`)
  await browser.close()
}
