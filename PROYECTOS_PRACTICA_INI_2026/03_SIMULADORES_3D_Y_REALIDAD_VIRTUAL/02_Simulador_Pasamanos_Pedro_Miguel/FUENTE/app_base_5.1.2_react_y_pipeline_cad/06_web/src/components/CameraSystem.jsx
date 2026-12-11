// CameraSystem.jsx - modos de camara: 1a persona, 2a persona, 3a persona e INSPECCION (orbital).
import { forwardRef, useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import * as THREE from 'three'
import { machine } from './Machine'
import { lock, toLock, fromLock, mirrorPoint } from './Lock'
import { nav } from '../systems/NavSurface'
import { world } from './World'
import { getState, setState, useStore, registerCommand, run, toast } from '../sim/store'
import { cmd } from '../sim/motion'
import { keys } from '../hooks/useKeys'
import { PARAMS, gather, stepCharacter, canStand } from '../sim/physics'
import { xr } from '../xr/state'
import { removePart } from '../systems/Interaction'
import { sfx } from '../systems/AudioManager'

const EYE = 1.65
const EYE_CROUCH = 1.05
export const FALL_LIMIT = 1.6 // m de caida libre que cuestan una vida
const MODES = ['first', 'second', 'third', 'free', 'inspection']
export const MODE_LABEL = { first: '1ª persona', second: '2ª persona', third: '3ª persona', free: 'Cámara libre', inspection: 'Inspección orbital' }
// camara libre (vuelo sin colision)
export const freeCam = { pos: new THREE.Vector3(), yaw: 0, pitch: 0, init: false }

export const player = {
  pos: new THREE.Vector3(),
  vel: new THREE.Vector3(),
  yaw: 0,
  pitch: 0,
  onGround: false,
  ground: null,
  crouch: false,
  blocked: false,
  dist3: 3.2,
}

function easeInOut(t) {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2
}

// ---------------------------------------------------------------------------- vistas predefinidas
export function presetViews() {
  const bb = machine.bbox
  const C = bb.getCenter(new THREE.Vector3())
  const S = bb.getSize(new THREE.Vector3())
  const a = machine.anchors
  const deck = new THREE.Vector3(C.x, 0.3, C.z)
  const L = S.z
  const v = (x, y, z) => new THREE.Vector3(x, y, z)
  return {
    GENERAL: { pos: v(C.x + 9, 5.5, C.z + 9), target: deck },
    FRONTAL: { pos: v(C.x + L * 0.62, 0.6, C.z), target: deck },
    POSTERIOR: { pos: v(C.x - L * 0.62, 0.6, C.z), target: deck },
    'LATERAL IZQUIERDA': { pos: v(C.x + 0.4, 1.6, bb.max.z + 7), target: v(C.x, 0.2, C.z) },
    'LATERAL DERECHA': { pos: v(C.x + 0.4, 1.6, bb.min.z - 7), target: v(C.x, 0.2, C.z) },
    SUPERIOR: { pos: v(C.x + 0.01, L * 0.95, C.z), target: v(C.x, 0, C.z) },
    INFERIOR: { pos: v(C.x + 3.2, bb.min.y + 0.4, C.z), target: v(C.x, 0.2, C.z) },
    ISOMÉTRICA: { pos: v(C.x + L * 0.45, L * 0.35, C.z + L * 0.45), target: deck },
    CILINDRO: { pos: a.cylinder.clone().add(v(1.3, 0.55, 0.35)), target: a.cylinder.clone() },
    BIELAS: { pos: a.shaft1.clone().add(v(1.6, 0.7, -1.4)), target: a.link.clone().lerp(a.shaft1, 0.8) },
    PASAMANOS: { pos: a.handrail.clone().add(v(3.2, 1.6, -2.6)), target: a.handrail.clone().add(v(0, 0.4, -2.5)) },
    ...(a.telescope ? { TELESCOPIO: { pos: a.telescope.clone().add(v(-1.25, 0.3, 0.6)), target: a.telescope.clone().add(v(0, -0.05, 0.1)) } } : {}),
    ...lockViews(C, deck),
  }
}

// FINAL2: compuerta Miter completa (dos hojas) y vista general de la segunda hoja
function lockViews(C, deck) {
  if (!lock.ready) return {}
  const mid = C.clone().lerp(mirrorPoint(C), 0.5).setY(0)
  const ex = new THREE.Vector3().setFromMatrixColumn(lock.frame, 0)
  const ez = new THREE.Vector3().setFromMatrixColumn(lock.frame, 2)
  // la hoja va de la bisagra (+Z del modelo) al encuentro miter (-Z): la V apunta hacia apex * ex
  const apex = Math.sign(ex.dot(new THREE.Vector3(0, 0, -1))) || 1
  const gen = { pos: new THREE.Vector3(C.x + 9, 5.5, C.z + 9), target: deck }
  return {
    ESCLUSA: { pos: mid.clone().addScaledVector(ex, -apex * 24).addScaledVector(ez, 2).setY(17), target: mid.clone().addScaledVector(ex, apex * 4).setY(-0.5) },
    'HOJA 2': { pos: mirrorPoint(gen.pos), target: mirrorPoint(gen.target) },
  }
}

// nombres de camaras guiadas del NuevoPrompt (alias de las vistas existentes)
export const VIEW_ALIAS = { TRASERA: 'POSTERIOR', IZQUIERDA: 'LATERAL IZQUIERDA', DERECHA: 'LATERAL DERECHA', BIELA: 'BIELAS' }

export function secondViews() {
  const a = machine.anchors
  const bb = machine.bbox
  const v = (x, y, z) => new THREE.Vector3(x, y, z)
  return {
    mecanismo: { label: 'Cámara del mecanismo', pos: a.shaft1.clone().add(v(2.2, 2.2, 0.8)) },
    panel: { label: 'Cámara del panel', pos: world.spawn ? world.spawn.clone().add(v(-2.0, 2.4, 2.5)) : v(3, 3, bb.max.z) },
    pasamanos: { label: 'Cámara del pasamanos', pos: a.handrail.clone().add(v(-1.6, 1.8, -3.5)) },
    cilindro: { label: 'Cámara del cilindro', pos: a.cylinder.clone().add(v(1.2, 0.9, 1.2)) },
  }
}

export default function CameraSystem() {
  const { camera, gl, scene } = useThree()
  const mode = useStore((s) => s.cameraMode)
  const xrOn = useStore((s) => s.xr)
  const inspectingName = useStore((s) => s.inspectingName)
  const worldReady = useStore((s) => s.worldReady)
  const orbit = useRef()
  const tween = useRef(null)
  const avatar = useRef()
  const rc = useMemo(() => {
    const r = new THREE.Raycaster()
    r.layers.enable(30) // mallas agrupadas por lotes (render/Batching.js)
    return r
  }, [])
  const tmp = useMemo(() => ({ v: new THREE.Vector3(), d: new THREE.Vector3(), q: new THREE.Quaternion() }), [])
  const spawned = useRef(false)

  // ---------------------------------------------------------------- spawn
  useEffect(() => {
    if (!worldReady || spawned.current || !world.spawn) return
    spawned.current = true
    player.pos.copy(world.spawn)
    player.yaw = world.spawnYaw || 0
    player.pitch = 0
    player.vel.set(0, 0, 0)
    if (getState().cameraMode === 'first') {
      camera.position.copy(player.pos).add(new THREE.Vector3(0, EYE, 0))
      camera.quaternion.setFromEuler(new THREE.Euler(0, player.yaw, 0, 'YXZ'))
      return
    }
    const p = presetViews().GENERAL
    camera.position.copy(p.pos)
    if (orbit.current) {
      orbit.current.target.copy(p.target)
      orbit.current.update()
    }
  }, [worldReady, camera])

  // ---------------------------------------------------------------- comandos
  useEffect(() => {
    registerCommand('setMode', (m) => {
      const cur = getState().cameraMode
      if (m === cur) return
      if (m === 'free') {
        // arranca donde esta la camara
        const e = new THREE.Euler().setFromQuaternion(camera.quaternion, 'YXZ')
        freeCam.pos.copy(camera.position)
        freeCam.yaw = e.y
        freeCam.pitch = e.x
        freeCam.init = true
      }
      if (m === 'inspection') {
        if (document.pointerLockElement) document.exitPointerLock()
        const t = new THREE.Vector3()
        camera.getWorldDirection(t)
        if (orbit.current) orbit.current.target.copy(camera.position).addScaledVector(t, 4)
      } else if (cur === 'inspection') {
        // el jugador aparece donde estaba (o en la plataforma)
        if (!player.pos.lengthSq()) player.pos.copy(world.spawn)
      }
      setState({ cameraMode: m, panelOpen: false, uiCompact: m === 'first' || m === 'third' })
      toast('Cámara: ' + MODE_LABEL[m])
    })
    registerCommand('camPos', () => camera.getWorldPosition(new THREE.Vector3()).toArray())
    // Puntos del recorrido de entrega. Todas sus posiciones se expresan en el marco local lock.
    const localVector = (a) => {
      const p = a?.isVector3 ? a.toArray() : a
      return Array.isArray(p) && p.length >= 3 ? fromLock(p[0], p[1], p[2]) : null
    }
    registerCommand('visitGo', (zone = 'acceso') => {
      const layout = world.visitLayout
      const alias = zone === 'esclusa' ? 'exclusa' : zone === 'exclusa' ? 'esclusa' : zone
      const point = layout?.points?.[zone] || layout?.points?.[alias] || layout?.spawns?.[zone] || layout?.spawns?.[alias]
      if (!point) return false
      const coords = Array.isArray(point) ? point : point.position || point.pos
      const p = localVector(coords)
      if (!p || !Number.isFinite(p.x + p.y + p.z)) return false
      if (document.pointerLockElement) document.exitPointerLock()
      tween.current = null
      player.pos.copy(p)
      player.vel.set(0, 0, 0)
      player.yaw = lock.yaw + (Array.isArray(point) ? point[3] || 0 : point.yaw || 0)
      player.pitch = Array.isArray(point) ? 0 : point.pitch || 0
      player.crouch = false
      player.onGround = false
      player.ground = null
      player.blocked = false
      const ph = phys.current
      ph.cands = []
      ph.candT = 0
      ph.safe = []
      ph.airPeak = null
      ph.eyeY = p.y + EYE
      ph.invuln = 1
      camera.position.set(p.x, p.y + EYE, p.z)
      camera.quaternion.setFromEuler(new THREE.Euler(player.pitch, player.yaw, 0, 'YXZ'))
      setState({ cameraMode: 'first', visitZone: zone, panelOpen: false, uiCompact: true, gameOver: false, nearPanel: false })
      return true
    })
    registerCommand('visitStart', (zone) => {
      const result = run('visitGo', zone || world.visitLayout?.start || (world.visitLayout?.points?.acceso ? 'acceso' : 'esclusa'))
      if (result) setState({ mainMenu: false })
      return result
    })
    registerCommand('visitView', (name = 'general') => {
      const views = world.visitLayout?.views || {}
      const alias = name === 'esclusa' ? 'exclusa' : name === 'exclusa' ? 'esclusa' : name
      const point = views[name] || views[alias] || views[name.toLowerCase()] || views.general
      if (!point) return false
      const pos = localVector(point.position || point.pos)
      const target = localVector(point.target)
      if (!pos || !target) return false
      run('viewTo', pos, target, 0.75)
      return true
    })
    // teletransporte del personaje (VR): solo a superficies transitables donde quepa de pie
    registerCommand('teleportPlayer', (p) => {
      const cands = gather(p, colliderLists(), 3.2)
      if (!canStand(p, cands)) return false
      player.pos.copy(p)
      player.vel.set(0, 0, 0)
      phys.current.airPeak = null
      phys.current.invuln = 0.5
      phys.current.candT = 0
      return true
    })
    // destino de teletransporte: el personaje cabe de pie (sin barandales, mecanismos ni paredes)
    registerCommand('canTeleport', (p) => canStand(p, gather(p, colliderLists(), 3.2)))
    registerCommand('cycleMode', () => {
      const cur = getState().cameraMode
      run('setMode', MODES[(MODES.indexOf(cur) + 1) % MODES.length])
    })
    registerCommand('view', (name, dur = 1.2) => {
      const views = presetViews()
      const p = views[name] || views[VIEW_ALIAS[name]]
      if (!p) return
      if (getState().cameraMode !== 'inspection') run('setMode', 'inspection')
      tween.current = { t: 0, dur, fromPos: camera.position.clone(), fromTgt: orbit.current ? orbit.current.target.clone() : new THREE.Vector3(), toPos: p.pos.clone(), toTgt: p.target.clone() }
    })
    registerCommand('viewTo', (pos, target, dur = 1.2) => {
      if (getState().cameraMode !== 'inspection') run('setMode', 'inspection')
      tween.current = { t: 0, dur, fromPos: camera.position.clone(), fromTgt: orbit.current.target.clone(), toPos: pos.clone(), toTgt: target.clone() }
    })
    registerCommand('focusSelected', () => {
      const p = machine.selectedPart
      if (!p) return toast('Selecciona una pieza primero')
      const b = new THREE.Box3().setFromObject(p)
      const c = b.getCenter(new THREE.Vector3())
      const r = Math.max(0.12, b.getSize(new THREE.Vector3()).length())
      const dist = r * 2.2 + 0.25
      // buscar una direccion con vision directa de la pieza (sin piezas delante)
      const cur = camera.position.clone().sub(c).normalize()
      const cands = [cur, new THREE.Vector3(1, 0.4, 0), new THREE.Vector3(-1, 0.4, 0), new THREE.Vector3(0, 1, 0.01),
        new THREE.Vector3(0, -1, 0.01), new THREE.Vector3(0, 0.3, 1), new THREE.Vector3(0, 0.3, -1),
        new THREE.Vector3(1, -0.5, 1), new THREE.Vector3(-1, -0.5, -1), new THREE.Vector3(1, 1, -1), new THREE.Vector3(-1, 1, 1)]
      let best = cur
      const ray = new THREE.Raycaster()
      ray.layers.enable(30)
      const inPart = (o) => { while (o) { if (o === p) return true; o = o.parent } return false }
      for (const d of cands) {
        d.normalize()
        const from = c.clone().addScaledVector(d, dist)
        ray.set(from, d.clone().negate())
        ray.far = dist + r
        const h = ray.intersectObjects(machine.meshes.filter((m) => m.visible), false)[0]
        if (h && inPart(h.object)) { best = d; break }
      }
      run('viewTo', c.clone().addScaledVector(best, dist), c, 0.9)
    })
    registerCommand('respawn', () => {
      player.pos.copy(world.spawn)
      player.vel.set(0, 0, 0)
      player.yaw = world.spawnYaw || 0
      player.pitch = 0
      phys.current.safe = []
      phys.current.airPeak = null
      phys.current.invuln = 1.0
    })
    registerCommand('restartGame', () => {
      run('respawn')
      setState({ lives: getState().maxLives, gameOver: false, falls: 0 })
      toast('Nueva partida: ' + getState().maxLives + ' vidas')
    })
    registerCommand('goStair', () => {
      const a = machine.anchors.stairBox
      if (!a) return
      player.pos.set((a.min.x + a.max.x) / 2, 0.2, a.min.z - 0.6)
      player.vel.set(0, 0, 0)
      player.yaw = 0
    })
  }, [camera])

  // ---------------------------------------------------------------- raton / pointer lock / teclado
  useEffect(() => {
    const el = gl.domElement
    let down = null
    const onMove = (e) => {
      if (document.pointerLockElement === el) {
        if (getState().cameraMode === 'free') {
          freeCam.yaw -= e.movementX * 0.0022
          freeCam.pitch = THREE.MathUtils.clamp(freeCam.pitch - e.movementY * 0.0022, -1.5, 1.5)
          return
        }
        player.yaw -= e.movementX * 0.0022
        player.pitch = THREE.MathUtils.clamp(player.pitch - e.movementY * 0.0022, -1.35, 1.35)
      } else if (down && ['first', 'third', 'free'].includes(getState().cameraMode)) {
        // Arrastrar también permite mirar en navegadores que no conceden pointer lock.
        const dx = e.clientX - down.lastX
        const dy = e.clientY - down.lastY
        down.lastX = e.clientX
        down.lastY = e.clientY
        if (getState().cameraMode === 'free') {
          freeCam.yaw -= dx * 0.003
          freeCam.pitch = THREE.MathUtils.clamp(freeCam.pitch - dy * 0.003, -1.5, 1.5)
        } else {
          player.yaw -= dx * 0.003
          player.pitch = THREE.MathUtils.clamp(player.pitch - dy * 0.003, -1.35, 1.35)
        }
      }
    }
    const onDown = (e) => {
      down = { x: e.clientX, y: e.clientY, lastX: e.clientX, lastY: e.clientY }
      if (document.pointerLockElement !== el && ['first', 'third', 'free'].includes(getState().cameraMode)) el.setPointerCapture?.(e.pointerId)
    }
    const onUp = (e) => {
      const m = getState().cameraMode
      const clicked = down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5
      down = null
      if (!clicked) return
      if (m !== 'inspection' && m !== 'second' && document.pointerLockElement !== el && !(getState().interactionMode === 'desarme' && m === 'free')) {
        try {
          const request = el.requestPointerLock?.()
          request?.catch?.(() => toast('Arrastra sobre la escena para mirar alrededor.'))
        } catch {
          toast('Arrastra sobre la escena para mirar alrededor.')
        }
        return
      }
      // seleccion: centro de pantalla con puntero bloqueado; posicion del raton en otros modos
      const ndc = document.pointerLockElement === el ? new THREE.Vector2(0, 0) : new THREE.Vector2((e.offsetX / el.clientWidth) * 2 - 1, -(e.offsetY / el.clientHeight) * 2 + 1)
      rc.setFromCamera(ndc, camera)
      const hb = rc.intersectObjects(world.buttons, false)[0]
      if (hb && hb.distance < 4) return run('pressPanel', hb.object.userData.panelButton)
      const p = machine.pick && machine.pick(rc)
      if (p && getState().interactionMode === 'desarme') {
        // DESARME: retirar la pieza si la logica de montaje lo permite
        const r = removePart(p)
        const at = p.getWorldPosition(new THREE.Vector3())
        if (r.ok) {
          sfx[p.userData.isFastener ? 'pin' : 'metal'](at)
          toast((p.userData.isFastener ? 'Desenroscando: ' : 'Retirando: ') + (p.userData.inventorName || 'pieza'))
        } else if (r.reason === 'bloqueada') {
          const n = r.blockers.length
          toast('Primero retira ' + n + ' elemento' + (n > 1 ? 's' : '') + ' de tornillería que la sujeta' + (n > 1 ? 'n' : '') + ' (resaltados)', 3200)
          run('highlightParts', r.blockers)
        }
      }
    }
    // doble clic: centrar la camara en la pieza (PC)
    const onDbl = (e) => {
      if (getState().cameraMode !== 'inspection') return
      const ndc = new THREE.Vector2((e.offsetX / el.clientWidth) * 2 - 1, -(e.offsetY / el.clientHeight) * 2 + 1)
      rc.setFromCamera(ndc, camera)
      const p = machine.pick && machine.pick(rc)
      if (p) run('focusSelected')
    }
    const onWheel = (e) => {
      if (getState().cameraMode === 'third') player.dist3 = THREE.MathUtils.clamp(player.dist3 + Math.sign(e.deltaY) * 0.35, 1.4, 9)
    }
    const onLock = () => setState({ pointerLocked: document.pointerLockElement === el })
    const onCancel = () => { down = null }
    el.addEventListener('pointermove', onMove)
    el.addEventListener('pointerdown', onDown)
    el.addEventListener('pointerup', onUp)
    el.addEventListener('pointercancel', onCancel)
    el.addEventListener('dblclick', onDbl)
    el.addEventListener('wheel', onWheel, { passive: true })
    document.addEventListener('pointerlockchange', onLock)
    return () => {
      el.removeEventListener('pointermove', onMove)
      el.removeEventListener('pointerdown', onDown)
      el.removeEventListener('pointerup', onUp)
      el.removeEventListener('pointercancel', onCancel)
      el.removeEventListener('dblclick', onDbl)
      el.removeEventListener('wheel', onWheel)
      document.removeEventListener('pointerlockchange', onLock)
    }
  }, [gl, camera, rc])

  useEffect(() => {
    const onKey = (e) => {
      if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return
      const k = e.key.toLowerCase()
      if (k === 'v') run('cycleMode')
      else if (k === 'e') interact()
      else if (k === 'f') run('focusSelected')
      else if (k === 'r') cmd.reset()
      else if (k === 'h' || k === '?') setState({ help: !getState().help })
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  function interact() {
    const s = getState()
    if (!world.panel) return
    const pp = world.panel.getWorldPosition(new THREE.Vector3())
    const near = player.pos.distanceTo(pp) < 2.6 || (s.cameraMode === 'inspection' && camera.position.distanceTo(pp) < 4)
    if (!near) return toast('Acércate a la consola de operación (plataforma)')
    rc.setFromCamera(new THREE.Vector2(0, 0), camera)
    const hb = rc.intersectObjects(world.buttons, false)[0]
    if (hb && hb.distance < 4) return run('pressPanel', hb.object.userData.panelButton)
    setState({ panelOpen: !s.panelOpen })
  }

  // ---------------------------------------------------------------- fisica del jugador (colision real)
  // las superficies de navegacion (NavSurface.jsx) dan apoyo continuo sobre la rejilla: no se hunde entre las barras
  const colliderLists = () => [world.colliders || [], machine.meshes, nav.meshes]
  const phys = useRef({ cands: [], candT: 0, safe: [], safeT: 0, airPeak: null, invuln: 0, eyeY: null, bob: 0 })

  function inputDir(forward) {
    const right = new THREE.Vector3(-forward.z, 0, forward.x)
    const d = new THREE.Vector3()
    if (keys.w) d.add(forward)
    if (keys.s) d.sub(forward)
    if (keys.d) d.add(right)
    if (keys.a) d.sub(right)
    if (d.lengthSq() > 0) d.normalize()
    return d
  }

  function loseLife() {
    const s = getState()
    const lives = Math.max(0, s.lives - 1)
    const ph = phys.current
    ph.invuln = 1.6
    ph.airPeak = null
    player.vel.set(0, 0, 0)
    const back = ph.safe.length > 3 ? ph.safe[ph.safe.length - 4] : ph.safe[0]
    player.pos.copy(back || world.spawn)
    setState({ lives, falls: s.falls + 1, fallFlash: Date.now(), gameOver: lives <= 0 })
    if (lives > 0) toast('¡Caída! Has perdido una vida (' + lives + ' restantes)', 2600)
  }

  // agua de la camara: rectangulo en el marco local de la esclusa (Lock.js)
  function inWater(p) {
    const q = lock.ready ? toLock(p, tmp.d) : p
    return (world.waterRects || [world.waterRect]).some((r) => q.x > r[0] && q.x < r[1] && q.z > r[2] && q.z < r[3])
  }

  // ov: entrada externa (mandos de realidad virtual, xr/XRSystem.jsx) en lugar del teclado
  function stepPlayer(dt, forward, ov) {
    const s = getState()
    const ph = phys.current
    if (s.gameOver || s.mainMenu || s.visitPaused) return
    // candidatos cercanos (se renuevan 10 veces por segundo)
    ph.candT -= dt
    if (ph.candT <= 0) {
      ph.cands = gather(player.pos, colliderLists(), 3.2)
      ph.candT = 0.1
      player.cands = ph.cands
    }
    // agacharse (C o Ctrl): solo se levanta si cabe de pie
    if (keys.crouch || (ov && ov.crouch)) player.crouch = true
    else if (player.crouch && canStand(player.pos, ph.cands)) player.crouch = false
    const input = ov ? { dir: ov.dir, run: ov.run, jump: ov.jump } : { dir: inputDir(forward), run: keys.shift, jump: keys.space }
    const n = PARAMS.substeps
    const wasGround = player.onGround
    for (let i = 0; i < n; i++) stepCharacter(player, input, dt / n, ph.cands)
    // deteccion de caidas (solo modos de personaje): altura perdida desde el ultimo apoyo
    ph.invuln = Math.max(0, ph.invuln - dt)
    if (player.onGround) {
      if (ph.airPeak !== null && ph.airPeak - player.pos.y > FALL_LIMIT && ph.invuln <= 0) {
        loseLife()
        return
      }
      ph.airPeak = null
      // puntos seguros: apoyo completo y estable
      ph.safeT -= dt
      if (ph.safeT <= 0 && player.ground && player.ground.count >= 5) {
        ph.safe.push(player.pos.clone())
        if (ph.safe.length > 12) ph.safe.shift()
        ph.safeT = 0.35
      }
    } else {
      if (wasGround || ph.airPeak === null) ph.airPeak = Math.max(player.pos.y, ph.airPeak ?? -Infinity)
      ph.airPeak = Math.max(ph.airPeak, player.pos.y)
      if (ph.airPeak - player.pos.y > FALL_LIMIT && ph.invuln <= 0) {
        loseLife()
        return
      }
    }
    const lowestFloor = world.visitLayout?.minY ?? world.ground
    if (player.pos.y < lowestFloor - 3) loseLife()
    // agua de la esclusa: caer al agua cuesta una vida (se reaparece en el ultimo punto seguro)
    else if (world.waterRect && player.pos.y < world.waterLevel - 0.3 && ph.invuln <= 0 && inWater(player.pos)) {
      toast('¡Caíste al agua de la esclusa!', 2200)
      loseLife()
      return
    }
    // proximidad a la consola
    if (world.panel) {
      const near = player.pos.distanceTo(world.panel.getWorldPosition(tmp.v)) < 2.6
      if (near !== getState().nearPanel) setState({ nearPanel: near })
    }
    // El nombre de la sala sigue la posición real, también al caminar entre destinos del menú.
    if (world.visitLayout?.bounds && lock.ready) {
      const q = toLock(player.pos, tmp.d)
      const b = world.visitLayout.bounds.find((r) => q.x >= r.x0 && q.x <= r.x1 && q.z >= r.z0 && q.z <= r.z1 && q.y >= (r.y0 ?? -Infinity) && q.y <= (r.y1 ?? Infinity))
      if (b && getState().visitZone !== b.zone) setState({ visitZone: b.zone })
    }
  }

  useFrame((_, dtRaw) => {
    const dt = Math.min(dtRaw, 0.05)
    const m = getState().cameraMode
    if (xr.presenting) {
      // realidad virtual: la camara la mueve el visor; aqui solo la fisica del personaje
      if (avatar.current) avatar.current.visible = m === 'third'
      if ((m === 'first' || m === 'third') && world.spawn && xr.input) stepPlayer(dt, null, xr.input)
      if (avatar.current) {
        avatar.current.position.copy(player.pos)
        avatar.current.rotation.y = player.yaw
        avatar.current.scale.y = player.crouch ? 0.66 : 1
      }
      return
    }
    if (avatar.current) avatar.current.visible = m === 'second' || m === 'third'
    if (m === 'inspection') {
      if (tween.current && orbit.current) {
        const tw = tween.current
        tw.t = Math.min(1, tw.t + dt / tw.dur)
        const k = easeInOut(tw.t)
        camera.position.lerpVectors(tw.fromPos, tw.toPos, k)
        orbit.current.target.lerpVectors(tw.fromTgt, tw.toTgt, k)
        orbit.current.update()
        if (tw.t >= 1) tween.current = null
      }
      return
    }
    if (m === 'free') {
      if (!freeCam.init) {
        freeCam.pos.copy(camera.position)
        freeCam.init = true
      }
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(freeCam.pitch, freeCam.yaw, 0, 'YXZ'))
      const f = new THREE.Vector3(0, 0, -1).applyQuaternion(q)
      const r = new THREE.Vector3(1, 0, 0).applyQuaternion(q)
      const v = new THREE.Vector3()
      if (keys.w) v.add(f)
      if (keys.s) v.sub(f)
      if (keys.d) v.add(r)
      if (keys.a) v.sub(r)
      if (keys.space) v.y += 1
      if (keys.crouch) v.y -= 1
      if (v.lengthSq()) v.normalize().multiplyScalar((keys.shift ? 6 : 2.2) * dt)
      freeCam.pos.add(v)
      camera.position.copy(freeCam.pos)
      camera.quaternion.copy(q)
      return
    }
    if (!world.spawn) return
    const fwdYaw = new THREE.Vector3(-Math.sin(player.yaw), 0, -Math.cos(player.yaw))
    if (m === 'first') {
      stepPlayer(dt, fwdYaw)
      const ph = phys.current
      const target = player.pos.y + (player.crouch ? EYE_CROUCH : EYE)
      ph.eyeY = ph.eyeY === null || Math.abs(ph.eyeY - target) > 1.2 ? target : ph.eyeY + (target - ph.eyeY) * (1 - Math.exp(-dt * 14))
      const hs = Math.hypot(player.vel.x, player.vel.z)
      if (player.onGround && hs > 0.2) ph.bob += dt * (6 + hs * 2.2)
      const bob = player.onGround ? Math.sin(ph.bob) * Math.min(0.03, hs * 0.012) : 0
      camera.position.set(player.pos.x, ph.eyeY + bob, player.pos.z)
      camera.quaternion.setFromEuler(new THREE.Euler(player.pitch, player.yaw, 0, 'YXZ'))
    } else if (m === 'third') {
      stepPlayer(dt, fwdYaw)
      const head = new THREE.Vector3(player.pos.x, player.pos.y + (player.crouch ? 1.0 : 1.55), player.pos.z)
      const dir = new THREE.Vector3(Math.sin(player.yaw) * Math.cos(player.pitch * 0.6), Math.sin(-player.pitch * 0.6) + 0.5, Math.cos(player.yaw) * Math.cos(player.pitch * 0.6)).normalize()
      let dist = player.dist3
      rc.set(head, dir)
      rc.far = dist
      const h = rc.intersectObjects(phys.current.cands, false).find((x) => x.object.visible !== false)
      rc.far = Infinity
      if (h) dist = Math.max(0.5, h.distance - 0.25)
      const want = head.clone().addScaledVector(dir, dist)
      camera.position.lerp(want, 1 - Math.exp(-dt * 10))
      camera.lookAt(head)
    } else if (m === 'second') {
      const sv = secondViews()[getState().secondView] || secondViews().mecanismo
      camera.position.lerp(sv.pos, 1 - Math.exp(-dt * 4))
      const head = new THREE.Vector3(player.pos.x, player.pos.y + 1.2, player.pos.z)
      const cur = new THREE.Vector3()
      camera.getWorldDirection(cur)
      const want = head.clone().sub(camera.position).normalize()
      cur.lerp(want, 1 - Math.exp(-dt * 6)).normalize()
      camera.lookAt(camera.position.clone().add(cur))
      // controles relativos a la camara observadora
      const f = new THREE.Vector3()
      camera.getWorldDirection(f)
      f.y = 0
      if (f.lengthSq() < 1e-6) f.set(0, 0, -1)
      f.normalize()
      stepPlayer(dt, f)
      const mv = new THREE.Vector3((keys.d ? 1 : 0) - (keys.a ? 1 : 0), 0, (keys.w ? 1 : 0) - (keys.s ? 1 : 0))
      if (mv.lengthSq() > 0) player.yaw = Math.atan2(-(f.x * mv.z - f.z * mv.x), -(f.z * mv.z + f.x * mv.x))
    }
    if (avatar.current) {
      avatar.current.position.copy(player.pos)
      avatar.current.rotation.y = player.yaw
      avatar.current.scale.y = player.crouch ? 0.66 : 1
    }
  })

  return (
    <>
      <OrbitControls
        ref={orbit}
        makeDefault
        enabled={mode === 'inspection' && !xrOn && !inspectingName}
        enableDamping
        dampingFactor={0.09}
        minDistance={0.25}
        maxDistance={70}
        maxPolarAngle={Math.PI * 0.97}
        zoomSpeed={0.9}
      />
      <Avatar ref={avatar} />
    </>
  )
}

// avatar industrial sencillo (casco amarillo, chaleco reflectivo)
const Avatar = forwardRef(function Avatar(_, ref) {
  return (
    <group ref={ref} visible={false}>
      <mesh position={[0, 0.9, 0]} castShadow>
        <capsuleGeometry args={[0.22, 0.75, 6, 12]} />
        <meshStandardMaterial color="#2b4a6f" roughness={0.7} />
      </mesh>
      <mesh position={[0, 1.08, 0]} castShadow>
        <cylinderGeometry args={[0.235, 0.235, 0.42, 16]} />
        <meshStandardMaterial color="#ff7a00" roughness={0.6} emissive="#ff7a00" emissiveIntensity={0.15} />
      </mesh>
      <mesh position={[0, 1.55, 0]} castShadow>
        <sphereGeometry args={[0.13, 16, 12]} />
        <meshStandardMaterial color="#e0b99a" roughness={0.8} />
      </mesh>
      <mesh position={[0, 1.64, 0]} castShadow>
        <sphereGeometry args={[0.15, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <meshStandardMaterial color="#f5c400" roughness={0.4} />
      </mesh>
      <mesh position={[0, 1.55, -0.12]}>
        <boxGeometry args={[0.16, 0.05, 0.02]} />
        <meshStandardMaterial color="#222" />
      </mesh>
    </group>
  )
})
