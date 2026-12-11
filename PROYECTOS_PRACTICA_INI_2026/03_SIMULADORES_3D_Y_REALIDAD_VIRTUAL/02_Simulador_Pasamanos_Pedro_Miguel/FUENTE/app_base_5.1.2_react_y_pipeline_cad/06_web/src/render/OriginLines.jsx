// OriginLines.jsx - LINEAS GUIA DEL DESARME.
// Una linea roja punteada une cada pieza (o grupo de piezas) que esta fuera de su sitio con el PUNTO DONDE ENCAJA en
// la pieza que la recibe (su "anfitriona"), en la posicion que esa pieza tenga en ese momento: la linea nunca
// apunta al aire aunque la anfitriona tambien se haya desplazado. Ese punto se marca con un punto rojo.
//  - "Pieza" = nodo de Inventor con mallas propias (tornillos, tuercas, arandelas, chapas, tubos...).
//  - Anfitriona y punto de encaje: contacto geometrico real con la maquina armada (BVH, separacion <= 6 mm),
//    preferida la pieza estructural (no tornilleria) mas grande; sin contacto, la pieza mas cercana (<= 10 cm).
//    Va precalculado en data/encajes.json (tools/generar_encajes.mjs); si falta o no corresponde al modelo, se
//    calcula tras la carga repartido en varios frames (tarda: regenerar el archivo si cambia el modelo).
//  - Solo tienen linea las piezas que se han movido; las que siguen en su sitio no apuntan a la que se fue.
//  - Por grupos (una linea por grupo, la de su pieza mas central): la tornilleria que sale de una misma cara de
//    una pieza (p. ej. 4 tornillos) es un grupo; un bloque que se mueve entero respecto de su anfitriona, otro;
//    una pieza que se mueve sola, el suyo.
//  - Lineas: TODAS (estado guideLines = 'all') o SOLO SELECCIONADAS ('selected'): cada clic en una pieza (PC o
//    gafas) anade o quita la linea de su grupo; pulsar una anfitriona muestra las lineas de lo que encaja en ella.
//  - Una llamada de dibujo para todas las lineas (LineSegments2, grosor en pixeles, tambien en el visor) y otra para
//    los puntos. Se dibujan por encima de las piezas para que se vea siempre el recorrido completo.
import { useEffect, useMemo } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { LineSegments2 } from 'three/examples/jsm/lines/LineSegments2.js'
import { LineSegmentsGeometry } from 'three/examples/jsm/lines/LineSegmentsGeometry.js'
import { LineMaterial } from 'three/examples/jsm/lines/LineMaterial.js'
import { machine } from '../components/Machine'
import { interaction } from '../systems/Interaction'
import { levelSet } from './LOD'
import { xr } from '../xr/state'
import { getState, toast } from '../sim/store'

const RED = '#e3141b'
const MIN_GAP = 0.004 // m: por debajo de esta separacion la pieza se considera en su sitio
const CONTACT = 0.006 // m: separacion maxima para considerar que dos piezas encajan
const NEAR = 0.1 // m: sin contacto, anfitriona = pieza mas cercana hasta esta distancia
const FACE_COS = 0.9 // tornilleria de una misma pieza que sale en direcciones a menos de ~25 grados: misma cara
const ENCAJES_URL = './data/encajes.json'
const REGROUP_S = 0.25 // s entre recalculos de los grupos (los extremos se actualizan cada frame)
const NO_RAYCAST = () => {}

// selected: piezas pulsadas (modo de lineas 'selected': solo se ven las lineas de sus grupos)
export const originLines = { pieces: [], byPart: new Map(), selected: new Set(), count: 0, groups: 0, ready: false, contacts: false, stats: null }

export function clearGuideSelection() {
  originLines.selected.clear()
}

const isPart = (o) => !!(o && o.userData && o.userData.inventorKey)
const isStop = (o) => !o.parent || o === machine.root || (o.name && o.name.startsWith('KIN_'))

// matriz local de reposo: las piezas y subensamblajes usan su pose de montaje; el resto de nodos no se desarma
function restLocal(o, out) {
  const u = o.userData
  if (u && u.restPos) return out.compose(u.restPos, u.restQuat, o.scale)
  o.updateMatrix()
  return out.copy(o.matrix)
}

function partOf(o) {
  while (o && !isPart(o)) o = o.parent
  return o
}

