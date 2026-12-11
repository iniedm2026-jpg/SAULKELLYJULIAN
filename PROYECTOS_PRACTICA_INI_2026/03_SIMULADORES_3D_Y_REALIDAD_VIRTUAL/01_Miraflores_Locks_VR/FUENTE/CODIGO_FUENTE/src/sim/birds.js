// V5.0 · Aves en vuelo (requisito «aves volando» con vuelo natural). Especies comunes en el área del Canal, genéricas:
//   · zopilotes (negros): planean en térmicas sobre las lomas, casi sin aletear;
//   · fragatas (negras, alas largas y angulosas): planean alto sobre el canal;
//   · pelícanos pardos: en fila, bajos sobre el agua, alternan aleteo y planeo;
//   · garzas (blancas): cruzan entre orillas con aleteo pausado.
// Mallas instanciadas (cuerpo y dos alas): 3 llamadas de dibujo para todas las aves. Cada ave tiene su propio desfase,
// radio, altura y ritmo; las bandadas derivan lentamente, así que el cielo nunca repite el mismo cuadro.
import * as THREE from 'three';
import { terrainAt } from '../world/terrain.js';
import { mulberry32 } from '../core/noise.js';

const SPECIES = {
  zopilote: { span: 1.5, body: 0.65, color: 0x1c1c1e, flap: 0.05, glide: 0.95, speed: 9, dihedral: 0.12 },
  fragata: { span: 2.2, body: 0.9, color: 0x141416, flap: 0.03, glide: 0.97, speed: 11, dihedral: 0.05, bend: 0.35 },
  pelicano: { span: 2.0, body: 1.1, color: 0x6e5a44, flap: 0.5, glide: 0.5, speed: 12, dihedral: 0.02 },
  garza: { span: 1.4, body: 0.85, color: 0xf2f2ee, flap: 0.8, glide: 0.2, speed: 9, dihedral: 0.0 },
};

