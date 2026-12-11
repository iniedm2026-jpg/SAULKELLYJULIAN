// Segundo juego de compuertas del canal paralelo. Reutiliza los cuerpos CAD agrupados y su cinemática.
// Tambien crea la HOJA ORIGINAL COMBINADA: la misma copia reflejada de nuevo (R), que dibuja la hoja original con
// pocas llamadas cuando no hay interaccion (render/LeafProxies decide cual version se ve).
import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { acceleratedRaycast } from 'three-mesh-bvh'
import { twin } from './TwinLeaf'
import { lock, parallelTransform, PARALLEL_OFFSET } from './Lock'
import { machine, LOD_PX } from './Machine'
import { world } from './World'
import { nav } from '../systems/NavSurface'
import { updateMeshLOD, LOD_ERR_PX, lodThreshold } from '../render/LOD'
import { getState, setState, useStore } from '../sim/store'
import { zones } from '../systems/Zones'
import { leafLOD } from '../render/LeafProxies'
import { xr } from '../xr/state'

export const secondGate = { ready: false, root: null, leaves: [], meshes: [], small: [], navMeshes: [], original: null, stats: null }

// T desplaza de una cámara a la otra en el marco de la esclusa, sin modificar el CAD fuente.
export function parallelGateTransform() {
  return parallelTransform()
}

function cloneLeaf(transform, name, key, collide = true) {
  const source = twin.root
  const clone = source.clone(true)
  clone.name = name
  clone.visible = true
  clone.matrixAutoUpdate = false
  const wrapper = new THREE.Group()
  wrapper.name = name + '_MARCO'
  wrapper.matrixAutoUpdate = false
  wrapper.matrix.copy(transform)
  wrapper.add(clone)
  const meshes = []
  clone.traverse((o) => {
    if (!o.isMesh) return
    // clone() serializa userData; los caches de Box3 se reconstruyen en gather(), sin objetos planos.
    delete o.userData._wbox
    o.userData.secondGate = collide
    o.userData.noCollide = !collide
    o.raycast = acceleratedRaycast
    meshes.push(o)
    if (o.userData.small) secondGate.small.push(o)
  })
  return { key, source, clone, wrapper, meshes }
}

export function buildSecondGate(scene) {
  if (secondGate.ready || !twin.ready || !nav.ready || !lock.ready || !world.colliders) return false
  const started = performance.now()
  const T = parallelGateTransform()
  const root = new THREE.Group()
  root.name = 'COMPUERTAS_CAMARA_PARALELA'
  const first = cloneLeaf(new THREE.Matrix4().multiplyMatrices(T, lock.R), 'PARALELA_HOJA_ORIGINAL', 'parA')
  const second = cloneLeaf(T, 'PARALELA_SEGUNDA_HOJA', 'parB')
  // hoja original combinada: R x (R N S) = N S. No colisiona (las piezas reales siguen en la capa oculta).
  const original = cloneLeaf(lock.R, 'HOJA_ORIGINAL_COMBINADA', 'original', false)
  original.wrapper.visible = false
  root.add(first.wrapper, second.wrapper, original.wrapper)
  secondGate.leaves = [first, second]
  secondGate.original = original
  secondGate.meshes = [...first.meshes, ...second.meshes]

  const navRoot = new THREE.Group()
  navRoot.name = 'APOYO_PARALELA'
  navRoot.matrixAutoUpdate = false
  navRoot.matrix.copy(T)
  for (const source of nav.meshes) {
    source.updateWorldMatrix(true, false)
    // Ambas superficies ya contienen su simetría en los vértices. T tiene determinante positivo.
    const mesh = new THREE.Mesh(source.geometry, source.material)
    mesh.name = 'PARALELA_' + source.name
    mesh.matrixAutoUpdate = false
    mesh.matrix.copy(source.matrixWorld)
    mesh.raycast = acceleratedRaycast
    mesh.userData = { nav: true, secondGate: true, noCollide: false }
    mesh.frustumCulled = false
    navRoot.add(mesh)
    secondGate.navMeshes.push({ source, mesh })
  }
  root.add(navRoot)
  root.updateMatrixWorld(true)
  scene.add(root)
  for (const mesh of [...secondGate.meshes, ...secondGate.navMeshes.map((p) => p.mesh)]) world.colliders.push(mesh)
  world.walkable.push(...secondGate.navMeshes.map((p) => p.mesh))
  secondGate.root = root
  secondGate.ready = true
  secondGate.stats = {
    leafMeshes: secondGate.meshes.length,
    navMeshes: secondGate.navMeshes.length,
    sharedGeometry: true,
    offsetLocalZ: PARALLEL_OFFSET(),
    transformDeterminant: T.determinant(),
    firstLeafDeterminant: first.wrapper.matrix.determinant(),
    ms: Math.round(performance.now() - started),
  }
  if (window.__sim) window.__sim.secondGate = secondGate
  setState({ secondGateReady: true })
  return true
}

