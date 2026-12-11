// Studio.jsx - FONDO BLANCO DURANTE EL DESARME.
// Mientras la maquina esta desarmada (niveles 1 a 3 o piezas retiradas a mano en modo DESARME) se retira el
// entorno: cielo, agua, muros, instalaciones, consola, hoja gemela y camara paralela (systems/Zones.jsx y las hojas
// leen studio.active) y el fondo pasa a blanco. Al volver a ARMAR, cuando todas las piezas han llegado a su sitio,
// se restablecen el fondo y el entorno originales.
//  - El blanco es una esfera envolvente centrada en la camara ademas del color de fondo: en el visor la sesion puede
//    ser 'immersive-ar' (VR / MR) y alli three.js no pinta el color de fondo (se veria la habitacion real).
//  - No se aplica en Mixed Reality (passthrough): alli el fondo es la habitacion real.
//  - La niebla no se quita (cambiaria los sombreadores y forzaria recompilarlos en el visor): solo cambia su color.
import { useEffect, useMemo } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { machine } from '../components/Machine'
import { getState } from '../sim/store'

const WHITE = new THREE.Color('#ffffff')
const _cam = new THREE.Vector3()

export const studio = { active: false }

export function studioWanted(s = getState()) {
  return s.envMode !== 'passthrough' && (s.explodeLevel > 0 || !!machine.exploded || s.removedCount > 0)
}

export default function Studio() {
  const { scene, camera } = useThree()
  const backdrop = useMemo(() => {
    const m = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), new THREE.MeshBasicMaterial({ color: WHITE, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false }))
    m.name = 'FONDO_BLANCO_DESARME'
    m.renderOrder = -1000
    m.frustumCulled = false
    m.raycast = () => {}
    m.userData.noCollide = true
    m.visible = false
    return m
  }, [])
  useEffect(() => {
    scene.add(backdrop)
    if (window.__sim) window.__sim.studio = studio
    return () => {
      scene.remove(backdrop)
      backdrop.geometry.dispose()
      backdrop.material.dispose()
    }
  }, [scene, backdrop])
  useFrame(() => {
    if (!machine.ready) return
    const want = studioWanted()
    if (want) backdrop.position.copy(camera.getWorldPosition(_cam)) // en el visor la camara va en el rig
    if (want === studio.active) return
    studio.active = want
    backdrop.visible = want
    // el color se cambia en el propio objeto del fondo: XRSystem lo guarda y lo repone al salir del passthrough
    if (want) {
      const bg = scene.background && scene.background.isColor ? scene.background : null
      studio.bg = bg ? { obj: bg, color: bg.clone() } : null
      studio.fog = scene.fog ? { obj: scene.fog.color, color: scene.fog.color.clone() } : null
      if (bg) bg.copy(WHITE)
      if (studio.fog) studio.fog.obj.copy(WHITE)
    } else {
      if (studio.bg) studio.bg.obj.copy(studio.bg.color)
      if (studio.fog) studio.fog.obj.copy(studio.fog.color)
      studio.bg = studio.fog = null
    }
  })
  return null
}
