// VISOR CAMINABLE DE FASES (PE-3) · revisión a escala humana de un modelo de Blender ANTES de integrarlo al juego.
// Usa el mismo controlador del jugador (física, escalones, techo, cámaras 1.ª/3.ª persona), el mismo mundo de colisiones,
// la misma puerta interactiva y el mismo tratamiento de materiales (mapa de luz, sondas con corrección de paralaje) que el
// juego, pero en una página aparte: el interior del juego no se modifica.
// El modelo y sus datos se incrustan al compilar (herramientas/construir_visor.mjs): 'fase:glb' y 'fase:datos'.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import GLB from 'fase:glb';
import DATOS from 'fase:datos';
import { Renderer } from '../render/renderer.js';
import { Input } from '../core/input.js';
import { Player } from '../player/player.js';
import { CollisionWorld } from '../sim/collision.js';
import { PuertaInteractiva } from '../sim/puertas.js';
import { prepararMaterial, INTERIOR_EXPOSICION, EMISION_SONDA } from '../render/materiales_blender.js';
import { parcheSonda } from '../render/parche_sonda.js';
import { TIMES } from '../world/sky.js';

const $ = id => document.getElementById(id);
const hud = $('hud'), aviso = $('aviso'), estado = $('estado'), carga = $('carga');

