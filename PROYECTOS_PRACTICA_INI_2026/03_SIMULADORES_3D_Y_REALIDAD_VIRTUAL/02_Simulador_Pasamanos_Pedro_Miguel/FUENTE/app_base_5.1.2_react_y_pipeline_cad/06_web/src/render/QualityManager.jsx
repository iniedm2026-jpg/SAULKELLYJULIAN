// QualityManager.jsx - PerformanceManager de render (NuevoPrompt HIGH-END PC / OPTIMIZACION QUEST 3).
// Perfiles BAJO / MEDIO / ALTO / ULTRA (claves internas BAJA/MEDIA/ALTA/ULTRA):
//   resolucion (dpr, en App), sombras (LockEnvironment), microdetalle PBR, barniz, desgaste de bordes,
//   filtrado anisotropico, distancia de render (niebla) y LOD por tamano en pantalla (Machine).
// En el visor autonomo (Quest Browser) se fuerza el sombreado ligero y sombras estaticas.
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { machine } from '../components/Machine'
import { interaction } from '../systems/Interaction'
import { getState } from '../sim/store'
import { batching, buildBatches, setBatchingActive, syncBatchVisibility } from './Batching'
import { lod } from './LOD'
import { leafLOD } from './LeafProxies'
import { useStore } from '../sim/store'
import { applyMaterialQuality } from './MaterialManager'
import { setAnisotropy } from './proceduralTextures'
import { xr } from '../xr/state'

export const QUALITY_LABEL = { BAJA: 'BAJO', MEDIA: 'MEDIO', ALTA: 'ALTO', ULTRA: 'ULTRA' }
export const PROFILE = {
  BAJA: { far: 130, aniso: 2, exposure: 1.0 },
  MEDIA: { far: 190, aniso: 4, exposure: 1.0 },
  ALTA: { far: 260, aniso: 8, exposure: 1.02 },
  ULTRA: { far: 400, aniso: 16, exposure: 1.02 },
}

export default function QualityManager() {
  const q = useStore((s) => s.quality)
  const xrOn = useStore((s) => s.xr)
  const { gl, scene, camera } = useThree()
  useEffect(() => {
    const p = PROFILE[q] || PROFILE.ALTA
    const standalone = xr.standalone
    applyMaterialQuality(q, standalone)
    setAnisotropy(Math.min(p.aniso, gl.capabilities.getMaxAnisotropy ? gl.capabilities.getMaxAnisotropy() : 1))
    if (scene.fog) {
      scene.fog.near = p.far * 0.28
      scene.fog.far = p.far
    }
    camera.far = 450
    camera.updateProjectionMatrix()
    gl.toneMappingExposure = p.exposure
  }, [q, xrOn, gl, scene, camera])

  // static batching de la estructura fija solo en estado "limpio" (sin seleccion, resaltado, desarme...)
  const t = useRef(0)
  useFrame((_, dt) => {
    t.current += dt
    if (t.current < 0.25) return
    t.current = 0
    if (!machine.ready || machine.revealStage < 4 || !machine.root || !lod.done) return
    if (!batching.built) buildBatches(machine.meshes, machine.root.parent || scene)
    const s = getState()
    const showAll = Object.values(s.show).every(Boolean)
    const clean = batching.enabled && s.explodeLevel === 0 && !machine.exploded && !s.xray && !s.isolate && !s.clip.enabled && !machine.selectedPart && !machine.hasHighlight && !interaction.inspecting && interaction.removed.size === 0 && showAll && !s.learning.active
    setBatchingActive(clean)
    leafLOD.clean = clean // la hoja original puede dibujarse combinada (render/LeafProxies)
    syncBatchVisibility()
  })
  return null
}
