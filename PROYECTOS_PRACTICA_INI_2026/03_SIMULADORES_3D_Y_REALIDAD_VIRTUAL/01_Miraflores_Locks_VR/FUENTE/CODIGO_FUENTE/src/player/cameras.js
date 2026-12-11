// Cámara aérea/libre (órbita, paneo, acercamiento) y recorridos cinematográficos por puntos de interés.
import * as THREE from 'three';
import { terrainAt, slabAt } from '../world/terrain.js';
import { events } from '../core/events.js';

const groundAt = (x, z) => { const s = slabAt(x, z); return s !== null ? s : terrainAt(x, z); };

export class OrbitCam {
  constructor(camera) {
    this.camera = camera;
    this.target = new THREE.Vector3(0, 12, 0); this.goal = this.target.clone();
    this.dist = 900; this.goalDist = 900;
    this.yaw = 0.6; this.pitch = 0.55; this.goalYaw = this.yaw; this.goalPitch = this.pitch;
    this.follow = null;
    this.auto = 0;   // giro automático (menú principal)
  }
  set(target, dist, yaw, pitch, instant = false) {
    this.goal.copy(target); this.goalDist = dist; this.goalYaw = yaw; this.goalPitch = pitch;
    if (instant) { this.target.copy(target); this.dist = dist; this.yaw = yaw; this.pitch = pitch; }
  }
  update(dt, input, active) {
    if (active) {
      const w = input.takeWheel();
      if (w) this.goalDist = THREE.MathUtils.clamp(this.goalDist * (1 + w * 0.12), 8, 7000);
      const [mx, my] = input.mouse();
      if (input.buttons & 1) { this.goalYaw -= mx * 0.005; this.goalPitch = THREE.MathUtils.clamp(this.goalPitch + my * 0.004, 0.03, 1.5); }
      if (input.buttons & 6) {
        const k = this.dist * 0.0016;
        const right = new THREE.Vector3(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), fwd = new THREE.Vector3(-Math.sin(this.yaw), 0, -Math.cos(this.yaw));
        this.goal.addScaledVector(right, -mx * k).addScaledVector(fwd, my * k); this.follow = null;
      }
      const f = (input.down('forward') ? 1 : 0) - (input.down('back') ? 1 : 0), s = (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0);
      const u = (input.down('jump') ? 1 : 0) - (input.down('down') ? 1 : 0);
      if (f || s || u) {
        const sp = (input.down('run') ? 3 : 1) * Math.max(20, this.dist * 0.6) * dt;
        const right = new THREE.Vector3(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), fwd = new THREE.Vector3(-Math.sin(this.yaw), 0, -Math.cos(this.yaw));
        this.goal.addScaledVector(fwd, f * sp).addScaledVector(right, s * sp); this.goal.y += u * sp * 0.5; this.follow = null;
      }
    }
    if (this.auto) this.goalYaw += this.auto * dt;
    if (this.follow) this.goal.copy(this.follow());
    const k = 1 - Math.exp(-dt * 4);
    this.target.lerp(this.goal, k);
    this.dist += (this.goalDist - this.dist) * k;
    this.yaw += (this.goalYaw - this.yaw) * k; this.pitch += (this.goalPitch - this.pitch) * k;
    const c = this.camera;
    c.position.set(this.target.x + Math.sin(this.yaw) * Math.cos(this.pitch) * this.dist, this.target.y + Math.sin(this.pitch) * this.dist, this.target.z + Math.cos(this.yaw) * Math.cos(this.pitch) * this.dist);
    const gmin = groundAt(c.position.x, c.position.z) + 2.5;
    if (c.position.y < gmin) c.position.y = gmin;
    c.lookAt(this.target);
  }
}

// Recorrido cinematográfico: spline Catmull-Rom por posiciones y focos, con rótulos
export class Cinematic {
  constructor(camera) { this.camera = camera; this.playing = false; }
  play(keys, { onEnd = null, loop = false, speed = 1 } = {}) {
    this.keys = keys; this.onEnd = onEnd; this.loop = loop; this.speed = speed;
    this.pos = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k.pos)), loop, 'centripetal');
    this.look = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k.look)), loop, 'centripetal');
    this.total = keys.reduce((a, k) => a + (k.dur || 6), 0);
    this.t = 0; this.playing = true; this.lastCaption = -1;
  }
  stop(callEnd = false) { if (!this.playing) return; this.playing = false; events.emit('caption', null); if (callEnd && this.onEnd) this.onEnd(); }
  update(dt) {
    if (!this.playing) return;
    this.t += dt * this.speed;
    if (this.t >= this.total) { if (this.loop) this.t -= this.total; else { this.stop(true); return; } }
    // tiempo → parámetro por tramo
    let acc = 0, i = 0;
    while (i < this.keys.length - 1 && acc + (this.keys[i].dur || 6) < this.t) { acc += this.keys[i].dur || 6; i++; }
    const segs = this.loop ? this.keys.length : this.keys.length - 1;
    const local = THREE.MathUtils.clamp((this.t - acc) / (this.keys[i].dur || 6), 0, 1);
    const e = local * local * (3 - 2 * local);
    const u = Math.min(1, (i + e) / segs);
    const p = this.pos.getPoint(u), l = this.look.getPoint(u);
    const gmin = groundAt(p.x, p.z) + 3;
    if (p.y < gmin) p.y = gmin;
    this.camera.position.copy(p); this.camera.lookAt(l);
    if (i !== this.lastCaption) { this.lastCaption = i; events.emit('caption', this.keys[i].caption || null); }
  }
}

