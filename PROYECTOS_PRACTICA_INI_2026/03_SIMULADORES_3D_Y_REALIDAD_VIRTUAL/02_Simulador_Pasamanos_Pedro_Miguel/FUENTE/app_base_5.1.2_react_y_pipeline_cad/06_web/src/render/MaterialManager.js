// MaterialManager.js - materiales PBR industriales (NuevoPrompt FASE 6). NO cambia la geometria: solo como la
// luz interactua con las piezas.
//
// - Clasifica cada pieza por su nombre / descripcion / numero de pieza / coleccion / color original de Inventor
//   (el modelo no trae nombres de apariencia: solo color difuso, brillo y marca "metal").
// - Crea MeshPhysicalMaterial compartidos por (material original x clase): acero pintado (pintura industrial
//   amarilla y de otros colores, con capa de barniz), acero galvanizado, acero inoxidable, aluminio, tornilleria
//   cincada, vastago cromado, goma y plastico (UHMW-PE).
// - Microdetalle procedural SIN texturas ni UV (el CAD no trae coordenadas UV): ruido 3D en espacio de objeto
//   (se queda "pegado" a la pieza aunque se mueva) que varia la rugosidad y perturba la normal (piel de naranja
//   de la pintura, granulado del galvanizado, cepillado del inoxidable). Se atenua con la distancia (LOD de
//   sombreado) y se desactiva en calidades BAJA/MEDIA y en el visor autonomo.
// - Desgaste de bordes MUY sutil (solo ULTRA): curvatura en pantalla -> leve aclarado/menor rugosidad en aristas.
import * as THREE from 'three'

// uniforms compartidos por todos los materiales (se cambian sin recompilar)
export const detailUniforms = {
  uDetail: { value: 1 }, // 0 = sin microdetalle
  uWear: { value: 0 }, // 0..1 desgaste de bordes
  uDetailFar: { value: 9 }, // distancia (m) a la que el microdetalle se desvanece
}

// parametros por clase (valores fisicamente plausibles; color null = color original del CAD)
export const CLASSES = {
  pintura_amarilla: { label: 'Acero con pintura industrial amarilla', color: null, metalness: 0.0, roughness: 0.52, clearcoat: 0.1, clearcoatRoughness: 0.5, scale: 190, bump: 0.6, rVar: 0.15, cVar: 0.045, wear: 1, envI: 0.9 },
  pintura_industrial: { label: 'Acero con pintura industrial', color: null, metalness: 0.0, roughness: 0.5, clearcoat: 0.18, clearcoatRoughness: 0.38, scale: 170, bump: 0.45, rVar: 0.1, cVar: 0.03, wear: 0.7, envI: 1.0 },
  acero_galvanizado: { label: 'Acero galvanizado en caliente', color: '#9da3a8', metalness: 0.9, roughness: 0.52, clearcoat: 0, clearcoatRoughness: 0, scale: 12, bump: 0.25, rVar: 0.12, cVar: 0.035, wear: 0, envI: 1.0 },
  acero_inoxidable: { label: 'Acero inoxidable', color: '#c4c8cb', metalness: 1.0, roughness: 0.24, clearcoat: 0, clearcoatRoughness: 0, scale: 420, bump: 0.22, rVar: 0.07, cVar: 0.015, wear: 0, brushed: 1, envI: 1.0 },
  aluminio: { label: 'Aluminio', color: '#bcc1c6', metalness: 1.0, roughness: 0.34, clearcoat: 0, clearcoatRoughness: 0, scale: 300, bump: 0.2, rVar: 0.08, cVar: 0.02, wear: 0, envI: 1.0 },
  tornilleria: { label: 'Tornilleria de acero cincado', color: '#b4b8bb', metalness: 1.0, roughness: 0.3, clearcoat: 0, clearcoatRoughness: 0, scale: 700, bump: 0.18, rVar: 0.1, cVar: 0.03, wear: 0, envI: 1.0 },
  cromo: { label: 'Vastago cromado (cromo duro)', color: '#eceff1', metalness: 1.0, roughness: 0.1, clearcoat: 0, clearcoatRoughness: 0, scale: 900, bump: 0.05, rVar: 0.02, cVar: 0.005, wear: 0, envI: 1.1 },
  goma: { label: 'Goma / elastomero', color: '#1d1e1f', metalness: 0.0, roughness: 0.86, clearcoat: 0, clearcoatRoughness: 0, scale: 260, bump: 0.3, rVar: 0.06, cVar: 0.02, wear: 0, envI: 0.6 },
  plastico: { label: 'Plastico tecnico (UHMW-PE)', color: null, metalness: 0.0, roughness: 0.56, clearcoat: 0, clearcoatRoughness: 0, scale: 240, bump: 0.2, rVar: 0.06, cVar: 0.02, wear: 0, envI: 0.8 },
  acero: { label: 'Acero (acabado segun CAD)', color: null, metalness: 0.85, roughness: 0.4, clearcoat: 0, clearcoatRoughness: 0, scale: 160, bump: 0.3, rVar: 0.1, cVar: 0.03, wear: 0, envI: 1.0 },
}

