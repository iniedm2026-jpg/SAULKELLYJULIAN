// Materiales PBR compartidos. Se amplían los shaders estándar de three.js con:
//  - variación macro en espacio del mundo (rompe la repetición de las texturas),
//  - banda de humedad/algas en los paramentos según la oscilación del agua en cada tramo.
import * as THREE from 'three';
import * as TX from './textures.js';
import { WET_BANDS } from '../core/config.js';

export const shared = {
  uMacro: { value: null },
  uBandZ: { value: new THREE.Vector3(WET_BANDS.zLakeEnd, WET_BANDS.zUpperEnd, WET_BANDS.zLowerEnd) },
  uBandLake: { value: new THREE.Vector2(...WET_BANDS.lake) },
  uBandUpper: { value: new THREE.Vector2(...WET_BANDS.upper) },
  uBandLower: { value: new THREE.Vector2(...WET_BANDS.lower) },
  uBandSea: { value: new THREE.Vector2(...WET_BANDS.sea) },
  uTime: { value: 0 },
};

const PARS = /* glsl */`
varying vec3 vWPos;
uniform sampler2D uMacro;
uniform vec3 uBandZ;
uniform vec2 uBandLake, uBandUpper, uBandLower, uBandSea;
float gWet = 0.0;
vec2 wetBand(float z){
  if (z < uBandZ.x) return uBandLake;
  if (z < uBandZ.y) return uBandUpper;
  if (z < uBandZ.z) return uBandLower;
  return uBandSea;
}`;

export function patch(mat, { wet = false, macro = 0.0, macroScale = 0.0025, dual = false } = {}) {
  mat.defines = mat.defines || {};
  if (wet) mat.defines.WET_BAND = '';
  if (dual) mat.defines.DUAL_SCALE = '';
  if (macro > 0) { mat.defines.MACRO = ''; mat.defines.MACRO_AMT = macro.toFixed(3); mat.defines.MACRO_SCALE = macroScale.toFixed(5); }
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uMacro = shared.uMacro;
    shader.uniforms.uBandZ = shared.uBandZ;
    shader.uniforms.uBandLake = shared.uBandLake; shader.uniforms.uBandUpper = shared.uBandUpper;
    shader.uniforms.uBandLower = shared.uBandLower; shader.uniforms.uBandSea = shared.uBandSea;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWPos;')
      .replace('#include <project_vertex>', `#include <project_vertex>
        vec4 wpos4 = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          wpos4 = instanceMatrix * wpos4;
        #endif
        vWPos = (modelMatrix * wpos4).xyz;`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + PARS)
      .replace('#include <map_fragment>', `#include <map_fragment>
        #if defined(DUAL_SCALE) && defined(USE_MAP)
          vec4 tx2 = texture2D(map, vMapUv * 0.213 + vec2(0.37, 0.11));
          diffuseColor.rgb = mix(diffuseColor.rgb, tx2.rgb * diffuse, 0.5);
        #endif
        #ifdef MACRO
          float mcr = texture2D(uMacro, vWPos.xz * MACRO_SCALE + vWPos.y * 0.0015).r;
          float mcr2 = texture2D(uMacro, vWPos.xz * MACRO_SCALE * 7.3 + vWPos.y * 0.01).g;
          diffuseColor.rgb *= 1.0 + MACRO_AMT * ((mcr - 0.5) * 2.0 + (mcr2 - 0.5));
        #endif
        #ifdef WET_BAND
          vec2 band = wetBand(vWPos.z);
          float yy = vWPos.y;
          float nz = texture2D(uMacro, vec2(vWPos.x + vWPos.z, yy * 3.0) * 0.02).b;
          float hi = band.y + (nz - 0.5) * 0.5;
          gWet = 1.0 - smoothstep(hi - 0.15, hi + 0.35, yy);
          float edge = exp(-pow((yy - hi) / 0.3, 2.0));
          float sub = 1.0 - smoothstep(band.x - 1.0, band.x + 0.3, yy);
          diffuseColor.rgb *= mix(vec3(1.0), vec3(0.50, 0.53, 0.46), gWet);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.10, 0.12, 0.08), edge * 0.45);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.13, 0.17, 0.12), sub * 0.55);
        #endif`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        #ifdef WET_BAND
          roughnessFactor = mix(roughnessFactor, 0.42, gWet * 0.7);
        #endif`);
  };
  mat.customProgramCacheKey = () => `p:${wet}:${macro}:${macroScale}:${dual}`;
  return mat;
}

