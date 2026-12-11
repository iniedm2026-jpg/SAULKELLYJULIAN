// AudioManager.js - audio espacial industrial (NuevoPrompt SONIDO). Sin archivos de audio: todos los sonidos se
// SINTETIZAN en el equipo (Web Audio) a partir de modelos fisicos simples, sin efectos caricaturescos:
//  - cilindro hidraulico: zumbido de bomba/valvula (ruido filtrado + armonico grave) cuyo nivel y tono siguen la
//    velocidad real del mecanismo; golpe amortiguado de valvula al arrancar / parar.
//  - tope mecanico: impacto metalico grave con resonancia corta (modos inarmonicos).
//  - contacto metalico / pasadores / piezas: "clink" breve con parciales inarmonicos segun el tamano.
//  - click de boton de panel industrial; trinquete al desatornillar.
// Espacializacion HRTF (PannerNode) con atenuacion por distancia; el oyente sigue a la camara (o al visor en VR).
import * as THREE from 'three'

export const audio = {
  ctx: null,
  master: null,
  enabled: false,
  volume: 0.8,
  muted: false,
  hum: null,
  stats: { played: 0 },
}

function ensure() {
  if (audio.ctx) return audio.ctx
  const AC = window.AudioContext || window.webkitAudioContext
  if (!AC) return null
  const ctx = new AC()
  audio.ctx = ctx
  audio.master = ctx.createGain()
  audio.master.gain.value = audio.muted ? 0 : audio.volume
  audio.master.connect(ctx.destination)
  audio.enabled = true
  return ctx
}

// el navegador exige un gesto del usuario para iniciar el audio
export function unlockAudio() {
  const ctx = ensure()
  if (ctx && ctx.state === 'suspended') ctx.resume().catch(() => {})
  return !!ctx
}

export function setVolume(v, muted) {
  audio.volume = v
  if (muted !== undefined) audio.muted = muted
  if (audio.master) audio.master.gain.setTargetAtTime(audio.muted ? 0 : v, audio.ctx.currentTime, 0.05)
}

function panner(pos) {
  const ctx = audio.ctx
  const p = ctx.createPanner()
  p.panningModel = 'HRTF'
  p.distanceModel = 'inverse'
  p.refDistance = 1.2
  p.maxDistance = 60
  p.rolloffFactor = 1.1
  if (pos) setPannerPos(p, pos)
  p.connect(audio.master)
  return p
}

function setPannerPos(p, v) {
  const t = audio.ctx.currentTime
  if (p.positionX) {
    p.positionX.setValueAtTime(v.x, t)
    p.positionY.setValueAtTime(v.y, t)
    p.positionZ.setValueAtTime(v.z, t)
  } else p.setPosition(v.x, v.y, v.z)
}

let noiseBuf = null
function noise() {
  const ctx = audio.ctx
  if (noiseBuf) return noiseBuf
  noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate)
  const d = noiseBuf.getChannelData(0)
  let b = 0
  for (let i = 0; i < d.length; i++) {
    b = 0.97 * b + 0.03 * (Math.random() * 2 - 1) // ruido "marron" suave
    d[i] = b * 4
  }
  return noiseBuf
}

// impacto metalico: suma de modos inarmonicos con decaimiento exponencial
function metalHit(pos, { base = 180, gain = 0.5, decay = 0.35, ratios = [1, 2.76, 5.4, 8.93], bright = 1 } = {}) {
  const ctx = ensure()
  if (!ctx || ctx.state !== 'running') return
  const out = panner(pos)
  const g = ctx.createGain()
  g.gain.value = gain
  g.connect(out)
  const t = ctx.currentTime
  ratios.forEach((r, i) => {
    const o = ctx.createOscillator()
    o.type = 'sine'
    o.frequency.value = base * r * (1 + (Math.random() - 0.5) * 0.01)
    const og = ctx.createGain()
    const a = (1 / (i + 1)) * (i === 0 ? 1 : bright)
    og.gain.setValueAtTime(0, t)
    og.gain.linearRampToValueAtTime(a, t + 0.002)
    og.gain.exponentialRampToValueAtTime(0.0001, t + decay / (1 + i * 0.6))
    o.connect(og).connect(g)
    o.start(t)
    o.stop(t + decay + 0.05)
  })
  // transitorio de contacto (ruido corto filtrado)
  const n = ctx.createBufferSource()
  n.buffer = noise()
  const f = ctx.createBiquadFilter()
  f.type = 'bandpass'
  f.frequency.value = base * 6
  f.Q.value = 1.2
  const ng = ctx.createGain()
  ng.gain.setValueAtTime(gain * 0.6, t)
  ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.05)
  n.connect(f).connect(ng).connect(g)
  n.start(t)
  n.stop(t + 0.08)
  audio.stats.played++
}

