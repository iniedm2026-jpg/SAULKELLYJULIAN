// Vínculo entre el modelo 3D y el plano: proyecta caras del modelo sobre cada vista, encuentra las líneas del plano
// que las representan y, al revés, las caras que representa una línea o una zona del plano.
import { distPuntoSegmento, distPuntoPolilinea as distPolilinea, cajaVacia, unirCaja, ampliarCaja } from './geometria.js';

const NOMBRE_EJE = ['X', 'Y', 'Z'];

export class Vinculo {
  constructor(an, mod) {
    this.an = an; this.mod = mod;
    this.ents = new Map(an.ents.map(e => [e.id, e]));
    this.vistas = new Map((mod.vistas3d || []).map(v => [v.id, v]));
    this.vistaAn = new Map(an.vistas.map(v => [v.id, v]));
    this.cache = new Map(); // (grupo|vista) → proyección
    // trazos de una misma línea de trazos (oculta o eje): elegir uno equivale a elegir la línea entera
    this.cadenas = new Map();
    for (const e of an.ents) if (e.cadena != null) { if (!this.cadenas.has(e.cadena)) this.cadenas.set(e.cadena, []); this.cadenas.get(e.cadena).push(e.id); }
  }
  deLaCadena(id) { const e = this.ents.get(id); return e && e.cadena != null && this.cadenas.has(e.cadena) ? this.cadenas.get(e.cadena) : [id]; }
  // la línea simétrica respecto al eje, con todos sus trazos
  espejoCadena(id) {
    for (const k of this.deLaCadena(id)) { const r = this.espejo(this.ents.get(k)); if (r) return this.deLaCadena(r.id); }
    return [];
  }
  // ---------------------------------------------------------------- proyecciones
  aPagina(vi, p) { return [vi.pcx + (p[vi.u.eje] - vi.c[vi.u.eje]) * vi.u.s / vi.f, vi.pcy - (p[vi.w.eje] - vi.c[vi.w.eje]) * vi.w.s / vi.f]; }
  dePagina(vi, x, y) { return [vi.c[vi.u.eje] + vi.u.s * (x - vi.pcx) * vi.f, vi.c[vi.w.eje] + vi.w.s * (vi.pcy - y) * vi.f]; }
  proyeccion(g, vi) {
    const k = g + '|' + vi.id;
    if (this.cache.has(k)) return this.cache.get(k);
    const m = this.mod.malla, G = m.grupos[g];
    const tris = [], segs = [];
    let deCanto = true, caja = cajaVacia();
    for (const t of G.tris) {
      const n = m.nor[t * 9 + vi.d.eje];
      if (Math.abs(n) > 0.06) deCanto = false;
      const q = [];
      for (let j = 0; j < 3; j++) { const o = t * 9 + j * 3; q.push(...this.aPagina(vi, [m.pos[o], m.pos[o + 1], m.pos[o + 2]])); }
      tris.push(q);
      caja = unirCaja(caja, { x0: Math.min(q[0], q[2], q[4]), x1: Math.max(q[0], q[2], q[4]), y0: Math.min(q[1], q[3], q[5]), y1: Math.max(q[1], q[3], q[5]) });
    }
    if (deCanto) for (const q of tris) {
      // el triángulo visto de canto es un segmento: sus dos vértices más alejados
      const d01 = Math.hypot(q[2] - q[0], q[3] - q[1]), d12 = Math.hypot(q[4] - q[2], q[5] - q[3]), d02 = Math.hypot(q[4] - q[0], q[5] - q[1]);
      if (d01 >= d12 && d01 >= d02) segs.push([q[0], q[1], q[2], q[3]]); else if (d12 >= d02) segs.push([q[2], q[3], q[4], q[5]]); else segs.push([q[0], q[1], q[4], q[5]]);
    }
    const r = { tris, segs, deCanto, caja };
    this.cache.set(k, r); return r;
  }
  // distancia de un punto de la hoja a la proyección de canto de un grupo
  _distSegs(segs, x, y) { let d = Infinity; for (const s of segs) d = Math.min(d, distPuntoSegmento(x, y, s[0], s[1], s[2], s[3])); return d; }
  _tol(vi) { const v = this.vistaAn.get(vi.id); return Math.max(0.6, 0.006 * Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0)); }

  // ---------------------------------------------------------------- modelo → plano
  // Qué remarcar en el plano para un conjunto de grupos (caras) del modelo.
  resaltadoDeGrupos(grupos) {
    const ents = new Set(), rellenos = [], porVista = new Map();
    const m = this.mod.malla;
    for (const g of grupos) {
      const G = m.grupos[g];
      if (G.ent >= 0 && this.vistas.has(G.v)) {
        for (const id of this.deLaCadena(G.ent)) { ents.add(id); add(porVista, G.v, id); }
        // pieza de revolución: la línea simétrica al otro lado del eje representa la misma superficie
        if (G.rev) for (const id of this.espejoCadena(G.ent)) { ents.add(id); add(porVista, G.v, id); }
      }
      for (const vi of this.vistas.values()) {
        const pr = this.proyeccion(g, vi);
        if (!pr.deCanto) { rellenos.push({ vista: vi.id, tris: pr.tris.map(q => q) }); continue; }
        // líneas de la vista que coinciden con la proyección de canto
        const tol = this._tol(vi);
        for (const e of this.an.ents) {
          if (e.vista !== vi.id || (e.clase !== 'visible' && e.clase !== 'oculta')) continue;
          const c = e.caja;
          if (c.x1 < pr.caja.x0 - tol || c.x0 > pr.caja.x1 + tol || c.y1 < pr.caja.y0 - tol || c.y0 > pr.caja.y1 + tol) continue;
          const mu = muestras(e.pts, e.tipo === 'circulo', 10);
          let ok = 0; for (let k = 0; k < mu.length; k += 2) if (this._distSegs(pr.segs, mu[k], mu[k + 1]) < tol) ok++;
          if (ok >= 0.7 * mu.length / 2) { ents.add(e.id); add(porVista, vi.id, e.id); }
        }
      }
    }
    return { ents: [...ents], rellenos, porVista };
  }

  // ---------------------------------------------------------------- plano → modelo
  gruposDeEntidad(e) {
    const m = this.mod.malla, out = new Set();
    if (!m || e.vista == null) return [];
    const ids = new Set(this.deLaCadena(e.id));
    const ids2 = new Set(this.mod.eje && this.mod.eje.vista === e.vista ? this.espejoCadena(e.id) : []);
    m.grupos.forEach((G, g) => { if (G.v === e.vista && (ids.has(G.ent) || (G.rev && ids2.has(G.ent)))) out.add(g); });
    const vi = this.vistas.get(e.vista);
    if (vi && (e.clase === 'visible' || e.clase === 'oculta')) {
      const tol = this._tol(vi);
      const mu = muestras(e.pts, e.tipo === 'circulo', 12);
      m.grupos.forEach((G, g) => {
        if (out.has(g)) return;
        const pr = this.proyeccion(g, vi);
        if (!pr.deCanto) return;
        const c = pr.caja;
        if (e.caja.x1 < c.x0 - tol || e.caja.x0 > c.x1 + tol || e.caja.y1 < c.y0 - tol || e.caja.y0 > c.y1 + tol) return;
        let ok = 0; for (let k = 0; k < mu.length; k += 2) if (this._distSegs(pr.segs, mu[k], mu[k + 1]) < tol) ok++;
        if (ok >= 0.6 * mu.length / 2) {
          // y que la cara no sea mucho más larga que la línea en la vista (evita caras que solo la tocan)
          out.add(g);
        }
      });
    }
    return [...out];
  }
  // Entidad simétrica respecto al eje de revolución (misma vista), si existe
  espejo(e) {
    const ax = this.mod.eje;
    if (!e || !ax || e.vista !== ax.vista) return null;
    if (this._esp && this._esp.has(e.id)) return this._esp.get(e.id);
    const vi = this.vistas.get(e.vista); let res = null;
    if (vi) {
      const tol = this._tol(vi);
      const mu = muestras(e.pts, e.tipo === 'circulo', 10);
      const ref = mu.map((v, k) => (k % 2 === 0) === ax.vertical ? 2 * ax.pos - v : v);
      let mejor = 0;
      for (const o of this.an.ents) {
        if (o === e || o.vista !== e.vista || o.clase !== e.clase) continue;
        let ok = 0;
        for (let k = 0; k < ref.length; k += 2) if (distPolilinea(ref[k], ref[k + 1], o.pts) < tol) ok++;
        if (ok > mejor && ok >= 0.8 * ref.length / 2) { mejor = ok; res = o; }
      }
      // si la simétrica es ella misma (cruza el eje), no hay otra
    }
    (this._esp || (this._esp = new Map())).set(e.id, res);
    return res;
  }
  // Rayo por un punto de una vista, en su dirección de visión: devuelve origen y dirección 3D
  rayoDeVista(vi, x, y, R) {
    const [A, B] = this.dePagina(vi, x, y);
    const o = [0, 0, 0], d = [0, 0, 0];
    o[vi.u.eje] = A; o[vi.w.eje] = B;
    const r = R[vi.d.eje], L = r[1] - r[0];
    const s = vi.d.s || 1;
    o[vi.d.eje] = s > 0 ? r[1] + L : r[0] - L;
    d[vi.d.eje] = -s;
    return { o, d };
  }
  nombreVista(vi) {
    const v = this.vistaAn.get(vi.id);
    const ejes = `${NOMBRE_EJE[vi.u.eje]}·${NOMBRE_EJE[vi.w.eje]}`;
    if (v.etiqueta && v.etiqueta.texto) return `${v.etiqueta.texto.slice(0, 32)} (${ejes})`;
    const n = vi.d.eje === 1 ? 'Alzado' : vi.d.eje === 2 ? 'Planta' : 'Perfil';
    return `${n} (${ejes})`;
  }
}
const add = (m, k, v) => { if (!m.has(k)) m.set(k, []); m.get(k).push(v); };

// puntos de muestra a lo largo de una polilínea
export function muestras(p, cerrado, n) {
  const L = []; let tot = 0;
  const N = p.length / 2 + (cerrado ? 1 : 0);
  for (let i = 1; i < N; i++) { const a = (i - 1) % (p.length / 2), b = i % (p.length / 2); const l = Math.hypot(p[2 * b] - p[2 * a], p[2 * b + 1] - p[2 * a + 1]); L.push(l); tot += l; }
  const out = [];
  if (!tot) return [p[0], p[1]];
  for (let k = 0; k < n; k++) {
    let t = (k + 0.5) / n * tot, i = 0;
    while (i < L.length - 1 && t > L[i]) { t -= L[i]; i++; }
    const a = i % (p.length / 2), b = (i + 1) % (p.length / 2), f = L[i] ? t / L[i] : 0;
    out.push(p[2 * a] + (p[2 * b] - p[2 * a]) * f, p[2 * a + 1] + (p[2 * b + 1] - p[2 * a + 1]) * f);
  }
  return out;
}
export function cajaDeEnts(ents) { let c = cajaVacia(); for (const e of ents) c = unirCaja(c, e.caja); return c; }
export { ampliarCaja };
