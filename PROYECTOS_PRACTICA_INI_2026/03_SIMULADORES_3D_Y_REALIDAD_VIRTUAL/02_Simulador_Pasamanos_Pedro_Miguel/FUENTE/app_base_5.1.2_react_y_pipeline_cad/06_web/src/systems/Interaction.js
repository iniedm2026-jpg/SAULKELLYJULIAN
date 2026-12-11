// Interaction.js - InteractionManager + InspectionSystem + DisassemblySystem (NuevoPrompt FASES 8-11).
// Independiente del dispositivo: lo usan el HUD/raton en PC y los mandos/manos en VR (xr/XRSystem.jsx).
//
// MODOS
//   operacion  -> maquina ensamblada; se puede seleccionar y consultar cualquier pieza (sin moverla)
//   inspeccion -> una pieza se "saca" como COPIA para mirarla/girarla; el original no se mueve y queda
//                 oculto con una silueta en su sitio. DEVOLVER PIEZA -> la copia vuelve a la posicion exacta.
//   desarme    -> las piezas se retiran siguiendo la LOGICA DE MONTAJE (derivada de contactos geometricos BVH):
//                 tuerca -> arandela -> tornillo/pasador -> pieza. Una pieza no se retira mientras tenga
//                 tornilleria sin retirar que la toque. ARMAR devuelve todo EXACTAMENTE a su sitio.
// La logica de montaje es una interpretacion tecnica a partir de la geometria (validar con el responsable).
import * as THREE from 'three'
import { levelSet } from '../render/LOD'
import { machine } from '../components/Machine'
import { getState, setState, toast } from '../sim/store'

export const interaction = {
  removed: new Map(), // part -> { offset(local), spin, targetOffset, targetSpin, axisLocal, held }
  inspecting: null, // { part, clone, ghost, anim }
  stats: { removed: 0, blockedAttempts: 0 },
}

const _b1 = new THREE.Box3()
const _b2 = new THREE.Box3()
const _m = new THREE.Matrix4()

export function setInteractionMode(m) {
  const cur = getState().interactionMode
  if (cur === m) return
  if (cur === 'inspeccion' && interaction.inspecting) returnInspection(true)
  setState({ interactionMode: m })
  toast({ operacion: 'MODO OPERACIÓN: máquina ensamblada', inspeccion: 'MODO INSPECCIÓN: selecciona una pieza y sácala para verla', desarme: 'MODO DESARME: retira tornillería y piezas en orden de montaje' }[m])
}

function meshesOf(part) {
  const out = []
  part.traverse((c) => c.isMesh && !c.userData.isGhost && out.push(c))
  return out
}

function kindOf(part) {
  const u = part.userData
  if (!u.isFastener) return 'pieza'
  const t = u.partType || ''
  if (/tuerca/.test(t)) return 'tuerca'
  if (/arandela/.test(t)) return 'arandela'
  if (/clip|prisionero|chaveta/.test(t)) return 'clip'
  return 'tornillo'
}

// contacto geometrico real entre dos piezas (BVH): interseccion o separacion < 2 mm
function touching(a, b) {
  _b1.setFromObject(a).expandByScalar(0.003)
  _b2.setFromObject(b)
  if (!_b1.intersectsBox(_b2)) return false
  for (const ma of meshesOf(a)) {
    const bvh = ma.geometry.boundsTree
    if (!bvh) continue
    for (const mb of meshesOf(b)) {
      _m.copy(ma.matrixWorld).invert().multiply(mb.matrixWorld)
      if (bvh.intersectsGeometry(mb.geometry, _m)) return true
      const t1 = {}
      const t2 = {}
      const s = new THREE.Vector3()
      ma.getWorldScale(s)
      const d = bvh.closestPointToGeometry(mb.geometry, _m, t1, t2, 0, 0.002 / Math.max(1e-6, s.x))
      if (d && t1.distance !== undefined && t1.distance * s.x < 0.002) return true
    }
  }
  return false
}

// tornilleria que impide retirar 'part' (orden de montaje)
export function blockersOf(part) {
  const k = kindOf(part)
  if (k === 'tuerca' || k === 'clip') return []
  const leaves = machine.parts.filter((p) => p.userData.isFastener && p !== part && !interaction.removed.has(p) && p.children.some((c) => c.isMesh || c.children.length))
  const want = k === 'pieza' ? () => true : (q) => kindOf(q) === 'tuerca'
  return leaves.filter((q) => want(q) && touching(part, q))
}

export function canRemove(part) {
  const b = blockersOf(part)
  return { ok: b.length === 0, blockers: b }
}

