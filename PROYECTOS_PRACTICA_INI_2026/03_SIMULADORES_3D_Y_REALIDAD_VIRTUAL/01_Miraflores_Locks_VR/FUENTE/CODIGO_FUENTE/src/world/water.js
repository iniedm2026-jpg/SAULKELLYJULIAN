// Agua: material propio (oleaje por mapas de normales en movimiento, fresnel con reflejo del cielo, brillo solar,
// turbulencia y espuma durante el llenado) y superficies por zonas. V3: lago, canal de acceso de Cocolí, cauce al Pacífico,
// cauce de salida del vertedero y lagunas se generan desde la máscara de agua real (site.js); las cámaras siguen la simulación.
import * as THREE from 'three';
import { DIM, Z, LANES } from '../core/config.js';
import { waterNormals } from './textures.js';
import { WATER_GRID, bodyCellsAt, BODY, waterAt, PAC_WATER_GRID, pacCellsAt } from './site.js';
import { SPILL } from './terrain.js';

export const waterShared = {
  uTime: { value: 0 },
  uNormal: { value: null },
  uEnv: { value: null },
  uEnvOn: { value: 1 },
  uSunDir: { value: new THREE.Vector3(0.3, 0.6, -0.2).normalize() },
  uSunColor: { value: new THREE.Color(1, 0.95, 0.85) },
  uStrength: { value: 0.22 },
};

const VERT = /* glsl */`
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
varying vec3 vW;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vW = wp.xyz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;

const FRAG = /* glsl */`
uniform float uTime, uAgit, uStrength, uEnvOn;
uniform sampler2D uNormal;
uniform samplerCube uEnv;
uniform vec3 uSunDir, uSunColor, uDeep, uShallow;
uniform vec4 uClip; uniform vec2 uClipL;   // V4: recorte del lago aguas abajo de la línea de compuertas del vertedero
varying vec3 vW;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
void main() {
  #include <logdepthbuf_fragment>
  if (uClipL.y > 0.5) {
    vec2 dq = vW.xz - uClip.xy; float ta = dot(dq, uClip.zw), dn = -dot(dq, vec2(uClip.w, -uClip.z));
    if (ta > -8.0 && ta < uClipL.x + 8.0 && dn > -6.9 && dn < 80.0) discard;
  }
  vec2 p = vW.xz; float t = uTime;
  vec3 a = texture2D(uNormal, p / 23.0 + vec2(0.011, 0.007) * t).xyz * 2.0 - 1.0;
  vec3 b = texture2D(uNormal, p / 8.7 + vec2(-0.017, 0.012) * t).xyz * 2.0 - 1.0;
  vec3 c = texture2D(uNormal, p / 71.0 + vec2(0.003, -0.005) * t).xyz * 2.0 - 1.0;
  float str = uStrength * (1.0 + uAgit * 2.5);
  vec2 g = (a.xy * 0.55 + b.xy * 0.35 + c.xy * 0.6) * str;
  if (uAgit > 0.01) { vec2 q = p * 0.22 + t * 0.35; g += (vec2(vn(q), vn(q + 17.3)) - 0.5) * uAgit * 0.8; }
  float dist = length(cameraPosition - vW);
  g *= 1.0 - clamp(dist / 3000.0, 0.0, 0.8);
  vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
  vec3 v = normalize(cameraPosition - vW);
  float cosT = max(dot(n, v), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - cosT, 5.0);
  vec3 r = reflect(-v, n); r.y = abs(r.y) + 0.02;
  vec3 env = textureCube(uEnv, r).rgb;
  vec3 sunR = reflect(-uSunDir, n);
  float sd = max(dot(sunR, v), 0.0);
  float spec = pow(sd, 900.0) * 9.0 + pow(sd, 80.0) * 0.18;
  float sunUp = clamp(uSunDir.y * 1.4, 0.05, 1.0);
  vec3 body = mix(uDeep, uShallow, 0.25 + 0.45 * (1.0 - cosT)) * (0.35 + 0.85 * sunUp);
  // dispersión hacia el sol a contraluz
  body += uShallow * 0.6 * pow(max(dot(-v, uSunDir), 0.0), 4.0) * sunUp;
  vec3 col = mix(body, env * 0.9, fres * uEnvOn) + spec * uSunColor * sunUp;
  float foam = smoothstep(0.55, 0.85, vn(p * 0.55 + t * 0.45) * vn(p * 1.9 - t * 0.27) * 1.7) * uAgit;
  col = mix(col, vec3(0.80, 0.84, 0.80) * (0.35 + 0.65 * sunUp), clamp(foam, 0.0, 1.0) * 0.55);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

export function waterMaterial({ deep = [0.040, 0.092, 0.072], shallow = [0.095, 0.180, 0.140] } = {}) {
  if (!waterShared.uNormal.value) waterShared.uNormal.value = waterNormals(512);
  const m = new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, {
      uAgit: { value: 0 }, uDeep: { value: new THREE.Color(...deep) }, uShallow: { value: new THREE.Color(...shallow) },
      uClip: { value: new THREE.Vector4() }, uClipL: { value: new THREE.Vector2() },
    }]),
    vertexShader: VERT, fragmentShader: FRAG, fog: true,
  });
  for (const k of Object.keys(waterShared)) m.uniforms[k] = waterShared[k];
  m.extensions = { derivatives: false };
  return m;
}