async function iniciar() {
  const renderer = new Renderer(document.body);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x8a99ad);
  const camera = new THREE.PerspectiveCamera(70, innerWidth / innerHeight, 0.05, 400);
  renderer.apply({ resolution: 1, shadows: 'off', shadowSize: 1024, post: true, bloom: true }, scene, camera, null);
  renderer.r.toneMappingExposure = TIMES['mañana'].exposure * INTERIOR_EXPOSICION;
  addEventListener('resize', () => renderer.resize());
  const input = new Input(renderer.dom);
  // ---- modelo
  const buf = GLB.buffer.slice(GLB.byteOffset, GLB.byteOffset + GLB.byteLength);
  const gltf = await new Promise((res, rej) => new GLTFLoader().parse(buf, '', res, rej));
  const root = gltf.scene; scene.add(root);
  const k = (DATOS.lightmap?.escala || 1) * Math.PI, mats = new Set();
  root.traverse(o => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => mats.add(m)); });
  for (const m of mats) prepararMaterial(m, k);
  // ---- colisiones (mundo propio, sin relieve natural)
  const col = new CollisionWorld({ noTerrain: true });
  for (const [x0, y0, z0, x1, y1, z1, tag, walk] of DATOS.colisionadores) col.addBox(x0, y0, z0, x1, y1, z1, tag, walk);
  for (const o of DATOS.orientados || []) col.addOBB({ ...o });
  // ---- sondas por recinto (dos pasadas) con la luz real de las luminarias y corrección de paralaje en los objetos
  const r = renderer.r, pm = new THREE.PMREMGenerator(r);
  const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const cube = new THREE.CubeCamera(0.05, 80, rt), sondas = {};
  const dif = [...mats].filter(m => /difusor/.test(m.name || '')), e0 = dif.map(m => m.emissiveIntensity);
  const region = (x, y, z) => { let best = null; for (const [n, s] of Object.entries(DATOS.sondas)) { const [x0, x1, y0, y1, z0, z1] = s.caja; if (x >= x0 - 0.3 && x <= x1 + 0.3 && y >= y0 - 0.5 && y <= y1 + 0.5 && z >= z0 - 0.3 && z <= z1 + 0.3) { const v = (x1 - x0) * (y1 - y0) * (z1 - z0); if (!best || v < best[1]) best = [n, v]; } } return best ? best[0] : null; };
  const tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping; dif.forEach(m => { m.emissiveIntensity = EMISION_SONDA; });
  const cache = new Map(), box = new THREE.Box3(), c = new THREE.Vector3();
  for (let pass = 0; pass < 2; pass++) {
    for (const [n, s] of Object.entries(DATOS.sondas)) { cube.position.set(...s.pos); cube.update(r, scene); if (sondas[n]) sondas[n].dispose(); sondas[n] = pm.fromCubemap(rt.texture).texture; }
    root.traverse(o => {
      if (!o.isMesh) return;
      const base = o.userData.base || (o.userData.base = o.material);
      let reg = 'B_Galeria_vigas';
      if (!base.userData.arq) { box.setFromObject(o); box.getCenter(c); reg = region(c.x, c.y, c.z) || reg; }
      const key = base.uuid + '|' + reg; let m = cache.get(key);
      if (!m) { m = [...cache.values()].includes(base) ? base.clone() : base; cache.set(key, m); if (!base.userData.arq) parcheSonda(m, { caja: DATOS.sondas[reg].caja, centro: DATOS.sondas[reg].pos }); }
      m.envMap = sondas[reg]; m.needsUpdate = true; o.material = m;
    });
  }
  dif.forEach((m, i) => { m.emissiveIntensity = e0[i]; }); r.toneMapping = tm; rt.dispose(); pm.dispose();
  // ---- jugador y puerta
  const water = { levelAt: () => -1e9 };
  const player = new Player(scene, camera, col, water);
  const { pos, yaw } = DATOS.llegada; player.spawn(new THREE.Vector3(...pos), yaw, 0); player.lastSafe.copy(player.pos);
  const puertas = Object.entries(DATOS.puertas).map(([nombre, p]) => new PuertaInteractiva({ nombre, pivot: root.getObjectByName(nombre + '_pivote'), col, eje: p.eje, normal: p.normal, ancho: p.ancho, abierta: !!p.abierta }));
  // ---- colisionadores visibles (tecla K)
  const vis = new THREE.Group(); vis.visible = false; scene.add(vis);
  const lm = new THREE.LineBasicMaterial({ color: 0xff3b30 }), lw = new THREE.LineBasicMaterial({ color: 0x30d158 });
  for (const [x0, y0, z0, x1, y1, z1, tag, walk] of DATOS.colisionadores) { const g = new THREE.EdgesGeometry(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0)); const l = new THREE.LineSegments(g, walk ? lw : lm); l.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); vis.add(l); }
  // ---- bucle
  let last = performance.now(), fpsAcc = 0, fpsN = 0, fps = 0, objetivo = null, regActual = null;
  const cd = new THREE.Vector3();
  const V = window.__visor = { THREE, scene, camera, renderer, player, col, puertas, input, datos: DATOS, vis, objetivo: () => objetivo, listo: true };
  renderer.dom.addEventListener('click', () => { if (!input.locked) input.lock(); });
  addEventListener('keydown', e => {
    if (e.code === 'KeyE' && !e.repeat && objetivo) { const msg = objetivo.alternar(player.pos, performance.now() / 1000); if (msg) { aviso.textContent = msg; } }
    if (e.code === 'KeyK') vis.visible = !vis.visible;
    if (e.code === 'KeyC') player.setMode(player.mode === 'fp' ? 'tp' : 'fp');
    if (e.code === 'KeyR') { player.spawn(new THREE.Vector3(...pos), yaw, 0); }
  });
  carga.remove();
  renderer.r.setAnimationLoop(() => {
    const now = performance.now(), dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (!V.pausado) player.update(dt, input, input.locked || V.forzarActivo === true, true);
    for (const p of puertas) p.update(dt);
    camera.getWorldDirection(cd);
    objetivo = puertas.find(p => p.alcance(player.pos, camera.position, cd)) || null;
    aviso.innerHTML = objetivo ? `<kbd>E</kbd> ${objetivo.rotulo()}` : '';
    aviso.style.display = objetivo ? 'block' : 'none';
    input.endFrame();
    renderer.render();
    fpsAcc += dt; fpsN++; if (fpsAcc > 0.5) { fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }
    const p = player.pos, rg = region(p.x, p.y + 1, p.z) || 'Vestibulo_PE3';
    if (rg !== regActual && sondas[rg]) { regActual = rg; scene.environment = sondas[rg]; }   // como en el juego: el personaje se ilumina con la sonda del recinto
    estado.textContent = `x ${p.x.toFixed(2)}  y ${p.y.toFixed(2)}  z ${p.z.toFixed(2)}  ·  ${region(p.x, p.y + 1, p.z) || 'exterior'}  ·  ${fps.toFixed(0)} FPS`;
  });
}
iniciar().catch(e => { carga.textContent = 'Error al cargar el modelo: ' + e.message; console.error(e); });
