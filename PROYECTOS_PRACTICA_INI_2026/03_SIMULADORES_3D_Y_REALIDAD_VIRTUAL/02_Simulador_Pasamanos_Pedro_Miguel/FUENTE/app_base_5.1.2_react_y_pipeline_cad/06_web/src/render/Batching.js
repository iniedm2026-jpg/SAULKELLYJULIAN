// Batching.js - PerformanceManager: STATIC BATCHING de la estructura fija (NuevoPrompt OPTIMIZACION QUEST 3).
// NO elimina piezas: las mallas originales siguen existiendo (seleccion, colision, fichas, desarme) y solo se
// dejan de DIBUJAR individualmente; en su lugar se dibujan BatchedMesh (una llamada por material) con las
// mismas geometrias y matrices. En cuanto el usuario selecciona, resalta, desarma, inspecciona, corta,
// aisla u oculta algo, se vuelve al dibujo individual (exactamente el mismo resultado visual).
// Las piezas moviles (cuerpos cinematicos) no se agrupan: su posicion cambia cada frame.
import * as THREE from 'three'
import { levelSet } from './LOD'

export const HIDDEN_LAYER = 30 // capa de las mallas originales mientras el lote las dibuja (los rayos la incluyen)

export const batching = { built: false, active: false, merged: false, enabled: true, batches: [], map: new Map(), stats: { batched: 0, batches: 0 } }

function bodyOf(o) {
  while (o) {
    if (o.userData && o.userData.kinBody) return o.userData.kinBody
    o = o.parent
  }
  return 'FIXED'
}

function signature(g) {
  const attrs = Object.keys(g.attributes)
    .filter((n) => n === 'position' || n === 'normal')
    .sort()
    .map((n) => {
      const a = g.attributes[n]
      return n + ':' + (a.array ? a.array.constructor.name : '?') + ':' + a.itemSize + ':' + (a.normalized ? 1 : 0) + ':' + (a.isInterleavedBufferAttribute ? 'i' : 'p')
    })
  return (g.index ? 'I' + g.index.array.constructor.name : 'N') + '|' + attrs.join('|')
}

// geometria reducida a position + normal (+ index), para que todas las del lote sean compatibles
function lean(g) {
  const out = new THREE.BufferGeometry()
  out.setAttribute('position', g.attributes.position)
  if (g.attributes.normal) out.setAttribute('normal', g.attributes.normal)
  if (g.index) out.setIndex(g.index)
  return out
}

export function buildBatches(meshes, parent) {
  if (batching.built) return batching
  const groups = new Map()
  for (const m of meshes) {
    if (bodyOf(m) !== 'FIXED' || !m.geometry || !m.geometry.attributes.position || !m.geometry.attributes.normal) continue
    // las mallas con niveles de detalle se dibujan sueltas: su geometria cambia con la distancia
    if (levelSet(m.geometry)) continue
    const key = m.userData.origMaterial.uuid + '#' + signature(m.geometry)
    let g = groups.get(key)
    if (!g) groups.set(key, (g = { material: m.userData.origMaterial, meshes: [] }))
    g.meshes.push(m)
  }
  for (const g of groups.values()) {
    if (g.meshes.length < 2) continue // una sola malla: no compensa
    const geos = new Map()
    let verts = 0
    let idx = 0
    for (const m of g.meshes) {
      if (geos.has(m.geometry.uuid)) continue
      geos.set(m.geometry.uuid, null)
      verts += m.geometry.attributes.position.count
      idx += m.geometry.index ? m.geometry.index.count : 0
    }
    const bm = new THREE.BatchedMesh(g.meshes.length, verts, Math.max(idx, 3), g.material)
    bm.name = 'BATCH_' + (g.material.name || 'mat')
    bm.castShadow = true
    bm.receiveShadow = true
    bm.perObjectFrustumCulled = true
    bm.sortObjects = false
    const gid = new Map()
    try {
      for (const m of g.meshes) {
        let id = gid.get(m.geometry.uuid)
        if (id === undefined) {
          id = bm.addGeometry(lean(m.geometry))
          gid.set(m.geometry.uuid, id)
        }
        const inst = bm.addInstance(id)
        m.updateWorldMatrix(true, false)
        bm.setMatrixAt(inst, m.matrixWorld)
        batching.map.set(m, { bm, inst })
      }
    } catch (e) {
      // lote incompatible: esas mallas siguen dibujandose individualmente
      for (const m of g.meshes) batching.map.delete(m)
      continue
    }
    bm.visible = false
    parent.add(bm)
    batching.batches.push(bm)
  }
  batching.built = true
  batching.stats = { batched: batching.map.size, batches: batching.batches.length }
  return batching
}

export function setBatchingActive(on) {
  if (!batching.built || batching.active === on) return
  batching.active = on
  if (batching.merged) return // en modo combinado todo sigue oculto; al salir se restaura segun este estado
  for (const m of batching.map.keys()) {
    if (on) m.layers.set(HIDDEN_LAYER)
    else m.layers.set(0)
  }
  for (const b of batching.batches) b.visible = on
}

// MODO COMBINADO (render/LeafProxies): sin interaccion, la hoja original completa (piezas fijas y moviles) la dibujan
// las mallas combinadas por cuerpo y clase de material, o su version lejana; todas las piezas reales pasan a la
// capa oculta (siguen disponibles para rayos, colision, fichas y desarme) y los lotes se ocultan.
export function setMergedMode(on, meshes) {
  if (batching.merged === on) return
  batching.merged = on
  for (const m of meshes) m.layers.set(on || (batching.active && batching.map.has(m)) ? HIDDEN_LAYER : 0)
  for (const b of batching.batches) b.visible = !on && batching.active
}

// visibilidad por instancia (LOD por tamano en pantalla, grupos ocultos)
export function syncBatchVisibility() {
  if (!batching.active || batching.merged) return
  for (const [m, r] of batching.map) {
    let v = m.visible
    let o = m.parent
    while (v && o) {
      if (!o.visible) v = false
      o = o.parent
    }
    r.bm.setVisibleAt(r.inst, v)
  }
}

// los rayos de seleccion / colision deben ver tambien la capa de las mallas agrupadas
export function rayAllLayers(raycaster) {
  raycaster.layers.enable(HIDDEN_LAYER)
  return raycaster
}