function polyMesh(points, material, y) {
  const v2 = points.map(p => new THREE.Vector2(p[0], p[1]));
  const tris = THREE.ShapeUtils.triangulateShape(v2, []);
  const pos = new Float32Array(points.length * 3);
  points.forEach((p, i) => { pos[i * 3] = p[0]; pos[i * 3 + 1] = 0; pos[i * 3 + 2] = p[1]; });
  const idx = [];
  for (const t of tris) {
    const [a, b, c] = t, A = points[a], Bp = points[b], C = points[c];
    const cr = (Bp[0] - A[0]) * (C[1] - A[1]) - (Bp[1] - A[1]) * (C[0] - A[0]);
    if (cr < 0) idx.push(a, b, c); else idx.push(a, c, b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeBoundingSphere();
  const m = new THREE.Mesh(g, material);
  m.position.y = y; m.receiveShadow = false; m.castShadow = false;
  return m;
}

// Línea en V del cierre a inglete de un par (oeste→este), vértice aguas arriba
function vLine(laneX, zP) {
  const hw = DIM.halfChamber + DIM.recessDepth + 0.5, pv = DIM.halfChamber + DIM.pivotInset;
  const k = DIM.apex / pv, ez = zP + (hw - pv) * k;
  return [[laneX - hw, ez], [laneX, zP - DIM.apex], [laneX + hw, ez]];
}

const LEVEL_LAKE = 16.5;
const _w = { id: 0, level: 0, inside: false, dist: 0 };

export class WaterSystem {
  constructor(ops) {
    this.ops = ops;
    this.group = new THREE.Group(); this.group.name = 'agua';
    const canal = waterMaterial();
    // colores (lineales) por cuerpo de agua según la imagen satelital del 2025-06-30 y las fotos: lago turbio pardo-oliva,
    // canal de acceso verde, cauce al Pacífico verde azulado, lagunas oscuras
    const lakeMat = waterMaterial({ deep: [0.050, 0.060, 0.034], shallow: [0.120, 0.125, 0.070] });
    const pacMat = waterMaterial({ deep: [0.028, 0.075, 0.058], shallow: [0.070, 0.150, 0.110] });
    const seaMat = waterMaterial({ deep: [0.020, 0.072, 0.075], shallow: [0.060, 0.150, 0.140] });
    {                                                                            // V4: el lago termina en las compuertas del vertedero
      const [ax, az] = SPILL.a, [bx, bz] = SPILL.b, L = Math.hypot(bx - ax, bz - az);
      lakeMat.uniforms.uClip.value.set(ax, az, (bx - ax) / L, (bz - az) / L); lakeMat.uniforms.uClipL.value.set(L, 1);
    }
    const pondMat = waterMaterial({ deep: [0.030, 0.045, 0.025], shallow: [0.070, 0.095, 0.050] });
    this.materials = [canal, lakeMat, pacMat, seaMat, pondMat];
    const [W, E] = LANES;
    const matFor = id => id === 1 ? lakeMat : id === 2 ? pacMat : id === 3 ? seaMat : pondMat;
    // superficies desde la máscara (celdas de 10 m, tiras por fila)
    const G = WATER_GRID, C2 = 2, nx = Math.floor(G.nx / C2), nz = Math.floor(G.nz / C2), cs = G.step * C2;
    const quads = {};
    for (let j = 0; j < nz; j++) {
      let runId = 0, runStart = 0;
      const flush = (i) => { if (runId) (quads[runId] ||= []).push([G.x0 + runStart * cs, G.z0 + j * cs, G.x0 + i * cs, G.z0 + (j + 1) * cs]); };
      for (let i = 0; i <= nx; i++) {
        let id = 0;
        if (i < nx) for (let a = 0; a < C2 && !id; a++) for (let b = 0; b < C2 && !id; b++) id = bodyCellsAt(i * C2 + a, j * C2 + b);
        if (id !== runId) { flush(i); runId = id; runStart = i; }
      }
    }
    // continuación lejana fuera del área de datos (lago y canal de acceso al norte, cauce al sur)
    const zTop = G.z0, zBot = G.z0 + G.nz * G.step;
    (quads[1] ||= []).push([-300, zTop - 9000, 420, zTop]);
    (quads[2] ||= []).push([-1040, zTop - 9000, -520, zTop]);
    // V5.0 · Sector Pacífico: canal hasta Balboa, el Puente de las Américas y la bahía, desde su máscara (bloques de 20 m);
    // sustituye al cauce recto de la V4.2 que terminaba sobre el bosque. Más allá de la región, mar abierto al sur.
    { const P = PAC_WATER_GRID, nx2 = Math.floor(P.nx / C2), nz2 = Math.floor(P.nz / C2), cs2 = P.step * C2;
      for (let j = 0; j < nz2; j++) {
        let runId = 0, runStart = 0;
        const flush = (i) => { if (runId) (quads[runId] ||= []).push([P.x0 + runStart * cs2, P.z0 + j * cs2, P.x0 + i * cs2, P.z0 + (j + 1) * cs2]); };
        for (let i = 0; i <= nx2; i++) {
          let id = 0;
          if (i < nx2) for (let a = 0; a < C2 && !id; a++) for (let b = 0; b < C2 && !id; b++) id = pacCellsAt(i * C2 + a, j * C2 + b);
          if (id !== runId) { flush(i); runId = id; runStart = i; }
        }
      }
      (quads[3] ||= []).push([-40000, P.z0 + P.nz * P.step, 40000, P.z0 + P.nz * P.step + 40000]); }
    this.bodies = [];
    for (const [id, list] of Object.entries(quads)) {
      const pos = new Float32Array(list.length * 12), idx = new Uint32Array(list.length * 6);
      list.forEach(([x0, z0, x1, z1], k) => {
        pos.set([x0, 0, z0, x1, 0, z0, x1, 0, z1, x0, 0, z1], k * 12);
        idx.set([k * 4, k * 4 + 2, k * 4 + 1, k * 4, k * 4 + 3, k * 4 + 2], k * 6);
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, matFor(+id));
      m.position.y = BODY[id].nivel; m.name = 'agua:' + BODY[id].nombre + ':' + id;
      this.group.add(m); this.bodies.push(m);
    }
    // aproximaciones entre las aletas (al norte de las compuertas superiores y al sur de las inferiores)
    const zE = vLine(W.x, Z.U2)[0][1];
    const lake = [[-62, Z.wingNorthEnd - 30], [62, Z.wingNorthEnd - 30], [62, zE], ...vLine(E.x, Z.U2).reverse(), ...vLine(W.x, Z.U2).reverse(), [-62, zE]];
    this.lake = polyMesh(lake, lakeMat, LEVEL_LAKE); this.lake.name = 'agua:lago';
    const zS = vLine(W.x, Z.L2)[0][1];
    const sea = [[-80, zS], ...vLine(W.x, Z.L2), ...vLine(E.x, Z.L2), [80, zS], [80, Z.basinEnd + 30], [-80, Z.basinEnd + 30]];
    this.sea = polyMesh(sea, seaMat, 0); this.sea.name = 'agua:mar';
    this.group.add(this.lake, this.sea);
    // cámaras
    this.zones = [];
    for (const lane of LANES) {
      for (const [zone, zA, zB] of [['U', Z.U2, Z.M2], ['L', Z.M2, Z.L2]]) {
        const pts = [...vLine(lane.x, zA), ...vLine(lane.x, zB).reverse()];
        const mat = canal.clone();
        for (const k of Object.keys(waterShared)) mat.uniforms[k] = waterShared[k];
        mat.uniforms.uDeep = canal.uniforms.uDeep; mat.uniforms.uShallow = canal.uniforms.uShallow;
        const m = polyMesh(pts, mat, ops.level(lane.id, zone));
        m.name = `agua:${lane.id}:${zone}`;
        this.group.add(m);
        this.zones.push({ lane: lane.id, zone, mesh: m, mat });
        this.materials.push(mat);
      }
    }
  }
  update(dt, t) {
    waterShared.uTime.value = t;
    for (const z of this.zones) {
      z.mesh.position.y = this.ops.level(z.lane, z.zone);
      z.mat.uniforms.uAgit.value = this.ops.lanes[z.lane].agitation[z.zone];
    }
  }
  // Nivel del agua bajo un punto (para flotación y caídas)
  levelAt(x, z) {
    if (this.extra) { const l = this.extra(x, z); if (l !== null) return l; }   // V5.0: cavidades de Cocolí (cámaras, nichos, tinas)
    for (const lane of LANES) {
      if (Math.abs(x - lane.x) <= DIM.halfChamber + DIM.recessDepth && z > Z.sideNorth && z < Z.sideSouth) {
        if (z < Z.U2 - DIM.apex) return 16.5;
        if (z < Z.M2) return this.ops.level(lane.id, 'U');
        if (z < Z.L2) return this.ops.level(lane.id, 'L');
        return 0;
      }
    }
    const w = waterAt(x, z, _w);
    return w.id && w.inside ? w.level : (z < Z.U2 ? 16.5 : 0);
  }
}
