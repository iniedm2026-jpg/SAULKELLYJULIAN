// Jugador a escala humana: primera y tercera persona. Gravedad, salto, escalones, rampas y colisiones.
// V4.3 · CONTROLADOR FÍSICO. El modo a pie ya no vuela (la tecla F abre la cámara libre de inspección, que es una cámara
// aparte y no mueve al personaje). Cambios respecto de la V4.2:
//  - el relieve es un obstáculo: si delante el terreno sube más de un escalón, o la pendiente supera 42°, el personaje se
//    detiene y se desliza a lo largo del talud (antes el terreno sólo contaba como suelo y se podía «entrar» en las lomas);
//  - en taludes más empinados que el límite el personaje resbala cuesta abajo;
//  - rescate automático si queda bajo el suelo, dentro de un sólido o cae por debajo del mundo; tecla R: volver al último
//    punto seguro;
//  - choque con otros personajes (NPC) como cilindros;
//  - subpasos de ≤ 1/30 s (≤ 0,21 m por subpaso a la carrera, menos que el radio): no hay efecto túnel a ningún FPS.
import * as THREE from 'three';
import { settings } from '../core/settings.js';
import { WORLD } from '../core/config.js';
import { events } from '../core/events.js';
import { terrainAt } from '../world/terrain.js';   // v1.6: el relieve lo da el mundo de colisiones activo (this.col.terrain)
import { Character } from './character.js';

const EYE = 1.65, RADIUS = 0.32, HEIGHT = 1.8, STEP = 0.45, GRAV = 20, JUMP = 6.0;
export const MAX_SLOPE = Math.tan(42 * Math.PI / 180);

export class Player {
  constructor(scene, camera, col, water) {
    this.camera = camera; this.col = col; this.water = water;
    this.pos = new THREE.Vector3(70, 19.4, -60);
    this.vel = new THREE.Vector3();
    this.yaw = Math.PI / 2; this.pitch = -0.05;
    this.mode = 'fp'; this.flying = false; this.onGround = false; this.groundSolid = null;
    this.lastSafe = this.pos.clone(); this.safeTimer = 0; this.stuck = 0;
    this.obstacles = [];                  // V4.3: otros personajes { x, z, r } (los rellena el sistema de NPC)
    this.stats = { blockedTerrain: 0, rescues: 0, slides: 0 };
    this.character = new Character(); this.character.group.visible = false; scene.add(this.character.group);
    this.facing = 0; this.tpDist = 4.8; this.camDist = 4.8;
    this._wish = new THREE.Vector3(); this._tmp = new THREE.Vector3();
  }

  spawn(p, yaw = this.yaw, pitch = 0) {
    this.pos.copy(p); this.vel.set(0, 0, 0); this.yaw = yaw; this.pitch = pitch;
    this.facing = yaw + Math.PI; this.flying = false;
    // v1.5: primero el suelo cercano a la cota pedida (dentro de las galerías hay otro piso, el coronamiento, 3,9 m arriba);
    // si no lo hay, como antes: el suelo más alto hasta 4,5 m por encima
    const near = this.col.ground(p.x, p.z, p.y, 0.6);
    const g = near.y >= p.y - 1.5 ? near : this.col.ground(p.x, p.z, p.y + 2, 2.5); if (g.y > -Infinity) this.pos.y = g.y;
    // solo es punto seguro si hay suelo firme por encima del agua
    if (this.pos.y > this.water.levelAt(this.pos.x, this.pos.z) + 0.3) this.lastSafe.copy(this.pos);
  }
  static get SAFE() { return new THREE.Vector3(70, 19.4, -60); }
  toSafe(reason) {
    const safe = this.lastSafe.y > this.water.levelAt(this.lastSafe.x, this.lastSafe.z) + 0.3 ? this.lastSafe.clone() : Player.SAFE;
    this.spawn(safe, this.yaw, this.pitch); this.stats.rescues++;
    if (reason) events.emit('ops:message', { type: 'warn', text: reason });
  }

  setMode(m) { this.mode = m; this.character.group.visible = m === 'tp'; }

