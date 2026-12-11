// Colisiones de escala humana: sólidos (cajas, rampas y cajas orientadas móviles) + terreno.
// El jugador es un cilindro vertical (radio, altura) con altura de escalón.
import { terrainAt, slabAt } from '../world/terrain.js';

const CELL = 16;
const key = (i, j) => i * 73856093 ^ j * 19349663;

export class CollisionWorld {
  constructor(opts = {}) { this.grid = new Map(); this.dynamic = []; this.count = 0; this.noTerrain = !!opts.noTerrain; }
  // v1.6: relieve bajo (x, z). Un mundo de colisiones «sin terreno» (escena de exploración) no tiene suelo natural.
  terrain(x, z) { if (this.noTerrain) return -1e9; const s = slabAt(x, z); return s !== null ? s : terrainAt(x, z); }

  _insert(s) {
    const i0 = Math.floor(s.x0 / CELL), i1 = Math.floor(s.x1 / CELL), j0 = Math.floor(s.z0 / CELL), j1 = Math.floor(s.z1 / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      const k = key(i, j); let c = this.grid.get(k); if (!c) this.grid.set(k, c = []); c.push(s);
    }
    this.count++;
    return s;
  }
  // caja alineada; walk=false: sólo bloquea (no se usa como suelo)
  addBox(x0, y0, z0, x1, y1, z1, tag = '', walk = true) {
    return this._insert({ type: 'box', x0: Math.min(x0, x1), x1: Math.max(x0, x1), z0: Math.min(z0, z1), z1: Math.max(z0, z1), y0, y1, tag, walk });
  }
  // prisma con techo variable topFn(z)
  addRamp(x0, x1, z0, z1, y0, topFn, tag = '', walk = true) {
    return this._insert({ type: 'ramp', x0, x1, z0, z1, y0, topFn, tag, walk });
  }
  // caja orientada (giro yaw alrededor del punto (px,pz)); límites locales lx0..lx1, lz0..lz1.
  // dynamic: true → se comprueba siempre (hojas de compuerta que giran); si no, se inserta en la rejilla.
  addOBB(o) {
    const s = { type: 'obb', walk: true, enabled: true, ...o };
    if (s.dynamic) { this.dynamic.push(s); return s; }
    const pts = [[s.lx0, s.lz0], [s.lx1, s.lz0], [s.lx1, s.lz1], [s.lx0, s.lz1]].map(([a, b]) => CollisionWorld.toWorldDir(s, a, b));
    s.x0 = s.px + Math.min(...pts.map(p => p[0])); s.x1 = s.px + Math.max(...pts.map(p => p[0]));
    s.z0 = s.pz + Math.min(...pts.map(p => p[1])); s.z1 = s.pz + Math.max(...pts.map(p => p[1]));
    return this._insert(s);
  }
  // segmento de muro/baranda entre dos puntos XZ con un grosor
  addSegment(ax, az, bx, bz, thick, y0, y1, tag = '', walk = false) {
    const dx = bx - ax, dz = bz - az, len = Math.hypot(dx, dz);
    const yaw = Math.atan2(-dz, dx);
    return this.addOBB({ px: ax, pz: az, yaw, lx0: 0, lx1: len, lz0: -thick / 2, lz1: thick / 2, y0, y1, tag, walk });
  }

  _near(x, z, r, out) {
    out.length = 0;
    const i0 = Math.floor((x - r) / CELL), i1 = Math.floor((x + r) / CELL), j0 = Math.floor((z - r) / CELL), j1 = Math.floor((z + r) / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      const c = this.grid.get(key(i, j)); if (c) for (const s of c) if (!out.includes(s)) out.push(s);
    }
    for (const s of this.dynamic) if (s.enabled) out.push(s);
    return out;
  }

  static top(s, x, z) { return s.type === 'ramp' ? s.topFn(z, x) : s.type === 'obb' && s.slope ? CollisionWorld.slopeTop(s, x, z) : s.y1; }

  // V4.3: caja orientada con techo inclinado a lo largo de su eje local x (rampita de la pasarela, que gira con la hoja)
  static slopeTop(s, x, z) {
    const [lx] = CollisionWorld.toLocal(s, x, z), k = s.slope;
    return k.y0 + (k.y1 - k.y0) * Math.min(1, Math.max(0, (lx - k.x0) / (k.x1 - k.x0)));
  }

  static toLocal(s, x, z) {
    const dx = x - s.px, dz = z - s.pz, c = Math.cos(s.yaw), sn = Math.sin(s.yaw);
    return [dx * c - dz * sn, dx * sn + dz * c];
  }
  static toWorldDir(s, lx, lz) {
    const c = Math.cos(s.yaw), sn = Math.sin(s.yaw);
    return [lx * c + lz * sn, -lx * sn + lz * c];
  }

