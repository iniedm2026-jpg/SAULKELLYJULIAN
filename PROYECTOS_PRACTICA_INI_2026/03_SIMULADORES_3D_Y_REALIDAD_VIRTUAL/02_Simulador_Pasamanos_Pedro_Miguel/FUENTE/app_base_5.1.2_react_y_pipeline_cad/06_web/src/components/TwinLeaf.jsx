// TwinLeaf.jsx - SEGUNDA HOJA DE LA COMPUERTA MITER (FINAL2).
// Es la imagen especular COMPLETA de la hoja original (todas las piezas y la tornilleria, mismas dimensiones)
// respecto al plano de encuentro miter medido en el CAD (components/Lock.js). Su pasamanos se mueve con el mismo
// mecanismo (misma posicion del cilindro), como una compuerta de dos hojas iguales.
//  - Rendimiento (PC y Meta Quest): las piezas se agrupan por cuerpo cinematico y CLASE de material en mallas
//    combinadas (pocas llamadas de dibujo); el color de cada pieza viaja en los vertices; la posicion se cuantiza a
//    16 bits (0,3 mm sobre 20 m), como el GLB original. Las mismas mallas dibujan la hoja original (sin
//    interaccion), las dos hojas de la camara paralela y, simplificadas, las hojas lejanas (render/LeafProxies).
//  - La simetria se incorpora a los vertices (orden de triangulos invertido): todas las matrices quedan propias
//    (sin escala negativa), asi la luz, la colision del personaje (BVH) y el microdetalle funcionan igual.
//  - Las piezas pequenas usan el mismo LOD por tamano en pantalla que la hoja original (reaparecen al acercarse).
//  - Inspeccion, desarme y agarre actuan sobre la hoja original; esta hoja acompana su movimiento.
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh'
import { machine, LOD_PX } from './Machine'
import { world } from './World'
import { lock } from './Lock'
import { getState, setState, useStore } from '../sim/store'
import { xr } from '../xr/state'
import { zones } from '../systems/Zones'
import { levelSet, registerLevels, updateMeshLOD, pixelsPerMeter, LOD_ERR_PX, lodThreshold, lod } from '../render/LOD'
import { classMaterial } from '../render/MaterialManager'
import { leafLOD } from '../render/LeafProxies'

const MAX_TRIS = 60000 // por malla combinada (BVH y recorte por vista eficientes)

export const twin = { ready: false, building: false, root: null, pairs: [], meshes: [], small: [], stats: null }

const yieldFrame = () => new Promise((r) => setTimeout(r, 0))

function kinNodeOf(m) {
  let o = m.parent
  while (o && o !== machine.root) {
    if (o.name && o.name.startsWith('KIN_')) return o
    o = o.parent
  }
  return machine.root
}

