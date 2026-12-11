// NavSurface.jsx - SUPERFICIES DE NAVEGACION invisibles sobre las pasarelas de rejilla (PASAMANOS_FINAL).
// La rejilla se sigue viendo con sus aberturas, pero para teletransportarse y para apoyar los pies no hace falta
// apuntar a una barra: sobre cada pasarela hay una superficie continua e invisible que solo existe donde la
// estructura real da apoyo a la altura del piso.
//  - Se genera muestreando la propia geometria de la hoja original (rejas, marcos): una celda de 6 x 8 cm es
//    transitable si al menos 3 de 9 rayos verticales (disco del tamano del pie) encuentran apoyo FIJO a la altura
//    del piso. Los huecos reales (agua, bordes, separacion entre pasarela y muro) no generan celdas.
//  - Una malla por pieza de apoyo: si esa pieza se retira (DESARME) o el ensamblaje esta desarmado, su superficie
//    deja de existir.
//  - La segunda hoja recibe la simetrica exacta respecto al plano de encuentro miter (Lock.js).
//  - No se dibuja (material invisible) pero participa en los rayos del teletransporte y en el apoyo del personaje.
import { useEffect } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh'
import { machine } from '../components/Machine'
import { lock } from '../components/Lock'
import { twin } from '../components/TwinLeaf'
import { getState, useStore } from '../sim/store'

export const nav = { ready: false, meshes: [], groups: [], stats: null }

const NAV_MAT = new THREE.MeshBasicMaterial({ visible: false, side: THREE.DoubleSide })
const LIFT = 0.005 // la superficie queda 5 mm sobre la cara superior de la rejilla

function bodyOf(o) {
  while (o) {
    if (o.userData && o.userData.kinBody) return o.userData.kinBody
    o = o.parent
  }
  return 'FIXED'
}
function partOf(o) {
  while (o && !(o.userData && o.userData.inventorKey)) o = o.parent
  return o
}

function quadGeometry(cells, dx, dz, mirror) {
  const pos = new Float32Array(cells.length * 4 * 3)
  const idx = new Uint32Array(cells.length * 6)
  const v = new THREE.Vector3()
  cells.forEach((c, i) => {
    const corners = [
      [c.x - dx / 2, c.z - dz / 2],
      [c.x + dx / 2, c.z - dz / 2],
      [c.x + dx / 2, c.z + dz / 2],
      [c.x - dx / 2, c.z + dz / 2],
    ]
    corners.forEach(([x, z], k) => {
      v.set(x, c.y + LIFT, z)
      if (mirror) v.applyMatrix4(lock.R)
      pos.set([v.x, v.y, v.z], (i * 4 + k) * 3)
    })
    const b = i * 4
    // normal hacia arriba (la simetria invierte el orden)
    const t = mirror ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2]
    idx.set(t, i * 6)
  })
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
  g.setIndex(new THREE.BufferAttribute(idx, 1))
  g.computeVertexNormals()
  g.computeBoundingBox()
  g.computeBoundingSphere()
  g.boundsTree = new MeshBVH(g)
  return g
}