function worldAxisOf(part) {
  const u = part.userData
  if (u.fastAxis) return u.fastAxis.clone().applyQuaternion(part.getWorldQuaternion(new THREE.Quaternion())).normalize()
  // pieza: alejarse del centro de su subensamblaje / de la maquina
  const c = _b1.setFromObject(part).getCenter(new THREE.Vector3())
  const ref = machine.bbox.getCenter(new THREE.Vector3())
  const d = c.sub(ref)
  d.y = Math.abs(d.y) * 0.5 + 0.3
  return d.normalize()
}

// retirar (PC): tornilleria -> desenroscar (giro + traslacion axial); pieza -> deslizar hacia fuera
// manual = true (VR): el avance lo da el usuario (giro de la muneca) con setRemovalProgress(part, 0..1)
export function removePart(part, manual = false) {
  if (!part || interaction.removed.has(part)) return { ok: false, reason: 'ya retirada' }
  const r = canRemove(part)
  if (!r.ok) {
    interaction.stats.blockedAttempts++
    return { ok: false, reason: 'bloqueada', blockers: r.blockers }
  }
  const u = part.userData
  const axW = worldAxisOf(part)
  const size = _b1.setFromObject(part).getSize(new THREE.Vector3()).length()
  const dist = u.isFastener ? Math.max(0.04, size * 1.4) : Math.max(0.2, Math.min(0.8, size * 0.6))
  // desplazamiento en el espacio del padre
  const pq = part.parent.getWorldQuaternion(new THREE.Quaternion()).invert()
  const ps = new THREE.Vector3()
  part.parent.getWorldScale(ps)
  const offLocal = axW.clone().applyQuaternion(pq).multiplyScalar(dist / Math.max(1e-6, ps.x))
  const axisLocal = u.fastAxis ? u.fastAxis.clone() : null
  interaction.removed.set(part, {
    offset: new THREE.Vector3(),
    spin: 0,
    targetOffset: offLocal,
    targetSpin: u.isFastener && kindOf(part) !== 'clip' ? Math.PI * 2 * 4 : 0, // 4 vueltas (visual, sin rosca real)
    axisLocal,
    t: 0,
    manual,
    progress: 0,
  })
  u.userRemoved = true
  interaction.stats.removed++
  setState({ removedCount: interaction.removed.size })
  return { ok: true }
}

// avance manual de la extraccion (0 = montada, 1 = fuera): giro + traslacion axial
export function setRemovalProgress(part, p) {
  const rec = interaction.removed.get(part)
  if (!rec) return
  rec.progress = Math.max(0, Math.min(1, p))
  const u = part.userData
  rec.offset.copy(rec.targetOffset).multiplyScalar(rec.progress)
  rec.spin = rec.targetSpin * rec.progress
  part.position.copy(u.restPos).add(rec.offset)
  part.quaternion.copy(u.restQuat)
  if (rec.axisLocal && rec.spin) part.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(rec.axisLocal, -rec.spin))
}

export function removalOf(part) {
  return interaction.removed.get(part) || null
}

// VR: la pieza retirada pasa a la mano (se conserva su pose de montaje para ARMAR)
export function attachRemovedToHand(part, hand) {
  const rec = interaction.removed.get(part)
  if (!rec) return false
  rec.held = hand
  rec.parent = rec.parent || part.parent
  hand.attach(part)
  return true
}

export function releaseFromHand(part) {
  const rec = interaction.removed.get(part)
  if (!rec || !rec.held) return
  rec.held = null
  // queda donde se solto (en el espacio del mundo, colgando de la escena)
  const scene = rec.parent ? rootOf(rec.parent) : null
  if (scene) scene.attach(part)
  rec.free = true
}

function rootOf(o) {
  while (o.parent) o = o.parent
  return o
}

// ARMAR: todo vuelve a su posicion de montaje exacta
export function reassembleAll(instant = false) {
  for (const [part, rec] of interaction.removed) {
    if (rec.parent && part.parent !== rec.parent) rec.parent.add(part) // re-colgar del padre original
    rec.returning = true
    rec.manual = false
    rec.targetOffset = new THREE.Vector3()
    rec.targetSpin = 0
    if (instant || rec.free) {
      finishReturn(part, rec)
    }
  }
  if (instant) interaction.removed.clear()
  setState({ removedCount: interaction.removed.size })
}

function finishReturn(part, rec) {
  const u = part.userData
  part.position.copy(u.restPos)
  part.quaternion.copy(u.restQuat)
  u.userRemoved = false
  rec.done = true
}

