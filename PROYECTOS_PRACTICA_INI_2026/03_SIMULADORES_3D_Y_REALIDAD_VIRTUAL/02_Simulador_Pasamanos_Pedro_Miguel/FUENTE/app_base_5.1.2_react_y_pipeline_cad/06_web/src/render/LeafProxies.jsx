// LeafProxies.jsx - NIVEL DE DETALLE POR HOJA DE COMPUERTA (rendimiento en Meta Quest 3).
// Hay cuatro hojas en escena: la original (modelo CAD con su mecanismo), su simetrica (TwinLeaf) y el par de la
// camara paralela (SecondChamberGate). Cada una se dibuja segun su distancia a la camara:
//  - cerca: mallas combinadas a detalle completo (por cuerpo cinematico y clase de material), con LOD por pieza
//    y piezas pequenas segun su tamano en pantalla;
//  - lejos: una version simplificada de toda la hoja (simplificacion por celdas de meshoptimizer, sin piezas
//    pequenas) en UNA malla por clase (pintura / metal) con "skinning" rigido: cada vertice sigue a su cuerpo
//    cinematico, asi el mecanismo se sigue moviendo. 2 llamadas de dibujo por hoja en lugar de ~150.
// La hoja original solo se sustituye (por las mallas combinadas o por la version lejana) cuando no hay
// interaccion: seleccion, resaltado, desarme, inspeccion, corte, aislar o rayos X vuelven a las piezas reales.
// Las piezas reales siguen existiendo para rayos y colision (capa oculta, como el static batching).
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { MeshoptSimplifier } from '../vendor/meshopt_simplifier.js'
import SimplifyWorker from './proxySimplify.worker.js?worker&inline'
import { twin } from '../components/TwinLeaf'
import { secondGate } from '../components/SecondChamberGate'
import { machine } from '../components/Machine'
import { lock, parallelTransform } from '../components/Lock'
import { levelSet } from './LOD'
import { setMergedMode } from './Batching'
import { zones } from '../systems/Zones'
import { getState, useStore } from '../sim/store'
import { xr } from '../xr/state'

// distancia (m, a la esfera envolvente de la hoja) a partir de la cual se usa la version lejana, por calidad
const FAR = { BAJA: 14, MEDIA: 20, ALTA: 26, ULTRA: 40 }
const FAR2 = 55 // version lejana mas simple
const HYST = 4

export const leafLOD = {
  ready: false,
  enabled: true,
  clean: false, // estado sin interaccion (lo calcula QualityManager)
  mode: { original: 'machine', twin: 'full', parA: 'full', parB: 'full' },
  leaves: [],
  stats: null,
}

// simplificacion en un hilo aparte (si el navegador no lo permite, en el hilo principal)
const LEVELS = [
  [0.25, 0.006], // intermedio
  [0.08, 0.016], // lejano
]
let worker = null
let seq = 0
const pending = new Map()
function simplify(index, pos) {
  if (worker === null) {
    try {
      worker = new SimplifyWorker()
      worker.onmessage = (e) => {
        const p = pending.get(e.data.id)
        pending.delete(e.data.id)
        if (p) e.data.error ? p.reject(new Error(e.data.error)) : p.resolve(e.data.out)
      }
      worker.onerror = () => {
        for (const p of pending.values()) p.reject(new Error('worker'))
        pending.clear()
      }
    } catch (e) {
      worker = false
    }
  }
  const local = async () => {
    await MeshoptSimplifier.ready
    return LEVELS.map(([ratio, err]) => MeshoptSimplifier.simplifySloppy(index, pos, 3, null, Math.max(36, Math.floor((index.length * ratio) / 3) * 3), err)[0])
  }
  if (!worker) return local()
  return new Promise((resolve, reject) => {
    const id = ++seq
    pending.set(id, { resolve, reject })
    worker.postMessage({ id, index, pos, levels: LEVELS })
  }).catch(() => {
    worker = false
    return local()
  })
}
function closeWorker() {
  if (worker) worker.terminate()
  worker = null
}

const METAL = new Set(['acero_galvanizado', 'acero_inoxidable', 'aluminio', 'tornilleria', 'cromo', 'acero'])
const yieldFrame = () => new Promise((r) => setTimeout(r, 0))