  // ¿El terreno impide pasar de (ax,az) a (bx,bz) con el pie a la altura footY? (pared de relieve o pendiente excesiva)
  terrainBlocks(ax, az, bx, bz, footY) {
    const tb = this.col.terrain(bx, bz);
    if (tb <= footY + 0.02) return false;                 // el relieve está por debajo del pie (o se camina sobre un sólido)
    if (tb > footY + STEP) return true;                   // escalón de relieve demasiado alto
    const ta = this.col.terrain(ax, az), d = Math.hypot(bx - ax, bz - az) || 1e-6;
    if ((tb - ta) / d > MAX_SLOPE) return true;           // subida más empinada que el límite
    const gx = (this.col.terrain(bx + 0.5, bz) - this.col.terrain(bx - 0.5, bz)), gz = (this.col.terrain(bx, bz + 0.5) - this.col.terrain(bx, bz - 0.5));
    return Math.hypot(gx, gz) > MAX_SLOPE && ((bx - ax) * gx + (bz - az) * gz) > 0;
  }

  update(dt, input, active, ownCamera = true) {
    // VR: con el visor la orientación la da la cabeza (no el ratón) y el avance es analógico (joystick); vrMove lo fija el
    // módulo xr/vr.js en cada cuadro: { f, s (−1…1), velocidad (m/s), yaw (dirección de la cabeza) }
    const vm = this.vrMove;
    if (vm) { this.yaw = vm.yaw; this.pitch = 0; }
    // mirar
    if (active && !vm) {
      const [mx, my] = input.mouse();
      const k = 0.0022 * settings.sensitivity;
      this.yaw -= mx * k; this.pitch -= my * k * (settings.invertY ? -1 : 1);
      this.pitch = Math.max(-1.5, Math.min(1.5, this.pitch));
      if (this.mode === 'tp') { const w = input.takeWheel(); this.tpDist = Math.max(1.8, Math.min(14, this.tpDist * (1 + w * 0.12))); }
      if (input.pressed('safe')) this.toSafe('Volviste al último punto seguro.');
    }
    const f = vm ? vm.f : active ? (input.down('forward') ? 1 : 0) - (input.down('back') ? 1 : 0) : 0;
    const s = vm ? vm.s : active ? (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0) : 0;
    const run = !vm && active && input.down('run');
    const fwd = this._tmp.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw));
    const right = new THREE.Vector3(Math.cos(this.yaw), 0, -Math.sin(this.yaw));
    const wish = this._wish.set(0, 0, 0).addScaledVector(fwd, f).addScaledVector(right, s);
    if (wish.lengthSq() > 1) wish.normalize();

    const sp = vm ? vm.velocidad : run ? 6.2 : 2.2;
    const jumpNow = !vm && this.onGround && active && input.pressed('jump');
    const nSub = Math.max(1, Math.ceil(dt / 0.034)), dtAll = dt;
    const x0 = this.pos.x, z0 = this.pos.z;
    for (let it = 0; it < nSub; it++) {
      const dt = dtAll / nSub;
      const accel = this.onGround ? 12 : 2.5;
      this.vel.x += (wish.x * sp - this.vel.x) * Math.min(1, dt * accel);
      this.vel.z += (wish.z * sp - this.vel.z) * Math.min(1, dt * accel);
      if (it === 0 && jumpNow) { this.vel.y = JUMP; this.onGround = false; }
      // resbalar en taludes más empinados que el límite (sólo sobre el terreno)
      if (this.onGround && !this.groundSolid) {
        const gx = (this.col.terrain(this.pos.x + 0.5, this.pos.z) - this.col.terrain(this.pos.x - 0.5, this.pos.z)), gz = (this.col.terrain(this.pos.x, this.pos.z + 0.5) - this.col.terrain(this.pos.x, this.pos.z - 0.5)), g = Math.hypot(gx, gz);
        if (g > MAX_SLOPE) { this.vel.x -= gx / g * 9 * dt; this.vel.z -= gz / g * 9 * dt; this.stats.slides++; }
      }
      this.vel.y -= GRAV * dt;
      this.vel.y = Math.max(this.vel.y, -45);
      // avance horizontal con bloqueo por relieve (y deslizamiento por ejes si el movimiento completo no es posible)
      const px = this.pos.x, pz = this.pos.z, nx = px + this.vel.x * dt, nz = pz + this.vel.z * dt;
      if (!this.terrainBlocks(px, pz, nx, nz, this.pos.y)) { this.pos.x = nx; this.pos.z = nz; }
      else {
        this.stats.blockedTerrain++;
        if (!this.terrainBlocks(px, pz, nx, pz, this.pos.y)) { this.pos.x = nx; this.vel.z *= 0.2; }
        else if (!this.terrainBlocks(px, pz, px, nz, this.pos.y)) { this.pos.z = nz; this.vel.x *= 0.2; }
        else { this.vel.x *= 0.2; this.vel.z *= 0.2; }
      }
      this.col.resolve(this.pos, RADIUS, HEIGHT, STEP);
      // otros personajes (cilindros)
      for (const o of this.obstacles) {
        const dx = this.pos.x - o.x, dz = this.pos.z - o.z, d = Math.hypot(dx, dz), m = RADIUS + o.r;
        if (d < m && d > 1e-4 && Math.abs((o.y ?? this.pos.y) - this.pos.y) < 1.6) { this.pos.x += dx / d * (m - d); this.pos.z += dz / d * (m - d); }
      }
      // si el empuje de los sólidos lo dejó dentro del relieve, se deshace el paso
      if (this.col.terrain(this.pos.x, this.pos.z) > this.pos.y + STEP && this.col.terrain(px, pz) <= this.pos.y + STEP) { this.pos.x = px; this.pos.z = pz; }
      const yPrev = this.pos.y;
      this.pos.y += this.vel.y * dt;
      if (this.vel.y > 0) {                                  // v1.5: la cabeza no atraviesa techos (galerías de servicio)
        const c = this.col.ceiling(this.pos.x, this.pos.z, yPrev + HEIGHT - 0.05);
        if (this.pos.y + HEIGHT > c) { this.pos.y = Math.max(yPrev, c - HEIGHT); this.vel.y = 0; }
      }
      const g = this.col.ground(this.pos.x, this.pos.z, Math.max(yPrev, this.pos.y), STEP);
      if (this.pos.y <= g.y + 0.001 || (this.onGround && this.vel.y <= 0 && yPrev - g.y < 0.6)) {
        this.pos.y = g.y; this.vel.y = 0; this.onGround = true; this.groundSolid = g.solid;
      } else { this.onGround = false; this.groundSolid = null; }
      // agua
      const lvl = this.water.levelAt(this.pos.x, this.pos.z);
      if (this.pos.y < lvl - 0.9) { this.toSafe('¡Cuidado! Caíste al agua. Has vuelto al último punto seguro.'); break; }
      // rescates: bajo el relieve (error de geometría) o por debajo del mundo
      const tr = this.col.terrain(this.pos.x, this.pos.z);
      if (this.pos.y < tr - 1.2 && !g.solid) {
        if (tr - this.pos.y < 3) { this.pos.y = tr; this.vel.y = 0; this.onGround = true; }
        else { this.toSafe('Se corrigió tu posición: volviste a un punto seguro.'); break; }
      }
      if (this.pos.y < -60) { this.toSafe('Se corrigió tu posición: volviste a un punto seguro.'); break; }
      if (this.onGround && g.y > lvl + 0.3 && !this.inSolid()) {
        this.safeTimer += dt; if (this.safeTimer > 0.5) { this.safeTimer = 0; this.lastSafe.copy(this.pos); }
      }
    }
    // atascado: quiere moverse, no avanza y está dentro de un sólido durante más de 1,5 s → punto seguro
    if (active && (f || s) && Math.hypot(this.pos.x - x0, this.pos.z - z0) < 0.002 * dtAll * 60 && this.inSolid()) { this.stuck += dtAll; if (this.stuck > 1.5) { this.stuck = 0; this.toSafe('Estabas atascado: volviste a un punto seguro.'); } }
    else this.stuck = 0;
    // límites del mundo
    const r = Math.hypot(this.pos.x, this.pos.z + 200);
    if (r > WORLD.bound) { const k = WORLD.bound / r; this.pos.x *= k; this.pos.z = (this.pos.z + 200) * k - 200; }

    // personaje y cámara
    const hs = Math.hypot(this.vel.x, this.vel.z);
    if (hs > 0.2) { const target = Math.atan2(this.vel.x, this.vel.z); let d = target - this.facing; d = Math.atan2(Math.sin(d), Math.cos(d)); this.facing += d * Math.min(1, dt * 10); }
    const ch = this.character;
    ch.group.position.copy(this.pos); ch.group.rotation.y = this.facing;
    ch.animate(dt, hs, !this.onGround, false);
    const cam = this.camera;
    if (!ownCamera) return;
    if (this.mode === 'fp') {
      cam.position.set(this.pos.x, this.pos.y + EYE, this.pos.z);
      cam.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
    } else {
      const head = new THREE.Vector3(this.pos.x, this.pos.y + 1.55, this.pos.z);
      const dir = new THREE.Vector3(Math.sin(this.yaw) * Math.cos(this.pitch), -Math.sin(this.pitch), Math.cos(this.yaw) * Math.cos(this.pitch));
      const desired = head.clone().addScaledVector(dir, this.tpDist).add(new THREE.Vector3(0, 0.35, 0));
      const free = this.col.segmentFree(head, desired, 0.25);
      const want = Math.max(0.6, this.tpDist * free - 0.2);
      this.camDist += (want - this.camDist) * Math.min(1, dt * (want < this.camDist ? 20 : 4));
      cam.position.copy(head).addScaledVector(dir, this.camDist).add(new THREE.Vector3(0, 0.35 * this.camDist / this.tpDist, 0));
      if (cam.position.y < this.col.terrain(cam.position.x, cam.position.z) + 0.3) cam.position.y = this.col.terrain(cam.position.x, cam.position.z) + 0.3;
      cam.lookAt(head.x, head.y + 0.25, head.z);
    }
  }

  // VR: desplazamiento horizontal pedido por el movimiento físico de la cabeza (caminar en la habitación). Usa las mismas
  // reglas que el avance con el joystick (relieve, sólidos y suelo) en subpasos cortos; devuelve lo que realmente avanzó.
  empujar(dx, dz) {
    const L = Math.hypot(dx, dz); if (L < 1e-5) return [0, 0];
    const n = Math.max(1, Math.ceil(L / 0.2)), x0 = this.pos.x, z0 = this.pos.z;
    for (let i = 0; i < n; i++) {
      const px = this.pos.x, pz = this.pos.z, nx = px + dx / n, nz = pz + dz / n;
      if (!this.terrainBlocks(px, pz, nx, nz, this.pos.y)) { this.pos.x = nx; this.pos.z = nz; }
      else if (!this.terrainBlocks(px, pz, nx, pz, this.pos.y)) this.pos.x = nx;
      else if (!this.terrainBlocks(px, pz, px, nz, this.pos.y)) this.pos.z = nz;
      this.col.resolve(this.pos, RADIUS, HEIGHT, STEP);
      for (const o of this.obstacles) {
        const ox = this.pos.x - o.x, oz = this.pos.z - o.z, d = Math.hypot(ox, oz), m = RADIUS + o.r;
        if (d < m && d > 1e-4 && Math.abs((o.y ?? this.pos.y) - this.pos.y) < 1.6) { this.pos.x += ox / d * (m - d); this.pos.z += oz / d * (m - d); }
      }
      if (this.col.terrain(this.pos.x, this.pos.z) > this.pos.y + STEP && this.col.terrain(px, pz) <= this.pos.y + STEP) { this.pos.x = px; this.pos.z = pz; }
      const g = this.col.ground(this.pos.x, this.pos.z, this.pos.y, STEP);
      if (g.y > -Infinity && g.y <= this.pos.y + STEP && g.y > this.pos.y - 0.6) { this.pos.y = g.y; this.groundSolid = g.solid; }
    }
    return [this.pos.x - x0, this.pos.z - z0];
  }

  // ¿El cilindro del jugador está dentro de algún sólido que no puede pisar? (para detectar atascos)
  inSolid() {
    const p = this.pos.clone(); return this.col.resolve(p, RADIUS * 0.6, HEIGHT, STEP) && p.distanceTo(this.pos) > 0.05;
  }
}
