// physics.js - controlador de personaje con colision REAL contra la geometria original.
//
// Tecnica "capsula flotante":
//   - El cuerpo es una capsula (radio R) desde STEP sobre los pies hasta la altura del personaje.
//     Se resuelve contra los triangulos de cada pieza cercana con BVH (three-mesh-bvh shapecast):
//     no atraviesa barandales, brazos, postes, marcos, pasadores, tornillos...
//   - El apoyo se busca con 5 rayos hacia abajo bajo los pies: permite subir peldanos y pisar
//     cabezas de tornillo (obstaculos < STEP) y caer al perder apoyo (bordes).
//   - Las mallas estan cuantizadas (escala uniforme en su nodo): se trabaja en espacio local con R/escala.
import * as THREE from 'three'
import { MeshBVH } from 'three-mesh-bvh'
import { lod } from '../render/LOD'

// geometria de colision: siempre la completa (el nivel de detalle solo cambia lo que se dibuja)
export function collisionGeometry(m) {
  return lod.baseOf.get(m.geometry) || m.geometry
}

export const PARAMS = {
  radius: 0.26,
  height: 1.75,
  crouchHeight: 1.15,
  step: 0.38,
  walk: 1.45,
  run: 3.1,
  crouchSpeed: 0.75,
  accelGround: 13,
  accelAir: 2.2,
  jump: 3.6,
  gravity: 9.81,
  substeps: 4,
  walkableNy: 0.55,
}

const _inv = new THREE.Matrix4()
const _seg = new THREE.Line3()
const _box = new THREE.Box3()
const _tp = new THREE.Vector3()
const _cp = new THREE.Vector3()
const _dir = new THREE.Vector3()
const _p = new THREE.Vector3()
const _q = new THREE.Quaternion()
const _sc = new THREE.Vector3()
const _s0 = new THREE.Vector3()
const _ws = new THREE.Vector3()
const _we = new THREE.Vector3()
const _sphere = new THREE.Sphere()
const _n = new THREE.Vector3()
const _rc = new THREE.Raycaster()
_rc.layers.enable(30) // el suelo puede estar dibujado por lotes (render/Batching.js): la fisica lo ve igual
_rc.firstHitOnly = true
const DOWN = new THREE.Vector3(0, -1, 0)

function usable(m) {
  const g = m.geometry && collisionGeometry(m)
  if (!g || !g.attributes || !g.attributes.position) return false
  // BVH bajo demanda (mallas creadas despues del montaje del componente <Bvh>)
  if (!g.boundsTree) g.boundsTree = new MeshBVH(g)
  if (m.userData.isGhost) return false
  if (m.userData.userVisible === false) return false
  // mallas del entorno (sin userVisible): respetar visible de la cadena
  let o = m
  while (o) {
    if (o.visible === false && o.userData.userVisible === undefined) return false
    o = o.parent
  }
  return true
}

// mallas cuya esfera envolvente mundial esta a menos de 'reach' del personaje
export function gather(pos, lists, reach = 2.6) {
  const out = []
  for (const list of lists) {
    for (const m of list) {
      if (!usable(m)) continue
      const g = collisionGeometry(m)
      if (!g.boundingSphere) g.computeBoundingSphere()
      _sphere.copy(g.boundingSphere).applyMatrix4(m.matrixWorld)
      if (_sphere.center.distanceTo(pos) < _sphere.radius + reach) {
        if (!g.boundingBox) g.computeBoundingBox()
        m.userData._wbox = (m.userData._wbox || new THREE.Box3()).copy(g.boundingBox).applyMatrix4(m.matrixWorld)
        out.push(m)
      }
    }
  }
  return out
}

// resuelve la penetracion de la capsula; devuelve el empuje total (mundo) y la normal dominante
export function resolveCapsule(feet, height, cands, R = PARAMS.radius, stepH = PARAMS.step) {
  _ws.set(feet.x, feet.y + stepH + R, feet.z)
  _we.set(feet.x, feet.y + Math.max(stepH + R + 0.01, height - R), feet.z)
  const total = new THREE.Vector3()
  for (const m of cands) {
    m.matrixWorld.decompose(_p, _q, _sc)
    // Las copias reflejadas de la cámara paralela tienen scaleX negativa al descomponer.
    // El radio de la cápsula representa una distancia y permanece positivo.
    const s = Math.abs(_sc.x) || 1
    const rl = R / s
    _inv.copy(m.matrixWorld).invert()
    _seg.start.copy(_ws).applyMatrix4(_inv)
    _seg.end.copy(_we).applyMatrix4(_inv)
    _s0.copy(_seg.start)
    _box.makeEmpty()
    _box.expandByPoint(_seg.start)
    _box.expandByPoint(_seg.end)
    _box.min.addScalar(-rl)
    _box.max.addScalar(rl)
    let hit = false
    const bt = collisionGeometry(m).boundsTree
    if (!bt) continue
    bt.shapecast({
      intersectsBounds: (b) => b.intersectsBox(_box),
      intersectsTriangle: (tri) => {
        const d = tri.closestPointToSegment(_seg, _tp, _cp)
        if (d < rl) {
          const depth = rl - d
          _dir.subVectors(_cp, _tp)
          if (_dir.lengthSq() < 1e-14) tri.getNormal(_dir)
          else _dir.normalize()
          _seg.start.addScaledVector(_dir, depth)
          _seg.end.addScaledVector(_dir, depth)
          hit = true
        }
      },
    })
    if (hit) {
      const ns = _seg.start.clone().applyMatrix4(m.matrixWorld)
      const dw = ns.sub(_ws)
      _ws.add(dw)
      _we.add(dw)
      total.add(dw)
    }
  }
  return total
}