// geometria lejana de una clase: union de los lotes grandes de cada cuerpo, simplificada por cuerpo
async function buildClassGeometry(nodes, wantMetal) {
  const outPos = []
  const outNor = []
  const outCol = []
  const outBone = []
  const idxA = []
  const idxB = []
  let base = 0
  let srcTris = 0
  const v = new THREE.Vector3()
  for (let ni = 0; ni < nodes.length; ni++) {
    const chunks = nodes[ni].children.filter((m) => m.isMesh && !m.userData.small && METAL.has(m.userData.pbrClass) === wantMetal)
    if (!chunks.length) continue
    // malla del cuerpo en su espacio (posiciones decuantizadas), con el nivel intermedio de cada lote como entrada
    let nv = 0
    let ni3 = 0
    const src = chunks.map((m) => {
      const set = levelSet(m.geometry)
      const g = set ? set.levels[0] : m.geometry
      const idx = set ? set.levels[Math.min(2, set.levels.length - 1)].index : g.index
      nv += g.attributes.position.count
      ni3 += idx.count
      return { m, g, idx }
    })
    const pos = new Float32Array(nv * 3)
    const nor = new Int8Array(nv * 3)
    const col = new Uint8Array(nv * 4)
    const index = new Uint32Array(ni3)
    let vo = 0
    let io = 0
    let tw = performance.now()
    for (const s of src) {
      // pausas breves para no detener el dibujo mientras se arma la malla del cuerpo
      if (performance.now() - tw > 12) {
        await yieldFrame()
        tw = performance.now()
      }
      const P = s.g.attributes.position
      const N = s.g.attributes.normal
      const C = s.g.attributes.color
      const e = s.m.matrix.elements
      for (let i = 0; i < P.count; i++) {
        v.fromBufferAttribute(P, i)
        const k = (vo + i) * 3
        pos[k] = e[0] * v.x + e[4] * v.y + e[8] * v.z + e[12]
        pos[k + 1] = e[1] * v.x + e[5] * v.y + e[9] * v.z + e[13]
        pos[k + 2] = e[2] * v.x + e[6] * v.y + e[10] * v.z + e[14]
        nor[k] = N.array[i * 3]
        nor[k + 1] = N.array[i * 3 + 1]
        nor[k + 2] = N.array[i * 3 + 2]
        if (C) for (let c = 0; c < 4; c++) col[(vo + i) * 4 + c] = C.array[i * 4 + c]
        else col.fill(160, (vo + i) * 4, (vo + i) * 4 + 4)
      }
      const I = s.idx.array
      for (let t = 0; t < s.idx.count; t++) index[io++] = vo + I[t]
      vo += P.count
    }
    srcTris += index.length / 3
    // dos niveles: intermedio (~25 %) y lejano (~8 %); error relativo al tamano del cuerpo
    const [a, b] = await simplify(index, pos)
    // vertices usados por cualquiera de los dos niveles (compactos)
    await yieldFrame()
    const remap = new Int32Array(nv).fill(-1)
    let used = 0
    for (const arr of [a, b]) for (let i = 0; i < arr.length; i++) if (remap[arr[i]] < 0) remap[arr[i]] = used++
    for (let i = 0; i < nv; i++) {
      const r = remap[i]
      if (r < 0) continue
      const o = base + r
      outPos[o * 3] = pos[i * 3]
      outPos[o * 3 + 1] = pos[i * 3 + 1]
      outPos[o * 3 + 2] = pos[i * 3 + 2]
      outNor[o * 3] = nor[i * 3]
      outNor[o * 3 + 1] = nor[i * 3 + 1]
      outNor[o * 3 + 2] = nor[i * 3 + 2]
      for (let c = 0; c < 4; c++) outCol[o * 4 + c] = col[i * 4 + c]
      outBone[o] = ni
    }
    for (let i = 0; i < a.length; i++) idxA.push(base + remap[a[i]])
    for (let i = 0; i < b.length; i++) idxB.push(base + remap[b[i]])
    base += used
    await yieldFrame()
  }
  if (!base) return null
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(outPos), 3))
  geo.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(outNor), 3, true))
  geo.setAttribute('color', new THREE.BufferAttribute(Uint8Array.from(outCol), 4, true))
  const si = new Uint8Array(base * 4)
  const sw = new Uint8Array(base * 4)
  for (let i = 0; i < base; i++) {
    si[i * 4] = outBone[i]
    sw[i * 4] = 255
  }
  geo.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4))
  geo.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true))
  const Big = base > 65535 ? Uint32Array : Uint16Array
  const gA = geo
  gA.setIndex(new THREE.BufferAttribute(Big.from(idxA), 1))
  const gB = new THREE.BufferGeometry()
  for (const [k, at] of Object.entries(geo.attributes)) gB.setAttribute(k, at)
  gB.setIndex(new THREE.BufferAttribute(Big.from(idxB), 1))
  return { levels: [gA, gB], tris: [idxA.length / 3, idxB.length / 3], srcTris, verts: base }
}

