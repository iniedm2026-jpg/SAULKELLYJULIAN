// SystemsDriver.jsx - bucle por frame de los sistemas v2 (sin logica propia: solo los conecta).
//  - Interaction: animaciones de desarme / devolucion de piezas / inspeccion
//  - AudioManager: oyente = camara, zumbido hidraulico segun la velocidad real, eventos del mecanismo
//  - Inspeccion en PC: la copia de la pieza se presenta delante de la camara y se gira arrastrando con el raton
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { interaction, interactionFrame, animateInspection } from './Interaction'
import { audioFrame, sfx, unlockAudio, setVolume } from './AudioManager'
import { motion, BASE_TRAVEL_S } from '../sim/motion'
import { machine } from '../components/Machine'
import { getState, useStore } from '../sim/store'
import { xr } from '../xr/state'

export const bus = { lastEventT: 0, listeners: new Set() }

export default function SystemsDriver() {
  const { camera, gl } = useThree()
  const inspecting = useStore((s) => s.inspectingName)
  const volume = useStore((s) => s.volume)
  const muted = useStore((s) => s.muted)
  const drag = useRef(null)
  const presented = useRef(null)

  // audio: se desbloquea con el primer gesto del usuario
  useEffect(() => {
    const on = () => unlockAudio()
    window.addEventListener('pointerdown', on)
    window.addEventListener('keydown', on)
    return () => {
      window.removeEventListener('pointerdown', on)
      window.removeEventListener('keydown', on)
    }
  }, [])
  useEffect(() => setVolume(volume, muted), [volume, muted])

  // inspeccion en PC: presentar la copia delante de la camara y girarla con el raton
  useEffect(() => {
    const ins = interaction.inspecting
    if (!ins || xr.presenting) return
    if (presented.current === ins) return
    presented.current = ins
    const f = new THREE.Vector3()
    camera.getWorldDirection(f)
    const mag = ins.clone.userData.magnify || 1
    const size = ins.clone.userData.size * mag
    const dist = THREE.MathUtils.clamp(size * 1.9, 0.35, 3.5)
    const pos = camera.getWorldPosition(new THREE.Vector3()).addScaledVector(f, dist)
    animateInspection(pos, ins.clone.quaternion.clone(), new THREE.Vector3(mag, mag, mag), 0.6)
    sfx.metal(pos, ins.clone.userData.size)
  }, [inspecting, camera])

  useEffect(() => {
    const el = gl.domElement
    const down = (e) => {
      if (!interaction.inspecting || xr.presenting || e.button !== 0) return
      drag.current = { x: e.clientX, y: e.clientY }
    }
    const move = (e) => {
      const d = drag.current
      const ins = interaction.inspecting
      if (!d || !ins || ins.anim) return
      const dx = e.clientX - d.x
      const dy = e.clientY - d.y
      d.x = e.clientX
      d.y = e.clientY
      const up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)
      const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion)
      const q = new THREE.Quaternion().setFromAxisAngle(up, dx * 0.01).multiply(new THREE.Quaternion().setFromAxisAngle(right, dy * 0.01))
      ins.clone.quaternion.premultiply(q)
    }
    const up = () => (drag.current = null)
    el.addEventListener('pointerdown', down)
    window.addEventListener('pointermove', move)
    window.addEventListener('pointerup', up)
    return () => {
      el.removeEventListener('pointerdown', down)
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', up)
    }
  }, [gl, camera])

  useFrame((_, dtRaw) => {
    const dt = Math.min(dtRaw, 0.05)
    interactionFrame(dt)
    if (!interaction.inspecting) presented.current = null
    const cyl = machine.anchors && machine.anchors.cylinder
    audioFrame(camera, cyl, motion.v * BASE_TRAVEL_S)
    // eventos del mecanismo -> sonido (y oyentes, p. ej. vibracion en VR)
    for (const ev of motion.events) {
      if (ev.t <= bus.lastEventT) continue
      bus.lastEventT = ev.t
      const at = ev.type === 'endstop' ? machine.anchors && machine.anchors.handrail : cyl
      if (ev.type === 'start' || ev.type === 'stop' || ev.type === 'target') sfx.valve(cyl)
      if (ev.type === 'endstop') sfx.endstop(at)
      bus.listeners.forEach((l) => l(ev))
    }
    void getState
  })
  return null
}
