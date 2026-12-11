/* De 2D a 3D. Cada vista del plano define cómo se colocan sus puntos en el espacio:
     U = dirección 3D de «derecha» en la hoja, V = dirección 3D de «arriba» en la hoja,
     D = dirección hacia el observador de esa vista (eje de la extrusión).
   Las bases son ortonormales y directas (U × V = D), así que una pieza trazada en cualquier vista es una rotación de la
   extrusión estándar de three.js, sin reflejos. Unidades del modelo: milímetros, Y hacia arriba.
   Un punto (x, y) de la hoja, en unidades de página, se convierte con la escala de la vista (mm por unidad) y su origen:
     s = (x − origen.x)·k,  t = −(y − origen.y)·k,   P = desfase + s·U + t·V + w·D  */
import * as THREE from 'three';
import { areaPoligono, cajaDe } from './util.js';

export const BASES = {
  planta: { U: [1, 0, 0], V: [0, 0, -1], D: [0, 1, 0] },
  frontal: { U: [1, 0, 0], V: [0, 1, 0], D: [0, 0, 1] },
  posterior: { U: [-1, 0, 0], V: [0, 1, 0], D: [0, 0, -1] },
  derecha: { U: [0, 0, -1], V: [0, 1, 0], D: [1, 0, 0] },
  izquierda: { U: [0, 0, 1], V: [0, 1, 0], D: [-1, 0, 0] },
  inferior: { U: [1, 0, 0], V: [0, 0, 1], D: [0, -1, 0] },
};
const v3 = a => new THREE.Vector3(a[0], a[1], a[2]);
export function base(vista) { const b = BASES[vista.tipo] || BASES.planta; return { U: v3(b.U), V: v3(b.V), D: v3(b.D) }; }
export function origenVista(vista) {
  if (vista.origen) return vista.origen;
  if (vista.rect) return [vista.rect[0], vista.rect[3]];          // esquina inferior izquierda del recuadro
  return [0, 0];
}
// punto de la hoja → coordenadas locales (s, t) en mm
export function aLocal(vista, p) { const o = origenVista(vista), k = vista.mmPorUnidad || 1; return [(p[0] - o[0]) * k, -(p[1] - o[1]) * k]; }
// punto de la hoja → punto 3D (con profundidad w en mm a lo largo de D)
export function a3D(vista, p, w = 0) {
  const [s, t] = aLocal(vista, p), { U, V, D } = base(vista), O = v3(vista.desfase || [0, 0, 0]);
  return O.addScaledVector(U, s).addScaledVector(V, t).addScaledVector(D, w);
}

// ---------------------------------------------------------------- contornos
// polígono de la hoja (unidades de página) a partir de la forma del trazo
export function poligonoDe(forma, segmentos = 72) {
  if (forma.forma === 'circulo') {
    const [cx, cy] = forma.centro, r = forma.radio, pts = [];
    for (let i = 0; i < segmentos; i++) { const a = (i / segmentos) * Math.PI * 2; pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
    return pts;
  }
  return forma.puntos || [];
}
export function medidasTrazo(vista, trazo) {
  const k = vista.mmPorUnidad || 1;
  if (trazo.forma === 'circulo') { const d = trazo.radio * 2 * k; return { ancho: d, alto: d, area: Math.PI * (d / 2) ** 2, perimetro: Math.PI * d, diametro: d }; }
  const pts = trazo.puntos || []; if (pts.length < 3) return { ancho: 0, alto: 0, area: 0, perimetro: 0 };
  const [x0, y0, x1, y1] = cajaDe(pts);
  let per = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; per += Math.hypot(b[0] - a[0], b[1] - a[1]); }
  let area = Math.abs(areaPoligono(pts));
  for (const hu of trazo.huecos || []) area -= Math.abs(areaPoligono(poligonoDe(hu)));
  return { ancho: (x1 - x0) * k, alto: (y1 - y0) * k, area: area * k * k, perimetro: per * k };
}

