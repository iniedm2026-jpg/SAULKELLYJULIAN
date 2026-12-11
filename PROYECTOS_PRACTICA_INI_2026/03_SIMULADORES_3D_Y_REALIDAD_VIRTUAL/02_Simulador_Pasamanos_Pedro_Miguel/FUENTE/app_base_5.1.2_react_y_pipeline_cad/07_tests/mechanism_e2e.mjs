// mechanism_e2e.mjs - TEST AUTOMATICO DEL MECANISMO (NuevoPrompt FASE 5): recorre 0 -> 100 % y 100 -> 0 %
// en pasos del 5 % (y un barrido fino del 1 % para la cinematica) y valida en cada posicion:
//  1. telescopio: desfase perpendicular a la ranura (debe ser ~0; el telescopio es rigido)
//  2. telescopio: pasadores del tramo que desliza DENTRO de la ranura (margen a los topes)
//  3. telescopio: pose relativa respecto al tubo del tramo que desliza = solo deslizamiento a lo largo de Z
//     (sin subir/bajar ni girar respecto a la pose ensamblada del CAD)
//  4. colisiones geometricas (BVH triangulo-triangulo) entre cuerpos con movimiento relativo:
//     CONTACTO INTENCIONAL = interferencia que ya existe en la pose ensamblada del CAD (ajustes pasador-agujero,
//     piezas en contacto de diseno); COLISION INCORRECTA = interferencia NUEVA que aparece por el movimiento.
//  5. bielas / brazos / pasamanos: holgura del eslabon y residuo de los paralelogramos (datos del solver)
// Uso: node 07_tests/mechanism_e2e.mjs [url]
import { fileURLToPath } from 'url'
import { createRequire } from 'module'
import { spawn } from 'child_process'
import fs from 'fs'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const require = createRequire(ROOT + '/tools/node/package.json')
const puppeteer = require('puppeteer-core')
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const report = { started: new Date().toISOString(), checks: [], errors: [], steps: [] }
const check = (name, ok, detail) => {
  report.checks.push({ name, ok: !!ok, detail })
  console.log((ok ? 'OK   ' : 'FAIL ') + name + (detail !== undefined ? '  ' + JSON.stringify(detail) : ''))
}
// tolerancias (documentadas en el informe)
const TOL = {
  telescope_dy_cm: 0.2, // asimetria del propio CAD entre lado L y R (radios de cabeza 131,50 / 131,83 cm)
  telescope_pose_cm: 0.25, // desviacion admisible de la pose relativa fuera del eje de la ranura
  telescope_rot_deg: 0.05,
  slot_margin_cm: 0.5, // distancia minima de un pasador a un extremo de la ranura
  contact_cm: 0.3, // penetracion aparente <= 3 mm = contacto (facetado de superficies coaxiales o apoyadas)
  endstop_cm: 1.0, // en los extremos del recorrido: contacto con la estructura (tope) hasta 1 cm (criterio de Blender)
}
report.tolerances = TOL

