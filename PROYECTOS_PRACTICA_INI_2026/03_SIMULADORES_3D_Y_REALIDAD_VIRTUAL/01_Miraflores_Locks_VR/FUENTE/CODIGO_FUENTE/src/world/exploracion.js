// v1.6 fases · TÚNEL PE-3: réplica del recorrido «Tour 360» modelada en Blender (PE3_FASE_01B_REPLICA_TOUR360) e importada
// como GLB. Sustituye al entorno de exploración ficticio de la v1.6 («nicho viejo»). Es una escena aparte con las MISMAS
// coordenadas del mundo: se entra al cruzar la puerta metálica del vestíbulo de PE-3 (sin teletransporte) y se vuelve al
// mundo al cruzarla de regreso hacia el vestíbulo. Los equipos son volúmenes no operativos y los rótulos son genéricos.
// Iluminación: mapa de luz horneado en Cycles (luz directa + rebotes) en la arquitectura; reflejos e iluminación de los
// objetos con sondas cúbicas por recinto (PMREM) generadas al cargar; luminarias emisivas (resplandor en el posproceso).
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import GLB from '../../recursos/v16/pe3_replica.glb';
import DATOS from '../../recursos/v16/pe3_replica_datos.json';
import { CollisionWorld } from '../sim/collision.js';
import { PuertaInteractiva } from '../sim/puertas.js';
import { parcheSonda } from '../render/parche_sonda.js';

export const EXPLORACION = DATOS;
const PUERTA_GLB = [50.675, 15.6, -38.4];  // centro inferior del vano de la puerta PE-3 en el GLB de la réplica
const ACCESO = [50.675, -38.4];           // puerta del vestíbulo de PE-3 en el mundo (x, z): carga bajo demanda alrededor
// materiales y constantes compartidos con el nicho y el visor de fases (render/materiales_blender.js)
import { prepararMaterial, INTERIOR_EXPOSICION, EMISION_SONDA } from '../render/materiales_blender.js';
export { prepararMaterial, INTERIOR_EXPOSICION, EMISION_SONDA };

export class Exploracion {
  constructor(app) {
    this.app = app; this.ready = false; this.inside = false; this.puertas = []; this.region = null;
    this.fade = null;
  }