// apoyo bajo los pies: 9 rayos (centro, anillo interior y exterior); devuelve { y, count, center } o null.
// Varios rayos evitan "caer" por los huecos de la rejilla; se prefiltran mallas por su caja en X-Z.
const K1 = 0.34
const K2 = 0.68
const OFFS = [[0, 0], [K1, 0], [-K1, 0], [0, K1], [0, -K1], [K2 * 0.707, K2 * 0.707], [-K2 * 0.707, K2 * 0.707], [K2 * 0.707, -K2 * 0.707], [-K2 * 0.707, -K2 * 0.707]]
export function probeGround(feet, maxDown, cands, R = PARAMS.radius, stepH = PARAMS.step) {
  let best = -Infinity
  let count = 0
  let center = false
  const top = feet.y + stepH + 0.05
  const bottom = feet.y - maxDown
  for (let i = 0; i < OFFS.length; i++) {
    const x = feet.x + OFFS[i][0] * R
    const z = feet.z + OFFS[i][1] * R
    const near = cands.filter((m) => {
      const b = m.userData._wbox
      return !b || (x >= b.min.x - 0.01 && x <= b.max.x + 0.01 && z >= b.min.z - 0.01 && z <= b.max.z + 0.01 && b.max.y >= bottom && b.min.y <= top)
    })
    if (!near.length) continue
    _rc.set(_p.set(x, top, z), DOWN)
    _rc.far = stepH + 0.05 + maxDown
    const h = _rc.intersectObjects(near, false)[0]
    if (!h) continue
    _n.copy(h.face ? h.face.normal : DOWN).transformDirection(h.object.matrixWorld)
    if (_n.y < PARAMS.walkableNy) continue
    count++
    if (i === 0) center = true
    if (h.point.y > best) best = h.point.y
  }
  if (!(center || count >= 2)) return null
  return { y: best, count, center }
}

// un paso de simulacion del personaje (dt ya subdividido)
export function stepCharacter(st, input, dt, cands) {
  const P = PARAMS
  const H = st.crouch ? P.crouchHeight : P.height
  const speed = st.crouch ? P.crouchSpeed : input.run ? P.run : P.walk
  const tx = input.dir.x * speed
  const tz = input.dir.z * speed
  const a = Math.min(1, (st.onGround ? P.accelGround : P.accelAir) * dt)
  st.vel.x += (tx - st.vel.x) * a
  st.vel.z += (tz - st.vel.z) * a
  if (input.jump && st.onGround && !st.crouch) {
    st.vel.y = P.jump
    st.onGround = false
  }
  st.vel.y -= P.gravity * dt
  st.pos.addScaledVector(st.vel, dt)
  // cuerpo contra la geometria
  const push = resolveCapsule(st.pos, H, cands)
  if (push.lengthSq() > 0) {
    st.pos.add(push)
    const ph = new THREE.Vector3(push.x, 0, push.z)
    if (ph.lengthSq() > 1e-10) {
      ph.normalize()
      const vn = st.vel.x * ph.x + st.vel.z * ph.z
      if (vn < 0) {
        st.vel.x -= ph.x * vn
        st.vel.z -= ph.z * vn
      }
      st.blocked = true
    }
    if (push.y < -1e-4 && st.vel.y > 0) st.vel.y = 0
  }
  // apoyo (con "snap" hacia abajo al bajar escaleras si ya estaba en el suelo)
  const maxDown = st.onGround ? P.step + 0.1 : Math.max(0, -st.vel.y * dt) + 0.02
  const g = probeGround(st.pos, maxDown, cands)
  if (g && st.vel.y <= 0.001 && st.pos.y <= g.y + (st.onGround ? P.step + 0.1 : 0.03)) {
    st.pos.y = g.y
    st.vel.y = 0
    st.onGround = true
    st.ground = g
    st.grace = 0.12
  } else if (st.onGround && st.vel.y <= 0.001 && (st.grace || 0) > 0) {
    // margen breve sin apoyo detectado (hueco de rejilla): se mantiene la altura
    st.grace -= dt
    st.pos.y -= Math.min(0.002, -st.vel.y * dt)
    st.vel.y = 0
  } else {
    st.onGround = false
    st.ground = null
  }
  return st
}

// ¿cabe de pie? (para dejar de agacharse)
export function canStand(pos, cands) {
  const push = resolveCapsule(pos, PARAMS.height, cands)
  return push.lengthSq() < 1e-6
}
