// Zones.jsx - VISIBILIDAD E ILUMINACION POR ZONAS del recorrido (rendimiento en Meta Quest 3).
// Solo se dibuja lo que puede verse desde la posicion de la camara:
//  - En el exterior (plataforma, compuertas, isla, vistas aereas) no se dibujan la galeria ni las salas bajo la
//    isla, salvo cerca de la casa de control (se ve el arranque de la escalera) o en el corte de la vista general.
//  - Bajo la isla (galeria y salas) no se dibuja el exterior: hojas de las compuertas, camara paralela, muros,
//    agua, cielo y edificios. En el tramo de la escalera se dibujan ambos (desde ahi se ven los dos).
// Iluminacion: al bajar la escalera el sol y el cielo se atenuan y se pasa a un mapa de entorno interior (sala
// blanca con luminarias), sin luces puntuales ni cambios en el numero de luces (sin recompilar sombreadores).
// La fisica no depende de esta visibilidad (grupos con userData.userVisible).
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { facility } from '../components/ReferenceFacility'
import { env, LIGHTING } from '../components/LockEnvironment'
import { machine } from '../components/Machine'
import { world } from '../components/World'
import { lock, toLock } from '../components/Lock'
import { getState } from '../sim/store'
import { xr } from '../xr/state'
import { studio } from './Studio'

// showLeaves: hojas de las compuertas (desde la parte baja de la escalera solo se ve el cielo por el arco)
export const zones = { ready: false, inside: false, shaft: false, porch: false, showExt: true, showInt: false, showLeaves: true, k: 0, interiorEnv: null, changes: 0 }

const HEMI_IN = 0.32
const ENV_IN = 1.0

const inBox = (q, b) => q.x >= b.x0 && q.x <= b.x1 && q.z >= b.z0 && q.z <= b.z1 && (b.y0 === undefined || q.y >= b.y0) && (b.y1 === undefined || q.y <= b.y1)

// mapa de entorno interior visto a la altura de los ojos: sala blanca con zocalo azul, piso gris y franjas de luz
// en el techo (como la galeria y las salas)
function makeInteriorEnv(gl) {
  const s = new THREE.Scene()
  const room = new THREE.Mesh(new THREE.BoxGeometry(16, 2.8, 16), new THREE.MeshBasicMaterial({ color: '#cfcdc4', side: THREE.BackSide }))
  room.position.y = -0.1 // piso a -1,5 m y techo a +1,3 m de la camara
  s.add(room)
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), new THREE.MeshBasicMaterial({ color: '#77756e' }))
  floor.rotation.x = -Math.PI / 2
  floor.position.y = -1.49
  s.add(floor)
  const blue = new THREE.MeshBasicMaterial({ color: '#2b4f86' })
  for (let i = 0; i < 4; i++) {
    const band = new THREE.Mesh(new THREE.PlaneGeometry(16, 0.42), blue)
    const a = (i * Math.PI) / 2
    band.position.set(Math.sin(a) * 7.98, -1.29, Math.cos(a) * 7.98)
    band.rotation.y = a + Math.PI
    s.add(band)
  }
  const lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 6, 5.6) })
  for (let i = -2; i <= 2; i++) {
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 10), lampMat)
    strip.rotation.x = Math.PI / 2
    strip.position.set(i * 3, 1.28, 0)
    s.add(strip)
  }
  const pm = new THREE.PMREMGenerator(gl)
  const rt = pm.fromScene(s, 0.035, 0.1, 50)
  pm.dispose()
  s.traverse((o) => {
    if (o.isMesh) {
      o.geometry.dispose()
      o.material.dispose()
    }
  })
  return rt
}

const cam = new THREE.Vector3()
const q = new THREE.Vector3()

export default function Zones() {
  const { gl, scene, camera } = useThree()
  const st = useRef({ k: 0, env: null })
  useEffect(() => {
    const rt = makeInteriorEnv(gl)
    zones.interiorEnv = rt.texture
    zones.ready = true
    if (window.__sim) window.__sim.zones = zones
    return () => {
      zones.ready = false
      zones.interiorEnv = null
      rt.dispose()
    }
  }, [gl])

  useFrame((_, dt) => {
    const L = facility.layout
    if (!L || !lock.ready || !facility.root) return
    const s = getState()
    // Mixed Reality: el entorno completo lo oculta XRSystem (passthrough)
    if (s.envMode === 'passthrough') return
    camera.getWorldPosition(cam)
    toLock(cam, q)
    const inside = inBox(q, L.under) && q.y < L.under.yTop
    const shaft = inBox(q, L.shaft)
    const porch = inBox(q, L.porch)
    const cut = !!facility.cutaway
    const showExt = !inside || shaft
    const showInt = inside || shaft || porch || cut
    const view = showExt && !(shaft && q.y < L.top - 0.8)
    // desarme (systems/Studio.jsx): solo la hoja con el pasamanos, sobre fondo blanco
    const solo = studio.active
    const showLeaves = view && !solo // hoja gemela, camara paralela y versiones lejanas
    if (showExt !== zones.showExt || showInt !== zones.showInt) zones.changes++
    Object.assign(zones, { inside, shaft, porch, showExt, showInt, showLeaves })
    facility.root.visible = !solo
    facility.ext.visible = showExt
    facility.extCover.visible = showExt && !cut
    facility.int.visible = showInt
    facility.intCover.visible = showInt && !cut
    if (env.zoneGroup) env.zoneGroup.visible = showExt && !solo
    if (env.skyGroup) env.skyGroup.visible = showExt && !solo
    if (world.extGroup) world.extGroup.visible = showExt && !solo
    if (machine.root && machine.root.parent) machine.root.parent.visible = view || solo

    // iluminacion: 0 en el exterior, 1 bajo la isla; en la escalera depende de la altura de los ojos
    let target = 0
    if (inside) target = 1
    if (shaft) target = THREE.MathUtils.clamp((L.top + 1.2 - q.y) / 2.6, 0, 1)
    if (solo) target = 0 // la maquina desarmada se ilumina siempre con el sol y el cielo exteriores
    const k = (st.current.k += (target - st.current.k) * Math.min(1, dt * 5))
    zones.k = k
    const base = LIGHTING[env.lighting] || LIGHTING.noon
    if (env.sunLight) env.sunLight.intensity = base.sun * (1 - k)
    if (env.hemiLight) env.hemiLight.intensity = base.hemi * (1 - k) + HEMI_IN * k
    scene.environmentIntensity = base.envI * (1 - k) + ENV_IN * k
    const want = k > 0.5 && zones.interiorEnv ? zones.interiorEnv : env.envTexture
    if (want && scene.environment !== want) scene.environment = want
    // escritorio: bajo la isla no se recalcula la sombra del sol (no ilumina); el visor autonomo usa sombra fija
    if (!xr.presenting) {
      const auto = k < 0.98
      if (gl.shadowMap.autoUpdate !== auto) {
        gl.shadowMap.autoUpdate = auto
        if (auto) gl.shadowMap.needsUpdate = true
      }
    }
  })
  return null
}