export const sfx = {
  button(pos) {
    metalHit(pos, { base: 1400, gain: 0.18, decay: 0.05, ratios: [1, 1.6], bright: 0.5 })
  },
  endstop(pos) {
    metalHit(pos, { base: 95, gain: 0.55, decay: 0.55, ratios: [1, 2.3, 4.1, 6.8], bright: 0.6 })
  },
  valve(pos) {
    metalHit(pos, { base: 140, gain: 0.22, decay: 0.18, ratios: [1, 1.9, 3.3], bright: 0.4 })
  },
  metal(pos, size = 0.1) {
    const base = THREE.MathUtils.clamp(900 / Math.max(0.02, size * 10), 180, 2600)
    metalHit(pos, { base, gain: 0.3, decay: 0.25, bright: 0.8 })
  },
  pin(pos) {
    metalHit(pos, { base: 2100, gain: 0.2, decay: 0.12, ratios: [1, 2.9, 5.1] })
  },
  ratchet(pos) {
    metalHit(pos, { base: 3200, gain: 0.08, decay: 0.03, ratios: [1, 1.7] })
  },
}

// zumbido hidraulico continuo (se crea al primer uso y se modula cada frame)
function ensureHum() {
  const ctx = ensure()
  if (!ctx || audio.hum) return audio.hum
  const out = panner(null)
  const g = ctx.createGain()
  g.gain.value = 0
  g.connect(out)
  const n = ctx.createBufferSource()
  n.buffer = noise()
  n.loop = true
  const lp = ctx.createBiquadFilter()
  lp.type = 'lowpass'
  lp.frequency.value = 420
  lp.Q.value = 0.8
  n.connect(lp).connect(g)
  const o = ctx.createOscillator()
  o.type = 'sawtooth'
  o.frequency.value = 58
  const og = ctx.createGain()
  og.gain.value = 0.05
  const lp2 = ctx.createBiquadFilter()
  lp2.type = 'lowpass'
  lp2.frequency.value = 240
  o.connect(lp2).connect(og).connect(g)
  n.start()
  o.start()
  audio.hum = { out, g, lp, o }
  return audio.hum
}

const _p = new THREE.Vector3()
const _f = new THREE.Vector3()
const _u = new THREE.Vector3()

// llamado cada frame: oyente = camara; zumbido segun velocidad; eventos del mecanismo
export function audioFrame(camera, cylPos, speedFrac) {
  const ctx = audio.ctx
  if (!ctx || ctx.state !== 'running') return
  camera.getWorldPosition(_p)
  camera.getWorldDirection(_f)
  _u.set(0, 1, 0).applyQuaternion(camera.getWorldQuaternion(new THREE.Quaternion()))
  const L = ctx.listener
  const t = ctx.currentTime
  if (L.positionX) {
    L.positionX.setValueAtTime(_p.x, t)
    L.positionY.setValueAtTime(_p.y, t)
    L.positionZ.setValueAtTime(_p.z, t)
    L.forwardX.setValueAtTime(_f.x, t)
    L.forwardY.setValueAtTime(_f.y, t)
    L.forwardZ.setValueAtTime(_f.z, t)
    L.upX.setValueAtTime(_u.x, t)
    L.upY.setValueAtTime(_u.y, t)
    L.upZ.setValueAtTime(_u.z, t)
  } else {
    L.setPosition(_p.x, _p.y, _p.z)
    L.setOrientation(_f.x, _f.y, _f.z, _u.x, _u.y, _u.z)
  }
  const h = ensureHum()
  if (!h) return
  if (cylPos) setPannerPos(h.out, cylPos)
  const s = Math.min(1, Math.abs(speedFrac))
  h.g.gain.setTargetAtTime(s > 0.01 ? 0.08 + 0.22 * s : 0, t, 0.08)
  h.lp.frequency.setTargetAtTime(260 + 520 * s, t, 0.1)
  h.o.frequency.setTargetAtTime(52 + 18 * s, t, 0.1)
}