const RX = (s) => new RegExp(s, 'i')
const R_INOX = RX('INOX|STAINLESS|\\bSS\\b|CORROSION-RESISTANT|316|18-8')
const R_GALV = RX('GRID|GRATING|REJILLA|GALVAN')
const R_RUBBER = RX('GOMA|RUBBER|NEOPREN|CAUCHO|ELASTOM|BUMPER|AMORTIG')
const R_PLASTIC = RX('UHMW|NYLON|POLIET|PLASTIC|PL[ÁA]STICO|DELRIN|KNOB|PERILLA')
const R_ALU = RX('ALUMIN')
const R_ROD = RX('VASTAGO|V[ÁA]STAGO|PISTON ROD|\\bROD\\b')

function cadHSL(mat) {
  const c = mat && mat.color ? mat.color : new THREE.Color('#888')
  const hsl = { h: 0, s: 0, l: 0 }
  c.getHSL(hsl, THREE.SRGBColorSpace)
  return hsl
}

// clase PBR de una pieza (userData de la pieza de Inventor + material original de la malla)
export function classify(u, mat) {
  const txt = [u.inventorName, u.description, u.partNumber, u.inventorFile, u.partTypeLabel, u.partType].filter(Boolean).join(' ')
  const hsl = cadHSL(mat)
  const yellow = hsl.h > 0.1 && hsl.h < 0.19 && hsl.s > 0.45 && hsl.l > 0.25
  if (u.partType === 'vastago' || (u.collection === 'CYLINDER' && R_ROD.test(txt))) return 'cromo'
  if (R_RUBBER.test(txt)) return 'goma'
  if (R_PLASTIC.test(txt)) return 'plastico'
  if (R_GALV.test(txt)) return 'acero_galvanizado'
  if (R_ALU.test(txt)) return 'aluminio'
  if (u.collection === 'FASTENERS' || /tornillo|tuerca|arandela|pasador|perno|clip|prisionero/.test(u.partType || '')) {
    return R_INOX.test(txt) ? 'acero_inoxidable' : 'tornilleria'
  }
  if (R_INOX.test(txt)) return 'acero_inoxidable'
  if (yellow) return 'pintura_amarilla'
  if (hsl.s > 0.25) return 'pintura_industrial' // pintura de color (azul, naranja, verde...)
  // gris/blanco: estructura de acero pintada
  if (u.collection === 'FRAME' || u.collection === 'ARMS' || u.collection === 'LINKAGES' || u.collection === 'CYLINDER' || u.collection === 'HANDRAIL') return 'pintura_industrial'
  return 'acero'
}

// ------------------------------------------------------------------ inyeccion de shader (microdetalle)
const NOISE_GLSL = /* glsl */ `
uniform float uDetail;
uniform float uWear;
uniform float uDetailFar;
uniform float uScale;
uniform float uBump;
uniform float uRVar;
uniform float uCVar;
uniform float uWearK;
uniform float uBrushed;
varying vec3 vDPos;
varying vec3 vDNrm;
float dHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float dNoise(vec3 x) {
  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(dHash(i), dHash(i + vec3(1,0,0)), f.x), mix(dHash(i + vec3(0,1,0)), dHash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(dHash(i + vec3(0,0,1)), dHash(i + vec3(1,0,1)), f.x), mix(dHash(i + vec3(0,1,1)), dHash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
vec3 dPerturb(vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection) {
  vec3 vSigmaX = dFdx(surf_pos.xyz); vec3 vSigmaY = dFdy(surf_pos.xyz); vec3 vN = surf_norm;
  vec3 R1 = cross(vSigmaY, vN); vec3 R2 = cross(vN, vSigmaX);
  float fDet = dot(vSigmaX, R1) * faceDirection;
  vec3 vGrad = sign(fDet) * (dHdxy.x * R1 + dHdxy.y * R2);
  return normalize(abs(fDet) * surf_norm - vGrad);
}
`