let M = null;
export function materials() { return M; }

const texRes = quality => quality.texRes || (quality.preset === 'ultra' ? 2048 : quality.preset === 'bajo' ? 512 : 1024);   // VR: el perfil del visor puede fijar texRes

// V4.1 · Generación de las texturas procedurales por partes, cediendo el control al navegador entre ellas para que la
// pantalla de carga muestre el avance real (las mismas texturas y resoluciones que createMaterials sin 'pre').
// tick(nombre, fracción) se llama al terminar cada parte; fracción = trabajo acumulado medido en el equipo de referencia.
export async function prepareTextures(quality, tick = async () => { }) {
  const res = texRes(quality), T = {};
  TX.setAnisotropy(quality.aniso || 8);
  const parts = [
    ['macro', () => { T.macro = TX.macroNoise(); }, 0.04, 'hormigón'],
    ['cw', () => { T.cw = TX.concreteWall(res); }, 0.30, 'hormigón'],
    ['cd', () => { T.cd = TX.concreteDeck(res); }, 0.22, 'hormigón'],
    ['st', () => { T.st = TX.steelPlate(res); }, 0.18, 'acero'],
    ['veg', () => { T.gr = TX.grass(512); T.fo = TX.foliage(512); }, 0.13, 'vegetación'],
    ['urb', () => { T.ro = TX.roofTiles(512); T.stc = TX.stucco(512); T.as = TX.asphalt(512); }, 0.13, 'cubiertas y pavimentos'],
  ];
  let acc = 0;
  for (const [name, fn, w, label] of parts) { fn(); acc += w; await tick(label, acc); }
  return T;
}

