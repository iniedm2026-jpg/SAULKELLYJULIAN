// Preferencias del usuario: calidad gráfica, controles (personalizables) y audio.
// Se guardan en localStorage (solo comodidad local; si no hay almacenamiento, se usan los valores por defecto).

const KEY = 'miraflores.prefs.v1';

export const PRESETS = {
  bajo:  { label: 'Bajo',  resolution: 0.75, shadows: 'off',  shadowSize: 1024, reflections: 'cielo', post: false, bloom: false, treeDensity: 0.25, viewDistance: 0.6, cloudRes: 256, aniso: 2,  waterDetail: 0 },
  medio: { label: 'Medio', resolution: 1.0,  shadows: 'bajas', shadowSize: 2048, reflections: 'cielo', post: true,  bloom: false, treeDensity: 0.5,  viewDistance: 0.8, cloudRes: 512, aniso: 4,  waterDetail: 1 },
  alto:  { label: 'Alto',  resolution: 1.0,  shadows: 'altas', shadowSize: 4096, reflections: 'completos', post: true, bloom: true, treeDensity: 0.8, viewDistance: 1.0, cloudRes: 512, aniso: 8, waterDetail: 2 },
  ultra: { label: 'Ultra', resolution: 1.25, shadows: 'altas', shadowSize: 4096, reflections: 'completos', post: true, bloom: true, treeDensity: 1.0, viewDistance: 1.0, cloudRes: 1024, aniso: 16, waterDetail: 2 },
  // VR: perfil para visores Meta Quest (se elige solo en Quest Browser; el modo PC no cambia)
  quest: { label: 'Visor Quest', resolution: 1.0, shadows: 'off', shadowSize: 1024, reflections: 'cielo', post: false, bloom: false, treeDensity: 0.3, viewDistance: 0.6, cloudRes: 256, aniso: 4, waterDetail: 0 },
};

// VR: el navegador de los visores Meta Quest (para elegir el perfil gráfico «quest» y la profundidad estándar)
export const ES_QUEST = typeof navigator !== 'undefined' && /OculusBrowser|Quest|Pacific/i.test(navigator.userAgent || '');

export const ACTIONS = [
  { id: 'forward', label: 'Avanzar', def: 'KeyW' },
  { id: 'back', label: 'Retroceder', def: 'KeyS' },
  { id: 'left', label: 'Izquierda', def: 'KeyA' },
  { id: 'right', label: 'Derecha', def: 'KeyD' },
  { id: 'run', label: 'Movimiento rápido', def: 'ShiftLeft' },
  { id: 'jump', label: 'Saltar / subir (cámara libre)', def: 'Space' },
  { id: 'down', label: 'Bajar (cámara libre)', def: 'ControlLeft' },
  { id: 'view', label: 'Primera / tercera persona', def: 'KeyC' },
  { id: 'fly', label: 'Cámara libre de inspección', def: 'KeyF' },
  { id: 'safe', label: 'Volver a un punto seguro', def: 'KeyR' },
  { id: 'interact', label: 'Interactuar', def: 'KeyE' },
  { id: 'gates', label: 'Panel de compuertas', def: 'KeyG' },
  { id: 'aerial', label: 'Vista aérea', def: 'KeyV' },
  { id: 'hud', label: 'Ocultar / mostrar interfaz', def: 'KeyH' },
  { id: 'map', label: 'Mapa completo', def: 'KeyM' },                      // V5.0
  { id: 'mapNorth', label: 'Minimapa: norte o rumbo arriba', def: 'KeyN' },
  { id: 'mapIn', label: 'Minimapa: acercar', def: 'Equal' },
  { id: 'mapOut', label: 'Minimapa: alejar', def: 'Minus' },
];

const DEFAULTS = {
  preset: 'alto',
  custom: {},              // sobrescrituras sobre el preset
  timeOfDay: 'mañana',
  fov: 70,
  sensitivity: 1.0,
  invertY: false,
  volume: 0.6,
  muted: false,
  showFps: false,
  minimap: true, mapSize: 'mediano', mapHeadingUp: false, mapZoom: 1.2, reduceMotion: false,   // V5.0
  keys: Object.fromEntries(ACTIONS.map(a => [a.id, a.def])),
  // VR (Meta Quest): controles, comodidad y menú en la mano
  vr: {
    perfil: 'preferido',        // preferido: izq. ↕ avanzar, izq. ↔ girar, der. ↔ lateral · convencional: izq. caminar, der. girar
    giro: 'pasos45',            // pasos30 | pasos45 | continuo
    velGiro: 120,               // °/s del giro continuo
    velocidad: 2.0,             // m/s al caminar con el joystick
    zonaMuerta: 0.18,
    vineta: true,               // viñeta de comodidad al moverse o girar
    postura: 'pie',             // pie | sentado
    alturaExtra: 0,             // m que se suman a la altura real (sentado o ajuste fino)
    manoMenu: 'izquierda',      // izquierda | derecha
    vibracion: true,
    calidad: 'auto',            // auto | alta | media | baja
    ayudaVista: false,          // ayuda inicial ya mostrada
  },
};

function load() {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) { const d = structuredClone(DEFAULTS); if (ES_QUEST) d.preset = 'quest'; return d; }
    const p = JSON.parse(raw);
    return { ...structuredClone(DEFAULTS), ...p, keys: { ...DEFAULTS.keys, ...(p.keys || {}) }, custom: { ...(p.custom || {}) }, vr: { ...structuredClone(DEFAULTS.vr), ...(p.vr || {}) } };
  } catch { return structuredClone(DEFAULTS); }
}

export const settings = load();

export function save() {
  try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* sin almacenamiento: no pasa nada */ }
}

export function quality() {
  const base = PRESETS[settings.preset] || PRESETS.alto;
  return { ...base, ...settings.custom };
}

export function resetKeys() { settings.keys = { ...DEFAULTS.keys }; save(); }

export function keyLabel(code) {
  if (!code) return '—';
  const map = { Space: 'Espacio', ShiftLeft: 'Shift', ShiftRight: 'Shift der.', ControlLeft: 'Ctrl', ControlRight: 'Ctrl der.',
    AltLeft: 'Alt', Escape: 'Esc', Tab: 'Tab', Enter: 'Intro', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→' };
  if (map[code]) return map[code];
  if (code.startsWith('Key')) return code.slice(3);
  if (code.startsWith('Digit')) return code.slice(5);
  return code;
}
