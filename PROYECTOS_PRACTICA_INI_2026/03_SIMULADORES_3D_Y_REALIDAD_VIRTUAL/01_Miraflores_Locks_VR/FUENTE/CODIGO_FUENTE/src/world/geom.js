// Utilidades de geometría: lotes de mallas estáticas (pocas llamadas de dibujo) con UV en metros del mundo.
import * as THREE from 'three';

const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _m3 = new THREE.Matrix3();

export class MeshBatch {
  constructor() { this.pos = []; this.nor = []; this.uv = []; this.col = null; }
  get count() { return this.pos.length / 3; }

  // cuadrilátero p0..p3 (antihorario visto desde la normal), con UV explícitas
  quad(p0, p1, p2, p3, n, uv0, uv1, uv2, uv3) {
    const P = this.pos, N = this.nor, U = this.uv;
    for (const [p, uv] of [[p0, uv0], [p1, uv1], [p2, uv2], [p0, uv0], [p2, uv2], [p3, uv3]]) {
      P.push(p[0], p[1], p[2]); N.push(n[0], n[1], n[2]); U.push(uv[0], uv[1]);
    }
  }
  tri(p0, p1, p2, n, uv0, uv1, uv2) {
    for (const [p, uv] of [[p0, uv0], [p1, uv1], [p2, uv2]]) { this.pos.push(p[0], p[1], p[2]); this.nor.push(n[0], n[1], n[2]); this.uv.push(uv[0], uv[1]); }
  }

  // Caja alineada a los ejes con UV del mundo (m). faces: 'all' o lista ['px','nx','py','ny','pz','nz']
  box(x0, y0, z0, x1, y1, z1, faces = null) {
    const f = faces ? new Set(faces) : null, has = k => !f || f.has(k);
    if (has('px')) this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], [-z1, y0], [-z0, y0], [-z0, y1], [-z1, y1]);
    if (has('nx')) this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], [z0, y0], [z1, y0], [z1, y1], [z0, y1]);
    if (has('pz')) this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], [x0, y0], [x1, y0], [x1, y1], [x0, y1]);
    if (has('nz')) this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], [-x1, y0], [-x0, y0], [-x0, y1], [-x1, y1]);
    if (has('py')) this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [x0, -z1], [x1, -z1], [x1, -z0], [x0, -z0]);
    if (has('ny')) this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], [x0, z0], [x1, z0], [x1, z1], [x0, z1]);
  }

  // Añade una BufferGeometry transformada (para piezas de detalle)
  geometry(geom, matrix) {
    const g = geom.index ? geom.toNonIndexed() : geom;
    const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    _m3.getNormalMatrix(matrix);
    for (let i = 0; i < p.count; i++) {
      _v.fromBufferAttribute(p, i).applyMatrix4(matrix); this.pos.push(_v.x, _v.y, _v.z);
      if (n) { _n.fromBufferAttribute(n, i).applyMatrix3(_m3).normalize(); this.nor.push(_n.x, _n.y, _n.z); } else this.nor.push(0, 1, 0);
      if (u) this.uv.push(u.getX(i), u.getY(i)); else this.uv.push(0, 0);
    }
    if (g !== geom) g.dispose();
  }

  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
}

// Conjunto de lotes por material
export class Batches {
  constructor() { this.map = new Map(); }
  get(key) { if (!this.map.has(key)) this.map.set(key, new MeshBatch()); return this.map.get(key); }
  toMeshes(materials, { castShadow = true, receiveShadow = true } = {}) {
    const out = [];
    for (const [key, b] of this.map) {
      if (!b.count) continue;
      const mat = materials[key];
      if (!mat) { console.warn('Material no definido:', key); continue; }
      const m = new THREE.Mesh(b.build(), mat);
      m.castShadow = castShadow; m.receiveShadow = receiveShadow; m.name = 'lote:' + key;
      m.matrixAutoUpdate = false; m.updateMatrix();
      out.push(m);
    }
    return out;
  }
}

