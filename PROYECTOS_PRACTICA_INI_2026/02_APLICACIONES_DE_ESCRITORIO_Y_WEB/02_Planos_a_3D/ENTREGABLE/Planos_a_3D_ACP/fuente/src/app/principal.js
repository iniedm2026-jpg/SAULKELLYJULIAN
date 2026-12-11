// Aplicación «Planos a 3D»: abre planos, los analiza y modela en 3D (en un trabajador) y vincula modelo y plano.
import * as pdfjs from 'pdfjs/pdf.min.mjs';
import { extraerHoja } from './extraer_pdf.js';
import { leerDxf } from './dxf.js';
import { VisorPlano } from './plano.js';
import { Visor3D } from './visor3d.js';
import { Vinculo, cajaDeEnts, ampliarCaja } from './vinculo.js';

// Trabajadores: abierto con doble clic (file://), Chrome no deja crear trabajadores desde URL blob de la página, pero sí
// desde URL data: (el código va dentro del propio archivo).
const urlData = ruta => 'data:text/javascript;base64,' + window.__b64(ruta);
try { pdfjs.GlobalWorkerOptions.workerPort = new Worker(urlData('pdfjs/pdf.worker.min.mjs'), { type: 'module' }); }
catch (e) { console.warn(e); pdfjs.GlobalWorkerOptions.workerSrc = window.__modulo('pdfjs/pdf.worker.min.mjs'); }

const $ = s => document.querySelector(s);
const estado = {
  hojas: [],        // {nombre, tipo:'pdf'|'dxf', doc, num, hoja (extraída), datos (análisis+modelo), opciones}
  actual: -1,
  vinculo: null,
  seleccion: null,
};

// ------------------------------------------------------------------------------------------------- visores
const visorPlano = new VisorPlano($('#lienzoPlano'), {
  alElegir: (ent, x, y) => elegirEnPlano(ent, x, y),
  alPasar: (ent) => pasarEnPlano(ent),
});
const visor3d = new Visor3D($('#lienzo3d'), {
  alElegir: h => elegirEnModelo(h),
  alPasar: h => pasarEnModelo(h),
});
visorPlano.leyenda($('#leyenda'));

