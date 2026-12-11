// XRSystem.jsx - XRController v2 (NuevoPrompt FASES 12-18): experiencia principal en Meta Quest 3 (WebXR/OpenXR del
// navegador del visor o de Quest Link). SIN dependencias externas (three.js WebXR + modelos procedurales).
//
//  - Sesion 'immersive-ar' (passthrough) si el visor la ofrece; si no, 'immersive-vr'. Espacio 'local-floor'.
//  - Seguimiento 6DOF real: cabeza (posicion + rotacion), mandos y MANOS (hand-tracking, modelo de esferas).
//  - INICIO antes de la simulacion: ENTORNO (nuevo escaneo / escaneo existente / sin escaneo) + AJUSTES (calidad,
//    altura, mano dominante, locomocion, passthrough / entorno virtual) + INICIAR SIMULACION.
//  - ROOM-SCALE: caminar fisicamente desplaza al personaje (con colision contra cada pieza); agacharse baja la
//    altura; acercarse acerca. Locomocion opcional: stick (continuo) o TELETRANSPORTE; giro por pasos o continuo;
//    vineta; velocidad configurable. Nada de movimientos automaticos de camara en VR.
//  - MIXED REALITY: colocar la maquina sobre una superficie (hit-test / planos del escaneo / suelo), rotar, ajustar,
//    confirmar y ANCLAR (anclas persistentes si el navegador las ofrece). Escala tecnica 1:1; maqueta 1:10 solo
//    como modo educativo explicito.
//  - Interaccion: RAYO (seleccionar, botones), AGARRE DIRECTO (acercar la mano y apretar el boton lateral o
//    pellizcar), INSPECCION (sacar pieza, girarla, DEVOLVER exacta), DESARME (desenroscar girando la muneca:
//    rotacion + traslacion axial; logica de montaje), pulsar FISICAMENTE los botones de la consola.
//  - Menu SIEMPRE accesible pero ergonomico: minimizado (⚙) o abierto, abajo a la derecha (lado dominante),
//    15-30° hacia abajo y 20-35° hacia el lado, con ZONA MUERTA angular y seguimiento suave.
//  - Vibracion sutil: agarrar, soltar/encajar, boton, tope mecanico, desenroscado.
import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { XRHandModelFactory } from 'three/examples/jsm/webxr/XRHandModelFactory.js'
import { CanvasPanel } from './panel'
import { xr, XR_MODES, XR_MODE_LABEL } from './state'
import { lock, mirrorPoint, toLock } from '../components/Lock'
import { nav, isNav } from '../systems/NavSurface'
import { drawLobby, drawMenu, drawMini, drawPlace, MENU_W, MENU_H, LOBBY_W, LOBBY_H, TOUR } from './xrUI'
import { machine } from '../components/Machine'
import { world } from '../components/World'
import { env } from '../components/LockEnvironment'
import { player } from '../components/CameraSystem'
import { getState, setState, registerCommand, run, toast } from '../sim/store'
import { motion, cmd, SPEEDS } from '../sim/motion'
import { PARAMS, resolveCapsule } from '../sim/physics'
import { loadPrefs, savePrefs } from '../systems/SaveManager'
import { interaction, setInteractionMode, removePart, canRemove, setRemovalProgress, removalOf, attachRemovedToHand, releaseFromHand, reassembleAll, startInspection, animateInspection, returnInspection } from '../systems/Interaction'
import { clearGuideSelection } from '../render/OriginLines'
import { sfx, unlockAudio, setVolume } from '../systems/AudioManager'
import { bus } from '../systems/SystemsDriver'
import { renderInfo } from '../systems/Diagnostics'

const FB_SCALE = { BAJA: 0.8, MEDIA: 1, ALTA: 1.2, ULTRA: 1.5 }
const DEAD = 0.18
const dz = (v) => (Math.abs(v || 0) < DEAD ? 0 : ((Math.abs(v) - DEAD) / (1 - DEAD)) * Math.sign(v))
const MENU_DEAD_DEG = 35 // zona muerta angular del menu
const MENU_SIDE_DEG = 28 // hacia el lado dominante
const MENU_DOWN_DEG = 22 // hacia abajo
const MENU_DIST = 0.72 // a distancia comoda de lectura (no pegado a la cara) y al alcance del rayo y la mano
const HELP = [
  ['Gatillo / pellizco', 'seleccionar pieza · pulsar botón'],
  ['Botón lateral', 'agarrar pieza (INSPECCIÓN / DESARME)'],
  ['Girar la muñeca', 'desenroscar (DESARME)'],
  ['Stick izquierdo', 'caminar · (teletransporte: empujar y soltar)'],
  ['Stick derecho', 'girar · 3ª persona: distancia'],
  ['A / B', 'saltar / agacharse'],
  ['X', 'abrir / minimizar el menú'],
  ['Y', 'cambiar modo 1ª · 3ª · vuelo'],
]