// esfera envolvente (mundo) de la segunda hoja en su pose actual
function twinSphere() {
  const box = new THREE.Box3()
  const b = new THREE.Box3()
  twin.root.updateMatrixWorld(true)
  for (const m of twin.meshes) {
    if (m.userData.small) continue
    if (!m.geometry.boundingBox) m.geometry.computeBoundingBox()
    box.union(b.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld))
  }
  return box.getBoundingSphere(new THREE.Sphere())
}

function makeInstance(key, wrapper, classes, mats, sphereWorld) {
  const bones = twin.root.children.map(() => {
    const bone = new THREE.Bone()
    bone.matrixAutoUpdate = false
    bone.matrixWorldAutoUpdate = false
    return bone
  })
  const skeleton = new THREE.Skeleton(bones, bones.map(() => new THREE.Matrix4()))
  const mirrored = wrapper.determinant() * twin.root.children[0].matrix.determinant() < 0
  const group = new THREE.Group()
  group.name = 'HOJA_LEJANA_' + key
  group.visible = false
  const meshes = []
  for (const [cls, g] of Object.entries(classes)) {
    if (!g) continue
    const mesh = new THREE.SkinnedMesh(g.levels[0], mats[cls])
    mesh.name = 'HOJA_LEJANA_' + key + '_' + cls
    // con escala negativa la malla invierte el sentido de las caras igual que su esqueleto reflejado
    mesh.matrixAutoUpdate = false
    if (mirrored) mesh.matrix.makeScale(-1, 1, 1)
    mesh.bind(skeleton, new THREE.Matrix4())
    mesh.bindMode = 'attached'
    mesh.castShadow = true
    mesh.receiveShadow = true
    mesh.userData = { noCollide: true, leafProxy: key }
    mesh.raycast = () => {}
    const s = sphereWorld.clone()
    s.radius += 3
    if (mirrored) s.center.x = -s.center.x
    mesh.boundingSphere = s
    mesh.boundingBox = s.getBoundingBox(new THREE.Box3())
    meshes.push({ mesh, levels: g.levels })
    group.add(mesh)
  }
  return { key, wrapper, group, meshes, bones, skeleton, sphere: sphereWorld, level: 0 }
}