// ------------------------------------------------------------------------------------------------- trabajador
let trabajador = null, idTrabajo = 0;
const pendientes = new Map();
// Arranque del trabajador: recibe el código de sus módulos, los enlaza con URL blob propias y carga trabajador.js.
function arranqueTrabajador() {
  let listo = null, cola = [];
  self.onmessage = async e => {
    if (e.data && e.data.mods) {
      const mods = e.data.mods, urls = {};
      const url = r => {
        if (urls[r]) return urls[r];
        const src = mods[r].replace(/(\bfrom\s*|\bimport\s+)(['"])\.\/([^'"]+)\2/g, (m, pre, q, f) => pre + q + url('app/' + f) + q);
        return urls[r] = URL.createObjectURL(new Blob([src], { type: 'text/javascript' }));
      };
      try { listo = await import(url('app/trabajador.js')); self.postMessage({ listo: true }); for (const m of cola) self.onmessage({ data: m }); cola = []; }
      catch (err) { self.postMessage({ fallo: String((err && err.message) || err) }); }
      return;
    }
    if (!listo) { cola.push(e.data); return; }
    const { id, hoja, opciones } = e.data;
    try {
      const r = listo.procesar(hoja, opciones);
      const tr = r.mod.malla ? [r.mod.malla.pos.buffer, r.mod.malla.nor.buffer, r.mod.malla.grupoDe.buffer] : [];
      self.postMessage({ id, ...r }, tr);
    } catch (err) { self.postMessage({ id, error: String((err && err.message) || err) }); }
  };
}
const ARRANQUE = '(' + arranqueTrabajador.toString() + ')();';
function crearTrabajador() {
  try {
    const w = new Worker('data:text/javascript;base64,' + btoa(unescape(encodeURIComponent(ARRANQUE))), { type: 'module' });
    const mods = {};
    for (const r of ['app/trabajador.js', 'app/analisis.js', 'app/geometria.js', 'app/modelado.js', 'app/csg.js']) mods[r] = window.__texto(r);
    w.postMessage({ mods });
    w.onmessage = e => {
      const d = e.data; if (d.listo) return;
      if (d.fallo) { w.onerror({ message: d.fallo }); return; }
      const p = pendientes.get(d.id); if (!p) return; pendientes.delete(d.id);
      d.error ? p.rej(new Error(d.error)) : p.res(d);
    };
    w.onerror = e => { console.warn('Trabajador no disponible; se procesa en la página.', e.message); trabajador = false; for (const p of pendientes.values()) p.reintentar(); pendientes.clear(); };
    return w;
  } catch (e) { console.warn(e); return false; }
}
async function procesar(hoja, opciones) {
  if (trabajador === null) trabajador = crearTrabajador();
  const local = async () => { const m = await import(window.__modulo('app/trabajador.js')); return m.procesar(hoja, opciones); };
  if (!trabajador) return local();
  return new Promise((res, rej) => {
    const id = ++idTrabajo;
    pendientes.set(id, { res, rej, reintentar: () => local().then(res, rej) });
    trabajador.postMessage({ id, hoja, opciones });
  });
}

// ------------------------------------------------------------------------------------------------- abrir planos
async function abrirArchivos(lista) {
  const nuevas = [];
  for (const f of lista) {
    const nombre = f.name || 'plano';
    const ext = nombre.toLowerCase().split('.').pop();
    pie(`Abriendo ${nombre}…`);
    try {
      const datos = new Uint8Array(await f.arrayBuffer());
      if (ext === 'pdf' || (datos[0] === 0x25 && datos[1] === 0x50)) {
        const doc = await pdfjs.getDocument({ data: datos, isEvalSupported: false }).promise;
        const base = nombre.replace(/\.pdf$/i, '');
        for (let n = 1; n <= doc.numPages; n++) nuevas.push({ nombre: doc.numPages > 1 ? `${base} · hoja ${n}/${doc.numPages}` : base, tipo: 'pdf', doc, num: n });
      } else if (ext === 'dxf') {
        const texto = new TextDecoder('utf-8').decode(datos);
        const hoja = leerDxf(texto);
        nuevas.push({ nombre: nombre.replace(/\.dxf$/i, ''), tipo: 'dxf', hoja });
      } else {
        aviso(`«${nombre}» no es un PDF ni un DXF. Para planos escaneados (imagen) hace falta el PDF vectorial del CAD.`);
      }
    } catch (e) {
      console.error(e); aviso(`No se pudo abrir «${nombre}»: ${e.message}`);
    }
  }
  if (!nuevas.length) { pie('Listo.'); return; }
  const desde = estado.hojas.length;
  estado.hojas.push(...nuevas);
  actualizarSelector();
  await irAHoja(desde);
}
function actualizarSelector() {
  const s = $('#s-hoja');
  s.innerHTML = estado.hojas.map((h, i) => `<option value="${i}">${escapar(h.nombre)}${h.datos ? marcaHoja(h) : ''}</option>`).join('') || '<option>Sin planos</option>';
  s.value = String(Math.max(0, estado.actual));
  $('#b-ant').disabled = estado.actual <= 0; $('#b-sig').disabled = estado.actual >= estado.hojas.length - 1;
}
const marcaHoja = h => h.datos.mod.ok ? ' ✓' : ' –';

async function irAHoja(i) {
  if (i < 0 || i >= estado.hojas.length) return;
  estado.actual = i; actualizarSelector();
  const h = estado.hojas[i];
  limpiarSeleccion();
  visor3d.vaciar(); estado.vinculo = null;
  $('#vacio3d').classList.add('oculto'); $('#vacioPlano').classList.add('oculto');
  ponerEstado('Leyendo el plano…', 'trabajo');
  try {
    let pagina = null;
    if (h.tipo === 'pdf') {
      pagina = await h.doc.getPage(h.num);
      const vp = pagina.getViewport({ scale: 1 });
      const pr = visorPlano.ponerHoja({ pagina, W: vp.width, H: vp.height });
      if (!h.hoja) h.hoja = await extraerHoja(pdfjs, pagina);
      await pr;
    } else {
      await visorPlano.ponerHoja({ trazos: Object.assign(h.hoja.trazos, { textos: h.hoja.textos }), W: h.hoja.ancho, H: h.hoja.alto });
    }
    if (estado.actual !== i) return;
    await modelarHoja(h);
  } catch (e) {
    console.error(e);
    ponerEstado('Error al leer el plano', 'mal'); pie('Error: ' + e.message);
  }
}

async function modelarHoja(h) {
  const i = estado.hojas.indexOf(h);
  ponerEstado('Analizando y modelando…', 'trabajo'); pie('Analizando el dibujo: vistas, contornos, cortes y cotas…');
  const opciones = h.opciones || {};
  const t0 = performance.now();
  const r = await procesar(copiaHoja(h.hoja), opciones);
  h.datos = r;
  if (estado.actual !== i) return;
  mostrarResultado(h, performance.now() - t0);
  actualizarSelector();
}
function copiaHoja(hoja) { return { ancho: hoja.ancho, alto: hoja.alto, trazos: hoja.trazos.map(t => ({ ...t, pts: t.pts })), textos: hoja.textos }; }

function mostrarResultado(h, ms) {
  const { an, mod } = h.datos;
  estado.vinculo = mod.ok ? new Vinculo(an, mod) : null;
  // etiquetas de las vistas en el plano
  const usadas = new Map((mod.vistas3d || []).map(v => [v.id, v]));
  const et = an.vistas.map(v => {
    const vi = usadas.get(v.id);
    let texto;
    if (vi && estado.vinculo) texto = `${v.id + 1} · ${estado.vinculo.nombreVista(vi)}`;
    else if (v.tipo === 'isometrica') texto = `${v.id + 1} · Isométrica (referencia)`;
    else if (v.compleja) texto = `${v.id + 1} · Demasiado compleja`;
    else texto = `${v.id + 1} · ${v.etiqueta ? v.etiqueta.texto.slice(0, 26) + ' · ' : ''}no usada`;
    return { id: v.id, texto, usada: !!vi };
  });
  visorPlano.ponerAnalisis(an, et);
  if (mod.ok) {
    visor3d.ponerModelo(mod.malla);
    visor3d.ponerPlanos3D(mod.lineas3d);
    let met = { revolucion: 'Pieza de revolución', envolvente: 'Pieza prismática', extrusion: 'Extrusión de una vista' }[mod.metodo] || mod.metodo;
    if (mod.eje && mod.eje.rasgos) met += ` con ${mod.eje.rasgos} ranura${mod.eje.rasgos === 1 ? '' : 's'}`;
    const nv = mod.vistas3d.length;
    ponerEstado(`${met} · ${nv} vista${nv === 1 ? '' : 's'}${mod.avisos.length ? ' · ' + mod.avisos.length + ' aviso' + (mod.avisos.length > 1 ? 's' : '') : ''}`, mod.avisos.length ? 'aviso' : 'ok');
    $('#vacio3d').classList.add('oculto');
    const tam = medidasModelo(mod);
    pie(`Modelado en ${(ms / 1000).toFixed(1)} s${tam ? ' · ' + tam : ''}. Haz clic en la pieza o en el plano.${mod.avisos.length ? ' Avisos: ' + mod.avisos.join(' ') : ''}`);
  } else {
    visor3d.vaciar();
    ponerEstado('Sin modelo', 'mal');
    $('#vacio3d').classList.remove('oculto');
    $('#vacio3d').innerHTML = `<div><b>No se pudo modelar esta hoja</b><p>${escapar(mod.mensaje || '')}</p><p class="sutil">${escapar((mod.avisos || []).join(' '))}</p><p class="sutil">Si es un plano de pieza, prueba «Ajustes del modelo». Las listas de planos y los conjuntos no se modelan.</p></div>`;
    pie(mod.mensaje || 'Sin modelo.');
  }
}

// ------------------------------------------------------------------------------------------------- unidades
function unidadReal() {
  const h = estado.hojas[estado.actual]; if (!h || !h.datos) return null;
  const { an, mod } = h.datos;
  const op = h.opciones || {};
  let esc = op.escalaManual || mod.fRef || an.escalaGeneral;
  if (!esc && h.tipo !== 'dxf') return null;
  // unidades de modelo = puntos de la hoja a la escala de referencia
  if (h.tipo === 'dxf') return { k: 1 / (h.hoja.paginaPorUnidad || 1), u: h.hoja.unidades || an.unidades || 'mm' };
  return an.unidades === 'in' ? { k: 1 / 72 / esc, u: 'in' } : { k: 25.4 / 72 / esc, u: 'mm' };
}
function fmt(v) {
  const u = unidadReal(); if (!u) return `${v.toFixed(1)} u`;
  const x = v * u.k;
  return u.u === 'in' ? `${x.toFixed(3)} in` : `${x.toFixed(x < 10 ? 2 : 1)} mm`;
}
function medidasModelo(mod) {
  const p = mod.malla.pos; const mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < p.length; i += 3) for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], p[i + k]); mx[k] = Math.max(mx[k], p[i + k]); }
  if (!unidadReal()) return '';
  return `Tamaño ${fmt(mx[0] - mn[0])} × ${fmt(mx[1] - mn[1])} × ${fmt(mx[2] - mn[2])}`;
}