  // ---------------------------------------------------------------- carga (una vez)
  async load() {
    if (this.ready || this.loading) return this.loading;
    this.loading = (async () => {
      const buf = GLB.buffer.slice(GLB.byteOffset, GLB.byteOffset + GLB.byteLength);
      const gltf = await new Promise((res, rej) => new GLTFLoader().parse(buf, '', res, rej));
      this.gltf = gltf;
      const scene = this.scene = new THREE.Scene(); scene.name = 'Túnel PE-3 (réplica del Tour 360)';
      scene.background = new THREE.Color(0x8fa3bb);                 // cielo sobre el hueco de la escalera
      const root = gltf.scene; root.name = 'TUNEL_PE3_REPLICA'; scene.add(root);
      const k = (DATOS.lightmap?.escala || 1) * Math.PI;
      const mats = new Set();
      root.traverse(o => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(m => mats.add(m)); o.castShadow = false; o.receiveShadow = false; } });
      for (const m of mats) this.prepMaterial(m, k);
      this.root = root;
      // colisiones propias (sin relieve natural)
      const col = this.col = new CollisionWorld({ noTerrain: true });
      for (const [x0, y0, z0, x1, y1, z1, tag, walk] of DATOS.colisionadores) col.addBox(x0, y0, z0, x1, y1, z1, tag, walk);
      // puertas: pivotes del GLB
      for (const [nombre, p] of Object.entries(DATOS.puertas)) {
        const pivot = root.getObjectByName(nombre + '_pivote');
        const pu = new PuertaInteractiva({ nombre, pivot, col, eje: p.eje, normal: p.normal, ancho: p.ancho, abierta: !!p.abierta, sonido: (n, x, y, z) => this.app.audio?.sfxAt(n, x, y, z, true) });
        this.puertas.push(pu);
      }
      this.portal = DATOS.portal.zona; this.recintos = DATOS.recintos;
      this.metal = DATOS.pasos_metal;
      // texturas en la GPU sólo cerca de PE-3 o dentro (render/residencia.js); las sondas se generan al subirlas
      this.probes = null; this.app.residencia?.registrar('entorno', mats);
      this.ready = true;
    })();
    return this.loading;
  }

  prepMaterial(m, k) { prepararMaterial(m, k); }

  // sondas cúbicas por recinto: reflejos e iluminación ambiente de los objetos sin mapa de luz (dos pasadas: la segunda ya
  // ve los objetos iluminados por la primera)
  // La primera pasada es inmediata (las sondas existen desde ya); los materiales con reflejo por recinto que crea assignEnv
  // se compilan EN PARALELO (KHR_parallel_shader_compile, compileAsync) y la segunda pasada se hace cuando están listos:
  // antes se compilaban de golpe en la segunda pasada y el juego se trababa ~1,5 s al bajar la escalera de PE-3.
  // repartida = true (al bajar la escalera): una sonda por cuadro, sin tirones; false (al entrar): todo de una vez.
  buildProbes(repartida = false) {
    if (this._sondas) return this._sondas;
    const r = this.app.renderer.r, pm = new THREE.PMREMGenerator(r);
    const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const cam = new THREE.CubeCamera(0.05, 80, rt);
    this.probes = {};
    // las tiras de las luminarias emiten con su radiancia real mientras se capturan las sondas (ver EMISION_SONDA)
    const dif = []; this.root.traverse(o => { if (o.isMesh && /difusor/.test(o.material.name || '') && !dif.includes(o.material)) dif.push(o.material); });
    const nuevas = {};
    const una = (nombre, s) => {
      const tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
      const e0 = dif.map(m => m.emissiveIntensity); for (const m of dif) m.emissiveIntensity = this.emisionSonda ?? EMISION_SONDA;
      cam.position.set(...s.pos); cam.update(r, this.scene);
      nuevas[nombre] = { tex: pm.fromCubemap(rt.texture).texture, caja: s.caja, pos: s.pos };
      dif.forEach((m, i) => { m.emissiveIntensity = e0[i]; }); r.toneMapping = tm;
    };
    const publicar = () => { for (const [n, v] of Object.entries(nuevas)) { if (this.probes[n] && this.probes[n] !== v) this.probes[n].tex.dispose(); this.probes[n] = v; } this.assignEnv(); };
    const capturar = async rep => {
      for (const [nombre, s] of Object.entries(DATOS.sondas)) { una(nombre, s); if (rep) await new Promise(res => requestAnimationFrame(() => res())); }
      publicar();
    };
    const p0 = capturar(repartida);
    this._sondas = (async () => {
      await p0;
      try {                                                       // variante de los programas que se usa al dibujar en un destino
        const rt2 = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }); const prev = r.getRenderTarget(); r.setRenderTarget(rt2);
        const pr = r.compileAsync(this.scene, this.app.camera); r.setRenderTarget(prev); await pr; rt2.dispose();
      } catch { }
      await capturar(repartida); rt.dispose(); pm.dispose(); this.sondasListas = true;
    })();
    return this._sondas;
  }
  regionAt(x, y, z) {
    let best = null;
    for (const [n, p] of Object.entries(this.probes)) {
      const [x0, x1, y0, y1, z0, z1] = p.caja;
      if (x >= x0 - 0.2 && x <= x1 + 0.2 && y >= y0 - 0.5 && y <= y1 + 0.5 && z >= z0 - 0.2 && z <= z1 + 0.2) { const v = (x1 - x0) * (y1 - y0) * (z1 - z0); if (!best || v < best[1]) best = [n, v]; }
    }
    return best ? best[0] : (DATOS.region_inicial || 'Galeria_centro');
  }
  assignEnv() {
    const cache = this._envMats || (this._envMats = new Map()), used = new Set([...cache.values()]);
    const box = new THREE.Box3(), c = new THREE.Vector3();
    this.root.traverse(o => {
      if (!o.isMesh) return;
      const base = o.userData.baseMat || (o.userData.baseMat = o.material);
      let reg = DATOS.region_inicial || 'Galeria_centro';
      if (!base.userData.arq) { box.setFromObject(o); box.getCenter(c); reg = this.regionAt(c.x, c.y, c.z); }
      const key = base.uuid + '|' + reg;
      let m = cache.get(key);
      if (!m) { m = used.has(base) ? base.clone() : base; used.add(m); cache.set(key, m); }
      m.envMap = this.probes[reg].tex; m.needsUpdate = true;
      if (!m.userData.arq && m.userData.parcheReg !== reg) { parcheSonda(m, { caja: this.probes[reg].caja, centro: this.probes[reg].pos }); m.userData.parcheReg = reg; }   // reflejos con corrección de paralaje por recinto
      o.material = m;
    });
  }

  // ---------------------------------------------------------------- puertas del MUNDO (vestíbulos de PE-3 y PC-4)
  // Clona la puerta de malla del GLB (la de PE-3 de la réplica) y la sitúa en el vano: c = centro inferior del vano;
  // normal = [nx, nz] hacia donde abre. En el GLB la puerta está en su sitio real: centro (50,675; 15,6; −38,4), normal (1, 0).
  worldDoor(scene, col, c, normal, nombre, abierta = false, ocultar = []) {
    const src = ['Puerta_PE3_marco', 'Puerta_PE3_pivote'].map(n => this.root.getObjectByName(n));
    const g = new THREE.Group(); g.name = 'puerta_mundo_' + nombre;
    const s0 = DATOS.puertas.Puerta_PE3, C0 = PUERTA_GLB;
    const ang = Math.atan2(normal[0], normal[1]) - Math.atan2(1, 0);   // rotación y que lleva (1, 0) a la normal pedida
    g.rotation.y = ang; g.position.set(c[0], c[1], c[2]);
    const inner = new THREE.Group(); inner.position.set(-C0[0], -C0[1], -C0[2]); g.add(inner);
    const dm = [];
    for (const o of src) { const cl = o.clone(true); inner.add(cl); cl.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.envMap = null; m.material.envMapIntensity = 0.8; m.castShadow = true; m.receiveShadow = true; dm.push(m.material); } }); }
    this.app.residencia?.registrar('puertas_mundo', dm, { activo: true });          // siempre en la GPU (están en el mundo)
    scene.add(g); g.updateMatrixWorld(true);
    const pivot = g.getObjectByName('Puerta_PE3_pivote'); pivot.rotation.y = 0;                    // cerrada (la del túnel puede estar abierta al clonar)
    for (const n of ocultar) g.traverse(o => { if (o.name.startsWith(n)) o.visible = false; });
    // eje en el mundo: transformar el eje del GLB
    const e = new THREE.Vector3(...s0.eje).sub(new THREE.Vector3(...C0)).applyAxisAngle(new THREE.Vector3(0, 1, 0), ang).add(new THREE.Vector3(...c));
    const pu = new PuertaInteractiva({ nombre, pivot, col, eje: [e.x, e.y, e.z], normal, ancho: 1.0, abierta, sonido: (n, x, y, z) => this.app.audio?.sfxAt(n, x, y, z, false) });
    return pu;
  }

  // ---------------------------------------------------------------- entrar / salir
  // en la escalera o el vestíbulo de PE-3 (o dentro) las texturas del entorno se suben poco a poco; lejos, o en el menú,
  // se liberan de la GPU. El jugador aparece a ~29 m de PE-3, por eso el radio es corto y se exige estar bajo el coronamiento.
  gestionarGPU() {
    const R = this.app.residencia; if (!R || !this.ready) return;
    const a = this.app, p = a.player.pos, d = Math.hypot(p.x - ACCESO[0], p.z - ACCESO[1]), juego = a.state === 'play';
    if (this.inside || (juego && d < 12 && p.y < 19.45)) R.activar('entorno'); else if (d > 30 || !juego) R.desactivar('entorno');
    if (R.activo('entorno') && !this._sondas && R.pendientes('entorno') === 0) this.buildProbes(true);
  }
  asegurarGPU() {                                                  // al entrar (pantalla en negro): todo arriba y sondas listas
    const R = this.app.residencia; if (R) { R.activar('entorno'); R.completar('entorno'); }
    if (!this.probes) this.buildProbes();
  }
  // misma posición y orientación en las dos escenas (la réplica usa las coordenadas del mundo): sólo cambian la escena,
  // las colisiones y el agua; la puerta queda abierta del otro lado
  cambiar(dentro) {
    const a = this.app, P = a.player, pos = P.pos.clone(), yaw = P.yaw, pitch = P.pitch;
    if (dentro) { this.saved = { col: P.col, water: P.water }; P.col = this.col; P.water = { levelAt: () => -1e9 }; }
    else { P.col = this.saved.col; P.water = this.saved.water; }
    this.inside = dentro; P.spawn(pos, yaw, 0); P.pitch = pitch; P.lastSafe.copy(P.pos);
    if (dentro) for (const pu of this.puertas) pu.set(true);
    else for (const pu of a.puertasMundo || []) if (pu.nombre === 'PE-3') pu.set(true);
    (dentro ? this.scene : a.scene).add(P.character.group);            // el personaje (3.ª persona) pasa a la escena activa
    a.renderer.setScene(dentro ? this.scene : a.scene); a.audio?.setInterior(dentro);
  }
  enter() {
    const a = this.app;
    if (!this.ready) { a.ui.toast('Preparando el túnel PE-3…', 'info', 1500); return; }
    this.fadeTo(() => {
      this.asegurarGPU(); this.cambiar(true);
      if (!this.avisado) { this.avisado = true; a.ui.toast('Túnel PE-3 · réplica del recorrido 360 (equipos simplificados y no operativos, rótulos genéricos)', 'info', 6500); }
    });
  }
  exit() { this.fadeTo(() => this.cambiar(false)); }
  forceExit() {                                                    // sin fundido (al ir al menú o al recorrido)
    if (!this.inside) return;
    const a = this.app, P = a.player, d = this.retorno || { pos: [49.6, 15.6, -38.4], yaw: Math.PI / 2 };
    this.inside = false; P.col = this.saved.col; P.water = this.saved.water;
    P.spawn(new THREE.Vector3(...d.pos), d.yaw, 0); a.scene.add(P.character.group); a.renderer.setScene(a.scene); a.audio?.setInterior(false);
  }
  fadeTo(fn) {
    if (this.fade) return;
    if (this.app.vr?.activo) {                                       // VR: fundido dentro del visor (la página no se ve)
      this.fade = true;
      this.app.vr.fundido(() => { fn(); this.app.expoAdapt = (this.app.expoAdapt || 1) * 0.75; }, () => { this.fade = null; });
      return;
    }
    let el = document.getElementById('fundido');
    if (!el) { el = document.createElement('div'); el.id = 'fundido'; el.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;transition:opacity .45s ease;z-index:40'; document.body.appendChild(el); }
    this.fade = true; el.style.opacity = '1';
    setTimeout(() => { fn(); this.app.expoAdapt = (this.app.expoAdapt || 1) * 0.75; setTimeout(() => { el.style.opacity = '0'; this.fade = null; }, 120); }, this.app.testMode ? 0 : 470);
  }

  // ---------------------------------------------------------------- por cuadro (sólo dentro)
  update(dt) {
    for (const pu of this.puertas) pu.update(dt);
    if (!this.inside) return;
    const p = this.app.player.pos, [x0, y0, z0, x1, y1, z1] = this.portal;
    if (!this.fade && p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1 && p.y > y0 - 0.5 && p.y < y1) this.exit();
    const reg = this.regionAt(p.x, p.y + 1, p.z);
    if (reg !== this.region && this.probes?.[reg]) { this.region = reg; this.scene.environment = this.probes[reg].tex; }
  }
  get mapPos() { return this.app.player.pos; }                     // mismas coordenadas que el mundo
  sobreMetal(p) { return !!this.metal?.some(([x0, y0, z0, x1, y1, z1]) => p.x > x0 && p.x < x1 && p.y > y0 && p.y < y1 && p.z > z0 && p.z < z1); }
  get exposicion() { return INTERIOR_EXPOSICION; }
}