// Prisma con techo variable a lo largo de Z: base rectangular [x0,x1] x [z0,z1], techo topFn(z), base y0.
export function profilePrism(sideBatch, topBatch, x0, x1, z0, z1, topFn, y0, step = 2, faces = { px: true, nx: true, pz: true, nz: true }) {
  const n = Math.max(1, Math.ceil((z1 - z0) / step));
  for (let i = 0; i < n; i++) {
    const za = z0 + (z1 - z0) * i / n, zb = z0 + (z1 - z0) * (i + 1) / n;
    const ta = topFn(za), tb = topFn(zb);
    // techo con normal inclinada
    const dz = zb - za, dy = tb - ta, len = Math.hypot(dz, dy);
    const ny = dz / len, nz = -dy / len;
    topBatch.quad([x0, ta, za], [x0, tb, zb], [x1, tb, zb], [x1, ta, za], [0, ny, nz], [x0, -za], [x0, -zb], [x1, -zb], [x1, -za]);
    if (faces.px) sideBatch.quad([x1, y0, zb], [x1, y0, za], [x1, ta, za], [x1, tb, zb], [1, 0, 0], [-zb, y0], [-za, y0], [-za, ta], [-zb, tb]);
    if (faces.nx) sideBatch.quad([x0, y0, za], [x0, y0, zb], [x0, tb, zb], [x0, ta, za], [-1, 0, 0], [za, y0], [zb, y0], [zb, tb], [za, ta]);
  }
  if (faces.nz) { const t = topFn(z0); sideBatch.quad([x1, y0, z0], [x0, y0, z0], [x0, t, z0], [x1, t, z0], [0, 0, -1], [-x1, y0], [-x0, y0], [-x0, t], [-x1, t]); }
  if (faces.pz) { const t = topFn(z1); sideBatch.quad([x0, y0, z1], [x1, y0, z1], [x1, t, z1], [x0, t, z1], [0, 0, 1], [x0, y0], [x1, y0], [x1, t], [x0, t]); }
}

// Prisma vertical sobre un polígono convexo/simple en XZ con techo plano (muros curvos, aletas).
export function polyPrism(sideBatch, topBatch, pts, y0, y1) {
  pts = orientCCW(pts);
  // paredes (polígono con área positiva en (x,z): normal exterior = (dz, -dx))
  let run = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
    if (len < 1e-4) continue;
    const nx = dz / len, nz = -dx / len;
    sideBatch.quad([b[0], y0, b[1]], [a[0], y0, a[1]], [a[0], y1, a[1]], [b[0], y1, b[1]], [nx, 0, nz], [run + len, y0], [run, y0], [run, y1], [run + len, y1]);
    run += len;
  }
  // techo triangulado
  const shapePts = pts.map(p => new THREE.Vector2(p[0], p[1]));
  const tris = THREE.ShapeUtils.triangulateShape(shapePts, []);
  for (const t of tris) {
    const p0 = pts[t[0]], p1 = pts[t[1]], p2 = pts[t[2]];
    // orientar hacia arriba
    const cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0]);
    const A = cross < 0 ? [p0, p1, p2] : [p0, p2, p1];
    topBatch.tri([A[0][0], y1, A[0][1]], [A[1][0], y1, A[1][1]], [A[2][0], y1, A[2][1]], [0, 1, 0], [A[0][0], -A[0][1]], [A[1][0], -A[1][1]], [A[2][0], -A[2][1]]);
  }
}

// Devuelve el polígono XZ con área con signo positiva (Σ x_i z_{i+1} - x_{i+1} z_i > 0)
export function orientCCW(pts) {
  let a = 0;
  for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; }
  return a < 0 ? pts.slice().reverse() : pts;
}