// ------------------------------------------------------------------------------------------------- selección
function limpiarSeleccion() {
  estado.seleccion = null;
  visor3d.resaltar(null, 'sel'); visor3d.resaltar(null, 'sobre');
  visorPlano.seleccion = null; visorPlano.dibujar();
  $('#ficha').classList.add('oculto');
}
function resaltarEnPlano(grupos, extra = {}) {
  const V = estado.vinculo; const an = estado.hojas[estado.actual].datos.an;
  const r = V.resaltadoDeGrupos(grupos);
  const ents = r.ents.map(id => V.ents.get(id)).filter(Boolean);
  const principalIds = new Set(extra.principales || []);
  visorPlano.seleccion = {
    ents: [
      ...ents.map(e => ({ pts: e.pts, cerrado: e.tipo === 'circulo', color: principalIds.has(e.id) || !principalIds.size ? '#ff6a1a' : '#ff9a52', ancho: principalIds.has(e.id) ? 4.5 : 3.2 })),
      ...(extra.entsExtra || []).map(e => ({ pts: e.pts, cerrado: e.tipo === 'circulo', color: '#ff6a1a', ancho: 4.5 })),
    ],
    rellenos: r.rellenos.map(x => ({ tris: x.tris, color: 'rgba(255,106,26,.2)' })),
    marcas: extra.marcas || [],
  };
  visorPlano.dibujar();
  void an;
  return { ents, porVista: r.porVista };
}

