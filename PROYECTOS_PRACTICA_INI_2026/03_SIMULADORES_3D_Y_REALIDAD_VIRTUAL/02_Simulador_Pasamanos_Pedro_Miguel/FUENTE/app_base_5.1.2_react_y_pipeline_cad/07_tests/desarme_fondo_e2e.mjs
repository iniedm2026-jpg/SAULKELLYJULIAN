// desarme_fondo_e2e.mjs - PRUEBA DEL DESARME CON FONDO BLANCO Y LINEAS GUIA (version 5.1).
// Valida en el navegador (y en un Meta Quest 3 EMULADO con IWER para la parte VR):
//  - al desarmar por niveles (1, 2 y 3) se retira el entorno (cielo, agua, muros, instalaciones, consola, hoja
//    gemela y camara paralela) y el fondo queda blanco; solo se dibuja la hoja con el pasamanos;
//  - las lineas rojas punteadas terminan SOBRE la pieza donde encaja cada pieza (no en el aire) y van agrupadas
//    (menos lineas que piezas desplazadas);
//  - al armar, cada pieza vuelve a su posicion de montaje;
//  - retirada a mano en modo DESARME (una tuerca): fondo blanco y linea de esa pieza;
//  - ARMAR devuelve el fondo y el entorno originales y las lineas desaparecen;
//  - grupos: la tornilleria de una misma cara de una pieza es un grupo (una linea);
//  - LINEAS: TODAS / SOLO SELECCIONADAS (clic en una pieza anade o quita su linea; en la anfitriona, las de lo que
//    encaja en ella; LIMPIAR las quita), en el PC y en el menu de las gafas;
//  - VR: DESARMAR desde el menu de las gafas da el mismo resultado y ARMAR lo restablece.
// NO sustituye la prueba en el visor fisico: REQUIERE VALIDACION EN HEADSET.
// Uso: node 07_tests/desarme_fondo_e2e.mjs [url]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const IWER = fs.readFileSync(ROOT + '/tools/node/node_modules/iwer/build/iwer.min.js', 'utf8')
const OUT = ROOT + '/07_tests'
const SHOTS = OUT + '/screens'
fs.mkdirSync(SHOTS, { recursive: true })
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p))
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), browser: CHROME, note: 'Validacion automatica en navegador y visor emulado. REQUIERE VALIDACION EN HEADSET fisico.', checks: [], errors: [], console: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
let server = null
let url = process.argv[2]
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4175', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4175/'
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
const ready = () => window.__sim && window.__sim.getState().loaded && window.__sim.getState().worldReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready && window.__sim.originLines && window.__sim.originLines.ready && window.__sim.originLines.contacts
async function open(withXR) {
  const page = await browser.newPage()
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
// estado visible del entorno, fondo y lineas
const look = (page) =>
  page.evaluate(() => {
    const s = window.__sim
    const sc = s.three.scene
    const bg = sc.background && sc.background.isColor ? '#' + sc.background.getHexString() : String(sc.background)
    const visible = (o) => {
      for (let q = o; q; q = q.parent) if (!q.visible) return false
      return true
    }
    const ol = s.originLines
    const lines = sc.getObjectByName('LINEAS_GUIA_DESARME')
    // piezas desplazadas (misma regla que las lineas) para comparar
    let moved = 0
    let maxErr = 0
    const a = new s.THREE.Vector3()
    const b = new s.THREE.Vector3()
    for (const pc of ol.pieces) {
      if (pc.meshes[0].userData.userVisible === false) continue
      b.copy(pc.local).applyMatrix4(pc.part.matrixWorld)
      a.copy(pc.home).applyMatrix4(pc.stop.matrixWorld)
      if (a.distanceTo(b) >= 0.004) moved++
      else maxErr = Math.max(maxErr, a.distanceTo(b))
    }
    // cada linea dibujada termina SOBRE la pieza donde encaja (distancia a su superficie) y sale de su pieza
    const inv = new s.THREE.Matrix4()
    const loc = new s.THREE.Vector3()
    const sc3 = new s.THREE.Vector3()
    const surf = (part, p) => {
      let best = Infinity
      part.updateWorldMatrix(true, false)
      part.traverse((m) => {
        if (!m.isMesh) return
        const g = (s.lod.sets.get(s.lod.baseOf.get(m.geometry) || m.geometry) || { levels: [m.geometry] }).levels[0]
        if (!g.boundsTree) return
        m.updateWorldMatrix(true, false)
        inv.copy(m.matrixWorld).invert()
        loc.copy(p).applyMatrix4(inv)
        const r = g.boundsTree.closestPointToPoint(loc)
        sc3.setFromMatrixScale(m.matrixWorld)
        if (r) best = Math.min(best, r.distance * Math.max(sc3.x, sc3.y, sc3.z))
      })
      return best
    }
    let onHost = 0
    let noHost = 0
    let worst = 0
    let worstPiece = 0
    for (const i of ol.count ? ol.reps || [] : []) {
      const pc = ol.pieces[i]
      b.copy(pc.anchor).applyMatrix4((pc.anchorMesh >= 0 ? pc.meshes[pc.anchorMesh] : pc.part).matrixWorld)
      if (!pc.host) {
        noHost++
        continue
      }
      a.copy(pc.hostAnchor).applyMatrix4(pc.host.meshes[pc.hostMesh].matrixWorld)
      if (a.distanceTo(b) < 0.004) continue
      const d = surf(pc.host.part, a)
      const e = surf(pc.part, b)
      worst = Math.max(worst, d)
      worstPiece = Math.max(worstPiece, e)
      if (d <= 0.012 && e <= 0.012) onHost++
    }
    return {
      studio: s.studio.active,
      backdrop: visible(sc.getObjectByName('FONDO_BLANCO_DESARME')),
      bg,
      fog: sc.fog ? '#' + sc.fog.color.getHexString() : null,
      facility: visible(s.facility.root),
      ext: s.world.extGroup ? visible(s.world.extGroup) : null,
      twin: s.twin.root ? visible(s.twin.root) : null,
      second: s.secondGate.root ? visible(s.secondGate.root) : null,
      machine: visible(s.machine.root),
      pieces: ol.pieces.length,
      lines: ol.count,
      linesVisible: !!lines && lines.visible,
      moved,
      onHost,
      noHost,
      worstHost_mm: +(worst * 1000).toFixed(1),
      worstPiece_mm: +(worstPiece * 1000).toFixed(1),
      contacts: ol.stats,
      explodeLevel: s.getState().explodeLevel,
      exploded: !!s.machine.exploded,
      removed: s.getState().removedCount,
    }
  })
const envVisible = (page) =>
  page.evaluate(() => {
    const s = window.__sim
    const vis = (o) => {
      for (let q = o; q; q = q.parent) if (!q.visible) return false
      return true
    }
    let sky = null
    let water = null
    s.three.scene.traverse((o) => {
      if (o.isMesh && o.material && o.material.uniforms && o.material.uniforms.sunPosition) sky = vis(o)
      if (o.isMesh && o.userData.water) water = vis(o)
    })
    return { sky, water }
  })
const shot = async (page, n) => page.screenshot({ path: SHOTS + '/' + n + '.png' })
const waitSettled = (page) => page.waitForFunction(() => {
  const s = window.__sim
  const lvl = s.getState().explodeLevel
  return lvl === 0 ? !s.machine.exploded && s.getState().removedCount === 0 : s.machine.exploded
}, { timeout: 30000, polling: 200 })

try {
  // ================================================== PC
  const page = await open(false)
  await page.evaluate(() => {
    window.__sim.setState({ mainMenu: false })
    window.__sim.run('visitView', 'general')
  })
  await sleep(1500)
  const base = await look(page)
  const baseEnv = await envVisible(page)
  check('armada: fondo y entorno originales, sin líneas', !base.studio && !base.backdrop && base.bg !== '#ffffff' && base.facility && base.ext && base.lines === 0 && !base.linesVisible && baseEnv.sky, { ...base, ...baseEnv })
  check('piezas con línea guía y punto de encaje calculado', base.pieces > 50 && base.contacts && (base.contacts.conContacto || base.contacts.conAnfitriona) > base.pieces * 0.8, { piezas: base.pieces, contactos: base.contacts })
  await page.evaluate(() => window.__sim.run('view', 'GENERAL', 0.01))
  await sleep(800)
  await shot(page, 'df_armada')
  for (const lvl of [1, 2, 3]) {
    await page.evaluate((l) => window.__sim.setState({ explodeLevel: l }), lvl)
    await sleep(3500)
    const st = await look(page)
    const ev = await envVisible(page)
    check(`desarme nivel ${lvl}: fondo blanco y sin entorno (solo la hoja con el pasamanos)`, st.studio && st.backdrop && st.bg === '#ffffff' && !st.facility && !st.ext && !st.twin && !st.second && st.machine && !ev.sky && !ev.water, { ...st, ...ev })
    check(`desarme nivel ${lvl}: líneas agrupadas que terminan sobre la pieza donde encajan (no al aire)`, st.linesVisible && st.lines > 0 && st.lines < st.moved && st.onHost + st.noHost === st.lines && st.noHost <= 2, { lineas: st.lines, desplazadas: st.moved, sobreAnfitriona: st.onHost, sinAnfitriona: st.noHost, peorAnfitriona_mm: st.worstHost_mm, peorPieza_mm: st.worstPiece_mm })
    await shot(page, 'df_nivel_' + lvl)
  }
  const mat = await page.evaluate(() => {
    const l = window.__sim.three.scene.getObjectByName('LINEAS_GUIA_DESARME')
    const d = window.__sim.three.scene.getObjectByName('PUNTOS_DE_MONTAJE')
    return { color: '#' + l.material.color.getHexString(), dashed: l.material.dashed, dash: l.material.dashSize, gap: l.material.gapSize, puntos: d.geometry.drawRange.count }
  })
  check('líneas rojas punteadas con punto en el sitio de montaje', mat.dashed && mat.color.startsWith('#e') && mat.puntos > 0, mat)
  // ---- grupos: tornilleria de una misma cara de una pieza = un grupo
  const grp = await page.evaluate(() => {
    const ol = window.__sim.originLines
    const P = ol.pieces
    let faceGroups = 0
    let biggest = 0
    let mixed = 0
    for (const list of ol.groupList) {
      const fs = list.map((i) => P[i]).filter((pc) => pc.fastener)
      if (fs.length !== list.length || fs.length < 2) continue
      const hosts = new Set(fs.map((pc) => pc.host && pc.host.i))
      if (hosts.size === 1) {
        faceGroups++
        biggest = Math.max(biggest, fs.length)
      } else mixed++
    }
    return { grupos: ol.groupList.length, lineas: ol.count, gruposDeTornilleriaPorCara: faceGroups, mayor: biggest, mezclados: mixed }
  })
  check('nivel 3: la tornillería de una misma cara de una pieza va en un solo grupo (una línea)', grp.gruposDeTornilleriaPorCara > 10 && grp.mayor >= 4 && grp.lineas === grp.grupos, grp)
  // ---- solo seleccionadas: cada clic en una pieza añade o quita la línea de su grupo
  const sel = await page.evaluate(async () => {
    const s = window.__sim
    const ol = s.originLines
    const wait = () => new Promise((r) => setTimeout(r, 400))
    s.setState({ guideLines: 'selected' })
    await wait()
    const none = ol.count
    // un grupo de tornilleria de 4 o mas piezas: clic en uno de sus tornillos
    const g = ol.groupList.find((l) => l.length >= 4 && l.every((i) => ol.pieces[i].fastener))
    const bolt = ol.pieces[g[g.length - 1]]
    s.run('selectPart', bolt.part)
    await wait()
    const one = { lineas: ol.count, grupoMostrado: ol.shownGroups.length === 1 && ol.groupList[ol.shownGroups[0]].includes(bolt.i), tamGrupo: g.length }
    s.run('selectPart', bolt.part) // otro clic: se quita
    await wait()
    const off = ol.count
    // clic en la pieza que recibe esos tornillos: se ven las lineas de lo que encaja en ella
    s.run('selectPart', bolt.host.part)
    await wait()
    const host = { lineas: ol.count, todosEncajanEnElla: ol.shownGroups.every((k) => ol.groupList[k].some((i) => ol.pieces[i].host === bolt.host || ol.pieces[i] === bolt.host)) }
    ol.selected.clear()
    await wait()
    const cleared = ol.count
    return { none, one, off, host, cleared }
  })
  check('SOLO SELECCIONADAS: sin clic no hay líneas; clic en un tornillo muestra la línea de su grupo; otro clic la quita', sel.none === 0 && sel.one.lineas === 1 && sel.one.grupoMostrado && sel.off === 0, sel)
  check('SOLO SELECCIONADAS: clic en la pieza que recibe muestra las líneas de lo que encaja en ella; LIMPIAR las quita', sel.host.lineas >= 1 && sel.host.todosEncajanEnElla && sel.cleared === 0, sel.host)
  await page.evaluate(() => {
    const s = window.__sim
    const ol = s.originLines
    const g = ol.groupList.find((l) => l.length >= 4 && l.every((i) => ol.pieces[i].fastener))
    s.run('selectPart', ol.pieces[g[0]].host.part)
  })
  await sleep(600)
  await shot(page, 'df_solo_seleccionadas')
  await page.evaluate(() => {
    window.__sim.originLines.selected.clear()
    window.__sim.run('clearSelection')
    window.__sim.setState({ guideLines: 'all' })
  })
  // ---- armar
  await page.evaluate(() => {
    window.__sim.interaction.reassembleAll()
    window.__sim.setState({ explodeLevel: 0 })
  })
  await waitSettled(page)
  await sleep(1200)
  const back = await look(page)
  const backEnv = await envVisible(page)
  check('ARMAR: vuelven el fondo y el entorno originales, sin líneas', !back.studio && back.bg === base.bg && back.fog === base.fog && back.facility && back.ext && back.lines === 0 && !back.linesVisible && backEnv.sky, { ...back, ...backEnv })
  check('ARMAR: todas las piezas en su sitio (error < 4 mm)', back.moved === 0, back.moved)
  await shot(page, 'df_rearmada')
  // ---- retirada a mano en modo DESARME
  const rem = await page.evaluate(() => {
    const s = window.__sim
    s.interaction.setInteractionMode('desarme')
    const nut = s.machine.parts.find((p) => p.userData.isFastener && /tuerca/.test(p.userData.partType || '') && s.interaction.canRemove(p).ok)
    if (!nut) return { ok: false }
    const r = s.interaction.removePart(nut)
    return { ok: r.ok, name: nut.userData.inventorName }
  })
  await sleep(2500)
  const man = await look(page)
  check('DESARME a mano (una tuerca): fondo blanco y línea de la pieza retirada', rem.ok && man.studio && man.bg === '#ffffff' && !man.facility && man.lines === 1 && man.onHost === 1, { ...rem, ...man })
  await shot(page, 'df_retirada_mano')
  await page.evaluate(() => {
    window.__sim.interaction.reassembleAll()
    window.__sim.setState({ explodeLevel: 0 })
    window.__sim.interaction.setInteractionMode('operacion')
  })
  await waitSettled(page)
  await sleep(1000)
  const man2 = await look(page)
  check('DESARME a mano: ARMAR restablece el fondo', !man2.studio && man2.bg === base.bg && man2.facility && man2.lines === 0, man2)
  await page.close()

  // ================================================== VR (Meta Quest 3 emulado)
  const xp = await open(true)
  await xp.evaluate(() => {
    window.__sim.setState({ mainMenu: false })
    window.__sim.run('setMode', 'first')
    window.__sim.run('respawn')
    window.__sim.run('enterVR')
  })
  await xp.waitForFunction(() => window.__sim.getState().xr === true, { timeout: 60000, polling: 300 })
  await sleep(1500)
  await xp.evaluate(() => {
    const r = window.__sim.run
    r('xrPress', 'envMode', 'virtual')
    r('xrPress', 'locomotion', 'smooth+room')
    r('xrPress', 'lobby_start')
  })
  await sleep(1500)
  const vr0 = await look(xp)
  check('VR: esclusa virtual armada con su fondo', !vr0.studio && vr0.bg !== '#ffffff' && vr0.bg !== 'null' && vr0.facility && vr0.machine && vr0.lines === 0, vr0)
  await xp.evaluate(() => {
    window.__sim.run('xrMenu', true)
    window.__sim.run('xrPress', 'tab_insp')
  })
  await sleep(600)
  for (let i = 0; i < 3; i++) {
    await xp.evaluate(() => window.__sim.run('xrPress', 'explode'))
    await sleep(400)
  }
  await sleep(3500)
  const vr = await look(xp)
  const vrRes = await xp.evaluate(() => window.__sim.three.scene.getObjectByName('LINEAS_GUIA_DESARME').material.resolution.toArray())
  check('VR: DESARMAR 3/3 desde el menú de las gafas: fondo blanco y líneas agrupadas sobre su encaje', vr.explodeLevel === 3 && vr.studio && vr.backdrop && vr.bg === '#ffffff' && !vr.facility && vr.lines > 0 && vr.lines < vr.moved && vr.onHost + vr.noHost === vr.lines && vrRes[0] > 0, { ...vr, resolucion: vrRes })
  const vrSel = await xp.evaluate(async () => {
    const s = window.__sim
    const wait = () => new Promise((r) => setTimeout(r, 500))
    const buttons = s.xr.menu.buttons.map((b) => b.id)
    s.run('xrPress', 'lines')
    await wait()
    const mode = s.getState().guideLines
    const none = s.originLines.count
    const ol = s.originLines
    const g = ol.groupList.find((l) => l.length >= 4 && l.every((i) => ol.pieces[i].fastener))
    s.run('selectPart', ol.pieces[g[0]].part) // lo mismo que el gatillo sobre la pieza
    await wait()
    const one = ol.count
    s.run('xrPress', 'linesClear')
    await wait()
    const cleared = ol.count
    s.run('xrPress', 'lines')
    await wait()
    return { botones: buttons.includes('lines') && buttons.includes('linesClear'), mode, none, one, cleared, back: s.getState().guideLines, todas: ol.count }
  })
  check('VR: botón LÍNEAS (todas / seleccionadas) y LIMPIAR LÍNEAS en el menú de las gafas', vrSel.botones && vrSel.mode === 'selected' && vrSel.none === 0 && vrSel.one === 1 && vrSel.cleared === 0 && vrSel.back === 'all' && vrSel.todas > 1, vrSel)
  await xp.evaluate(() => window.__sim.run('xrMenu', false))
  await sleep(500)
  await shot(xp, 'df_vr_desarme')
  await xp.evaluate(() => window.__sim.run('xrPress', 'assemble'))
  await waitSettled(xp)
  await sleep(1200)
  const vr2 = await look(xp)
  check('VR: ARMAR restablece el fondo y el entorno', !vr2.studio && !vr2.backdrop && vr2.bg !== '#ffffff' && vr2.facility && vr2.lines === 0, vr2)
  await xp.evaluate(() => window.__sim.run('exitVR'))
  await sleep(1000)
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
fs.writeFileSync(OUT + '/desarme_fondo_report.json', JSON.stringify(report, null, 2))
console.log(`RESUMEN DESARME / FONDO: ${ok} OK, ${fail} FALLOS, errores de pagina: ${report.errors.length}`)
