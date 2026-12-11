// SaveManager.js - GUARDADO de preferencias en el navegador del equipo / visor (localStorage).
// Guarda: calidad, volumen/silencio, configuracion VR (mano dominante, locomocion, giro, velocidad, vineta,
// altura), ultimo entorno (virtual / passthrough / escaneo), ultima colocacion MR (ancla) y tutorial completado.
// Todas las lecturas/escrituras estan protegidas: sin almacenamiento (modo privado, bloqueado) la aplicacion
// funciona con los valores por defecto. No se guarda ningun dato personal.
const KEY = 'pasamanos.prefs.v2'

export const DEFAULTS = {
  quality: null, // null = segun el dispositivo
  volume: 0.8,
  muted: false,
  hand: 'right', // mano dominante
  locomotion: 'smooth+room', // 'room' | 'smooth+room' | 'teleport+room'
  turn: 'snap', // 'snap' | 'smooth'
  snapDeg: 30,
  smoothTurnDegS: 90,
  moveSpeed: 1.4, // m/s en VR (caminar)
  vignette: true,
  heightOffset: 0,
  env: 'virtual', // 'virtual' | 'passthrough'
  scan: 'none', // 'none' | 'existing' | 'new'
  mrAnchor: null, // uuid de ancla persistente (Meta Quest Browser) de la ultima colocacion
  mrPlacement: null, // colocacion de respaldo { pos:[x,y,z], yaw } en el espacio local-floor
  mrScale: 1, // 1 = escala tecnica real; 0.1 = maqueta educativa
  tutorialDone: false,
  devMode: false,
}

let cache = null

export function loadPrefs() {
  if (cache) return cache
  let stored = {}
  try {
    const raw = window.localStorage.getItem(KEY)
    if (raw) stored = JSON.parse(raw) || {}
  } catch (e) {
    stored = {}
  }
  cache = { ...DEFAULTS, ...stored }
  return cache
}

export function savePrefs(patch) {
  const p = loadPrefs()
  Object.assign(p, patch)
  try {
    window.localStorage.setItem(KEY, JSON.stringify(p))
  } catch (e) {
    /* sin almacenamiento: se mantiene solo en memoria */
  }
  return p
}

export function resetPrefs() {
  cache = { ...DEFAULTS }
  try {
    window.localStorage.removeItem(KEY)
  } catch (e) {
    /* nada */
  }
  return cache
}