export const TOUR = [
  { pos: [420, 420, 1650], look: [0, 10, 100], dur: 7, caption: 'Esclusas de Miraflores · dos niveles y dos vías paralelas, entre el Pacífico y el Lago Miraflores' },
  { pos: [150, 120, 560], look: [0, 5, 250], dur: 7, caption: 'Compuertas inferiores: las más altas del Canal (~25 m) por la marea del Pacífico' },
  { pos: [70, 28, 300], look: [26, 6, 340], dur: 6, caption: 'Cada hoja mide unos 19,5 m de ancho y 2,1 m de grosor; giran sobre un quicio dentro del muro' },
  { pos: [400, 45, 520], look: [200, 12, 360], dur: 6, caption: 'Viaducto del antiguo puente giratorio (1942), cuyo tramo sobre las esclusas se desmanteló desde 2018' },
  { pos: [16, 26, 160], look: [0, 18, 40], dur: 6, caption: 'Rampa de las locomotoras entre el nivel inferior y el superior' },
  { pos: [-36, 30, 42], look: [0, 25, 6], dur: 6, caption: 'Caseta de control de 1913, sobre el muro central; la vía central la atraviesa por un pasaje' },
  { pos: [215, 68, -60], look: [80, 22, 10], dur: 7, caption: 'Centro de Visitantes de Miraflores (2003) y teatro IMAX (2019), junto a las cámaras superiores' },
  { pos: [40, 40, -380], look: [170, 12, -495], dur: 6, caption: 'Vertedero de Miraflores (1917): 8 compuertas de izaje vertical que regulan el nivel del lago' },
  { pos: [-10, 70, -420], look: [-60, 16, -1300], dur: 7, caption: 'Lago Miraflores (~16,5 m) y, a la izquierda, el canal de acceso de las esclusas de Cocolí (~26 m)' },
  { pos: [-900, 520, -300], look: [0, 0, 60], dur: 8, caption: 'Vista general del complejo' },
];

export const MENU_ORBIT = { target: new THREE.Vector3(0, 14, 0), dist: 760, yaw: 2.4, pitch: 0.42 };

// ---------------------------------------------------------------------------------------------- V4.1
// Cámara del menú principal: encuadre aéreo fijo inspirado en la imagen aprobada del menú (esclusas en diagonal, con el
// Centro de Visitantes, los edificios, el cauce y el bosque), con una deriva muy lenta y acotada (curva de Lissajous de
// ±amp m con periodos de 70–115 s): sin giros completos ni cambios de escala.
export const MENU_POSE = { pos: [330, 235, -640], look: [-40, 6, 190], amp: 26 };
const TAU = Math.PI * 2;
export class MenuCam {
  constructor(camera, pose = MENU_POSE) { this.camera = camera; this.pose = pose; this.t = 0; }
  poseAt(t) {
    const { pos, look, amp } = this.pose;
    const p = new THREE.Vector3(...pos), l = new THREE.Vector3(...look);
    const f = l.clone().sub(p).setY(0).normalize(), r = new THREE.Vector3(-f.z, 0, f.x);
    p.addScaledVector(r, Math.sin(t * TAU / 96) * amp).addScaledVector(f, Math.sin(t * TAU / 113) * amp * 0.45);
    p.y += Math.sin(t * TAU / 71) * amp * 0.28;
    l.addScaledVector(r, Math.sin(t * TAU / 96 + 0.7) * amp * 0.3);
    const g = groundAt(p.x, p.z) + 20; if (p.y < g) p.y = g;
    return { p, l };
  }
  update(dt) { this.t += dt; const { p, l } = this.poseAt(this.t); this.camera.position.copy(p); this.camera.lookAt(l); }
}