  static contains(s, x, z, pad = 0) {
    if (s.type === 'obb') {
      const [lx, lz] = CollisionWorld.toLocal(s, x, z);
      return lx >= s.lx0 - pad && lx <= s.lx1 + pad && lz >= s.lz0 - pad && lz <= s.lz1 + pad;
    }
    return x >= s.x0 - pad && x <= s.x1 + pad && z >= s.z0 - pad && z <= s.z1 + pad;
  }

  // Suelo más alto bajo (x,z) que no supere yFoot + step. Devuelve { y, solid }
  ground(x, z, yFoot, step = 0.45, radius = 0.0) {
    let best = -Infinity, solid = null;
    const terr = this.terrain(x, z);
    if (terr <= yFoot + step) best = terr;
    const list = this._near(x, z, 1, this._tmp || (this._tmp = []));
    for (const s of list) {
      if (!s.walk || s.enabled === false) continue;
      if (!CollisionWorld.contains(s, x, z, radius * 0.5)) continue;
      const top = CollisionWorld.top(s, x, z);
      if (top <= yFoot + step && top > best) { best = top; solid = s; }
    }
    return { y: best, solid };
  }

  // v1.5 · Techo: la cara inferior más baja de los sólidos sobre (x,z) que empiezan por encima de yHead (galerías PE-3/PC-4,
  // pasaje de la caseta). Sólo se usa para frenar el salto: nunca empuja al jugador hacia abajo de donde estaba.
  ceiling(x, z, yHead, pad = 0.16) {
    let best = Infinity;
    const list = this._near(x, z, 1, this._tmp3 || (this._tmp3 = []));
    for (const s of list) {
      if (s.enabled === false || s.y0 < yHead || s.y0 >= best) continue;
      if (CollisionWorld.contains(s, x, z, pad)) best = s.y0;
    }
    return best;
  }

  // Empuja un cilindro fuera de los sólidos que lo intersectan por encima del escalón
  resolve(pos, radius, height, step = 0.45) {
    const list = this._near(pos.x, pos.z, radius + 1, this._tmp2 || (this._tmp2 = []));
    let hit = false;
    for (let iter = 0; iter < 3; iter++) {
      for (const s of list) {
        if (s.enabled === false) continue;
        const top = CollisionWorld.top(s, pos.x, pos.z);
        if (top <= pos.y + step || s.y0 >= pos.y + height) continue;
        let lx, lz, x0, x1, z0, z1;
        if (s.type === 'obb') { [lx, lz] = CollisionWorld.toLocal(s, pos.x, pos.z); x0 = s.lx0; x1 = s.lx1; z0 = s.lz0; z1 = s.lz1; }
        else { lx = pos.x; lz = pos.z; x0 = s.x0; x1 = s.x1; z0 = s.z0; z1 = s.z1; }
        const cx = Math.max(x0, Math.min(lx, x1)), cz = Math.max(z0, Math.min(lz, z1));
        let dx = lx - cx, dz = lz - cz, d = Math.hypot(dx, dz);
        if (d >= radius) continue;
        let px, pz;
        if (d < 1e-6) { // centro dentro: salir por el lado más cercano
          const m = [lx - x0, x1 - lx, lz - z0, z1 - lz], k = m.indexOf(Math.min(...m));
          const dir = [[-1, 0], [1, 0], [0, -1], [0, 1]][k];
          px = dir[0] * (m[k] + radius); pz = dir[1] * (m[k] + radius);
        } else { px = dx / d * (radius - d); pz = dz / d * (radius - d); }
        if (s.type === 'obb') [px, pz] = CollisionWorld.toWorldDir(s, px, pz);
        pos.x += px; pos.z += pz; hit = true;
      }
    }
    return hit;
  }

  // ¿El segmento a→b atraviesa algún sólido? (cámara en tercera persona). Devuelve fracción libre 0..1
  segmentFree(a, b, pad = 0.3) {
    const n = Math.ceil(a.distanceTo(b) / 0.4);
    const list = [];
    for (let i = 1; i <= n; i++) {
      const t = i / n;
      const x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t, z = a.z + (b.z - a.z) * t;
      if (y < this.terrain(x, z) + pad) return Math.max(0, (i - 1) / n);
      this._near(x, z, pad, list);
      for (const s of list) {
        if (s.enabled === false || s.noCamera) continue;
        if (!CollisionWorld.contains(s, x, z, pad)) continue;
        if (y > s.y0 - pad && y < CollisionWorld.top(s, x, z) + pad) return Math.max(0, (i - 1) / n);
      }
    }
    return 1;
  }
}
