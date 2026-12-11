// ReferenceFacility.jsx - INSTALACIONES DE LA ESCLUSA reconstruidas con las fotos y videos de la visita
// (referencias/): isla central entre dos camaras paralelas, casa de control, vias, postes, registros, segunda
// camara, terreno exterior con viales y edificios y, BAJO LA ISLA, la escalera de servicio, la galeria tecnica, la
// sala hidraulica (gabinete MG 113 y unidad hidraulica) y la sala electronica (racks).
// Distribucion y medidas del recorrido de referencia de la visita.
//
// Rendimiento (PC y Meta Quest 3):
//  - La geometria estatica se FUSIONA por material, por zona y por tipo de colision en pocas mallas: decenas de
//    llamadas de dibujo en lugar de miles de piezas sueltas.
//  - Colision intacta: suelos (transitables) y solidos se fusionan aparte y llevan BVH; los detalles no colisionan.
//  - Sin luces puntuales: las luminarias son emisivas y systems/Zones.jsx ajusta la iluminacion bajo la isla.
//  - Cuatro grupos de zona (exterior, cubierta exterior, interior, cubierta interior): Zones.jsx dibuja solo lo
//    que puede verse desde la posicion de la camara y el corte de la vista general oculta las cubiertas.
// Marco: posiciones en el marco local de la esclusa (Lock.js): X eje de la esclusa, Y vertical, Z transversal
// (+Z hacia la isla y la camara paralela; -Z hacia la plataforma de acceso).
import { useEffect, useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { MeshBVH, acceleratedRaycast } from 'three-mesh-bvh'
import { lock, PARALLEL_OFFSET } from './Lock'
import { createModernVisitorBuilding } from './ReferenceBuildings'
import { concreteTextures, steelTextures, waterNormal, wallFaceTextures } from '../render/proceduralTextures'
import { useStore } from '../sim/store'
import { motion, label as motionLabel } from '../sim/motion'

export const facility = {
  layout: null,
  root: null,
  ext: null, // isla, casa, camara paralela, terreno y edificios
  extCover: null, // losa sobre las salas y casa de control (se ocultan en el corte)
  int: null, // escalera, galeria y salas bajo la isla
  intCover: null, // techos de galeria y salas (se ocultan en el corte)
  geo: null, // medidas de referencia del recorrido (marco local)
  dynamic: [],
  frames: [],
  stats: null,
}

const NO_RAYCAST = () => {}

// ------------------------------------------------------------------ texturas
function canvasTexture(w, h, draw, srgb = true) {
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  draw(c.getContext('2d'), w, h)
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.anisotropy = 4
  return t
}
function rng(seed) {
  let s = seed >>> 0
  return () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296
}
function speckle(base, amount, seed, grain = 2) {
  return canvasTexture(512, 512, (g, w, h) => {
    g.fillStyle = base
    g.fillRect(0, 0, w, h)
    const r = rng(seed)
    for (let i = 0; i < 26000; i++) {
      g.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '0,0,0'},${r() * amount})`
      g.fillRect(r() * w, r() * h, 1 + r() * grain, 1 + r() * grain)
    }
  })
}
// chapa estriada del piso de la sala hidraulica (foto 112859)
function diamondPlate() {
  return canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = '#5d6162'
    g.fillRect(0, 0, w, h)
    const r = rng(7)
    for (let i = 0; i < 4000; i++) {
      g.fillStyle = `rgba(0,0,0,${r() * 0.12})`
      g.fillRect(r() * w, r() * h, 2, 2)
    }
    g.strokeStyle = '#8d9192'
    g.lineWidth = 5
    g.lineCap = 'round'
    for (let y = 0; y <= h; y += 32) {
      for (let x = 0; x <= w; x += 32) {
        const o = ((y / 32) % 2) * 16
        g.beginPath()
        g.moveTo(x + o - 7, y - 4)
        g.lineTo(x + o + 7, y + 4)
        g.stroke()
      }
    }
  })
}
// teja roja: hiladas horizontales con juntas
function tiles() {
  return canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = '#a65a43'
    g.fillRect(0, 0, w, h)
    const r = rng(23)
    for (let y = 0; y < h; y += 16) {
      g.fillStyle = 'rgba(60,20,10,0.35)'
      g.fillRect(0, y, w, 3)
      for (let x = (y / 16) % 2 ? 0 : 12; x < w; x += 24) {
        g.fillStyle = `rgba(${r() > 0.5 ? '255,220,200' : '40,10,0'},${r() * 0.12})`
        g.fillRect(x, y + 3, 22, 13)
        g.fillStyle = 'rgba(60,20,10,0.25)'
        g.fillRect(x + 22, y + 3, 2, 13)
      }
    }
  })
}
function textCanvas(text, bg, fg, w, h, weight = 600) {
  return canvasTexture(w, h, (g) => {
    if (bg) {
      g.fillStyle = bg
      g.fillRect(0, 0, w, h)
    }
    const lines = String(text).split('\n')
    const size = Math.floor(Math.min(h / (lines.length * 1.25), w / 9))
    g.font = `${weight} ${size}px Arial, sans-serif`
    g.fillStyle = fg
    g.textAlign = 'center'
    g.textBaseline = 'middle'
    lines.forEach((t, i) => g.fillText(t, w / 2, h / 2 + (i - (lines.length - 1) / 2) * size * 1.2, w - 20))
  })
}

// ------------------------------------------------------------------ materiales
// userData.uv: proyeccion de coordenadas de textura en metros (densidad uniforme en las piezas fusionadas);
// wall = [y0, y1]: la textura del muro cubre su altura completa (linea de agua y escurrimientos).
function makeMaterials(L) {
  const ct = concreteTextures(512)
  const st = steelTextures(256)
  const tex = (t) => {
    const c = t.clone()
    c.wrapS = c.wrapT = THREE.RepeatWrapping
    c.needsUpdate = true
    return c
  }
  const std = (o, uv) => {
    const m = new THREE.MeshStandardMaterial(o)
    if (uv) m.userData.uv = uv
    return m
  }
  const wl = Math.min(0.9, Math.max(0.05, (-1.2 - L.ground) / Math.max(0.1, L.landing - L.ground)))
  const wf = wallFaceTextures(wl)
  const face = std({ color: '#c9c4ba', roughness: 1, map: tex(wf.map), roughnessMap: tex(wf.roughnessMap), normalMap: tex(wf.normalMap), normalScale: new THREE.Vector2(0.8, 0.8) }, { tile: 9, wall: [L.ground, L.landing] })
  for (const t of [face.map, face.roughnessMap, face.normalMap]) t.wrapT = THREE.ClampToEdgeWrapping
  const m = {
    face,
    top: std({ color: '#bdb8ae', roughness: 1, map: tex(ct.map), roughnessMap: tex(ct.roughnessMap), normalMap: tex(ct.normalMap), normalScale: new THREE.Vector2(0.9, 0.9) }, { tile: 3.5 }),
    slabEdge: std({ color: '#9d978b', roughness: 1, map: tex(ct.map) }, { tile: 3 }),
    floor: std({ color: '#b5b2a8', roughness: 0.78, map: tex(ct.map) }, { tile: 2.5 }),
    plaster: std({ color: '#ffffff', roughness: 0.95, map: speckle('#e7e5dd', 0.07, 11) }, { tile: 2 }),
    blue: std({ color: '#244d8a', roughness: 0.62, metalness: 0.02 }),
    yellow: std({ color: '#d6a915', roughness: 0.45, metalness: 0.1 }),
    yellowPipe: std({ color: '#e2a91f', roughness: 0.38, metalness: 0.15 }),
    red: std({ color: '#9b3125', roughness: 0.5, metalness: 0.12 }),
    darkMetal: std({ color: '#30383a', roughness: 0.6, metalness: 0.55 }),
    steel: std({ color: '#9aa2a0', roughness: 0.33, metalness: 0.8 }),
    chrome: std({ color: '#c3cac8', roughness: 0.24, metalness: 0.85 }),
    inox: std({ color: '#8b9491', roughness: 0.38, metalness: 0.78, roughnessMap: tex(st.roughnessMap) }, { tile: 0.8 }),
    gray: std({ color: '#7f8783', roughness: 0.62, metalness: 0.38 }),
    orange: std({ color: '#cc6c2e', roughness: 0.5, metalness: 0.1 }),
    screen: std({ color: '#1d2e37', roughness: 0.22, metalness: 0.25 }),
    black: std({ color: '#1b2124', roughness: 0.65, metalness: 0.3 }),
    module: std({ color: '#c9ccc8', roughness: 0.55, metalness: 0.1 }),
    moduleDark: std({ color: '#5f6a6e', roughness: 0.55, metalness: 0.45 }),
    led: std({ color: '#72c483', emissive: '#2bd15a', emissiveIntensity: 0.9 }),
    ledAmber: std({ color: '#d9a441', emissive: '#e08a10', emissiveIntensity: 0.8 }),
    cableBlue: std({ color: '#3f7fb0', roughness: 0.6 }),
    cableGray: std({ color: '#c8cbc6', roughness: 0.7 }),
    cableYellow: std({ color: '#c9a63b', roughness: 0.5 }),
    roof: std({ color: '#ffffff', roughness: 0.78, map: tiles() }, { tile: 2.2 }),
    wood: std({ color: '#4a2f22', roughness: 0.55 }),
    diamond: std({ color: '#ffffff', roughness: 0.45, metalness: 0.6, map: diamondPlate() }, { tile: 1.2 }),
    grass: std({ color: '#ffffff', roughness: 1, map: speckle('#6e8551', 0.16, 31, 3) }, { tile: 5 }),
    asphalt: std({ color: '#ffffff', roughness: 0.95, map: speckle('#6b6e6f', 0.18, 41, 2) }, { tile: 4 }),
    glass: std({ color: '#4f6f7e', roughness: 0.18, metalness: 0.45 }),
    lamp: std({ color: '#f6f5e8', emissive: '#f4f2e4', emissiveIntensity: 1.6, roughness: 0.4 }),
    tree: std({ color: '#3f5a33', roughness: 0.95 }),
    trunk: std({ color: '#5c5343', roughness: 0.9 }),
    galv: std({ color: '#a2a8ac', metalness: 0.9, roughness: 0.45, roughnessMap: tex(st.roughnessMap) }, { tile: 1.5 }),
    railYellow: new THREE.MeshPhysicalMaterial({ color: '#e8b40c', roughness: 0.45, clearcoat: 0.3, clearcoatRoughness: 0.35 }),
    sleeper: std({ color: '#3b3732', roughness: 0.9 }),
    rail: std({ color: '#5b5550', roughness: 0.5, metalness: 0.7 }),
  }
  return m
}

// ------------------------------------------------------------------ geometria fusionada
// zona: 'ext' | 'extCover' | 'int' | 'intCover' ; clase: 'floor' (transitable) | 'solid' | 'decor' (sin colision)
const _m = new THREE.Matrix4()
const _q = new THREE.Quaternion()
const _e = new THREE.Euler()
const _v = new THREE.Vector3()
const _s = new THREE.Vector3()
const Y = new THREE.Vector3(0, 1, 0)

function projectUV(g, cfg) {
  const p = g.attributes.position
  const n = g.attributes.normal
  const uv = g.attributes.uv
  const t = cfg.tile || 2
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i))
    const ay = Math.abs(n.getY(i))
    const az = Math.abs(n.getZ(i))
    const x = p.getX(i)
    const y = p.getY(i)
    const z = p.getZ(i)
    if (ay >= ax && ay >= az) uv.setXY(i, x / t, z / t)
    else if (cfg.wall) uv.setXY(i, (ax >= az ? z : x) / t, (y - cfg.wall[0]) / (cfg.wall[1] - cfg.wall[0]))
    else uv.setXY(i, (ax >= az ? z : x) / t, y / t)
  }
}

// caja unitaria separada por caras (+x, -x, +y, -y, +z, -z) para dar otro material a la coronacion
const FACES = (() => {
  const g = new THREE.BoxGeometry(1, 1, 1).toNonIndexed()
  return g.groups.map((gr) => {
    const f = new THREE.BufferGeometry()
    for (const k of ['position', 'normal', 'uv']) {
      const a = g.attributes[k]
      f.setAttribute(k, new THREE.BufferAttribute(a.array.slice(gr.start * a.itemSize, (gr.start + gr.count) * a.itemSize), a.itemSize))
    }
    return f
  })
})()

class Builder {
  constructor() {
    this.bins = new Map()
    this.singles = []
    this.cache = new Map()
  }
  add(zone, cls, mat, geometry, matrix, cast = false) {
    const g = geometry.index ? geometry.toNonIndexed() : geometry.clone()
    for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv') g.deleteAttribute(k)
    if (!g.attributes.normal) g.computeVertexNormals()
    if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2))
    if (matrix) g.applyMatrix4(matrix)
    if (mat.userData.uv) projectUV(g, mat.userData.uv)
    const key = zone + '|' + cls + '|' + mat.uuid + '|' + (cast ? 1 : 0)
    let b = this.bins.get(key)
    if (!b) this.bins.set(key, (b = { zone, cls, mat, cast, list: [] }))
    b.list.push(g)
  }
  geo(key, make) {
    let g = this.cache.get(key)
    if (!g) this.cache.set(key, (g = make()))
    return g
  }
  // caja por centro y medidas (giro opcional sobre Y)
  box(zone, cls, mat, p, s, rotY = 0, cast = false) {
    _m.compose(_v.fromArray(p), _q.setFromAxisAngle(Y, rotY), _s.fromArray(s))
    this.add(zone, cls, mat, this.geo('box', () => new THREE.BoxGeometry(1, 1, 1)), _m, cast)
  }
  // caja por sus limites
  span(zone, cls, mat, x0, x1, y0, y1, z0, z1, cast = false) {
    this.box(zone, cls, mat, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0)], 0, cast)
  }
  // bloque macizo con caras laterales de un material y coronacion de otro (sin cara inferior)
  block(zone, cls, side, topMat, x0, x1, y0, y1, z0, z1, cast = false) {
    _m.compose(_v.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), _q.identity(), _s.set(x1 - x0, y1 - y0, z1 - z0))
    FACES.forEach((f, i) => {
      if (i === 3) return
      this.add(zone, cls, i === 2 ? topMat : side, f, _m, cast)
    })
  }
  pipe(zone, cls, mat, a, b, r, seg = 10, cast = false) {
    const A = new THREE.Vector3(...a)
    const B = new THREE.Vector3(...b)
    const d = B.clone().sub(A)
    const len = d.length()
    if (len < 1e-4) return
    _m.compose(A.add(B).multiplyScalar(0.5), _q.setFromUnitVectors(Y, d.divideScalar(len)), _s.set(r, len, r))
    this.add(zone, cls, mat, this.geo('cyl' + seg, () => new THREE.CylinderGeometry(1, 1, 1, seg, 1)), _m, cast)
  }
  geom(zone, cls, mat, g, pos = [0, 0, 0], rot = [0, 0, 0], scale = [1, 1, 1], cast = false) {
    _m.compose(_v.fromArray(pos), _q.setFromEuler(_e.set(rot[0], rot[1], rot[2])), _s.fromArray(scale))
    this.add(zone, cls, mat, g, _m, cast)
  }
  single(zone, mesh) {
    mesh.userData.noCollide = true
    mesh.raycast = NO_RAYCAST
    this.singles.push({ zone, mesh })
  }
  finish(groups) {
    let meshes = 0
    let triangles = 0
    for (const b of this.bins.values()) {
      const merged = mergeGeometries(b.list, false)
      b.list.forEach((g) => g.dispose())
      if (!merged) continue
      merged.computeBoundingBox()
      merged.computeBoundingSphere()
      const mesh = new THREE.Mesh(merged, b.mat)
      mesh.name = 'INSTALACION_' + b.zone + '_' + b.cls
      mesh.castShadow = b.cast
      mesh.receiveShadow = true
      mesh.matrixAutoUpdate = false
      if (b.cls === 'decor') {
        mesh.userData = { noCollide: true }
        mesh.raycast = NO_RAYCAST
      } else {
        // personaje, apoyo y teletransporte: rayos y capsula aceleradas con BVH
        mesh.userData = b.cls === 'floor' ? { walkable: true, solid: true } : { solid: true }
        merged.boundsTree = new MeshBVH(merged)
        mesh.raycast = acceleratedRaycast
      }
      groups[b.zone].add(mesh)
      meshes++
      triangles += merged.attributes.position.count / 3
    }
    for (const s of this.singles) {
      groups[s.zone].add(s.mesh)
      meshes++
    }
    for (const g of this.cache.values()) g.dispose()
    return { meshes, triangles: Math.round(triangles) }
  }
}

// ------------------------------------------------------------------ piezas
// rotulo plano (iluminado, con un poco de emision para leerse en penumbra)
function placard(B, zone, p, w, h, text, bg, fg, rotY = 0) {
  const ppm = Math.max(260, 72 / h)
  const tex = textCanvas(text, bg, fg, Math.min(1024, Math.round(w * ppm)), Math.min(512, Math.max(32, Math.round(h * ppm))))
  const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.18, transparent: !bg })
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat)
  mesh.position.fromArray(p)
  mesh.rotation.y = rotY
  mesh.name = 'ROTULO_' + String(text).split('\n')[0]
  B.single(zone, mesh)
  return mesh
}

// luminaria fluorescente alargada (emisiva)
function lampFixture(B, zone, p, len, m, rotY = 0) {
  B.box(zone, 'decor', m.gray, p, [len, 0.07, 0.17], rotY)
  B.box(zone, 'decor', m.lamp, [p[0], p[1] - 0.045, p[2]], [len - 0.1, 0.025, 0.11], rotY)
}

// matriz de colocacion de un equipo (base en el piso, giro sobre Y)
function placer(base, rotY) {
  const T = new THREE.Matrix4().compose(new THREE.Vector3(...base), new THREE.Quaternion().setFromAxisAngle(Y, rotY), new THREE.Vector3(1, 1, 1))
  return (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(T).toArray()
}

// gabinete inox MG 113 (fotos 112859, 111418 y video 111418): ventana, pantalla, pulsadores en filas, maneta roja
// de corte, placas amarillas y ventilador lateral. Frente hacia +Z local del equipo.
function controlCabinet(B, base, rotY, m) {
  const at = placer(base, rotY)
  const bx = (p, s, mat, cls = 'decor') => B.box('int', cls, mat, at(...p), s, rotY)
  bx([0, 1.15, 0], [2.12, 2.3, 0.44], m.inox, 'solid')
  bx([0, 1.15, 0.226], [2.06, 2.23, 0.02], m.inox)
  for (const x of [-1.03, 0, 1.03]) bx([x, 1.15, 0.24], [0.016, 2.24, 0.012], m.darkMetal)
  bx([-0.55, 1.52, 0.255], [0.72, 0.5, 0.03], m.gray)
  bx([-0.55, 1.54, 0.272], [0.62, 0.39, 0.006], m.glass)
  bx([0.45, 1.52, 0.255], [0.72, 0.5, 0.03], m.gray)
  B.geom('int', 'decor', m.black, B.geo('fan', () => new THREE.CylinderGeometry(0.11, 0.11, 0.02, 20)), at(-1.07, 1.85, 0.05), [0, rotY, Math.PI / 2])
  const cap = B.geo('btnBase', () => new THREE.CylinderGeometry(0.041, 0.044, 0.03, 12))
  const btn = B.geo('btn', () => new THREE.CylinderGeometry(0.03, 0.03, 0.02, 12))
  const colors = [m.led, m.red, m.ledAmber, m.cableGray, m.cableBlue]
  for (let row = 0; row < 3; row++) {
    for (let i = 0; i < 5; i++) {
      const x = -0.8 + i * 0.35
      const y = 1.15 - row * 0.21
      B.geom('int', 'decor', m.chrome, cap, at(x, y, 0.25), [Math.PI / 2, 0, -rotY], [1, 1, 1])
      B.geom('int', 'decor', colors[(i + row) % 5], btn, at(x, y, 0.27), [Math.PI / 2, 0, -rotY], [1, 1, 1])
    }
  }
  bx([0.89, 1.63, 0.29], [0.065, 0.25, 0.085], m.red)
  bx([0.95, 1.14, 0.27], [0.022, 0.24, 0.03], m.chrome)
  placard(B, 'int', at(0.48, 2.12, 0.242), 0.57, 0.14, 'MG 113', '#e5c32e', '#1b2526', rotY)
  placard(B, 'int', at(0.47, 1.93, 0.242), 0.57, 0.16, '480 VOLTS TRIF.\nALIMENTADO DEL TR 776', '#e5c32e', '#1b2526', rotY)
  placard(B, 'int', at(-0.5, 2.12, 0.242), 0.7, 0.14, 'PANEL DE CONTROL', '#e5e6dc', '#232b2c', rotY)
  placard(B, 'int', at(-0.5, 0.42, 0.242), 0.6, 0.13, 'PASAMANOS', '#e6e4d8', '#253133', rotY)
  // pantalla con el estado real del mecanismo
  const display = canvasTexture(512, 288, (g) => {
    g.fillStyle = '#182831'
    g.fillRect(0, 0, 512, 288)
  })
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.39), new THREE.MeshBasicMaterial({ map: display, toneMapped: false }))
  scr.position.fromArray(at(0.45, 1.54, 0.272))
  scr.rotation.y = rotY
  scr.name = 'PANTALLA_MG113'
  B.single('int', scr)
  facility.dynamic.push({ kind: 'panel', texture: display })
}

// unidad hidraulica gris (fotos 111520, 111528): carcasa con tapas circulares, bloques de valvulas con tapones
// naranja, manometros, mangueras negras curvas y tuberia rigida. Frente hacia +X.
function hydraulicUnit(B, base, m) {
  const [ox, oy, oz] = base
  const P = (x, y, z) => [ox + x, oy + y, oz + z]
  B.span('int', 'solid', m.gray, ox - 0.44, ox + 0.44, oy, oy + 1.02, oz - 1.12, oz + 1.12)
  B.box('int', 'decor', m.gray, P(0, 1.08, 0), [0.96, 0.1, 2.34])
  const lid = B.geo('lid', () => new THREE.CylinderGeometry(0.27, 0.27, 0.025, 32))
  const bolt = B.geo('bolt', () => new THREE.CylinderGeometry(0.018, 0.018, 0.026, 6))
  for (const z of [-0.62, 0.62]) {
    B.geom('int', 'decor', m.gray, lid, P(0.452, 0.53, z), [0, 0, Math.PI / 2])
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4
      B.geom('int', 'decor', m.chrome, bolt, P(0.468, 0.53 + Math.sin(a) * 0.23, z + Math.cos(a) * 0.23), [0, 0, Math.PI / 2])
    }
  }
  for (let i = 0; i < 6; i++) {
    const z = -0.85 + i * 0.34
    B.box('int', 'decor', m.gray, P(0, 1.24, z), [0.55, 0.2, 0.23])
    B.box('int', 'decor', m.orange, P(-0.25, 1.38, z), [0.18, 0.16, 0.16])
    B.pipe('int', 'decor', m.steel, P(0.25, 1.3, z), P(0.58, 1.3, z), 0.026, 8)
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(...P(0.58, 1.3, z)), new THREE.Vector3(...P(0.68, 1.12, z)), new THREE.Vector3(...P(0.72, 0.4, z + 0.08)), new THREE.Vector3(...P(0.7, 0.05, z + 0.1))])
    B.add('int', 'decor', m.black, new THREE.TubeGeometry(curve, 12, 0.022, 6, false))
  }
  // manometros de marco amarillo
  const dial = B.geo('dial', () => new THREE.CylinderGeometry(0.085, 0.085, 0.04, 20))
  const face = B.geo('dialFace', () => new THREE.CylinderGeometry(0.07, 0.07, 0.042, 20))
  for (const z of [-0.75, 0.75]) {
    B.pipe('int', 'decor', m.steel, P(0.1, 1.35, z), P(0.1, 1.62, z), 0.025, 8)
    B.geom('int', 'decor', m.yellow, dial, P(0.1, 1.68, z), [0, 0, Math.PI / 2])
    B.geom('int', 'decor', m.module, face, P(0.104, 1.68, z), [0, 0, Math.PI / 2])
  }
  B.pipe('int', 'decor', m.steel, P(0.4, 0.9, -0.8), P(0.4, 0.9, 0.8), 0.055, 12)
  B.box('int', 'decor', m.gray, P(-0.28, 1.44, 0), [0.4, 0.52, 0.48])
  placard(B, 'int', P(-0.078, 1.5, 0), 0.28, 0.1, '480 V', '#e3c238', '#162527', Math.PI / 2)
}

// rack electronico abierto (fotos 115819, 120044, 121414): marco negro, modulos claros y oscuros con LED,
// mazos de cable azul, gris y amarillo. Frente hacia +Z local.
function rack(B, base, rotY, m) {
  const at = placer(base, rotY)
  const bx = (p, s, mat, cls = 'decor') => B.box('int', cls, mat, at(...p), s, rotY)
  const w = 0.78
  const d = 0.67
  const h = 2.22
  for (const x of [-w / 2, w / 2]) for (const z of [-d / 2, d / 2]) bx([x, h / 2, z], [0.04, h, 0.04], m.black, 'solid')
  for (const y of [0.1, h - 0.07]) bx([0, y, 0], [w, 0.06, d], m.black)
  bx([0, 1.1, -d / 2], [w, 2.13, 0.025], m.black)
  for (let i = 0; i < 8; i++) {
    const y = 0.28 + i * 0.235
    bx([0, y, 0], [w - 0.08, 0.03, d - 0.05], m.darkMetal)
    if (i % 3 === 1) bx([0, y + 0.06, 0.18], [w - 0.1, 0.09, 0.26], m.moduleDark)
    else for (let j = 0; j < 8; j++) bx([-0.3 + j * 0.085, y + 0.09, 0.2], [0.07, 0.15, 0.22], j % 4 === 0 ? m.moduleDark : m.module)
    for (let j = 0; j < 8; j++) bx([-0.3 + j * 0.085, y + 0.15, 0.313], [0.014, 0.014, 0.006], j % 3 ? m.led : m.ledAmber)
    if (i % 2 === 0) {
      for (let j = 0; j < 3; j++) {
        const x = -0.25 + j * 0.15
        const c = new THREE.CatmullRomCurve3([[x, y + 0.03, 0.32], [x + 0.06, y - 0.03, 0.4], [0.33, y - 0.12, 0.42], [0.37, y - 0.3, 0.3]].map((p) => new THREE.Vector3(...at(...p))))
        B.add('int', 'decor', [m.cableBlue, m.cableGray, m.cableYellow][j], new THREE.TubeGeometry(c, 8, 0.008, 4, false))
      }
    }
  }
}

// techo a cuatro aguas (caras planas)
function hipRoof(B, zone, cx, y, cz, w, d, h, ridge, mat) {
  const p = [[cx - w / 2, y, cz - d / 2], [cx + w / 2, y, cz - d / 2], [cx + w / 2, y, cz + d / 2], [cx - w / 2, y, cz + d / 2], [cx - ridge / 2, y + h, cz], [cx + ridge / 2, y + h, cz]]
  const idx = [0, 4, 5, 0, 5, 1, 1, 5, 2, 2, 5, 4, 2, 4, 3, 3, 4, 0]
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(idx.flatMap((i) => p[i])), 3))
  g.computeVertexNormals()
  // las caras deben mirar hacia fuera (arriba)
  if (g.attributes.normal.getY(0) < 0) {
    const a = g.attributes.position.array
    for (let t = 0; t < a.length; t += 9) for (let k = 0; k < 3; k++) [a[t + 3 + k], a[t + 6 + k]] = [a[t + 6 + k], a[t + 3 + k]]
    g.computeVertexNormals()
  }
  B.add(zone, 'decor', mat, g, null, true)
}

// barandal tubular amarillo de borde (pasamanos superior, intermedio y postes)
function edgeRail(B, zone, a, b, m, height = 1.05) {
  B.pipe(zone, 'solid', m.railYellow, [a[0], a[1] + height, a[2]], [b[0], b[1] + height, b[2]], 0.024, 8, true)
  B.pipe(zone, 'decor', m.railYellow, [a[0], a[1] + 0.55, a[2]], [b[0], b[1] + 0.55, b[2]], 0.02, 8)
  const v = new THREE.Vector3(...b).sub(new THREE.Vector3(...a))
  const n = Math.max(1, Math.ceil(v.length() / 2.2))
  for (let i = 0; i <= n; i++) {
    const p = new THREE.Vector3(...a).addScaledVector(v, i / n)
    B.pipe(zone, 'solid', m.railYellow, p.toArray(), [p.x, p.y + height, p.z], 0.024, 8)
  }
}

function bollard(B, zone, p, m) {
  B.geom(zone, 'solid', m.black, B.geo('bollard', () => new THREE.CylinderGeometry(0.16, 0.2, 0.44, 14)), [p[0], p[1] + 0.22, p[2]], [0, 0, 0], [1, 1, 1], true)
  B.geom(zone, 'decor', m.railYellow, B.geo('bollardTop', () => new THREE.CylinderGeometry(0.22, 0.16, 0.08, 14)), [p[0], p[1] + 0.47, p[2]])
}

// escala de gato en la cara del muro hacia el agua (decorativa)
function ladder(B, x, z, y0, y1, m) {
  for (const dx of [-0.22, 0.22]) B.box('ext', 'decor', m.galv, [x + dx, (y0 + y1) / 2, z], [0.05, y1 - y0, 0.05])
  for (let y = y0 + 0.1; y < y1; y += 0.3) B.pipe('ext', 'decor', m.galv, [x - 0.22, y, z], [x + 0.22, y, z], 0.014, 6)
}

// caseta blanca con zocalo azul y cubierta roja (fotos 110219, 115231)
function shed(B, zone, cx, cz, top, w, d, h, m, rot = 0) {
  const at = placer([cx, top, cz], rot)
  B.box(zone, 'solid', m.blue, at(0, 0.25, 0), [w + 0.04, 0.5, d + 0.04], rot, true)
  B.box(zone, 'solid', m.plaster, at(0, h / 2, 0), [w, h, d], rot, true)
  B.box(zone, 'decor', m.plaster, at(0, h + 0.1, 0), [w + 0.5, 0.2, d + 0.5], rot, true)
  hipRoof(B, zone, cx, top + h + 0.2, cz, w + 0.7, d + 0.7, 0.9, Math.max(0.2, w - d), m.roof)
  for (const s of [-1, 1]) for (let i = -1; i <= 1; i++) B.box(zone, 'decor', m.screen, at(i * (w / 4), h * 0.62, s * (d / 2 + 0.02)), [Math.min(0.9, w / 5), 0.55, 0.03], rot)
}

// via de locomotora (dos rieles, cremallera central y durmientes) a lo largo del eje
function track(B, zoneOf, x0, x1, y, z, m) {
  const cuts = [x0, ...facility.geo.cuts.filter((c) => c > x0 && c < x1), x1]
  for (let i = 0; i < cuts.length - 1; i++) {
    const a = cuts[i]
    const b = cuts[i + 1]
    const zone = zoneOf((a + b) / 2)
    for (const o of [-0.38, 0.38]) B.span(zone, 'decor', m.rail, a, b, y, y + 0.05, z + o - 0.033, z + o + 0.033)
  }
  for (let x = x0 + 0.33; x < x1; x += 0.66) B.span(zoneOf(x), 'decor', m.sleeper, x - 0.06, x + 0.06, y, y + 0.025, z - 0.49, z + 0.49)
}

// ------------------------------------------------------------------ construccion
function construct(L, m) {
  facility.dynamic = []
  const B = new Builder()
  const sx = lock.stairX
  const hw = lock.halfWidth
  const W = lock.wallLen
  const top = L.landing
  const ground = L.ground
  const waterY = -1.2
  const floor = top - 3.8
  const corrZ = hw + 10.1
  const entry = hw + 2.9
  const stairEnd = hw + 9.25
  const iz0 = hw // isla: borde hacia la camara principal
  const iz1 = hw + 18 // isla: borde hacia la camara paralela
  const off = PARALLEL_OFFSET() // desplazamiento de la camara paralela
  const far = off + hw // cara del muro lejano de la camara paralela
  const fx0 = Math.max(-W + 1, sx - 20) // recinto bajo la isla
  const fx1 = Math.min(W - 1, sx + 20)
  facility.geo = { sx, hw, top, floor, corrZ, entry, stairEnd, iz0, iz1, off, far, fx0, fx1, cuts: [fx0, fx1] }
  // lo que apoya sobre la losa del recinto se oculta con ella en el corte
  const onIsland = (x) => (x > fx0 && x < fx1 ? 'extCover' : 'ext')

  // ============ ISLA CENTRAL ============
  if (fx0 > -W + 0.5) B.block('ext', 'floor', m.face, m.top, -W, fx0, ground, top, iz0, iz1)
  if (fx1 < W - 0.5) B.block('ext', 'floor', m.face, m.top, fx1, W, ground, top, iz0, iz1)
  // muros de borde del recinto (coronacion transitable) y losa con el hueco de la escalera
  B.block('ext', 'floor', m.face, m.top, fx0, fx1, ground, top, iz0, iz0 + 0.6)
  B.block('ext', 'floor', m.face, m.top, fx0, fx1, ground, top, iz1 - 0.6, iz1)
  const slab = (x0, x1, z0, z1) => B.block('extCover', 'floor', m.slabEdge, m.top, x0, x1, top - 0.32, top, z0, z1)
  slab(fx0, sx - 0.98, iz0 + 0.6, iz1 - 0.6)
  slab(sx + 0.98, fx1, iz0 + 0.6, iz1 - 0.6)
  slab(sx - 0.98, sx + 0.98, iz0 + 0.6, entry)
  slab(sx - 0.98, sx + 0.98, stairEnd, iz1 - 0.6)
  // fondo y cabeceras del recinto (se ven solo en el corte de la vista general)
  B.span('int', 'decor', m.slabEdge, fx0, fx1, floor - 0.5, floor - 0.26, iz0 + 0.6, iz1 - 0.6)
  for (const x of [fx0, fx1]) B.span('int', 'decor', m.slabEdge, x - 0.15, x + 0.15, floor - 0.26, top - 0.32, iz0 + 0.6, iz1 - 0.6)
  // vias de locomotoras junto a ambos bordes de la isla (foto 113636)
  track(B, onIsland, -W, W, top, iz0 + 1.25, m)
  track(B, onIsland, -W, W, top, iz1 - 1.25, m)
  // registros grises con contorno amarillo
  for (let x = -40; x <= 40; x += 12) {
    if (Math.abs(x - sx) < 6.5) continue
    const z = hw + 8.5
    const zone = onIsland(x)
    B.span(zone, 'decor', m.gray, x - 2, x + 2, top, top + 0.025, z - 3.75, z + 3.75)
    for (const s of [-1, 1]) B.span(zone, 'decor', m.yellow, x + s * 2.04 - 0.035, x + s * 2.04 + 0.035, top, top + 0.03, z - 3.82, z + 3.82)
    for (const s of [-1, 1]) B.span(zone, 'decor', m.yellow, x - 2.07, x + 2.07, top, top + 0.03, z + s * 3.79 - 0.035, z + s * 3.79 + 0.035)
  }
  // postes altos de iluminacion con racimo de reflectores
  for (let x = -39; x < 43; x += 16) {
    if (Math.abs(x - sx) < 6.5) continue
    const z = hw + 8.9
    const zone = onIsland(x)
    B.pipe(zone, 'solid', m.steel, [x, top, z], [x, top + 19, z], 0.09, 10, true)
    B.span(zone, 'decor', m.gray, x - 0.25, x + 0.25, top, top + 0.3, z - 0.25, z + 0.25)
    for (let a = 0; a < 6; a++) {
      const ang = (a * Math.PI) / 3
      B.box(zone, 'decor', m.chrome, [x + Math.cos(ang) * 0.32, top + 19.05, z + Math.sin(ang) * 0.32], [0.26, 0.16, 0.22], -ang)
    }
  }
  // casetas sobre la isla, fuera del recinto
  for (const x of [sx - 31, sx + 27]) if (Math.abs(x) < W - 4) shed(B, onIsland(x), x, hw + 14.2, top, 4.6, 3.2, 2.8, m)
  // ============ CAMARA PRINCIPAL: muro de acceso (con la plataforma) y bordes de ambos muros ============
  B.block('ext', 'floor', m.face, m.top, -W, W, ground, top, -hw - 12, -hw)
  for (const s of [-1, 1]) {
    const e = s * hw // cara del muro hacia el agua
    B.span('ext', 'decor', m.galv, -W, W, top, top + 0.04, e - s * 0.02, e + s * 0.1)
    // franja de seguridad y barandas cortas donde llega la escalera de cada hoja
    B.span('ext', 'decor', m.yellow, sx - 7, sx + 7, top, top + 0.008, e, e + s * 0.2)
    for (const k of [-1, 1]) edgeRail(B, 'ext', [sx + k * 1.3, top, e + s * 0.15], [sx + k * 6.7, top, e + s * 0.15], m)
    for (const [a, b] of [[-W + 1, sx - 8.2], [sx + 8.2, W - 1]]) if (b - a > 0.5) edgeRail(B, 'ext', [a, top, e + s * 0.3], [b, top, e + s * 0.3], m)
    for (let x = -W + 6; x <= W - 6; x += 9) if (Math.abs(x - sx) >= 8.5) bollard(B, 'ext', [x, top, e + s * 0.55], m)
    for (const x of [sx - 12, sx + 12]) ladder(B, x, e - s * 0.06, waterY - 0.6, top, m)
  }
  // borde hacia la camara paralela: albardilla, barandas, bolardos y escalas
  B.span('ext', 'decor', m.galv, -W, W, top, top + 0.04, iz1 - 0.1, iz1 + 0.02)
  for (const [a, b] of [[-W + 1, sx - 8.2], [sx + 8.2, W - 1]]) if (b - a > 0.5) edgeRail(B, 'ext', [a, top, iz1 - 0.3], [b, top, iz1 - 0.3], m)
  for (const s of [-1, 1]) edgeRail(B, 'ext', [sx + s * 1.3, top, iz1 - 0.15], [sx + s * 6.7, top, iz1 - 0.15], m)
  B.span('ext', 'decor', m.yellow, sx - 7, sx + 7, top, top + 0.008, iz1 - 0.2, iz1)
  for (let x = -W + 6; x <= W - 6; x += 9) if (Math.abs(x - sx) >= 8.5) bollard(B, 'ext', [x, top, iz1 - 0.55], m)
  for (const x of [sx - 12, sx + 12]) ladder(B, x, iz1 + 0.06, waterY - 0.6, top, m)

  // ============ CASA DE CONTROL (fotos 110502 y 121844) ============
  // Fachada blanca con zocalo azul: planta baja alta con tres arcos (el central da paso a la escalera),
  // cornisa, planta alta con ventanas pequenas, alero amplio y techo de teja roja en dos niveles.
  const hz0 = hw + 2.25
  const hz1 = hw + 9.35
  const hwid = 8.2
  const h1 = 4.2
  const h2 = 2.9
  const x0 = sx - hwid / 2
  const x1 = sx + hwid / 2
  const openings = [
    { cx: sx - 2.55, w: 1.3, h: 2.7 },
    { cx: sx, w: 1.7, h: 3.0, open: true },
    { cx: sx + 2.55, w: 1.3, h: 2.7 },
  ]
  const front = new THREE.Shape()
  front.moveTo(x0, 0)
  for (const o of openings) {
    const r = o.w / 2
    front.lineTo(o.cx - r, 0)
    front.lineTo(o.cx - r, o.h - r)
    front.absarc(o.cx, o.h - r, r, Math.PI, 0, true)
    front.lineTo(o.cx + r, 0)
  }
  front.lineTo(x1, 0)
  front.lineTo(x1, h1)
  front.lineTo(x0, h1)
  front.closePath()
  B.add('extCover', 'solid', m.plaster, new THREE.ExtrudeGeometry(front, { depth: 0.3, bevelEnabled: false, curveSegments: 10 }), new THREE.Matrix4().makeTranslation(0, top, hz0 - 0.15), true)
  const archShape = (cx, w, h) => {
    const r = w / 2
    const s = new THREE.Shape()
    s.moveTo(cx - r, 0)
    s.lineTo(cx + r, 0)
    s.lineTo(cx + r, h - r)
    s.absarc(cx, h - r, r, 0, Math.PI, false)
    s.closePath()
    return s
  }
  // arcos ciegos: vidrio oscuro rehundido, mirando hacia fuera (-Z)
  for (const o of openings.filter((q) => !q.open)) B.add('extCover', 'decor', m.screen, new THREE.ShapeGeometry(archShape(0, o.w, o.h), 10), new THREE.Matrix4().makeTranslation(o.cx, top, hz0 + 0.1).multiply(new THREE.Matrix4().makeRotationY(Math.PI)))
  // muros laterales con un arco ciego alto cada uno, muro trasero y techo de la planta baja
  for (const [x, s] of [[x0, -1], [x1, 1]]) {
    B.span('extCover', 'solid', m.plaster, x - 0.15, x + 0.15, top, top + h1, hz0 - 0.15, hz1, true)
    const arch = new THREE.ShapeGeometry(archShape(0, 1.6, 3.3), 10)
    B.add('extCover', 'decor', m.screen, arch, new THREE.Matrix4().makeTranslation(x + s * 0.155, top, (hz0 + hz1) / 2).multiply(new THREE.Matrix4().makeRotationY(s * Math.PI / 2)))
  }
  B.span('extCover', 'solid', m.plaster, x0, x1, top, top + h1, hz1 - 0.3, hz1, true)
  B.span('extCover', 'decor', m.plaster, x0, x1, top + h1 - 0.02, top + h1 + 0.2, hz0 - 0.15, hz1)
  // zocalo azul exterior (interrumpido en el arco de paso)
  for (const [a, b] of [[x0 - 0.17, sx - 0.85], [sx + 0.85, x1 + 0.17]]) B.span('extCover', 'decor', m.blue, a, b, top, top + 0.55, hz0 - 0.17, hz0 - 0.15)
  B.span('extCover', 'decor', m.blue, x0 - 0.17, x1 + 0.17, top, top + 0.55, hz1, hz1 + 0.02)
  for (const x of [x0 - 0.17, x1 + 0.15]) B.span('extCover', 'decor', m.blue, x, x + 0.02, top, top + 0.55, hz0 - 0.15, hz1)
  // tubo rojo vertical en la esquina de la fachada (foto 110502)
  B.pipe('extCover', 'decor', m.red, [x1 - 0.25, top, hz0 - 0.22], [x1 - 0.25, top + h1 - 0.1, hz0 - 0.22], 0.04, 8)
  // cornisa, planta alta, ventanas, alero y techos
  const u0 = hz0 + 0.25
  const u1 = hz1 - 0.25
  B.span('extCover', 'decor', m.plaster, x0 - 0.35, x1 + 0.35, top + h1, top + h1 + 0.24, hz0 - 0.5, hz1 + 0.35, true)
  B.span('extCover', 'solid', m.plaster, x0 + 0.25, x1 - 0.25, top + h1 + 0.24, top + h1 + h2, u0, u1, true)
  for (let i = 0; i < 7; i++) {
    const x = x0 + 0.9 + i * ((hwid - 1.8) / 6)
    for (const z of [u0 - 0.015, u1 + 0.015]) B.box('extCover', 'decor', m.screen, [x, top + h1 + 1.45, z], [0.5, 0.62, 0.03])
  }
  for (const x of [x0 + 0.235, x1 - 0.235]) for (let i = 0; i < 3; i++) B.box('extCover', 'decor', m.screen, [x, top + h1 + 1.45, u0 + 1 + i * ((u1 - u0 - 2) / 2)], [0.03, 0.62, 0.5])
  B.span('extCover', 'decor', m.plaster, x0 - 0.6, x1 + 0.6, top + h1 + h2, top + h1 + h2 + 0.18, hz0 - 0.6, hz1 + 0.6, true)
  hipRoof(B, 'extCover', sx, top + h1 + h2 + 0.18, (hz0 + hz1) / 2, hwid + 1.2, hz1 - hz0 + 1.2, 1.0, 2.6, m.roof)
  B.span('extCover', 'decor', m.plaster, sx - 2.2, sx + 2.2, top + h1 + h2 + 0.9, top + h1 + h2 + 1.45, hz0 + 2.2, hz1 - 2.2)
  hipRoof(B, 'extCover', sx, top + h1 + h2 + 1.45, (hz0 + hz1) / 2, 5.4, hz1 - hz0 - 3.2, 0.6, 1.6, m.roof)
  // rotulo pintado de la fachada (sin emblemas)
  placard(B, 'extCover', [sx, top + 3.62, hz0 - 0.16], 3.2, 0.82, 'MIRAFLORES LOCKS\nPANAMA CANAL\n1913', '#e6e4dd', '#3a5672', Math.PI)
  // interior de la planta baja: zocalo azul, luminaria y cuadro (foto 121844)
  for (const x of [x0 + 0.15, x1 - 0.17]) B.span('extCover', 'decor', m.blue, x, x + 0.02, top, top + 0.55, hz0 + 0.15, hz1 - 0.3)
  lampFixture(B, 'extCover', [sx, top + h1 - 0.06, hz0 + 0.6], 1.2, m)

  // ============ ESCALERA DE SERVICIO (foto 121808) ============
  const steps = 23
  const rise = (top - floor) / steps
  const run = (stairEnd - entry) / steps
  for (let i = 0; i < steps; i++) {
    const y = top - (i + 1) * rise
    const z = entry + (i + 0.5) * run
    B.span('int', 'floor', m.floor, sx - 0.74, sx + 0.74, y - rise - 0.03, y, z - run / 2 - 0.005, z + run / 2 + 0.005)
    B.span('int', 'decor', m.darkMetal, sx - 0.73, sx + 0.73, y, y + 0.006, z - run / 2, z - run / 2 + 0.04)
  }
  // muros laterales: tramo bajo la isla (interior) y tramo dentro de la casa
  for (const s of [-1, 1]) {
    B.span('int', 'solid', m.plaster, sx + s * 0.86 - 0.12, sx + s * 0.86 + 0.12, floor, top, entry, corrZ - 0.86)
    B.span('extCover', 'solid', m.plaster, sx + s * 0.86 - 0.12, sx + s * 0.86 + 0.12, top, top + h1, entry, hz1 - 0.3)
    B.span('int', 'decor', m.blue, sx + s * 0.735 - 0.006, sx + s * 0.735 + 0.006, floor, floor + 0.32, stairEnd - 1.4, corrZ - 0.86)
  }
  // techo inclinado justo sobre el tramo (de la casa a la galeria)
  const cTop = top + 2.45
  const cLow = floor + 2.6
  const ceilY = (z) => cTop + ((cLow - cTop) * (z - entry)) / (stairEnd - entry)
  const stepY = (z) => top - ((z - entry) * rise) / run
  B.geom('int', 'decor', m.plaster, B.geo('box', () => new THREE.BoxGeometry(1, 1, 1)), [sx, (cTop + cLow) / 2 + 0.08, (entry + stairEnd) / 2], [Math.atan2(cTop - cLow, stairEnd - entry), 0, 0], [1.5, 0.16, Math.hypot(cTop - cLow, stairEnd - entry)])
  // pasamanos: madera oscura a la izquierda bajando (+X) y tubo blanco a la derecha (-X)
  B.pipe('int', 'solid', m.wood, [sx + 0.66, top + 0.9, entry], [sx + 0.66, floor + 0.9, stairEnd], 0.035, 8)
  B.pipe('int', 'solid', m.plaster, [sx - 0.66, top + 0.9, entry], [sx - 0.66, floor + 0.9, stairEnd], 0.025, 8)
  for (let i = 0; i <= 4; i++) {
    const z = entry + ((stairEnd - entry) * i) / 4
    const y = top - ((top - floor) * i) / 4 + 0.9
    for (const s of [-1, 1]) B.pipe('int', 'decor', m.chrome, [sx + s * 0.66, y, z], [sx + s * 0.74, y, z], 0.012, 6)
  }
  for (const z of [entry + 1.0, (entry + stairEnd) / 2, stairEnd - 1.0]) lampFixture(B, 'int', [sx, ceilY(z) - 0.06, z], 0.8, m, 0)
  placard(B, 'int', [sx - 0.738, top + 1.5, entry + 0.55], 0.8, 0.2, 'ACCESO A GALERÍA', '#e8e6dc', '#24313a', Math.PI / 2)
  // cuadros con fotos de la visita en las paredes del tramo (a la altura de la vista)
  const frameAt = (side, z) => [sx + side * 0.735, stepY(z) + 1.5, z]
  facility.frames = [
    { photo: 'referencias/20261006_113636.jpg', pos: frameAt(1, entry + 1.7), rotY: -Math.PI / 2 },
    { photo: 'referencias/20261006_110502.jpg', pos: frameAt(-1, entry + 3.3), rotY: Math.PI / 2, portrait: true },
    { photo: 'referencias/20261006_115231.jpg', pos: frameAt(1, stairEnd - 1.6), rotY: -Math.PI / 2 },
  ]
  for (const f of facility.frames) {
    const [fw, fh] = f.portrait ? [0.5, 0.64] : [0.64, 0.48]
    B.box('int', 'decor', m.wood, [f.pos[0] + (f.rotY < 0 ? 0.004 : -0.004), f.pos[1], f.pos[2]], [0.02, fh + 0.06, fw + 0.06])
    f.size = [fw, fh]
  }

  // ============ GALERIA TECNICA (foto 113152) ============
  const g0 = sx - 16
  const g1 = sx + 16
  const zn = corrZ - 0.94 // eje del muro cercano (lado escalera)
  const zf = corrZ + 0.94 // eje del muro lejano (puertas de las salas)
  const gh = 2.6
  B.span('int', 'floor', m.floor, g0 - 0.16, g1 + 0.16, floor - 0.26, floor, zn - 0.08, zf + 0.08)
  for (const [a, b] of [[g0, sx - 0.74], [sx + 0.74, g1]]) B.span('int', 'solid', m.plaster, a, b, floor, floor + gh, zn - 0.08, zn + 0.08)
  const roomX = { hid: sx + 6, ele: sx - 7 }
  let cur = g0
  for (const x of [roomX.ele, roomX.hid]) {
    B.span('int', 'solid', m.plaster, cur, x - 0.6, floor, floor + gh, zf - 0.08, zf + 0.08)
    B.span('int', 'solid', m.plaster, x - 0.6, x + 0.6, floor + 2.18, floor + gh, zf - 0.08, zf + 0.08)
    for (const e of [x - 0.6, x + 0.6]) B.span('int', 'decor', m.blue, e - 0.035, e + 0.035, floor, floor + 2.18, zf - 0.1, zf + 0.1)
    B.span('int', 'decor', m.blue, x - 0.635, x + 0.635, floor + 2.15, floor + 2.21, zf - 0.1, zf + 0.1)
    cur = x + 0.6
  }
  B.span('int', 'solid', m.plaster, cur, g1, floor, floor + gh, zf - 0.08, zf + 0.08)
  for (const x of [g0 - 0.08, g1 + 0.08]) B.span('int', 'solid', m.plaster, x - 0.08, x + 0.08, floor, floor + gh, zn - 0.08, zf + 0.08)
  B.span('intCover', 'solid', m.plaster, g0 - 0.16, g1 + 0.16, floor + gh, floor + gh + 0.16, zn - 0.08, zf + 0.08)
  // pilares, zocalo azul de ~0,4 m y lineas amarillas en el piso
  for (let x = g0 + 4; x < g1; x += 4) {
    if (Math.abs(x - sx) < 1.2) continue
    for (const z of [zn + 0.14, zf - 0.14]) B.span('int', 'decor', m.plaster, x - 0.14, x + 0.14, floor, floor + gh, z - 0.06, z + 0.06)
  }
  const nearRuns = [[g0, sx - 0.74], [sx + 0.74, g1]]
  const farRuns = [[g0, roomX.ele - 0.6], [roomX.ele + 0.6, roomX.hid - 0.6], [roomX.hid + 0.6, g1]]
  for (const [a, b] of nearRuns) B.span('int', 'decor', m.blue, a, b, floor, floor + 0.42, zn + 0.08, zn + 0.1)
  for (const [a, b] of farRuns) B.span('int', 'decor', m.blue, a, b, floor, floor + 0.42, zf - 0.1, zf - 0.08)
  for (const z of [zn + 0.2, zf - 0.26]) B.span('int', 'decor', m.yellow, g0, g1, floor, floor + 0.004, z, z + 0.06)
  // tubo amarillo con bridas y valvula de volante, tubo rojo paralelo (lado de las salas)
  const py = floor + 2.24
  const pz = zf - 0.42
  B.pipe('int', 'decor', m.yellowPipe, [g0, py, pz], [g1, py, pz], 0.085, 14)
  const flange = B.geo('flange', () => new THREE.CylinderGeometry(0.13, 0.13, 0.05, 16))
  for (let x = g0 + 2; x < g1; x += 3.2) B.geom('int', 'decor', m.yellowPipe, flange, [x, py, pz], [0, 0, Math.PI / 2])
  B.pipe('int', 'decor', m.yellowPipe, [sx + 2.5, py, pz], [sx + 2.5, py - 0.32, pz - 0.1], 0.05, 10)
  B.geom('int', 'decor', m.yellowPipe, B.geo('wheel', () => new THREE.TorusGeometry(0.15, 0.016, 6, 18)), [sx + 2.5, py - 0.36, pz - 0.12], [Math.PI / 2, 0, 0])
  B.pipe('int', 'decor', m.red, [g0, floor + 2.42, zf - 0.16], [g1, floor + 2.42, zf - 0.16], 0.05, 10)
  // bandeja de cables perforada y luminarias sobre la pared contraria; cajas grises con conduit
  // (la bandeja se interrumpe sobre la llegada de la escalera para no tapar la vista del tramo)
  for (const [a, b] of [[g0, sx - 0.95], [sx + 0.95, g1]]) {
    B.span('int', 'decor', m.galv, a, b, floor + 2.3, floor + 2.32, zn + 0.1, zn + 0.48)
    for (const z of [zn + 0.1, zn + 0.48]) B.span('int', 'decor', m.galv, a, b, floor + 2.3, floor + 2.38, z - 0.006, z + 0.006)
  }
  for (let x = g0 + 2; x < g1; x += 4) {
    if (Math.abs(x - sx) < 1) continue
    B.box('int', 'decor', m.gray, [x, floor + 2.12, zn + 0.22], [1.15, 0.07, 0.17])
    B.box('int', 'decor', m.lamp, [x, floor + 2.075, zn + 0.22], [1.05, 0.025, 0.11])
    B.box('int', 'decor', m.gray, [x + 1.6, floor + 1.45, zf - 0.15], [0.3, 0.38, 0.12])
    B.pipe('int', 'decor', m.steel, [x + 1.6, floor + 1.64, zf - 0.13], [x + 1.6, floor + 2.3, zf - 0.13], 0.012, 6)
    B.box('int', 'decor', m.gray, [x - 1.1, floor + 1.25, zn + 0.15], [0.26, 0.32, 0.1])
  }
  placard(B, 'int', [roomX.hid, floor + 2.33, zf - 0.105], 1.0, 0.2, 'SALA HIDRÁULICA', '#ecebe1', '#244839', Math.PI)
  placard(B, 'int', [roomX.ele, floor + 2.33, zf - 0.105], 1.1, 0.2, 'CONTROL Y COMUNICACIONES', '#ecebe1', '#244839', Math.PI)
  placard(B, 'int', [sx + 1.7, floor + 1.7, zn + 0.085], 0.36, 0.12, 'TELÉFONO', '#e1c337', '#172226', 0)
  placard(B, 'int', [sx - 2.6, floor + 1.75, zn + 0.085], 0.62, 0.3, 'RUTA DE EVACUACIÓN\n← SALIDA', '#2f6d4a', '#f1f4ee', 0)

  // ============ SALAS BAJO LA ISLA ============
  const room = (cx, cz, w, d, floorMat) => {
    const z0 = zf + 0.08
    const z1 = cz + d / 2
    B.span('int', 'floor', floorMat, cx - w / 2, cx + w / 2, floor - 0.2, floor, z0 - 0.08, z1)
    for (const s of [-1, 1]) B.span('int', 'solid', m.plaster, cx + s * (w / 2) - 0.09, cx + s * (w / 2) + 0.09, floor, floor + gh, z0 - 0.08, z1 + 0.09)
    B.span('int', 'solid', m.plaster, cx - w / 2, cx + w / 2, floor, floor + gh, z1, z1 + 0.18)
    B.span('intCover', 'solid', m.plaster, cx - w / 2 - 0.09, cx + w / 2 + 0.09, floor + gh, floor + gh + 0.16, z0 - 0.08, z1 + 0.18)
    for (const s of [-1, 1]) B.span('int', 'decor', m.blue, cx + s * (w / 2 - 0.09) - 0.01, cx + s * (w / 2 - 0.09) + 0.01, floor, floor + 0.32, z0, z1)
    // vigas del techo (fotos de ambas salas)
    for (let z = z0 + 1.2; z < z1 - 0.5; z += 1.6) B.span('int', 'decor', m.plaster, cx - w / 2, cx + w / 2, floor + gh - 0.22, floor + gh, z - 0.1, z + 0.1)
  }
  // sala hidraulica (fotos 112859, 111303, 111520): gabinete inox a la izquierda entrando, unidad a la derecha
  const rh = roomX.hid
  const rhz = zf + 2.8
  room(rh, rhz, 3.4, 5.6, m.diamond)
  controlCabinet(B, [rh + 1.38, floor, rhz - 0.45], -Math.PI / 2, m)
  hydraulicUnit(B, [rh - 1.05, floor, rhz + 0.05], m)
  for (let z = rhz - 2.2; z < rhz + 2.5; z += 0.45) B.pipe('int', 'decor', m.steel, [rh - 1.6, floor + 1.6, z], [rh - 1.6, floor + 0.17, z], 0.018, 6)
  B.box('int', 'decor', m.gray, [rh - 1.22, floor + 1.7, rhz + 2.71], [0.38, 0.35, 0.16])
  B.box('int', 'decor', m.black, [rh - 1.05, floor + 1.66, rhz + 2.61], [0.04, 0.16, 0.05])
  placard(B, 'int', [rh - 1.27, floor + 1.72, rhz + 2.628], 0.24, 0.2, 'PELIGRO\n480 Voltios', '#e1c337', '#172226', Math.PI)
  placard(B, 'int', [rh, floor + 2.25, zf + 0.085], 0.6, 0.16, 'SALIDA', '#306b48', '#f0f3eb', 0)
  B.geom('int', 'decor', m.galv, B.geo('bucket', () => new THREE.CylinderGeometry(0.16, 0.13, 0.32, 18, 1, true)), [rh - 0.4, floor + 0.16, rhz + 2.3])
  B.geom('int', 'decor', m.cableBlue, B.geo('motor', () => new THREE.CylinderGeometry(0.12, 0.12, 0.34, 14)), [rh - 1.25, floor + 0.12, rhz - 1.6], [0, 0, Math.PI / 2])
  lampFixture(B, 'int', [rh, floor + gh - 0.26, rhz - 1.3], 1.15, m, Math.PI / 2)
  lampFixture(B, 'int', [rh, floor + gh - 0.26, rhz + 1.3], 1.15, m, Math.PI / 2)
  // sala electronica (fotos 115819, 120044): dos filas de racks abiertos y pasillo central
  const re = roomX.ele
  const rez = zf + 2.7
  room(re, rez, 3.8, 5.4, m.floor)
  for (const s of [-1, 1]) for (let z = rez - 1.7; z < rez + 2; z += 1.05) rack(B, [re + s * 1.35, floor, z], s < 0 ? Math.PI / 2 : -Math.PI / 2, m)
  for (const s of [-1, 1]) B.span('int', 'decor', m.galv, re + s * 1.35 - 0.2, re + s * 1.35 + 0.2, floor + 2.32, floor + 2.35, rez - 2.4, rez + 2.4)
  B.pipe('int', 'decor', m.cableYellow, [re - 1.65, floor + 2.4, rez - 2.5], [re - 1.65, floor + 2.4, rez + 2.5], 0.045, 8)
  placard(B, 'int', [re - 0.99, floor + 2.25, rez - 0.6], 0.5, 0.12, 'MESA DE ARRIBA', '#e1c337', '#172226', Math.PI / 2)
  placard(B, 'int', [re + 0.99, floor + 2.25, rez - 0.6], 0.5, 0.12, 'MESA DE ABAJO', '#e1c337', '#172226', -Math.PI / 2)
  lampFixture(B, 'int', [re, floor + gh - 0.26, rez - 1.3], 1.15, m, Math.PI / 2)
  lampFixture(B, 'int', [re, floor + gh - 0.26, rez + 1.3], 1.15, m, Math.PI / 2)

  // ============ CAMARA PARALELA ============
  B.block('ext', 'floor', m.face, m.top, -W, W, ground, top, far, far + 12)
  B.span('ext', 'decor', m.galv, -W, W, top, top + 0.04, far - 0.02, far + 0.1)
  for (const [a, b] of [[-W + 1, sx - 8.2], [sx + 8.2, W - 1]]) if (b - a > 0.5) edgeRail(B, 'ext', [a, top, far + 0.3], [b, top, far + 0.3], m)
  for (const s of [-1, 1]) edgeRail(B, 'ext', [sx + s * 1.3, top, far + 0.15], [sx + s * 6.7, top, far + 0.15], m)
  B.span('ext', 'decor', m.yellow, sx - 7, sx + 7, top, top + 0.008, far, far + 0.2)
  for (let x = -W + 6; x <= W - 6; x += 9) if (Math.abs(x - sx) >= 8.5) bollard(B, 'ext', [x, top, far + 0.55], m)
  for (const x of [sx - 12, sx + 12]) ladder(B, x, far - 0.06, waterY - 0.6, top, m)
  track(B, () => 'ext', -W, W, top, far + 1.25, m)

  // ============ TERRENO EXTERIOR A NIVEL DE LA CORONACION ============
  const near = -hw - 12 // detras de la plataforma y los muros de acceso
  const back = far + 12 // detras del muro lejano
  const XW = W + 30
  for (const [z0, z1, dir] of [[near - 60, near, -1], [back, back + 60, 1]]) {
    B.block('ext', 'floor', m.face, m.grass, -XW, XW, ground, top - 0.02, z0, z1)
    // vial asfaltado de 8 m paralelo a la esclusa, con linea central discontinua
    const r0 = dir < 0 ? z1 - 9 : z0 + 1
    B.span('ext', 'floor', m.asphalt, -XW, XW, top - 0.03, top, r0, r0 + 8)
    for (let x = -XW + 2; x < XW - 3; x += 6) B.span('ext', 'decor', m.yellow, x, x + 3, top, top + 0.004, r0 + 3.95, r0 + 4.05)
    // arboles al fondo
    const tz = dir < 0 ? z0 + 16 : z1 - 16
    for (let i = 0; i < 16; i++) {
      const x = -76 + i * 9.5 + (i % 3) * 1.7
      const z = tz + ((i * 7) % 5) - 2
      B.pipe('ext', 'decor', m.trunk, [x, top - 0.02, z], [x, top + 2.6, z], 0.14, 6, true)
      B.geom('ext', 'decor', m.tree, B.geo('crown', () => new THREE.IcosahedronGeometry(2.1, 1)), [x, top + 4.0, z], [0, i, 0], [1.25, 1.45, 1.1], true)
    }
  }
  // extremos del modelo: las camaras terminan en un muro de cabecera y el terreno continua a nivel
  for (const [a, b] of [[-XW, -W], [W, XW]]) B.block('ext', 'floor', m.face, m.grass, a, b, ground, top - 0.02, near, back)
  // casetas y edificios a ambos lados (fotos 110219, 110435, 115231)
  shed(B, 'ext', sx - 22, near - 19, top, 9, 7, 4.5, m)
  shed(B, 'ext', sx - 22, back + 18, top, 9, 7, 4.5, m)
  shed(B, 'ext', sx + 25, back + 20, top, 14, 9, 6.4, m)

  // ============ RECORRIDO: puntos, vistas y limites de zonas (marco local) ============
  const pos = (x, y, z, yaw, label) => ({ position: [x, y, z], yaw, label })
  facility.layout = {
    minY: floor - 0.3,
    start: 'acceso',
    points: {
      acceso: pos(sx, top, -hw - 2.3, Math.PI, 'Plataforma de acceso'),
      exclusa: pos(sx, top, -hw - 1.2, Math.PI, 'Cruce de las compuertas'),
      escalera: pos(sx, top, entry - 0.7, Math.PI, 'Bajada a la galería'),
      galeria: pos(sx, floor, corrZ, -Math.PI / 2, 'Galería de servicio'),
      hidraulica: pos(rh, floor, rhz - 1.8, Math.PI, 'Sala hidráulica'),
      electronica: pos(re, floor, rez - 1.8, Math.PI, 'Gabinetes electrónicos'),
    },
    views: {
      general: { pos: [sx - 42, top + 27, -hw - 25], target: [sx, 0, hw + 9] },
      instalaciones: { pos: [sx - 17, top + 12, hw + 25], target: [sx, floor, corrZ] },
    },
    bounds: [
      { zone: 'hidraulica', x0: rh - 1.7, x1: rh + 1.7, z0: zf, z1: rhz + 2.8, y0: floor - 0.3, y1: floor + 2.7 },
      { zone: 'electronica', x0: re - 1.9, x1: re + 1.9, z0: zf, z1: rez + 2.7, y0: floor - 0.3, y1: floor + 2.7 },
      { zone: 'galeria', x0: g0, x1: g1, z0: zn, z1: zf, y0: floor - 0.3, y1: floor + 2.7 },
      { zone: 'escalera', x0: sx - 0.85, x1: sx + 0.85, z0: entry - 0.8, z1: stairEnd, y0: floor - 0.3, y1: top + 1.5 },
    ],
    // volumenes para el sistema de zonas (systems/Zones.jsx)
    under: { x0: fx0, x1: fx1, z0: iz0 + 0.3, z1: iz1 - 0.3, yTop: top - 0.6 },
    shaft: { x0: sx - 1.6, x1: sx + 1.6, z0: entry - 1.2, z1: zf, y0: floor - 0.5, y1: top + 3.5 },
    porch: { x0: sx - 7, x1: sx + 7, z0: iz0 - 1, z1: hz1, y0: top - 0.5, y1: top + 8 },
    top,
    floor,
  }
  return B
}

export default function ReferenceFacility({ L }) {
  const cutaway = useStore((s) => s.visitCutaway)
  const mode = useStore((s) => s.cameraMode)
  const built = useMemo(() => {
    const t0 = performance.now()
    const groups = { ext: new THREE.Group(), extCover: new THREE.Group(), int: new THREE.Group(), intCover: new THREE.Group() }
    for (const [k, g] of Object.entries(groups)) {
      g.name = 'INSTALACION_' + k
      // la fisica ignora la visibilidad por zonas: solo es una optimizacion de dibujo
      g.userData.userVisible = true
    }
    const mats = makeMaterials(L)
    const B = construct(L, mats)
    // edificio moderno de visitantes (foto 110435), fusionado por material
    const visitor = createModernVisitorBuilding()
    visitor.position.set(lock.stairX + 25, L.landing - 0.02, -lock.halfWidth - 12 - 18)
    visitor.updateMatrixWorld(true)
    visitor.traverse((o) => {
      if (o.isMesh) B.add('ext', 'decor', o.material, o.geometry, o.matrixWorld, true)
    })
    const stats = B.finish(groups)
    // agua de la camara paralela (mismo acabado que la camara principal)
    const g = facility.geo
    const wn = waterNormal(256).clone()
    wn.wrapS = wn.wrapT = THREE.RepeatWrapping
    wn.repeat.set(26, 26)
    wn.needsUpdate = true
    const water = new THREE.Mesh(
      new THREE.PlaneGeometry(lock.wallLen * 2, lock.halfWidth * 2),
      new THREE.MeshPhysicalMaterial({ color: '#415345', roughness: 0.22, metalness: 0, normalMap: wn, normalScale: new THREE.Vector2(0.11, 0.11), envMapIntensity: 0.65, specularIntensity: 0.55, ior: 1.333 }),
    )
    water.rotation.x = -Math.PI / 2
    water.position.set(0, -1.2, g.off)
    water.receiveShadow = true
    water.name = 'AGUA_CAMARA_PARALELA'
    water.userData = { noCollide: true, water: true }
    water.raycast = NO_RAYCAST
    groups.ext.add(water)
    facility.dynamic.push({ kind: 'water', texture: wn })
    const root = new THREE.Group()
    root.name = 'INSTALACIONES_VISITA'
    root.add(groups.ext, groups.extCover, groups.int, groups.intCover)
    Object.assign(facility, { root, ext: groups.ext, extCover: groups.extCover, int: groups.int, intCover: groups.intCover })
    facility.stats = { ...stats, ms: Math.round(performance.now() - t0) }
    if (window.__sim) window.__sim.facility = facility
    return root
  }, [L])

  // cuadros con fotos de la visita (texturas cargadas en segundo plano)
  useEffect(() => {
    const loader = new THREE.TextureLoader()
    const made = []
    for (const f of facility.frames || []) {
      const url = typeof window.__visitAsset === 'function' ? window.__visitAsset(f.photo) : f.photo
      const mat = new THREE.MeshStandardMaterial({ color: '#d9d9d9', roughness: 0.55 })
      loader.load(url, (tex) => {
        tex.colorSpace = THREE.SRGBColorSpace
        mat.map = tex
        mat.color.set('#ffffff')
        mat.needsUpdate = true
      })
      const pic = new THREE.Mesh(new THREE.PlaneGeometry(f.size[0], f.size[1]), mat)
      pic.position.set(f.pos[0] + (f.rotY < 0 ? -0.008 : 0.008), f.pos[1], f.pos[2])
      pic.rotation.y = f.rotY
      pic.name = 'CUADRO_' + f.photo.split('/').pop()
      pic.userData.noCollide = true
      pic.raycast = NO_RAYCAST
      facility.int.add(pic)
      made.push(pic)
    }
    return () =>
      made.forEach((o) => {
        o.removeFromParent()
        o.geometry.dispose()
        if (o.material.map) o.material.map.dispose()
        o.material.dispose()
      })
  }, [built])

  // corte de la vista general: se ocultan losa, casa y techos para ver las salas desde arriba
  useEffect(() => {
    facility.cutaway = !!(cutaway && mode === 'inspection')
  }, [cutaway, mode, built])

  const clock = useRef(0)
  useFrame((_, dt) => {
    clock.current += dt
    const slow = clock.current >= 0.2
    if (slow) clock.current = 0
    for (const d of facility.dynamic) {
      if (d.kind === 'water' && facility.ext && facility.ext.visible) {
        d.texture.offset.x += dt * 0.006
        d.texture.offset.y += dt * 0.0035
      }
      if (d.kind !== 'panel' || !slow || !facility.int || !facility.int.visible) continue
      const g = d.texture.image.getContext('2d')
      g.fillStyle = '#142932'
      g.fillRect(0, 0, 512, 288)
      g.fillStyle = '#9fc6bd'
      g.font = 'bold 40px monospace'
      g.fillText('PASAMANOS', 26, 64)
      g.font = 'bold 54px monospace'
      g.fillText(Math.round(motion.e * 100) + ' %', 26, 134)
      g.fillStyle = '#759996'
      g.font = '28px monospace'
      g.fillText(motionLabel(), 26, 192)
      g.fillStyle = '#2a3f48'
      g.fillRect(26, 226, 460, 22)
      g.fillStyle = '#2aa55a'
      g.fillRect(26, 226, 460 * motion.e, 22)
      d.texture.needsUpdate = true
    }
  })
  return <primitive object={built} />
}
