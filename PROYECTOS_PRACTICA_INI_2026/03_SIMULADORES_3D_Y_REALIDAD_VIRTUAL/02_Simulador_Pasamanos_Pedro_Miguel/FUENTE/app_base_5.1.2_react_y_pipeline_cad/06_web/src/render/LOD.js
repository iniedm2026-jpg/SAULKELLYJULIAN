// LOD.js - niveles de detalle por ERROR EN PANTALLA para las mallas pesadas del modelo (escalera de referencia,
// pasadores de liberacion rapida, marcos, rejillas...). Los niveles se precalculan sin conexion
// (tools/generar_lod.mjs -> models/pasamanos_lod.bin) y reutilizan los vertices originales: cambiar de nivel es
// cambiar el indice de la geometria, sin memoria extra de vertices ni recarga.
// Regla: se usa el nivel mas simple cuyo error geometrico, proyectado en pantalla, queda por debajo del umbral
// de la calidad (BAJA 2,5 px · MEDIA 1,2 px · ALTA 0,6 px · ULTRA siempre el original). De cerca vuelve la
// geometria original completa: lo que se ve de cerca es el CAD exacto.
import * as THREE from 'three'
import { acceleratedRaycast } from 'three-mesh-bvh'

export const LOD_URL = './models/pasamanos_lod.bin'
export const LOD_ERR_PX = { BAJA: 2.5, MEDIA: 1.2, ALTA: 0.6, ULTRA: 0 }
// umbral efectivo: en el visor autonomo (Meta Quest) la pantalla de cada ojo tiene menos pixeles por grado que un
// monitor y se dibuja dos veces; un error de 2 px no se distingue y reduce mucho los triangulos cercanos
export function lodThreshold(quality, standalone) {
  const t = LOD_ERR_PX[quality] ?? 0
  return standalone && t > 0 ? Math.max(2, t) : t
}

export const lod = {
  ready: false,
  done: false, // terminado (con o sin archivo): el resto de sistemas pueden continuar
  sets: new WeakMap(), // geometria base -> { levels: [g0, g1, ...], errs: [0, e1, ...] (relativos), diag }
  baseOf: new WeakMap(), // geometria de un nivel -> geometria base
  stats: { primitives: 0, levels: 0 },
}

function shareAttributes(g, index) {
  const out = new THREE.BufferGeometry()
  for (const [name, attr] of Object.entries(g.attributes)) out.setAttribute(name, attr)
  out.setIndex(new THREE.BufferAttribute(index, 1))
  if (!g.boundingBox) g.computeBoundingBox()
  if (!g.boundingSphere) g.computeBoundingSphere()
  out.boundingBox = g.boundingBox.clone()
  out.boundingSphere = g.boundingSphere.clone()
  return out
}

// registra un conjunto de niveles para una geometria (tambien lo usan las mallas combinadas de las otras hojas)
export function registerLevels(base, levels, errs, diag) {
  lod.sets.set(base, { levels, errs, diag })
  for (const g of levels) if (g !== base) lod.baseOf.set(g, base)
}

export function levelSet(geometry) {
  return lod.sets.get(lod.baseOf.get(geometry) || geometry) || null
}

// carga los niveles y los asocia a las geometrias del GLB (indice de malla y primitiva glTF)
export async function loadLOD(gltf) {
  try {
    const r = await fetch(LOD_URL)
    if (!r.ok) throw new Error('HTTP ' + r.status)
    const buf = await r.arrayBuffer()
    const hlen = new DataView(buf).getUint32(0, true)
    const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hlen)))
    const data = 4 + hlen
    const byKey = new Map()
    for (const [obj, a] of gltf.parser.associations) {
      if (!obj || !obj.isMesh || !a || a.meshes === undefined) continue
      const key = a.meshes + ':' + (a.primitives || 0)
      if (!byKey.has(key)) byKey.set(key, obj.geometry)
    }
    for (const e of head.entradas) {
      const g = byKey.get(e.m + ':' + e.p)
      // comprobacion de integridad: misma primitiva que la usada para generar los niveles
      if (!g || !g.index || g.index.count !== e.n0 || g.attributes.position.count !== e.v) continue
      const levels = [g]
      const errs = [0]
      for (const L of e.niveles) {
        const arr = L.bytes === 2 ? new Uint16Array(buf, data + L.off, L.n) : new Uint32Array(buf, data + L.off, L.n)
        levels.push(shareAttributes(g, arr))
        errs.push(L.err)
      }
      if (!g.boundingBox) g.computeBoundingBox()
      registerLevels(g, levels, errs, g.boundingBox.getSize(new THREE.Vector3()).length())
      lod.stats.primitives++
      lod.stats.levels += levels.length - 1
    }
    lod.ready = lod.stats.primitives > 0
  } catch (e) {
    lod.error = String(e && e.message ? e.message : e)
  }
  lod.done = true
  return lod
}

// pixeles por metro a 1 m de distancia para la camara actual
export function pixelsPerMeter(camera, gl) {
  const h = gl.domElement.clientHeight || 900
  return h / (2 * Math.tan(THREE.MathUtils.degToRad((camera.fov || 55) / 2)))
}

// rayos (seleccion, apoyo, teletransporte, agarre) contra la geometria COMPLETA aunque se dibuje un nivel simple
function lodRaycast(raycaster, intersects) {
  const cur = this.geometry
  const base = lod.baseOf.get(cur)
  if (!base) return acceleratedRaycast.call(this, raycaster, intersects)
  this.geometry = base
  try {
    acceleratedRaycast.call(this, raycaster, intersects)
  } finally {
    this.geometry = cur
  }
}

const _s = new THREE.Sphere()
const _scale = new THREE.Vector3()
// elige el nivel de una malla segun su distancia a la camara; devuelve el indice del nivel aplicado
export function updateMeshLOD(mesh, camPos, k, thresholdPx) {
  const set = levelSet(mesh.geometry)
  if (!set) return -1
  const base = set.levels[0]
  _s.copy(base.boundingSphere).applyMatrix4(mesh.matrixWorld)
  const d = Math.max(0.05, _s.center.distanceTo(camPos) - _s.radius)
  mesh.getWorldScale(_scale)
  const worldDiag = set.diag * Math.max(Math.abs(_scale.x), Math.abs(_scale.y), Math.abs(_scale.z))
  let level = 0
  if (thresholdPx > 0) {
    for (let i = set.levels.length - 1; i > 0; i--) {
      if ((set.errs[i] * worldDiag * k) / d <= thresholdPx) {
        level = i
        break
      }
    }
  }
  const g = set.levels[level]
  if (mesh.geometry !== g) {
    if (mesh.raycast !== lodRaycast) mesh.raycast = lodRaycast
    mesh.geometry = g
  }
  return level
}