function elegirEnModelo(h) {
  if (!h || !estado.vinculo) { limpiarSeleccion(); return; }
  const V = estado.vinculo, m = V.mod.malla, G = m.grupos[h.grupo];
  visor3d.resaltar([h.grupo], 'sel');
  // marca del punto elegido en cada vista
  const marcas = V.mod.vistas3d.map(vi => { const [x, y] = V.aPagina(vi, [h.punto.x, h.punto.y, h.punto.z]); return { x, y }; });
  const ent0 = G.ent >= 0 ? V.ents.get(G.ent) : null;
  const res = resaltarEnPlano([h.grupo], { principales: ent0 ? [ent0.id] : [], marcas });
  // encuadre «ver en plano»: la línea que define la cara, con su vista alrededor
  let foco = ent0 ? [ent0] : res.ents;
  if (foco.length) {
    visorPlano.irA(cajaFoco(foco, V.vistaAn.get(foco[0].vista)), { margen: 0.15 });
  }
  estado.seleccion = { grupos: [h.grupo], ent: ent0 };
  ficha({ grupo: G, ent: ent0, desde: 'modelo', nEnts: res.ents.length });
}
// Encuadre «ver en plano»: la vista entera si la línea es grande en ella; si es un detalle pequeño, más cerca.
function cajaFoco(ents, v) {
  const c = cajaDeEnts(ents);
  if (!v) return c;
  const tv = Math.max(v.caja.x1 - v.caja.x0, v.caja.y1 - v.caja.y0), te = Math.max(c.x1 - c.x0, c.y1 - c.y0);
  if (te > 0.15 * tv) return v.caja;
  return expandirMin(c, tv * 0.45);
}
function expandirMin(c, minTam) {
  const w = c.x1 - c.x0, h = c.y1 - c.y0, cx = (c.x0 + c.x1) / 2, cy = (c.y0 + c.y1) / 2;
  const W = Math.max(w, minTam), H = Math.max(h, minTam);
  return { x0: cx - W / 2, x1: cx + W / 2, y0: cy - H / 2, y1: cy + H / 2 };
}

