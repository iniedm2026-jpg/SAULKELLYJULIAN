// V4.3 · Personajes no jugadores (NPC): visitantes y personal genérico, dibujados con mallas instanciadas (pocas
// llamadas de dibujo) y animados por partes (piernas, brazos, torso, cabeza, casco).
// - Visitantes: explanada del Centro de Visitantes junto a las esclusas, terrazas del edificio, mirador de anillos y
//   balcón de la caseta. Pasean, se detienen a mirar el buque más cercano, toman fotos, señalan y conversan en grupos;
//   cada uno con su propio ritmo y desfase (nunca todos el mismo gesto a la vez).
// - Personal (casco azul y chaleco salvavidas naranja, como en las fotos «PASANDO POR LAS COMPUERTAS» y «LOCOMOTORA
//   MIRAFLORES»): caminan por pasillos de los muros alejados de las vías de las locomotoras y de los bordes, y se detienen
//   a observar; en Cocolí, por la plataforma oeste. Actividades de ambientación, sin procedimientos operativos.
// Navegación: cada NPC sólo elige destinos dentro de su zona (rectángulos validados al iniciar contra el suelo y los
// sólidos); se separan entre sí y esperan si el jugador o otro NPC les bloquea el paso. El jugador choca con ellos.
// Densidad adaptable: con FPS bajos se ocultan primero los NPC más lejanos (nunca los cercanos de golpe).
import * as THREE from 'three';
import { fromTN, CO } from '../world/cocoli.js';
import { mulberry32 } from '../core/noise.js';

const SHIRTS = [0xd9d4c8, 0x2f5d8a, 0xb23a3a, 0x3d6b45, 0xe0b23a, 0x6a4a8a, 0xf2f2f0, 0x1f1f22, 0x7aa0c4, 0xc96a2a, 0x8a8f94, 0x2a7f7a];
const PANTS = [0x2b3442, 0x3b3b3b, 0x6b5a45, 0x1f2a3a, 0xc8bfa8, 0x4a4f55];
const SKIN = [0x8d5a3b, 0xc68e64, 0xe0b48f, 0x6b4026, 0xa8714a, 0xf0c9a5];
// V5.0 · Ropa de trabajo según las referencias 11-14 del paquete (EPP genérico, sin funciones por color y con
// distintivos ficticios: una placa blanca lisa, sin texto, logotipos, parches ni credenciales reales):
//   cascos blancos, amarillos, anaranjados, rojos o azules; pantalón azul de trabajo; camisetas blancas, azules o
//   amarillas, o camisa celeste de botones con dos bolsillos; chaleco reflectante en parte del personal; botas.
const HELMETS = [0xf2f2f0, 0xf2c919, 0xf07c1e, 0xc8282a, 0x1f5fbf];
const WORK_SHIRTS = [{ c: 0xf2f2f0, sleeve: false }, { c: 0x2c64b0, sleeve: false }, { c: 0xf2d03c, sleeve: false }, { c: 0x9cc8ea, sleeve: true, pockets: true }, { c: 0x9cc8ea, sleeve: true, pockets: true }];
const VESTS = [0xf26a1b, 0xc8e02a];
const CAPS = [0x1f2a3a, 0xb23a3a, 0xf2f2f0, 0x2f5d8a, 0xd9c79a];