const baseGeometry = (g) => {
  const s = levelSet(g)
  return s ? s.levels[0] : g
}

// se prepara una vez con la maquina ensamblada (la pose de reposo es independiente del mecanismo)
function buildPieces() {
  const out = []
  const owned = new Map()
  for (const m of machine.meshes) {
    const p = partOf(m)
    if (!p) continue
    if (!owned.has(p)) owned.set(p, [])
    owned.get(p).push(m)
  }
  const tmp = new THREE.Matrix4()
  for (const [p, meshes] of owned) {
    if (!p.userData.restPos) continue
    // mallas en el espacio de la pieza y caja de la pieza
    const box = new THREE.Box3()
    const mr = []
    for (const m of meshes) {
      const rel = new THREE.Matrix4()
      for (let o = m; o && o !== p; o = o.parent) rel.premultiply(restLocal(o, tmp))
      const g = baseGeometry(m.geometry)
      if (!g.boundingBox) g.computeBoundingBox()
      box.union(g.boundingBox.clone().applyMatrix4(rel))
      mr.push({ g, rel })
    }
    if (box.isEmpty()) continue
    const local = box.getCenter(new THREE.Vector3())
    // cadena de nodos de la pieza hasta el cuerpo cinematico (o raiz del modelo) que la lleva
    const chain = []
    let stop = p
    const rest = new THREE.Matrix4()
    while (!isStop(stop)) {
      chain.push(stop)
      rest.premultiply(restLocal(stop, tmp))
      stop = stop.parent
    }
    const u = p.userData
    out.push({
      i: out.length,
      part: p,
      meshes,
      mr,
      box0: box,
      local,
      rest,
      home: local.clone().applyMatrix4(rest),
      stop,
      chain,
      parents: chain.map((n, k) => chain[k + 1] || stop),
      size: box.getSize(new THREE.Vector3()).length(),
      fastener: !!u.isFastener,
      host: null, // pieza donde encaja
      anchorMesh: -1, // malla de la pieza que toca a la anfitriona (-1: centro de la pieza)
      anchor: local.clone(), // punto de encaje en el espacio de esa malla (o de la pieza)
      hostMesh: -1, // malla de la anfitriona que recibe la pieza
      hostAnchor: null, // punto de encaje en el espacio de esa malla
    })
  }
  return out
}

// ------------------------------------------------------------------ contactos (anfitriona y punto de encaje)
const _t1 = {}
const _t2 = {}
const _mp = new THREE.Matrix4()
const _mpi = new THREE.Matrix4()
const _mq = new THREE.Matrix4()
const _rel = new THREE.Matrix4()
const _s = new THREE.Vector3()

// contacto mas proximo entre dos piezas en su pose de montaje: { d, ia, lp, ib, lq } o null
// (ia / ib: malla de cada pieza que toca; lp / lq: punto de encaje en el espacio de la geometria de esa malla)
function contact(pc, q, maxD) {
  let best = null
  for (let ia = 0; ia < pc.mr.length; ia++) {
    const a = pc.mr[ia]
    const bvh = a.g.boundsTree
    if (!bvh) continue
    _mp.multiplyMatrices(pc.rw, a.rel)
    _mpi.copy(_mp).invert()
    _s.setFromMatrixScale(_mp)
    const s = Math.max(_s.x, _s.y, _s.z)
    for (let ib = 0; ib < q.mr.length; ib++) {
      const b = q.mr[ib]
      if (!b.g.boundingBox) b.g.computeBoundingBox()
      _mq.multiplyMatrices(q.rw, b.rel)
      _rel.multiplyMatrices(_mpi, _mq)
      const lim = (best ? best.d : maxD) / s
      const r = bvh.closestPointToGeometry(b.g, _rel, _t1, _t2, 0, lim)
      if (!r || _t1.distance === undefined) continue
      const d = _t1.distance * s
      if (best && d >= best.d) continue
      best = { d, ia, lp: _t1.point.clone(), ib, lq: _t2.point.clone() }
    }
  }
  return best
}

// orden de preferencia de la anfitriona: estructura antes que tornilleria, y la mas grande
const prefer = (a, b) => (a.fastener !== b.fastener ? (a.fastener ? 1 : -1) : b.size - a.size)

