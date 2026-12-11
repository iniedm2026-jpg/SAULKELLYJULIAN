// Cielo tropical propio: degradado cenit/horizonte, halo y disco solar, bruma y cúmulos procedurales.
// Se renderiza a un cubemap HDR que sirve de fondo, de reflejo para el agua y de iluminación ambiental (PMREM).
import * as THREE from 'three';
import { GEO } from '../core/config.js';
import { waterShared } from './water.js';

// Hora del día: elevación y rumbo verdadero del sol calculados (algoritmo solar NOAA simplificado) para las Esclusas de
// Miraflores (8,997° N, 79,592° O, UTC−5) el 6 de octubre (fecha de las fotos de referencia), y paleta del cielo (lineal)
export const TIMES = {
  'amanecer': { label: 'Amanecer', hora: '06:35', elev: 6, bearing: 96, exposure: 0.69, sunI: 2.2, coverage: 0.47,
    zenith: [0.16, 0.26, 0.55], horizon: [1.35, 0.95, 0.72], sun: [1.0, 0.62, 0.36], fog: [0.80, 0.70, 0.66] },
  'mañana': { label: 'Mañana', hora: '08:50', elev: 39, bearing: 104, exposure: 0.575, sunI: 3.4, coverage: 0.48,
    zenith: [0.13, 0.33, 0.95], horizon: [0.95, 1.12, 1.32], sun: [1.0, 0.95, 0.86], fog: [0.70, 0.78, 0.86] },
  'mediodía': { label: 'Mediodía', hora: '12:00', elev: 75.6, bearing: 174, exposure: 0.52, sunI: 3.7, coverage: 0.5,
    zenith: [0.12, 0.31, 0.92], horizon: [1.0, 1.15, 1.35], sun: [1.0, 0.97, 0.9], fog: [0.72, 0.80, 0.88] },
  'tarde': { label: 'Tarde', hora: '15:45', elev: 34, bearing: 257, exposure: 0.575, sunI: 3.3, coverage: 0.48,
    zenith: [0.14, 0.32, 0.90], horizon: [1.05, 1.08, 1.18], sun: [1.0, 0.90, 0.75], fog: [0.74, 0.77, 0.82] },
  'atardecer': { label: 'Atardecer', hora: '17:40', elev: 5.6, bearing: 264, exposure: 0.71, sunI: 2.0, coverage: 0.45,
    zenith: [0.14, 0.20, 0.46], horizon: [1.5, 0.82, 0.48], sun: [1.0, 0.55, 0.30], fog: [0.82, 0.66, 0.58] },
};

