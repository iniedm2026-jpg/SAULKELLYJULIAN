// App.jsx - simulador 3D interactivo del pasamanos (React Three Fiber).
import { Suspense, useEffect, useState } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Bvh, useProgress } from '@react-three/drei'
import * as THREE from 'three'
import Machine from './components/Machine'
import World from './components/World'
import TwinLeaf, { twin } from './components/TwinLeaf'
import SecondChamberGate from './components/SecondChamberGate'
import NavSurface, { nav } from './systems/NavSurface'
import { lock } from './components/Lock'
import CameraSystem from './components/CameraSystem'
import XRSystem from './xr/XRSystem'
import QualityManager from './render/QualityManager'
import SystemsDriver from './systems/SystemsDriver'
import Zones from './systems/Zones'
import Studio from './systems/Studio'
import OriginLines from './render/OriginLines'
import LeafProxies from './render/LeafProxies'
import DiagnosticsProbe from './systems/Diagnostics'
import * as Interaction from './systems/Interaction'
import { audio, sfx, unlockAudio } from './systems/AudioManager'
import { renderInfo } from './systems/Diagnostics'
import * as Save from './systems/SaveManager'
import { batching } from './render/Batching'
import { lod } from './render/LOD'
import { xr } from './xr/state'
import Director from './sim/director'
import HUD from './ui/HUD'
import DeliveryHUD from './ui/DeliveryHUD'
import { setState, getState, useStore, run } from './sim/store'
import { step, motion, cmd } from './sim/motion'
import * as physics from './sim/physics'
import { machine } from './components/Machine'
import { player } from './components/CameraSystem'
import { world } from './components/World'
import { installKeys } from './hooks/useKeys'

// gancho de pruebas automatizadas (07_tests/web_e2e.mjs)
window.__sim = { getState, setState, run, motion, cmd, machine, player, world, xr, THREE, twin, lock, nav, interaction: Interaction, audio, sfx, unlockAudio, renderInfo, save: Save, batching, physics, lod }

const DPR = { BAJA: 0.75, MEDIA: 1, ALTA: Math.min(1.5, window.devicePixelRatio || 1), ULTRA: Math.min(2, window.devicePixelRatio || 1) }

function MotionDriver() {
  useFrame((_, dt) => step(Math.min(dt, 0.1)))
  return null
}

function Progress() {
  const { progress, active, item } = useProgress()
  useEffect(() => {
    setState({ loadProgress: progress / 100, loadStage: active ? 'Descargando geometría original… ' + (item ? item.split('/').pop() : '') : 'Preparando cinemática…' })
  }, [progress, active, item])
  return null
}

export default function App() {
  const [toolsOpen, setToolsOpen] = useState(false)
  const [K, setK] = useState(null)
  const [err, setErr] = useState(null)
  const quality = useStore((s) => s.quality)
  useEffect(() => installKeys(), [])
  useEffect(() => {
    fetch('./data/functions.json')
      .then((r) => (r.ok ? r.json() : null))
      .then((f) => {
        machine.functions = f ? f.functions : {}
      })
      .catch(() => {
        machine.functions = {}
      })
    fetch('./data/kinematics.json')
      .then((r) => {
        if (!r.ok) throw new Error('kinematics.json HTTP ' + r.status)
        return r.json()
      })
      .then(setK)
      .catch((e) => setErr(String(e)))
  }, [])
  if (err) return <div className="loading"><div className="loading-box">Error cargando datos: {err}</div></div>
  return (
    <>
      <Canvas
        shadows
        dpr={DPR[quality]}
        gl={{ antialias: true, powerPreference: 'high-performance', toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace }}
        camera={{ fov: 55, near: 0.03, far: 450, position: [12, 7, 14] }}
        onCreated={({ gl }) => {
          gl.toneMappingExposure = 1.05
          gl.localClippingEnabled = true
          gl.xr.enabled = true // WebXR (Meta Quest / Oculus)
        }}
      >
        <color attach="background" args={['#9fbad6']} />
        <fog attach="fog" args={['#b9cadb', 70, 260]} />
        <QualityManager />
        <DiagnosticsProbe />
        <Progress />
        {K && (
          <Suspense fallback={null}>
            <Bvh firstHitOnly>
              <Machine K={K} />
            </Bvh>
            <Bvh firstHitOnly>
              <World />
            </Bvh>
            <TwinLeaf />
            <NavSurface />
            <SecondChamberGate />
            <LeafProxies />
            <Studio />
            <Zones />
            <OriginLines />
            <CameraSystem />
            <XRSystem />
            <SystemsDriver />
            <Director K={K} />
            <MotionDriver />
          </Suspense>
        )}
      </Canvas>
      {toolsOpen ? <><HUD K={K} /><button className="delivery-return" onClick={() => setToolsOpen(false)}>Volver al recorrido</button></> : <DeliveryHUD onOpenTools={() => { setState({mainMenu:false,cameraMode:'inspection',uiCompact:false}); setToolsOpen(true) }} />}
    </>
  )
}