function forma2D(vista, f, sentido) {
  // THREE.Shape en coordenadas locales (s, t); sentido +1 antihorario, −1 horario (agujeros)
  let pts = f.forma === 'circulo' ? null : f.puntos.map(p => aLocal(vista, p));
  if (f.forma === 'circulo') {
    const [s, t] = aLocal(vista, f.centro), r = f.radio * (vista.mmPorUnidad || 1);
    const sh = new THREE.Shape(); sh.absarc(s, t, r, 0, Math.PI * 2, sentido < 0); return sh;
  }
  if (Math.sign(areaPoligono(pts)) !== sentido) pts = pts.reverse();
  const sh = new THREE.Shape(pts.map(([s, t]) => new THREE.Vector2(s, t))); sh.closePath(); return sh;
}

function recortar(pts, eje, c) {
  // Sutherland–Hodgman: conserva la parte con coordenada[eje] ≥ c
  const out = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[(i + pts.length - 1) % pts.length], b = pts[i];
    const ina = a[eje] >= c - 1e-9, inb = b[eje] >= c - 1e-9;
    const corte = () => { const t = (c - a[eje]) / (b[eje] - a[eje]); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
    if (inb) { if (!ina) out.push(corte()); out.push(b); } else if (ina) out.push(corte());
  }
  return out;
}

// ---------------------------------------------------------------- geometría de una pieza trazada
// Devuelve { geometria, matriz } con la geometría en coordenadas locales y la matriz que la lleva al mundo.
export function construirGeometria(vista, trazo) {
  const { U, V, D } = base(vista), O = v3(vista.desfase || [0, 0, 0]);
  const desp = +trazo.desplazamiento || 0;
  const m = new THREE.Matrix4();
  if (trazo.operacion === 'revolucion') {
    const pts = poligonoDe(trazo, 96).map(p => aLocal(vista, p));
    if (pts.length < 3) return null;
    const [s0, t0, s1, t1] = cajaDe(pts);
    const vertical = trazo.eje !== 'horizontal';
    const c = trazo.ejeValor != null ? trazo.ejeValor : vertical ? (s0 + s1) / 2 : (t0 + t1) / 2;
    let medio = recortar(pts, vertical ? 0 : 1, c);
    if (medio.length < 3) medio = recortar(pts.map(([s, t]) => vertical ? [2 * c - s, t] : [s, 2 * c - t]), vertical ? 0 : 1, c);
    if (medio.length < 3) return null;
    // perfil (radio, altura axial), cerrado y en sentido antihorario para que las normales miren hacia fuera
    let perfil = medio.map(([s, t]) => vertical ? [Math.max(0, s - c), t] : [Math.max(0, t - c), s]);
    if (areaPoligono(perfil) < 0) perfil.reverse();
    perfil.push(perfil[0]);
    const g = new THREE.LatheGeometry(perfil.map(([r, y]) => new THREE.Vector2(r, y)), 72);
    if (vertical) m.makeBasis(U, V, D).setPosition(O.clone().addScaledVector(U, c).addScaledVector(D, desp));
    else m.makeBasis(V, U, D.clone().negate()).setPosition(O.clone().addScaledVector(V, c).addScaledVector(D, desp));
    return { geometria: g, matriz: m };
  }
  // extrusión
  const sh = forma2D(vista, trazo, 1);
  for (const hu of trazo.huecos || []) sh.holes.push(forma2D(vista, hu, -1));
  let prof = +trazo.profundidad || 1;
  let z0 = desp;
  if (prof < 0) { z0 = desp + prof; prof = -prof; }
  const g = new THREE.ExtrudeGeometry(sh, { depth: prof, bevelEnabled: false, curveSegments: 48, steps: 1 });
  m.makeBasis(U, V, D).setPosition(O.clone().addScaledVector(D, z0));
  return { geometria: g, matriz: m };
}

// ---------------------------------------------------------------- plano de una vista dibujado en el espacio
// Rectángulo de la vista en 3D (centro, ancho, alto y orientación) para pegarle la imagen del plano.
export function marcoVista(vista) {
  const r = vista.rect; if (!r) return null;
  const k = vista.mmPorUnidad || 1, { U, V, D } = base(vista), O = v3(vista.desfase || [0, 0, 0]);
  const [sc, tc] = aLocal(vista, [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]);
  const m = new THREE.Matrix4().makeBasis(U, V, D).setPosition(O.clone().addScaledVector(U, sc).addScaledVector(V, tc));
  return { ancho: (r[2] - r[0]) * k, alto: (r[3] - r[1]) * k, matriz: m, D };
}