// combina las mallas de un lote en una geometria cuantizada; G[i] = matriz (malla -> nodo de la segunda hoja)
function mergeChunk(items) {
  // geometria base de cada pieza (aunque en este momento se este dibujando un nivel simplificado)
  const srcs = items.map((it) => {
    const set = levelSet(it.m.geometry)
    const g = set ? set.levels[0] : it.m.geometry
    const sc = new THREE.Vector3()
    it.m.getWorldScale(sc)
    const ws = Math.max(Math.abs(sc.x), Math.abs(sc.y), Math.abs(sc.z))
    return { it, g, set, ws }
  })
  const nLevels = Math.max(1, ...srcs.map((x) => (x.set ? x.set.levels.length : 1)))
  let nv = 0
  for (const x of srcs) nv += x.g.attributes.position.count
  const idxOf = (x, L) => {
    if (!x.set) return x.g.index
    return x.set.levels[Math.min(L, x.set.levels.length - 1)].index
  }
  const counts = []
  for (let L = 0; L < nLevels; L++) counts.push(srcs.reduce((n, x) => n + (idxOf(x, L) ? idxOf(x, L).count : x.g.attributes.position.count), 0))
  const pos = new Float32Array(nv * 3)
  const nor = new Int8Array(nv * 3)
  const col = new Uint8Array(nv * 4)
  const idxs = counts.map((c) => (nv > 65535 ? new Uint32Array(c) : new Uint16Array(c)))
  const io = counts.map(() => 0)
  const errAbs = counts.map(() => 0)
  const nm = new THREE.Matrix3()
  const v = new THREE.Vector3()
  const n = new THREE.Vector3()
  let vo = 0
  for (const x of srcs) {
    const g = x.g
    const P = g.attributes.position
    const N = g.attributes.normal
    const e = x.it.G.elements
    nm.getNormalMatrix(x.it.G)
    // color de la pieza (espacio lineal de trabajo) en los vertices
    const cr = Math.round(THREE.MathUtils.clamp(x.it.c.r, 0, 1) * 255)
    const cg = Math.round(THREE.MathUtils.clamp(x.it.c.g, 0, 1) * 255)
    const cb = Math.round(THREE.MathUtils.clamp(x.it.c.b, 0, 1) * 255)
    for (let i = 0; i < P.count; i++) {
      const k4 = (vo + i) * 4
      col[k4] = cr
      col[k4 + 1] = cg
      col[k4 + 2] = cb
      col[k4 + 3] = 255
    }
    for (let i = 0; i < P.count; i++) {
      v.set(P.getX(i), P.getY(i), P.getZ(i))
      const k = (vo + i) * 3
      pos[k] = e[0] * v.x + e[4] * v.y + e[8] * v.z + e[12]
      pos[k + 1] = e[1] * v.x + e[5] * v.y + e[9] * v.z + e[13]
      pos[k + 2] = e[2] * v.x + e[6] * v.y + e[10] * v.z + e[14]
      if (N) {
        n.set(N.getX(i), N.getY(i), N.getZ(i)).applyMatrix3(nm).normalize()
        nor[k] = Math.round(n.x * 127)
        nor[k + 1] = Math.round(n.y * 127)
        nor[k + 2] = Math.round(n.z * 127)
      }
    }
    // la simetria invierte la orientacion: se invierte el orden de cada triangulo (en todos los niveles)
    for (let L = 0; L < nLevels; L++) {
      const I = idxOf(x, L)
      const cnt = I ? I.count : P.count
      const out = idxs[L]
      for (let t = 0; t < cnt; t += 3) {
        const a = I ? I.getX(t) : t
        const b = I ? I.getX(t + 1) : t + 1
        const c = I ? I.getX(t + 2) : t + 2
        out[io[L]++] = vo + a
        out[io[L]++] = vo + c
        out[io[L]++] = vo + b
      }
      if (x.set) errAbs[L] = Math.max(errAbs[L], x.set.errs[Math.min(L, x.set.levels.length - 1)] * x.set.diag * x.ws)
    }
    vo += P.count
  }
  // cuantizacion a 16 bits con escala uniforme (la escala va en la matriz de la malla, como en el GLB)
  const box = new THREE.Box3()
  for (let i = 0; i < nv; i++) box.expandByPoint(v.set(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]))
  const c = box.getCenter(new THREE.Vector3())
  const sz = box.getSize(new THREE.Vector3())
  const h = Math.max(sz.x, sz.y, sz.z, 1e-6) / 2
  const q = new Int16Array(nv * 3)
  for (let i = 0; i < nv; i++) {
    q[i * 3] = Math.round(((pos[i * 3] - c.x) / h) * 32767)
    q[i * 3 + 1] = Math.round(((pos[i * 3 + 1] - c.y) / h) * 32767)
    q[i * 3 + 2] = Math.round(((pos[i * 3 + 2] - c.z) / h) * 32767)
  }
  const posAttr = new THREE.BufferAttribute(q, 3, true)
  const norAttr = new THREE.BufferAttribute(nor, 3, true)
  const colAttr = new THREE.BufferAttribute(col, 4, true)
  const levels = idxs.map((arr) => {
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', posAttr)
    g.setAttribute('normal', norAttr)
    g.setAttribute('color', colAttr)
    g.setIndex(new THREE.BufferAttribute(arr, 1))
    return g
  })
  const geo = levels[0]
  geo.computeBoundingBox()
  geo.computeBoundingSphere()
  for (const g of levels.slice(1)) {
    g.boundingBox = geo.boundingBox.clone()
    g.boundingSphere = geo.boundingSphere.clone()
  }
  const D = new THREE.Matrix4().compose(c, new THREE.Quaternion(), new THREE.Vector3(h, h, h))
  return { geo, levels, errAbs, h, D, tris: counts[0] / 3 }
}

