/* Vista 3D: escena, cámara orbital, selección por clic, resaltado, visibilidad, rayos X, explosión y planos de las
   vistas dibujados en el espacio. Unidades: milímetros, Y hacia arriba.
   Cada malla pertenece a un elemento del proyecto (pieza o conjunto). Para los modelos importados, la instancia más
   específica gana (la del elemento más profundo del árbol), como en el catálogo del simulador del pasamanos. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { ViewHelper } from 'three/addons/helpers/ViewHelper.js';
import { crearEmisor, clamp } from './util.js';
import { construirGeometria, marcoVista } from './geometria.js';

export const V3 = crearEmisor();
let renderer, escena, camara, controles, ayudaVista, contenedor, lienzo;
let raiz, gModelos, gTrazos, gPlanos, rejilla;
let sucio = true, animacion = null;
const modelos = new Map();          // modeloId → { envoltura (Group), objeto, refs: Map(ref → Object3D) }
const trazos = new Map();           // elementoId → Mesh
let mallaAInfo = new Map();         // Mesh → { elementoId, instancia }
let elementoAMallas = new Map();    // elementoId → [{ malla, instancia }]  (solo propias)
let pickables = [];
const opciones = { rayosX: false, explosion: 0, planos3d: false, rejilla: true, aristas: true };
let resaltadas = new Set();
const xrayOrig = new Map();
let aislado = null;                  // Set de mallas visibles al aislar
let estadoVisible = () => true;     // (elementoId) → visible efectivo; lo define la aplicación
let profundidadElemento = () => 0;  // (elementoId) → profundidad en el árbol

export function iniciar(cont) {
  contenedor = cont;
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.0;
  lienzo = renderer.domElement; lienzo.className = 'p3d-lienzo3d'; lienzo.setAttribute('aria-label', 'Modelo 3D. Arrastra para girar, rueda para acercar, botón derecho para desplazar, clic para seleccionar una pieza.');
  lienzo.tabIndex = 0;
  cont.append(lienzo);
  escena = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  escena.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  escena.environmentIntensity = 0.85;
  const sol = new THREE.DirectionalLight(0xffffff, 1.6); sol.position.set(0.6, 1, 0.45); escena.add(sol);
  escena.add(new THREE.HemisphereLight(0xdfe9f2, 0x3d4a52, 0.6));
  camara = new THREE.PerspectiveCamera(40, 1, 1, 1e6);
  camara.position.set(1500, 1100, 1800);
  controles = new OrbitControls(camara, lienzo);
  controles.enableDamping = true; controles.dampingFactor = 0.12; controles.screenSpacePanning = true;
  controles.addEventListener('change', () => { sucio = true; });
  controles.addEventListener('start', () => { animacion = null; });
  raiz = new THREE.Group(); raiz.name = 'p3d-raiz'; escena.add(raiz);
  gModelos = new THREE.Group(); gModelos.name = 'modelos';
  gTrazos = new THREE.Group(); gTrazos.name = 'piezas-trazadas';
  gPlanos = new THREE.Group(); gPlanos.name = 'planos-en-3d'; gPlanos.visible = false;
  raiz.add(gModelos, gTrazos); escena.add(gPlanos);
  rejilla = new THREE.GridHelper(4000, 40, 0x51636e, 0x8796a0); rejilla.material.transparent = true; rejilla.material.opacity = 0.45; rejilla.material.depthWrite = false; rejilla.renderOrder = -1;
  escena.add(rejilla);
  ayudaVista = new ViewHelper(camara, lienzo);
  ayudaVista.setLabels('X', 'Y', 'Z');
  new ResizeObserver(redimensionar).observe(cont);
  redimensionar();
  instalarPuntero();
  const reloj = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    const dt = reloj.getDelta();
    if (animacion) { animarCamara(); sucio = true; }
    if (controles.update()) sucio = true;
    if (ayudaVista.animating) { ayudaVista.update(dt); sucio = true; }
    if (!sucio) return;
    sucio = false;
    ajustarPlanos();
    renderer.autoClear = true;
    renderer.render(escena, camara);
    renderer.autoClear = false;
    ayudaVista.center.copy(controles.target);
    ayudaVista.render(renderer);
  });
  return { renderer, escena, camara, controles };
}
export const pedirRender = () => { sucio = true; };
export const internos = () => ({ THREE, renderer, escena, camara, controles, raiz, gModelos, gTrazos, gPlanos, modelos, trazos, mallaAInfo, elementoAMallas });
export function configurar({ visible, profundidad }) { if (visible) estadoVisible = visible; if (profundidad) profundidadElemento = profundidad; }

function redimensionar() {
  const w = Math.max(10, contenedor.clientWidth), hh = Math.max(10, contenedor.clientHeight);
  renderer.setSize(w, hh, false); lienzo.style.width = w + 'px'; lienzo.style.height = hh + 'px';
  camara.aspect = w / hh; camara.updateProjectionMatrix(); sucio = true;
}
function ajustarPlanos() {
  // plano cercano y lejano según la distancia al objetivo (evita parpadeos con modelos en mm de muchos metros)
  const d = camara.position.distanceTo(controles.target);
  const tam = tamEscena();
  const near = clamp(d / 800, 0.05, 1000), far = Math.max(d * 40, tam * 20, 1000);
  if (Math.abs(near - camara.near) / camara.near > 0.05 || Math.abs(far - camara.far) / camara.far > 0.05) { camara.near = near; camara.far = far; camara.updateProjectionMatrix(); }
}
let cacheTam = { t: 0, v: 3000 };
function tamEscena() {
  const ahora = performance.now(); if (ahora - cacheTam.t < 1000) return cacheTam.v;
  const b = cajaContenido(); cacheTam = { t: ahora, v: b.isEmpty() ? 3000 : b.getSize(new THREE.Vector3()).length() }; return cacheTam.v;
}

// ---------------------------------------------------------------- puntero: clic selecciona, doble clic enfoca
function instalarPuntero() {
  let abajo = null;
  lienzo.addEventListener('pointerdown', e => { abajo = { x: e.clientX, y: e.clientY, b: e.button, t: performance.now() }; lienzo.focus({ preventScroll: true }); });
  lienzo.addEventListener('pointerup', e => {
    if (!abajo || e.button !== 0 || abajo.b !== 0) { abajo = null; return; }
    const mov = Math.hypot(e.clientX - abajo.x, e.clientY - abajo.y); abajo = null;
    if (mov > 5) return;
    if (ayudaVista.handleClick(e)) { sucio = true; return; }
    const r = elegir(e.clientX, e.clientY);
    V3.emit('clic', r, e);
  });
  lienzo.addEventListener('dblclick', e => { const r = elegir(e.clientX, e.clientY); if (r) V3.emit('dobleclic', r, e); });
  lienzo.addEventListener('contextmenu', e => e.preventDefault());
}
const rayo = new THREE.Raycaster();
export function elegir(cx, cy) {
  const r = lienzo.getBoundingClientRect();
  const p = new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
  rayo.setFromCamera(p, camara);
  const vis = pickables.filter(m => esVisible(m));
  const hits = rayo.intersectObjects(vis, false);
  for (const h of hits) {
    const info = mallaAInfo.get(h.object);
    if (info) return { elementoId: info.elementoId, instancia: info.instancia, punto: h.point.toArray(), malla: h.object };
  }
  return null;
}
function esVisible(o) { for (let x = o; x; x = x.parent) if (!x.visible) return false; return true; }

// ---------------------------------------------------------------- modelos importados
export function agregarModelo(modelo, objeto, refs) {
  quitarModelo(modelo.id);
  const env = new THREE.Group(); env.name = 'modelo:' + modelo.nombre; env.add(objeto);
  gModelos.add(env);
  modelos.set(modelo.id, { envoltura: env, objeto, refs });
  objeto.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; if (o.geometry && !o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); } });
  transformarModelo(modelo);
}
export function transformarModelo(modelo) {
  const m = modelos.get(modelo.id); if (!m) return;
  const s = modelo.escala || 1, r = (modelo.rotacion || [0, 0, 0]).map(g => g * Math.PI / 180);
  m.envoltura.scale.setScalar(s);
  m.envoltura.rotation.set(r[0], r[1], r[2]);
  m.envoltura.position.fromArray(modelo.posicion || [0, 0, 0]);
  m.envoltura.visible = modelo.visible !== false;
  m.envoltura.updateMatrixWorld(true);
  basesExplosion = null; aplicarExplosion(); sucio = true; cacheTam.t = 0;
}
export function quitarModelo(id) {
  const m = modelos.get(id); if (!m) return;
  gModelos.remove(m.envoltura);
  m.envoltura.traverse(o => { if (o.isMesh) { o.geometry && o.geometry.dispose(); } });
  modelos.delete(id); sucio = true;
}
export function objetoModelo(id) { const m = modelos.get(id); return m ? m.envoltura : null; }
export function cajaModelo(id) { const m = modelos.get(id); return m ? new THREE.Box3().setFromObject(m.envoltura) : new THREE.Box3(); }

// ---------------------------------------------------------------- piezas trazadas
const matTrazo = new Map();
function materialTrazo(color) {
  const c = color || '#8aa4b2';
  if (!matTrazo.has(c)) matTrazo.set(c, new THREE.MeshStandardMaterial({ color: c, metalness: 0.35, roughness: 0.55 }));
  return matTrazo.get(c);
}
export function construirTrazo(elemento, vista) {
  quitarTrazo(elemento.id);
  if (!elemento.trazo || !vista) return null;
  let r = null;
  try { r = construirGeometria(vista, elemento.trazo); } catch (e) { console.warn('[p3d] geometría', elemento.id, e); }
  if (!r) return null;
  const malla = new THREE.Mesh(r.geometria, materialTrazo(elemento.color));
  malla.name = (elemento.codigo ? elemento.codigo + ' ' : '') + (elemento.nombre || 'pieza');
  malla.matrixAutoUpdate = true;
  r.matriz.decompose(malla.position, malla.quaternion, malla.scale);
  malla.userData.p3d = { elementoId: elemento.id, codigo: elemento.codigo || '', nombre: elemento.nombre || '' };
  const aristas = new THREE.LineSegments(new THREE.EdgesGeometry(r.geometria, 28), new THREE.LineBasicMaterial({ color: 0x1d2a31, transparent: true, opacity: 0.55 }));
  aristas.raycast = () => {}; aristas.name = 'aristas'; aristas.visible = opciones.aristas;
  malla.add(aristas);
  gTrazos.add(malla); trazos.set(elemento.id, malla);
  basesExplosion = null; sucio = true; cacheTam.t = 0;
  return malla;
}
export function colorTrazo(id, color) { const m = trazos.get(id); if (m) { if (m.userData.__matOrig) m.userData.__matOrig = materialTrazo(color); else m.material = materialTrazo(color); sucio = true; } }
export function quitarTrazo(id) {
  const m = trazos.get(id); if (!m) return;
  gTrazos.remove(m); m.geometry.dispose(); m.children.forEach(c => c.geometry && c.geometry.dispose());
  trazos.delete(id); resaltadas.delete(m); sucio = true;
}
export function limpiarTodo() {
  for (const id of [...modelos.keys()]) quitarModelo(id);
  for (const id of [...trazos.keys()]) quitarTrazo(id);
  limpiarPlanos3D(); resaltadas.clear(); mallasSel = []; actualizarCajaSel(); aislado = null; mallaAInfo = new Map(); elementoAMallas = new Map(); pickables = []; sucio = true;
}

// ---------------------------------------------------------------- índice malla ↔ elemento
// elementos: lista de { id, instancias:[{modeloId, nodo}] } ; las piezas trazadas se enlazan por su id
export function reindexar(elementos) {
  mallaAInfo = new Map(); elementoAMallas = new Map();
  const dueño = new Map();     // malla → { elementoId, instancia, prof, profObj }
  for (const e of elementos) {
    for (const inst of e.instancias || []) {
      const m = modelos.get(inst.modeloId); if (!m) continue;
      const obj = m.refs.get(inst.nodo); if (!obj) continue;
      let profObj = 0; for (let x = obj; x; x = x.parent) profObj++;
      const prof = profundidadElemento(e.id);
      obj.traverse(o => {
        if (!o.isMesh) return;
        const prev = dueño.get(o);
        if (!prev || prof > prev.prof || (prof === prev.prof && profObj > prev.profObj)) dueño.set(o, { elementoId: e.id, instancia: inst, prof, profObj });
      });
    }
  }
  for (const [malla, d] of dueño) { mallaAInfo.set(malla, { elementoId: d.elementoId, instancia: d.instancia }); }
  for (const [id, malla] of trazos) mallaAInfo.set(malla, { elementoId: id, instancia: null });
  for (const [malla, info] of mallaAInfo) {
    if (!elementoAMallas.has(info.elementoId)) elementoAMallas.set(info.elementoId, []);
    elementoAMallas.get(info.elementoId).push({ malla, instancia: info.instancia });
  }
  pickables = [...mallaAInfo.keys()];
  // mallas de modelos que no pertenecen a ningún elemento: se ven, pero no se pueden elegir
  basesExplosion = null;
  aplicarVisibilidad();
}
export const mallasDe = id => (elementoAMallas.get(id) || []).map(x => x.malla);
export function estadisticas() {
  let tri = 0, mallas = 0;
  raiz.traverse(o => { if (o.isMesh && o.geometry) { mallas++; const g = o.geometry; tri += (g.index ? g.index.count : g.attributes.position.count) / 3; } });
  return { triangulos: Math.round(tri), mallas, elegibles: pickables.length };
}

// ---------------------------------------------------------------- visibilidad
export function aplicarVisibilidad() {
  for (const [malla, info] of mallaAInfo) {
    let v = estadoVisible(info.elementoId);
    if (aislado && !aislado.has(malla)) v = false;
    malla.visible = v;
  }
  if (mallasSel.length) actualizarCajaSel();
  sucio = true;
}
export function aislar(mallas) { aislado = mallas && mallas.length ? new Set(mallas) : null; aplicarVisibilidad(); }
export const estaAislado = () => !!aislado;

// ---------------------------------------------------------------- resaltado de la selección
const NARANJA = new THREE.Color('#ff6a1a');
function materialResaltado(mat, fuerza) {
  const m = mat.clone();
  const o = xrayOrig.get(mat); if (o) { m.transparent = o.transparent; m.opacity = o.opacity; m.depthWrite = o.depthWrite; }
  if (m.emissive) { m.emissive = NARANJA.clone(); m.emissiveIntensity = fuerza > 0.5 ? 0.62 : 0.28; }
  if (m.color) m.color = m.color.clone().lerp(NARANJA, fuerza > 0.5 ? 0.35 : 0.15);
  m.userData.__resaltado = true;
  return m;
}
function restaurarMalla(malla) {
  if (malla.userData.__matOrig) {
    const nuevo = malla.material;
    (Array.isArray(nuevo) ? nuevo : [nuevo]).forEach(x => x.dispose());
    malla.material = malla.userData.__matOrig; delete malla.userData.__matOrig;
  }
  const ar = malla.getObjectByName('p3d-aristas-sel'); if (ar) { malla.remove(ar); ar.geometry.dispose(); }
}
// fuertes: mallas de la instancia elegida (o de todo el elemento); suaves: las otras instancias del mismo elemento
export function resaltar(fuertes = [], suaves = []) {
  for (const m of resaltadas) restaurarMalla(m);
  resaltadas = new Set();
  const aplicar = (malla, fuerza) => {
    if (resaltadas.has(malla)) return;
    malla.userData.__matOrig = malla.material;
    malla.material = Array.isArray(malla.material) ? malla.material.map(x => materialResaltado(x, fuerza)) : materialResaltado(malla.material, fuerza);
    if (fuerza > 0.5 && malla.geometry) {
      const g = malla.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3;
      if (n < 250000) {
        const ar = new THREE.LineSegments(new THREE.EdgesGeometry(g, 30), new THREE.LineBasicMaterial({ color: 0xff4d0d, transparent: true, opacity: 0.9, depthTest: true }));
        ar.name = 'p3d-aristas-sel'; ar.raycast = () => {}; ar.renderOrder = 2; malla.add(ar);
      }
    }
    resaltadas.add(malla);
  };
  fuertes.forEach(m => aplicar(m, 1)); suaves.forEach(m => aplicar(m, 0.3));
  mallasSel = fuertes.slice();
  actualizarCajaSel();
  aplicarRayosX(); sucio = true;
}
// recuadro naranja alrededor de la selección (visible a través de las demás piezas) cuando es pequeña frente al modelo
let mallasSel = [], cajaSel = null;
function actualizarCajaSel() {
  if (cajaSel) { escena.remove(cajaSel); cajaSel.geometry.dispose(); cajaSel = null; }
  const vis = mallasSel.filter(esVisible);
  if (!vis.length) return;
  const b = cajaDe(vis), total = cajaContenido(true);
  if (b.isEmpty() || total.isEmpty()) return;
  const t = b.getSize(new THREE.Vector3()).length(), T = total.getSize(new THREE.Vector3()).length();
  if (t > T * 0.35) return;
  b.expandByScalar(Math.max(t * 0.06, T * 0.004));
  cajaSel = new THREE.Box3Helper(b, 0xff5a1f);
  cajaSel.material.depthTest = false; cajaSel.material.transparent = true; cajaSel.material.opacity = 0.9; cajaSel.renderOrder = 5;
  cajaSel.raycast = () => {}; cajaSel.name = 'p3d-caja-seleccion';
  escena.add(cajaSel);
}
// ¿se ve el centro de estas mallas en la vista actual?
export function enPantalla(mallas) {
  const vis = mallas.filter(esVisible); if (!vis.length) return false;
  const c = cajaDe(vis).getCenter(new THREE.Vector3()).project(camara);
  return c.z < 1 && Math.abs(c.x) < 0.92 && Math.abs(c.y) < 0.92;
}

// ---------------------------------------------------------------- rayos X
function materialesEscena() { const s = new Set(); raiz.traverse(o => { if (o.isMesh && o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => { if (!m.userData.__resaltado) s.add(m); }); }); return s; }
function aplicarRayosX() {
  const activo = opciones.rayosX && resaltadas.size > 0;
  for (const [m, o] of xrayOrig) { m.transparent = o.transparent; m.opacity = o.opacity; m.depthWrite = o.depthWrite; m.needsUpdate = true; }
  xrayOrig.clear();
  if (!activo) return;
  for (const m of materialesEscena()) {
    xrayOrig.set(m, { transparent: m.transparent, opacity: m.opacity, depthWrite: m.depthWrite });
    m.transparent = true; m.opacity = 0.12; m.depthWrite = false; m.needsUpdate = true;
  }
}
export function rayosX(v) { opciones.rayosX = v; aplicarRayosX(); sucio = true; }

// ---------------------------------------------------------------- explosión
let basesExplosion = null;
function prepararExplosion() {
  basesExplosion = new Map();
  const centro = cajaContenido().getCenter(new THREE.Vector3());
  for (const malla of mallaAInfo.keys()) {
    if (!malla.parent) continue;
    const pos = malla.userData.__posBase || malla.position.clone();
    malla.userData.__posBase = pos;
    malla.position.copy(pos); malla.updateMatrixWorld(true);
    const c = new THREE.Box3().setFromObject(malla).getCenter(new THREE.Vector3());
    const dirMundo = c.sub(centro);
    // dirección en el sistema del padre
    const inv = new THREE.Matrix4().copy(malla.parent.matrixWorld).invert();
    const a = new THREE.Vector3().applyMatrix4(inv), b = dirMundo.clone().applyMatrix4(inv);
    basesExplosion.set(malla, { pos, dir: b.sub(a) });
  }
}
function aplicarExplosion() {
  if (!opciones.explosion) {
    if (basesExplosion) for (const [m, b] of basesExplosion) m.position.copy(b.pos);
    if (mallasSel.length) actualizarCajaSel();
    sucio = true; return;
  }
  if (!basesExplosion) prepararExplosion();
  const f = opciones.explosion * 1.6;
  for (const [m, b] of basesExplosion) m.position.copy(b.pos).addScaledVector(b.dir, f);
  if (mallasSel.length) actualizarCajaSel();
  sucio = true;
}
export function explosion(f) {
  if (!f && basesExplosion) { for (const [m, b] of basesExplosion) m.position.copy(b.pos); }
  opciones.explosion = f; if (f && !basesExplosion) prepararExplosion();
  aplicarExplosion();
}

// ---------------------------------------------------------------- cámara
export function cajaContenido(soloVisibles = false) {
  const b = new THREE.Box3();
  raiz.updateMatrixWorld(true);
  raiz.traverse(o => {
    if (!o.isMesh || !o.geometry || o.name === 'aristas') return;
    if (soloVisibles && !esVisible(o)) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));
  });
  return b;
}
export function cajaDe(mallas) {
  const b = new THREE.Box3();
  for (const o of mallas) { o.updateMatrixWorld(true); if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)); }
  return b;
}
function animarCamara() {
  const a = animacion, t = clamp((performance.now() - a.t0) / a.dur, 0, 1), k = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  camara.position.lerpVectors(a.p0, a.p1, k); controles.target.lerpVectors(a.o0, a.o1, k);
  if (a.up0) camara.up.lerpVectors(a.up0, a.up1, k).normalize();
  if (t >= 1) animacion = null;
}
export function irA(pos, obj, dur = 450, up = null) {
  animacion = { p0: camara.position.clone(), p1: pos.clone(), o0: controles.target.clone(), o1: obj.clone(), t0: performance.now(), dur: Math.max(1, dur), up0: up ? camara.up.clone() : null, up1: up };
  if (dur <= 1) animarCamara();
  sucio = true;
}
export function encuadrar(caja, dir = null, dur = 450) {
  if (!caja || caja.isEmpty()) caja = cajaContenido(true);
  if (caja.isEmpty()) caja = new THREE.Box3(new THREE.Vector3(-1000, 0, -1000), new THREE.Vector3(1000, 1000, 1000));
  const c = caja.getCenter(new THREE.Vector3()), r = Math.max(caja.getSize(new THREE.Vector3()).length() / 2, 5);
  const d = (dir ? dir.clone() : camara.position.clone().sub(controles.target)).normalize();
  if (!isFinite(d.x) || d.lengthSq() < 0.5) d.set(1, 0.7, 1.2).normalize();
  const fov = camara.fov * Math.PI / 180, dist = r / Math.sin(Math.min(fov, fov * camara.aspect) / 2) * 1.05;
  irA(c.clone().addScaledVector(d, dist), c, dur);
}
const DIRS = { iso: [1, 0.75, 1.15], planta: [0, 1, 0.0001], frontal: [0, 0, 1], posterior: [0, 0, -1], derecha: [1, 0, 0], izquierda: [-1, 0, 0], inferior: [0, -1, 0.0001] };
export function vistaPredefinida(nombre) {
  const d = new THREE.Vector3(...(DIRS[nombre] || DIRS.iso));
  encuadrar(cajaContenido(true), d);
}
export function estadoCamara() { return { pos: camara.position.toArray(), obj: controles.target.toArray() }; }
export function ponerCamara(c) { if (!c) return; animacion = null; camara.position.fromArray(c.pos); controles.target.fromArray(c.obj); controles.update(); sucio = true; }

// ---------------------------------------------------------------- rejilla y suelo
export function actualizarRejilla() {
  const b = cajaContenido();
  escena.remove(rejilla); rejilla.geometry.dispose();
  let tam = 4000, y = 0, cx = 0, cz = 0;
  if (!b.isEmpty()) {
    const s = b.getSize(new THREE.Vector3()); tam = Math.max(s.x, s.z) * 1.6 || 4000; y = b.min.y; cx = (b.min.x + b.max.x) / 2; cz = (b.min.z + b.max.z) / 2;
  }
  const paso = Math.pow(10, Math.floor(Math.log10(tam / 10)));
  const n = Math.min(400, Math.ceil(tam / paso)); tam = n * paso;
  rejilla = new THREE.GridHelper(tam, n, 0x51636e, 0x8796a0); rejilla.material.transparent = true; rejilla.material.opacity = 0.4; rejilla.material.depthWrite = false; rejilla.renderOrder = -1;
  rejilla.position.set(Math.round(cx / paso) * paso, y - 0.5, Math.round(cz / paso) * paso); rejilla.visible = opciones.rejilla;
  rejilla.userData.paso = paso;
  escena.add(rejilla); sucio = true;
  return paso;
}
export function verRejilla(v) { opciones.rejilla = v; rejilla.visible = v; sucio = true; }
export function verAristas(v) { opciones.aristas = v; for (const m of trazos.values()) { const a = m.getObjectByName('aristas'); if (a) a.visible = v; } sucio = true; }

// ---------------------------------------------------------------- planos de las vistas en el espacio
// crearImagen(vista) → Promise<canvas> con la zona de la vista (fondo transparente). Cada plano se coloca en el plano de su
// vista, detrás del modelo según la dirección del observador (como las caras de una caja de proyección).
const planos3d = new Map();   // vistaId → Mesh
export function limpiarPlanos3D() { for (const m of planos3d.values()) { gPlanos.remove(m); m.geometry.dispose(); m.material.map && m.material.map.dispose(); m.material.dispose(); } planos3d.clear(); sucio = true; }
export async function construirPlanos3D(vistas, crearImagen) {
  limpiarPlanos3D();
  const caja = cajaContenido();
  for (const v of vistas) {
    const marco = marcoVista(v); if (!marco || marco.ancho <= 0 || marco.alto <= 0) continue;
    let lienzo2d; try { lienzo2d = await crearImagen(v); } catch (e) { console.warn('[p3d] plano 3D', e); continue; }
    if (!lienzo2d) continue;
    const tex = new THREE.CanvasTexture(lienzo2d); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false });
    const malla = new THREE.Mesh(new THREE.PlaneGeometry(marco.ancho, marco.alto), mat);
    marco.matriz.decompose(malla.position, malla.quaternion, malla.scale);
    // detrás del modelo, visto desde la vista
    let w = 0;
    if (!caja.isEmpty()) {
      const O = malla.position.clone(); let min = Infinity;
      for (const x of [caja.min.x, caja.max.x]) for (const y of [caja.min.y, caja.max.y]) for (const z of [caja.min.z, caja.max.z]) min = Math.min(min, new THREE.Vector3(x, y, z).sub(O).dot(marco.D));
      w = Math.min(0, min) - caja.getSize(new THREE.Vector3()).length() * 0.04;
    }
    malla.position.addScaledVector(marco.D, w);
    malla.raycast = () => {}; malla.renderOrder = -2; malla.name = 'plano:' + v.nombre;
    gPlanos.add(malla); planos3d.set(v.id, malla);
  }
  sucio = true;
}
export function verPlanos3D(v) { opciones.planos3d = v; gPlanos.visible = v; sucio = true; }

// ---------------------------------------------------------------- utilidades para pruebas y exportación
export function aPantalla(punto) {
  const r = lienzo.getBoundingClientRect(), p = new THREE.Vector3(...punto).project(camara);
  return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height];
}
export function centroElemento(id) { const ms = mallasDe(id).filter(esVisible); if (!ms.length) return null; return cajaDe(ms).getCenter(new THREE.Vector3()).toArray(); }
export function raizExportable() { return raiz; }
export const lienzo3d = () => lienzo;