function* contactJob(pieces) {
  const t0 = performance.now()
  for (const pc of pieces) {
    pc.rw = new THREE.Matrix4().multiplyMatrices(pc.stop.matrixWorld, pc.rest)
    pc.rwi = pc.rw.clone().invert()
    pc.wbox = pc.box0.clone().applyMatrix4(pc.rw)
  }
  yield
  const stats = { conContacto: 0, cercana: 0, sinAnfitriona: 0 }
  const grow = new THREE.Box3()
  const tightBox = new THREE.Box3()
  for (const pc of pieces) {
    grow.copy(pc.wbox).expandByScalar(NEAR)
    tightBox.copy(pc.wbox).expandByScalar(CONTACT)
    const near = []
    for (const q of pieces) if (q !== pc && q.wbox.intersectsBox(grow)) near.push(q)
    const tight = near.filter((q) => q.wbox.intersectsBox(tightBox)).sort(prefer)
    let host = null
    let c = null
    for (const q of tight) {
      c = contact(pc, q, CONTACT)
      if (c) {
        host = q
        stats.conContacto++
        break
      }
    }
    if (!host) {
      // sin contacto: la pieza mas cercana
      let bestD = NEAR
      for (const q of near) {
        const cc = contact(pc, q, bestD)
        if (cc && cc.d < bestD) {
          bestD = cc.d
          c = cc
          host = q
        }
      }
      if (host) stats.cercana++
      else stats.sinAnfitriona++
    }
    if (host && c) {
      pc.host = host
      // los puntos van en el espacio de la malla que toca: siguen a su superficie aunque la malla se mueva dentro
      // de la pieza (p. ej. cojinetes de la union telescopica)
      // y se proyectan sobre la superficie de su malla (en contactos coplanares el BVH puede dar un punto fuera)
      const onSurface = (g, v) => {
        const r = g.boundsTree && g.boundsTree.closestPointToPoint(v)
        return r ? r.point.clone() : v
      }
      pc.anchorMesh = c.ia
      pc.anchor = onSurface(pc.mr[c.ia].g, c.lp)
      pc.hostMesh = c.ib
      pc.hostAnchor = onSurface(host.mr[c.ib].g, c.lq)
    }
    yield
  }
  stats.ms = Math.round(performance.now() - t0)
  originLines.stats = stats
  originLines.contacts = true
}

// datos de encaje: por pieza (en el orden de buildPieces) su clave, la anfitriona y los dos puntos de encaje
const r5 = (v) => v.toArray().map((x) => +x.toFixed(5))
originLines.export = () => ({
  version: 2,
  n: originLines.pieces.length,
  piezas: originLines.pieces.map((pc) => ({ k: pc.part.userData.inventorKey, h: pc.host ? pc.host.i : -1, ma: pc.anchorMesh, a: r5(pc.anchor), mb: pc.hostMesh, b: pc.hostAnchor ? r5(pc.hostAnchor) : null })),
})

function applyPreset(pieces, d) {
  if (!d || d.version !== 2 || d.n !== pieces.length || !Array.isArray(d.piezas)) return false
  if (pieces.some((pc, i) => !d.piezas[i] || d.piezas[i].k !== pc.part.userData.inventorKey)) return false
  for (const pc of pieces) {
    const e = d.piezas[pc.i]
    pc.host = e.h >= 0 ? pieces[e.h] : null
    pc.anchorMesh = e.ma
    pc.anchor = new THREE.Vector3(...e.a)
    pc.hostMesh = e.mb
    pc.hostAnchor = pc.host && e.b ? new THREE.Vector3(...e.b) : null
    if (!pc.hostAnchor || !pc.host.meshes[pc.hostMesh] || !pc.meshes[pc.anchorMesh]) {
      pc.host = pc.hostAnchor = null
      pc.anchorMesh = -1
      pc.anchor = pc.local.clone()
    }
  }
  originLines.stats = { precalculado: true, conAnfitriona: pieces.filter((p) => p.host).length }
  originLines.contacts = true
  return true
}

