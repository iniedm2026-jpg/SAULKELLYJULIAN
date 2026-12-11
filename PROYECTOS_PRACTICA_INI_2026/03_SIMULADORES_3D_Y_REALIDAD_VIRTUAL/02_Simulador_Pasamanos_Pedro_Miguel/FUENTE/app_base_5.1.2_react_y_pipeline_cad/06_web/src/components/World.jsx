// World.jsx - escenario: entorno de la esclusa (LockEnvironment), instalaciones de la visita (ReferenceFacility:
// muros, plataforma de acceso, isla con casa de control, salas bajo la isla y camara paralela), consola fisica de
// operacion y descansos de acero de las escaleras de las hojas (FASE: ESCENARIO / PANEL FISICO).
// FINAL2: esclusa con compuerta Miter de dos hojas iguales. Nueva version: camara paralela con su par de hojas.
import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import LockEnvironment, { env } from './LockEnvironment'
import ReferenceFacility, { facility } from './ReferenceFacility'
import { machine } from './Machine'
import { lock, computeLock, parallelTransform } from './Lock'
import { getState, setState, useStore, registerCommand } from '../sim/store'
import { motion, cmd, label } from '../sim/motion'
import { run } from '../sim/store'
import { sfx } from '../systems/AudioManager'

// rotulo grabado de cada boton (textura generada, sin fuentes externas)
function labelTexture(text) {
  const c = document.createElement('canvas')
  c.width = 256
  c.height = 64
  const g = c.getContext('2d')
  g.fillStyle = '#d7dde3'
  g.fillRect(0, 0, 256, 64)
  g.fillStyle = '#10161c'
  g.font = 'bold 34px system-ui, Arial, sans-serif'
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  g.fillText(text, 128, 34)
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

export const world = { walkable: [], solids: [], panel: null, buttons: [], spawn: null, ground: 0, platform: null }

function useLayout() {
  const loaded = useStore((s) => s.loaded)
  return useMemo(() => {
    if (!loaded || !machine.ready) return null
    const bb = machine.bbox
    const ground = bb.min.y
    const deck = 0.08
    // altura del descanso superior de la escalera original (raycast sobre sus peldanos)
    let landing = 1.2
    let stairEnd = bb.max.z
    const sb = machine.anchors.stairBox
    if (sb) {
      const rc = new THREE.Raycaster()
      const stair = machine.meshes.filter((m) => m.userData.part && m.userData.part.userData.partType === 'escalera_referencia')
      let best = -Infinity
      let bestZ = sb.max.z
      for (let z = sb.min.z + 0.2; z <= sb.max.z; z += 0.1) {
        rc.set(new THREE.Vector3((sb.min.x + sb.max.x) / 2, sb.max.y + 1, z), new THREE.Vector3(0, -1, 0))
        const h = rc.intersectObjects(stair, false)[0]
        if (h && h.point.y > best && h.point.y < sb.max.y - 0.5) {
          best = h.point.y
          bestZ = z
        }
      }
      if (best > -Infinity) {
        landing = best
        stairEnd = bestZ
      }
    }
    // FINAL2: esclusa con compuerta Miter de dos hojas. El muro de la hoja original pasa por el descanso de su
    // escalera (como en la v2) y es paralelo al plano de encuentro miter medido en el CAD (Lock.js).
    const sx = sb ? (sb.min.x + sb.max.x) / 2 : (bb.min.x + bb.max.x) / 2
    computeLock(machine.parts, new THREE.Vector3(sx, landing, stairEnd - 0.05))
    return { bb, ground, deck, landing, stairEnd }
  }, [loaded])
}

function PanelScreen({ tex }) {
  return (
    <mesh position={[0, 0.2, 0.012]}>
      <planeGeometry args={[0.62, 0.34]} />
      <meshBasicMaterial map={tex} toneMapped={false} />
    </mesh>
  )
}

function ControlPanel({ position, rotationY }) {
  const ref = useRef()
  const canvas = useMemo(() => {
    const c = document.createElement('canvas')
    c.width = 512
    c.height = 280
    return c
  }, [])
  const tex = useMemo(() => {
    const t = new THREE.CanvasTexture(canvas)
    t.colorSpace = THREE.SRGBColorSpace
    return t
  }, [canvas])
  const pressed = useRef({})
  const tick = useRef(0)
  const buttons = [
    { id: 'extend', label: 'EXTENDER', color: '#1faa4a', x: -0.3, act: () => cmd.extend() },
    { id: 'retract', label: 'RETRAER', color: '#1f6fd1', x: -0.15, act: () => cmd.retract() },
    { id: 'stop', label: 'STOP', color: '#d8231f', x: 0, act: () => cmd.stop() },
    { id: 'reset', label: 'RESET', color: '#e7b416', x: 0.15, act: () => cmd.reset() },
    { id: 'demo', label: 'DEMO', color: '#7a4fd0', x: 0.3, act: () => (getState().demo.active ? run('demoStop') : run('demoStart')) },
  ]
  const labelTex = useMemo(() => Object.fromEntries(buttons.map((b) => [b.id, labelTexture(b.label)])), []) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!ref.current) return
    world.panel = ref.current
    world.buttons = []
    ref.current.traverse((o) => {
      if (o.userData.panelButton) world.buttons.push(o)
    })
    registerCommand('pressPanel', (id) => {
      const b = buttons.find((x) => x.id === id)
      if (b) {
        b.act()
        pressed.current[id] = 0.25
        sfx.button(ref.current ? ref.current.getWorldPosition(new THREE.Vector3()).setY(ref.current.position.y + 1.1) : null)
      }
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
  useFrame((_, dt) => {
    tick.current += dt
    for (const k of Object.keys(pressed.current)) pressed.current[k] = Math.max(0, pressed.current[k] - dt)
    if (world.buttons.length) {
      world.buttons.forEach((b) => {
        b.position.z = 0.03 - (pressed.current[b.userData.panelButton] > 0 ? 0.015 : 0)
      })
    }
    if (tick.current < 0.2) return
    tick.current = 0
    const g = canvas.getContext('2d')
    const s = getState()
    g.fillStyle = '#081018'
    g.fillRect(0, 0, 512, 280)
    g.fillStyle = '#39d98a'
    g.font = 'bold 30px monospace'
    g.fillText('PASAMANOS - CONSOLA', 18, 42)
    g.font = '24px monospace'
    g.fillStyle = '#e9f1f7'
    g.fillText('Estado:    ' + label(), 18, 92)
    g.fillText('Posicion:  ' + Math.round(motion.e * 100) + ' %', 18, 130)
    g.fillText('Cilindro:  ' + (s.cylLengthCm || 0).toFixed(1) + ' cm', 18, 168)
    g.fillText('Brazo:     ' + (s.arm1Deg || 0).toFixed(1) + ' grados', 18, 206)
    g.fillStyle = motion.dir !== 0 || motion.auto ? '#ffcc33' : '#556270'
    g.beginPath()
    g.arc(470, 250, 14, 0, Math.PI * 2)
    g.fill()
    g.fillStyle = '#9fb3c8'
    g.font = '18px monospace'
    g.fillText('Movimiento activo', 250, 256)
    g.fillStyle = '#29425a'
    g.fillRect(18, 228, 200, 14)
    g.fillStyle = '#39d98a'
    g.fillRect(18, 228, 200 * motion.e, 14)
    tex.needsUpdate = true
  })
  return (
    <group ref={ref} position={position} rotation={[0, rotationY, 0]}>
      {/* pedestal */}
      <mesh position={[0, 0.5, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.8, 1.0, 0.45]} />
        <meshStandardMaterial color="#3d4852" metalness={0.4} roughness={0.55} />
      </mesh>
      {/* consola inclinada */}
      <group position={[0, 1.12, 0.05]} rotation={[-0.55, 0, 0]}>
        <mesh castShadow>
          <boxGeometry args={[0.82, 0.62, 0.06]} />
          <meshStandardMaterial color="#26303a" metalness={0.3} roughness={0.5} />
        </mesh>
        <group position={[0, 0, 0.031]}>
          <PanelScreen tex={tex} />
          {buttons.map((b) => (
            <group key={b.id} position={[b.x, -0.16, 0]}>
              <mesh position={[0, 0, 0.03]} rotation={[Math.PI / 2, 0, 0]} userData={{ panelButton: b.id }} castShadow>
                <cylinderGeometry args={[0.045, 0.05, 0.035, 24]} />
                <meshStandardMaterial color={b.color} emissive={b.color} emissiveIntensity={0.35} roughness={0.4} />
              </mesh>
              <mesh position={[0, -0.075, 0.002]}>
                <planeGeometry args={[0.13, 0.0325]} />
                <meshBasicMaterial map={labelTex[b.id]} toneMapped={false} />
              </mesh>
            </group>
          ))}
        </group>
      </group>
      {/* baliza */}
      <mesh position={[0.34, 1.62, -0.1]}>
        <cylinderGeometry args={[0.03, 0.03, 0.12, 12]} />
        <meshStandardMaterial color="#ffb000" emissive="#ffb000" emissiveIntensity={0.8} />
      </mesh>
    </group>
  )
}

export default function World() {
  const L = useLayout()
  const worldRef = useRef()
  const [ready, setReady] = useState(false)
  useEffect(() => {
    if (!L || !worldRef.current) return
    world.walkable = []
    world.solids = []
    world.colliders = []
    worldRef.current.updateMatrixWorld(true)
    worldRef.current.traverse((o) => {
      if (o.isMesh && o.userData.walkable) world.walkable.push(o)
      if (o.isMesh && o.userData.solid) world.solids.push(o)
      // todo el entorno es solido para el personaje (suelo, muros, plataforma, escaleras, barandas, consola),
      // salvo el agua, el cielo y los detalles marcados como decorativos
      if (o.isMesh && !o.userData.noCollide) world.colliders.push(o)
    })
    world.ground = L.ground
    world.root = worldRef.current
    world.waterLevel = env.waterLevel
    world.waterRect = env.waterRect // marco local de la esclusa (Lock.js)
    world.waterRects = env.waterRects || [env.waterRect]
    world.envGroup = env.group
    world.spawn = new THREE.Vector3(0.2, L.landing, L.stairEnd + 2.6)
    world.spawnYaw = 0
    world.layout = L
    world.visitLayout = facility.layout
    if (facility.layout) {
      const point = facility.layout.points[facility.layout.start]
      world.spawn.copy(new THREE.Vector3(...point.position).applyMatrix4(lock.frame))
      world.spawnYaw = lock.yaw + point.yaw
    }
    world.lock = lock
    setReady(true)
    setState({ worldReady: true })
  }, [L])
  if (!L) return null
  return <WorldContent L={L} worldRef={worldRef} ready={ready} />
}

function WorldContent({ L, worldRef, ready }) {
  const { landing, stairEnd } = L
  // descanso de acero entre la escalera de la hoja y la cara del muro (el muro es oblicuo respecto a la hoja);
  // se repite en la camara paralela con la misma traslacion que sus compuertas (SecondChamberGate.jsx)
  const landingPlates = useMemo(() => {
    const sb = machine.anchors.stairBox
    const x0 = sb ? (sb.min.x + sb.max.x) / 2 : 0
    const w = sb ? sb.max.x - sb.min.x + 0.1 : 1.2
    const A = new THREE.Matrix4().makeTranslation(x0, landing - 0.02, stairEnd + 0.35)
    const B = new THREE.Matrix4().multiplyMatrices(lock.R, A).multiply(new THREE.Matrix4().makeScale(-1, 1, 1))
    const T = parallelTransform()
    return { w, list: [A, B, new THREE.Matrix4().multiplyMatrices(T, A), new THREE.Matrix4().multiplyMatrices(T, B)] }
  }, [landing, stairEnd])
  // consola: misma posicion y orientacion en el mundo que en la version anterior (plataforma de acceso, junto a
  // la llegada de la escalera de la hoja original, mirando hacia la hoja)
  const panelPos = new THREE.Vector3(lock.stairX - 1.9, landing, -lock.halfWidth - 2.2)
  return (
    <group ref={worldRef}>
      {/* esclusa: cielo, sol, reflejos, fondo y agua (EnvironmentManager) */}
      <LockEnvironment L={L} />
      <group matrixAutoUpdate={false} matrix={lock.frame}>
        {/* muros, plataforma de acceso, isla con la casa de control, salas bajo la isla y camara paralela */}
        <ReferenceFacility L={L} />
      </group>
      <group ref={(g) => (world.extGroup = g)} userData={{ userVisible: true }}>
        <group matrixAutoUpdate={false} matrix={lock.frame}>
          {/* consola fisica de operacion (mueve las dos hojas) */}
          <ControlPanel position={panelPos.toArray()} rotationY={-0.45 - lock.yaw} />
        </group>
        {landingPlates.list.map((M, i) => (
          <mesh key={'lp' + i} matrixAutoUpdate={false} matrix={M} castShadow receiveShadow userData={{ walkable: true, solid: true }}>
            <boxGeometry args={[landingPlates.w, 0.04, 1.3]} />
            <meshStandardMaterial color="#6b737b" metalness={0.5} roughness={0.6} />
          </mesh>
        ))}
      </group>
      {ready && null}
    </group>
  )
}
