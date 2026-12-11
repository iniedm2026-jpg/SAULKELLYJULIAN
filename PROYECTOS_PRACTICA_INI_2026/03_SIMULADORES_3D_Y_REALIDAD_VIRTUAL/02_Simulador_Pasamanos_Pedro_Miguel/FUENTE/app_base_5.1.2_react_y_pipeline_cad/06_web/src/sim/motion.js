// motion.js - MechanismController: operacion del mecanismo con parametro maestro 'extension' 0.000 .. 1.000.
//
// - EXTENDER / RETRAER / PARAR (en cualquier posicion) / CONTINUAR (reanuda el ultimo sentido) / RESET /
//   AUTOMATICO (ciclo extender -> mantener -> retraer) / MANUAL (ordenes individuales o deslizador).
// - Movimiento no lineal (v2): rampa de aceleracion al arrancar y deceleracion antes de los topes mecanicos y
//   del objetivo; PARAR es inmediato (la valvula cierra: el mecanismo queda exactamente donde esta).
//   SUPUESTO (validar): el modelo no trae caudal ni amortiguacion del cilindro; la carrera util a 1x dura
//   BASE_TRAVEL_S y las rampas duran ACCEL_S / DECEL_ZONE (valores de visualizacion, no de catalogo).
// - Eventos para audio / vibracion: 'start', 'stop', 'endstop' (tope), 'target'.

export const BASE_TRAVEL_S = 4.0
export const SPEEDS = [0.25, 0.5, 1, 1.5, 2]
export const ACCEL_S = 0.35 // s hasta la velocidad nominal
export const DECEL_ZONE = 0.04 // fraccion de carrera en la que se amortigua antes de un tope / objetivo

export const motion = {
  e: 1, // extension actual (0 = retraido, 1 = extendido)
  v: 0, // velocidad actual (fraccion de carrera / s, con signo)
  dir: 0, // -1 retraer, 0 detenido, +1 extender
  lastDir: 1, // ultimo sentido de marcha (CONTINUAR)
  speed: 1,
  mode: 'manual', // 'manual' | 'auto'
  auto: false, // ciclo automatico en curso
  paused: false,
  hold: 0,
  autoPhase: 'idle', // 'extend' | 'hold' | 'retract'
  target: null,
  scrubbing: false,
  events: [], // cola de eventos { type, e, t }
}

function emit(type) {
  motion.events.push({ type, e: motion.e, t: performance.now() })
  if (motion.events.length > 32) motion.events.shift()
}

export function label() {
  if (motion.paused) return 'En pausa'
  if (motion.auto && motion.autoPhase === 'hold') return 'Automático: pasamanos elevado'
  if (motion.dir > 0) return motion.auto ? 'Automático: extendiendo' : 'Extendiendo'
  if (motion.dir < 0) return motion.auto ? 'Automático: retrayendo' : 'Retrayendo'
  if (motion.e >= 0.9995) return 'Detenido (extendido, en tope)'
  if (motion.e <= 0.0005) return 'Detenido (retraído, en tope)'
  return 'Detenido'
}

function go(dir) {
  if (motion.dir !== dir) emit('start')
  motion.dir = dir
  motion.lastDir = dir
}

export const cmd = {
  // AUTOMATICO: ciclo completo desde la posicion actual (en pausa: reanuda)
  start() {
    if (motion.paused) {
      motion.paused = false
      return
    }
    motion.mode = 'auto'
    motion.auto = true
    motion.target = null
    motion.autoPhase = motion.e >= 0.999 ? 'hold' : 'extend'
    motion.hold = 2.0
    if (motion.autoPhase === 'extend') go(1)
    else motion.dir = 0
  },
  auto() {
    cmd.start()
  },
  manual() {
    cmd.stop()
    motion.mode = 'manual'
  },
  pause() {
    if (motion.dir !== 0 || motion.auto) motion.paused = !motion.paused
    if (motion.paused) motion.v = 0
  },
  stop() {
    if (motion.dir !== 0) emit('stop')
    motion.dir = 0
    motion.v = 0
    motion.auto = false
    motion.paused = false
    motion.target = null
    motion.autoPhase = 'idle'
  },
  // CONTINUAR: reanuda el ultimo sentido de marcha desde la posicion actual
  continue() {
    if (motion.paused) {
      motion.paused = false
      return
    }
    if (motion.lastDir > 0) cmd.extend()
    else cmd.retract()
  },
  extend() {
    motion.auto = false
    motion.mode = 'manual'
    motion.paused = false
    motion.target = null
    if (motion.e < 0.9995) go(1)
  },
  retract() {
    motion.auto = false
    motion.mode = 'manual'
    motion.paused = false
    motion.target = null
    if (motion.e > 0.0005) go(-1)
  },
  reset() {
    cmd.stop()
    motion.e = 0
    motion.mode = 'manual'
  },
  goTo(t) {
    motion.auto = false
    motion.paused = false
    motion.target = Math.max(0, Math.min(1, t))
    go(motion.target > motion.e ? 1 : -1)
  },
  set(e) {
    cmd.stop()
    motion.e = Math.max(0, Math.min(1, e))
  },
  setSpeed(s) {
    motion.speed = s
  },
}

export function step(dt) {
  if (motion.paused || motion.scrubbing) return
  const vmax = motion.speed / BASE_TRAVEL_S
  if (motion.auto && motion.autoPhase === 'hold') {
    motion.v = 0
    motion.hold -= dt * motion.speed
    if (motion.hold <= 0) {
      motion.autoPhase = 'retract'
      go(-1)
    }
    return
  }
  if (motion.dir === 0) {
    motion.v = 0
    return
  }
  // distancia al punto de parada (tope o objetivo) en el sentido de marcha
  const stopAt = motion.target !== null ? motion.target : motion.dir > 0 ? 1 : 0
  const dist = Math.max(0, (stopAt - motion.e) * motion.dir)
  // velocidad objetivo: nominal, amortiguada al acercarse a la parada (perfil suave, sin llegar a 0)
  const damp = Math.min(1, Math.sqrt(dist / DECEL_ZONE) * 0.85 + 0.15)
  const want = motion.dir * vmax * damp
  const a = vmax / ACCEL_S
  const dv = want - motion.v
  motion.v += Math.sign(dv) * Math.min(Math.abs(dv), a * dt * (Math.abs(want) < Math.abs(motion.v) ? 4 : 1))
  let e = motion.e + motion.v * dt
  if (motion.target !== null && ((motion.dir > 0 && e >= motion.target) || (motion.dir < 0 && e <= motion.target))) {
    e = motion.target
    motion.dir = 0
    motion.v = 0
    motion.target = null
    emit('target')
  }
  if (e >= 1) {
    e = 1
    if (motion.dir !== 0) emit('endstop')
    if (motion.auto && motion.autoPhase === 'extend') {
      motion.autoPhase = 'hold'
      motion.hold = 2.0
    }
    motion.dir = 0
    motion.v = 0
  }
  if (e <= 0) {
    e = 0
    if (motion.dir !== 0) emit('endstop')
    motion.dir = 0
    motion.v = 0
    if (motion.auto && motion.autoPhase === 'retract') {
      motion.auto = false
      motion.autoPhase = 'idle'
    }
  }
  motion.e = e
}
