// Trabajo pesado fuera del hilo de la interfaz: análisis de la hoja y reconstrucción 3D. Devuelve datos planos
// (sin funciones ni referencias circulares) para el hilo principal.
import { analizarHoja } from './analisis.js';
import { reconstruir } from './modelado.js';

export function procesar(hoja, opciones = {}) {
  const t0 = Date.now();
  const an = analizarHoja(hoja);
  const t1 = Date.now();
  let mod;
  try { mod = reconstruir(an, opciones); } catch (e) { mod = { ok: false, mensaje: 'Error al modelar: ' + e.message, avisos: [], rel: { vistas: [] } }; console.error(e); }
  const t2 = Date.now();
  return { an: serAn(an), mod: serMod(mod, an), tiempos: { analisis: t1 - t0, modelado: t2 - t1 } };
}

function serAn(an) {
  return {
    W: an.W, H: an.H, diag: an.diag, marco: an.marco, unidades: an.unidades, escalaGeneral: an.escalaGeneral, grosor: { visible: an.grosor.visible, todasIguales: an.grosor.todasIguales },
    vistas: an.vistas.map(v => ({
      id: v.id, caja: v.caja, cajaAmplia: v.cajaAmplia, tipo: v.tipo, corte: !!v.corte, compleja: !!v.compleja, escala: v.escala || null,
      etiqueta: v.etiqueta ? { texto: v.etiqueta.texto, tipo: v.etiqueta.tipo, escala: v.etiqueta.escala, letra: v.etiqueta.letra } : null,
      caras: v.arr ? v.arr.caras.map(f => ({ anillo: Float64Array.from(f.anillo), huecos: f.huecos.map(h => Float64Array.from(h)), rayada: f.rayada, area: f.area })) : [],
    })),
    ents: an.ents.filter(e => e.clase !== 'marco' && e.clase !== 'tabla' && e.tipo !== 'relleno').map(e => ({
      id: e.id, tipo: e.tipo, clase: e.clase, pts: Float64Array.from(e.pts), caja: e.caja, cx: e.cx, cy: e.cy, r: e.r, vista: e.vista ?? null, L: e.L, cadena: e.cadena ?? null,
    })),
    textos: an.textos.map(t => ({ s: t.s, x: t.x, y: t.y, h: t.h, ang: t.ang, caja: t.caja, cx: t.cx, cy: t.cy, enTabla: !!t.enTabla })),
  };
}

function serMod(mod, an) {
  const rel = mod.rel || { vistas: [] };
  const out = {
    ok: !!mod.ok, mensaje: mod.mensaje || '', metodo: mod.metodo || null, avisos: mod.avisos || [],
    fRef: rel.fRef || null, rango: rel.rango || null, tercerDiedro: rel.tercerDiedro, espesorSupuesto: rel.espesorSupuesto || null,
    principal: rel.principal ? rel.principal.v.id : null,
    vistas3d: (rel.vistas || []).map(i => ({ id: i.v.id, u: i.u, w: i.w, d: i.d, c: i.c, f: i.f, pcx: i.pcx, pcy: i.pcy, ancho: i.ancho, alto: i.alto, libre: i.encajeLibre != null })),
    eje: mod.det ? { vista: mod.det.i.v.id, vertical: mod.det.ax.vertical, pos: mod.det.ax.pos, motivo: mod.det.motivo, rasgos: mod.det.rasgos || 0 } : null,
  };
  if (mod.ok) {
    const m = mod.malla;
    out.malla = { pos: m.pos, nor: m.nor, grupoDe: m.grupoDe, grupos: m.grupos.map(g => ({ v: g.v, ent: g.ent, agujero: g.agujero, rev: g.rev, tapa: g.tapa, tris: Int32Array.from(g.tris) })) };
    out.lineas3d = lineasPlanos(rel, an);
  }
  return out;
}

// Vistas del plano colocadas en el espacio (detrás del modelo según su dirección de visión)
function lineasPlanos(rel, an) {
  const out = [];
  const R = rel.rango.map(r => r ? r : [-1, 1]);
  for (const i of rel.vistas) {
    const r = R[i.d.eje], L = r[1] - r[0];
    const D = (i.d.s || 1) > 0 ? r[0] - 0.35 * L : r[1] + 0.35 * L;
    for (const e of i.v.visibles) {
      const p = i.conv(e.pts);
      for (let k = 2; k < p.length; k += 2) {
        const a = [0, 0, 0], b = [0, 0, 0];
        a[i.u.eje] = p[k - 2]; a[i.w.eje] = p[k - 1]; a[i.d.eje] = D;
        b[i.u.eje] = p[k]; b[i.w.eje] = p[k + 1]; b[i.d.eje] = D;
        out.push(...a, ...b);
      }
    }
  }
  return new Float32Array(out);
}