export async function buildTwin(scene) {
  if (twin.ready || twin.building || !machine.ready || !lock.ready) return
  twin.building = true
  const t0 = performance.now()
  const S = new THREE.Matrix4().makeScale(-1, 1, 1)
  const root = new THREE.Group()
  root.name = 'SEGUNDA_HOJA_MITER'
  root.userData.noCollide = false
  root.visible = false
  // 1) instantanea sincrona de las matrices (la hoja original en su estado ensamblado)
  machine.root.updateWorldMatrix(true, true)
  const nodes = new Map()
  const groups = new Map()
  for (const m of machine.meshes) {
    if (!m.geometry || !m.geometry.attributes.position) continue
    const N = kinNodeOf(m)
    let entry = nodes.get(N)
    if (!entry) {
      const node = new THREE.Group()
      node.name = 'TWIN_' + (N === machine.root ? 'FIXED' : N.name.slice(4))
      node.matrixAutoUpdate = false
      root.add(node)
      entry = { src: N, node, inv: new THREE.Matrix4().copy(N.matrixWorld).invert() }
      nodes.set(N, entry)
    }
    const G = new THREE.Matrix4().multiplyMatrices(S, entry.inv).multiply(m.matrixWorld)
    const small = !!m.userData.small
    const src = m.userData.origMaterial || m.material
    const cls = m.userData.pbrClass || 'acero'
    const key = node2key(entry.node) + '|' + (small ? 's' : 'b') + '|' + cls
    let g = groups.get(key)
    if (!g) groups.set(key, (g = { entry, mat: classMaterial(cls), cls, small, items: [] }))
    const wc = new THREE.Vector3().setFromMatrixPosition(m.matrixWorld)
    g.items.push({ m, G, z: wc.z, r: m.userData.radius || 0, c: src.color || new THREE.Color('#888888') })
  }
  twin.pairs = [...nodes.values()]
  syncPose()
  // 2) mallas combinadas, construidas por partes para no congelar la carga (importante en el visor)
  let tris = 0
  let n = 0
  const total = [...groups.values()].reduce((s, g) => s + g.items.length, 0)
  let done = 0
  for (const g of groups.values()) {
    g.items.sort((a, b) => a.z - b.z) // lotes compactos en el espacio (recorte por vista y colision)
    let chunk = []
    let ct = 0
    const flush = async () => {
      if (!chunk.length) return
      const r = mergeChunk(chunk)
      const mesh = new THREE.Mesh(r.geo, g.mat)
      mesh.matrixAutoUpdate = false
      mesh.matrix.copy(r.D)
      mesh.name = 'TWIN_' + (g.small ? 'p_' : '') + (g.mat.name || 'mat')
      mesh.castShadow = !g.small
      mesh.receiveShadow = !g.small
      mesh.userData.twin = true
      mesh.userData.small = g.small
      mesh.userData.pbrClass = g.cls
      mesh.userData.rMax = Math.max(...chunk.map((it) => it.r))
      // niveles de detalle del lote: el error absoluto se expresa en la escala de la malla (1 / h)
      if (r.levels.length > 1) registerLevels(r.geo, r.levels, r.errAbs, 1 / r.h)
      r.geo.boundsTree = new MeshBVH(r.geo) // colision del personaje y apoyo (sim/physics.js)
      mesh.raycast = acceleratedRaycast // los rayos usan el BVH (sin esto, three recorre todos los triangulos)
      g.entry.node.add(mesh)
      twin.meshes.push(mesh)
      if (g.small) twin.small.push(mesh)
      tris += r.tris
      n++
      done += chunk.length
      chunk = []
      ct = 0
      setState({ twinProgress: done / total })
      await yieldFrame()
    }
    for (const it of g.items) {
      const gt = it.m.geometry.index ? it.m.geometry.index.count / 3 : it.m.geometry.attributes.position.count / 3
      if (ct + gt > MAX_TRIS && chunk.length) await flush()
      chunk.push(it)
      ct += gt
    }
    await flush()
  }
  scene.add(root)
  twin.root = root
  twin.stats = { sourceMeshes: total, mergedMeshes: n, triangles: Math.round(tris), ms: Math.round(performance.now() - t0) }
  twin.ready = true
  twin.building = false
  // colision y teletransporte sobre la segunda hoja
  if (world.colliders) for (const m of twin.meshes) world.colliders.push(m)
  syncPose()
  setState({ twinReady: true, twinProgress: 1 })
}

