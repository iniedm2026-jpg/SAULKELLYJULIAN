// v1.6 · NICHO PC-4: ambientación ARTÍSTICA (no operativa) del foso de maquinaria de la hoja M1 oeste del muro central,
// modelada, texturizada (PBR) y horneada en Blender (BLENDER/nicho_pc4_editable.blend y _optimizado.blend). Se entra por un
// paso con peldaño desde el extremo sur de la galería PC-4. El equipo (grupo motor-depósito, gabinete, tuberías, bandeja,
// cajas) es genérico e inventado; no reproduce conexiones, controles ni distribuciones reales.
// También carga las piezas detalladas del actuador de las compuertas (barril con bridas y cabeza, vástago, fuelle, collar
// del muñón y horquilla), que gates.js usa en todas las hojas.
// Luz: el foso está cerrado (losa arriba, mamparo de acero hacia el nicho de la hoja), así que sus materiales usan sólo el
// mapa de luz horneado (difusa directa + rebotes de sus fluorescentes) y una sonda cúbica propia; el sol y el cielo del
// mundo no les llegan (no dependen de la cobertura del mapa de sombras).
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import GLB from '../../recursos/v16/nicho_pc4.glb';
import ACT from '../../recursos/v16/actuador_compuerta.glb';
import DATOS from '../../recursos/v16/nicho_pc4_datos.json';
import { prepararMaterial, INTERIOR_EXPOSICION, EMISION_SONDA } from './exploracion.js';   // EMISION_SONDA: luz real de las luminarias en la sonda
import { parcheSonda } from '../render/parche_sonda.js';

export const NICHO = DATOS;
const SLOTS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap', 'alphaMap'];

const parse = bin => new Promise((res, rej) => new GLTFLoader().parse(bin.buffer.slice(bin.byteOffset, bin.byteOffset + bin.byteLength), '', res, rej));
const materialesDe = root => { const s = new Set(); root.traverse(o => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => s.add(m)); }); return s; };

// materiales del nicho: sólo luz propia (mapa de luz + sonda con corrección de paralaje); en la arquitectura con mapa de luz
// la sonda aporta sólo el reflejo especular, con intensidad completa (render/parche_sonda.js)
const parcheNicho = (m, soloEspecular = false) => parcheSonda(m, { luzPropia: true, caja: DATOS.caja, centro: DATOS.sonda, soloEspecular });

export class NichoPC4 {
  constructor(app) { this.app = app; this.ready = false; this.emisionSonda = EMISION_SONDA; }

