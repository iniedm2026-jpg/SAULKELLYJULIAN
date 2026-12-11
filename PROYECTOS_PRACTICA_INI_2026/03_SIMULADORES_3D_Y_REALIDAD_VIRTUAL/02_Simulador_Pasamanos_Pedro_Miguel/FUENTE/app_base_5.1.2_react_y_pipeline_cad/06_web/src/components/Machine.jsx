// Machine.jsx - modelo ORIGINAL del pasamanos (GLB exportado desde Blender) + cinematica procedural.
import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import { xr } from '../xr/state'
import { Mechanism, armAngleDeg } from '../sim/kinematics'
import { motion, label as motionLabel } from '../sim/motion'
import { getState, setState, registerCommand } from '../sim/store'
import { upgradeMeshes, allPbrMaterials } from '../render/MaterialManager'
import { MeshBVH } from 'three-mesh-bvh'
import { miterPlaneFromCAD } from './Lock'
import { lod, loadLOD, updateMeshLOD, pixelsPerMeter, LOD_ERR_PX, lodThreshold } from '../render/LOD'

export const MODEL_URL = './models/pasamanos_simulator.glb'
const CM = 0.01
// LOD sin perder piezas: una pieza solo deja de DIBUJARSE cuando su diametro en pantalla es menor que este
// umbral (px); reaparece al acercarse. ULTRA: nunca. Ninguna pieza se elimina.
// esquina miter: holgura de cada extremo de barandal al eje de la esquina con el barandal extendido (5 cm entre hojas)
const CORNER_CLEAR = 0.025
// bloque final libre del tubo extremo (tapa y detalles: 10 cm; el resto del tubo es recto hasta el acople)
const CORNER_FREE_END = 0.15
export const LOD_PX = { BAJA: 1.5, MEDIA: 1.0, ALTA: 0.5, ULTRA: 0 }

export const GROUPS = {
  cilindro: { label: 'Cilindro', test: (u) => u.collection === 'CYLINDER' },
  pasamanos: { label: 'Pasamanos', test: (u) => u.collection === 'HANDRAIL' },
  brazo: { label: 'Brazos', test: (u) => u.collection === 'ARMS' },
  biela: { label: 'Bielas y eslabon', test: (u) => u.collection === 'LINKAGES' },
  frame: { label: 'Estructura', test: (u) => u.collection === 'FRAME' },
}

// datos compartidos con otros componentes (camaras, jugador, minimapa, panel)
export const machine = {
  ready: false,
  root: null,
  parts: [], // objetos de pieza (nodo con extras de Inventor)
  meshes: [], // mallas renderizables
  walkable: [], // mallas donde se puede pisar (estructura + escalera)
  solids: [], // mallas para colision del jugador
  bbox: new THREE.Box3(),
  anchors: {}, // puntos de interes (mundo)
  mech: null,
  state: null,
  kin: {},
  ranges: {},
  pick: null,
}

function partOf(o) {
  while (o && !(o.userData && o.userData.inventorKey)) o = o.parent
  return o
}

function worldCenter(o) {
  const b = new THREE.Box3().setFromObject(o)
  return b.isEmpty() ? o.getWorldPosition(new THREE.Vector3()) : b.getCenter(new THREE.Vector3())
}