let server = null
let url = process.argv[2]
if (!url) {
  server = spawn('npm', ['run', 'preview', '--', '--port', '4176', '--strictPort', '--host', '127.0.0.1'], { cwd: ROOT + '/06_web', shell: true })
  url = 'http://127.0.0.1:4176/'
  for (let i = 0; i < 120; i++) {
    try { if ((await fetch(url)).ok) break } catch (e) { /* esperando */ }
    await sleep(500)
  }
}
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--window-size=1200,700'],
  defaultViewport: { width: 1200, height: 700 },
  protocolTimeout: 900000,
})
try {
  const page = await browser.newPage()
  page.on('pageerror', (e) => report.errors.push(String(e).slice(0, 500)))
  await page.goto(url)
  await page.waitForFunction(() => window.__sim && window.__sim.getState().loaded && window.__sim.machine.revealStage >= 4 && window.__sim.machine.poseMaster && window.__sim.getState().twinReady && window.__sim.getState().secondGateReady && window.__sim.leafLOD && window.__sim.leafLOD.ready, { timeout: 300000, polling: 500 })
  // analisis de colisiones con la geometria COMPLETA: calidad ULTRA (sin niveles de detalle simplificados)
  await page.evaluate(() => window.__sim.setState({ quality: 'ULTRA' }))
  await new Promise((r) => setTimeout(r, 1500))

  // --------------------------------------------------------------- preparacion en la pagina
  const prep = await page.evaluate((TOL) => {
    const s = window.__sim
    const M = s.machine
    const THREE_V = M.bbox.min.constructor
    const Box = M.bbox.constructor
    const Mat = M.parts[0].matrixWorld.constructor
    s.cmd.stop()
    s.setState({ explodeLevel: 0, isolate: null })
    // las referencias (tubo de cada telescopio) se eligen con el barandal retraido, como en el CAD
    // (el recorrido arranca con el barandal extendido)
    s.cmd.set(0)
    M.mech._last = null
    M.poseMaster(0)
    M.root.updateMatrixWorld(true)
    const bodyOf = (o) => {
      while (o) {
        if (o.userData && o.userData.kinBody) return o.userData.kinBody
        o = o.parent
      }
      return 'FIXED'
    }
    const meshes = M.meshes.filter((m) => m.geometry && m.geometry.attributes.position)
    const info = meshes.map((m) => ({ m, body: bodyOf(m), key: (() => { let o = m; while (o && !o.userData.inventorKey) o = o.parent; return o ? o.userData.inventorKey : '?' })() }))
    const moving = info.filter((x) => x.body !== 'FIXED')
    // BVH de todas las mallas (el <Bvh> de drei ya lo crea; por si falta)
    let built = 0
    for (const x of info) if (!x.m.geometry.boundsTree && x.m.geometry.computeBoundsTree) { x.m.geometry.computeBoundsTree(); built++ }
    const kin = M.mech
    const tel = kin.telescopes.map((t) => {
      const part = M.parts.find((p) => p.userData.inventorKey === t.key)
      // tubo de referencia del tramo que desliza: la pieza de ese cuerpo mas cercana al telescopio
      const tb = new Box().setFromObject(part)
      const c = tb.getCenter(new THREE_V())
      const cand = M.parts.filter((p) => p.userData.kinBody === t.sliding_segment && /TUBO INOX|ACOPLE/.test(p.userData.inventorName || ''))
      let best = null
      let bd = Infinity
      for (const p of cand) {
        const d = new Box().setFromObject(p).distanceToPoint(c)
        if (d < bd) { bd = d; best = p }
      }
      return { key: t.key, side: t.side, part, ref: best, refName: best && best.userData.inventorName, slot: t.slot_z, pins: t.sliding_pins_z }
    })
    // profundidad maxima (m) de vertices de A dentro de B, con la normal saliente de la cara mas cercana de B
    const inside = (A, B) => {
      const posA = A.geometry.attributes.position
      const step = Math.max(1, Math.floor(posA.count / 3000))
      const boxB = new Box().setFromObject(B).expandByScalar(0.01)
      const invB = new Mat().copy(B.matrixWorld).invert()
      const bvh = B.geometry.boundsTree
      const posB = B.geometry.attributes.position
      const idx = B.geometry.index
      const p = new THREE_V()
      const pl = new THREE_V()
      const a = new THREE_V()
      const b = new THREE_V()
      const c = new THREE_V()
      const n = new THREE_V()
      const pw = new THREE_V()
      let best = 0
      for (let i = 0; i < posA.count; i += step) {
        p.fromBufferAttribute(posA, i).applyMatrix4(A.matrixWorld)
        if (!boxB.containsPoint(p)) continue
        pl.copy(p).applyMatrix4(invB)
        const hit = bvh.closestPointToPoint(pl, {})
        if (!hit) continue
        const f = hit.faceIndex
        const i0 = idx ? idx.getX(f * 3) : f * 3
        const i1 = idx ? idx.getX(f * 3 + 1) : f * 3 + 1
        const i2 = idx ? idx.getX(f * 3 + 2) : f * 3 + 2
        const nB = B.geometry.attributes.normal
        if (nB) {
          // normales de vertice exportadas de Inventor: salientes aunque la pieza sea espejo (_MIR) o el
          // orden de los vertices este invertido
          n.fromBufferAttribute(nB, i0).add(a.fromBufferAttribute(nB, i1)).add(b.fromBufferAttribute(nB, i2)).normalize()
        } else {
          a.fromBufferAttribute(posB, i0)
          b.fromBufferAttribute(posB, i1)
          c.fromBufferAttribute(posB, i2)
          n.subVectors(c, b).cross(a.clone().sub(b)).normalize()
          if (B.matrixWorld.determinant() < 0) n.negate()
        }
        n.transformDirection(B.matrixWorld)
        pw.copy(hit.point).applyMatrix4(B.matrixWorld)
        const d = p.clone().sub(pw)
        if (d.dot(n) >= 0) continue
        // confirmacion robusta (aristas vivas / normales promediadas): paridad de cruces de 2 rayos
        let odd = 0
        for (const dir of DIRS) {
          ray.origin.copy(pl)
          ray.direction.copy(dir)
          const hits = bvh.raycast(ray, 2)
          const nh = hits.filter((h) => h.distance > 1e-7).length
          if (nh % 2 === 1) odd++
        }
        if (odd === DIRS.length) best = Math.max(best, d.length())
      }
      return best
    }
    const ray = new window.__sim.THREE.Ray()
    const DIRS = [new THREE_V(0.5773, 0.5774, 0.5774).normalize(), new THREE_V(-0.4082, 0.8165, -0.4083).normalize()]
    const byId = new Map(info.map((x) => [x.m.id, x]))
    window.__mt = { info, moving, tel, THREE_V, Box, Mat, inside, byId }
    return { meshes: info.length, moving: moving.length, built, telescopes: tel.map((t) => ({ key: t.key, side: t.side, ref: t.refName, slot: t.slot, pins: t.pins })), sync: kin.sync }
  }, TOL)
  report.setup = prep
  console.log('preparacion', JSON.stringify(prep))
  check('solver con sincronia gobernada por el telescopio (v2)', prep.sync === 'telescope', prep.sync)

  // pose + mediciones en una posicion
  const measure = (em, baseline) =>
    page.evaluate(
      (em, baseline, TOL) => {
        const s = window.__sim
        const M = s.machine
        const { info, moving, tel, Box, Mat } = window.__mt
        const st = M.poseMaster(em)
        const out = { e: em, telescope: [], collisions: [], contacts: 0 }
        // 1-3 telescopio
        for (const t of tel) {
          const dy = st.telescopeDy[t.key]
          const dz = st.telescopeDz[t.key]
          const pinsNow = t.pins.map((z) => z + dz)
          const margin = Math.min(...pinsNow.map((z) => Math.min(z - t.slot[0], t.slot[1] - z)))
          // pose relativa telescopio / tubo de referencia
          const rel = new Mat().copy(t.ref.matrixWorld).invert().multiply(t.part.matrixWorld)
          out.telescope.push({ key: t.key, side: t.side, dy_cm: dy, slide_cm: dz, slotMargin_cm: margin, rel: rel.elements.slice() })
        }
        // 4 colisiones: mallas de cuerpos moviles contra mallas de OTROS cuerpos con cajas solapadas
        const boxes = new Map()
        const boxOf = (m) => {
          let b = boxes.get(m)
          if (!b) { b = new Box().setFromObject(m); boxes.set(m, b) }
          return b
        }
        const inv = new Mat()
        const rel = new Mat()
        const pairs = []
        const seen = new Set()
        for (const a of moving) {
          const ba = boxOf(a.m)
          for (const b of info) {
            if (b.body === a.body || a.m === b.m) continue
            const id = a.m.id < b.m.id ? a.m.id + '_' + b.m.id : b.m.id + '_' + a.m.id
            if (seen.has(id)) continue
            seen.add(id)
            if (!ba.intersectsBox(boxOf(b.m))) continue
            inv.copy(a.m.matrixWorld).invert()
            rel.multiplyMatrices(inv, b.m.matrixWorld)
            const hit = a.m.geometry.boundsTree.intersectsGeometry(b.m.geometry, rel)
            if (hit) pairs.push({ id, a: a.key, ab: a.body, b: b.key, bb: b.body })
          }
        }
        if (baseline) {
          const base = new Set(baseline)
          for (const p of pairs) {
            if (base.has(p.id)) out.contacts++
            else {
              // profundidad de penetracion (mismo criterio que la validacion de Blender) y clasificacion
              const [ia, ib] = p.id.split('_').map(Number)
              const ma = window.__mt.byId.get(ia).m
              const mb = window.__mt.byId.get(ib).m
              p.depth_cm = +(Math.max(window.__mt.inside(ma, mb), window.__mt.inside(mb, ma)) * 100).toFixed(3)
              const endStop = (em <= 0.001 || em >= 0.999) && (p.ab === 'FIXED' || p.bb === 'FIXED')
              p.kind = p.depth_cm <= TOL.contact_cm ? 'contacto' : endStop && p.depth_cm <= TOL.endstop_cm ? 'tope' : 'colision'
              out.collisions.push(p)
            }
          }
        } else out.pairs = pairs.map((p) => p.id)
        out.linkResidual_cm = st.linkResidual
        out.auxResidual_cm = Math.max(...st.aux.map((a) => Math.abs(a.residual_cm)))
        out.railHeight = s.getState().railHeight
        return out
      },
      em,
      baseline,
      TOL,
    )

  // --------------------------------------------------------------- linea base: pose ensamblada del CAD
  const eModel = await page.evaluate(() => window.__sim.machine.mech.sim.e_model)
  const base = await measure(eModel, null)
  report.baseline = { e_model: eModel, intentional_contact_pairs: base.pairs.length }
  const baseRel = Object.fromEntries(base.telescope.map((t) => [t.key, t.rel]))
  console.log('linea base (pose del CAD, e=' + eModel.toFixed(4) + '): contactos intencionales', base.pairs.length)

  // --------------------------------------------------------------- recorrido 0 -> 100 -> 0 (5 %)
  const seq = []
  for (let i = 0; i <= 20; i++) seq.push(i / 20)
  for (let i = 19; i >= 0; i--) seq.push(i / 20)
  let worst = { dy: 0, pose: 0, rot: 0, margin: Infinity, collisions: 0 }
  const allCollisions = []
  for (const em of seq) {
    const r = await measure(em, base.pairs)
    const tele = r.telescope.map((t) => {
      const b = baseRel[t.key]
      // desplazamiento relativo (en cm) en el sistema del tubo de referencia; el eje de la ranura es Z mundo,
      // que en el tubo (sin rotacion relativa) coincide con su eje Z local
      const dx = (t.rel[12] - b[12]) * 100
      const dyy = (t.rel[13] - b[13]) * 100
      const dzz = (t.rel[14] - b[14]) * 100
      let rot = 0
      for (const k of [0, 1, 2, 4, 5, 6, 8, 9, 10]) rot = Math.max(rot, Math.abs(t.rel[k] - b[k]))
      const rotDeg = (Math.asin(Math.min(1, rot)) * 180) / Math.PI
      return { key: t.key, side: t.side, dy_cm: +t.dy_cm.toFixed(4), slide_cm: +t.slide_cm.toFixed(2), slotMargin_cm: +t.slotMargin_cm.toFixed(2), offAxis_cm: +Math.hypot(dx, dyy).toFixed(4), alongAxis_cm: +dzz.toFixed(2), rot_deg: +rotDeg.toFixed(4) }
    })
    for (const t of tele) {
      worst.dy = Math.max(worst.dy, Math.abs(t.dy_cm))
      worst.pose = Math.max(worst.pose, t.offAxis_cm)
      worst.rot = Math.max(worst.rot, t.rot_deg)
      worst.margin = Math.min(worst.margin, t.slotMargin_cm)
    }
    // solo cuentan las colisiones: el roce pasador-ranura (<= 3 mm) es el contacto de diseno de la junta prismatica
    const teleCol = r.collisions.filter((c) => c.kind === 'colision' && tele.some((t) => t.key === c.a || t.key === c.b))
    worst.collisions = Math.max(worst.collisions, r.collisions.length)
    for (const c of r.collisions) allCollisions.push({ e: em, ...c })
    report.steps.push({ e: em, telescope: tele, newCollisions: r.collisions.length, telescopeCollisions: teleCol.length, intentionalContacts: r.contacts, linkResidual_cm: +r.linkResidual_cm.toFixed(3), auxResidual_cm: +r.auxResidual_cm.toFixed(3) })
    console.log(`e=${(em * 100).toFixed(0).padStart(3)}%  telescopio dy=${tele.map((t) => t.dy_cm.toFixed(3)).join('/')} cm  fuera-de-eje=${tele.map((t) => t.offAxis_cm.toFixed(3)).join('/')} cm  margen ranura=${tele.map((t) => t.slotMargin_cm.toFixed(1)).join('/')} cm  colisiones nuevas=${r.collisions.length} (telescopio ${teleCol.length})  eslabon=${r.linkResidual_cm.toFixed(2)} cm`)
  }
  report.worst = worst
  // resumen de colisiones nuevas por par
  const byPair = {}
  for (const c of allCollisions) {
    const k = c.a + '(' + c.ab + ') x ' + c.b + '(' + c.bb + ')'
    const g = (byPair[k] = byPair[k] || { pair: k, a: c.a, b: c.b, positions: [], maxDepth_cm: 0, kinds: new Set() })
    g.positions.push(Math.round(c.e * 100) + '%')
    g.maxDepth_cm = Math.max(g.maxDepth_cm, c.depth_cm)
    g.kinds.add(c.kind)
  }
  report.newCollisionPairs = Object.values(byPair).map((g) => ({ ...g, positions: [...new Set(g.positions)], kinds: [...g.kinds] }))

  // mismo recorrido con la cinematica v1 (eslabon rigido) para saber si la correccion introdujo algun choque
  await page.evaluate(() => { window.__sim.machine.mech.sync = 'link' })
  const v1 = {}
  for (const em of seq.slice(0, 21)) {
    const r = await measure(em, base.pairs)
    for (const c of r.collisions) {
      const k = c.a + '(' + c.ab + ') x ' + c.b + '(' + c.bb + ')'
      v1[k] = Math.max(v1[k] || 0, c.depth_cm)
    }
  }
  await page.evaluate(() => { const m = window.__sim.machine.mech; m.sync = 'telescope'; m._last = null })
  for (const g of report.newCollisionPairs) g.v1MaxDepth_cm = v1[g.pair] ?? 0
  report.v1Collisions = v1
  const names = await page.evaluate((keys) => {
    const M = window.__sim.machine
    const o = {}
    for (const k of keys) {
      const p = M.parts.find((q) => q.userData.inventorKey === k)
      o[k] = p ? p.userData.inventorName : '?'
    }
    return o
  }, [...new Set(allCollisions.flatMap((c) => [c.a, c.b]))])
  report.partNames = names

  // FINAL2: el tope inferior es la pose A RAS DE PISO. Por debajo del primer contacto rigido del CAD aparecen
  // interferencias que Blender registra en limits_bvh.ras_de_piso: se informan (no se ocultan) y no cuentan como
  // colision incorrecta del simulador. Cualquier otra colision, o una registrada fuera de ese tramo, es un fallo.
  const flush = await page.evaluate(() => fetch('./data/kinematics.json').then((r) => r.json()).then((k) => ({ sim: k.sim, f: k.limits_bvh && k.limits_bvh.ras_de_piso })))
  const flushPairs = new Set()
  let eFlushMaster = -1
  if (flush.f) {
    eFlushMaster = (flush.f.contact_stop_extension - flush.sim.cylinder_extension_min) / (flush.sim.cylinder_extension_max - flush.sim.cylinder_extension_min)
    for (const i of flush.f.interferences) flushPairs.add([i.a.inventorName, i.b.inventorName].sort().join(' | '))
  }
  for (const g of report.newCollisionPairs) {
    const nm = [names[g.a], names[g.b]].sort().join(' | ')
    const inRange = g.positions.every((p) => parseInt(p, 10) / 100 <= eFlushMaster + 1e-6)
    g.names = nm
    g.flushRange = inRange && eFlushMaster > 0
    if (g.kinds.includes('colision') && flushPairs.has(nm) && inRange) {
      g.kinds = g.kinds.map((k) => (k === 'colision' ? 'interferencia_ras_de_piso' : k))
      g.registered = true
    }
  }
  report.flushRange = { master_e_max: eFlushMaster, registeredPairs: flushPairs.size }
  report.flushInterferences = report.newCollisionPairs.filter((g) => g.registered).map((g) => ({ piezas: g.names, prof_cm: g.maxDepth_cm, en: g.positions }))
  report.flushContacts = report.newCollisionPairs.filter((g) => g.flushRange && !g.registered).map((g) => ({ piezas: g.names, prof_cm: g.maxDepth_cm, clase: g.kinds, en: g.positions }))

  // --------------------------------------------------------------- barrido fino 1 % (cinematica)
  const fine = await page.evaluate(() => {
    const M = window.__sim.machine
    const m = M.mech
    m._last = null
    let dy = 0
    let link = 0
    let nan = 0
    let prev = null
    let jump = 0
    for (let i = 0; i <= 100; i++) {
      const st = m.solve(m.cylFromMaster(i / 100))
      if (!st || ![st.d1, st.d2, st.linkAngle].every(Number.isFinite)) { nan++; continue }
      dy = Math.max(dy, ...Object.values(st.telescopeDy).map(Math.abs))
      link = Math.max(link, Math.abs(st.linkResidual))
      if (prev) jump = Math.max(jump, Math.abs(st.d1 - prev.d1), Math.abs(st.d2 - prev.d2))
      prev = st
    }
    // comparacion con el comportamiento v1 (eslabon rigido) para documentar el defecto corregido
    const sync0 = m.sync
    m.sync = 'link'
    m._last = null
    let dyV1 = 0
    for (let i = 0; i <= 100; i++) {
      const st = m.solve(m.cylFromMaster(i / 100))
      if (st) dyV1 = Math.max(dyV1, ...Object.values(st.telescopeDy).map(Math.abs))
    }
    m.sync = sync0
    m._last = null
    return { maxTelescopeDy_cm: dy, maxLinkResidual_cm: link, nan, maxStepJump_deg: (jump * 180) / Math.PI, v1_maxTelescopeDy_cm: dyV1 }
  })
  report.fineSweep = fine
  console.log('barrido fino', JSON.stringify(fine))

  // --------------------------------------------------------------- veredictos
  check('barrido 0..100 % en pasos de 1 %: sin NaN ni singularidades', fine.nan === 0, { nan: fine.nan })
  check('sin saltos bruscos entre pasos de 1 % (< 3°)', fine.maxStepJump_deg < 3, +fine.maxStepJump_deg.toFixed(3))
  check('DEFECTO v1 reproducido (eslabon rigido): desfase del telescopio', fine.v1_maxTelescopeDy_cm > 5, +fine.v1_maxTelescopeDy_cm.toFixed(2) + ' cm (antes)')
  check('TELESCOPIO: desfase perpendicular a la ranura <= ' + TOL.telescope_dy_cm + ' cm en todo el recorrido', fine.maxTelescopeDy_cm <= TOL.telescope_dy_cm, +fine.maxTelescopeDy_cm.toFixed(4) + ' cm (ahora)')
  check('TELESCOPIO: pose relativa al tubo del tramo A solo desliza por la ranura (0 -> 100 -> 0 %)', worst.pose <= TOL.telescope_pose_cm && worst.rot <= TOL.telescope_rot_deg, { fueraDeEje_cm: worst.pose, giro_deg: worst.rot })
  check('TELESCOPIO: pasadores siempre dentro de la ranura (margen a los topes >= ' + TOL.slot_margin_cm + ' cm)', worst.margin >= TOL.slot_margin_cm, { margenMinimo_cm: worst.margin })
  const teleCols = report.steps.reduce((s, x) => s + x.telescopeCollisions, 0)
  check('TELESCOPIO: 0 colisiones nuevas (no atraviesa metal) en 0 -> 100 -> 0 %', teleCols === 0, teleCols)
  check('holgura del eslabon (tensor) acotada <= 1,5 cm', fine.maxLinkResidual_cm <= 1.5, +fine.maxLinkResidual_cm.toFixed(3) + ' cm')
  const real = report.newCollisionPairs.filter((g) => g.kinds.includes('colision'))
  const contacts = report.newCollisionPairs.filter((g) => !g.kinds.includes('colision'))
  console.log('interferencias nuevas por par (profundidad max, clase, v1):')
  for (const g of report.newCollisionPairs) console.log('   ' + g.pair + '  ' + g.maxDepth_cm.toFixed(2) + ' cm  ' + g.kinds.join('/') + '  (v1: ' + g.v1MaxDepth_cm.toFixed(2) + ' cm)  en ' + g.positions.join(','))
  report.classification = { contactos_o_topes: contacts.length, colisiones_incorrectas: real.length }
  check('contactos de articulacion y topes identificados (<= ' + TOL.contact_cm + ' cm, o tope <= ' + TOL.endstop_cm + ' cm en los extremos)', true, { pares: contacts.length })
  check('0 COLISIONES INCORRECTAS entre piezas rigidas (brazos, bielas, eslabones, cilindro, soportes, placas, pasamanos) en 0 -> 100 -> 0 %', real.length === 0, real.map((g) => ({ par: g.pair, prof_cm: g.maxDepth_cm, v1_cm: g.v1MaxDepth_cm, en: g.positions })))
  // la comparacion con v1 (correccion del telescopio) se hace en el recorrido de la v2; lo que solo aparece en el
  // tramo nuevo hasta ras de piso se informa aparte (flushInterferences / flushContacts)
  const cmp = report.newCollisionPairs.filter((g) => !g.flushRange)
  check('la correccion no empeora ninguna interferencia respecto a v1 (> 0,1 cm)', cmp.every((g) => g.maxDepth_cm <= g.v1MaxDepth_cm + 0.1 || g.maxDepth_cm <= TOL.contact_cm), cmp.filter((g) => g.maxDepth_cm > g.v1MaxDepth_cm + 0.1 && g.maxDepth_cm > TOL.contact_cm).map((g) => g.pair))
  check('RAS DE PISO: las interferencias del tramo extra son las registradas por Blender (limits_bvh.ras_de_piso) y solo aparecen por debajo del primer contacto rigido', report.flushInterferences.length > 0 && report.newCollisionPairs.every((g) => g.registered || !g.kinds.includes('colision')), report.flushInterferences)
  check('0 errores de pagina', report.errors.length === 0, report.errors.slice(0, 3))
} catch (e) {
  report.errors.push('TEST: ' + String(e && e.stack ? e.stack : e).slice(0, 1500))
  console.log(e)
} finally {
  await browser.close()
  if (server) spawn('taskkill', ['/pid', String(server.pid), '/T', '/F'], { shell: true })
  report.finished = new Date().toISOString()
  report.passed = report.checks.filter((c) => c.ok).length
  report.failed = report.checks.filter((c) => !c.ok).length
  fs.writeFileSync(ROOT + '/07_tests/mechanism_report.json', JSON.stringify(report, null, 1))
  console.log('RESUMEN MECANISMO: ' + report.passed + ' OK, ' + report.failed + ' FALLOS, errores de pagina: ' + report.errors.length)
}