function inject(mat, p) {
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, detailUniforms)
    sh.uniforms.uScale = { value: p.scale }
    sh.uniforms.uBump = { value: p.bump }
    sh.uniforms.uRVar = { value: p.rVar }
    sh.uniforms.uCVar = { value: p.cVar }
    sh.uniforms.uWearK = { value: p.wear }
    sh.uniforms.uBrushed = { value: p.brushed || 0 }
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vDPos;\nvarying vec3 vDNrm;')
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>
        // posicion en espacio de objeto escalada a metros (la geometria cuantizada lleva la escala en el nodo)
        #ifdef USE_BATCHING
        vec3 dS = vec3(length(batchingMatrix[0].xyz), length(batchingMatrix[1].xyz), length(batchingMatrix[2].xyz));
        #else
        vec3 dS = vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), length(modelMatrix[2].xyz));
        #endif
        vDPos = position * dS;
        vDNrm = normal;`,
      )
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\n' + NOISE_GLSL)
      .replace(
        '#include <color_fragment>',
        `#include <color_fragment>
        float dFade = uDetail * (1.0 - smoothstep(uDetailFar * 0.35, uDetailFar, length(vViewPosition)));
        vec3 dP = vDPos * uScale;
        if (uBrushed > 0.5) {
          // cepillado: ruido estirado a lo largo del eje dominante de la cara
          vec3 an = abs(normalize(vDNrm));
          dP = an.x > an.y && an.x > an.z ? vec3(dP.x * 0.3, dP.y, dP.z * 0.02) : an.y > an.z ? vec3(dP.x, dP.y * 0.3, dP.z * 0.02) : vec3(dP.x, dP.y * 0.02, dP.z * 0.3);
        }
        // anti-aliasing del detalle procedural: se desvanece cuando una celda de ruido ocupa menos de ~1 pixel
        float dFw = length(fwidth(dP));
        float dAA1 = 1.0 - smoothstep(0.35, 1.0, dFw);
        float dAA2 = 1.0 - smoothstep(0.35, 1.0, dFw * 0.13);
        float dN1 = mix(0.5, dNoise(dP), dAA1);
        float dN2 = mix(0.5, dNoise(dP * 0.13 + 7.1), dAA2);
        dFade *= dAA1;
        diffuseColor.rgb *= 1.0 + uCVar * (dN2 - 0.5) * 2.0 * min(1.0, uDetail * dAA2 + 0.35 * dAA2);`,
      )
      .replace(
        '#include <roughnessmap_fragment>',
        `#include <roughnessmap_fragment>
        roughnessFactor = clamp(roughnessFactor + uRVar * ((dN1 * 0.6 + dN2 * 0.4) - 0.5) * 2.0, 0.03, 1.0);`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
        if (dFade > 0.01) {
          float dH = (dN1 * 0.8 + mix(0.5, dNoise(dP * 2.3), 1.0 - smoothstep(0.35, 1.0, dFw * 2.3)) * 0.2) * uBump * 0.0007 * dFade;
          normal = dPerturb(-vViewPosition, normal, vec2(dFdx(dH), dFdy(dH)), faceDirection);
        }
        if (uWear > 0.0 && uWearK > 0.0) {
          // desgaste de aristas: curvatura aparente en pantalla (muy sutil, sin suciedad)
          float curv = length(fwidth(normal)) / max(length(fwidth(vViewPosition)), 1e-4) * 0.004;
          float edge = smoothstep(0.55, 1.0, curv) * smoothstep(0.35, 0.8, dN2) * uWear * uWearK * dFade;
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.82 + vec3(0.06), edge * 0.5);
          roughnessFactor = mix(roughnessFactor, roughnessFactor * 0.75, edge);
        }`,
      )
  }
  mat.customProgramCacheKey = () => 'pbrDetail:' + (p.brushed ? 'b' : 'n')
}

const cache = new Map()