export function buildNav(scene) {
  if (nav.ready || !machine.ready || !lock.ready) return
  const t0 = performance.now()
  const sb = machine.anchors.stairBox
  const bb = machine.bbox
  // apoyo solo en piezas FIJAS (los barandales y brazos se mueven)
  const support = machine.meshes.filter((m) => bodyOf(m) === 'FIXED' && m.geometry && m.geometry.attributes.position)
  machine.root.updateMatrixWorld(true)
  const dx = 0.06
  const dz = 0.08
  const deck = 0.08 // cara superior de la rejilla (cota del modelo)
  const lo = deck - 0.07
  const hi = deck + 0.03
  const x0 = -0.38
  const x1 = 0.38
  const z0 = bb.min.z - 0.1
  const z1 = sb ? sb.min.z + 0.6 : bb.max.z
  const nx = Math.round((x1 - x0) / dx) + 1
  const nz = Math.ceil((z1 - z0) / dz) + 1
  // rasterizado en planta de las caras superiores (normal hacia arriba) a la altura del piso: una celda es
  // transitable si contiene material de la rejilla o del marco; las barras finas cuentan aunque los rayos
  // pasen por sus aberturas. Los huecos reales mayores que una celda quedan sin superficie.
  const top = new Float32Array(nx * nz).fill(-Infinity)
  const who = new Array(nx * nz).fill(null)
  const a = new THREE.Vector3()
  const b = new THREE.Vector3()
  const c = new THREE.Vector3()
  const e1 = new THREE.Vector3()
  const e2 = new THREE.Vector3()
  for (const m of support) {
    const wb = new THREE.Box3().setFromObject(m)
    if (wb.max.x < x0 || wb.min.x > x1 || wb.max.z < z0 || wb.min.z > z1 || wb.max.y < lo || wb.min.y > hi) continue
    const part = partOf(m)
    const P = m.geometry.attributes.position
    const I = m.geometry.index
    const cnt = I ? I.count : P.count
    for (let t = 0; t < cnt; t += 3) {
      a.fromBufferAttribute(P, I ? I.getX(t) : t).applyMatrix4(m.matrixWorld)
      b.fromBufferAttribute(P, I ? I.getX(t + 1) : t + 1).applyMatrix4(m.matrixWorld)
      c.fromBufferAttribute(P, I ? I.getX(t + 2) : t + 2).applyMatrix4(m.matrixWorld)
      const ymax = Math.max(a.y, b.y, c.y)
      const ymin = Math.min(a.y, b.y, c.y)
      if (ymin < lo || ymax > hi) continue
      e1.subVectors(b, a)
      e2.subVectors(c, a)
      const ny = e1.z * e2.x - e1.x * e2.z
      const len = e1.clone().cross(e2).length()
      if (len < 1e-10 || Math.abs(ny) / len < 0.7) continue // solo caras horizontales
      const i0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - x0) / dx + 0.5))
      const i1 = Math.min(nx - 1, Math.floor((Math.max(a.x, b.x, c.x) - x0) / dx + 0.5))
      const j0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - z0) / dz + 0.5))
      const j1 = Math.min(nz - 1, Math.floor((Math.max(a.z, b.z, c.z) - z0) / dz + 0.5))
      for (let j = j0; j <= j1; j++) {
        for (let i = i0; i <= i1; i++) {
          const k = j * nx + i
          if (ymax > top[k]) {
            top[k] = ymax
            who[k] = part
          }
        }
      }
    }
  }
  const byPart = new Map()
  let cells = 0
  for (let j = 0; j < nz; j++) {
    for (let i = 0; i < nx; i++) {
      const k = j * nx + i
      if (!who[k]) continue
      if (!byPart.has(who[k])) byPart.set(who[k], [])
      byPart.get(who[k]).push({ x: x0 + i * dx, z: z0 + j * dz, y: top[k] })
      cells++
    }
  }
  const root = new THREE.Group()
  root.name = 'SUPERFICIES_NAVEGACION'
  for (const [part, list] of byPart) {
    for (const mirror of [false, true]) {
      const mesh = new THREE.Mesh(quadGeometry(list, dx, dz, mirror), NAV_MAT)
      mesh.name = 'NAV_' + (mirror ? 'HOJA2_' : '') + (part.userData.inventorName || 'pieza')
      mesh.raycast = acceleratedRaycast
      mesh.userData.nav = true
      mesh.userData.navPart = mirror ? null : part
      mesh.userData.navMirror = mirror
      mesh.castShadow = false
      mesh.receiveShadow = false
      mesh.frustumCulled = false
      root.add(mesh)
      nav.meshes.push(mesh)
    }
  }
  scene.add(root)
  nav.root = root
  nav.stats = { cells, meshes: nav.meshes.length, parts: byPart.size, ms: Math.round(performance.now() - t0) }
  nav.ready = true
}

export function isNav(o) {
  return !!(o && o.userData && o.userData.nav)
}

export default function NavSurface() {
  const { scene } = useThree()
  const twinReady = useStore((s) => s.twinReady)
  useEffect(() => {
    if (!twinReady) return
    // la hoja original debe estar ensamblada para muestrear su apoyo
    let alive = true
    const tryBuild = () => {
      if (!alive) return
      const s = getState()
      if (s.explodeLevel === 0 && !machine.exploded && !s.removedCount) buildNav(scene)
      else setTimeout(tryBuild, 500)
    }
    tryBuild()
    return () => {
      alive = false
    }
  }, [twinReady, scene])

  // una superficie existe mientras su pieza de apoyo este en su sitio (sin desarme ni pieza retirada)
  useFrame(() => {
    if (!nav.ready) return
    const s = getState()
    const assembled = s.explodeLevel === 0 && !machine.exploded
    const twinOn = !!(twin.root && twin.root.visible)
    for (const m of nav.meshes) {
      const p = m.userData.navPart
      if (m.userData.navMirror) m.visible = twinOn
      else m.visible = assembled && !(p && (p.userData.userRemoved || (p.userData.restPos && p.position.distanceToSquared(p.userData.restPos) > 1e-8)))
    }
  })
  return null
}
