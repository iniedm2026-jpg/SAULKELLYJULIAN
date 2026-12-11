// final2_e2e.mjs - PRUEBA FINAL2: compuerta Miter de dos hojas y barandal a ras de piso.
//  1. plano de encuentro miter medido en el CAD y esclusa resultante (ancho entre muros)
//  2. segunda hoja: todas las mallas de la original, mismos triangulos, matrices propias (sin escala negativa)
//  3. segunda hoja = simetrica exacta de la original en cualquier posicion del mecanismo (0..100 %)
//  4. barandal retraido a ras de piso (parte superior del tubo al nivel de la rejilla) y extendido como en la v2
//  5. se camina de la pasarela de una hoja a la de la otra cruzando el encuentro miter (colision real, sin caidas)
//  6. caer al agua de la esclusa (marco local de la camara) cuesta una vida
//  7. vistas ESCLUSA y HOJA 2, minimapa y 0 errores de pagina
// Uso: node 07_tests/final2_e2e.mjs [url]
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
  server = spawn('npm', ['run', 'preview', '--', '--port', '4179', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4179/'
  for (let i = 0; i < 120; i++) {
    try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1600,900'], defaultViewport: { width: 1600, height: 900 }, protocolTimeout: 900000 })
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 500)))
  const t0 = Date.now()
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4 && window.__sim.getState().worldReady, { timeout: 300000, polling: 500 })
  await page.waitForFunction(() => window.__sim.getState().twinReady && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  check('arranque: hoja original, esclusa y segunda hoja listas', true, { s: (Date.now() - t0) / 1000 })
  const ev = (f, ...a) => page.evaluate(f, ...a)
  const shot = async (n) => { await page.screenshot({ path: ROOT + '/07_tests/screens/' + n + '.png' }); report.screenshots.push(n + '.png') }
  await ev(() => window.__sim.setState({ mainMenu: false }))

  // ---------------------------------------------------------------- 1. esclusa
  const L = await ev(() => {
    const k = window.__sim.lock
    return { src: k.source, ang: k.miterAngleDeg, width: 2 * k.halfWidth, n: k.n.toArray(), d: k.d }
  })
  report.lock = L
  check('plano de encuentro medido en la placa de apoyo miter del CAD', /Miter End Bearing Plate/.test(L.src), L.src)
  check('ángulo de cada hoja respecto a la transversal = 26,60° ± 0,05 (pendiente 1:2 de la placa)', Math.abs(L.ang - 26.6) < 0.05, +L.ang.toFixed(3))
  check('ancho de la cámara entre muros (derivado del modelo) 30–36 m', L.width > 30 && L.width < 36, +L.width.toFixed(2))

  // ---------------------------------------------------------------- 2. segunda hoja completa
  const T = await ev(() => {
    const s = window.__sim
    const tw = s.twin
    let tris = 0
    // geometria completa de cada malla (el nivel de detalle solo cambia lo que se dibuja)
    const base = (m) => (s.lod && s.lod.baseOf.get(m.geometry)) || m.geometry
    for (const m of s.machine.meshes) { const g = base(m); tris += g.index ? g.index.count / 3 : g.attributes.position.count / 3 }
    let neg = 0
    for (const m of tw.meshes) if (m.matrixWorld.determinant() < 0) neg++
    return { stats: tw.stats, trisA: Math.round(tris), meshesA: s.machine.meshes.length, negDet: neg, merged: tw.meshes.length, bvh: tw.meshes.every((m) => !!base(m).boundsTree) }
  })
  report.twin = T
  check('segunda hoja: todas las mallas de la original (ninguna pieza perdida)', T.stats.sourceMeshes === T.meshesA, { original: T.meshesA, segunda: T.stats.sourceMeshes })
  check('segunda hoja: mismos triángulos que la original', T.stats.triangles === T.trisA, { original: T.trisA, segunda: T.stats.triangles })
  check('segunda hoja: matrices propias (la simetría va en los vértices) y BVH de colisión', T.negDet === 0 && T.bvh, { combinadas: T.merged, negativas: T.negDet })

  // ---------------------------------------------------------------- 3. simetria exacta en todo el recorrido
  // la propia aplicacion sincroniza la segunda hoja en cada fotograma; aqui solo se mueve el mecanismo y se mide
  const sym = await ev(async () => {
    const s = window.__sim
    const THREE = s.THREE
    const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
    let worst = 0
    let n = 0
    for (const e of [0, 0.25, 0.5, 0.75, 1, 0.5, 0]) {
      s.cmd.stop()
      s.machine.poseMaster(e)
      await frame()
      await frame()
      s.machine.root.updateMatrixWorld(true)
      s.twin.root.updateMatrixWorld(true)
      // cada pieza movil: su centro en la hoja original, reflejado, debe coincidir con el de la segunda hoja
      // (vertice 0 de cada malla combinada contra el mismo punto calculado desde la hoja original)
      for (const p of s.twin.pairs) {
        if (p.src === s.machine.root) continue
        for (const m of p.node.children) {
          const g = m.geometry
          const v = new THREE.Vector3().fromBufferAttribute(g.attributes.position, 0)
          const b = v.clone().applyMatrix4(m.matrixWorld) // segunda hoja (mundo)
          // mismo punto en la hoja original: deshacer la segunda hoja y la reflexion
          const local = v.clone().applyMatrix4(m.matrix) // en el nodo de la segunda hoja
          const a = local.clone().applyMatrix4(new THREE.Matrix4().makeScale(-1, 1, 1)).applyMatrix4(p.src.matrixWorld).applyMatrix4(s.lock.R)
          worst = Math.max(worst, a.distanceTo(b))
          n++
        }
      }
    }
    // reflexion: el simetrico del simetrico es el punto original
    const q = new THREE.Vector3(1.234, 0.5, -3.21)
    return { worst_m: worst, puntos: n, involution_m: q.clone().applyMatrix4(s.lock.R).applyMatrix4(s.lock.R).distanceTo(q) }
  })
  check('segunda hoja = simétrica exacta de la original en 0–100 %, sincronizada por la app (< 0,01 mm)', sym.puntos > 0 && sym.worst_m < 1e-5 && sym.involution_m < 1e-9, sym)

  // ---------------------------------------------------------------- 4. barandal a ras de piso
  const rh = await ev(() => window.__sim.machine.railHeight)
  report.railHeight = rh
  check('barandal retraído A RAS DE PISO (parte superior del tubo al nivel de la rejilla, 0 a +2 mm)', rh.retraido >= -1e-4 && rh.retraido < 0.002, +rh.retraido.toFixed(4))
  check('barandal extendido sin cambios respecto a la v2 (1,038 m)', Math.abs(rh.extendido - 1.038) < 0.002, +rh.extendido.toFixed(4))
  const kin = await ev(() => fetch('./data/kinematics.json').then((r) => r.json()).then((k) => ({ sim: k.sim, flush: k.limits_bvh && k.limits_bvh.ras_de_piso ? { e: k.limits_bvh.ras_de_piso.extension, n: k.limits_bvh.ras_de_piso.interferences.length, top: k.limits_bvh.ras_de_piso.interferences.slice(0, 6).map((i) => [i.a.inventorName, i.b.inventorName, i.max_penetration_cm]) } : null })))
  report.flush = kin.flush
  check('tope inferior = ras de piso; interferencias del tramo extra registradas en kinematics.json', kin.sim.lower_stop === 'ras_de_piso' && kin.flush && kin.flush.n > 0, kin.flush)
  await ev(() => window.__sim.machine.poseMaster(0))
  await ev(() => window.__sim.run('view', 'PASAMANOS', 0.01))
  await sleep(1200)
  await shot('final2_barandal_ras_de_piso')

  // ---------------------------------------------------------------- 4b. encuentro de barandales en la esquina miter
  const corner = await ev(() => {
    const s = window.__sim, T = s.THREE, M = s.machine, n = s.lock.n, d = s.lock.d
    const find = (re) => M.parts.find((q) => re.test(q.userData.inventorName || ''))
    const tubes = { interior: find(/MITER UP 4X2 BP TEST_MIR1:\d+$/), exterior: find(/MITER UP 4X2 BP TEST:\d+$/) }
    const smax = (q) => { let m = -Infinity; const v = new T.Vector3(); q.traverse((o) => { if (!o.isMesh) return; const P = o.geometry.attributes.position; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); m = Math.max(m, v.dot(n) - d) } }); return m }
    const rows = []
    for (const e of [0, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.95, 1, 0.75, 0.5, 0.25, 0]) {
      s.cmd.stop()
      M.poseMaster(e)
      rows.push({ e, interior: +(-2 * smax(tubes.interior)).toFixed(4), exterior: +(-2 * smax(tubes.exterior)).toFixed(4) })
    }
    return { rows, ajuste: M.cornerAdjust }
  })
  report.corner = corner
  const minSep = Math.min(...corner.rows.map((r) => Math.min(r.interior, r.exterior)))
  const maxDiff = Math.max(...corner.rows.map((r) => Math.abs(r.interior - r.exterior)))
  const ext = corner.rows.find((r) => r.e === 1)
  check('ESQUINA: los barandales interior y exterior no se cruzan en todo el recorrido (ida y vuelta)', minSep > 0.03, { separacionMinima_m: minSep })
  check('ESQUINA: interior y exterior equidistantes del eje en cada posicion (diferencia <= 1 cm)', maxDiff <= 0.01, { diferenciaMaxima_m: +maxDiff.toFixed(4), ajuste: corner.ajuste })
  check('ESQUINA: separacion final con el barandal extendido = 5 cm en ambos lados', Math.abs(ext.interior - 0.05) < 0.003 && Math.abs(ext.exterior - 0.05) < 0.003, ext)

  // ---------------------------------------------------------------- 5. caminar de una hoja a la otra
  const walk = await (async () => {
    await ev(() => {
      const s = window.__sim
      s.run('setMode', 'first')
      s.setState({ lives: 3, gameOver: false })
    })
    await sleep(300)
    // punto de partida: pasarela de la hoja original, 2 m antes del encuentro; destino: 4 m dentro de la segunda hoja
    const plan = await ev(() => {
      const s = window.__sim
      const THREE = s.THREE
      const A = new THREE.Vector3(0, 0.1, -7.9)
      const M = new THREE.Vector3(0, 0.1, -9.95)
      const B = new THREE.Vector3(0, 0.1, -6.0).applyMatrix4(s.lock.R)
      s.player.pos.copy(A)
      s.player.vel.set(0, 0, 0)
      return { A: A.toArray(), M: M.toArray(), B: B.toArray() }
    })
    const legs = [plan.M, plan.B]
    const trace = []
    for (const target of legs) {
      for (let i = 0; i < 40; i++) {
        const st = await ev((t) => {
          const s = window.__sim
          const p = s.player.pos
          const dx = t[0] - p.x
          const dz = t[2] - p.z
          s.player.yaw = Math.atan2(-dx, -dz)
          return { d: Math.hypot(dx, dz), p: p.toArray(), g: s.player.onGround, lives: s.getState().lives }
        }, target)
        trace.push(st)
        if (st.d < 0.35) break
        await page.keyboard.down('KeyW')
        await sleep(250)
      }
      await page.keyboard.up('KeyW')
    }
    await page.keyboard.up('KeyW')
    await sleep(400)
    const end = await ev(() => {
      const s = window.__sim
      return { p: s.player.pos.toArray(), g: s.player.onGround, lives: s.getState().lives, falls: s.getState().falls }
    })
    return { plan, end, minY: Math.min(...trace.map((t) => t.p[1])), maxY: Math.max(...trace.map((t) => t.p[1])), steps: trace.length }
  })()
  report.walk = walk
  const dB = Math.hypot(walk.end.p[0] - walk.plan.B[0], walk.end.p[2] - walk.plan.B[2])
  // la altura minima durante la marcha es informativa: sobre los huecos de la rejilla el apoyo del personaje puede
  // hundirse unos centimetros (comportamiento de sim/physics.js, igual en la hoja original); lo exigible es llegar,
  // sin caidas y de pie sobre la rejilla de la segunda hoja
  const endY = walk.end.p[1]
  check('se cruza a pie de la pasarela de una hoja a la otra por el encuentro miter (sin caídas, de pie sobre la pasarela: rejilla 0,08 m o travesaño del marco 0,03 m)', dB < 0.8 && walk.end.lives === 3 && walk.end.falls === 0 && walk.end.g && endY >= 0 && endY <= 0.13, { distanciaAlDestino: +dB.toFixed(2), yFinal: +endY.toFixed(3), yMinMarcha: +walk.minY.toFixed(3), vidas: walk.end.lives })
  // apoyo simetrico: altura de la superficie bajo la pasarela de cada hoja en puntos simetricos (rayos verticales)
  const ground = await ev(() => {
    const s = window.__sim
    const T = s.THREE
    const rc = new T.Raycaster()
    rc.layers.enable(30)
    rc.firstHitOnly = true
    const hit = (list, o) => {
      rc.set(o, new T.Vector3(0, -1, 0))
      let best = null
      for (const m of list) {
        if (!m.visible) continue
        const h = rc.intersectObject(m, false)[0]
        if (h && (!best || h.distance < best.distance)) best = h
      }
      return best ? best.point.y : -99
    }
    let n = 0
    let same = 0
    for (let z = -9.6; z <= -0.5; z += 0.05) {
      for (const x of [-0.2, -0.1, 0, 0.1, 0.2]) {
        const o = new T.Vector3(x, 0.6, z)
        const ya = hit(s.machine.meshes, o)
        const yb = hit(s.twin.meshes, o.clone().applyMatrix4(s.lock.R))
        n++
        if (Math.abs(ya - yb) <= 0.005) same++
      }
    }
    return { puntos: n, iguales: same, fraccion: same / n }
  })
  check('apoyo de la pasarela simétrico entre hojas (≥ 99 % de puntos a ≤ 5 mm; el resto, bordes de huecos de la rejilla)', ground.fraccion >= 0.99, ground)
  await ev(() => {
    const s = window.__sim
    s.run('setMode', 'third')
  })
  await sleep(1500)
  await shot('final2_cruce_hojas')

  // ---------------------------------------------------------------- 5b. rendimiento caminando sobre cada hoja
  // (los rayos de apoyo del personaje deben usar el BVH tambien en la segunda hoja; sin el, cada fotograma tardaba > 1 s)
  const perf = {}
  const geoP = await ev(() => {
    const s = window.__sim
    const T = s.THREE
    const a = new T.Vector3(0, 0.1, -3)
    const a2 = new T.Vector3(0, 0.1, -4)
    const b = a.clone().applyMatrix4(s.lock.R)
    const b2 = a2.clone().applyMatrix4(s.lock.R)
    s.run('setMode', 'first')
    return { A: a.toArray(), B: b.toArray(), yawB: Math.atan2(-(b2.x - b.x), -(b2.z - b.z)) }
  })
  for (const [k, pos, yaw] of [['original', geoP.A, 0], ['segunda', geoP.B, geoP.yawB]]) {
    await ev((pos, yaw) => {
      const s = window.__sim
      s.player.pos.set(...pos)
      s.player.vel.set(0, 0, 0)
      s.player.yaw = yaw
      s.setState({ lives: 3, gameOver: false })
    }, pos, yaw)
    await sleep(1200)
    await page.keyboard.down('KeyW')
    perf[k] = await ev(() => new Promise((res) => {
      const d = []
      const t0 = performance.now()
      let last = t0
      const f = () => {
        const t = performance.now()
        d.push(t - last)
        last = t
        if (t - t0 < 2500) requestAnimationFrame(f)
        else {
          d.sort((x, y) => x - y)
          res({ mediana_ms: +d[d.length >> 1].toFixed(1), p95_ms: +d[Math.floor(d.length * 0.95)].toFixed(1), fotogramas: d.length })
        }
      }
      requestAnimationFrame(f)
    }))
    await page.keyboard.up('KeyW')
  }
  report.perf = perf
  check('rendimiento: caminar sobre la segunda hoja cuesta lo mismo que sobre la original (mediana ≤ 1,3× y ≤ 25 ms)', perf.segunda.mediana_ms <= 25 && perf.segunda.mediana_ms <= perf.original.mediana_ms * 1.3 + 2, perf)

  // ---------------------------------------------------------------- 6. agua de la esclusa
  const water = await ev(async () => {
    const s = window.__sim
    s.run('setMode', 'first')
    s.setState({ lives: 3, gameOver: false })
    const THREE = s.THREE
    // centro de la camara, lejos de las hojas, sobre el agua
    const c = new THREE.Vector3(18, 0.5, 0).applyMatrix4(s.lock.frame)
    s.player.pos.copy(c)
    s.player.vel.set(0, 0, 0)
    await new Promise((r) => setTimeout(r, 2500))
    return { lives: s.getState().lives, falls: s.getState().falls }
  })
  check('caer al agua de la esclusa cuesta una vida (rectángulo en el marco de la cámara)', water.lives === 2, water)
  await ev(() => window.__sim.setState({ lives: 3, gameOver: false }))

  // ---------------------------------------------------------------- 7. vistas y minimapa
  for (const [v, n] of [['ESCLUSA', 'final2_vista_esclusa'], ['HOJA 2', 'final2_vista_hoja2']]) {
    await ev((v) => window.__sim.run('view', v, 0.01), v)
    await sleep(1300)
    await shot(n)
  }
  await ev(() => window.__sim.machine.poseMaster(1))
  await ev(() => window.__sim.run('view', 'ESCLUSA', 0.01))
  await sleep(1300)
  await shot('final2_vista_esclusa_extendido')
  // nueva version: los botones de vista estan en las herramientas completas (Inspeccionar mecanismo)
  await ev(() => { const op = document.querySelector('.delivery-operation-toggle'); if (op) op.click() })
  await sleep(400)
  await ev(() => { const b = [...document.querySelectorAll('button')].find((x) => /Inspeccionar mecanismo/i.test(x.textContent)); if (b) b.click() })
  await sleep(900)
  const ui = await ev(() => [...document.querySelectorAll('.btn')].map((b) => b.textContent.trim()))
  check('botones de vista ESCLUSA y HOJA 2', ui.some((t) => t.includes('ESCLUSA')) && ui.some((t) => t.includes('HOJA 2')))
  const legend = await ev(() => document.body.innerText)
  check('interfaz limpia: sin leyendas de IA ni marcadores {{ }}', !/apoyo de IA|\{\{/.test(legend))
  check('0 errores de página', report.errors.length === 0, report.errors)
} catch (e) {
  report.errors.push('EXCEPCION: ' + String(e && e.stack ? e.stack : e).slice(0, 800))
  check('ejecución sin excepciones', false, String(e).slice(0, 300))
} finally {
  report.finished = new Date().toISOString()
  const ok = report.checks.filter((c) => c.ok).length
  const ko = report.checks.length - ok
  report.summary = { ok, fail: ko }
  fs.writeFileSync(ROOT + '/07_tests/final2_report.json', JSON.stringify(report, null, 1))
  console.log(`RESUMEN FINAL2: ${ok} OK, ${ko} FALLOS, errores de pagina: ${report.errors.length}`)
  await browser.close()
  if (server) server.kill()
  process.exit(ko ? 1 : 0)
}