export class NPCSystem {
  constructor(scene, col, app) {
    this.col = col; this.app = app; this.npcs = []; this.time = 0; this.hidden = 0; this.fpsLow = 0;
    const rnd = this.rnd = mulberry32(4242);
    // ---- zonas (x0,x1,z0,z1, altura esperada aproximada) en coordenadas del mundo
    const zones = {
      plaza: { r: [59.6, 66.5, -56, 34], y: 19.6, kind: 'visitante', look: [-1, 0] },
      t1: { r: [69.4, 77.5, 3.2, 22.8], y: 24.1, kind: 'visitante', look: [-1, 0] },
      t2: { r: [69.4, 77.5, 3.2, 22.8], y: 28.6, kind: 'visitante', look: [-1, 0] },
      t3: { r: [69.4, 77.5, 3.2, 22.8], y: 33.1, kind: 'visitante', look: [-1, 0] },
      anillos: { r: [72.4, 79.6, -101.2, -80.5], y: 25.0, kind: 'visitante', look: [-1, 0] },
      balcon: { r: [5.65, 6.3, -8, 22], y: 28.45, kind: 'visitante', look: [1, 0] },
      muroC_N: { r: [-4.1, -3.3, -300, -51],   // v1.5: termina antes de los gabinetes junto a la caseta
      y: null, kind: 'personal', look: [-1, 0] },
      muroC_S: { r: [3.3, 4.1, 45, 300], y: null, kind: 'personal', look: [1, 0] },
      muroE: { r: [46.6, 47.4, -470, 390],   // v1.5: fuera de la caseta de PE-3
      y: null, kind: 'personal', look: [-1, 0] },
      muroO: { r: [-49.1, -48.3, -470, 390], y: null, kind: 'personal', look: [1, 0] },
      cocoli0: { tn: [-625, -275, -34, -31], y: CO.chambers[0].top, kind: 'personal', look: null },
      cocoli1: { tn: [-150, 205, -34, -31], y: CO.chambers[1].top, kind: 'personal', look: null },
    };
    this.zones = zones;
    // V5.0 · bancas en la explanada frente a las esclusas (visitantes sentados), con colisión
    this.benches = [];
    for (const z0 of [-46, -31, -16, 14, 27]) { const x = 65.6, g = this.col.ground(x, z0, 21, 2); if (g.y > -Infinity && Math.abs(g.y - 19.6) < 0.4) this.benches.push({ x, z: z0, y: g.y, yaw: Math.PI / 2, seats: [null, null] }); }
    this.buildBenches(scene);
    for (const z of Object.values(zones)) z.pts = this.samplePoints(z, 40);
    const counts = { plaza: 18, t1: 6, t2: 6, t3: 8, anillos: 9, balcon: 3, muroC_N: 2, muroC_S: 2, muroE: 3, muroO: 2, cocoli0: 2, cocoli1: 2 };
    for (const [id, n] of Object.entries(counts)) {
      const z = zones[id]; if (!z.pts.length) continue;
      for (let i = 0; i < n; i++) this.npcs.push(this.make(z, id));
    }
    // grupos que conversan: parejas y tríos de visitantes que pasean juntos
    const vis = this.npcs.filter(n => n.kind === 'visitante' && n.zoneId !== 'balcon');
    for (let i = 0; i + 2 < vis.length; i += 5) { vis[i + 1].leader = vis[i]; if (rnd() < 0.6) vis[i + 2].leader = vis[i]; }
    this.build(scene);
  }