  async load(scene, col) {
    const [g, a] = await Promise.all([parse(GLB), parse(ACT)]);
    // imágenes compartidas con el entorno de exploración (ver herramientas/sincronizar_v16.mjs)
    const fuentes = new Map();
    for (const m of materialesDe(this.app.exploracion.root)) for (const k of SLOTS) { const t = m[k]; if (t && t.name && !fuentes.has(t.name)) fuentes.set(t.name, t.source); }
    let enlazadas = 0, faltan = [];
    const enlazar = mats => { for (const m of mats) for (const k of SLOTS) { const t = m[k]; if (!t || !t.image || t.image.width > 1) continue; const s = fuentes.get(t.name); if (s) { t.source = s; t.needsUpdate = true; enlazadas++; } else faltan.push(t.name); } };
    const k = (DATOS.lightmap?.escala || 1) * Math.PI;                             // misma calibración que el entorno
    // ---- nicho
    const root = this.root = g.scene; root.name = 'NICHO_PC4 (ambientación artística)';
    const mats = this.mats = materialesDe(root); enlazar(mats);
    for (const m of mats) { prepararMaterial(m, k); if (m.userData.arq) m.envMapIntensity = 1; parcheNicho(m, !!m.userData.arq); }
    root.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; o.userData.info = { title: 'Nicho PC-4 (ambientación)', text: 'Recinto de maquinaria representado de forma artística y no operativa (v1.6). Equipos genéricos, sin conexiones ni controles reales.' }; } });
    // en la GPU sólo con la cámara cerca (render/residencia.js); la sonda cúbica se genera cuando sus texturas ya subieron
    this.env = null; this.matsAct = []; this.scene = scene;
    scene.add(root); this.app.residencia?.registrar('nicho', mats, { raices: [root] });
    // ---- colisiones: equipos, mamparo, zapata y peldaño (las paredes, el piso y la losa son los sólidos del muro)
    for (const [x0, y0, z0, x1, y1, z1, tag, walk] of DATOS.colisionadores) col.addBox(x0, y0, z0, x1, y1, z1, tag, walk);
    col.addBox(-5.8, 16.0, -19.6, -1.6, 16.02, -15.4, 'rejilla', true);           // rejilla de piso bajo el barril (pasos metálicos)
    // ---- piezas del actuador (prototipos para gates.js)
    const am = materialesDe(a.scene); enlazar(am);
    for (const m of am) prepararMaterial(m, 1);
    this.app.residencia?.registrar('actuadores', am, { activo: true });            // 28 hojas: siempre en la GPU
    this.actuador = {};
    for (const [clave, nombre] of [['barril', 'ACT_barril'], ['vastago', 'ACT_vastago'], ['fuelle', 'ACT_fuelle'], ['collar', 'ACT_collar'], ['horquilla', 'ACT_horquilla']]) {
      const o = a.scene.getObjectByName(nombre); o.removeFromParent(); o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1);
      this.actuador[clave] = o;
    }
    this.texturas = { enlazadas, faltan };
    if (faltan.length) console.warn('[nicho PC-4] imágenes compartidas sin fuente:', faltan);
    this.ready = true;
  }

  gestionarGPU(c) {
    const R = this.app.residencia; if (!R || !this.ready) return;
    const d = Math.hypot(c.x + 3.15, c.z + 16.5);                                  // centro del nicho (en planta)
    if (d < 25 && c.y < 19.4) R.activar('nicho'); else if (d > 40 || c.y > 21) R.desactivar('nicho');   // sólo se ve desde abajo del coronamiento
    if (R.activo('nicho') && !this.env && R.pendientes('nicho') === 0) {
      this.rehacerSonda();
    }
  }
  rehacerSonda() {
    const tmp = new THREE.Scene(); tmp.add(this.root); const env = this.sonda(tmp, this.mats); this.scene.add(this.root);
    if (this.env && this.env !== env) this.env.dispose();
    this.env = env; for (const m of this.matsAct) { m.envMap = env; m.needsUpdate = true; }
  }
  sonda(tmp, mats) {
    const r = this.app.renderer.r, pm = new THREE.PMREMGenerator(r);
    const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const cam = new THREE.CubeCamera(0.05, 40, rt); cam.position.set(...DATOS.sonda); tmp.add(cam);
    const tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping;
    const dif = [...mats].filter(m => /difusor/.test(m.name || '')), e0 = dif.map(m => m.emissiveIntensity);
    for (const m of dif) m.emissiveIntensity = this.emisionSonda;
    let env = null;
    for (let pass = 0; pass < 2; pass++) {
      cam.update(r, tmp);
      const t = pm.fromCubemap(rt.texture).texture;
      for (const m of mats) { m.envMap = t; m.needsUpdate = true; }
      if (env) env.dispose(); env = t;
    }
    dif.forEach((m, i) => { m.emissiveIntensity = e0[i]; });
    r.toneMapping = tm; rt.dispose(); pm.dispose(); tmp.remove(cam);
    return env;
  }

  // materiales del actuador de la hoja cuyo barril queda dentro del nicho: misma luz que el recinto
  ajustarActuador(det) {
    for (const o of Object.values(det)) o.traverse(m => {
      if (!m.isMesh) return;
      m.material = m.material.clone(); parcheNicho(m.material); m.material.envMap = this.env; m.castShadow = false; m.receiveShadow = false;
      this.matsAct.push(m.material);
    });
    this.app.residencia?.registrar('actuadores', this.matsAct);
  }
  get exposicion() { return INTERIOR_EXPOSICION; }                                // main.js adapta la exposición poco a poco
  // ¿el punto está dentro del nicho? (caja del recinto)
  dentro(p) { const [x0, x1, y0, y1, z0, z1] = DATOS.caja; return p.x > x0 && p.x < x1 && p.y > y0 - 0.5 && p.y < y1 && p.z > z0 && p.z < z1; }
}