const SKY_VERT = /* glsl */`varying vec3 vDir; void main() { vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const SKY_FRAG = /* glsl */`
uniform vec3 uSun, uZenith, uHorizon, uSunCol, uGround;
uniform float uTime, uCover;
varying vec3 vDir;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 6; i++) { s += a * n(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
void main() {
  vec3 d = normalize(vDir);
  float y = d.y;
  // degradado: más saturado en el cenit, bruma luminosa en el horizonte
  float t = pow(clamp(y, 0.0, 1.0), 0.42);
  vec3 col = mix(uHorizon, uZenith, t);
  float mu = max(dot(d, uSun), 0.0);
  col += uSunCol * (pow(mu, 6.0) * 0.55 + pow(mu, 64.0) * 1.2) * (0.6 + 0.4 * (1.0 - t));
  col += uSunCol * smoothstep(0.9993, 0.99965, mu) * 40.0;                   // disco solar
  if (y < 0.0) col = mix(uHorizon * 0.9, uGround, smoothstep(0.0, -0.25, y));
  // cúmulos
  if (y > 0.0) {
    vec2 p = d.xz / (y + 0.1) * 1.5 + vec2(uTime * 0.004, uTime * 0.0016);
    float base = fbm(p * 1.05);
    float detail = fbm(p * 4.1 + 3.1);
    float dens = smoothstep(uCover, uCover + 0.2, base * 0.75 + detail * 0.33);
    float toward = fbm((p + uSun.xz * 0.06) * 1.05) - base;
    float lit = clamp(0.62 + toward * 3.2, 0.0, 1.0);
    vec3 cloudLit = uSunCol * 2.1 + uHorizon * 0.35;
    vec3 cloudShade = mix(uZenith, uHorizon, 0.55) * 0.95;
    vec3 cc = mix(cloudShade, cloudLit, lit) * (1.0 + pow(mu, 8.0) * 1.5);
    float fade = smoothstep(0.0, 0.16, y);
    col = mix(col, cc, dens * fade * 0.97);
  }
  gl_FragColor = vec4(col, 1.0);
}`;

export class SkySystem {
  constructor(renderer, scene, quality) {
    this.renderer = renderer; this.scene = scene;
    this.skyScene = new THREE.Scene();
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { uSun: { value: new THREE.Vector3(0, 1, 0) }, uZenith: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() }, uSunCol: { value: new THREE.Color() }, uGround: { value: new THREE.Color(0.08, 0.1, 0.08) }, uTime: { value: 0 }, uCover: { value: 0.5 } },
      vertexShader: SKY_VERT, fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false,
    });
    this.skyScene.add(new THREE.Mesh(new THREE.SphereGeometry(5000, 64, 32), this.skyMat));
    const res = quality.cloudRes || 512;
    this.cubeRT = new THREE.WebGLCubeRenderTarget(res, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.cubeCam = new THREE.CubeCamera(1, 20000, this.cubeRT);
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.envRT = null;
    this.sun = new THREE.DirectionalLight(0xffffff, 3);
    this.sun.castShadow = true;
    this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.6;
    this.sunTarget = new THREE.Object3D(); this.sun.target = this.sunTarget;
    scene.add(this.sun, this.sunTarget);
    this.hemi = new THREE.HemisphereLight(0xbfd6ff, 0x3a4a2a, 0.25);
    scene.add(this.hemi);
    scene.background = this.cubeRT.texture;
    scene.fog = new THREE.FogExp2(0xb8c6d0, 0.00023);
    waterShared.uEnv.value = this.cubeRT.texture;
    this.sunDir = new THREE.Vector3();
    this.timeKey = null; this.t = 0; this.cloudTimer = 0;
  }

  setTime(key) {
    const T = TIMES[key] || TIMES['mañana'];
    this.timeKey = key; this.T = T;
    const bearing = THREE.MathUtils.degToRad(T.bearing - GEO.axisBearingDeg);
    const el = THREE.MathUtils.degToRad(T.elev);
    this.sunDir.set(Math.sin(bearing) * Math.cos(el), Math.sin(el), -Math.cos(bearing) * Math.cos(el)).normalize();
    const u = this.skyMat.uniforms;
    u.uSun.value.copy(this.sunDir);
    u.uZenith.value.setRGB(...T.zenith).multiplyScalar(2.2);
    u.uHorizon.value.setRGB(...T.horizon).multiplyScalar(1.7);
    u.uSunCol.value.setRGB(...T.sun).multiplyScalar(1.6);
    u.uCover.value = T.coverage;
    const sunCol = new THREE.Color().setRGB(...T.sun);
    this.sun.color.copy(sunCol);
    this.sun.intensity = T.sunI;
    waterShared.uSunDir.value.copy(this.sunDir);
    waterShared.uSunColor.value.copy(sunCol);
    this.scene.fog.color.setRGB(...T.fog);
    const warm = THREE.MathUtils.smoothstep(T.elev, 2, 30);
    this.hemi.color.setRGB(0.70, 0.80, 1.0).multiplyScalar(0.5 + 0.5 * warm);
    this.hemi.intensity = 0.25 + 0.15 * warm;
    this.renderCube(true);
  }

  renderCube(withEnv) {
    this.cubeCam.update(this.renderer, this.skyScene);
    if (withEnv) {
      if (this.envRT) this.envRT.dispose();
      this.envRT = this.pmrem.fromCubemap(this.cubeRT.texture);
      this.scene.environment = this.envRT.texture;
    }
  }

  // Sigue al foco de la cámara para que la sombra tenga resolución donde se mira
  update(dt, focus, camHeight, shadowsOn) {
    this.t += dt;
    this.skyMat.uniforms.uTime.value = this.t;
    this.cloudTimer += dt;
    if (this.cloudTimer > 0.4) { this.cloudTimer = 0; this.renderCube(false); }
    const span = THREE.MathUtils.clamp(camHeight * 2.2, 110, 1400);
    const cam = this.sun.shadow.camera;
    if (cam.right !== span) { cam.left = -span; cam.right = span; cam.top = span; cam.bottom = -span; cam.updateProjectionMatrix(); }
    const texel = (2 * span) / (this.sun.shadow.mapSize.x || 2048);
    const fx = Math.round(focus.x / texel) * texel, fz = Math.round(focus.z / texel) * texel;
    this.sunTarget.position.set(fx, focus.y, fz);
    this.sun.position.set(fx + this.sunDir.x * 2500, focus.y + this.sunDir.y * 2500, fz + this.sunDir.z * 2500);
    cam.near = 100; cam.far = 5200;
    this.sun.castShadow = shadowsOn;
  }
}