// Orientación de una cámara situada en 'pos' que mira hacia 'look'
export function lookQuat(pos, look) {
  return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(pos, look, new THREE.Vector3(0, 1, 0)));
}

// Vuelo de transición entre dos poses de cámara (menú → juego y juego → menú): spline centrípeta que llega desde arriba y
// desde detrás de la pose final (así no atraviesa edificios), posición con suavizado de 5.º grado y orientación con
// interpolación esférica. Nunca baja a menos de 3 m del terreno.
export class CameraFlight {
  constructor(camera) { this.camera = camera; this.active = false; }
  start(toPos, toQuat, { duration = null, onDone = null } = {}) {
    const c = this.camera, p0 = c.position.clone(), p1 = toPos.clone(), d = p0.distanceTo(p1);
    const back = new THREE.Vector3(0, 0, 1).applyQuaternion(toQuat).setY(0);
    if (back.lengthSq() < 1e-6) back.set(0, 0, 1); back.normalize();
    const mid = p1.clone().addScaledVector(back, Math.min(260, d * 0.28)).add(new THREE.Vector3(0, Math.min(180, 18 + d * 0.2), 0));
    mid.lerp(p0, 0.25); mid.y = Math.max(mid.y, Math.min(p0.y, p1.y) + 12);
    this.curve = new THREE.CatmullRomCurve3([p0, mid, p1], false, 'centripetal');
    this.q0 = c.quaternion.clone(); this.q1 = toQuat.clone();
    this.T = duration ?? THREE.MathUtils.clamp(2.6 + d / 430, 3.0, 5.6);
    this.t = 0; this.onDone = onDone; this.active = true;
  }
  update(dt) {
    if (!this.active) return;
    this.t = Math.min(this.T, this.t + dt);
    const u = this.t / this.T, e = u * u * u * (u * (u * 6 - 15) + 10);
    const p = this.curve.getPointAt(e), g = groundAt(p.x, p.z) + 3;
    if (p.y < g) p.y = g;
    this.camera.position.copy(p);
    this.camera.quaternion.copy(this.q0).slerp(this.q1, e);
    if (this.t >= this.T) { this.active = false; const cb = this.onDone; this.onDone = null; cb?.(); }
  }
  cancel() { this.active = false; this.onDone = null; }
}

// V4.3 · Cámara libre de inspección (tecla F): cámara independiente del personaje para revisar el mundo de cerca. No
// mueve al personaje (que se queda donde estaba, visible) y sólo se le impide bajar del suelo; el personaje a pie nunca
// atraviesa obstáculos. Ratón para mirar, WASD para moverse, Espacio/Ctrl para subir/bajar y Mayús para ir rápido.
export class FreeCam {
  constructor(camera, groundAt) { this.camera = camera; this.groundAt = groundAt; this.pos = new THREE.Vector3(); this.vel = new THREE.Vector3(); this.yaw = 0; this.pitch = 0; }
  start() {
    this.pos.copy(this.camera.position);
    const e = new THREE.Euler().setFromQuaternion(this.camera.quaternion, 'YXZ'); this.yaw = e.y; this.pitch = e.x; this.vel.set(0, 0, 0);
  }
  update(dt, input, active) {
    if (active) {
      const [mx, my] = input.mouse(); this.yaw -= mx * 0.0022; this.pitch = Math.max(-1.55, Math.min(1.55, this.pitch - my * 0.0022));
    }
    const f = active ? (input.down('forward') ? 1 : 0) - (input.down('back') ? 1 : 0) : 0, s = active ? (input.down('right') ? 1 : 0) - (input.down('left') ? 1 : 0) : 0;
    const u = active ? (input.down('jump') ? 1 : 0) - (input.down('down') ? 1 : 0) : 0, sp = active && input.down('run') ? 60 : 14;
    const cp = Math.cos(this.pitch), dir = new THREE.Vector3(-Math.sin(this.yaw) * cp, Math.sin(this.pitch), -Math.cos(this.yaw) * cp), right = new THREE.Vector3(Math.cos(this.yaw), 0, -Math.sin(this.yaw));
    const want = dir.multiplyScalar(f).addScaledVector(right, s).add(new THREE.Vector3(0, u, 0)); if (want.lengthSq() > 1) want.normalize();
    this.vel.lerp(want.multiplyScalar(sp), Math.min(1, dt * 6));
    this.pos.addScaledVector(this.vel, dt);
    const g = this.groundAt(this.pos.x, this.pos.z) + 0.4; if (this.pos.y < g) this.pos.y = g;
    this.pos.y = Math.min(this.pos.y, 1500);
    this.camera.position.copy(this.pos); this.camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
  }
}