export async function buildLeafProxies(scene) {
  if (leafLOD.ready || leafLOD.building || !twin.ready || !lock.ready) return
  leafLOD.building = true
  const t0 = performance.now()
  const nodes = twin.root.children
  const paint = await buildClassGeometry(nodes, false)
  const metal = await buildClassGeometry(nodes, true)
  const usedWorker = !!worker
  closeWorker()
  const mats = {
    paint: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.05, name: 'HOJA_LEJANA_pintura' }),
    metal: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.36, metalness: 0.85, name: 'HOJA_LEJANA_metal' }),
  }
  // esfera de la segunda hoja -> esfera de cada hoja segun su transformacion respecto a ella
  const s0 = twinSphere()
  const R = lock.R
  const T = parallelTransform()
  const defs = [
    ['original', R],
    ['twin', new THREE.Matrix4()],
    ['parA', new THREE.Matrix4().multiplyMatrices(T, R)],
    ['parB', T],
  ]
  leafLOD.leaves = defs.map(([key, W]) => {
    const sw = s0.clone().applyMatrix4(W)
    const inst = makeInstance(key, W, { paint, metal }, mats, sw)
    scene.add(inst.group)
    return inst
  })
  leafLOD.stats = {
    ms: Math.round(performance.now() - t0),
    srcTris: (paint ? paint.srcTris : 0) + (metal ? metal.srcTris : 0),
    trisNear: (paint ? paint.tris[0] : 0) + (metal ? metal.tris[0] : 0),
    trisFar: (paint ? paint.tris[1] : 0) + (metal ? metal.tris[1] : 0),
    verts: (paint ? paint.verts : 0) + (metal ? metal.verts : 0),
    radius: +s0.radius.toFixed(2),
    worker: usedWorker,
  }
  leafLOD.ready = true
  leafLOD.building = false
  if (window.__sim) window.__sim.leafLOD = leafLOD
}

const _cam = new THREE.Vector3()
const _m = new THREE.Matrix4()

export default function LeafProxies() {
  const { scene, camera, gl } = useThree()
  const twinReady = useStore((s) => s.twinReady)
  const t = useRef(0)
  useEffect(() => {
    if (!twinReady) return
    // con todo construido se compilan de antemano los sombreadores de toda la escena (tambien de lo que aun no se
    // ve: salas, camara paralela, versiones lejanas) para que no haya tirones al recorrer en el visor
    buildLeafProxies(scene).then(() => {
      if (gl.compileAsync) gl.compileAsync(scene, camera).catch(() => {})
    })
    return () => {
      for (const l of leafLOD.leaves) scene.remove(l.group)
      leafLOD.leaves = []
      leafLOD.ready = false
    }
  }, [twinReady, scene])

  useFrame((_, dt) => {
    if (!leafLOD.ready) return
    const s = getState()
    const M = leafLOD.mode
    t.current += dt
    if (t.current >= 0.25) {
      t.current = 0
      camera.getWorldPosition(_cam)
      const far = FAR[s.quality] ?? FAR.MEDIA
      for (const l of leafLOD.leaves) {
        const d = Math.max(0, _cam.distanceTo(l.sphere.center) - l.sphere.radius)
        const cur = M[l.key]
        const wasFar = cur === 'proxy'
        const isFar = leafLOD.enabled && (wasFar ? d > far - HYST : d > far)
        l.level = d > FAR2 ? 1 : 0
        if (l.key === 'original') {
          // la hoja original se sustituye solo sin interaccion y fuera de Mixed Reality
          const canMerge = leafLOD.enabled && leafLOD.clean && !xr.mr && !!secondGate.original
          M.original = !canMerge ? 'machine' : isFar ? 'proxy' : 'clone'
        } else M[l.key] = isFar ? 'proxy' : 'full'
      }
      setMergedMode(M.original !== 'machine', machine.meshes || [])
    }
    // visibilidad y pose de cada version lejana
    const passthrough = s.envMode === 'passthrough'
    const machineOn = !!(machine.root && machine.root.visible)
    const twinOn = machineOn && s.showTwin !== false && !s.isolate && !s.clip.enabled && !(xr.presenting && xr.mr && !(xr.mrScale > 1.5))
    for (const l of leafLOD.leaves) {
      const want = M[l.key] === 'proxy'
      const base = zones.showLeaves && !passthrough && (l.key === 'original' ? machineOn : twinOn && (l.key === 'twin' || secondGate.ready))
      const on = want && base
      l.group.visible = on
      if (!on) continue
      for (const pm of l.meshes) {
        const g = pm.levels[Math.min(l.level, pm.levels.length - 1)]
        if (pm.mesh.geometry !== g) pm.mesh.geometry = g
      }
      const nodes = twin.root.children
      for (let i = 0; i < nodes.length; i++) {
        // pose del cuerpo: transformacion de la hoja x nodo de la segunda hoja (que sigue al mecanismo)
        _m.multiplyMatrices(l.wrapper, nodes[i].matrix)
        l.bones[i].matrixWorld.copy(_m)
      }
    }
  })
  return null
}
