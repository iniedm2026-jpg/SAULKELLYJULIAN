// Lock.js - GEOMETRIA DE LA ESCLUSA CON COMPUERTA MITER DE DOS HOJAS (FINAL2).
// El modelo de Inventor contiene UNA hoja de la compuerta Miter (extremo de bisagra "Quoin End" en +Z, junto a la
// escalera; extremo de encuentro "Miter End" en -Z). Con las dos hojas cerradas, sus caras de contacto del extremo
// miter (Miter End Bearing Plate) se apoyan una contra otra sobre el EJE de la esclusa. Por eso:
//   - el plano de encuentro se mide en la propia geometria CAD (cara exterior de la placa de apoyo miter);
//   - la segunda hoja es la imagen especular de la primera respecto a ese plano (misma pieza, mano contraria);
//   - los muros de la camara son paralelos a ese plano; el muro de la hoja original pasa por el descanso de la
//     escalera de referencia (como en la v2) y el otro es su simetrico. Ninguna medida del modelo se modifica.
// Marco de entrega: X sigue el recorrido desde acceso hacia la plataforma siguiente; Y vertical,
// Z transversal (+Z hacia la segunda hoja y -Z hacia la hoja original). El marco gira 180 grados
// respecto a la versión anterior, corrigiendo el sentido de la V sin alterar el CAD ni su mecanismo.
import * as THREE from 'three'

// valor medido en el CAD (respaldo si no se encuentra la placa): normal saliente de la cara de contacto y su cota
const FALLBACK = { n: [0.44773, 0, -0.89417], d: 8.9934 }

export const lock = {
  ready: false,
  n: new THREE.Vector3(), // normal del plano de encuentro (de la hoja original hacia la segunda hoja)
  d: 0, // plano: n . p = d
  miterAngleDeg: 0, // angulo de cada hoja respecto a la transversal de la esclusa
  source: '',
  R: new THREE.Matrix4(), // reflexion respecto al plano de encuentro (mundo -> mundo)
  frame: new THREE.Matrix4(), // marco local de la esclusa -> mundo
  inv: new THREE.Matrix4(), // mundo -> marco local
  yaw: 0, // giro del marco local respecto al mundo (rad, eje Y)
  origin: new THREE.Vector3(),
  halfWidth: 0, // distancia del eje a la cara de cada muro (m)
  wallLen: 46, // semilongitud modelada de los muros a lo largo del eje (m)
  stairX: 0, // posicion (X local) del descanso de la escalera
  originalSide: -1,
  orientation: 'recorrido-invertido',
}

// cara de contacto del extremo miter, medida en los triangulos de la placa de apoyo (normal ponderada por area)
export function miterPlaneFromCAD(parts) {
  const plate = parts.find((q) => /^Miter End Bearing Plate:\d+$/.test(q.userData.inventorName || ''))
  if (!plate) return null
  const acc = new THREE.Vector3()
  const a = new THREE.Vector3()
  const b = new THREE.Vector3()
  const c = new THREE.Vector3()
  const nn = new THREE.Vector3()
  const pts = []
  plate.updateWorldMatrix(true, true)
  plate.traverse((m) => {
    if (!m.isMesh) return
    const P = m.geometry.attributes.position
    const I = m.geometry.index
    const cnt = I ? I.count : P.count
    for (let i = 0; i < cnt; i += 3) {
      a.fromBufferAttribute(P, I ? I.getX(i) : i).applyMatrix4(m.matrixWorld)
      b.fromBufferAttribute(P, I ? I.getX(i + 1) : i + 1).applyMatrix4(m.matrixWorld)
      c.fromBufferAttribute(P, I ? I.getX(i + 2) : i + 2).applyMatrix4(m.matrixWorld)
      nn.crossVectors(b.clone().sub(a), c.clone().sub(a))
      const area = nn.length() / 2
      if (area < 1e-8) continue
      nn.normalize()
      // cara vertical que mira hacia fuera de la hoja (extremo -Z)
      if (Math.abs(nn.y) > 0.1 || nn.z > -0.5) continue
      acc.addScaledVector(nn, area)
      pts.push(a.clone(), b.clone(), c.clone())
    }
  })
  if (acc.lengthSq() < 1e-10 || !pts.length) return null
  acc.y = 0
  acc.normalize()
  let d = -Infinity
  for (const p of pts) d = Math.max(d, p.dot(acc))
  return { n: acc, d, source: plate.userData.inventorName }
}

// S: punto del descanso de la escalera (borde del muro de la hoja original), en coordenadas de mundo
export function computeLock(parts, S) {
  const m = miterPlaneFromCAD(parts)
  if (m) {
    lock.n.copy(m.n)
    lock.d = m.d
    lock.source = m.source
  } else {
    lock.n.fromArray(FALLBACK.n).normalize()
    lock.d = FALLBACK.d
    lock.source = 'valor medido (respaldo)'
  }
  const n = lock.n
  // angulo de la hoja (eje Z del modelo) respecto a la transversal de la esclusa (normal del plano de encuentro)
  lock.miterAngleDeg = THREE.MathUtils.radToDeg(Math.acos(Math.min(1, Math.abs(n.z))))
  // reflexion: p' = p - 2 (n.p - d) n
  const { x, y, z } = n
  lock.R.set(
    1 - 2 * x * x, -2 * x * y, -2 * x * z, 2 * lock.d * x,
    -2 * y * x, 1 - 2 * y * y, -2 * y * z, 2 * lock.d * y,
    -2 * z * x, -2 * z * y, 1 - 2 * z * z, 2 * lock.d * z,
    0, 0, 0, 1,
  )
  // Giro propio de 180 grados respecto al marco anterior: cambia X y Z, conserva Y.
  // No se refleja la geometría: los vértices CAD, la simetría R y la cinemática permanecen exactos.
  const ez = n.clone()
  const ey = new THREE.Vector3(0, 1, 0)
  const ex = new THREE.Vector3().crossVectors(ey, ez).normalize()
  const sA = lock.d - n.dot(new THREE.Vector3(S.x, 0, S.z))
  lock.halfWidth = sA
  lock.origin.set(S.x, 0, S.z).addScaledVector(n, sA)
  lock.frame.makeBasis(ex, ey, ez).setPosition(lock.origin)
  lock.inv.copy(lock.frame).invert()
  lock.yaw = Math.atan2(ez.x, ez.z)
  lock.stairX = new THREE.Vector3(S.x, 0, S.z).applyMatrix4(lock.inv).x
  lock.ready = true
  return lock
}

// separacion entre los ejes de la camara principal y la camara paralela (isla central de 18 m entre ambas)
export const PARALLEL_OFFSET = () => 2 * lock.halfWidth + 18
// traslado (mundo -> mundo) de la camara principal a la camara paralela, en el marco local de la esclusa
export function parallelTransform() {
  return new THREE.Matrix4().multiplyMatrices(lock.frame, new THREE.Matrix4().makeTranslation(0, 0, PARALLEL_OFFSET())).multiply(lock.inv)
}

const _v = new THREE.Vector3()
// punto de mundo -> marco local de la esclusa
export function toLock(p, out = new THREE.Vector3()) {
  return out.copy(p).applyMatrix4(lock.inv)
}
// punto del marco local -> mundo
export function fromLock(x, y, z, out = new THREE.Vector3()) {
  return out.set(x, y, z).applyMatrix4(lock.frame)
}
// simetrico de un punto de mundo respecto al plano de encuentro (posicion equivalente en la segunda hoja)
export function mirrorPoint(p, out = new THREE.Vector3()) {
  _v.copy(p)
  return out.copy(_v).applyMatrix4(lock.R)
}