export function createMaterials(quality, pre = null) {
  const res = texRes(quality);
  TX.setAnisotropy(quality.aniso || 8);
  shared.uMacro.value = pre ? pre.macro : TX.macroNoise();
  const cw = pre ? pre.cw : TX.concreteWall(res), cd = pre ? pre.cd : TX.concreteDeck(res), st = pre ? pre.st : TX.steelPlate(res);
  const gr = pre ? pre.gr : TX.grass(512), ro = pre ? pre.ro : TX.roofTiles(512), stc = pre ? pre.stc : TX.stucco(512), as = pre ? pre.as : TX.asphalt(512), fo = pre ? pre.fo : TX.foliage(512);

  M = {
    wall: patch(new THREE.MeshStandardMaterial({ ...cw, color: 0xffffff, roughness: 1, metalness: 0, normalScale: new THREE.Vector2(0.9, 0.9) }), { wet: true, macro: 0.10 }),
    deck: patch(new THREE.MeshStandardMaterial({ ...cd, color: 0xd9d6cf, roughness: 1, metalness: 0 }), { macro: 0.08, dual: true }),
    floor: new THREE.MeshStandardMaterial({ color: 0x3b3f38, roughness: 1 }),
    steel: patch(new THREE.MeshStandardMaterial({ ...st, color: 0xffffff, roughness: 1, metalness: 0.35, normalScale: new THREE.Vector2(1, 1) }), { wet: true, macro: 0.05 }),
    steelDark: new THREE.MeshStandardMaterial({ color: 0x2a2d2f, roughness: 0.55, metalness: 0.6 }),
    machine: new THREE.MeshStandardMaterial({ color: 0x3f4a3f, roughness: 0.5, metalness: 0.55 }),
    rail: new THREE.MeshStandardMaterial({ color: 0x8a8580, roughness: 0.32, metalness: 0.9 }),
    rack: new THREE.MeshStandardMaterial({ color: 0x3a342e, roughness: 0.6, metalness: 0.7 }),
    slot: new THREE.MeshStandardMaterial({ color: 0x1b1c1d, roughness: 0.9 }),
    yellow: new THREE.MeshStandardMaterial({ color: 0xe8b40f, roughness: 0.55, metalness: 0.05 }),
    yellowRail: new THREE.MeshStandardMaterial({ color: 0xd7a20d, roughness: 0.45, metalness: 0.3 }),
    black: new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.6, metalness: 0.3 }),
    white: new THREE.MeshStandardMaterial({ color: 0xf1efe9, roughness: 0.6 }),
    whiteMetal: new THREE.MeshStandardMaterial({ color: 0xdcdcd8, roughness: 0.35, metalness: 0.6 }),
    blue: new THREE.MeshStandardMaterial({ color: 0x1d4f9c, roughness: 0.5 }),
    red: new THREE.MeshStandardMaterial({ color: 0xa3241d, roughness: 0.55 }),
    grating: new THREE.MeshStandardMaterial({ map: TX.grating(), color: 0x9aa0a4, roughness: 0.6, metalness: 0.7, alphaTest: 0.5, side: THREE.DoubleSide }),
    lawn: patch(new THREE.MeshStandardMaterial({ ...gr, color: 0xe6e6e0, roughness: 1 }), { macro: 0.26, macroScale: 0.006, dual: true }),
    sidewalk: patch(new THREE.MeshStandardMaterial({ ...cd, color: 0xdedbd3, roughness: 1 }), { macro: 0.06 }),
    asphalt: patch(new THREE.MeshStandardMaterial({ ...as, color: 0xffffff, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), { macro: 0.12 }),
    marking: new THREE.MeshStandardMaterial({ color: 0xe9e6dc, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }),
    riprap: patch(new THREE.MeshStandardMaterial({ ...cw, color: 0x9c968a, roughness: 1 }), { wet: false, macro: 0.2 }),
    stucco: patch(new THREE.MeshStandardMaterial({ ...stc, color: 0xffffff, roughness: 1 }), { macro: 0.04 }),
    roof: new THREE.MeshStandardMaterial({ ...ro, color: 0xffffff, roughness: 1 }),
    tan: patch(new THREE.MeshStandardMaterial({ ...stc, color: 0xd8c39a, roughness: 1 }), { macro: 0.05 }),
    glass: new THREE.MeshStandardMaterial({ color: 0x23323b, roughness: 0.06, metalness: 0.9, envMapIntensity: 1.2 }),
    glassRail: new THREE.MeshStandardMaterial({ color: 0x9fb8c0, roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.28, depthWrite: false }),
    lampGlow: new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff2d0, emissiveIntensity: 0.0, roughness: 0.3 }),
    pole: new THREE.MeshStandardMaterial({ color: 0xb9bcbc, roughness: 0.4, metalness: 0.8 }),
    foliage: new THREE.MeshStandardMaterial({ ...fo, color: 0xffffff, roughness: 1, vertexColors: true }),
    trunk: new THREE.MeshStandardMaterial({ color: 0x5c5045, roughness: 1 }),
    palmTrunk: new THREE.MeshStandardMaterial({ color: 0x8f8574, roughness: 1 }),
    frond: new THREE.MeshStandardMaterial({ map: TX.palmFrond(), color: 0xffffff, roughness: 0.9, alphaTest: 0.4, side: THREE.DoubleSide }),
    chain: new THREE.MeshStandardMaterial({ color: 0xd2a512, roughness: 0.5, metalness: 0.4 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x1d1d1d, roughness: 0.95 }),
    // V2 · materiales añadidos a partir de las fotos reales (los de la V1 no se modifican)
    rustPlate: patch(new THREE.MeshStandardMaterial({ ...st, color: 0x8a6a52, roughness: 1, metalness: 0.3 }), { macro: 0.12 }),   // chapas que cubren los nichos
    coping: new THREE.MeshStandardMaterial({ color: 0x5e4535, roughness: 0.75, metalness: 0.4 }),                               // canto de acero del borde de las cámaras
    hatch: new THREE.MeshStandardMaterial({ color: 0x8f989e, roughness: 0.62, metalness: 0.15, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), // tapas de registro grises
    hatchBorder: new THREE.MeshStandardMaterial({ color: 0xe9b80f, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }),          // borde amarillo pintado
    walkway: new THREE.MeshStandardMaterial({ ...st, color: 0xb5babb, roughness: 1, metalness: 0.25 }),                           // pasarela gris de las hojas
    // V3 · entorno real (calles de tierra, edificios auxiliares, Centro de Visitantes, IMAX, mirador y vertedero)
    dirtRoad: patch(new THREE.MeshStandardMaterial({ ...as, color: 0xb08a62, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), { macro: 0.2 }),
    roofLight: new THREE.MeshStandardMaterial({ color: 0xc9cbc8, roughness: 0.5, metalness: 0.55 }),
    roofGray: new THREE.MeshStandardMaterial({ color: 0x6d7072, roughness: 0.6, metalness: 0.45 }),
    roofBlue: new THREE.MeshStandardMaterial({ color: 0x3e6a9a, roughness: 0.5, metalness: 0.5 }),
    cream: patch(new THREE.MeshStandardMaterial({ ...stc, color: 0xf0e6cf, roughness: 1 }), { macro: 0.05 }),
    sand: patch(new THREE.MeshStandardMaterial({ ...stc, color: 0xdcc596, roughness: 1 }), { macro: 0.06 }),     // fachadas color arena del CVM e IMAX
    curtain: new THREE.MeshStandardMaterial({ color: 0x5d7f8c, roughness: 0.05, metalness: 0.85, envMapIntensity: 1.3 }),   // muro cortina azul verdoso
    mullion: new THREE.MeshStandardMaterial({ color: 0xd9dcdc, roughness: 0.35, metalness: 0.7 }),
    tensile: new THREE.MeshStandardMaterial({ color: 0xf6f6f3, roughness: 0.75, side: THREE.DoubleSide }),          // carpas / cubiertas tensadas blancas
    solar: new THREE.MeshStandardMaterial({ color: 0x1c2533, roughness: 0.15, metalness: 0.6 }),                     // paneles de vidrio oscuro de la escalinata
    tankWhite: new THREE.MeshStandardMaterial({ color: 0xe9ebe8, roughness: 0.45, metalness: 0.4 }),
  };
  // el follaje usa color por instancia
  M.foliage.color.set(0xffffff);
  // V3: follaje de tarjetas con transparencia; ambas caras se iluminan con la misma normal (luz translúcida suave)
  M.foliageCards = new THREE.MeshStandardMaterial({ map: TX.leafCluster(256), alphaTest: 0.42, side: THREE.DoubleSide, vertexColors: true, roughness: 0.82 });
  M.foliageCards.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;'); };
  // V5.0: viento en la vegetación (copas, tarjetas de hojas y frondas de palma)
  for (const k of ['foliage', 'foliageCards', 'frond']) addWind(M[k], k === 'frond' ? 1.6 : 1);
  return M;
}
// V5.0 · Viento: desplazamiento en el sombreador de vértices, mayor cuanto más alto está el vértice dentro del árbol y
// con fase según la posición de cada ejemplar (las copas no se mueven al unísono); ráfagas lentas (main.js anima WIND).
export const WIND = { uWindTime: { value: 0 }, uWindAmp: { value: 1 } };
function addWind(mat, k = 1) {
  const prev = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    if (prev) prev(sh, r);
    sh.uniforms.uWindTime = WIND.uWindTime; sh.uniforms.uWindAmp = WIND.uWindAmp;
    sh.vertexShader = 'uniform float uWindTime;\nuniform float uWindAmp;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      {
        #ifdef USE_INSTANCING
          vec4 wo = modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);
        #else
          vec4 wo = modelMatrix * vec4(0.0, 0.0, 0.0, 1.0);
        #endif
        float hgt = clamp(position.y / 10.0, 0.0, 1.6);
        float ph = wo.x * 0.071 + wo.z * 0.053;
        float sw = (sin(uWindTime * 1.25 + ph) * 0.55 + sin(uWindTime * 2.9 + ph * 1.9) * 0.22 + sin(uWindTime * 6.1 + position.x * 0.9) * 0.06) * uWindAmp * ${(0.09 * k).toFixed(3)} * hgt * hgt;
        transformed.x += sw; transformed.z += sw * 0.55;
      }`);
  };
  mat.customProgramCacheKey = () => 'viento' + k;
}