export default function XRSystem() {
  const { gl, camera, scene } = useThree()
  const rig = useMemo(() => {
    const g = new THREE.Group()
    g.name = 'XR_RIG'
    return g
  }, [])
  const rc = useMemo(() => {
    const r = new THREE.Raycaster()
    r.firstHitOnly = true
    r.layers.enable(30) // mallas agrupadas por lotes (render/Batching.js)
    return r
  }, [])
  const prefs = useRef(loadPrefs())
  const ui = useRef({ phase: 'off', menuOpen: false, tab: 'mech', dirty: true, t: 0, hudKey: '', helpShown: false, menuYaw: null, menuPos: null })
  const mr = useRef({ active: false, phase: 'place', H: new THREE.Vector3(), yaw: 0, k: 1, anchor: null, hitSources: {}, planes: [], meshes: 0, placed: false })
  const lobby = useRef({ scan: 'none', heightMode: 'real', scanInfo: '' })

  // ------------------------------------------------------------------ paneles
  const P = useMemo(() => {
    const lobbyP = new CanvasPanel(LOBBY_W, LOBBY_H, 0.78)
    const menuP = new CanvasPanel(MENU_W, MENU_H, 0.48) // mismo tamano angular que antes a 0,6 m
    const miniP = new CanvasPanel(200, 200, 0.075)
    const placeP = new CanvasPanel(900, 560, 0.46)
    const hud = new CanvasPanel(1000, 300, 0.52)
    for (const p of [lobbyP, menuP, miniP, placeP]) {
      p.mesh.visible = false
      rig.add(p.mesh)
    }
    hud.mesh.visible = false
    hud.mesh.renderOrder = 1004
    return { lobbyP, menuP, miniP, placeP, hud }
  }, [rig])

  // efectos de confort / caida, reticula de colocacion, arco de teletransporte, planos detectados
  const fx = useMemo(() => {
    const c = document.createElement('canvas')
    c.width = c.height = 256
    const g = c.getContext('2d')
    const grd = g.createRadialGradient(128, 128, 40, 128, 128, 128)
    grd.addColorStop(0, 'rgba(0,0,0,0)')
    grd.addColorStop(0.55, 'rgba(0,0,0,0)')
    grd.addColorStop(1, 'rgba(0,0,0,1)')
    g.fillStyle = grd
    g.fillRect(0, 0, 256, 256)
    const vig = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.62), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false }))
    vig.position.set(0, 0, -0.16)
    vig.renderOrder = 1001
    vig.visible = false
    const flash = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 12), new THREE.MeshBasicMaterial({ color: '#d8231f', transparent: true, opacity: 0, side: THREE.BackSide, depthTest: false, depthWrite: false, toneMapped: false }))
    flash.renderOrder = 1002
    flash.visible = false
    const reticle = new THREE.Mesh(new THREE.RingGeometry(0.16, 0.2, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#39d98a', transparent: true, opacity: 0.9, depthTest: false, toneMapped: false }))
    reticle.renderOrder = 1003
    reticle.visible = false
    rig.add(reticle)
    const arcGeo = new THREE.BufferGeometry().setFromPoints(Array.from({ length: 40 }, () => new THREE.Vector3()))
    const arc = new THREE.Line(arcGeo, new THREE.LineBasicMaterial({ color: '#6fd3ff', transparent: true, opacity: 0.9, toneMapped: false }))
    arc.frustumCulled = false
    arc.visible = false
    scene.add(arc)
    const tpRing = new THREE.Mesh(new THREE.RingGeometry(0.22, 0.28, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#6fd3ff', transparent: true, opacity: 0.85, toneMapped: false }))
    tpRing.visible = false
    scene.add(tpRing)
    const planes = new THREE.Group()
    planes.visible = false
    rig.add(planes)
    return { vig, flash, reticle, arc, tpRing, planes, vigLevel: 0 }
  }, [rig, scene])

  // ------------------------------------------------------------------ mandos y manos
  const ctrls = useMemo(() => {
    const handFactory = new XRHandModelFactory()
    return [0, 1].map((i) => {
      const c = gl.xr.getController(i)
      const grip = gl.xr.getControllerGrip(i)
      const hand = gl.xr.getHand(i)
      hand.add(handFactory.createHandModel(hand, 'spheres'))
      const laser = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(0, 0, -1)]), new THREE.LineBasicMaterial({ color: '#ffb347', transparent: true, opacity: 0.85, toneMapped: false }))
      laser.raycast = () => {}
      laser.visible = false
      c.add(laser)
      const dot = new THREE.Mesh(new THREE.SphereGeometry(0.009, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffffff', toneMapped: false, depthTest: false }))
      dot.renderOrder = 1003
      dot.raycast = () => {}
      dot.visible = false
      c.add(dot)
      const model = controllerModel()
      grip.add(model)
      return { i, c, grip, hand, laser, dot, model, src: null, handed: null, isHand: false, prev: [], len: 6, partT: 0, hover: null, hold: null, lastPoke: 0 }
    })
  }, [gl])
  const byHand = (h) => ctrls.find((k) => k.handed === h)
  const dominant = () => byHand(prefs.current.hand) || byHand('right') || ctrls[0]

  useEffect(() => {
    scene.add(rig)
    xr.rig = rig
    xr.menu = P.menuP
    xr.lobbyPanel = P.lobbyP
    xr.placePanel = P.placeP
    xr.miniPanel = P.miniP
    xr.ctrls = ctrls
    xr.hand = prefs.current.hand
    ctrls.forEach((k) => {
      rig.add(k.c)
      rig.add(k.grip)
      rig.add(k.hand)
      k.c.addEventListener('connected', (e) => {
        k.src = e.data
        k.handed = e.data.handedness
        k.isHand = !!e.data.hand
        k.laser.visible = e.data.targetRayMode === 'tracked-pointer'
        k.dot.visible = k.laser.visible
        k.model.visible = !k.isHand
        k.laser.material.color.set(k.handed === prefs.current.hand ? '#ffb347' : '#6fb7ff')
      })
      k.c.addEventListener('disconnected', () => {
        release(k)
        k.src = null
        k.handed = null
        k.laser.visible = false
        k.dot.visible = false
      })
      k.c.addEventListener('selectstart', () => onSelect(k))
      k.c.addEventListener('selectend', () => k.isHand && release(k))
      k.c.addEventListener('squeezestart', () => grab(k))
      k.c.addEventListener('squeezeend', () => release(k))
    })
    const onEv = (ev) => {
      if (!xr.presenting) return
      if (ev.type === 'endstop') ctrls.forEach((k) => haptic(k, 0.35, 70))
    }
    bus.listeners.add(onEv)
    return () => {
      bus.listeners.delete(onEv)
      scene.remove(rig)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, rig, ctrls])

  // ------------------------------------------------------------------ soporte / entrar / salir
  useEffect(() => {
    const check = async () => {
      let vr = false
      let ar = false
      try {
        vr = !!(navigator.xr && (await navigator.xr.isSessionSupported('immersive-vr')))
        ar = !!(navigator.xr && (await navigator.xr.isSessionSupported('immersive-ar')))
      } catch (e) {
        /* sin WebXR */
      }
      xr.arSupported = ar
      setState({ xrSupported: vr || ar })
    }
    check()
    if (navigator.xr && navigator.xr.addEventListener) navigator.xr.addEventListener('devicechange', check)
    return () => navigator.xr && navigator.xr.removeEventListener && navigator.xr.removeEventListener('devicechange', check)
  }, [])

  async function enterVR() {
    if (xr.presenting) return
    if (!navigator.xr) {
      toast('Este navegador no ofrece WebXR. Usa la app del visor, Quest Link / Air Link con Edge o Chrome, o el navegador del Quest.', 7000)
      return
    }
    let vr = false
    let ar = false
    try {
      ar = await navigator.xr.isSessionSupported('immersive-ar')
      vr = await navigator.xr.isSessionSupported('immersive-vr')
    } catch (e) {
      /* nada */
    }
    if (!vr && !ar) {
      toast('No se detecta ningún visor. Enciende el Quest y usa su navegador (app del visor) o activa Quest Link / Air Link.', 7000)
      return
    }
    unlockAudio()
    const mode = ar ? 'immersive-ar' : 'immersive-vr'
    try {
      const session = await navigator.xr.requestSession(mode, { optionalFeatures: ['local-floor', 'bounded-floor', 'hand-tracking', 'hit-test', 'anchors', 'plane-detection', 'mesh-detection'] })
      xr.sessionMode = mode
      let type = 'local-floor'
      try {
        await session.requestReferenceSpace('local-floor')
      } catch (e) {
        type = 'local'
      }
      xr.floorType = type
      gl.xr.setReferenceSpaceType(type)
      const q = getState().quality
      gl.xr.setFramebufferScaleFactor(xr.standalone ? Math.min(1, FB_SCALE[q] || 1) : FB_SCALE[q] || 1)
      await gl.xr.setSession(session)
      if (gl.xr.setFoveation) gl.xr.setFoveation(xr.standalone ? 1 : 0.4)
    } catch (e) {
      toast('No se pudo iniciar la sesión inmersiva: ' + (e && e.message ? e.message : e), 6000)
    }
  }

  function exitVR() {
    const s = gl.xr.getSession()
    if (s) s.end()
  }

  const bgRef = useRef(null)
  function setPassthrough(on) {
    const pt = on && xr.canPassthrough
    setState({ envMode: pt ? 'passthrough' : 'virtual' })
    if (world.root) world.root.visible = !pt // plataforma, escaleras, consola y esclusa
    if (env.group) env.group.visible = !pt
    if (env.sky) env.sky.visible = !pt
    if (world.panel) world.panel.visible = !pt
    if (pt) {
      if (bgRef.current === null) bgRef.current = scene.background
      scene.background = null
      gl.setClearAlpha(0)
    } else {
      if (bgRef.current !== null) scene.background = bgRef.current
      bgRef.current = null
      gl.setClearAlpha(1)
    }
    return pt
  }

  function showScene(on) {
    if (machine.root) machine.root.visible = on
    if (!on) {
      if (world.root) world.root.visible = false
      if (env.group) env.group.visible = false
      if (env.sky) env.sky.visible = false
      if (world.panel) world.panel.visible = false
    }
  }

  useEffect(() => {
    const onStart = () => {
      const session = gl.xr.getSession()
      xr.session = session
      xr.presenting = true
      xr.stats = { frames: 0, selects: 0, turns: 0, grabs: 0, pokes: 0, teleports: 0, started: Date.now() }
      xr.canPassthrough = xr.sessionMode === 'immersive-ar' && session.environmentBlendMode !== 'opaque'
      const feats = session.enabledFeatures || []
      xr.features = feats
      xr.canHitTest = xr.sessionMode === 'immersive-ar' && (feats.length === 0 || feats.includes('hit-test'))
      xr.canAnchors = feats.includes('anchors') || typeof session.restorePersistentAnchor === 'function'
      xr.canScene = feats.includes('plane-detection') || feats.includes('mesh-detection')
      xr.canRoomCapture = typeof session.initiateRoomCapture === 'function'
      const f = new THREE.Vector3()
      camera.getWorldDirection(f)
      xr.rigYaw = getState().cameraMode === 'inspection' ? Math.atan2(-f.x, -f.z) : player.yaw
      xr.heightOffset = (xr.floorType === 'local' ? 1.6 : 0) + (prefs.current.heightOffset || 0)
      xr.rigY = null
      xr.followInit = false
      xr.crouchToggle = false
      xr.anchorFoot = null
      const camWorld = camera.position.clone()
      rig.position.set(camWorld.x, camWorld.y - 1.6, camWorld.z)
      rig.rotation.set(0, xr.rigYaw, 0)
      rig.scale.setScalar(1)
      rig.add(camera)
      camera.position.set(0, 1.6, 0)
      camera.quaternion.identity()
      camera.add(fx.vig)
      camera.add(fx.flash)
      camera.add(P.hud.mesh)
      P.hud.mesh.position.set(0, -0.24, -0.9)
      if (getState().cameraMode === 'second' || getState().cameraMode === 'free') run('setMode', 'first')
      // INICIO: pantalla limpia antes de la simulacion
      ui.current.phase = 'lobby'
      ui.current.placeLobby = true
      ui.current.menuOpen = false
      ui.current.dirty = true
      lobby.current.scan = prefs.current.scan || 'none'
      showScene(false)
      if (xr.canPassthrough) setPassthrough(true)
      else {
        bgRef.current = scene.background
        scene.background = new THREE.Color('#0b1118')
      }
      if (xr.standalone) {
        gl.shadowMap.autoUpdate = false
        gl.shadowMap.needsUpdate = true
      }
      setState({ xr: true, uiCompact: true, panelOpen: false, mainMenu: false })
      mr.current = { active: false, phase: 'place', H: new THREE.Vector3(), yaw: 0, k: prefs.current.mrScale === 0.1 ? 10 : 1, anchor: null, hitSources: {}, planes: [], meshes: 0, placed: false }
    }
    const onEnd = () => {
      camera.updateMatrixWorld()
      const p = new THREE.Vector3()
      const q = new THREE.Quaternion()
      camera.matrixWorld.decompose(p, q, new THREE.Vector3())
      camera.remove(fx.vig)
      camera.remove(fx.flash)
      camera.remove(P.hud.mesh)
      rig.remove(camera)
      rig.scale.setScalar(1)
      camera.position.copy(p)
      camera.quaternion.copy(q)
      camera.scale.set(1, 1, 1)
      camera.updateMatrixWorld()
      const e = new THREE.Euler().setFromQuaternion(q, 'YXZ')
      player.yaw = e.y
      player.pitch = THREE.MathUtils.clamp(e.x, -1.3, 1.3)
      ctrls.forEach((k) => release(k))
      xr.presenting = false
      xr.session = null
      xr.input = null
      xr.mr = false
      ui.current.phase = 'off'
      for (const p2 of [P.menuP, P.miniP, P.lobbyP, P.placeP]) p2.mesh.visible = false
      fx.reticle.visible = false
      fx.arc.visible = false
      fx.tpRing.visible = false
      fx.planes.visible = false
      showScene(true)
      setPassthrough(false)
      if (bgRef.current !== null) scene.background = bgRef.current
      bgRef.current = null
      gl.setClearAlpha(1)
      gl.shadowMap.autoUpdate = true
      setState({ xr: false })
      toast('Has salido del modo VR / MR')
    }
    gl.xr.addEventListener('sessionstart', onStart)
    gl.xr.addEventListener('sessionend', onEnd)
    return () => {
      gl.xr.removeEventListener('sessionstart', onStart)
      gl.xr.removeEventListener('sessionend', onEnd)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, camera])

  // ------------------------------------------------------------------ inicio de la simulacion
  async function lobbyStart() {
    const L = lobby.current
    savePrefs({ scan: L.scan, env: getState().envMode })
    ui.current.phase = 'sim'
    P.lobbyP.mesh.visible = false
    showScene(true)
    const pt = getState().envMode === 'passthrough' && xr.canPassthrough
    setPassthrough(pt)
    if (pt) {
      await startMR(L.scan !== 'new')
    } else {
      xr.mr = false
      mr.current.active = false
      rig.scale.setScalar(1)
      if (getState().cameraMode === 'inspection') run('setMode', 'first')
      xr.rigY = null
      xr.anchorFoot = null
    }
    ui.current.menuOpen = false
    ui.current.dirty = true
    toast(pt ? 'MIXED REALITY: coloca la máquina en tu habitación' : 'Simulación iniciada · X: menú · stick: caminar · botón lateral: agarrar', 4000)
  }

  // ------------------------------------------------------------------ MIXED REALITY
  async function startMR(tryRestore) {
    const M = mr.current
    xr.mr = true
    M.active = true
    M.phase = 'place'
    M.placed = false
    xr.input = null
    run('setMode', 'inspection')
    const session = xr.session
    // hit-test desde el rayo de cada mando (si el navegador lo ofrece)
    if (xr.canHitTest && session && session.requestHitTestSource) {
      for (const k of ctrls) {
        if (!k.src) continue
        try {
          M.hitSources[k.handed] = await session.requestHitTestSource({ space: k.src.targetRaySpace })
        } catch (e) {
          /* sin hit-test */
        }
      }
    }
    // restaurar la ultima colocacion anclada
    const pr = prefs.current
    if (tryRestore && pr.mrAnchor && session && typeof session.restorePersistentAnchor === 'function') {
      try {
        M.anchor = await session.restorePersistentAnchor(pr.mrAnchor)
        M.k = pr.mrPlacement && pr.mrPlacement.k ? pr.mrPlacement.k : 1
        M.phase = 'anchored'
        M.placed = true
        toast('Colocación anterior restaurada (ancla espacial)', 3000)
      } catch (e) {
        M.anchor = null
      }
    } else if (tryRestore && pr.mrPlacement) {
      M.H.fromArray(pr.mrPlacement.H)
      M.yaw = pr.mrPlacement.yaw
      M.k = pr.mrPlacement.k || 1
      M.phase = 'adjust'
      M.placed = true
    }
    ui.current.placeNext = true
  }

  function composeRig() {
    // mundo = T(W0) * Ry(yaw) * S(k) * T(-H): el punto H de la habitacion coincide con la base de la maquina
    const M = mr.current
    const bb = machine.bbox
    const W0 = new THREE.Vector3((bb.min.x + bb.max.x) / 2, bb.min.y, (bb.min.z + bb.max.z) / 2)
    // FINAL2: la MAQUETA 1:10 muestra la compuerta completa (dos hojas): se centra en el encuentro miter
    if (M.k === 10 && lock.ready) W0.lerp(mirrorPoint(W0), 0.5).setY(bb.min.y)
    xr.mrScale = M.k
    const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), M.yaw)
    const Hs = M.H.clone().multiplyScalar(M.k).applyQuaternion(q)
    rig.position.copy(W0).sub(Hs)
    rig.quaternion.copy(q)
    rig.scale.setScalar(M.k)
    xr.rigYaw = M.yaw
  }

  async function confirmPlacement() {
    const M = mr.current
    M.phase = 'anchored'
    M.placed = true
    fx.reticle.visible = false
    fx.planes.visible = false
    const saveP = { H: M.H.toArray(), yaw: M.yaw, k: M.k }
    savePrefs({ mrPlacement: saveP, mrScale: M.k === 10 ? 0.1 : 1 })
    // el ancla debe crearse DENTRO del callback del XRFrame (se pide en el siguiente frame XR)
    const req = await new Promise((res) => (M.waitFrame = res))
    if (req) {
      try {
        const a = await req
        M.anchor = a
        if (a && a.requestPersistentHandle) {
          const uuid = await a.requestPersistentHandle()
          savePrefs({ mrAnchor: uuid })
        }
        toast('Máquina anclada en tu habitación', 2500)
      } catch (e) {
        xr.stats.anchorError = String(e && e.message ? e.message : e)
        toast('Colocación guardada (el navegador no ofrece anclas espaciales)', 3000)
      }
    } else toast('Colocación confirmada (sin anclas espaciales en este navegador)', 2500)
    ctrls.forEach((k) => haptic(k, 0.4, 60))
  }

  // ------------------------------------------------------------------ acciones (menu / inicio / colocacion)
  const setModeXR = (m) => {
    if (xr.mr) return toast('En Mixed Reality caminas por tu habitación (sin locomoción artificial)')
    if (getState().cameraMode === m) return
    xr.followInit = false
    xr.rigY = null
    xr.anchorFoot = null
    run('setMode', m)
    ui.current.dirty = true
  }
  const A = useMemo(() => {
    const quality = (k) => {
      setState({ quality: k })
      savePrefs({ quality: k })
    }
    const vol = (d) => {
      const v = THREE.MathUtils.clamp(getState().volume + d, 0, 1)
      setState({ volume: v })
      savePrefs({ volume: v })
      setVolume(v, getState().muted)
    }
    return {
      // inicio
      scan_new: async () => {
        lobby.current.scan = 'new'
        const s = xr.session
        if (s && typeof s.initiateRoomCapture === 'function') {
          try {
            await s.initiateRoomCapture()
            toast('Escaneo del entorno actualizado', 2500)
          } catch (e) {
            toast('El escaneo no se completó: ' + (e && e.message ? e.message : e), 3500)
          }
        } else toast('Este navegador no permite iniciar el escaneo desde la app: usa Ajustes del visor → Entorno físico → Configuración del espacio. Se usará hit-test / suelo.', 6000)
      },
      scan_existing: () => {
        lobby.current.scan = 'existing'
        if (!xr.canScene) toast('No hay datos espaciales disponibles en esta sesión: se usará hit-test / suelo', 3500)
      },
      scan_none: () => (lobby.current.scan = 'none'),
      quality,
      h_real: () => {
        lobby.current.heightMode = 'real'
        xr.heightOffset = xr.floorType === 'local' ? 1.6 : 0
        savePrefs({ heightOffset: 0 })
      },
      h_fit: () => {
        lobby.current.heightMode = 'fit'
        xr.heightOffset = 1.65 - camera.position.y
        savePrefs({ heightOffset: xr.heightOffset })
        toast('Ojos a 1,65 m sobre el suelo virtual')
      },
      h_up: () => {
        xr.heightOffset += 0.05
        savePrefs({ heightOffset: xr.heightOffset })
      },
      h_down: () => {
        xr.heightOffset -= 0.05
        savePrefs({ heightOffset: xr.heightOffset })
      },
      hand: (h) => {
        prefs.current = savePrefs({ hand: h })
        xr.hand = h
        ctrls.forEach((k) => k.laser.material.color.set(k.handed === h ? '#ffb347' : '#6fb7ff'))
      },
      locomotion: (l) => (prefs.current = savePrefs({ locomotion: l })),
      envMode: (m) => {
        if (m === 'passthrough' && !xr.canPassthrough) return toast('Passthrough no disponible (sesión VR o navegador sin Mixed Reality)', 3000)
        setPassthrough(m === 'passthrough')
      },
      lobby_start: () => lobbyStart(),
      // mecanismo
      extend: () => cmd.extend(),
      retract: () => cmd.retract(),
      stop: () => cmd.stop(),
      continue: () => cmd.continue(),
      reset: () => cmd.reset(),
      demo: () => (getState().demo.active ? run('demoStop') : run('demoStart')),
      auto: () => cmd.start(),
      manual: () => cmd.manual(),
      slower: () => {
        const i = Math.max(0, SPEEDS.indexOf(motion.speed) - 1)
        cmd.setSpeed(SPEEDS[i])
        setState({ speed: SPEEDS[i] })
      },
      faster: () => {
        const i = Math.min(SPEEDS.length - 1, SPEEDS.indexOf(motion.speed) + 1)
        cmd.setSpeed(SPEEDS[i])
        setState({ speed: SPEEDS[i] })
      },
      // inspeccion / desarme
      im: (m) => setInteractionMode(m),
      inspect: () => {
        const p = machine.selectedPart
        if (!p) return toast('Selecciona primero una pieza con el rayo (gatillo)')
        run('clearSelection')
        const piv = startInspection(p, scene, 0.28)
        if (!piv) return
        // copia ampliada frente al usuario (a la altura del pecho)
        camera.updateMatrixWorld()
        const head = new THREE.Vector3().setFromMatrixPosition(camera.matrixWorld)
        const fw = new THREE.Vector3(0, 0, -1).transformDirection(camera.matrixWorld)
        fw.y = 0
        fw.normalize()
        const k = rig.scale.x
        const pos = head.addScaledVector(fw, 0.45 * k)
        pos.y -= 0.12 * k
        const mag = piv.userData.magnify * k
        animateInspection(pos, piv.quaternion.clone(), new THREE.Vector3(mag, mag, mag), 0.7)
        toast('Inspección: agarra la pieza con el botón lateral para girarla · DEVOLVER PIEZA al terminar', 3500)
      },
      returnPart: () => {
        returnInspection()
        ctrls.forEach((k) => haptic(k, 0.3, 50))
      },
      explode: () => setState({ explodeLevel: Math.min(3, getState().explodeLevel + 1) }),
      lines: () => {
        const sel = getState().guideLines !== 'selected'
        setState({ guideLines: sel ? 'selected' : 'all' })
        toast(sel ? 'LÍNEAS: solo las de las piezas que selecciones (gatillo sobre la pieza; otra vez la quita)' : 'LÍNEAS: todas', 3200)
      },
      linesClear: () => clearGuideSelection(),
      assemble: () => {
        reassembleAll()
        setState({ explodeLevel: 0 })
      },
      xray: () => setState({ xray: !getState().xray }),
      clip: () => {
        const c = getState().clip
        setState({ clip: { ...c, enabled: !c.enabled } })
        if (!c.enabled) toast('CORTE: stick derecho ↑/↓ mueve el plano de sección', 3000)
      },
      // vista
      center: () => {
        xr.followInit = false
        xr.rigY = null
        xr.anchorFoot = null
        if (xr.mr) return
        if (getState().cameraMode === 'inspection') {
          const a = machine.anchors.center
          rig.position.set(a.x + 4, a.y - 0.4, a.z)
          xr.rigYaw = Math.PI / 2
        } else run('respawn')
      },
      mode: (m) => setModeXR(m),
      scale: (s) => {
        if (!xr.mr) return toast('La maqueta 1:10 solo está disponible en Mixed Reality (escala real en el entorno virtual)', 3000)
        mr.current.k = s === 1 ? 1 : 10
        savePrefs({ mrScale: s })
      },
      light: (k) => env.setLighting && env.setLighting(k),
      // entorno
      togglePassthrough: async () => {
        if (!xr.canPassthrough) return toast('Passthrough no disponible en esta sesión', 2500)
        const on = getState().envMode !== 'passthrough'
        setPassthrough(on)
        if (on) await startMR(true)
        else {
          xr.mr = false
          mr.current.active = false
          rig.scale.setScalar(1)
          xr.anchorFoot = null
          xr.rigY = null
          run('setMode', 'first')
        }
      },
      rescan: async () => {
        const s = xr.session
        if (s && typeof s.initiateRoomCapture === 'function') {
          try {
            await s.initiateRoomCapture()
            toast('Entorno reescaneado', 2500)
          } catch (e) {
            toast('Reescaneo cancelado', 2000)
          }
        } else toast('El navegador no permite reescanear desde la app (Ajustes del visor → Entorno físico)', 4000)
      },
      reposition: () => {
        if (!xr.mr) return toast('REPOSICIONAR: activa primero PASSTHROUGH (Mixed Reality)', 3000)
        mr.current.phase = 'place'
        ui.current.placeNext = true
      },
      // sistema
      volDown: () => vol(-0.1),
      volUp: () => vol(0.1),
      mute: () => {
        const m = !getState().muted
        setState({ muted: m })
        savePrefs({ muted: m })
        setVolume(getState().volume, m)
      },
      turn: () => {
        const p = prefs.current
        const seq = [['snap', 15], ['snap', 30], ['snap', 45], ['smooth', 30]]
        const i = seq.findIndex(([t, d]) => t === p.turn && (t === 'smooth' || d === p.snapDeg))
        const [t, d] = seq[(i + 1) % seq.length]
        prefs.current = savePrefs({ turn: t, snapDeg: d })
      },
      vignette: () => (prefs.current = savePrefs({ vignette: !prefs.current.vignette })),
      speed: () => {
        const seq = [0.8, 1.4, 2.2]
        const i = seq.indexOf(prefs.current.moveSpeed)
        prefs.current = savePrefs({ moveSpeed: seq[(i + 1) % seq.length] })
      },
      help: () => (ui.current.helpShown = !ui.current.helpShown),
      dev: () => {
        setState({ devMode: !getState().devMode })
        ui.current.helpShown = false
      },
      exit: () => exitVR(),
      hide: () => {
        ui.current.menuOpen = false
      },
      open: () => {
        ui.current.menuOpen = true
        ui.current.dirty = true
      },
      tab: (t) => (ui.current.tab = t),
      // recorrido: teletransporte a un punto de las instalaciones, mirando hacia su destino
      go: (zone) => {
        if (xr.mr) return toast('El recorrido se hace en el entorno virtual: desactiva PASSTHROUGH en ENTORNO', 3200)
        if (getState().cameraMode !== 'first') setModeXR('first')
        if (!run('visitGo', zone)) return
        camera.updateMatrixWorld()
        const f = new THREE.Vector3(0, 0, -1).transformDirection(camera.matrixWorld)
        xr.rigYaw += player.yaw - Math.atan2(-f.x, -f.z)
        xr.anchorFoot = null
        xr.rigY = null
        ui.current.menuOpen = false
        const z = TOUR.find((q) => q[0] === zone)
        toast(z ? z[3] : zone, 2200)
      },
      restart: () => {
        run('restartGame')
        xr.rigY = null
        xr.anchorFoot = null
      },
      inspectMode: () => {
        run('restartGame')
        setModeXR('inspection')
      },
      // colocacion MR
      place_place: () => (mr.current.phase = 'place'),
      place_adjust: () => (mr.current.phase = 'place'),
      place_rotL: () => {
        mr.current.yaw += THREE.MathUtils.degToRad(15)
        if (mr.current.phase === 'place') mr.current.phase = 'adjust'
      },
      place_rotR: () => {
        mr.current.yaw -= THREE.MathUtils.degToRad(15)
        if (mr.current.phase === 'place') mr.current.phase = 'adjust'
      },
      place_scale: () => {
        mr.current.k = mr.current.k === 1 ? 10 : 1
        savePrefs({ mrScale: mr.current.k === 10 ? 0.1 : 1 })
        toast(mr.current.k === 1 ? 'ESCALA TÉCNICA REAL 1:1' : 'MODO MAQUETA EDUCATIVA 1:10 (no es la escala técnica)', 3000)
      },
      place_confirm: () => confirmPlacement(),
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // ------------------------------------------------------------------ rayos y seleccion
  function setRay(k) {
    k.c.updateMatrixWorld()
    rc.ray.origin.setFromMatrixPosition(k.c.matrixWorld)
    rc.ray.direction.set(0, 0, -1).transformDirection(k.c.matrixWorld)
    rc.near = 0
    rc.far = 80
  }
  const activePanels = () => [P.lobbyP, P.menuP, P.miniP, P.placeP, P.hud].filter((p) => p.mesh.visible && p.buttons.length)
  function uiHit(k) {
    setRay(k)
    const panels = activePanels().map((p) => p.mesh)
    if (panels.length) {
      const h = rc.intersectObjects(panels, false)[0]
      if (h) return { kind: 'panel', panel: h.object.userData.xrPanel, btn: h.object.userData.xrPanel.hit(h.uv), uv: h.uv, dist: h.distance }
    }
    if (ui.current.phase === 'sim' && world.buttons && world.buttons.length && world.panel && world.panel.visible) {
      const hb = rc.intersectObjects(world.buttons, false)[0]
      if (hb && hb.distance < 8) return { kind: 'console', id: hb.object.userData.panelButton, dist: hb.distance }
    }
    return null
  }

  function haptic(k, v = 0.5, ms = 40) {
    try {
      const a = k.src && k.src.gamepad && k.src.gamepad.hapticActuators && k.src.gamepad.hapticActuators[0]
      if (a && a.pulse) a.pulse(v, ms)
    } catch (e) {
      /* sin vibracion */
    }
  }

  function pressPanelButton(k, h) {
    if (h.btn && h.btn.id === 'seek') {
      const f = THREE.MathUtils.clamp((h.uv.x * h.panel.w - 26) / (h.panel.w - 52), 0, 1)
      cmd.goTo(f)
    } else if (h.btn && h.btn.act) h.btn.act()
    if (h.btn) {
      haptic(k, 0.3, 25)
      sfx.button(null)
    }
    ui.current.dirty = true
  }

  function onSelect(k) {
    if (!xr.presenting) return
    // mientras se apunta el teletransporte, el gatillo de ese mando no selecciona piezas
    if (ui.current.tp && k === (byHand('left') || dominant())) return
    xr.stats.selects++
    const h = uiHit(k)
    if (h && h.kind === 'panel') return pressPanelButton(k, h)
    if (h && h.kind === 'console') {
      run('pressPanel', h.id)
      haptic(k, 0.6, 50)
      return
    }
    // MR: colocar con el gatillo
    if (xr.mr && mr.current.phase === 'place') {
      mr.current.phase = 'adjust'
      haptic(k, 0.4, 40)
      return
    }
    // manos: pellizco cerca de una pieza = agarrar
    if (k.isHand && getState().interactionMode !== 'operacion' && nearestPart(k, 0.05)) return grab(k)
    setRay(k)
    const p = machine.pick && machine.pick(rc)
    if (p) {
      haptic(k, 0.35, 30)
      ui.current.tab = 'insp'
      ui.current.dirty = true
    }
  }

  // ------------------------------------------------------------------ AGARRE (directo / por rayo)
  const _v = new THREE.Vector3()
  function grabPoint(k) {
    if (k.isHand && k.hand.joints && k.hand.joints['index-finger-tip']) return k.hand.joints['index-finger-tip'].getWorldPosition(new THREE.Vector3())
    return k.grip.getWorldPosition(new THREE.Vector3())
  }
  function nearestPart(k, maxD) {
    const p = grabPoint(k)
    let best = null
    let bd = maxD * rig.scale.x
    // copia en inspeccion: se puede volver a agarrar
    const ins = interaction.inspecting
    if (ins) {
      const b = new THREE.Box3().setFromObject(ins.clone).expandByScalar(0.03 * rig.scale.x)
      if (b.containsPoint(p)) return { inspectClone: true }
    }
    for (const m of machine.meshes) {
      if (!m.visible || !m.geometry.boundsTree) continue
      m.getWorldPosition(_v)
      const r = (m.userData.radius || 0.3) + bd
      if (_v.distanceToSquared(p) > r * r) continue
      const inv = new THREE.Matrix4().copy(m.matrixWorld).invert()
      const pl = p.clone().applyMatrix4(inv)
      const hit = m.geometry.boundsTree.closestPointToPoint(pl, {})
      if (!hit) continue
      const d = hit.point.applyMatrix4(m.matrixWorld).distanceTo(p)
      if (d < bd) {
        bd = d
        best = m
      }
    }
    if (!best) return null
    let o = best
    while (o && !(o.userData && o.userData.inventorKey)) o = o.parent
    return o ? { part: o } : null
  }

  function grab(k) {
    if (!xr.presenting || k.hold || ui.current.phase !== 'sim') return
    const im = getState().interactionMode
    let t = nearestPart(k, 0.06)
    if (!t) {
      // agarre por rayo
      setRay(k)
      const vis = machine.meshes.filter((m) => m.visible)
      const h = rc.intersectObjects(vis, false)[0]
      if (h && h.distance < 6 * rig.scale.x) {
        let o = h.object
        while (o && !(o.userData && o.userData.inventorKey)) o = o.parent
        if (o) t = { part: o, ray: true }
      }
    }
    if (!t) return
    xr.stats.grabs++
    if (t.inspectClone) {
      k.grip.attach(interaction.inspecting.clone)
      k.hold = { type: 'inspect' }
      haptic(k, 0.3, 40)
      return
    }
    const part = t.part
    if (im === 'operacion') {
      haptic(k, 0.15, 15)
      return toast('MODO OPERACIÓN: la máquina está ensamblada. Cambia a INSPECCIÓN o DESARME (menú → INSPECCIÓN) para tomar piezas', 3500)
    }
    if (im === 'inspeccion') {
      const piv = startInspection(part, scene, 0)
      if (!piv) return
      if (t.ray) {
        // la copia viaja a la mano
        const gp = grabPoint(k)
        animateInspection(gp, piv.quaternion.clone(), piv.scale.clone(), 0.35, () => {
          if (k.hold && k.hold.type === 'inspect') k.grip.attach(piv)
        })
      } else k.grip.attach(piv)
      k.hold = { type: 'inspect' }
      haptic(k, 0.35, 45)
      sfx.metal(part.getWorldPosition(new THREE.Vector3()), piv.userData.size)
      return
    }
    // DESARME
    const rec = removalOf(part)
    if (rec && (rec.free || rec.progress >= 1)) {
      attachRemovedToHand(part, k.grip)
      k.hold = { type: 'free', part }
      haptic(k, 0.3, 40)
      return
    }
    const r = rec ? { ok: true } : canRemove(part)
    if (!r.ok) {
      haptic(k, 0.6, 120)
      run('highlightParts', r.blockers)
      return toast('Sujeta por ' + r.blockers.length + ' elemento(s) de tornillería (resaltados): retíralos primero', 3200)
    }
    if (!rec) removePart(part, true)
    if (part.userData.isFastener) {
      // desenroscar: el avance lo da el giro de la muneca alrededor del eje del tornillo
      const axW = (part.userData.fastAxis ? part.userData.fastAxis.clone().applyQuaternion(part.getWorldQuaternion(new THREE.Quaternion())) : new THREE.Vector3(0, 1, 0)).normalize()
      k.hold = { type: 'unscrew', part, axW, lastQ: k.grip.getWorldQuaternion(new THREE.Quaternion()), turns: removalOf(part).progress * 4, tick: 0 }
      haptic(k, 0.25, 30)
      toast('Gira la muñeca para desenroscar (4 vueltas)', 2000)
    } else {
      setRemovalProgress(part, 1)
      attachRemovedToHand(part, k.grip)
      k.hold = { type: 'free', part }
      haptic(k, 0.4, 50)
      sfx.metal(part.getWorldPosition(new THREE.Vector3()), 0.3)
    }
  }

  function release(k) {
    const h = k.hold
    if (!h) return
    k.hold = null
    if (h.type === 'inspect' && interaction.inspecting) {
      scene.attach(interaction.inspecting.clone)
      haptic(k, 0.2, 25)
    } else if (h.type === 'free') {
      releaseFromHand(h.part)
      haptic(k, 0.25, 30)
      sfx.metal(h.part.getWorldPosition(new THREE.Vector3()), 0.2)
    }
    // 'unscrew' incompleto: el tornillo queda donde se dejo (parcialmente desenroscado)
  }

  // ------------------------------------------------------------------ comandos (interfaz y pruebas)
  useEffect(() => {
    registerCommand('enterVR', enterVR)
    registerCommand('exitVR', exitVR)
    registerCommand('xrMenu', (open) => {
      ui.current.menuOpen = open === undefined ? !ui.current.menuOpen : !!open
      ui.current.menuYaw = null
      ui.current.dirty = true
    })
    registerCommand('xrPress', (id, arg) => {
      const map = { tab_tour: () => A.tab('tour'), tab_mech: () => A.tab('mech'), tab_insp: () => A.tab('insp'), tab_view: () => A.tab('view'), tab_env: () => A.tab('env'), tab_sys: () => A.tab('sys'), mode_first: () => A.mode('first'), mode_third: () => A.mode('third'), mode_inspection: () => A.mode('inspection') }
      const a = map[id] || A[id]
      if (a) a(arg)
      ui.current.dirty = true
      return !!a
    })
    registerCommand('xrSelect', (h = 'right') => {
      const k = byHand(h)
      if (k) onSelect(k)
      return !!k
    })
    registerCommand('xrInfo', () => ({
      presenting: xr.presenting,
      isPresenting: gl.xr.isPresenting,
      sessionMode: xr.sessionMode,
      phase: ui.current.phase,
      mode: getState().cameraMode,
      mr: xr.mr,
      mrPhase: mr.current.phase,
      mrK: mr.current.k,
      mrH: mr.current.H.toArray(),
      canPassthrough: xr.canPassthrough,
      canHitTest: xr.canHitTest,
      canAnchors: xr.canAnchors,
      canScene: xr.canScene,
      envMode: getState().envMode,
      rigYaw: xr.rigYaw,
      rig: rig.position.toArray(),
      rigScale: rig.scale.x,
      head: new THREE.Vector3().setFromMatrixPosition(camera.matrixWorld).toArray(),
      headLocal: camera.position.toArray(),
      cameraParent: camera.parent ? camera.parent.name : null,
      menuOpen: P.menuP.mesh.visible,
      miniOpen: P.miniP.mesh.visible,
      lobbyOpen: P.lobbyP.mesh.visible,
      placeOpen: P.placeP.mesh.visible,
      menuLocal: P.menuP.mesh.position.toArray(),
      miniLocal: P.miniP.mesh.position.toArray(),
      menuYaw: ui.current.menuYaw,
      tab: ui.current.tab,
      hands: ctrls.map((k) => k.handed),
      isHand: ctrls.map((k) => k.isHand),
      hover: ctrls.map((k) => k.hover),
      holds: ctrls.map((k) => (k.hold ? k.hold.type : null)),
      stats: xr.stats,
      floorType: xr.floorType,
      heightOffset: xr.heightOffset,
      tracking: xr.trackingInfo,
      prefs: { ...prefs.current },
    }))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // ------------------------------------------------------------------ ubicacion ergonomica de paneles
  function headLocal() {
    const hl = camera.position
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion)
    return { hl, yaw: Math.atan2(-f.x, -f.z), pitch: Math.asin(THREE.MathUtils.clamp(f.y, -1, 1)) }
  }
  function placeFacing(mesh, pos, hl) {
    mesh.position.copy(pos)
    const t = hl.clone()
    t.y = pos.y + (hl.y - pos.y) * 0.6
    rig.updateMatrixWorld()
    mesh.lookAt(rig.localToWorld(t.clone()))
  }
  function placeFront(mesh, dist, down, sideDeg = 0) {
    const { hl, yaw } = headLocal()
    const a = yaw + THREE.MathUtils.degToRad(sideDeg)
    const pos = new THREE.Vector3(hl.x - Math.sin(a) * dist, hl.y - down, hl.z - Math.cos(a) * dist)
    placeFacing(mesh, pos, hl)
  }
  // menu: cuerpo, abajo a la derecha (lado dominante), zona muerta angular + seguimiento suave
  function followMenu(mesh, dt, dist, downDeg, sideDeg, key) {
    const U = ui.current
    const { hl, yaw } = headLocal()
    const side = (prefs.current.hand === 'left' ? 1 : -1) * sideDeg
    const K = (U.follow = U.follow || {})
    const F = (K[key] = K[key] || { yaw: null, target: null, pos: null })
    if (F.yaw === null || U.menuYaw === null) {
      F.yaw = yaw
      U.menuYaw = yaw
    }
    let d = yaw - F.yaw
    while (d > Math.PI) d -= 2 * Math.PI
    while (d < -Math.PI) d += 2 * Math.PI
    if (Math.abs(d) > THREE.MathUtils.degToRad(MENU_DEAD_DEG)) F.target = yaw
    if (F.target !== null) {
      let e = F.target - F.yaw
      while (e > Math.PI) e -= 2 * Math.PI
      while (e < -Math.PI) e += 2 * Math.PI
      F.yaw += e * (1 - Math.exp(-dt * 2.2))
      if (Math.abs(e) < 0.01) F.target = null
    }
    U.menuYaw = F.yaw
    const a = F.yaw + THREE.MathUtils.degToRad(side)
    const pd = THREE.MathUtils.degToRad(downDeg)
    const want = new THREE.Vector3(hl.x - Math.sin(a) * Math.cos(pd) * dist, hl.y - Math.sin(pd) * dist, hl.z - Math.cos(a) * Math.cos(pd) * dist)
    if (!F.pos || F.pos.distanceTo(want) > 1.0) F.pos = want.clone()
    else F.pos.lerp(want, 1 - Math.exp(-dt * 3.0))
    placeFacing(mesh, F.pos, hl)
  }

  // ------------------------------------------------------------------ bucle por frame
  useFrame((_, dtRaw, frame) => {
    if (!xr.presenting) return
    const dt = Math.min(dtRaw, 0.05)
    const s = getState()
    const m = s.cameraMode
    const U = ui.current
    xr.stats.frames++
    if (mr.current.waitFrame) {
      const w = mr.current.waitFrame
      mr.current.waitFrame = null
      const Mm = mr.current
      const rs = gl.xr.getReferenceSpace()
      let req = null
      if (frame && frame.createAnchor && rs) {
        try {
          const qq = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -Mm.yaw)
          req = frame.createAnchor(new XRRigidTransform({ x: Mm.H.x, y: Mm.H.y, z: Mm.H.z }, { x: qq.x, y: qq.y, z: qq.z, w: qq.w }), rs)
        } catch (e) {
          xr.stats.anchorError = String(e && e.message ? e.message : e)
        }
      }
      w(req)
    }
    // --- seguimiento (diagnostico) y datos espaciales
    const ref = gl.xr.getReferenceSpace()
    if (frame && ref) {
      const vp = frame.getViewerPose(ref)
      const nc = ctrls.filter((k) => k.src && !k.isHand).length
      const nh = ctrls.filter((k) => k.src && k.isHand).length
      xr.trackingInfo = 'cabeza ' + (vp ? (vp.emulatedPosition ? 'solo rotación' : '6DOF') : 'perdida') + ' · mandos ' + nc + ' · manos ' + nh
      if (frame.detectedPlanes) {
        const Mm = mr.current
        Mm.planes = []
        frame.detectedPlanes.forEach((pl) => {
          const pp = frame.getPose(pl.planeSpace, ref)
          if (pp) Mm.planes.push({ o: pl.orientation, y: pp.transform.position.y, pose: pp.transform, poly: pl.polygon, label: pl.semanticLabel })
        })
        Mm.meshes = frame.detectedMeshes ? frame.detectedMeshes.size : 0
      }
    }
    // --- entradas de los mandos
    const pads = {}
    for (const k of ctrls) {
      const gp = k.src && k.src.gamepad
      if (!gp || !k.handed) continue
      const ax = gp.axes || []
      const b = (gp.buttons || []).map((x) => !!(x && x.pressed))
      const edge = b.map((v, i) => v && !k.prev[i])
      k.prev = b
      pads[k.handed] = { x: dz(ax.length >= 4 ? ax[2] : ax[0]), y: dz(ax.length >= 4 ? ax[3] : ax[1]), b, edge, grip: gp.buttons[1] ? gp.buttons[1].value : 0 }
    }
    const L = pads.left || { x: 0, y: 0, b: [], edge: [], grip: 0 }
    const R = pads.right || { x: 0, y: 0, b: [], edge: [], grip: 0 }
    if (L.edge[4] && U.phase === 'sim') {
      U.menuOpen = !U.menuOpen
      U.dirty = true
    }
    if (L.edge[5] && U.phase === 'sim') {
      const i = XR_MODES.indexOf(m)
      setModeXR(XR_MODES[(i + 1) % XR_MODES.length])
    }
    if (R.edge[5] && U.phase === 'sim' && !xr.mr) {
      xr.crouchToggle = !xr.crouchToggle
      toast(xr.crouchToggle ? 'Agachado' : 'De pie', 1200)
    }

    // --- pose de la cabeza (espacio del rig = habitacion en metros)
    const hl = camera.position
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion)
    const yawL = Math.atan2(-f.x, -f.z)
    const pitch = Math.asin(THREE.MathUtils.clamp(f.y, -1, 1))
    rig.updateMatrixWorld()
    const headWorldBefore = hl.clone().applyMatrix4(rig.matrixWorld)

    // ============ INICIO (pantalla limpia) ============
    if (U.phase === 'lobby') {
      if (U.placeLobby) {
        placeFront(P.lobbyP.mesh, 1.05, 0.12)
        U.placeLobby = false
      }
      P.lobbyP.mesh.visible = true
      U.t -= dt
      if (U.dirty || U.t <= 0) {
        const Mm = mr.current
        lobby.current.scanInfo =
          lobby.current.scan === 'new'
            ? xr.canRoomCapture
              ? 'NUEVO ESCANEO: se abrirá la configuración del espacio del visor para definir o actualizar tu entorno físico.'
              : 'NUEVO ESCANEO: este navegador no permite abrir la configuración del espacio desde la app (hazlo en Ajustes del visor). Se usará hit-test / suelo para colocar la máquina.'
            : lobby.current.scan === 'existing'
              ? 'USAR ESCANEO EXISTENTE: ' + (xr.canScene ? Mm.planes.length + ' plano(s) (' + Mm.planes.filter((q) => q.o === 'horizontal').length + ' horizontales) y ' + Mm.meshes + ' malla(s) del entorno disponibles.' : 'sin datos espaciales en esta sesión (el navegador no ofrece planos/mallas); se usará hit-test / suelo.')
              : 'CONTINUAR SIN ESCANEO: se usa solo el suelo (local-floor)' + (xr.canHitTest ? ' y el hit-test del visor.' : '.')
        drawLobby(P.lobbyP, { sessionLabel: xr.sessionMode === 'immersive-ar' ? 'VR / MR' : 'VR', scan: lobby.current.scan, scanInfo: lobby.current.scanInfo, canRoomCapture: xr.canRoomCapture, canScene: xr.canScene, canPassthrough: xr.canPassthrough, quality: s.quality, heightMode: lobby.current.heightMode, hand: prefs.current.hand, locomotion: prefs.current.locomotion, envMode: s.envMode }, A)
        U.dirty = false
        U.t = 0.5
      }
      updateLasers(dt)
      return
    }

    // ============ SIMULACION ============
    P.lobbyP.mesh.visible = false
    const pr = prefs.current
    // --- giro (no en MR)
    let turned = false
    if (!xr.mr) {
      if (pr.turn === 'smooth') {
        if (Math.abs(R.x) > 0.25) {
          xr.rigYaw -= R.x * THREE.MathUtils.degToRad(pr.smoothTurnDegS || 90) * dt
          turned = true
        }
      } else {
        if (Math.abs(R.x) > 0.7 && !xr.turnLatch) {
          xr.rigYaw -= Math.sign(R.x) * THREE.MathUtils.degToRad(pr.snapDeg || 30)
          xr.turnLatch = true
          turned = true
          xr.stats.turns++
        }
        if (Math.abs(R.x) < 0.3) xr.turnLatch = false
      }
    }
    const yawW = xr.rigYaw + yawL
    const fwd = new THREE.Vector3(-Math.sin(yawW), 0, -Math.cos(yawW))
    const right = new THREE.Vector3(Math.cos(yawW), 0, -Math.sin(yawW))
    const smoothLoco = pr.locomotion === 'smooth+room'
    const teleLoco = pr.locomotion === 'teleport+room'
    const stickScale = (pr.moveSpeed || 1.4) / (PARAMS.walk || 1.4)
    const dir = smoothLoco ? fwd.clone().multiplyScalar(-L.y).addScaledVector(right, L.x) : new THREE.Vector3()
    if (dir.lengthSq() > 1) dir.normalize()
    dir.multiplyScalar(stickScale)
    const running = !!(L.b[3] || L.grip > 0.5)
    const moving = dir.lengthSq() > 0.01
    const cy = Math.cos(xr.rigYaw)
    const sy = Math.sin(xr.rigYaw)

    if (xr.mr) {
      // ============ MIXED REALITY ============
      xr.input = null
      const Mm = mr.current
      if (Mm.phase === 'place') {
        const hit = mrHit(frame, ref)
        if (hit) {
          Mm.H.copy(hit)
          if (!Mm.placed) {
            Mm.yaw = yawL + Math.PI / 2 // la maquina de lado frente al usuario
            Mm.placed = true
          }
          fx.reticle.position.copy(hit)
          fx.reticle.visible = true
        }
        drawPlanes()
      } else {
        fx.reticle.visible = Mm.phase === 'adjust'
        if (Math.abs(R.x) > 0.3 && Mm.phase === 'adjust') Mm.yaw -= R.x * 1.1 * dt
        if (Mm.phase === 'anchored' && Mm.anchor && frame && ref) {
          const ap = frame.getPose(Mm.anchor.anchorSpace, ref)
          if (ap) {
            const t = ap.transform
            Mm.H.set(t.position.x, t.position.y, t.position.z)
            const q = new THREE.Quaternion(t.orientation.x, t.orientation.y, t.orientation.z, t.orientation.w)
            Mm.yaw = -new THREE.Euler().setFromQuaternion(q, 'YXZ').y
          }
        }
      }
      composeRig()
      player.yaw = yawW
      if (Mm.phase !== 'anchored') {
        if (U.placeNext || !P.placeP.mesh.visible) {
          placeFront(P.placeP.mesh, 0.7, 0.3, 0)
          U.placeNext = false
        }
        P.placeP.mesh.visible = true
        U.pt = (U.pt || 0) - dt
        if (U.dirty || U.pt <= 0) {
          drawPlace(P.placeP, { phase: Mm.phase, scale: Mm.k === 1 ? 1 : 0.1, placeHint: Mm.phase === 'place' ? 'Apunta al suelo o a una mesa con el rayo: la máquina sigue a la retícula. Gatillo = COLOCAR.' : 'ROTAR (o stick derecho) · AJUSTAR POSICIÓN para volver a apuntar · CONFIRMAR para anclarla en tu habitación.' }, A)
          U.pt = 0.25
          U.dirty = false
        }
      } else {
        P.placeP.mesh.visible = false
        fx.reticle.visible = false
        fx.planes.visible = false
      }
    } else if (m === 'first') {
      // ============ 1a PERSONA: room-scale real + stick / teletransporte ============
      const eyeH = hl.y + xr.heightOffset
      const physLow = eyeH < 1.2
      xr.input = { dir, run: running, jump: !!R.edge[4], crouch: xr.crouchToggle || physLow }
      const an = xr.anchorFoot || player.pos
      const dx = headWorldBefore.x - an.x
      const dzz = headWorldBefore.z - an.z
      if (!s.gameOver && dx * dx + dzz * dzz < 0.09 && player.cands) {
        player.pos.x += dx
        player.pos.z += dzz
        const H = player.crouch ? PARAMS.crouchHeight : PARAMS.height
        const push = resolveCapsule(player.pos, H, player.cands)
        player.pos.x += push.x
        player.pos.z += push.z
      }
      if (teleLoco) teleport(L)
      const lower = xr.crouchToggle || (player.crouch && !physLow) ? 0.6 : 0
      const target = player.pos.y + xr.heightOffset - lower
      xr.rigY = xr.rigY === null || Math.abs(xr.rigY - target) > 1.2 ? target : xr.rigY + (target - xr.rigY) * (1 - Math.exp(-dt * 14))
      rig.position.set(player.pos.x - (cy * hl.x + sy * hl.z), xr.rigY, player.pos.z - (-sy * hl.x + cy * hl.z))
      xr.anchorFoot = (xr.anchorFoot || new THREE.Vector3()).copy(player.pos)
      player.yaw = yawW
      player.pitch = pitch
      rig.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), xr.rigYaw)
      rig.scale.setScalar(1)
    } else if (m === 'third') {
      xr.input = { dir, run: running, jump: !!R.edge[4], crouch: xr.crouchToggle }
      if (moving) player.yaw = Math.atan2(-dir.x, -dir.z)
      if (Math.abs(R.y) > 0.3) player.dist3 = THREE.MathUtils.clamp(player.dist3 + R.y * dt * 3, 1.4, 9)
      const back = new THREE.Vector3(sy, 0, cy)
      const want = new THREE.Vector3(player.pos.x, player.pos.y + 0.45 + xr.heightOffset, player.pos.z).addScaledVector(back, player.dist3)
      if (!xr.followInit || turned || xr.follow.distanceTo(want) > 6) {
        xr.follow.copy(want)
        xr.followInit = true
      } else xr.follow.lerp(want, 1 - Math.exp(-dt * 4))
      rig.position.copy(xr.follow)
      rig.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), xr.rigYaw)
      rig.scale.setScalar(1)
    } else {
      // vuelo libre (inspeccion)
      xr.input = null
      const gaze = new THREE.Vector3(0, 0, -1).transformDirection(camera.matrixWorld)
      const spd = running ? 6 : 2.2 * stickScale
      const mv = new THREE.Vector3().addScaledVector(gaze, -L.y * spd * dt).addScaledVector(right, L.x * spd * dt)
      if (Math.abs(R.x) < 0.5 && !s.clip.enabled) mv.y += -R.y * spd * dt
      if (smoothLoco || teleLoco) rig.position.add(mv)
      if (turned) rig.position.set(headWorldBefore.x - (cy * hl.x + sy * hl.z), rig.position.y, headWorldBefore.z - (-sy * hl.x + cy * hl.z))
      rig.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), xr.rigYaw)
      rig.scale.setScalar(1)
    }
    // CORTE: el stick derecho mueve el plano
    if (s.clip.enabled && Math.abs(R.y) > 0.3 && !xr.mr) setState({ clip: { ...s.clip, value: THREE.MathUtils.clamp(s.clip.value - R.y * dt * 3, -10, 10) } })
    rig.updateMatrixWorld()

    // --- desenroscado (giro de la muneca alrededor del eje del tornillo)
    for (const k of ctrls) {
      const h = k.hold
      if (!h || h.type !== 'unscrew') continue
      const q = k.grip.getWorldQuaternion(new THREE.Quaternion())
      const dq = q.clone().multiply(h.lastQ.clone().invert())
      h.lastQ.copy(q)
      const sinHalf = new THREE.Vector3(dq.x, dq.y, dq.z).dot(h.axW)
      const ang = 2 * Math.atan2(sinHalf, dq.w)
      const a = Math.abs(ang) < 0.8 ? Math.abs(ang) : 0 // cualquier sentido (visual; sin rosca real)
      h.turns += a / (Math.PI * 2)
      h.tick += a
      if (h.tick > Math.PI / 6) {
        h.tick = 0
        haptic(k, 0.14, 12)
        sfx.ratchet(h.part.getWorldPosition(new THREE.Vector3()))
      }
      setRemovalProgress(h.part, h.turns / 4)
      if (h.turns >= 4) {
        attachRemovedToHand(h.part, k.grip)
        k.hold = { type: 'free', part: h.part }
        haptic(k, 0.45, 60)
        sfx.pin(h.part.getWorldPosition(new THREE.Vector3()))
        toast('Extraído: ' + (h.part.userData.inventorName || 'tornillo'), 1800)
      }
    }

    // --- pulsacion FISICA de los botones de la consola (dedo o punta del mando)
    if (world.panel && world.panel.visible && world.buttons) {
      for (const k of ctrls) {
        if (!k.src) continue
        const tip = k.isHand && k.hand.joints && k.hand.joints['index-finger-tip'] ? k.hand.joints['index-finger-tip'].getWorldPosition(new THREE.Vector3()) : k.grip.localToWorld(new THREE.Vector3(0, -0.01, -0.07))
        const now = performance.now()
        if (now - k.lastPoke < 600) continue
        for (const b of world.buttons) {
          const bp = b.getWorldPosition(new THREE.Vector3())
          if (bp.distanceTo(tip) < 0.05) {
            k.lastPoke = now
            xr.stats.pokes++
            run('pressPanel', b.userData.panelButton)
            haptic(k, 0.6, 45)
            break
          }
        }
      }
    }

    // --- confort: vineta y destello de caida
    const wantVig = pr.vignette && !xr.mr && (moving || turned || (m === 'third' && Math.abs(R.y) > 0.3)) ? (turned ? 0.9 : 0.55) : 0
    fx.vigLevel += (wantVig - fx.vigLevel) * (1 - Math.exp(-dt * (wantVig > fx.vigLevel ? 12 : 5)))
    fx.vig.material.opacity = fx.vigLevel
    fx.vig.visible = fx.vigLevel > 0.02
    const since = (Date.now() - (s.fallFlash || 0)) / 1000
    fx.flash.visible = since < 0.9
    fx.flash.material.opacity = fx.flash.visible ? 0.55 * (1 - since / 0.9) : 0

    updateLasers(dt)

    // --- menu (minimizado / abierto) con seguimiento ergonomico
    if (U.menuOpen) {
      P.miniP.mesh.visible = false
      followMenu(P.menuP.mesh, dt, MENU_DIST, MENU_DOWN_DEG, MENU_SIDE_DEG, 'menu')
      P.menuP.mesh.visible = true
      U.t -= dt
      if (U.dirty || U.t <= 0) {
        drawMenu(P.menuP, menuState(s), A)
        U.dirty = false
        U.t = 0.25
      }
    } else {
      P.menuP.mesh.visible = false
      if (!(xr.mr && mr.current.phase !== 'anchored')) {
        followMenu(P.miniP.mesh, dt, 0.5, 30, 36, 'mini')
        if (!P.miniP.buttons.length) drawMini(P.miniP, { open: A.open })
        P.miniP.mesh.visible = true
      } else P.miniP.mesh.visible = false
    }
    const hudKey = [s.toast, s.gameOver, s.falls, P.hud.hover].join('|')
    if (hudKey !== U.hudKey) {
      U.hudKey = hudKey
      drawHud(s)
    }
  })

  // --- rayos: paneles / consola (cada frame) y piezas (10 Hz, solo para la longitud del laser)
  function updateLasers(dt) {
    for (const k of ctrls) {
      if (!k.handed || !k.laser.visible) continue
      const h = uiHit(k)
      let len = 6
      let hov = null
      if (h) {
        len = h.dist
        if (h.kind === 'panel' && h.btn) hov = h.panel.mesh.uuid.slice(0, 6) + ':' + h.btn.id
        if (h.kind === 'console') hov = 'c:' + h.id
      } else {
        k.partT -= dt
        if (k.partT <= 0) {
          k.partT = 0.1
          setRay(k)
          const vis = machine.meshes ? machine.meshes.filter((o) => o.visible) : []
          const hp = rc.intersectObjects(vis.concat(world.colliders || []), false)[0]
          k.partLen = hp ? hp.distance : 6
        }
        len = k.partLen || 6
      }
      k.len = len
      const sc = k.c.getWorldScale(new THREE.Vector3()).x
      k.laser.scale.z = Math.max(0.01, len / sc)
      k.dot.position.set(0, 0, -len / sc)
      if (hov !== k.hover) {
        k.hover = hov
        if (hov) haptic(k, 0.1, 10)
        ui.current.dirty = true
      }
    }
    for (const p of [P.lobbyP, P.menuP, P.miniP, P.placeP, P.hud]) {
      const tag = p.mesh.uuid.slice(0, 6) + ':'
      const hv = ctrls.map((k) => k.hover).find((x) => x && x.startsWith(tag))
      p.hover = hv ? hv.slice(tag.length) : null
    }
  }

  // --- MR: punto de colocacion (hit-test > planos del escaneo > suelo)
  function mrHit(frame, ref) {
    const Mm = mr.current
    const k = dominant()
    if (!k || !k.src) return null
    const hs = Mm.hitSources[k.handed]
    if (hs && frame && ref) {
      const res = frame.getHitTestResults(hs)
      if (res && res.length) {
        const p = res[0].getPose(ref)
        if (p) return new THREE.Vector3(p.transform.position.x, p.transform.position.y, p.transform.position.z)
      }
    }
    // rayo del mando en el espacio de la habitacion (local del rig)
    const o = k.c.position.clone()
    const d = new THREE.Vector3(0, 0, -1).applyQuaternion(k.c.quaternion)
    if (d.y > -0.02) return null
    let best = null
    let bt = Infinity
    if (lobby.current.scan !== 'none') {
      for (const pl of Mm.planes) {
        if (pl.o !== 'horizontal') continue
        const t = (pl.y - o.y) / d.y
        if (t > 0 && t < bt) {
          const p = o.clone().addScaledVector(d, t)
          const ext = Math.max(...(pl.poly || []).map((v) => Math.hypot(v.x, v.z)), 0.3)
          if (Math.hypot(p.x - pl.pose.position.x, p.z - pl.pose.position.z) <= ext) {
            bt = t
            best = p
          }
        }
      }
    }
    if (best) return best
    const t = (0 - o.y) / d.y
    return t > 0 && t < 30 ? o.addScaledVector(d, t) : null
  }

  function drawPlanes() {
    const Mm = mr.current
    fx.planes.visible = Mm.planes.length > 0
    if (!fx.planes.visible || fx.planes.userData.n === Mm.planes.length) return
    fx.planes.clear()
    for (const pl of Mm.planes) {
      if (!pl.poly || pl.poly.length < 3) continue
      const pts = pl.poly.map((v) => new THREE.Vector3(v.x, v.y, v.z))
      pts.push(pts[0].clone())
      const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: pl.o === 'horizontal' ? '#39d98a' : '#6fb7ff', transparent: true, opacity: 0.6, toneMapped: false }))
      const t = pl.pose
      line.position.set(t.position.x, t.position.y, t.position.z)
      line.quaternion.set(t.orientation.x, t.orientation.y, t.orientation.z, t.orientation.w)
      fx.planes.add(line)
    }
    fx.planes.userData.n = Mm.planes.length
  }

  // --- teletransporte: empujar el stick izquierdo hacia delante (arco) y soltar
  // Destinos validos: superficies de navegacion de las pasarelas (continuas sobre la rejilla, NavSurface.jsx) y
  // superficies transitables del entorno (plataformas, muros, escaleras, descansos). Se rechazan el agua, las piezas
  // del mecanismo, los barandales y cualquier punto donde el personaje no cabe de pie (capsula de 1,75 m).
  function tpAllowed(h, n) {
    if (n.y <= 0.7) return false
    const o = h.object
    if (isNav(o)) return true
    if (o.userData && o.userData.walkable && !o.userData.twin) {
      // fondo de la camara bajo el agua: no transitable
      if (world.waterRect && h.point.y < (world.waterLevel ?? -1.2) + 0.3) {
        const q = lock.ready ? toLock(h.point) : h.point
        if ((world.waterRects || [world.waterRect]).some((r) => q.x > r[0] && q.x < r[1] && q.z > r[2] && q.z < r[3])) return false
      }
      return true
    }
    const part = o.userData && o.userData.part
    return !!(part && part.userData.partType === 'escalera_referencia')
  }

  function teleport(L) {
    const k = byHand('left') || dominant()
    const T = ui.current
    // si el mando apunta al menu, el stick no inicia el teletransporte (sin conflicto con la interfaz)
    if (L.y < -0.6 && k && !T.tp) {
      const u = uiHit(k)
      if (u && u.kind === 'panel') return
    }
    if (L.y < -0.6 && k) {
      T.tp = true
      k.laser.visible = false // durante el apuntado solo se ve el arco
      k.dot.visible = false
      const o = k.c.getWorldPosition(new THREE.Vector3())
      const v0 = new THREE.Vector3(0, 0, -1).transformDirection(k.c.matrixWorld).multiplyScalar(7)
      const pts = []
      let hit = null
      let valid = false
      let prev = o.clone()
      const cands = (world.colliders || []).concat(machine.walkable || [], machine.meshes || [], nav.meshes.filter((m) => m.visible))
      for (let i = 1; i < 40; i++) {
        const t = i * 0.05
        const p = o.clone().addScaledVector(v0, t)
        p.y += 0.5 * -9.81 * t * t
        pts.push(prev.clone())
        const seg = p.clone().sub(prev)
        rc.set(prev, seg.clone().normalize())
        rc.far = seg.length()
        const h = rc.intersectObjects(cands, false).find((x) => x.object.visible !== false || isNav(x.object))
        rc.far = 80
        if (h) {
          const n = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : new THREE.Vector3(0, 1, 0)
          if (n.y < 0) n.negate()
          hit = h.point.clone()
          valid = tpAllowed(h, n)
          pts.push(h.point.clone())
          break
        }
        prev = p
      }
      // espacio libre para el usuario en el destino (10 veces por segundo o al mover el destino > 3 cm)
      T.tpCheckT = (T.tpCheckT || 0) - 1 / 60
      if (valid && hit) {
        if (!T.tpLastPt || T.tpLastPt.distanceTo(hit) > 0.03 || T.tpCheckT <= 0) {
          T.tpFree = !!run('canTeleport', hit.clone().add(new THREE.Vector3(0, 0.02, 0)))
          T.tpLastPt = hit.clone()
          T.tpCheckT = 0.1
        }
        valid = T.tpFree
      }
      const pos = fx.arc.geometry.attributes.position
      for (let i = 0; i < pos.count; i++) {
        const q = pts[Math.min(i, pts.length - 1)] || o
        pos.setXYZ(i, q.x, q.y, q.z)
      }
      pos.needsUpdate = true
      fx.arc.visible = true
      const col = valid ? '#39d98a' : '#ff5a4a'
      fx.arc.material.color.set(valid ? '#6fd3ff' : '#ff5a4a')
      T.tpTarget = valid ? hit : null
      xr.stats.tpAim = hit ? hit.toArray().map((v) => +v.toFixed(2)) : null
      xr.stats.tpValid = valid
      xr.stats.tpActive = true
      // indicador sobre la superficie: verde = destino valido, rojo = no valido
      fx.tpRing.visible = !!hit
      if (hit) {
        fx.tpRing.position.copy(hit).add(new THREE.Vector3(0, 0.012, 0))
        fx.tpRing.material.color.set(col)
        fx.tpRing.scale.setScalar(valid ? 1 : 0.8)
      }
    } else if (T.tp) {
      xr.stats.tpActive = false
      if (k && k.src && k.src.targetRayMode === 'tracked-pointer') {
        k.laser.visible = true
        k.dot.visible = true
      }
      T.tp = false
      fx.arc.visible = false
      fx.tpRing.visible = false
      const okTp = T.tpTarget ? run('teleportPlayer', T.tpTarget.clone().add(new THREE.Vector3(0, 0.02, 0))) : false
      xr.stats.tpLast = { target: !!T.tpTarget, ok: !!okTp }
      if (okTp) {
        xr.stats.teleports++
        xr.anchorFoot = null
        xr.rigY = null
        if (k) haptic(k, 0.3, 30)
      }
      T.tpTarget = null
    }
  }

  function menuState(s) {
    const st = machine.state
    const mode = s.cameraMode
    return {
      tab: ui.current.tab,
      zone: s.visitZone,
      modeLabel: xr.mr ? 'MIXED REALITY' : XR_MODE_LABEL[mode] || '',
      mode,
      cylCm: s.cylLengthCm || 0,
      lives: !xr.mr && (mode === 'first' || mode === 'third') ? s.lives : null,
      maxLives: s.maxLives,
      demo: s.demo.active,
      im: s.interactionMode,
      inspecting: !!s.inspectingName,
      explode: s.explodeLevel,
      lines: s.guideLines,
      xray: s.xray,
      clip: s.clip.enabled,
      selected: s.selected,
      scale: mr.current.k === 1 ? 1 : 0.1,
      mr: xr.mr,
      light: env.lighting || 'noon',
      envMode: s.envMode,
      canPassthrough: xr.canPassthrough,
      canRoomCapture: xr.canRoomCapture,
      scanInfo: 'Sesión ' + (xr.sessionMode || '') + ' · passthrough ' + (xr.canPassthrough ? 'sí' : 'no') + ' · hit-test ' + (xr.canHitTest ? 'sí' : 'no') + ' · anclas ' + (xr.canAnchors ? 'sí' : 'no') + ' · escaneo ' + (xr.canScene ? mr.current.planes.length + ' planos, ' + mr.current.meshes + ' mallas' : 'no disponible') + (xr.mr ? ' · máquina ' + (mr.current.phase === 'anchored' ? 'anclada' : 'sin anclar') : ''),
      quality: s.quality,
      volume: s.volume,
      muted: s.muted,
      turn: prefs.current.turn,
      snapDeg: prefs.current.snapDeg,
      vignette: prefs.current.vignette,
      moveSpeed: prefs.current.moveSpeed,
      showHelp: ui.current.helpShown,
      helpLines: HELP,
      dev: s.devMode,
      diag: [
        'FPS ' + renderInfo.fps.toFixed(0) + ' · frame ' + renderInfo.frameMs.toFixed(1) + ' ms',
        'Draw calls ' + renderInfo.calls + ' · ' + (renderInfo.triangles / 1e6).toFixed(2) + ' M triángulos',
        'Mecanismo ' + motion.e.toFixed(3) + ' · telescopio ' + (st && st.telescopeDz ? Object.values(st.telescopeDz)[0].toFixed(1) : '0.0') + ' cm (desfase ' + (st && st.telescopeDy ? Math.abs(Object.values(st.telescopeDy)[0]).toFixed(3) : '0') + ')',
        'XR ' + (xr.sessionMode || '') + ' · ' + (xr.trackingInfo || ''),
        'Memoria ' + (performance.memory ? (performance.memory.usedJSHeapSize / 1048576).toFixed(0) + ' MB' : 'n/d'),
      ],
    }
  }

  function drawHud(s) {
    const msg = s.gameOver ? 'FIN DEL JUEGO' : s.toast
    P.hud.draw((u) => {
      if (!msg) return
      if (s.gameOver) {
        u.panel(0, 0, 1000, 300, 'rgba(60,8,8,0.92)', 30)
        u.text('FIN DEL JUEGO', 500, 82, 60, '#ffffff', 'bold', 'center')
        u.text('Te caíste ' + s.falls + ' veces', 500, 132, 30, '#ffd0d0', '', 'center')
        u.button('restart', 60, 170, 420, 100, 'REINTENTAR', { act: A.restart, color: '#1f7a3f' })
        u.button('inspectMode', 520, 170, 420, 100, 'VUELO LIBRE', { act: A.inspectMode, color: '#1f4f8a' })
      } else {
        u.panel(0, 170, 1000, 120, 'rgba(8,16,24,0.85)', 26)
        u.para(msg, 30, 222, 940, 30, '#ffffff', 1.25, 2)
      }
    })
    P.hud.mesh.position.y = s.gameOver ? -0.05 : -0.24
    P.hud.mesh.visible = !!msg
  }

  return null
}

// mando sencillo (sin modelos externos: funciona sin Internet)
function controllerModel() {
  const g = new THREE.Group()
  const mat = new THREE.MeshStandardMaterial({ color: '#2a2f36', roughness: 0.6, metalness: 0.1 })
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.02, 0.11, 14), mat)
  handle.rotation.x = Math.PI / 2 - 0.5
  handle.position.set(0, -0.01, 0.03)
  g.add(handle)
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.038, 0.007, 8, 24), new THREE.MeshStandardMaterial({ color: '#ff8a00', roughness: 0.5, emissive: '#ff8a00', emissiveIntensity: 0.25 }))
  ring.position.set(0, 0.02, -0.03)
  ring.rotation.x = -0.4
  g.add(ring)
  g.traverse((o) => (o.raycast = () => {}))
  return g
}
