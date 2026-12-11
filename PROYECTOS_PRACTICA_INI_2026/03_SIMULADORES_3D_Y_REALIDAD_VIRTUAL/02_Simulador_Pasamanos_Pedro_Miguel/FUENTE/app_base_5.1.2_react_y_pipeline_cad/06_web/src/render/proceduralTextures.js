// proceduralTextures.js - texturas generadas en el propio equipo (sin descargas ni recursos fotograficos):
// concreto de esclusa (color, rugosidad y normal) y normal de oleaje para el agua. Todas son "tileables".
import * as THREE from 'three'

function makeNoise(size, seed) {
  // ruido de valor tileable con varias octavas (periodo = tamano)
  let s = seed >>> 0
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296)
  const oct = []
  for (let o = 0; o < 6; o++) {
    const n = 4 << o
    const g = new Float32Array(n * n)
    for (let i = 0; i < g.length; i++) g[i] = rnd()
    oct.push({ n, g })
  }
  return (x, y, octaves = 6, persistence = 0.5) => {
    let v = 0
    let a = 1
    let t = 0
    for (let o = 0; o < octaves; o++) {
      const { n, g } = oct[o]
      const fx = (x / size) * n
      const fy = (y / size) * n
      const x0 = Math.floor(fx)
      const y0 = Math.floor(fy)
      const tx = fx - x0
      const ty = fy - y0
      const sx = tx * tx * (3 - 2 * tx)
      const sy = ty * ty * (3 - 2 * ty)
      const i = (xx, yy) => g[((yy % n) + n) % n * n + (((xx % n) + n) % n)]
      const v0 = i(x0, y0) * (1 - sx) + i(x0 + 1, y0) * sx
      const v1 = i(x0, y0 + 1) * (1 - sx) + i(x0 + 1, y0 + 1) * sx
      v += (v0 * (1 - sy) + v1 * sy) * a
      t += a
      a *= persistence
    }
    return v / t
  }
}

function toTexture(canvas, srgb, repeat) {
  const t = new THREE.CanvasTexture(canvas)
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace
  if (repeat) t.repeat.set(repeat, repeat)
  t.generateMipmaps = true
  t.minFilter = THREE.LinearMipmapLinearFilter
  return t
}

function normalFromHeight(h, size, strength) {
  const c = document.createElement('canvas')
  c.width = c.height = size
  const g = c.getContext('2d')
  const img = g.createImageData(size, size)
  const at = (x, y) => h[((y + size) % size) * size + ((x + size) % size)]
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const dx = (at(x + 1, y) - at(x - 1, y)) * strength
      const dy = (at(x, y + 1) - at(x, y - 1)) * strength
      const nz = 1 / Math.sqrt(dx * dx + dy * dy + 1)
      const i = (y * size + x) * 4
      img.data[i] = (-dx * nz * 0.5 + 0.5) * 255
      img.data[i + 1] = (-dy * nz * 0.5 + 0.5) * 255
      img.data[i + 2] = (nz * 0.5 + 0.5) * 255
      img.data[i + 3] = 255
    }
  }
  g.putImageData(img, 0, 0)
  return c
}

const memo = {}

// concreto de obra hidraulica: tono gris calido, poros, manchas de humedad muy suaves y juntas de encofrado
export function concreteTextures(size = 512) {
  if (memo.concrete) return memo.concrete
  const n = makeNoise(size, 1234)
  const pores = makeNoise(size, 777)
  const col = document.createElement('canvas')
  col.width = col.height = size
  const rough = document.createElement('canvas')
  rough.width = rough.height = size
  const gc = col.getContext('2d')
  const gr = rough.getContext('2d')
  const ic = gc.createImageData(size, size)
  const ir = gr.createImageData(size, size)
  const h = new Float32Array(size * size)
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const base = n(x, y, 6, 0.55)
      const fine = pores(x * 1.0, y * 1.0, 6, 0.7)
      const stain = n(x * 0.5 + 91, y * 0.5 + 17, 3, 0.5)
      const joint = (y % (size / 2)) < 2 ? 0.12 : 0 // junta de encofrado horizontal
      let v = 0.58 + (base - 0.5) * 0.16 - Math.max(0, stain - 0.62) * 0.35 - joint
      const pit = fine > 0.8 ? (fine - 0.8) * 0.9 : 0
      v -= pit
      const i = (y * size + x) * 4
      ic.data[i] = Math.min(255, v * 255 * 1.02)
      ic.data[i + 1] = Math.min(255, v * 255 * 1.0)
      ic.data[i + 2] = Math.min(255, v * 255 * 0.95)
      ic.data[i + 3] = 255
      const r = 0.88 + (fine - 0.5) * 0.12 - Math.max(0, stain - 0.62) * 0.2
      ir.data[i] = ir.data[i + 1] = ir.data[i + 2] = Math.max(0, Math.min(255, r * 255))
      ir.data[i + 3] = 255
      h[y * size + x] = base * 0.6 + fine * 0.4 - pit * 2 - joint * 3
    }
  }
  gc.putImageData(ic, 0, 0)
  gr.putImageData(ir, 0, 0)
  memo.concrete = {
    map: toTexture(col, true),
    roughnessMap: toTexture(rough, false),
    normalMap: toTexture(normalFromHeight(h, size, 2.2), false),
  }
  return memo.concrete
}