function elegirEnPlano(ent, x, y) {
  const V = estado.vinculo;
  if (!V) { if (ent) { visorPlano.seleccion = { ents: [{ pts: ent.pts, cerrado: ent.tipo === 'circulo' }] }; visorPlano.dibujar(); } return; }
  let grupos = [];
  if (ent) grupos = V.gruposDeEntidad(ent);
  let marcas = [];
  if (!grupos.length && !(ent && ent.clase === 'cota')) {
    // zona de una vista: la cara que se ve en ese punto
    const v = visorPlano.vistaEn(x, y);
    const vi = v && V.vistas.get(v.id);
    if (vi) {
      const R = V.mod.rango.map(r => r || [-1, 1]);
      const { o, d } = V.rayoDeVista(vi, x, y, R);
      let hit = visor3d.primeraCara(o, d);
      if (!hit) { const d2 = d.map(c => -c), o2 = o.map((c, k) => d[k] ? 2 * (R[k][0] + R[k][1]) / 2 - c : c); hit = visor3d.primeraCara(o2, d2); }
      if (hit) { grupos = [hit.grupo]; marcas = [{ x, y }]; }
    }
  }
  if (!grupos.length) {
    if (ent) {
      visorPlano.seleccion = { ents: [{ pts: ent.pts, cerrado: ent.tipo === 'circulo', color: '#2f7de1' }] }; visorPlano.dibujar();
      visor3d.resaltar(null, 'sel');
      ficha({ ent, desde: 'plano', sinCara: true });
    } else limpiarSeleccion();
    return;
  }
  visor3d.resaltar(grupos, 'sel');
  resaltarEnPlano(grupos, { principales: ent ? [ent.id] : [], entsExtra: ent ? [ent] : [], marcas });
  estado.seleccion = { grupos, ent };
  ficha({ grupo: V.mod.malla.grupos[grupos[0]], ent, desde: 'plano', n: grupos.length });
}

function pasarEnModelo(h) {
  visor3d.resaltar(h && !(estado.seleccion && estado.seleccion.grupos.includes(h.grupo)) ? [h.grupo] : null, 'sobre');
}
function pasarEnPlano(ent) {
  if (!estado.vinculo || !ent) { visor3d.resaltar(null, 'sobre'); return; }
  clearTimeout(pasarEnPlano.t);
  pasarEnPlano.t = setTimeout(() => {
    const g = estado.vinculo.gruposDeEntidad(ent);
    visor3d.resaltar(g.length ? g : null, 'sobre');
  }, 40);
}