export class Birds {
  constructor(scene) {
    const rnd = this.rnd = mulberry32(777);
    this.birds = [];
    const flock = (sp, n, cx, cz, alt, mode, extra = {}) => { const f = { sp, cx, cz, alt, mode, drift: rnd() * 6.28, ...extra }; for (let i = 0; i < n; i++) this.birds.push({ f, sp: SPECIES[sp], kind: sp, i, r: (mode === 'thermal' ? 35 + rnd() * 70 : 0), ph: rnd() * 6.28, w: (0.7 + rnd() * 0.6) * (rnd() < 0.5 ? 1 : -1), dh: rnd() * 40, flapT: rnd() * 10, pos: new THREE.Vector3(), yaw: 0, bank: 0, wing: 0 }); };
    // térmicas de zopilotes sobre las lomas que rodean Miraflores y Cocolí
    flock('zopilote', 6, 420, -620, 140, 'thermal'); flock('zopilote', 5, -520, 300, 120, 'thermal'); flock('zopilote', 4, 900, 600, 160, 'thermal'); flock('zopilote', 4, -1400, 1400, 130, 'thermal');
    // fragatas altas sobre el canal sur
    flock('fragata', 4, -300, 2600, 220, 'thermal', { big: true }); flock('fragata', 3, -1500, 5200, 200, 'thermal', { big: true });
    // pelícanos en fila sobre el agua (ruta de ida y vuelta por el canal) y garzas cruzando orillas
    flock('pelicano', 5, 0, 0, 9, 'line', { a: [-200, 1400], b: [-900, 3800] }); flock('pelicano', 4, 0, 0, 7, 'line', { a: [60, -1400], b: [-40, -2400] });
    flock('garza', 3, 0, 0, 14, 'line', { a: [-140, 900], b: [180, 1150] }); flock('garza', 2, 0, 0, 12, 'line', { a: [-650, 1700], b: [-1250, 1500] });
    // geometría: cuerpo afilado y alas (triángulos con la punta hacia afuera), escaladas por especie en la instancia
    const body = new THREE.ConeGeometry(0.09, 1, 6); body.rotateX(-Math.PI / 2);
    const wing = new THREE.BufferGeometry(); wing.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.18, 0, 0, 0.16, 1, 0, 0.05, 0, 0, 0.16, 0, 0, -0.18, 1, 0, 0.05], 3)); wing.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide });
    const N = this.birds.length;
    this.mBody = new THREE.InstancedMesh(body, mat, N); this.mL = new THREE.InstancedMesh(wing, mat, N); this.mR = new THREE.InstancedMesh(wing, mat, N);
    const c = new THREE.Color();
    this.birds.forEach((b, i) => { for (const m of [this.mBody, this.mL, this.mR]) m.setColorAt(i, c.setHex(b.sp.color)); });
    for (const m of [this.mBody, this.mL, this.mR]) { m.instanceColor.needsUpdate = true; m.frustumCulled = false; m.castShadow = false; m.name = 'aves'; scene.add(m); }
    this.t = 0; this._m = new THREE.Matrix4(); this._w = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); this._s = new THREE.Vector3(); this._p = new THREE.Vector3();
    this.update(0);
  }
  update(dt) {
    this.t += dt; const t = this.t, M = this._m, W = this._w, Q = this._q, E = this._e, S = this._s;
    this.birds.forEach((b, i) => {
      const f = b.f, sp = b.sp, prev = b.pos.clone();
      if (f.mode === 'thermal') {
        // la térmica deriva despacio; cada ave gira en su propio radio, sentido y altura
        const cx = f.cx + 120 * Math.sin(t * 0.004 + f.drift), cz = f.cz + 90 * Math.cos(t * 0.0033 + f.drift);
        const a = b.ph + t * sp.speed / Math.max(25, b.r) * b.w * 0.6;
        b.pos.set(cx + Math.cos(a) * b.r, Math.max(terrainAt(cx, cz) + 60, f.alt) + b.dh + 6 * Math.sin(t * 0.05 + b.ph), cz + Math.sin(a) * b.r);
      } else {
        // ida y vuelta entre dos puntos, en fila (cada ave a unos metros de la anterior), con ondulación suave
        const L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), per = L / sp.speed, u0 = ((t / per + f.drift) % 2 + 2) % 2, back = u0 > 1;
        const u = Math.min(1, Math.max(0, (back ? 2 - u0 : u0) - b.i * 6 / L * (back ? -1 : 1)));
        const x = f.a[0] + (f.b[0] - f.a[0]) * u, z = f.a[1] + (f.b[1] - f.a[1]) * u, ox = -(f.b[1] - f.a[1]) / L, oz = (f.b[0] - f.a[0]) / L, side = (b.i % 2 ? 1 : -1) * b.i * 1.6;
        b.pos.set(x + ox * side + 8 * Math.sin(t * 0.21 + b.ph), Math.max(terrainAt(x, z), 0) + f.alt + 1.5 * Math.sin(t * 0.6 + b.ph), z + oz * side);
      }
      if (dt > 0) {
        const dx = b.pos.x - prev.x, dz = b.pos.z - prev.z;
        if (Math.hypot(dx, dz) > 1e-3) { const yw = Math.atan2(-dx, -dz); let dy = yw - b.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); b.bank += (Math.max(-0.6, Math.min(0.6, -dy / Math.max(dt, 1e-3) * 0.25)) - b.bank) * Math.min(1, dt * 2); b.yaw += dy; }
        // ciclos de aleteo y planeo propios de cada especie
        b.flapT += dt; const cycle = 6 + (i % 5), inFlap = (b.flapT % cycle) / cycle < sp.flap;
        b.wing = inFlap ? Math.sin(t * (sp.kind === 'garza' ? 7 : 9) + b.ph) * 0.65 : b.wing * Math.max(0, 1 - dt * 3) + sp.dihedral * Math.min(1, dt * 3);
      }
      const sc = sp.span / 2;
      E.set(0, b.yaw, b.bank, 'YXZ'); Q.setFromEuler(E);
      M.compose(b.pos, Q, S.set(1, 1, sp.body)); this.mBody.setMatrixAt(i, M);
      const BM = this._b || (this._b = new THREE.Matrix4()), K = this._k || (this._k = new THREE.Matrix4()); BM.compose(b.pos, Q, S.set(1, 1, 1));
      for (const [m, s] of [[this.mL, -1], [this.mR, 1]]) { W.makeRotationZ(s * (b.wing + sp.dihedral)); K.makeScale(s * sc, 1, sp.bend ? 1.25 : 1.1); W.multiply(K); W.premultiply(BM); m.setMatrixAt(i, W); }
    });
    for (const m of [this.mBody, this.mL, this.mR]) m.instanceMatrix.needsUpdate = true;
  }
  // ave cercana al oyente (para los cantos ocasionales) o null
  near(p, maxD = 180) { let best = null, bd = maxD * maxD; for (const b of this.birds) { const d = (b.pos.x - p.x) ** 2 + (b.pos.y - p.y) ** 2 + (b.pos.z - p.z) ** 2; if (d < bd) { bd = d; best = b; } } return best; }
  stats() { const st = {}; for (const b of this.birds) st[b.kind] = (st[b.kind] || 0) + 1; return { total: this.birds.length, especies: st }; }
}