function dotTexture() {
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const g = c.getContext('2d')
  g.fillStyle = '#ffffff'
  g.beginPath()
  g.arc(32, 32, 26, 0, Math.PI * 2)
  g.fill()
  g.lineWidth = 8
  g.strokeStyle = '#7a0006'
  g.stroke()
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

// ------------------------------------------------------------------ agrupacion
// bloque rigido que mueve a la pieza: el nodo mas bajo de su cadena desplazado respecto de su padre original
function unitOf(pc, insPart) {
  for (let k = 0; k < pc.chain.length; k++) {
    const n = pc.chain[k]
    const u = n.userData
    if (n === insPart || u.userRemoved || n.parent !== pc.parents[k]) return n.id
    if (u.restPos && (n.position.distanceToSquared(u.restPos) > 1e-10 || 1 - Math.abs(n.quaternion.dot(u.restQuat)) > 1e-7)) return n.id
  }
  return 's' + pc.stop.id
}

const _a = new THREE.Vector3()
const _b = new THREE.Vector3()
const _h = new THREE.Matrix4()
const _res = new THREE.Vector2()

export default function OriginLines() {
  const { gl, scene } = useThree()
  const objs = useMemo(() => {
    const geometry = new LineSegmentsGeometry()
    const material = new LineMaterial({ color: RED, linewidth: 2.5, dashed: true, dashSize: 0.045, gapSize: 0.03, dashScale: 1, transparent: true, opacity: 0.95, depthTest: false, depthWrite: false, toneMapped: false })
    const lines = new LineSegments2(geometry, material)
    lines.name = 'LINEAS_GUIA_DESARME'
    lines.frustumCulled = false
    lines.renderOrder = 900
    lines.raycast = NO_RAYCAST
    lines.visible = false
    const dotGeo = new THREE.BufferGeometry()
    const dots = new THREE.Points(dotGeo, new THREE.PointsMaterial({ color: RED, size: 7, sizeAttenuation: false, map: dotTexture(), alphaTest: 0.4, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }))
    dots.name = 'PUNTOS_DE_MONTAJE'
    dots.frustumCulled = false
    dots.renderOrder = 901
    dots.raycast = NO_RAYCAST
    dots.visible = false
    return { geometry, material, lines, dotGeo, dots, cap: 0, job: null, preset: undefined, reps: [], tGroup: Infinity, wasActive: false }
  }, [])

  useEffect(() => {
    scene.add(objs.lines, objs.dots)
    if (window.__sim) window.__sim.originLines = originLines
    // puntos de encaje precalculados (tools/generar_encajes.mjs); si faltan se calculan aqui
    fetch(ENCAJES_URL)
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
      .then((d) => (objs.preset = d || null))
    return () => {
      scene.remove(objs.lines, objs.dots)
      objs.geometry.dispose()
      objs.material.dispose()
      objs.dotGeo.dispose()
      objs.dots.material.map.dispose()
      objs.dots.material.dispose()
    }
  }, [scene, objs])

  // buffers con capacidad para todas las piezas (se escriben en el sitio, sin crear memoria cada frame)
  function allocate(n) {
    const o = objs
    o.cap = n
    o.geometry.setPositions(new Float32Array(n * 6))
    const dist = new THREE.InstancedInterleavedBuffer(new Float32Array(n * 2), 2, 1)
    dist.setUsage(THREE.DynamicDrawUsage)
    o.geometry.setAttribute('instanceDistanceStart', new THREE.InterleavedBufferAttribute(dist, 1, 0))
    o.geometry.setAttribute('instanceDistanceEnd', new THREE.InterleavedBufferAttribute(dist, 1, 1))
    o.geometry.attributes.instanceStart.data.setUsage(THREE.DynamicDrawUsage)
    o.dist = dist
    o.dotPos = new THREE.BufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage)
    o.dotGeo.setAttribute('position', o.dotPos)
    o.pa = new Float32Array(n * 3) // punto de encaje (en la anfitriona) de cada pieza
    o.pb = new Float32Array(n * 3) // punto de encaje en la pieza (donde esta ahora)
    o.gap = new Float32Array(n)
  }

  // posicion actual de los dos extremos de cada pieza
  function endpoints(insPart) {
    const o = objs
    const xf = (part, obj, v) => {
      v.applyMatrix4(obj.matrixWorld)
      if (insPart) {
        // la pieza inspeccionada (o una de sus piezas) se ve en la copia
        let q = part
        while (q && q !== insPart) q = partOf(q.parent)
        if (q) v.applyMatrix4(_h)
      }
      return v
    }
    for (const pc of originLines.pieces) {
      const i = pc.i
      xf(pc.part, pc.anchorMesh >= 0 ? pc.meshes[pc.anchorMesh] : pc.part, _b.copy(pc.anchor))
      if (pc.host) xf(pc.host.part, pc.host.meshes[pc.hostMesh], _a.copy(pc.hostAnchor))
      else _a.copy(pc.home).applyMatrix4(pc.stop.matrixWorld) // sin anfitriona: su sitio de montaje
      o.pa[i * 3] = _a.x
      o.pa[i * 3 + 1] = _a.y
      o.pa[i * 3 + 2] = _a.z
      o.pb[i * 3] = _b.x
      o.pb[i * 3 + 1] = _b.y
      o.pb[i * 3 + 2] = _b.z
      o.gap[i] = pc.meshes[0].userData.userVisible === false ? 0 : _a.distanceTo(_b)
    }
  }

  // grupos fijos (se recalculan cada REGROUP_S):
  //  - tornilleria que sale sola de una pieza: un grupo por pieza anfitriona y cara (misma direccion de salida):
  //    los 4 tornillos de una misma cara son un solo grupo; las tuercas del otro lado, otro;
  //  - bloque que se mueve entero respecto de su anfitriona: un grupo (bloque de la pieza, bloque de la anfitriona);
  //  - pieza que se mueve sola: su propio grupo.
  // Solo las piezas que se han movido: las que siguen en su sitio no apuntan a la pieza que se fue.
  function regroup(insPart) {
    const o = objs
    const P = originLines.pieces
    const families = new Map()
    for (const pc of P) {
      if (o.gap[pc.i] < MIN_GAP) continue
      const u1 = unitOf(pc, insPart)
      if (u1[0] === 's') continue
      const u2 = pc.host ? unitOf(pc.host, insPart) : 'r' + pc.i
      const key = pc.fastener && pc.host && u1 === pc.part.id ? 'F' + pc.host.i : u1 < u2 ? u1 + '|' + u2 : u2 + '|' + u1
      if (!families.has(key)) families.set(key, [])
      families.get(key).push(pc.i)
    }
    // dentro de cada familia, por direccion de salida (cara)
    const D = new THREE.Vector3()
    const groups = []
    for (const list of families.values()) {
      const sub = [] // { dir, members }
      for (const i of list) {
        D.set(o.pb[i * 3] - o.pa[i * 3], o.pb[i * 3 + 1] - o.pa[i * 3 + 1], o.pb[i * 3 + 2] - o.pa[i * 3 + 2]).normalize()
        let g = sub.find((s) => s.dir.dot(D) > FACE_COS)
        if (!g) sub.push((g = { dir: D.clone(), members: [] }))
        g.members.push(i)
      }
      for (const s of sub) groups.push(s.members)
    }
    // linea de cada grupo: la de la pieza mas proxima al centro del grupo (sus dos extremos estan en piezas reales)
    const reps = []
    const groupOf = new Int32Array(P.length).fill(-1)
    groups.forEach((list, g) => {
      let cx = 0, cy = 0, cz = 0
      for (const i of list) {
        cx += o.pb[i * 3]
        cy += o.pb[i * 3 + 1]
        cz += o.pb[i * 3 + 2]
        groupOf[i] = g
      }
      cx /= list.length
      cy /= list.length
      cz /= list.length
      let best = list[0]
      let bd = Infinity
      for (const i of list) {
        const d = (o.pb[i * 3] - cx) ** 2 + (o.pb[i * 3 + 1] - cy) ** 2 + (o.pb[i * 3 + 2] - cz) ** 2
        if (d < bd) {
          bd = d
          best = i
        }
      }
      reps.push(best)
    })
    o.groups = groups
    o.groupOf = groupOf
    o.reps = reps
    originLines.groupList = groups
    originLines.reps = reps
    originLines.groups = groups.length
  }

  // grupos que se ven: todos, o solo los de las piezas pulsadas (y los que encajan en una pieza pulsada)
  function visibleGroups() {
    const o = objs
    if (getState().guideLines !== 'selected') return o.reps.map((_, g) => g)
    const sel = originLines.selected
    const out = []
    o.groups.forEach((list, g) => {
      for (const i of list) {
        const pc = originLines.pieces[i]
        if (sel.has(pc) || (pc.host && sel.has(pc.host))) {
          out.push(g)
          return
        }
      }
    })
    return out
  }

  // clic en una pieza (PC o gafas): se anade o se quita de la seleccion de lineas
  function onPick() {
    const p = machine.selectedPart
    const pc = p && originLines.byPart.get(p)
    if (!pc) return
    const sel = originLines.selected
    if (sel.has(pc)) sel.delete(pc)
    else sel.add(pc)
    if (getState().guideLines !== 'selected') return
    const o = objs
    const has = sel.has(pc) && o.groups && o.groups.some((list) => list.some((i) => i === pc.i || originLines.pieces[i].host === pc))
    if (sel.has(pc) && !has) toast('Esta pieza está en su sitio: no tiene línea guía', 2200)
  }

  useFrame((_, dt) => {
    const o = objs
    const ins = interaction.inspecting
    const active = machine.ready && (machine.exploded || interaction.removed.size > 0 || !!ins)
    if (!originLines.ready) {
      // se prepara con todo ensamblado, al terminar la carga progresiva
      if (!machine.ready || machine.revealStage < 4 || active) {
        o.lines.visible = o.dots.visible = false
        return
      }
      if (o.preset === undefined) return // esperando data/encajes.json
      originLines.pieces = buildPieces()
      originLines.byPart = new Map(originLines.pieces.map((pc) => [pc.part, pc]))
      originLines.ready = true
      allocate(Math.max(1, originLines.pieces.length))
      if (!applyPreset(originLines.pieces, o.preset)) o.job = contactJob(originLines.pieces)
      o.pickSeq = machine.pickSeq || 0
    }
    if ((machine.pickSeq || 0) !== o.pickSeq) {
      o.pickSeq = machine.pickSeq || 0
      if (active) onPick()
    }
    // anfitrionas y puntos de encaje: unos milisegundos por frame hasta terminar
    if (o.job) {
      const t0 = performance.now()
      const budget = originLines.budget || (xr.standalone ? 2.5 : 6)
      let done = false
      while (performance.now() - t0 < budget) {
        if (o.job.next().done) {
          done = true
          break
        }
      }
      if (done) {
        o.job = null
        o.tGroup = Infinity // reagrupar con los nuevos puntos de encaje
      }
    }
    const show = active && !!(machine.root && machine.root.parent && machine.root.parent.visible)
    if (!show) {
      o.lines.visible = o.dots.visible = false
      originLines.count = 0
      o.wasActive = false
      if (!active) originLines.selected.clear() // maquina armada: la seleccion de lineas empieza de cero
      return
    }
    // copia de inspeccion: transformacion de la pose original a la pose actual de la copia
    let insPart = null
    if (ins && ins.clone) {
      const h = ins.clone.userData.home
      insPart = ins.part
      _h.compose(h.p, h.q, h.s).invert().premultiply(ins.clone.matrixWorld)
    }
    endpoints(insPart)
    o.tGroup += dt
    if (!o.wasActive || o.tGroup >= REGROUP_S) {
      o.tGroup = 0
      regroup(insPart)
    }
    o.wasActive = true
    const seg = o.geometry.attributes.instanceStart.data.array
    const dist = o.dist.array
    const dot = o.dotPos.array
    let n = 0
    const shown = visibleGroups()
    originLines.shownGroups = shown
    for (const g of shown) {
      const i = o.reps[g]
      const d = o.gap[i]
      if (d < MIN_GAP) continue
      const i6 = n * 6
      for (let c = 0; c < 3; c++) {
        seg[i6 + c] = o.pa[i * 3 + c]
        seg[i6 + 3 + c] = o.pb[i * 3 + c]
        dot[n * 3 + c] = o.pa[i * 3 + c]
      }
      dist[n * 2] = 0 // los trazos arrancan en el punto de encaje
      dist[n * 2 + 1] = d
      n++
    }
    originLines.count = n
    o.lines.visible = o.dots.visible = n > 0
    if (!n) return
    o.geometry.instanceCount = n
    o.geometry.attributes.instanceStart.data.needsUpdate = true
    o.dist.needsUpdate = true
    o.dotPos.needsUpdate = true
    o.dotGeo.setDrawRange(0, n)
    // grosor en pixeles: resolucion de la ventana o del ojo en el visor
    const xrCam = gl.xr.isPresenting ? gl.xr.getCamera() : null
    const vp = xrCam && xrCam.cameras && xrCam.cameras[0] && xrCam.cameras[0].viewport
    if (vp && vp.z > 0) _res.set(vp.z, vp.w)
    else gl.getDrawingBufferSize(_res)
    if (!o.material.resolution.equals(_res)) o.material.resolution.copy(_res)
  })
  return null
}