const NOMBRE_TIPO = { linea: 'línea', arco: 'arco', circulo: 'círculo' };
const NOMBRE_CLASE = { visible: 'contorno visible', oculta: 'línea oculta', eje: 'eje de simetría', cota: 'cota o referencia', rayado: 'rayado de corte' };
function ficha({ grupo, ent, desde, sinCara, n }) {
  const V = estado.vinculo; const el = $('#ficha');
  let titulo = 'Cara', filas = [];
  if (grupo) {
    const e = grupo.ent >= 0 ? V.ents.get(grupo.ent) : null;
    if (grupo.agujero) titulo = e && e.tipo === 'circulo' ? 'Agujero cilíndrico' : 'Agujero / vaciado';
    else if (grupo.rev) titulo = e && e.tipo === 'linea' ? superficieRevolucion(e, V) : 'Superficie de revolución (curva)';
    else if (e && e.tipo === 'circulo') titulo = 'Superficie cilíndrica';
    else if (e && e.tipo === 'arco') titulo = 'Superficie curva';
    else titulo = 'Cara plana';
  } else if (ent) titulo = 'Línea del plano';
  const e = ent || (grupo && grupo.ent >= 0 ? V.ents.get(grupo.ent) : null);
  if (e) {
    const vi = V.vistas.get(e.vista);
    filas.push(`Vista: <b>${vi ? escapar(V.nombreVista(vi)) : 'vista ' + (e.vista + 1)}</b>`);
    filas.push(`Línea: <b>${NOMBRE_CLASE[e.clase] || e.clase}</b> (${NOMBRE_TIPO[e.tipo] || e.tipo})`);
    const f = vi ? vi.f : 1;
    if (e.tipo === 'circulo') filas.push(`Diámetro en el plano: <b>Ø ${fmt(2 * e.r * f)}</b>`);
    else if (e.tipo === 'arco') filas.push(`Radio en el plano: <b>R ${fmt(e.r * f)}</b>`);
    else if (e.tipo === 'linea') filas.push(`Longitud en el plano: <b>${fmt(e.L * f)}</b>`);
    if (grupo && grupo.rev && e.tipo === 'linea' && V.mod.eje) {
      const r = radioRevolucion(e, V); if (r) filas.push(`Diámetro de giro: <b>Ø ${fmt(r)}</b>`);
    }
  }
  if (sinCara) filas.push('<span>Esta línea no corresponde a una cara del modelo (cota, eje o detalle).</span>');
  if (n > 1) filas.push(`Caras resaltadas en el modelo: <b>${n}</b>`);
  el.innerHTML = `<h3>${titulo}</h3>${filas.map(f => `<div class="fila">${f}</div>`).join('')}` +
    `<div class="botones">${e ? '<button data-f="plano">Ver en plano</button>' : ''}${grupo ? '<button data-f="modelo">Encuadrar en el modelo</button>' : ''}<button data-f="cerrar">Quitar selección</button></div>`;
  el.classList.remove('oculto');
  el.querySelectorAll('button').forEach(b => b.onclick = () => {
    const f = b.dataset.f;
    if (f === 'cerrar') limpiarSeleccion();
    if (f === 'plano' && e) visorPlano.irA(cajaFoco([e], V.vistaAn.get(e.vista)), { margen: 0.15 });
    if (f === 'modelo' && estado.seleccion) visor3d.enfocarCaja(visor3d.cajaGrupos(estado.seleccion.grupos));
  });
  void desde;
}
function superficieRevolucion(e, V) {
  const ax = V.mod.eje; if (!ax) return 'Superficie de revolución';
  const [x0, y0, x1, y1] = e.pts;
  const paralela = ax.vertical ? Math.abs(x1 - x0) < 0.02 * e.L : Math.abs(y1 - y0) < 0.02 * e.L;
  const perpendicular = ax.vertical ? Math.abs(y1 - y0) < 0.02 * e.L : Math.abs(x1 - x0) < 0.02 * e.L;
  return paralela ? 'Superficie cilíndrica (torneada)' : perpendicular ? 'Cara plana (frontal, torneada)' : 'Superficie cónica (chaflán)';
}
function radioRevolucion(e, V) {
  const ax = V.mod.eje; const vi = V.vistas.get(ax.vista); if (!vi || e.vista !== ax.vista) return null;
  const [x0, y0, x1, y1] = e.pts;
  const paralela = ax.vertical ? Math.abs(x1 - x0) < 0.02 * e.L : Math.abs(y1 - y0) < 0.02 * e.L;
  if (!paralela) return null;
  const d = ax.vertical ? Math.abs((x0 + x1) / 2 - ax.pos) : Math.abs((y0 + y1) / 2 - ax.pos);
  return 2 * d * vi.f;
}