// Cinta sobre el terreno (caminos, carreteras): puntos [x,z], ancho, función de altura
export function ribbon(batch, pts, width, heightFn, lift = 0.06, step = 4) {
  // re-muestreo uniforme
  const samples = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const n = Math.max(1, Math.ceil(len / step));
    for (let k = 0; k < n; k++) samples.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  }
  samples.push(pts[pts.length - 1]);
  let dist = 0;
  for (let i = 0; i < samples.length - 1; i++) {
    const a = samples[i], b = samples[i + 1];
    const pa = samples[Math.max(0, i - 1)], nb = samples[Math.min(samples.length - 1, i + 2)];
    const ta = norm2([b[0] - pa[0], b[1] - pa[1]]), tb = norm2([nb[0] - a[0], nb[1] - a[1]]);
    const la = [-ta[1] * width / 2, ta[0] * width / 2], lb = [-tb[1] * width / 2, tb[0] * width / 2];
    const A0 = [a[0] - la[0], a[1] - la[1]], A1 = [a[0] + la[0], a[1] + la[1]];
    const B0 = [b[0] - lb[0], b[1] - lb[1]], B1 = [b[0] + lb[0], b[1] + lb[1]];
    const seg = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const y = p => heightFn(p[0], p[1]) + lift;
    batch.quad([A1[0], y(A1), A1[1]], [B1[0], y(B1), B1[1]], [B0[0], y(B0), B0[1]], [A0[0], y(A0), A0[1]], [0, 1, 0],
      [width, dist], [width, dist + seg], [0, dist + seg], [0, dist]);
    dist += seg;
  }
}
function norm2(v) { const l = Math.hypot(v[0], v[1]) || 1; return [v[0] / l, v[1] / l]; }

// V4.3 · Cinta de calzada que nunca queda bajo el terreno: muestreo denso a lo largo (step) y en varias franjas a lo ancho
// (strips); la altura de cada vértice es el máximo del relieve en su entorno (medio paso a lo largo y media franja a lo
// ancho), de modo que el plano entre vértices no corta el relieve (la V4.2 muestreaba cada 4 m sólo en los bordes y el
// terreno asomaba por la calzada: «tramos incompletos», captura 02). Devuelve las alturas de los bordes para los arcenes.
export function ribbonHQ(batch, pts, width, heightFn, lift = 0.1, step = 2, strips = 4) {
  const samples = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const n = Math.max(1, Math.ceil(len / step));
    for (let k = 0; k < n; k++) samples.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  }
  samples.push(pts[pts.length - 1]);
  const N = samples.length; if (N < 2) return;
  const S = strips, rows = [];
  for (let i = 0; i < N; i++) {
    const pa = samples[Math.max(0, i - 1)], pb = samples[Math.min(N - 1, i + 1)], t = norm2([pb[0] - pa[0], pb[1] - pa[1]]), nrm = [-t[1], t[0]];
    const hs = step * 0.5, hw = width / S * 0.5, row = [];
    for (let j = 0; j <= S; j++) {
      const o = -width / 2 + width * j / S, x = samples[i][0] + nrm[0] * o, z = samples[i][1] + nrm[1] * o;
      let y = heightFn(x, z);
      for (const [da, dc] of [[hs, 0], [-hs, 0], [0, hw], [0, -hw]]) y = Math.max(y, heightFn(x + t[0] * da + nrm[0] * dc, z + t[1] * da + nrm[1] * dc));
      row.push([x, y + lift, z]);
    }
    rows.push(row);
  }
  let dist = 0;
  for (let i = 0; i < N - 1; i++) {
    const seg = Math.hypot(samples[i + 1][0] - samples[i][0], samples[i + 1][1] - samples[i][1]);
    for (let j = 0; j < S; j++) {
      const A0 = rows[i][j], A1 = rows[i][j + 1], B0 = rows[i + 1][j], B1 = rows[i + 1][j + 1];
      const u0 = width * j / S, u1 = width * (j + 1) / S;
      batch.quad(A1, B1, B0, A0, [0, 1, 0], [u1, dist], [u1, dist + seg], [u0, dist + seg], [u0, dist]);
    }
    dist += seg;
  }
  return rows;
}