// animaciones de retirada / regreso (llamar cada frame)
export function interactionFrame(dt) {
  for (const [part, rec] of interaction.removed) {
    if (rec.held || rec.free || rec.manual) continue
    const u = part.userData
    const k = 1 - Math.exp(-dt * (rec.returning ? 6 : 3.2))
    rec.offset.lerp(rec.targetOffset, k)
    rec.spin += (rec.targetSpin - rec.spin) * k
    part.position.copy(u.restPos).add(rec.offset)
    part.quaternion.copy(u.restQuat)
    if (rec.axisLocal && rec.spin) part.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(rec.axisLocal, -rec.spin))
    if (rec.returning && rec.offset.lengthSq() < 1e-10 && Math.abs(rec.spin) < 1e-4) finishReturn(part, rec)
  }
  let changed = false
  for (const [part, rec] of interaction.removed) if (rec.done) {
    interaction.removed.delete(part)
    changed = true
  }
  if (changed) setState({ removedCount: interaction.removed.size })
  const ins = interaction.inspecting
  if (ins && ins.anim) {
    const a = ins.anim
    a.t = Math.min(1, a.t + dt / a.dur)
    const e = a.t < 0.5 ? 2 * a.t * a.t : 1 - Math.pow(-2 * a.t + 2, 2) / 2
    ins.clone.position.lerpVectors(a.p0, a.p1, e)
    ins.clone.quaternion.slerpQuaternions(a.q0, a.q1, e)
    ins.clone.scale.lerpVectors(a.s0, a.s1, e)
    if (a.t >= 1) {
      ins.anim = null
      if (a.onDone) a.onDone()
    }
  }
}

// ------------------------------------------------------------------ INSPECCION (copia de la pieza)
const ghostMat = new THREE.MeshBasicMaterial({ color: '#ff8a00', transparent: true, opacity: 0.22, depthWrite: false })

export function startInspection(part, scene, magnifyTo = 0) {
  if (!part) return null
  if (interaction.inspecting) returnInspection(true)
  part.updateMatrixWorld(true)
  const clone = new THREE.Group()
  clone.name = 'INSPECCION_' + (part.userData.inventorName || '')
  const inv = new THREE.Matrix4().copy(part.matrixWorld).invert()
  const ghost = new THREE.Group()
  for (const m of meshesOf(part)) {
    // la copia de inspeccion se ve de cerca: siempre con la geometria original completa
    const c = new THREE.Mesh(levelSet(m.geometry) ? levelSet(m.geometry).levels[0] : m.geometry, m.userData.origMaterial || m.material)
    c.matrixAutoUpdate = true
    new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld).decompose(c.position, c.quaternion, c.scale)
    c.userData.inspectClone = true
    c.castShadow = true
    clone.add(c)
    const g = new THREE.Mesh(m.geometry, ghostMat)
    m.matrixWorld.decompose(g.position, g.quaternion, g.scale)
    g.raycast = () => {}
    ghost.add(g)
  }
  part.matrixWorld.decompose(clone.position, clone.quaternion, clone.scale)
  // pivote en el centro de la pieza (se gira alrededor de su centro, no del origen del CAD)
  const box = new THREE.Box3().setFromObject(part)
  const pivot = new THREE.Group()
  pivot.name = clone.name
  box.getCenter(pivot.position)
  scene.add(pivot)
  scene.add(clone)
  pivot.updateMatrixWorld(true)
  pivot.attach(clone)
  pivot.userData.home = { p: pivot.position.clone(), q: pivot.quaternion.clone(), s: pivot.scale.clone() }
  const size = box.getSize(new THREE.Vector3()).length()
  pivot.userData.size = size
  pivot.userData.magnify = magnifyTo && size < magnifyTo ? magnifyTo / size : 1
  pivot.userData.inspectPivot = true
  scene.add(ghost)
  part.visible = false
  interaction.inspecting = { part, clone: pivot, ghost, anim: null }
  setState({ inspectingName: part.userData.inventorName || 'pieza' })
  return pivot
}

// lleva la copia a una pose (mundo) con animacion suave
export function animateInspection(pos, quat, scale, dur = 0.5, onDone) {
  const ins = interaction.inspecting
  if (!ins) return
  if (ins.clone.parent && ins.clone.parent.type !== 'Scene') rootOf(ins.clone).attach(ins.clone)
  ins.anim = { t: 0, dur, p0: ins.clone.position.clone(), q0: ins.clone.quaternion.clone(), s0: ins.clone.scale.clone(), p1: pos.clone(), q1: quat.clone(), s1: scale.clone(), onDone }
}

// DEVOLVER PIEZA: la copia vuelve a la posicion exacta del original y desaparece; el original reaparece
export function returnInspection(instant = false) {
  const ins = interaction.inspecting
  if (!ins) return
  const done = () => {
    if (ins.clone.parent) ins.clone.parent.remove(ins.clone)
    if (ins.ghost.parent) ins.ghost.parent.remove(ins.ghost)
    ins.part.visible = true
    interaction.inspecting = null
    setState({ inspectingName: null })
  }
  if (instant) return done()
  const h = ins.clone.userData.home
  animateInspection(h.p, h.q, h.s, 0.6, done)
}