export default function SecondChamberGate() {
  const { scene, camera, gl } = useThree()
  const twinReady = useStore((s) => s.twinReady)
  const lodTime = useRef(0)
  useEffect(() => {
    if (!twinReady) return
    let active = true
    let timer
    const attempt = () => {
      if (!active) return
      if (!buildSecondGate(scene)) timer = setTimeout(attempt, 200)
    }
    attempt()
    return () => {
      active = false
      clearTimeout(timer)
      if (secondGate.root) scene.remove(secondGate.root)
      const owned = new Set([...secondGate.meshes, ...secondGate.navMeshes.map((p) => p.mesh)])
      world.colliders = (world.colliders || []).filter((m) => !owned.has(m))
      world.walkable = (world.walkable || []).filter((m) => !owned.has(m))
      Object.assign(secondGate, { ready: false, root: null, leaves: [], meshes: [], small: [], navMeshes: [], original: null, stats: null })
    }
  }, [twinReady, scene])

  useFrame((_, dt) => {
    if (!secondGate.ready) return
    const s = getState()
    const M = leafLOD.mode
    const machineOn = !!machine.root?.visible
    const mrFull = xr.presenting && xr.mr && !(xr.mrScale > 1.5)
    const twinOn = machineOn && s.showTwin !== false && !s.isolate && !s.clip.enabled && !mrFull
    secondGate.root.visible = zones.showLeaves && s.envMode !== 'passthrough'
    for (const leaf of secondGate.leaves) leaf.wrapper.visible = twinOn && M[leaf.key] !== 'proxy'
    secondGate.original.wrapper.visible = machineOn && M.original === 'clone'
    if (!secondGate.root.visible) return
    for (const leaf of [...secondGate.leaves, secondGate.original]) {
      if (!leaf.wrapper.visible) continue
      // Los hijos directos son los nodos de cuerpo cinemático; sus vértices y BVH se comparten.
      for (let i = 0; i < leaf.source.children.length; i++) {
        const original = leaf.source.children[i]
        const copied = leaf.clone.children[i]
        if (!copied.matrix.equals(original.matrix)) {
          copied.matrix.copy(original.matrix)
          copied.matrixWorldNeedsUpdate = true
        }
        copied.visible = original.visible
      }
    }
    for (const pair of secondGate.navMeshes) pair.mesh.visible = pair.source.visible
    // La física consulta matrices en este mismo frame, antes de que se ejecute render().
    secondGate.root.updateMatrixWorld(true)
    lodTime.current += dt
    if (lodTime.current < 0.3) return
    lodTime.current = 0
    const threshold = LOD_PX[s.quality] ?? 0
    const cam = camera.getWorldPosition(new THREE.Vector3())
    const pixels = gl.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad((camera.fov || 55) / 2)))
    const sphere = new THREE.Sphere()
    for (const mesh of secondGate.small) {
      if (!threshold) { mesh.visible = true; continue }
      if (!mesh.parent?.parent?.parent?.visible) continue
      sphere.copy(mesh.geometry.boundingSphere).applyMatrix4(mesh.matrixWorld)
      const distance = Math.max(0.05, sphere.center.distanceTo(cam) - sphere.radius)
      mesh.visible = 2 * (mesh.userData.rMax || sphere.radius) * pixels / distance >= threshold
    }
    const thr = lodThreshold(s.quality, xr.standalone)
    for (const leaf of [...secondGate.leaves, secondGate.original]) {
      if (!leaf.wrapper.visible) continue
      for (const mesh of leaf.meshes) if (mesh.visible) updateMeshLOD(mesh, cam, pixels, thr)
    }
  })
  return null
}