// ------------------------------------------------------------------------------------------------- interfaz
function ponerEstado(t, clase = '') { const e = $('#estado-modelo'); e.textContent = t; e.className = 'pastilla ' + clase; }
function pie(t) { $('#pie-txt').textContent = t; }
function aviso(t) { pie(t); ponerEstado(t.slice(0, 60), 'mal'); }
function escapar(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

$('#b-abrir').onclick = () => $('#f-abrir').click();
$('#f-abrir').onchange = e => { const l = [...e.target.files]; e.target.value = ''; if (l.length) abrirArchivos(l); };
$('#s-hoja').onchange = e => irAHoja(Number(e.target.value));
$('#b-ant').onclick = () => irAHoja(estado.actual - 1);
$('#b-sig').onclick = () => irAHoja(estado.actual + 1);
$('#b-ayuda').onclick = () => $('#dlg-ayuda').showModal();
document.querySelectorAll('.herr3d button').forEach(b => b.onclick = () => {
  if (b.dataset.v === 'ajustar') visor3d.ajustar();
  else if (b.dataset.v) visor3d.verDesde(b.dataset.v);
  else if (b.dataset.t) b.classList.toggle('activo', visor3d.alternar(b.dataset.t));
});
document.querySelectorAll('.herrPlano button').forEach(b => b.onclick = () => {
  const p = b.dataset.p;
  if (p === 'ajustar') visorPlano.ajustar();
  if (p === 'vistas') { visorPlano.mostrarVistas = !visorPlano.mostrarVistas; b.classList.toggle('activo', visorPlano.mostrarVistas); visorPlano.dibujar(); }
  if (p === 'clases') { visorPlano.mostrarClases = !visorPlano.mostrarClases; b.classList.toggle('activo', visorPlano.mostrarClases); $('#leyenda').classList.toggle('oculto', !visorPlano.mostrarClases); visorPlano.dibujar(); }
});

// ajustes del modelo
$('#b-modelo').onclick = () => {
  const h = estado.hojas[estado.actual];
  if (!h || !h.datos) { $('#dlg-ayuda').showModal(); return; }
  const { an, mod } = h.datos; const op = h.opciones || {};
  $('#m-metodo').value = op.metodo || 'auto';
  $('#m-diedro').value = op.diedro ? String(op.diedro) : 'auto';
  $('#m-espesor').value = op.espesorReal || '';
  $('#m-escala').value = op.escalaTexto || '';
  const orto = an.vistas.filter(v => v.tipo !== 'isometrica' && !v.compleja);
  $('#m-principal').innerHTML = '<option value="auto">Automática</option>' + orto.map(v => `<option value="${v.id}">Vista ${v.id + 1}${v.etiqueta ? ' · ' + escapar(v.etiqueta.texto.slice(0, 30)) : ''}</option>`).join('');
  $('#m-principal').value = op.principal != null ? String(op.principal) : 'auto';
  $('#m-vistas').innerHTML = orto.map(v => `<label><input type="checkbox" value="${v.id}" ${op.excluir && op.excluir.includes(v.id) ? '' : 'checked'}> Vista ${v.id + 1}${v.etiqueta ? ' · ' + escapar(v.etiqueta.texto.slice(0, 40)) : ''}${mod.vistas3d.some(x => x.id === v.id) ? '' : ' <span class="sutil">(no usada)</span>'}</label>`).join('') || '<span class="sutil">No hay vistas ortogonales.</span>';
  $('#m-resumen').textContent = mod.ok ? `Ahora: ${({ revolucion: 'revolución', envolvente: 'prismática', extrusion: 'extrusión' })[mod.metodo]}, ${mod.vistas3d.length} vistas, ${mod.tercerDiedro ? 'tercer' : 'primer'} diedro.` : 'Ahora: sin modelo.';
  $('#dlg-modelo').showModal();
};
$('#dlg-modelo').addEventListener('close', async () => {
  if ($('#dlg-modelo').returnValue !== 'aplicar') return;
  const h = estado.hojas[estado.actual]; if (!h) return;
  const op = {};
  const met = $('#m-metodo').value; if (met !== 'auto') op.metodo = met;
  const di = $('#m-diedro').value; if (di !== 'auto') op.diedro = Number(di);
  const pr = $('#m-principal').value; if (pr !== 'auto') op.principal = Number(pr);
  const ex = [...$('#m-vistas').querySelectorAll('input')].filter(i => !i.checked).map(i => Number(i.value)); if (ex.length) op.excluir = ex;
  const esc = $('#m-escala').value.trim();
  if (esc) { const m = esc.match(/(\d+(?:\.\d+)?)\s*[:/]\s*(\d+(?:\.\d+)?)/); if (m) { op.escalaManual = Number(m[1]) / Number(m[2]); op.escalaTexto = esc; } }
  const espR = Number($('#m-espesor').value);
  if (espR > 0) {
    op.espesorReal = espR;
    // a unidades de modelo
    const prev = h.opciones; h.opciones = op; const u = unidadReal(); h.opciones = prev;
    op.espesor = u ? espR / u.k : espR;
  }
  h.opciones = op;
  limpiarSeleccion();
  await modelarHoja(h);
});

// divisor
(() => {
  const d = $('#divisor'), p = $('#panel3d'), main = $('#principal');
  let arr = false;
  d.addEventListener('pointerdown', e => { arr = true; d.setPointerCapture(e.pointerId); d.classList.add('arrastrando'); });
  d.addEventListener('pointermove', e => {
    if (!arr) return;
    const r = main.getBoundingClientRect();
    const vertical = getComputedStyle(main).flexDirection === 'column';
    const f = vertical ? (e.clientY - r.top) / r.height : (e.clientX - r.left) / r.width;
    p.style.flexBasis = (Math.max(0.15, Math.min(0.85, f)) * 100) + '%';
  });
  d.addEventListener('pointerup', () => { arr = false; d.classList.remove('arrastrando'); });
})();

// arrastrar y soltar
(() => {
  let n = 0;
  window.addEventListener('dragenter', e => { if (e.dataTransfer && [...e.dataTransfer.types].includes('Files')) { n++; $('#soltar').classList.remove('oculto'); e.preventDefault(); } });
  window.addEventListener('dragover', e => e.preventDefault());
  window.addEventListener('dragleave', () => { n = Math.max(0, n - 1); if (!n) $('#soltar').classList.add('oculto'); });
  window.addEventListener('drop', e => { e.preventDefault(); n = 0; $('#soltar').classList.add('oculto'); const l = [...(e.dataTransfer.files || [])]; if (l.length) abrirArchivos(l); });
})();

// teclado
window.addEventListener('keydown', e => {
  if (e.target.closest && e.target.closest('input, select, textarea, dialog')) return;
  if (e.ctrlKey && e.key.toLowerCase() === 'o') { e.preventDefault(); $('#f-abrir').click(); return; }
  if (e.key === 'F1') { e.preventDefault(); $('#dlg-ayuda').showModal(); return; }
  if (e.key === 'Escape') limpiarSeleccion();
  else if (e.key === 'f' || e.key === 'F') visor3d.ajustar();
  else if (e.key === 'x' || e.key === 'X') document.querySelector('.herr3d [data-t=rayosx]').click();
  else if (e.key === 'Home') visorPlano.ajustar();
  else if (e.key === 'PageDown') { e.preventDefault(); irAHoja(estado.actual + 1); }
  else if (e.key === 'PageUp') { e.preventDefault(); irAHoja(estado.actual - 1); }
});

// pruebas automáticas
window.__app = { estado, visor3d, visorPlano, abrirArchivos, irAHoja, elegirEnModelo, elegirEnPlano, limpiarSeleccion };
$('#carga').remove();
pie('Listo. Abre un plano PDF o DXF.');
