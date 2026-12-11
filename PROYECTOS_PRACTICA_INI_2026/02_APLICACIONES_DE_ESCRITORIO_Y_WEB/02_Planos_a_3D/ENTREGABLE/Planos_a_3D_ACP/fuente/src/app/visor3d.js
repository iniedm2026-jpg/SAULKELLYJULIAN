// Visor 3D (panel izquierdo): muestra el sólido reconstruido, permite girarlo, elegir caras y resaltarlas.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const COL_PIEZA = 0x9fb4c2, COL_SEL = 0xff6a1a, COL_SOBRE = 0x4fb3e8;

export class Visor3D {
  constructor(contenedor, { alElegir, alPasar } = {}) {
    this.el = contenedor;
    this.alElegir = alElegir || (() => { }); this.alPasar = alPasar || (() => { });
    const r = this.render = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
    contenedor.appendChild(r.domElement);
    this.escena = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(r);
    this.escena.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.camara = new THREE.PerspectiveCamera(35, 1, 0.01, 1e6);
    this.camara.up.set(0, 0, 1);
    this.controles = new OrbitControls(this.camara, r.domElement);
    this.controles.enableDamping = true; this.controles.dampingFactor = 0.12;
    this.controles.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
    const luz = new THREE.DirectionalLight(0xffffff, 1.6); luz.position.set(3, -4, 6); this.escena.add(luz);
    this.luz = luz;
    this.escena.add(new THREE.HemisphereLight(0xdfe9f0, 0x2a3a44, 0.6));
    this.grupo = new THREE.Group(); this.escena.add(this.grupo);
    this.material = new THREE.MeshStandardMaterial({ color: COL_PIEZA, metalness: 0.35, roughness: 0.45, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
    this.matSel = new THREE.MeshStandardMaterial({ color: COL_SEL, emissive: 0x7a2600, metalness: 0.1, roughness: 0.5, side: THREE.DoubleSide, depthTest: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
    this.matSobre = new THREE.MeshStandardMaterial({ color: COL_SOBRE, emissive: 0x0d3550, metalness: 0.1, roughness: 0.5, side: THREE.DoubleSide, transparent: true, opacity: 0.75, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    this.matAristas = new THREE.LineBasicMaterial({ color: 0x14212a, transparent: true, opacity: 0.85 });
    this.rayosX = false; this.verAristas = true; this.verPlanos = false;
    this.ray = new THREE.Raycaster();
    this._eventos();
    new ResizeObserver(() => this._tam()).observe(contenedor);
    this._tam();
    const bucle = () => { this._raf = requestAnimationFrame(bucle); this.controles.update(); this._render(); };
    bucle();
  }
  _tam() {
    const w = Math.max(1, this.el.clientWidth), h = Math.max(1, this.el.clientHeight);
    this.render.setSize(w, h, false); this.camara.aspect = w / h; this.camara.updateProjectionMatrix();
    this._sucio = true;
  }
  _render() {
    // la luz acompaña a la cámara para que siempre se lea la forma
    const d = new THREE.Vector3().subVectors(this.camara.position, this.controles.target).normalize();
    this.luz.position.copy(this.controles.target).addScaledVector(d, 10).add(new THREE.Vector3(2, -1, 4));
    this.render.render(this.escena, this.camara);
  }

  // ---------------------------------------------------------------- modelo
  vaciar() {
    for (const o of [...this.grupo.children]) { this.grupo.remove(o); o.geometry && o.geometry.dispose(); }
    this.malla = null; this.datos = null; this.selMalla = null; this.sobreMalla = null; this.planos = null;
  }
  ponerModelo(malla) {
    this.vaciar();
    if (!malla) return;
    this.datos = malla;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(malla.pos, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(normalesSuaves(malla), 3));
    geo.computeBoundingBox(); geo.computeBoundingSphere();
    this.geo = geo;
    const m = new THREE.Mesh(geo, this.material);
    this.malla = m; this.grupo.add(m);
    // aristas: cambios de grupo o ángulos marcados
    const ar = aristasDe(malla);
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.BufferAttribute(ar, 3));
    this.aristas = new THREE.LineSegments(lg, this.matAristas); this.aristas.visible = this.verAristas;
    this.grupo.add(this.aristas);
    this._aplicarRayosX();
    this.ajustar(false, true);
  }
  ponerPlanos3D(lineas) { // lineas: Float32Array de segmentos 3D (vistas del plano colocadas en el espacio)
    if (this.planos) { this.grupo.remove(this.planos); this.planos.geometry.dispose(); this.planos = null; }
    if (!lineas || !lineas.length) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(lineas, 3));
    this.planos = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x7fc6ec, transparent: true, opacity: 0.7 }));
    this.planos.visible = this.verPlanos;
    this.grupo.add(this.planos);
  }
  _aplicarRayosX() {
    const x = this.rayosX;
    this.material.transparent = x; this.material.opacity = x ? 0.28 : 1; this.material.depthWrite = !x; this.material.needsUpdate = true;
    this.matAristas.opacity = x ? 0.55 : 0.85;
  }
  alternar(que) {
    if (que === 'rayosx') { this.rayosX = !this.rayosX; this._aplicarRayosX(); return this.rayosX; }
    if (que === 'aristas') { this.verAristas = !this.verAristas; if (this.aristas) this.aristas.visible = this.verAristas; return this.verAristas; }
    if (que === 'vistas') { this.verPlanos = !this.verPlanos; if (this.planos) this.planos.visible = this.verPlanos; if (this.verPlanos) this.ajustar(true); return this.verPlanos; }
  }

  // Resalta un conjunto de grupos (caras) del modelo.
  resaltar(grupos, tipo = 'sel') {
    const prop = tipo === 'sel' ? 'selMalla' : 'sobreMalla';
    if (this[prop]) { this.grupo.remove(this[prop]); this[prop].geometry.dispose(); this[prop] = null; }
    if (!this.datos || !grupos || !grupos.length) return;
    const d = this.datos, nor = this.geo.attributes.normal.array;
    let n = 0; for (const g of grupos) n += d.grupos[g].tris.length;
    const pos = new Float32Array(n * 9), nn = new Float32Array(n * 9); let k = 0;
    for (const g of grupos) for (const t of d.grupos[g].tris) { pos.set(d.pos.subarray(t * 9, t * 9 + 9), k); nn.set(nor.subarray(t * 9, t * 9 + 9), k); k += 9; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
    const m = new THREE.Mesh(geo, tipo === 'sel' ? this.matSel : this.matSobre); m.renderOrder = tipo === 'sel' ? 3 : 2;
    this[prop] = m; this.grupo.add(m);
  }
  cajaGrupos(grupos) {
    const b = new THREE.Box3(), v = new THREE.Vector3(), d = this.datos;
    for (const g of grupos) for (const t of d.grupos[g].tris) for (let j = 0; j < 3; j++) b.expandByPoint(v.fromArray(d.pos, t * 9 + j * 3));
    return b;
  }

  // ---------------------------------------------------------------- cámara
  ajustar(animar = true, inicial = false) {
    if (!this.geo) return;
    const box = new THREE.Box3().setFromObject(this.grupo);
    const s = box.getBoundingSphere(new THREE.Sphere());
    let dir;
    if (inicial || !this._dirVista) dir = new THREE.Vector3(1, -1.25, 0.9).normalize();
    else dir = new THREE.Vector3().subVectors(this.camara.position, this.controles.target).normalize();
    this._mirar(s.center, dir, s.radius, animar);
  }
  verDesde(nombre) {
    if (!this.geo) return;
    const dirs = { iso: [1, -1.25, 0.9], frente: [0, -1, 0.0001], arriba: [0.0001, -0.0001, 1], lado: [1, 0, 0.0001] };
    const box = new THREE.Box3().setFromObject(this.malla);
    const s = box.getBoundingSphere(new THREE.Sphere());
    this._mirar(s.center, new THREE.Vector3(...dirs[nombre]).normalize(), s.radius, true);
  }
  enfocarCaja(box, animar = true) {
    const s = box.getBoundingSphere(new THREE.Sphere());
    const dir = new THREE.Vector3().subVectors(this.camara.position, this.controles.target).normalize();
    const total = new THREE.Box3().setFromObject(this.malla).getBoundingSphere(new THREE.Sphere());
    this._mirar(s.center, dir, Math.max(s.radius, total.radius * 0.35), animar);
  }
  _mirar(centro, dir, radio, animar) {
    this._dirVista = true;
    const dist = radio / Math.sin(THREE.MathUtils.degToRad(this.camara.fov / 2)) * 1.08 / Math.min(1, this.camara.aspect * 1.0 + 0.0001 > 1 ? 1 : this.camara.aspect);
    const p1 = centro.clone().addScaledVector(dir, dist), t1 = centro.clone();
    this.camara.near = radio / 200; this.camara.far = radio * 400; this.camara.updateProjectionMatrix();
    if (!animar) { this.camara.position.copy(p1); this.controles.target.copy(t1); this.controles.update(); return; }
    const p0 = this.camara.position.clone(), t0 = this.controles.target.clone(), ini = performance.now(), dur = 450;
    cancelAnimationFrame(this._anim);
    const paso = t => {
      const k = Math.min(1, (t - ini) / dur), s = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      // interpolar en distancia y dirección para no atravesar la pieza
      const d0 = p0.clone().sub(t0), d1 = p1.clone().sub(t1);
      const L = d0.length() + (d1.length() - d0.length()) * s;
      const dd = d0.normalize().lerp(d1.normalize(), s).normalize();
      const tt = t0.clone().lerp(t1, s);
      this.controles.target.copy(tt); this.camara.position.copy(tt).addScaledVector(dd, L);
      if (k < 1) this._anim = requestAnimationFrame(paso);
    };
    this._anim = requestAnimationFrame(paso);
  }

  // ---------------------------------------------------------------- elección
  _rayo(e) {
    const r = this.render.domElement.getBoundingClientRect();
    const v = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    this.ray.setFromCamera(v, this.camara);
    if (!this.malla) return null;
    const h = this.ray.intersectObject(this.malla, false)[0];
    if (!h) return null;
    return { grupo: this.datos.grupoDe[h.faceIndex], punto: h.point, tri: h.faceIndex, normal: h.face && h.face.normal };
  }
  // Primera cara que atraviesa un rayo (para clic en una zona del plano)
  primeraCara(origen, dir) {
    if (!this.malla) return null;
    this.ray.set(new THREE.Vector3(...origen), new THREE.Vector3(...dir).normalize());
    const h = this.ray.intersectObject(this.malla, false);
    if (!h.length) return null;
    return { grupo: this.datos.grupoDe[h[0].faceIndex], punto: h[0].point, todos: h.map(x => this.datos.grupoDe[x.faceIndex]) };
  }
  _eventos() {
    const cv = this.render.domElement;
    let abajo = null;
    cv.addEventListener('pointerdown', e => { abajo = { x: e.clientX, y: e.clientY, b: e.button }; });
    cv.addEventListener('pointerup', e => {
      if (!abajo) return;
      const mov = Math.hypot(e.clientX - abajo.x, e.clientY - abajo.y);
      const b = abajo.b; abajo = null;
      if (mov > 4 || b !== 0) return;
      this.alElegir(this._rayo(e));
    });
    let pend = 0;
    cv.addEventListener('pointermove', e => {
      if (abajo || pend) return;
      pend = requestAnimationFrame(() => {
        pend = 0;
        const h = this._rayo(e);
        const g = h ? h.grupo : null;
        if (g !== this._sobre) { this._sobre = g; cv.style.cursor = g != null ? 'pointer' : ''; this.alPasar(h); }
      });
    });
    cv.addEventListener('pointerleave', () => { if (this._sobre != null) { this._sobre = null; this.alPasar(null); } });
    cv.addEventListener('dblclick', e => {
      const h = this._rayo(e);
      if (h) this.enfocarCaja(this.cajaGrupos([h.grupo]));
    });
  }
  captura() { this._render(); return this.render.domElement.toDataURL('image/png'); }
}

// Normales: planas en caras planas; suavizadas dentro de un mismo grupo cuando el ángulo es pequeño (cilindros, conos).
function normalesSuaves(m) {
  const nor = new Float32Array(m.nor);
  for (const g of m.grupos) {
    if (g.tris.length < 6) continue;
    // ¿grupo plano?
    const t0 = g.tris[0];
    const n0 = [m.nor[t0 * 9], m.nor[t0 * 9 + 1], m.nor[t0 * 9 + 2]];
    let plano = true;
    for (const t of g.tris) { const d = n0[0] * m.nor[t * 9] + n0[1] * m.nor[t * 9 + 1] + n0[2] * m.nor[t * 9 + 2]; if (d < 0.999) { plano = false; break; } }
    if (plano) continue;
    const acc = new Map();
    const clave = i => `${m.pos[i].toFixed(4)},${m.pos[i + 1].toFixed(4)},${m.pos[i + 2].toFixed(4)}`;
    for (const t of g.tris) for (let j = 0; j < 3; j++) {
      const i = t * 9 + j * 3, k = clave(i);
      let a = acc.get(k); if (!a) acc.set(k, a = []);
      a.push([m.nor[i], m.nor[i + 1], m.nor[i + 2]]);
    }
    for (const t of g.tris) for (let j = 0; j < 3; j++) {
      const i = t * 9 + j * 3, a = acc.get(clave(i));
      const nf = [m.nor[i], m.nor[i + 1], m.nor[i + 2]];
      let sx = 0, sy = 0, sz = 0;
      for (const n of a) if (n[0] * nf[0] + n[1] * nf[1] + n[2] * nf[2] > 0.75) { sx += n[0]; sy += n[1]; sz += n[2]; }
      const l = Math.hypot(sx, sy, sz) || 1;
      nor[i] = sx / l; nor[i + 1] = sy / l; nor[i + 2] = sz / l;
    }
  }
  return nor;
}

// Aristas del modelo: el borde de cada grupo de caras. Las operaciones booleanas dejan uniones en T (una arista de un
// lado partida en varias del otro), así que el borde se calcula por rectas: en cada recta se suman los tramos
// recorridos en un sentido y se restan los del contrario; lo que no se anula es borde.
export function aristasDe(m) {
  const out = [];
  let ext = 0; for (let i = 0; i < m.pos.length; i++) ext = Math.max(ext, Math.abs(m.pos[i]));
  const eps = Math.max(1e-6, ext * 2e-6);
  const q = v => Math.round(v / eps);
  // los grupos planos que comparten plano se tratan como una sola cara (sin arista entre ellos)
  const conjuntos = new Map();
  m.grupos.forEach((g, gi) => {
    let clave = 'g' + gi;
    const t0 = g.tris[0];
    if (t0 !== undefined) {
      const nx = m.nor[t0 * 9], ny = m.nor[t0 * 9 + 1], nz = m.nor[t0 * 9 + 2];
      let plano = true;
      for (const t of g.tris) if (nx * m.nor[t * 9] + ny * m.nor[t * 9 + 1] + nz * m.nor[t * 9 + 2] < 0.9999) { plano = false; break; }
      if (plano) {
        const w = nx * m.pos[t0 * 9] + ny * m.pos[t0 * 9 + 1] + nz * m.pos[t0 * 9 + 2];
        clave = `p${Math.round(nx * 1e4)},${Math.round(ny * 1e4)},${Math.round(nz * 1e4)},${Math.round(w / (eps * 50))}`;
      }
    }
    let c = conjuntos.get(clave); if (!c) conjuntos.set(clave, c = { tris: [] });
    for (const t of g.tris) c.tris.push(t);
  });
  for (const g of conjuntos.values()) {
    const rectas = new Map();
    for (const t of g.tris) for (let j = 0; j < 3; j++) {
      const a = t * 9 + j * 3, b = t * 9 + ((j + 1) % 3) * 3;
      const ax = m.pos[a], ay = m.pos[a + 1], az = m.pos[a + 2], bx = m.pos[b], by = m.pos[b + 1], bz = m.pos[b + 2];
      let dx = bx - ax, dy = by - ay, dz = bz - az; const L = Math.hypot(dx, dy, dz); if (L < eps * 4) continue;
      dx /= L; dy /= L; dz /= L;
      // dirección canónica
      let s = 1;
      if (dx < -1e-9 || (Math.abs(dx) <= 1e-9 && (dy < -1e-9 || (Math.abs(dy) <= 1e-9 && dz < 0)))) { s = -1; dx = -dx; dy = -dy; dz = -dz; }
      // punto de la recta más cercano al origen
      const tA = ax * dx + ay * dy + az * dz;
      const px = ax - tA * dx, py = ay - tA * dy, pz = az - tA * dz;
      const k = `${Math.round(dx * 2e4)},${Math.round(dy * 2e4)},${Math.round(dz * 2e4)}|${q(px) >> 3},${q(py) >> 3},${q(pz) >> 3}`;
      let r = rectas.get(k); if (!r) rectas.set(k, r = { d: [dx, dy, dz], p: [px, py, pz], iv: [] });
      const tB = bx * dx + by * dy + bz * dz;
      r.iv.push([Math.min(tA, tB), Math.max(tA, tB), s]);
    }
    for (const r of rectas.values()) {
      const ev = [];
      for (const [t0, t1, s] of r.iv) { ev.push([t0, s], [t1, -s]); }
      ev.sort((a, b) => a[0] - b[0]);
      let neto = 0, ini = null;
      for (let i = 0; i < ev.length;) {
        const antes = neto, t = ev[i][0];
        while (i < ev.length && Math.abs(ev[i][0] - t) < eps * 2) { neto += ev[i][1]; i++; } // eventos en el mismo punto
        if (antes === 0 && neto !== 0) ini = t;
        else if (antes !== 0 && neto === 0 && ini !== null) {
          if (t - ini > eps * 4) out.push(r.p[0] + r.d[0] * ini, r.p[1] + r.d[1] * ini, r.p[2] + r.d[2] * ini, r.p[0] + r.d[0] * t, r.p[1] + r.d[1] * t, r.p[2] + r.d[2] * t);
          ini = null;
        }
      }
    }
  }
  return new Float32Array(out);
}