// cara vertical de los muros de la camara: concreto envejecido con escurrimientos verticales, franja humeda bajo la
// linea de agua y una banda oscura de algas en el nivel del agua (referencia: muros de Miraflores). La textura cubre
// la altura completa del muro (v = 0 abajo, 1 arriba); wl = fraccion de altura del nivel del agua.
export function wallFaceTextures(wl = 0.33, size = 512) {
  const key = 'wall' + wl.toFixed(3)
  if (memo[key]) return memo[key]
  const n = makeNoise(size, 4321)
  const streak = makeNoise(size, 999)
  const col = document.createElement('canvas')
  col.width = col.height = size
  const rough = document.createElement('canvas')
  rough.width = rough.height = size
  const gc = col.getContext('2d')
  const gr = rough.getContext('2d')
  const ic = gc.createImageData(size, size)
  const ir = gr.createImageData(size, size)
  const h = new Float32Array(size * size)
  for (let y = 0; y < size; y++) {
    const v = 1 - y / size // altura relativa
    for (let x = 0; x < size; x++) {
      const base = n(x, y, 6, 0.55)
      // escurrimientos: ruido estirado en vertical, mas marcados cerca de la coronacion
      const s = streak(x * 1.0, y * 0.06, 4, 0.55)
      const drip = Math.max(0, s - 0.55) * (0.6 + 0.4 * v)
      let r = 0.5 + (base - 0.5) * 0.14 - drip * 0.55
      let g = r
      let b = r * 0.94
      // zona humeda y algas bajo la linea de agua
      const wet = THREE.MathUtils.smoothstep(wl + 0.05 - v, 0, 0.08)
      const algae = Math.exp(-Math.pow((v - (wl - 0.01)) / 0.025, 2))
      r = r * (1 - 0.45 * wet) - algae * 0.1
      g = g * (1 - 0.38 * wet) - algae * 0.04
      b = b * (1 - 0.5 * wet) - algae * 0.12
      const i = (y * size + x) * 4
      ic.data[i] = Math.max(0, Math.min(255, r * 255))
      ic.data[i + 1] = Math.max(0, Math.min(255, g * 255))
      ic.data[i + 2] = Math.max(0, Math.min(255, b * 255))
      ic.data[i + 3] = 255
      const ro = 0.9 - wet * 0.35 - drip * 0.15
      ir.data[i] = ir.data[i + 1] = ir.data[i + 2] = Math.max(0, Math.min(255, ro * 255))
      ir.data[i + 3] = 255
      h[y * size + x] = base * 0.7 - drip * 0.6
    }
  }
  gc.putImageData(ic, 0, 0)
  gr.putImageData(ir, 0, 0)
  memo[key] = {
    map: toTexture(col, true),
    roughnessMap: toTexture(rough, false),
    normalMap: toTexture(normalFromHeight(h, size, 1.6), false),
  }
  return memo[key]
}

// normal de oleaje suave (tileable) para el agua de la camara
export function waterNormal(size = 256) {
  if (memo.water) return memo.water
  const n = makeNoise(size, 4242)
  const h = new Float32Array(size * size)
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) h[y * size + x] = n(x, y, 5, 0.55)
  memo.water = toTexture(normalFromHeight(h, size, 5.5), false)
  return memo.water
}

// rejilla tipo lamina estriada / acero galvanizado para albardillas y escalas
export function steelTextures(size = 256) {
  if (memo.steel) return memo.steel
  const n = makeNoise(size, 99)
  const c = document.createElement('canvas')
  c.width = c.height = size
  const g = c.getContext('2d')
  const img = g.createImageData(size, size)
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const v = 0.5 + (n(x, y, 5, 0.6) - 0.5) * 0.5
      const i = (y * size + x) * 4
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v * 255
      img.data[i + 3] = 255
    }
  }
  g.putImageData(img, 0, 0)
  memo.steel = { roughnessMap: toTexture(c, false) }
  return memo.steel
}

export function setAnisotropy(level) {
  for (const k of Object.keys(memo)) {
    const v = memo[k]
    const list = v.isTexture ? [v] : Object.values(v)
    for (const t of list) {
      if (t && t.isTexture && t.anisotropy !== level) {
        t.anisotropy = level
        t.needsUpdate = true
      }
    }
  }
}