// albedo fisicamente plausible: se conserva el TONO del color de Inventor pero se acota la claridad y la
// saturacion a valores reales de pintura / plastico (una pintura gris "casi blanca" del CAD tiene albedo ~0,85,
// y la pintura industrial real ronda 0,5-0,65). Amarillo: rango de amarillo de seguridad industrial.
function albedo(p, cls, orig) {
  if (p.color) return new THREE.Color(p.color)
  const c = orig.color ? orig.color.clone() : new THREE.Color('#888')
  const hsl = { h: 0, s: 0, l: 0 }
  c.getHSL(hsl, THREE.SRGBColorSpace)
  if (cls === 'pintura_amarilla') {
    hsl.h = THREE.MathUtils.clamp(hsl.h, 0.115, 0.145)
    hsl.s = Math.min(hsl.s, 0.9)
    hsl.l = THREE.MathUtils.clamp(hsl.l, 0.42, 0.5)
  } else if (hsl.h > .22 && hsl.h < .48 && hsl.s > .12) {
    // Pintura verde oscura de las hojas, observada en las fotos de la visita.
    return new THREE.Color('#354439')
  } else if (cls === 'pintura_industrial') {
    hsl.s = Math.min(hsl.s, 0.72)
    hsl.l = Math.min(hsl.l, 0.62)
  } else if (cls === 'plastico') {
    hsl.l = Math.min(hsl.l, 0.68)
  } else if (cls === 'acero') {
    hsl.l = Math.min(hsl.l, 0.7)
  }
  c.setHSL(hsl.h, hsl.s, hsl.l, THREE.SRGBColorSpace)
  return c
}

// material PBR para (material original, clase)
export function pbrFor(orig, cls) {
  const key = orig.uuid + ':' + cls
  let m = cache.get(key)
  if (m) return m
  const p = CLASSES[cls] || CLASSES.acero
  m = new THREE.MeshPhysicalMaterial({
    color: albedo(p, cls, orig),
    metalness: p.metalness,
    roughness: p.roughness,
    clearcoat: p.clearcoat,
    clearcoatRoughness: p.clearcoatRoughness,
    envMapIntensity: p.envI,
    side: THREE.FrontSide,
  })
  m.name = (orig.name || 'mat') + '__' + cls
  m.userData.pbrClass = cls
  m.userData.clearcoatBase = p.clearcoat
  inject(m, p)
  cache.set(key, m)
  return m
}

// sustituye el material de cada malla por su version PBR; devuelve estadisticas por clase
export function upgradeMeshes(meshes, partOfMesh) {
  const stats = {}
  for (const mesh of meshes) {
    const part = partOfMesh(mesh)
    const u = part ? part.userData : {}
    const orig = mesh.userData.cadMaterial || mesh.material
    mesh.userData.cadMaterial = orig
    const cls = classify(u, orig)
    const m = pbrFor(orig, cls)
    mesh.material = m
    mesh.userData.origMaterial = m
    mesh.userData.pbrClass = cls
    if (part) part.userData.materialClass = CLASSES[cls].label
    stats[cls] = (stats[cls] || 0) + 1
  }
  return stats
}

// material de CLASE con color por vertice: las hojas combinadas (TwinLeaf) agrupan en una sola malla las piezas
// de una misma clase aunque su color difiera (el color de cada pieza viaja en los vertices). Mismos parametros,
// microdetalle y ajustes de calidad que los materiales por pieza.
export function classMaterial(cls) {
  const key = 'vc:' + cls
  let m = cache.get(key)
  if (m) return m
  const p = CLASSES[cls] || CLASSES.acero
  m = new THREE.MeshPhysicalMaterial({
    color: '#ffffff',
    vertexColors: true,
    metalness: p.metalness,
    roughness: p.roughness,
    clearcoat: qualityCC ? p.clearcoat : 0,
    clearcoatRoughness: p.clearcoatRoughness,
    envMapIntensity: p.envI,
    side: THREE.FrontSide,
  })
  m.name = 'CLASE__' + cls
  m.userData.pbrClass = cls
  m.userData.clearcoatBase = p.clearcoat
  inject(m, p)
  cache.set(key, m)
  return m
}

export function allPbrMaterials() {
  return [...cache.values()]
}

// perfil de calidad -> microdetalle, desgaste, barniz
let qualityCC = true // barniz activo segun el ultimo perfil de calidad aplicado

export function applyMaterialQuality(q, standalone) {
  const hi = q === 'ALTA' || q === 'ULTRA'
  qualityCC = hi && !standalone
  detailUniforms.uDetail.value = hi && !standalone ? 1 : 0
  detailUniforms.uWear.value = q === 'ULTRA' && !standalone ? 1 : 0
  detailUniforms.uDetailFar.value = q === 'ULTRA' ? 14 : 9
  for (const m of cache.values()) {
    const cc = hi && !standalone ? m.userData.clearcoatBase : 0
    if (m.clearcoat !== cc) m.clearcoat = cc // (0 <-> >0 recompila una vez)
  }
}