function node2key(node) {
  return node.name
}

const _m = new THREE.Matrix4()
const _S = new THREE.Matrix4().makeScale(-1, 1, 1)
// la segunda hoja sigue la pose del mecanismo: Nb = R * N * S (propia)
export function syncPose() {
  for (const p of twin.pairs) {
    p.src.updateWorldMatrix(true, false)
    _m.multiplyMatrices(lock.R, p.src.matrixWorld).multiply(_S)
    if (!p.node.matrix.equals(_m)) {
      p.node.matrix.copy(_m)
      p.node.matrixWorldNeedsUpdate = true
    }
  }
}

export default function TwinLeaf() {
  const { scene, camera, gl } = useThree()
  const worldReady = useStore((s) => s.worldReady)
  const tLod = useRef(0)
  useEffect(() => {
    if (!worldReady) return
    let alive = true
    const tryBuild = async () => {
      if (!alive) return
      // instantanea de la hoja original ensamblada (sin desarme ni piezas retiradas)
      const s = getState()
      if (machine.ready && machine.revealStage >= 4 && lock.ready && lod.done && s.explodeLevel === 0 && !machine.exploded && !s.removedCount && !s.inspectingName) await buildTwin(scene)
      else setTimeout(tryBuild, 300)
    }
    tryBuild()
    return () => {
      alive = false
    }
  }, [worldReady, scene])

  useFrame((_, dt) => {
    if (!twin.ready) return
    const s = getState()
    // visible con la maquina; oculta en modos de enfoque (aislar / corte) y en Mixed Reality a escala real 1:1
    const mrFull = xr.presenting && xr.mr && !(xr.mrScale > 1.5)
    // la pose de los cuerpos la usan tambien las copias (camara paralela, hoja original combinada, versiones lejanas)
    syncPose()
    twin.root.visible = zones.showLeaves && leafLOD.mode.twin !== 'proxy' && !!(machine.root && machine.root.visible) && !s.isolate && !s.clip.enabled && !mrFull && s.showTwin !== false
    if (!twin.root.visible) return
    tLod.current += dt
    if (tLod.current < 0.3) return
    tLod.current = 0
    const px = LOD_PX[s.quality] ?? 0
    const cp = camera.getWorldPosition(new THREE.Vector3())
    const k = gl.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad((camera.fov || 55) / 2)))
    const sp = new THREE.Sphere()
    for (const m of twin.small) {
      if (!px) {
        m.visible = true
        continue
      }
      sp.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld)
      const d = Math.max(0.05, sp.center.distanceTo(cp) - sp.radius)
      m.visible = (2 * m.userData.rMax * k) / d >= px
    }
    // nivel de detalle de cada lote (error proyectado en pantalla)
    const thr = lodThreshold(s.quality, xr.standalone)
    const kk = pixelsPerMeter(camera, gl)
    let reduced = 0
    for (const m of twin.meshes) if (m.visible && updateMeshLOD(m, cp, kk, thr) > 0) reduced++
    twin.lodReduced = reduced
  })
  return null
}
