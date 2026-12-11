// Diagnostics.jsx - DiagnosticsManager: mide FPS, tiempo de frame, draw calls y triangulos del renderer cada frame
// (lo muestran el panel de diagnostico de PC y el panel SISTEMA del menu VR).
import { useFrame, useThree } from '@react-three/fiber'

export const renderInfo = { fps: 0, frameMs: 0, frameMaxMs: 0, calls: 0, triangles: 0, programs: 0, textures: 0, frames: 0 }

let acc = 0
let n = 0
let maxMs = 0

export default function Diagnostics() {
  const { gl, scene, camera } = useThree()
  useFrame((_, dt) => {
    // acceso para las pruebas automatizadas (07_tests)
    if (window.__sim && window.__sim.three?.camera !== camera) window.__sim.three = { gl, scene, camera }
    acc += dt
    n++
    maxMs = Math.max(maxMs, dt * 1000)
    renderInfo.frames++
    renderInfo.calls = gl.info.render.calls
    renderInfo.triangles = gl.info.render.triangles
    if (acc >= 0.5) {
      renderInfo.fps = n / acc
      renderInfo.frameMs = (acc / n) * 1000
      renderInfo.frameMaxMs = maxMs
      renderInfo.programs = gl.info.programs ? gl.info.programs.length : 0
      renderInfo.textures = gl.info.memory.textures
      acc = 0
      n = 0
      maxMs = 0
    }
  })
  return null
}