export default function Machine({ K }) {
  const gltf = useGLTF(MODEL_URL, false, true)
  const { gl, camera } = useThree()
  const group = useRef()
  const mixer = useRef(null)
  const clipAction = useRef(null)
  const tUi = useRef(0)
  const tLod = useRef(0)

  const setup = useMemo(() => {
    const scene = gltf.scene
    const mech = new Mechanism(K)
    const kin = {}
    const parts = []
    const meshes = []
    const matCache = new Map()
    scene.traverse((o) => {
      if (o.name.startsWith('KIN_')) kin[o.userData.kinBody || o.name.slice(4)] = o
      if (o.userData && o.userData.inventorKey) parts.push(o)
      if (o.isMesh) {
        meshes.push(o)
        o.userData.origMaterial = o.material
        matCache.set(o.material.uuid, o.material)
      }
    })
    // posiciones de reposo de los pivotes (web = Inventor en metros: (0, v, u))
    for (const [body, node] of Object.entries(kin)) {
      const pv = mech.pivotOf(body)
      node.userData.rest = body === 'CYL_ROD' ? new THREE.Vector3(0, 0, 0) : new THREE.Vector3(0, pv[1] * CM, pv[0] * CM)
      node.rotation.set(0, 0, 0)
    }
    const d = new THREE.Vector3(0, mech.B0[1] - mech.A[1], mech.B0[0] - mech.A[0]).normalize()
    // materiales PBR industriales (MaterialManager): sustituyen al material exportado; la geometria no cambia
    scene.updateMatrixWorld(true)
    const pbrStats = upgradeMeshes(meshes, partOf)
    const materials = allPbrMaterials()
    void matCache
    return { scene, mech, kin, parts, meshes, materials, rodDir: d, pbrStats }
  }, [gltf, K])

  // aplicar una posicion del mecanismo
  const applyState = (st) => {
    const { mech, kin, rodDir } = setup
    for (const [body, node] of Object.entries(kin)) {
      const m = mech.bodyMotion(st, body)
      const rest = node.userData.rest
      if (body === 'CYL_ROD') {
        node.position.copy(rest).addScaledVector(rodDir, m.slide * CM)
        node.rotation.set(0, 0, 0)
        continue
      }
      node.position.set(rest.x, rest.y + m.t[1] * CM, rest.z + m.t[0] * CM)
      node.rotation.set(-m.a, 0, 0)
    }
    // v2: telescopio RIGIDO. La cinematica mantiene su guia (desfase perpendicular a la ranura ~0), asi que
    // no se deforma la geometria. Si un GLB antiguo trae la shape key 'flex_UHMW', se neutraliza.
    for (const t of mech.telescopes) {
      const o = setup.parts.find((p) => p.userData.inventorKey === t.key)
      if (!o) continue
      o.traverse((c) => {
        if (c.isMesh && c.morphTargetInfluences && c.morphTargetInfluences.length) c.morphTargetInfluences.fill(0)
      })
    }
  }

  // ---------------------------------------------------------------- encuentro de barandales en la esquina miter
  // Los tubos extremos del barandal (TUBO INOX MITER UP 4X2 BP TEST y su simetrico TEST_MIR1) miden lo mismo
  // (96 in, corte recto), pero la esquina miter es oblicua (26,6 grados): con el barandal extendido el interior
  // cruzaba el eje de la esquina y el exterior quedaba lejos. Se ajusta el LARGO de cada tubo extremo moviendo solo
  // su bloque final libre (tapa y detalles, sin piezas unidas) a lo largo del eje del tubo: la seccion, la tapa,
  // el acople y los pasadores no cambian. Objetivo: con el barandal extendido, el punto de cada tubo mas cercano al
  // eje de la esquina queda a CORNER_CLEAR de el (los dos lados equidistantes; misma holgura en ambas hojas).
  function adjustCornerRailEnds(scene, mech, parts) {
    const plane = miterPlaneFromCAD(parts)
    if (!plane) return null
    const n = plane.n
    mech._last = null
    const st = mech.solve(mech.cylFromMaster(1))
    if (!st) return null
    applyState(st)
    scene.updateMatrixWorld(true)
    const out = []
    const v = new THREE.Vector3()
    for (const [side, re] of [['interior', /MITER UP 4X2 BP TEST_MIR1:\d+$/], ['exterior', /MITER UP 4X2 BP TEST:\d+$/]]) {
      const part = parts.find((q) => re.test(q.userData.inventorName || ''))
      if (!part) continue
      const ms = []
      part.traverse((m) => m.isMesh && ms.push(m))
      let smax = -Infinity
      let zFree = Infinity
      for (const m of ms) {
        const P = m.geometry.attributes.position
        for (let i = 0; i < P.count; i++) {
          v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld)
          smax = Math.max(smax, v.dot(n) - plane.d)
          zFree = Math.min(zFree, v.z)
        }
      }
      // desplazamiento del extremo libre a lo largo del eje del tubo (Z del mundo): s cambia en n.z * dz
      const dz = (-CORNER_CLEAR - smax) / n.z
      for (const m of ms) {
        const g = m.geometry.clone()
        const P = g.attributes.position
        const pos = new Float32Array(P.count * 3)
        const inv = new THREE.Matrix4().copy(m.matrixWorld).invert()
        // desplazamiento mundial puro (0, 0, dz) expresado en el espacio local de la malla (incluye su escala)
        const dl = new THREE.Vector3(0, 0, dz).applyMatrix4(inv).sub(new THREE.Vector3().applyMatrix4(inv))
        let moved = 0
        for (let i = 0; i < P.count; i++) {
          v.set(P.getX(i), P.getY(i), P.getZ(i))
          const w = v.clone().applyMatrix4(m.matrixWorld)
          if (w.z < zFree + CORNER_FREE_END) {
            v.add(dl)
            moved++
          }
          pos[i * 3] = v.x
          pos[i * 3 + 1] = v.y
          pos[i * 3 + 2] = v.z
        }
        g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
        g.computeBoundingBox()
        g.computeBoundingSphere()
        if (m.geometry.boundsTree) g.boundsTree = new MeshBVH(g)
        m.geometry = g
        m.userData.radius = g.boundingSphere.radius * Math.max(...new THREE.Vector3().setFromMatrixScale(m.matrixWorld).toArray())
        out.push({ lado: side, pieza: part.userData.inventorName, verticesMovidos: moved })
      }
      part.userData.cornerLengthChange_m = -dz // positivo = mas largo
      out[out.length - 1].cambioLargo_m = +(-dz).toFixed(4)
      out[out.length - 1].ejeAntes_m = +(-smax).toFixed(4)
    }
    return { holguraAlEje_m: CORNER_CLEAR, separacionEntreHojas_m: 2 * CORNER_CLEAR, tubos: out }
  }

  // ---------------------------------------------------------------- inicializacion
  useEffect(() => {
    const { scene, mech, parts, meshes } = setup
    gl.localClippingEnabled = true
    machine.cornerAdjust = adjustCornerRailEnds(scene, mech, parts)
    // niveles de detalle precalculados de las mallas pesadas (no bloquea: la geometria original ya esta lista)
    if (!lod.done && !lod.loading) {
      lod.loading = true
      loadLOD(gltf)
    }
    // altura del barandal sobre la rejilla de la pasarela en los extremos del rango util
    const rail = parts.find((q) => /TUBO INOX 4X2X20 BP1:1$/.test(q.userData.inventorName || ''))
    const grid = parts.find((q) => /GRID BP:1$/.test(q.userData.inventorName || ''))
    if (rail && grid) {
      const h = {}
      for (const [k, em] of [['retraido', 0], ['extendido', 1], ['modelo', K.sim.e_model]]) {
        mech._last = null
        applyState(mech.solve(mech.cylFromMaster(em)))
        scene.updateMatrixWorld(true)
        h[k] = new THREE.Box3().setFromObject(rail).max.y - new THREE.Box3().setFromObject(grid).max.y
      }
      machine.railHeight = h
    }
    // pose del modelo original para medir centros y preparar el desarmado
    mech._last = null
    const st0 = mech.solve(mech.cylFromMaster(K.sim.e_model))
    applyState(st0)
    scene.updateMatrixWorld(true)
    machine.bbox.setFromObject(scene)
    const C = machine.bbox.getCenter(new THREE.Vector3())
    const byKey = {}
    parts.forEach((p) => (byKey[p.userData.inventorKey] = p))
    const isKin = (o) => o && o.name && o.name.startsWith('KIN_')
    for (const p of parts) {
      const u = p.userData
      u.restPos = p.position.clone()
      u.restQuat = p.quaternion.clone()
      const parent = p.parent
      const topLevel = !partOf(parent) || isKin(parent)
      const wc = worldCenter(p)
      const size = new THREE.Box3().setFromObject(p).getSize(new THREE.Vector3())
      u.size = size.length()
      u.isFastener = u.collection === 'FASTENERS'
      const pInv = new THREE.Matrix4().copy(parent.matrixWorld).invert()
      const toLocal = (vw) => vw.clone().applyMatrix3(new THREE.Matrix3().setFromMatrix4(pInv))
      // nivel 1: subensamblajes/ocurrencias de primer nivel, radial respecto al eje de la pasarela
      if (topLevel) {
        const dir = new THREE.Vector3(wc.x - C.x, (wc.y - C.y) * 0.8, 0)
        if (dir.length() < 0.05) dir.set(0, 1, 0)
        dir.normalize()
        const dist = u.inventorName && u.inventorName.startsWith('16522 -Miter') ? 0 : 0.35 + Math.min(0.9, 0.25 * u.size)
        u.explode1 = toLocal(dir.multiplyScalar(dist))
      }
      // nivel 2: piezas dentro de su subensamblaje
      const asm = partOf(parent)
      if (asm && !u.isFastener) {
        const ac = worldCenter(asm)
        const dir = wc.clone().sub(ac)
        if (dir.length() < 0.005) dir.set(0, 1, 0)
        dir.normalize()
        u.explode2 = toLocal(dir.multiplyScalar(0.08 + Math.min(0.6, 0.45 * u.size)))
      }
      // nivel 3: tornilleria -> giro + extraccion axial (desenroscado)
      if (u.isFastener) {
        const lb = new THREE.Box3()
        p.traverse((c) => {
          if (c.isMesh) {
            c.geometry.computeBoundingBox()
            lb.union(c.geometry.boundingBox)
          }
        })
        const s = lb.getSize(new THREE.Vector3())
        const axes = [s.x, s.y, s.z]
        const kind = u.partType
        const flat = kind === 'arandela' || kind === 'tuerca'
        const ai = flat ? axes.indexOf(Math.min(...axes)) : axes.indexOf(Math.max(...axes))
        const axis = new THREE.Vector3().setComponent(ai, 1)
        // sentido: alejarse del centro de la pieza padre
        const axW = axis.clone().applyQuaternion(p.getWorldQuaternion(new THREE.Quaternion()))
        const pc = asm ? worldCenter(asm) : C
        if (axW.dot(wc.clone().sub(pc)) < 0) axis.negate()
        u.fastAxis = axis
        u.fastLen = Math.max(0.03, Math.max(...axes) * 1.6)
      }
    }
    // mallas: sombras, grupos
    const walk = []
    const solids = []
    for (const m of meshes) {
      const p = partOf(m)
      const u = p ? p.userData : {}
      m.userData.part = p
      // radio en METROS (la geometria cuantizada con meshopt lleva la escala en el nodo)
      if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere()
      const ws = new THREE.Vector3()
      m.getWorldScale(ws)
      const r = m.geometry.boundingSphere.radius * Math.max(ws.x, ws.y, ws.z)
      m.userData.radius = r
      m.castShadow = r > 0.05
      m.receiveShadow = r > 0.15
      m.userData.small = r < 0.06
      // carga progresiva por prioridad: 0 estructura, 1 mecanismo movil, 2 cilindro, 3 componentes, 4 tornilleria
      m.userData.reveal = u.collection === 'FASTENERS' ? 4 : u.collection === 'CYLINDER' ? 2 : u.collection === 'FRAME' ? 0
        : (u.kinBody && u.kinBody !== 'FIXED') ? 1 : 3
      if (u.collection === 'FRAME' || u.partType === 'escalera_referencia') walk.push(m)
      if (u.collection !== 'FASTENERS') solids.push(m)
    }
    // anclas (puntos de interes)
    const anchorOf = (body) => {
      const n = setup.kin[body]
      return n ? n.getWorldPosition(new THREE.Vector3()) : C.clone()
    }
    machine.anchors = {
      center: C.clone(),
      cylinder: anchorOf('CYL_BODY'),
      shaft1: anchorOf('SHAFT1'),
      shaft2: anchorOf('SHAFT2'),
      link: anchorOf('LINK'),
      handrail: anchorOf('SEG_A_L'),
      stair: (() => {
        const s = parts.find((q) => q.userData.partType === 'escalera_referencia')
        return s ? worldCenter(s) : C.clone()
      })(),
      stairBox: (() => {
        const s = parts.find((q) => q.userData.partType === 'escalera_referencia')
        return s ? new THREE.Box3().setFromObject(s) : null
      })(),
      // union telescopica del lado L (telescopio UHMW-PE)
      telescope: (() => {
        const t = setup.mech.telescopes[0] && parts.find((q) => q.userData.inventorKey === setup.mech.telescopes[0].key)
        return t ? worldCenter(t) : null
      })(),
    }
    const rails = { L: new THREE.Box3(), R: new THREE.Box3() }
    parts.filter((q) => q.userData.collection === 'HANDRAIL' && /TUBO INOX/.test(q.userData.inventorName || '')).forEach((q) => {
      const b = new THREE.Box3().setFromObject(q)
      rails[b.getCenter(new THREE.Vector3()).x < 0 ? 'L' : 'R'].union(b)
    })
    machine.anchors.rails = rails
    machine.revealStage = -1
    machine.revealT = 0
    Object.assign(machine, { ready: true, root: scene, parts, meshes, walkable: walk, solids, mech, kin: setup.kin })
    machine.ranges = mech.ranges(120)
    // animacion horneada (clip): combinar los clips por nodo en uno solo
    if (gltf.animations && gltf.animations.length) {
      const tracks = gltf.animations.flatMap((a) => a.tracks)
      const dur = Math.max(...gltf.animations.map((a) => a.duration))
      const clip = new THREE.AnimationClip('PASAMANOS_Ciclo', dur, tracks)
      mixer.current = new THREE.AnimationMixer(scene)
      clipAction.current = mixer.current.clipAction(clip)
      clipAction.current.play()
      clipAction.current.paused = true
      machine.clipDuration = dur
    }
    // estadisticas (FASE 29)
    let tris = 0
    let verts = 0
    meshes.forEach((m) => {
      const g = m.geometry
      tris += g.index ? g.index.count / 3 : g.attributes.position.count / 3
      verts += g.attributes.position.count
    })
    const uniqueGeo = new Set(meshes.map((m) => m.geometry.uuid)).size
    setState({
      loaded: true,
      stats: { parts: parts.length, meshes: meshes.length, uniqueGeometries: uniqueGeo, triangles: Math.round(tris), vertices: verts, materials: setup.materials.length, pbr: setup.pbrStats },
    })
    motion.e = 1
    machine.pick = pick
    machine.mech = mech
    // pose sincrona (pruebas automaticas y diagnostico); el bucle de cada frame sigue usando motion.e
    machine.poseMaster = (em) => {
      motion.e = Math.max(0, Math.min(1, em))
      mech._last = null
      const st = mech.solve(mech.cylFromMaster(motion.e))
      if (st) {
        applyState(st)
        machine.state = st
        scene.updateMatrixWorld(true)
      }
      return st
    }
    registerCommand('pick', pick)
    registerCommand('selectPart', selectPart)
    registerCommand('clearSelection', () => selectPart(null))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [setup])

  // ---------------------------------------------------------------- seleccion
  const highlighted = useRef([])
  const hlMaterials = useRef(new Map())
  const hlMat = (m) => {
    let h = hlMaterials.current.get(m.uuid)
    if (!h) {
      h = m.clone()
      const orange = new THREE.Color('#ff8a00')
      if (h.color) h.color.lerp(orange, 0.7)
      h.emissive = orange
      h.emissiveIntensity = 0.45
      if (h.metalness !== undefined) h.metalness = Math.min(h.metalness, 0.25)
      if (h.roughness !== undefined) h.roughness = Math.max(h.roughness, 0.45)
      hlMaterials.current.set(m.uuid, h)
    }
    return h
  }
  const ghostMat = useMemo(() => new THREE.MeshBasicMaterial({ color: '#ff8a00', transparent: true, opacity: 0.32, depthTest: false, depthWrite: false }), [])
  const ghosts = useRef([])
  const clearHighlight = () => {
    highlighted.current.forEach((m) => {
      m.material = m.userData.displayMaterial || m.userData.origMaterial
    })
    highlighted.current = []
    machine.hasHighlight = false
    ghosts.current.forEach((g) => g.parent && g.parent.remove(g))
    ghosts.current = []
  }
  // silueta visible a traves de otras piezas (localizar piezas pequenas u ocultas)
  const addGhosts = (p) => {
    p.traverse((c) => {
      if (c.isMesh && !c.userData.isGhost) {
        const g = new THREE.Mesh(c.geometry, ghostMat)
        g.userData.isGhost = true
        g.renderOrder = 999
        g.raycast = () => {}
        c.add(g)
        ghosts.current.push(g)
      }
    })
  }
  const highlightObjects = (objs) => {
    clearHighlight()
    for (const o of objs) {
      o.traverse((c) => {
        if (c.isMesh) {
          c.material = hlMat(c.userData.displayMaterial || c.userData.origMaterial)
          highlighted.current.push(c)
          machine.hasHighlight = true
        }
      })
    }
  }
  // resaltar una lista de piezas (p. ej. la tornilleria que impide retirar una pieza en modo DESARME)
  registerCommand('highlightParts', (list) => {
    if (!list || !list.length) return clearHighlight()
    highlightObjects(list)
    list.forEach((p) => addGhosts(p))
  })
  registerCommand('highlightGroup', (test) => {
    if (!test) return clearHighlight()
    const objs = setup.parts.filter((p) => test(p.userData) && !(partOf(p.parent) && test(partOf(p.parent).userData)))
    highlightObjects(objs)
  })

  function describe(p) {
    if (!p) return null
    const u = p.userData
    const asm = partOf(p.parent)
    const body = u.kinBody || 'FIXED'
    const info = {
      id: u.internalId,
      name: u.inventorName,
      key: u.inventorKey,
      file: u.inventorFile,
      type: u.partTypeLabel || u.partType,
      collection: u.collection,
      description: u.description || '',
      subassembly: u.topAssembly,
      parent: asm ? asm.userData.inventorName : 'PasamanoMoves Assem BP V5',
      movable: body !== 'FIXED',
      body,
      joint: jointInfo(body),
      function: (machine.functions && machine.functions[u.inventorKey]) || null,
      material: u.materialClass || null,
    }
    return info
  }

  function jointInfo(body) {
    const mech = setup.mech
    const r = machine.ranges[body]
    const st = machine.state
    if (!st || body === 'FIXED') return { type: 'Fija (sin grados de libertad)', dof: 0 }
    const m = mech.bodyMotion(st, body)
    const deg = (x) => (x * 180) / Math.PI
    if (body === 'CYL_ROD') {
      const Lr = machine.ranges.CYL_ROD
      return {
        type: 'Prismatica (vastago del cilindro)', dof: 1, axis: 'eje del cilindro',
        current: st.L.toFixed(1) + ' cm (pasador a pasador)',
        min: Lr.min.toFixed(1) + ' cm', max: Lr.max.toFixed(1) + ' cm',
        percent: Math.round(((st.L - Lr.min) / (Lr.max - Lr.min)) * 100) + ' %',
        stroke: (mech.K.cylinder.stroke_cm || 0).toFixed(2) + ' cm (7.000 in, catalogo Parker)',
      }
    }
    if (body.startsWith('SEG_')) {
      const t = st.seg[body]
      return { type: 'Traslacion por paralelogramo (tramo de barandal)', dof: 1, axis: 'plano Y-Z',
        current: `Δvertical ${t[1].toFixed(1)} cm, Δhorizontal ${t[0].toFixed(1)} cm` }
    }
    if (body.startsWith('CW_')) return { type: 'Revoluta pendular (contrapeso colgante)', dof: 1, axis: 'X (pasador de 4 in)' }
    const typ = body === 'LINK' ? 'Eslabon (movimiento plano)' : body === 'CYL_BODY' ? 'Revoluta (camisa sobre pasador de apoyo)' : 'Revoluta'
    return {
      type: typ, dof: 1, axis: 'X (paralelo a los ejes medidos)',
      current: deg(m.a).toFixed(2) + '° respecto al modelo',
      min: r ? r.min.toFixed(2) + '°' : '-', max: r ? r.max.toFixed(2) + '°' : '-',
    }
  }

  function selectPart(p) {
    if (!p) {
      clearHighlight()
      setState({ selected: null })
      machine.selectedPart = null
      return
    }
    highlightObjects([p])
    addGhosts(p)
    machine.selectedPart = p
    machine.pickSeq = (machine.pickSeq || 0) + 1 // cada clic cuenta (lineas guia del desarme: render/OriginLines)
    setState({ selected: describe(p) })
  }

  function pick(raycaster) {
    raycaster.layers.enable(30) // mallas dibujadas por lotes (render/Batching.js)
    const vis = setup.meshes.filter((m) => m.visible && isVisibleChain(m))
    const hits = raycaster.intersectObjects(vis, false)
    for (const h of hits) {
      const p = partOf(h.object)
      if (p) {
        selectPart(p)
        return p
      }
    }
    selectPart(null)
    return null
  }

  // ---------------------------------------------------------------- visualizacion
  const xrayMats = useRef(new Map())
  const lastVis = useRef('')
  const applyDisplay = () => {
    const s = getState()
    const key = JSON.stringify([s.show, s.xray, s.isolate, s.clip, s.learning.active, machine.revealStage])
    if (key === lastVis.current) return
    lastVis.current = key
    const plane = machine.clipPlane || (machine.clipPlane = new THREE.Plane())
    const axis = { x: new THREE.Vector3(-1, 0, 0), y: new THREE.Vector3(0, -1, 0), z: new THREE.Vector3(0, 0, -1) }[s.clip.axis]
    plane.set(axis, s.clip.value)
    const planes = s.clip.enabled ? [plane] : []
    for (const m of setup.meshes) {
      const u = m.userData.part ? m.userData.part.userData : {}
      let vis = s.show[u.collection] !== false && (m.userData.reveal ?? 0) <= machine.revealStage
      if (s.isolate) {
        if (s.isolate.kind === 'part') {
          let q = m.userData.part
          let inside = false
          while (q) {
            if (q === s.isolate.value) inside = true
            q = partOf(q.parent)
          }
          vis = vis && inside
        } else if (s.isolate.kind === 'group') vis = vis && GROUPS[s.isolate.value].test(u)
      }
      m.userData.userVisible = vis
      m.visible = vis
      // rayos X: estructura exterior semitransparente
      let dm = m.userData.origMaterial
      if (s.xray && u.collection === 'FRAME') {
        let x = xrayMats.current.get(dm.uuid)
        if (!x) {
          x = dm.clone()
          x.transparent = true
          x.opacity = 0.14
          x.depthWrite = false
          xrayMats.current.set(dm.uuid, x)
        }
        dm = x
      }
      m.userData.displayMaterial = dm
      if (!highlighted.current.includes(m)) m.material = dm
    }
    const allMats = new Set([...setup.materials, ...xrayMats.current.values(), ...hlMaterials.current.values()])
    allMats.forEach((mt) => {
      mt.clippingPlanes = planes
      mt.clipShadows = true
      mt.needsUpdate = true
    })
  }

  function isVisibleChain(o) {
    while (o) {
      if (!o.visible) return false
      o = o.parent
    }
    return true
  }

  // ---------------------------------------------------------------- desarmado
  const ex = useRef({ f1: 0, f2: 0, f3: 0 })
  const exKey = useRef('')
  const applyExplode = (dt) => {
    const lvl = getState().explodeLevel
    const tgt = { f1: lvl >= 1 ? 1 : 0, f2: lvl >= 2 ? 1 : 0, f3: lvl >= 3 ? 1 : 0 }
    const e = ex.current
    const k = 1 - Math.exp(-dt * 2.6)
    let moving = false
    for (const f of ['f1', 'f2', 'f3']) {
      const nv = Math.abs(tgt[f] - e[f]) < 1e-3 ? tgt[f] : e[f] + (tgt[f] - e[f]) * k
      if (nv !== e[f]) moving = true
      e[f] = nv
    }
    const key = `${e.f1.toFixed(4)}_${e.f2.toFixed(4)}_${e.f3.toFixed(4)}`
    if (!moving && key === exKey.current) return
    exKey.current = key
    const ease = (x) => x * x * (3 - 2 * x)
    const f1 = ease(e.f1)
    const f2 = ease(e.f2)
    const f3 = ease(e.f3)
    for (const p of setup.parts) {
      const u = p.userData
      if (!u.restPos || u.userRemoved) continue // piezas retiradas a mano (modo DESARME): las mueve Interaction
      p.position.copy(u.restPos)
      if (u.explode1) p.position.addScaledVector(u.explode1, f1)
      if (u.explode2) p.position.addScaledVector(u.explode2, f2)
      p.quaternion.copy(u.restQuat)
      if (u.fastAxis) {
        const axP = u.fastAxis.clone().applyQuaternion(u.restQuat)
        p.position.addScaledVector(axP, u.fastLen * f3)
        const spin = new THREE.Quaternion().setFromAxisAngle(u.fastAxis, -f3 * Math.PI * 4)
        p.quaternion.multiply(spin)
      }
    }
    machine.exploded = e.f1 > 0.001 || e.f2 > 0.001 || e.f3 > 0.001
  }

  // ---------------------------------------------------------------- bucle
  useFrame((_, dtRaw) => {
    if (!machine.ready) return
    const dt = Math.min(dtRaw, 0.1)
    const s = getState()
    let st
    if (s.animMode === 'clip' && clipAction.current) {
      // clip horneado en Blender: el deslizador controla el tiempo del mixer (0 % = inicio, 100 % = 4 s = extendido)
      const t = motion.e * 4.0
      clipAction.current.time = Math.min(t, machine.clipDuration - 1e-3)
      mixer.current.update(0)
      setup.mech._last = null
      st = setup.mech.solve(setup.mech.cylFromMaster(motion.e))
    } else {
      st = setup.mech.solve(setup.mech.cylFromMaster(motion.e))
      if (st) applyState(st)
    }
    if (st) machine.state = st
    if (machine.revealStage < 4) {
      machine.revealT += dt
      if (machine.revealT > 0.3) {
        machine.revealT = 0
        machine.revealStage += 1
        const names = ['estructura', 'mecanismo móvil', 'cilindro', 'componentes', 'tornillería']
        setState({ loadStage: 'Carga progresiva: ' + names[machine.revealStage] })
      }
    }
    applyDisplay()
    applyExplode(dt)
    // LOD por distancia para piezas pequenas segun calidad (ULTRA: geometria completa siempre)
    tLod.current += dt
    if (tLod.current > 0.3) {
      tLod.current = 0
      const px = LOD_PX[s.quality] ?? 0
      const cp = camera.getWorldPosition(new THREE.Vector3()) // en VR la camara es hija del rig
      const wp = new THREE.Vector3()
      // pixeles por metro a 1 m de distancia (altura de la ventana / (2 tan(fov/2)))
      const k = gl.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad((camera.fov || 55) / 2)))
      let culled = 0
      // nivel de detalle de las mallas pesadas segun su error proyectado en pantalla
      if (lod.ready) {
        const thr = lodThreshold(s.quality, xr.standalone)
        const kk = pixelsPerMeter(camera, gl)
        let reduced = 0
        for (const m of setup.meshes) if (updateMeshLOD(m, cp, kk, thr) > 0) reduced++
        machine.lodReduced = reduced
      }
      for (const m of setup.meshes) {
        if (!m.userData.small) continue
        if (!px) {
          m.visible = m.userData.userVisible !== false
          continue
        }
        m.getWorldPosition(wp)
        const size = (2 * m.userData.radius * k) / Math.max(0.05, wp.distanceTo(cp))
        const show = size >= px
        if (!show) culled++
        m.visible = m.userData.userVisible !== false && show
      }
      machine.lodCulled = culled
    }
    tUi.current += dt
    if (tUi.current > 0.1 && st) {
      tUi.current = 0
      setState({
        ext: motion.e,
        motion: motionLabel(),
        cylLengthCm: st.L,
        arm1Deg: armAngleDeg(setup.mech, st, 'SEG_A_L'),
        arm2Deg: armAngleDeg(setup.mech, st, 'SEG_B_L'),
      })
      if (machine.selectedPart && s.selected && s.selected.movable) {
        setState({ selected: describe(machine.selectedPart) })
      }
    }
  })

  return (
    <group ref={group}>
      <primitive object={setup.scene} />
    </group>
  )
}

useGLTF.preload(MODEL_URL, false, true)
