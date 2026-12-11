// store.js - estado global minimo (sin dependencias). La interfaz se suscribe con useStore(selector).
import { useSyncExternalStore } from 'react'
import { loadPrefs } from '../systems/SaveManager'

const prefs = loadPrefs() // preferencias guardadas (SaveManager)

const state = {
  loaded: false,
  loadProgress: 0,
  loadStage: 'Cargando modelo original…',
  // camara / jugador
  cameraMode: 'first', // 'first' | 'second' | 'third' | 'inspection'
  visitZone: 'acceso',
  visitCutaway: false,
  secondView: 'mecanismo',
  pointerLocked: false,
  nearPanel: false,
  panelOpen: false,
  interactHint: '',
  // mecanismo (espejo de la simulacion para la interfaz, se actualiza ~10 Hz)
  ext: 1,
  motion: 'Detenido',
  speed: 1,
  cylLengthCm: 0,
  arm1Deg: 0,
  arm2Deg: 0,
  animMode: 'procedural', // 'procedural' | 'clip'
  // visualizacion
  explodeLevel: 0,
  guideLines: 'all', // lineas guia del desarme: 'all' (todas) | 'selected' (solo las de las piezas pulsadas)
  show: { FRAME: true, HANDRAIL: true, ARMS: true, LINKAGES: true, CYLINDER: true, FASTENERS: true, OTHER: true },
  xray: false,
  clip: { enabled: false, axis: 'x', value: 0 },
  // en el navegador autonomo del visor (Meta Quest) se parte de MEDIA: menos carga grafica
  quality: ['BAJA', 'MEDIA', 'ALTA', 'ULTRA'].includes(prefs.quality) ? prefs.quality : (typeof navigator !== 'undefined' && /OculusBrowser|Quest/i.test(navigator.userAgent || '') ? 'MEDIA' : 'ALTA'),
  isolate: null, // { kind: 'part'|'group', value }
  selected: null, // datos de la pieza seleccionada
  learning: { active: false, step: 0 },
  demo: { active: false, label: '' },
  help: false,
  uiCompact: true,
  lives: 3,
  maxLives: 3,
  falls: 0,
  gameOver: false,
  fallFlash: 0,
  worldReady: false,
  xr: false, // sesion de realidad virtual activa
  envMode: 'virtual', // 'virtual' (esclusa) | 'passthrough' (Mixed Reality)
  // FINAL2: segunda hoja de la compuerta Miter (components/TwinLeaf.jsx)
  showTwin: true,
  twinReady: false,
  twinProgress: 0,
  // v2 (NuevoPrompt)
  interactionMode: 'operacion', // 'operacion' | 'inspeccion' | 'desarme'
  removedCount: 0, // piezas retiradas a mano en modo DESARME
  inspectingName: null, // pieza fuera del ensamblaje en modo INSPECCION
  mainMenu: typeof navigator === 'undefined' || !navigator.webdriver, // pantalla de bienvenida (no en pruebas automaticas)
  settingsOpen: false,
  creditsOpen: false,
  devMode: !!prefs.devMode, // modo desarrollo (diagnostico)
  volume: prefs.volume,
  muted: !!prefs.muted,
  xrSupported: null, // hay visor WebXR disponible
  toast: '',
  stats: null,
  warnings: [],
}

const listeners = new Set()

export function getState() {
  return state
}

export function setState(patch) {
  const p = typeof patch === 'function' ? patch(state) : patch
  let changed = false
  for (const k of Object.keys(p)) {
    if (state[k] !== p[k]) {
      state[k] = p[k]
      changed = true
    }
  }
  if (changed) listeners.forEach((l) => l())
}

function subscribe(l) {
  listeners.add(l)
  return () => listeners.delete(l)
}

export function useStore(selector) {
  return useSyncExternalStore(subscribe, () => selector(state))
}

let toastTimer = null
export function toast(msg, ms = 2200) {
  setState({ toast: msg })
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => setState({ toast: '' }), ms)
}

// comandos globales (los registra cada componente al montarse)
export const commands = {}
export function registerCommand(name, fn) {
  commands[name] = fn
}
export function run(name, ...args) {
  const f = commands[name]
  if (f) return f(...args)
  return undefined
}