  // puntos válidos de una zona: suelo a la altura esperada, sin sólidos que estorben
  samplePoints(z, n) {
    const pts = [], rnd = this.rnd;
    for (let k = 0; k < n * 6 && pts.length < n; k++) {
      let x, zz;
      if (z.tn) { const t = z.tn[0] + rnd() * (z.tn[1] - z.tn[0]), nn = z.tn[2] + rnd() * (z.tn[3] - z.tn[2]); [x, zz] = fromTN(t, nn); }
      else { x = z.r[0] + rnd() * (z.r[1] - z.r[0]); zz = z.r[2] + rnd() * (z.r[3] - z.r[2]); }
      const yRef = z.y ?? 40, g = this.col.ground(x, zz, yRef + 1.0, z.y === null ? 60 : 1.5);
      if (!(g.y > -Infinity) || (z.y !== null && Math.abs(g.y - z.y) > 0.35)) continue;
      const p = new THREE.Vector3(x, g.y, zz), q = p.clone(); this.col.resolve(q, 0.3, 1.7, 0.45);
      if (q.distanceTo(p) > 0.01) continue;
      if ((this.benches || []).some(bb => Math.abs(x - bb.x) < 1.2 && Math.abs(zz - bb.z) < 1.6)) continue;   // V5.0: lejos de las bancas
      pts.push(p);
    }
    return pts;
  }
  make(z, zoneId) {
    const rnd = this.rnd, p = z.pts[(rnd() * z.pts.length) | 0].clone();
    const worker = z.kind === 'personal';
    return {
      kind: z.kind, zoneId, zone: z, pos: p, yaw: rnd() * 6.28, target: null, state: 'idle', timer: 1 + rnd() * 6,
      speed: worker ? 1.25 + rnd() * 0.2 : 0.9 + rnd() * 0.45, phase: rnd() * 6.28, gesture: 0, wait: 0,
      ...(() => {
        const skin = SKIN[(rnd() * SKIN.length) | 0];
        if (!worker) { const cap = rnd() < 0.3; return { shirt: SHIRTS[(rnd() * SHIRTS.length) | 0], pants: PANTS[(rnd() * PANTS.length) | 0], skin, arm: skin, hat: cap, hatC: CAPS[(rnd() * CAPS.length) | 0], shoes: rnd() < 0.5 ? 0xeeeeea : 0x2a2a2e }; }
        const sh = WORK_SHIRTS[(rnd() * WORK_SHIRTS.length) | 0], vest = rnd() < 0.4 ? VESTS[(rnd() * VESTS.length) | 0] : null;
        return { shirt: vest || sh.c, shirtBase: sh.c, pants: 0x24406e, skin, arm: sh.sleeve ? sh.c : skin, hat: true, hatC: HELMETS[(rnd() * HELMETS.length) | 0], badge: true, pockets: !!sh.pockets && !vest, shoes: 0x4a3322 };
      })(),
      height: 0.92 + rnd() * 0.16, width: 0.94 + rnd() * 0.14, visible: true, far: false,
    };
  }
  build(scene) {
    const N = this.npcs.length, std = c => new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
    const box = (w, h, d, py) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(0, py, 0); return g; };
    const leg = box(0.14, 0.86, 0.16, -0.43), arm = box(0.1, 0.64, 0.11, -0.3), torso = box(0.42, 0.62, 0.24, 0.31);
    const head = new THREE.SphereGeometry(0.115, 10, 8); head.scale(1, 1.15, 1);
    const hat = new THREE.SphereGeometry(0.135, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2);
    const mk = (geo, n, name) => { const m = new THREE.InstancedMesh(geo, std(), n); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.name = name; scene.add(m); return m; };
    const badge = box(0.075, 0.1, 0.012, 0), pocket = box(0.11, 0.12, 0.012, 0), shoe = box(0.15, 0.1, 0.27, 0.05);
    this.m = { legs: mk(leg, 2 * N, 'NPC:piernas'), arms: mk(arm, 2 * N, 'NPC:brazos'), torso: mk(torso, N, 'NPC:torso'), head: mk(head, N, 'NPC:cabeza'), hat: mk(hat, N, 'NPC:casco'),
      badge: mk(badge, N, 'NPC:distintivo ficticio'), pocket: mk(pocket, 2 * N, 'NPC:bolsillos'), shoe: mk(shoe, 2 * N, 'NPC:calzado') };
    const c = new THREE.Color();
    this.npcs.forEach((n, i) => {
      this.m.torso.setColorAt(i, c.setHex(n.shirt)); this.m.head.setColorAt(i, c.setHex(n.skin)); this.m.hat.setColorAt(i, c.setHex(n.hatC || 0xffffff));
      this.m.badge.setColorAt(i, c.setHex(0xf4f4f2));
      for (const k of [0, 1]) { this.m.legs.setColorAt(2 * i + k, c.setHex(n.pants)); this.m.arms.setColorAt(2 * i + k, c.setHex(n.arm)); this.m.pocket.setColorAt(2 * i + k, c.setHex(n.shirtBase || n.shirt).multiplyScalar(0.86)); this.m.shoe.setColorAt(2 * i + k, c.setHex(n.shoes)); }
    });
    for (const m of Object.values(this.m)) m.instanceColor.needsUpdate = true;
    this._m = new THREE.Matrix4(); this._b = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); this._v = new THREE.Vector3(); this._s = new THREE.Vector3();
    this.update(0, new THREE.Vector3(), null);
  }
  buildBenches(scene) {
    const wood = new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.7 }), conc = new THREE.MeshStandardMaterial({ color: 0xb9b5ad, roughness: 0.9 });
    const gw = [], gc = [], add = (arr, w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); arr.push(g); };
    for (const b of this.benches) {
      for (const dz of [-0.8, 0.8]) add(gc, 0.5, 0.42, 0.12, b.x, b.y + 0.21, b.z + dz);
      for (const dx of [-0.16, 0, 0.16]) add(gw, 0.12, 0.05, 1.9, b.x - 0.05 + dx, b.y + 0.445, b.z);
      for (const yy of [0.62, 0.78]) add(gw, 0.04, 0.12, 1.9, b.x + 0.2, b.y + yy, b.z);
      this.col.addBox(b.x - 0.25, b.y, b.z - 0.95, b.x + 0.25, b.y + 0.47, b.z + 0.95, 'banca', false);
    }
    const merge = (arr, m) => { if (!arr.length) return; const pos = [], nor = []; for (const g of arr) { const ng = g.toNonIndexed(); pos.push(...ng.attributes.position.array); nor.push(...ng.attributes.normal.array); } const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); const me = new THREE.Mesh(geo, m); me.castShadow = me.receiveShadow = true; me.name = 'bancas de la explanada'; scene.add(me); };
    merge(gw, wood); merge(gc, conc);
  }
  // buque más cercano visible (para que los visitantes lo miren o lo fotografíen)
  nearestShip(p) {
    let best = null, bd = 600;
    const list = this._ships || [];
    for (const m of list) { if (!m.mesh.visible) continue; const d = Math.hypot(m.mesh.position.x - p.x, m.mesh.position.z - p.z); if (d < bd) { bd = d; best = m.mesh.position; } }
    return best;
  }
  pickState(n) {
    const r = this.rnd();
    // V5.0: sentarse en una banca libre de la explanada (o levantarse)
    if (n.seat) { n.seat.b.seats[n.seat.k] = null; n.seat = null; n.pos.y = n.zone.y; }
    if (n.zoneId === 'plaza' && !n.leader && r < 0.28) { for (const b of this.benches) { const k = b.seats.indexOf(null); if (k >= 0 && this.rnd() < 0.6) { b.seats[k] = n; n.seat = { b, k }; n.state = 'sitwalk'; n.target = new THREE.Vector3(b.x - 0.9, b.y, b.z + (k ? 0.45 : -0.45)); n.timer = 60; return; } } }
    if (n.leader && n.leader.state === 'walk') { n.state = 'follow'; n.timer = 2; return; }
    if (n.kind === 'personal') {
      if (r < 0.55) { n.state = 'walk'; n.target = n.zone.pts[(this.rnd() * n.zone.pts.length) | 0]; n.timer = 60; }
      else { n.state = r < 0.8 ? 'look' : 'inspect'; n.timer = 6 + this.rnd() * 14; }
      return;
    }
    const ship = this.nearestShip(n.pos), shipNear = ship && Math.hypot(ship.x - n.pos.x, ship.z - n.pos.z) < 350;
    if (r < 0.34) { n.state = 'walk'; n.target = n.zone.pts[(this.rnd() * n.zone.pts.length) | 0]; n.timer = 45; }
    else if (r < 0.62 || n.zoneId === 'balcon') { n.state = 'look'; n.timer = 6 + this.rnd() * 18; }
    else if (r < 0.80 || shipNear) { n.state = 'photo'; n.timer = 3 + this.rnd() * 5; }
    else if (r < 0.9) { n.state = 'point'; n.timer = 2.5 + this.rnd() * 3; }
    else { n.state = 'talk'; n.timer = 10 + this.rnd() * 20; }
  }
  update(dt, cam, player) {
    this.time += dt;
    this._ships = [...(this.app.director?.ships() || []).map(s => s.m), ...(this.app.cocoliSim?.ships() || [])];   // una vez por cuadro
    const fps = this.app?.fpsNow || 60;
    // densidad adaptable: con < 32 FPS sostenidos se ocultan los NPC más lejanos (hasta la mitad)
    this.fpsLow = fps < 32 ? this.fpsLow + dt : Math.max(0, this.fpsLow - dt * 0.5);
    if (this.fpsLow > 3 && this.hidden < this.npcs.length / 2) { this.hidden++; this.fpsLow = 1.5; }
    if (this.fpsLow === 0 && this.hidden > 0 && fps > 50) this.hidden--;
    const byDist = this.npcs.map(n => [n, (n.pos.x - cam.x) ** 2 + (n.pos.z - cam.z) ** 2]).sort((a, b) => b[1] - a[1]);
    byDist.forEach(([n, d2], i) => { n.visible = d2 < 1800 * 1800 && !(i < this.hidden && d2 > 60 * 60); n.far = d2 > 350 * 350; });
    const obstacles = [];
    for (const n of this.npcs) {
      if (!n.visible) continue;
      if (n.far && ((this.time * 4 + n.phase) % 1) > 0.25 && dt > 0) continue;        // NPC lejanos: actualización espaciada
      const ndt = n.far ? Math.max(dt, 0.25) : dt;
      n.timer -= ndt;
      if (n.timer <= 0 && n.state !== 'walk') this.pickState(n);
      let moving = false;
      if (n.state === 'sit') { const b = n.seat.b; n.pos.set(b.x - 0.12, b.y, b.z + (n.seat.k ? 0.45 : -0.45)); let dy = b.yaw - n.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); n.yaw += dy * Math.min(1, ndt * 4); n.moving = false; continue; }
      if (n.state === 'sitwalk' && n.target && Math.hypot(n.target.x - n.pos.x, n.target.z - n.pos.z) < 0.4) { n.state = 'sit'; n.timer = 40 + this.rnd() * 120; continue; }
      if (n.state === 'walk' || n.state === 'follow' || n.state === 'sitwalk') {
        const tgt = n.state === 'follow' ? (n.leader.state === 'walk' || n.leader.state === 'follow' ? this._v.copy(n.leader.pos).add(new THREE.Vector3(Math.cos(n.phase) * 1.1, 0, Math.sin(n.phase) * 1.1)) : null) : n.target;
        if (!tgt) { n.state = 'talk'; n.timer = 8 + this.rnd() * 12; }
        else {
          const dx = tgt.x - n.pos.x, dz = tgt.z - n.pos.z, d = Math.hypot(dx, dz);
          if (d < 0.35) { if (n.state === 'walk') { n.timer = 0; n.state = 'idle'; } }
          else if (n.state === 'sitwalk' && n.timer <= 0) { n.seat.b.seats[n.seat.k] = null; n.seat = null; n.state = 'idle'; n.timer = 0.5; }
          else {
            // espera si el jugador u otro NPC están justo delante
            let blocked = false; const fx = dx / d, fz = dz / d;
            if (player) { const px = player.pos.x - n.pos.x, pz = player.pos.z - n.pos.z; if (Math.abs(player.pos.y - n.pos.y) < 1.5 && Math.hypot(px, pz) < 1.0 && px * fx + pz * fz > 0) blocked = true; }
            if (!blocked) for (const o of this.npcs) if (o !== n && o.visible && Math.abs(o.pos.y - n.pos.y) < 1 && Math.hypot(o.pos.x - n.pos.x, o.pos.z - n.pos.z) < 0.7 && (o.pos.x - n.pos.x) * fx + (o.pos.z - n.pos.z) * fz > 0.2 && o !== n.leader) { blocked = true; if (o.state !== 'walk' && (n.wait += ndt) > 2) { n.state = 'idle'; n.timer = 0.3; n.wait = 0; } break; }   // V4.3: espera; si dura > 2 s, elige otro destino (nunca lo atraviesa)
            if (!blocked) {
              n.wait = 0;
              const st = Math.min(d, n.speed * ndt);
              const nx = n.pos.x + fx * st, nz = n.pos.z + fz * st, g = this.col.ground(nx, nz, n.pos.y + 0.5, 0.6);
              if (n.state !== 'sitwalk' && this.benches.some(bb => Math.abs(nx - bb.x) < 0.6 && Math.abs(nz - bb.z) < 1.25)) { n.state = 'idle'; n.timer = 0.2; continue; }   // V5.0: no cruzar bancas
              if (g.y > -Infinity && Math.abs(g.y - n.pos.y) < 0.6) { n.pos.set(nx, g.y, nz); moving = true; }
              else { n.state = 'idle'; n.timer = 1; }
              const want = Math.atan2(-fx, -fz); let dy = want - n.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); n.yaw += dy * Math.min(1, ndt * 6);
            }
          }
          if (n.timer <= 0 && n.state === 'walk') { n.state = 'idle'; n.timer = 0.5; }
        }
      } else {
        // mirar: hacia el buque más cercano o hacia las esclusas
        let lx = n.zone.look ? n.zone.look[0] : 0, lz = n.zone.look ? n.zone.look[1] : 1;
        if (n.kind === 'visitante') { const s = this.nearestShip(n.pos); if (s) { lx = s.x - n.pos.x; lz = s.z - n.pos.z; } }
        if (n.state === 'talk' && n.leader) { lx = n.leader.pos.x - n.pos.x; lz = n.leader.pos.z - n.pos.z; }
        const want = Math.atan2(-lx, -lz); let dy = want - n.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); n.yaw += dy * Math.min(1, ndt * 2);
      }
      n.moving = moving;
      if (moving) n.phase += ndt * n.speed * 5.2;
      if (player && Math.hypot(n.pos.x - player.pos.x, n.pos.z - player.pos.z) < 12) obstacles.push({ x: n.pos.x, z: n.pos.z, y: n.pos.y, r: 0.3 });
    }
    // V5.0: separación mínima entre NPC (nunca dos en el mismo sitio, ni siquiera quietos), dentro de su zona
    const vis = this.npcs.filter(n => n.visible && n.state !== 'sit');
    for (let i = 0; i < vis.length; i++) for (let j = i + 1; j < vis.length; j++) {
      const p = vis[i], q = vis[j]; if (p.leader === q || q.leader === p ? false : Math.abs(p.pos.y - q.pos.y) > 1) continue;
      let dx = q.pos.x - p.pos.x, dz = q.pos.z - p.pos.z, d = Math.hypot(dx, dz); const m = 0.62;
      if (d >= m) continue; if (d < 1e-3) { dx = Math.cos(i * 2.39); dz = Math.sin(i * 2.39); d = 1; }
      const k = (m - d) / 2 / d;
      for (const [n, sg] of [[p, -1], [q, 1]]) {
        let nx = n.pos.x + sg * dx * k, nz = n.pos.z + sg * dz * k;
        if (n.zone.r) { const r = n.zone.r; nx = Math.min(r[1], Math.max(r[0], nx)); nz = Math.min(r[3], Math.max(r[2], nz)); }
        const g = this.col.ground(nx, nz, n.pos.y + 0.5, 0.6); if (g.y > -Infinity && Math.abs(g.y - n.pos.y) < 0.6) n.pos.set(nx, g.y, nz);
      }
    }
    if (player) player.obstacles = obstacles;
    this.draw();
  }
  draw() {
    const M = this._m, B = this._b, Q = this._q, E = this._e, V = this._v, S = this._s, m = this.m;
    const put = (mesh, idx, ox, oy, oz, rx, ry, rz, sc = 1) => { E.set(rx, ry, rz); Q.setFromEuler(E); M.compose(V.set(ox, oy, oz), Q, S.set(sc, sc, sc)); M.premultiply(B); mesh.setMatrixAt(idx, M); };
    this.npcs.forEach((n, i) => {
      if (!n.visible) { M.makeScale(0, 0, 0); for (const k of [0, 1]) { m.legs.setMatrixAt(2 * i + k, M); m.arms.setMatrixAt(2 * i + k, M); m.pocket.setMatrixAt(2 * i + k, M); m.shoe.setMatrixAt(2 * i + k, M); } m.torso.setMatrixAt(i, M); m.head.setMatrixAt(i, M); m.hat.setMatrixAt(i, M); m.badge.setMatrixAt(i, M); return; }
      const h = n.height, sw = n.moving ? Math.sin(n.phase) * 0.5 : 0, breathe = Math.sin(this.time * 1.7 + n.phase) * 0.012;
      Q.setFromAxisAngle(V.set(0, 1, 0), n.yaw); B.compose(S.set(n.pos.x, n.pos.y, n.pos.z), Q, V.set(h, h, h));
      const sit = n.state === 'sit', dy0 = sit ? -0.42 : 0, lr = sit ? 1.42 : 0, lean = n.state === 'inspect' ? -0.22 : 0;
      put(m.legs, 2 * i, -0.1, 0.88 + dy0, 0, sw + lr, 0, 0); put(m.legs, 2 * i + 1, 0.1, 0.88 + dy0, 0, -sw + lr, 0, 0);
      // calzado al final de cada pierna (sigue el balanceo o queda al frente si está sentado)
      for (const [k, sx, a] of [[0, -0.1, sw + lr], [1, 0.1, -sw + lr]]) put(m.shoe, 2 * i + k, sx, 0.88 + dy0 - 0.86 * Math.cos(a), -0.86 * Math.sin(a) - 0.04, 0, 0, 0);
      put(m.torso, i, 0, 0.88 + breathe + dy0, 0, n.state === 'inspect' ? 0.45 : 0, 0, 0);
      put(m.head, i, 0, 1.66 + breathe + dy0, lean, 0, 0, 0);
      put(m.hat, i, 0, 1.70 + breathe + dy0, lean, 0, 0, 0, n.hat ? (n.badge ? 1 : 0.93) : 0);
      put(m.badge, i, -0.11, 1.33 + breathe + dy0, -0.127, 0, 0, 0, n.badge ? 1 : 0);
      for (const [k, sx] of [[0, -0.1], [1, 0.1]]) put(m.pocket, 2 * i + k, sx, 1.24 + breathe + dy0, -0.126, 0, 0, 0, n.pockets ? 1 : 0);
      // brazos: balanceo al caminar; foto (ambos al frente), señalar (derecho extendido), conversar (gestos suaves)
      let la = -sw * 0.8, ra = sw * 0.8, laz = 0.06, raz = -0.06;
      if (n.state === 'photo') { la = -1.25; ra = -1.25; laz = -0.35; raz = 0.35; }
      else if (n.state === 'point') { ra = -1.5 - 0.05 * Math.sin(this.time * 3 + n.phase); }
      else if (n.state === 'talk') { ra = -0.35 - 0.25 * Math.max(0, Math.sin(this.time * 2.3 + n.phase)); la = -0.1; }
      else if (n.state === 'look' || n.state === 'inspect') { la = 0.05; ra = 0.05; }
      if (sit) { la = -0.5; ra = -0.45; }
      put(m.arms, 2 * i, -0.27, 1.44 + breathe + dy0, 0, la, 0, laz); put(m.arms, 2 * i + 1, 0.27, 1.44 + breathe + dy0, 0, ra, 0, raz);
    });
    for (const k of Object.values(m)) k.instanceMatrix.needsUpdate = true;
  }
  stats() {
    const st = {}; for (const n of this.npcs) st[n.state] = (st[n.state] || 0) + 1;
    return { total: this.npcs.length, visitantes: this.npcs.filter(n => n.kind === 'visitante').length, personal: this.npcs.filter(n => n.kind === 'personal').length, estados: st, ocultos: this.hidden };
  }
}
