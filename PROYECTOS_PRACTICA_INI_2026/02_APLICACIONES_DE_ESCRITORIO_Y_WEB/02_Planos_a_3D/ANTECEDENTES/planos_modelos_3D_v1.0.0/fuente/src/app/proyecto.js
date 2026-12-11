/* Proyecto en disco y exportaciones.
   - .p3d: ZIP con proyecto.json y los archivos originales (planos y modelos GLB) en archivos/.
   - Autoguardado en el navegador (IndexedDB) para recuperar el trabajo si se cierra la pestaña sin guardar.
   - Exportar: modelo GLB (con código y nombre de cada pieza en extras), visor HTML autónomo (la propia herramienta con
     el proyecto dentro: un solo archivo, sin conexión) y vínculos pieza → plano en JSON (formato de vinculos_plano.json
     del simulador del pasamanos, coordenadas normalizadas) y CSV. */
import { zipSync, unzipSync, strToU8, strFromU8 } from 'three/addons/libs/fflate.module.js';
import { S } from './estado.js';
import * as ST from './estado.js';
import { bytesAB64, nombreArchivoSeguro, copia } from './util.js';
import { poligonoDe } from './geometria.js';

// ---------------------------------------------------------------- .p3d
export function archivosUsados(P) {
  const ids = new Set();
  for (const p of P.planos) ids.add(p.archivo);
  for (const m of P.modelos) ids.add(m.archivo);
  ids.delete(undefined); ids.delete(null);
  return ids;
}
export function empaquetar(P = S.P, archivos = S.archivos) {
  const usados = archivosUsados(P), indice = [], zip = {};
  for (const id of usados) {
    const a = archivos.get(id); if (!a) continue;
    const ruta = 'archivos/' + id + '__' + nombreArchivoSeguro(a.nombre);
    indice.push({ id, nombre: a.nombre, mime: a.mime, ruta, bytes: a.bytes.length });
    zip[ruta] = [a.bytes, { level: /\.(json|svg|obj|stl|txt|csv)$/i.test(a.nombre) ? 6 : 0 }];
  }
  const datos = Object.assign(copia(P), { archivos: indice, guardado: new Date().toISOString() });
  zip['proyecto.json'] = [strToU8(JSON.stringify(datos)), { level: 6 }];
  zip['LEEME.txt'] = [strToU8('Proyecto de «Planos y modelos 3D» (uso interno ACP).\r\nÁbrelo con PLANOS_MODELOS_3D.html › Abrir proyecto.\r\nproyecto.json: planos, vistas, piezas y ubicaciones; archivos/: planos y modelos originales.\r\n'), { level: 6 }];
  return zipSync(zip);
}
export function desempaquetar(u8) {
  let z;
  try { z = unzipSync(u8); } catch (e) { throw new Error('El archivo no es un proyecto .p3d válido (no es un ZIP).'); }
  if (!z['proyecto.json']) throw new Error('El archivo no contiene proyecto.json.');
  const P = JSON.parse(strFromU8(z['proyecto.json']));
  const archivos = new Map();
  for (const a of P.archivos || []) { const b = z[a.ruta]; if (b) archivos.set(a.id, { nombre: a.nombre, mime: a.mime, bytes: b }); }
  delete P.archivos; delete P.guardado;
  return { P, archivos };
}

// ---------------------------------------------------------------- autoguardado (IndexedDB)
let db = null, desactivado = false;
const persistidos = new Set();
function abrirDB() {
  if (db || desactivado) return Promise.resolve(db);
  return new Promise(res => {
    try {
      const r = indexedDB.open('planos-modelos-3d', 1);
      r.onupgradeneeded = () => r.result.createObjectStore('kv');
      r.onsuccess = () => { db = r.result; res(db); };
      r.onerror = () => { desactivado = true; res(null); };
    } catch (e) { desactivado = true; res(null); }
  });
}
const tx = (modo, fn) => abrirDB().then(d => d ? new Promise((res, rej) => { const t = d.transaction('kv', modo); const s = t.objectStore('kv'); const r = fn(s); t.oncomplete = () => res(r && 'result' in r ? r.result : undefined); t.onerror = () => rej(t.error); }) : null);
export async function autoguardar() {
  try {
    if (!S.P) return false;
    const usados = archivosUsados(S.P);
    for (const id of usados) {
      if (persistidos.has(id)) continue;
      const a = S.archivos.get(id); if (!a) continue;
      await tx('readwrite', s => s.put({ nombre: a.nombre, mime: a.mime, bytes: new Blob([a.bytes]) }, 'archivo:' + id));
      persistidos.add(id);
    }
    await tx('readwrite', s => s.put({ json: JSON.stringify(S.P), fecha: new Date().toISOString(), nombre: S.P.nombre, archivos: [...usados] }, 'proyecto'));
    // archivos que ya no se usan
    const claves = await tx('readonly', s => s.getAllKeys()) || [];
    const sobran = claves.filter(k => typeof k === 'string' && k.startsWith('archivo:') && !usados.has(k.slice(8)));
    if (sobran.length) await tx('readwrite', s => sobran.forEach(k => s.delete(k)));
    sobran.forEach(k => persistidos.delete(k.slice(8)));
    return true;
  } catch (e) { console.warn('[p3d] autoguardado', e); return false; }
}
export function marcarPersistidos(ids) { ids.forEach(i => persistidos.add(i)); }
export function olvidarPersistidos() { persistidos.clear(); }
export async function infoAutoguardado() {
  try { const r = await tx('readonly', s => s.get('proyecto')); return r ? { nombre: r.nombre, fecha: r.fecha } : null; } catch (e) { return null; }
}
export async function recuperarAutoguardado() {
  const r = await tx('readonly', s => s.get('proyecto')); if (!r) return null;
  const P = JSON.parse(r.json), archivos = new Map();
  for (const id of r.archivos || []) {
    const a = await tx('readonly', s => s.get('archivo:' + id));
    if (a) { archivos.set(id, { nombre: a.nombre, mime: a.mime, bytes: new Uint8Array(await a.bytes.arrayBuffer()) }); persistidos.add(id); }
  }
  return { P, archivos };
}
export async function borrarAutoguardado() { try { await tx('readwrite', s => s.clear()); persistidos.clear(); } catch (e) { } }

// ---------------------------------------------------------------- visor HTML autónomo
export function htmlAutonomo(zipBytes, { titulo, modoVisor = true } = {}) {
  const parte = sel => [...document.querySelectorAll(sel)].map(e => e.outerHTML).join('\n');
  const estilo = document.querySelector('style[data-p3d="estilos"]').outerHTML;
  const icono = document.querySelector('link[rel="icon"]');
  const t = (titulo || 'Proyecto') + ' · Planos y modelos 3D';
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' +
    `<title>${esc(t)}</title>\n` + (icono ? icono.outerHTML + '\n' : '') + estilo + '\n</head>\n<body>\n' +
    '<div id="p3d-carga" data-p3d="carga" style="position:fixed;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:10px;background:#0d171e;color:#f0f6f8;font:14px Segoe UI,system-ui,sans-serif;z-index:999"><b style="font-size:18px">' + esc(titulo || 'Planos y modelos 3D') + '</b><span id="p3d-carga-txt" style="color:#afc0c9">Abriendo el proyecto…</span></div>\n' +
    parte('script[data-mod]') + '\n' +
    `<script type="application/octet-stream" data-p3d="proyecto" id="p3d-proyecto" data-modo="${modoVisor ? 'visor' : 'edicion'}">${bytesAB64(zipBytes)}</script>\n` +
    parte('script[data-p3d="cargador"]') + '\n</body>\n</html>\n';
}

// ---------------------------------------------------------------- vínculos (JSON y CSV)
const TIPO_EXPORT = { detalle: 'titulo' };
const TIPO_IMPORT = { titulo: 'detalle' };
export function vinculosJSON() {
  const P = S.P, out = {};
  const pag = (planoId, n) => { const p = ST.plano(planoId); return p && p.paginas[n - 1]; };
  for (const e of P.elementos) {
    const sitios = ST.sitiosPropios(e);
    if (!sitios.length && !e.codigo) continue;
    out[e.id] = {
      codigo: e.codigo || '', nombre: e.nombre || '', conjunto: e.padreId ? ST.etiqueta(ST.elemento(e.padreId)) : '',
      hoja: sitios[0] ? ((pag(sitios[0].planoId, sitios[0].pagina) || {}).hoja || '') : '',
      sitios: sitios.map(s => {
        const pg = pag(s.planoId, s.pagina) || { ancho: 1, alto: 1 }, W = pg.ancho, H = pg.alto;
        const nx = ([x, y]) => [+(x / W).toFixed(5), +(y / H).toFixed(5)];
        const r = { tipo: TIPO_EXPORT[s.tipo] || s.tipo, planoId: s.planoId, plano: (ST.plano(s.planoId) || {}).nombre || '', hoja: pg.hoja || '', pagina: s.pagina, texto: s.texto || '' };
        if (s.tipo === 'contorno') { const pts = poligonoDe(s.trazo, 48); r.puntos = pts.map(nx); r.rect = rectDe(pts.map(nx)); }
        if (s.rect) r.rect = [s.rect[0] / W, s.rect[1] / H, s.rect[2] / W, s.rect[3] / H].map(v => +v.toFixed(5));
        if (s.puntos) { r.puntos = s.puntos.map(nx); r.rect = r.rect || rectDe(r.puntos); }
        if (s.globo) r.globo = [+(s.globo[0] / W).toFixed(5), +(s.globo[1] / H).toFixed(5), +(s.globo[2] / W).toFixed(5)];
        if (s.guia) r.guia = s.guia.map(nx);
        if (s.destino) r.destino = nx(s.destino);
        return r;
      }),
    };
  }
  const p0 = P.planos[0];
  return {
    plano: p0 ? p0.nombre : '', proyecto: P.nombre, generado: new Date().toISOString(),
    paginas: p0 ? p0.paginas.map((p, i) => ({ pagina: i + 1, ancho: p.ancho, alto: p.alto, hoja: p.hoja || null })) : [],
    planos: P.planos.map(p => ({ id: p.id, nombre: p.nombre, paginas: p.paginas.map((x, i) => ({ pagina: i + 1, ancho: x.ancho, alto: x.alto, hoja: x.hoja || null })) })),
    vinculos: out,
    nota: 'Coordenadas normalizadas (0..1) respecto a la página, origen arriba a la izquierda. Generado con «Planos y modelos 3D». Compatible con vinculos_plano.json del simulador del pasamanos (tipos llamada, titulo y lista; además contorno, zona y texto).',
  };
}
const rectDe = pts => { const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; };
export function vinculosCSV() {
  const j = vinculosJSON(), filas = [['codigo', 'nombre', 'conjunto', 'plano', 'hoja', 'pagina', 'tipo', 'texto', 'x0', 'y0', 'x1', 'y1']];
  for (const v of Object.values(j.vinculos)) {
    if (!v.sitios.length) filas.push([v.codigo, v.nombre, v.conjunto, '', '', '', '', '', '', '', '', '']);
    for (const s of v.sitios) filas.push([v.codigo, v.nombre, v.conjunto, s.plano, s.hoja, s.pagina, s.tipo, s.texto, ...(s.rect || ['', '', '', '']).map(x => x === '' ? '' : String(x).replace('.', ','))]);
  }
  const celda = c => { const t = String(c ?? ''); return /[;"\n\r]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
  return '﻿' + filas.map(f => f.map(celda).join(';')).join('\r\n') + '\r\n';
}
// importa vínculos (de este formato o de vinculos_plano.json): por id de elemento o, si no existe, por código
export function importarVinculos(json, planoIdDestino) {
  const P = S.P; let añadidos = 0, elementos = 0, sinPieza = 0;
  // emparejamiento: por id; si no, por código y nombre; si no, por código
  const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/\s+/g, ' ').trim();
  const porCodigo = new Map(), porCodNom = new Map();
  const meter = (m, k, e) => { if (!m.has(k)) m.set(k, []); m.get(k).push(e); };
  for (const e of P.elementos) if (e.codigo) { meter(porCodigo, e.codigo, e); meter(porCodNom, e.codigo + '|' + norm(e.nombre), e); }
  ST.puntoDeshacer();
  for (const [id, v] of Object.entries(json.vinculos || {})) {
    let destino = ST.elemento(id) ? [ST.elemento(id)] : (porCodNom.get(v.codigo + '|' + norm(v.nombre)) || porCodigo.get(v.codigo) || []);
    if (!destino.length) { sinPieza++; continue; }
    // si el código tiene varias piezas (instancias), se vincula la de nivel más alto
    destino = destino.slice(0, 1);
    for (const e of destino) {
      let n = 0;
      for (const s of v.sitios || []) {
        if (s.tipo === 'contorno') continue;
        const planoId = (s.planoId && ST.plano(s.planoId)) ? s.planoId : planoIdDestino;
        const p = ST.plano(planoId); if (!p) continue;
        const pg = p.paginas[(s.pagina || 1) - 1]; if (!pg) continue;
        const W = pg.ancho, H = pg.alto, dn = ([x, y]) => [x * W, y * H];
        const u = { planoId, pagina: s.pagina || 1, tipo: TIPO_IMPORT[s.tipo] || s.tipo, texto: s.texto || '' };
        if (s.rect) u.rect = [s.rect[0] * W, s.rect[1] * H, s.rect[2] * W, s.rect[3] * H];
        if (s.globo) u.globo = [s.globo[0] * W, s.globo[1] * H, s.globo[2] * W];
        if (s.guia) u.guia = s.guia.map(dn);
        if (s.destino) u.destino = dn(s.destino);
        if (s.puntos) u.puntos = s.puntos.map(dn);
        const repetido = e.ubicaciones.some(x => x.planoId === u.planoId && x.pagina === u.pagina && x.tipo === u.tipo && JSON.stringify(x.rect) === JSON.stringify(u.rect));
        if (repetido) continue;
        ST.agregarUbicacion(e.id, u, { deshacer: false }); n++;
      }
      if (n) { elementos++; añadidos += n; }
    }
  }
  return { añadidos, elementos, sinPieza };
}

// ---------------------------------------------------------------- búsqueda del código en el texto de los planos PDF
// Clasifica cada aparición: «CÓDIGO.» al principio de un rótulo → vista de detalle; código suelto con el nombre en la
// misma línea → lista de partes; código suelto → llamada (globo).
export async function buscarCodigo(e, textosPagina) {
  const res = [];
  if (!e.codigo) return res;
  const cod = e.codigo.trim().toUpperCase();
  const tokNom = (e.nombre || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().match(/[A-Z0-9]{3,}/g) || [];
  for (const p of S.P.planos) {
    if (p.tipo !== 'pdf') continue;
    for (let n = 1; n <= p.paginas.length; n++) {
      const items = await textosPagina(p.id, n);
      for (const it of items) {
        const t = it.str.toUpperCase();
        let tipo = null;
        if (t === cod) tipo = 'llamada';
        else if (t.startsWith(cod + '.') && (t.length === cod.length + 1 || /\s/.test(t[cod.length + 1]) || /[A-Z]/.test(t[cod.length + 1]))) tipo = 'detalle';
        if (!tipo) continue;
        // misma línea: textos con la misma base
        const linea = items.filter(o => Math.abs(o.y1 - it.y1) < Math.max(2, it.alto * 0.4)).sort((a, b) => a.x0 - b.x0);
        const txtLinea = linea.map(o => o.str).join(' ');
        const norm = txtLinea.normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase();
        const coincide = tokNom.length && tokNom.filter(tk => norm.includes(tk)).length >= Math.max(1, Math.ceil(tokNom.length * 0.6));
        // un globo va solo; si el número forma parte de una fila de texto, es la lista de partes (si la fila nombra la
        // pieza) o es otro dato (cantidad, cota, nota) y se descarta
        const vecinos = linea.filter(o => o !== it && Math.min(Math.abs(o.x0 - it.x1), Math.abs(it.x0 - o.x1)) < it.alto * 12);
        if (tipo === 'llamada' && vecinos.length) { if (coincide) tipo = 'lista'; else continue; }
        // un rótulo «CÓDIGO. NOMBRE» debe nombrar la pieza (descarta notas numeradas «1. Medidas…»)
        if (tipo === 'detalle' && tokNom.length && !coincide) continue;
        const pad = it.alto * 0.25;
        let u;
        if (tipo === 'llamada') {
          const cx = (it.x0 + it.x1) / 2, cy = (it.y0 + it.y1) / 2, r = Math.max(it.x1 - it.x0, it.alto) * 0.5 + it.alto * 0.45;
          u = { tipo, planoId: p.id, pagina: n, texto: it.str, globo: [cx, cy, r], rect: [cx - r, cy - r, cx + r, cy + r] };
        } else if (tipo === 'detalle') {
          const mismos = linea.filter(o => o.x0 >= it.x0 - 1);
          u = { tipo, planoId: p.id, pagina: n, texto: mismos.map(o => o.str).join(' ').slice(0, 120), rect: [it.x0 - pad, Math.min(...mismos.map(o => o.y0)) - pad, Math.max(...mismos.map(o => o.x1)) + pad, it.y1 + pad] };
        } else {
          u = { tipo, planoId: p.id, pagina: n, texto: txtLinea.slice(0, 160), rect: [Math.min(...linea.map(o => o.x0)) - pad, Math.min(...linea.map(o => o.y0)) - pad, Math.max(...linea.map(o => o.x1)) + pad, Math.max(...linea.map(o => o.y1)) + pad] };
        }
        // la misma fila puede contener el código dos veces (ÍTEM y CANTIDAD): una sola ubicación por zona
        if (res.some(x => x.planoId === u.planoId && x.pagina === u.pagina && solapan(x.rect, u.rect))) continue;
        res.push(u);
      }
    }
  }
  return res;
}
// dos recuadros se solapan si su intersección cubre al menos el 30 % del menor
export function solapan(a, b) {
  if (!a || !b) return false;
  const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), hh = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
  if (w <= 0 || hh <= 0) return false;
  const area = r => (r[2] - r[0]) * (r[3] - r[1]);
  return w * hh >= 0.3 * Math.min(area(a), area(b));
}

// ---------------------------------------------------------------- escala escrita junto a una vista
// «ESCALA 1:5», «ESC. 1:20», «ESCALA 2:1», «ESCALA 1 1/2"=1'-0"» (pulgadas por pie)
export function leerEscalaTexto(txt) {
  const t = txt.replace(/\s+/g, ' ').toUpperCase();
  let m = /ESC(?:ALA|\.)?\s*:?\s*(\d+(?:[.,]\d+)?)\s*[:\/]\s*(\d+(?:[.,]\d+)?)/.exec(t);
  if (m) { const a = +m[1].replace(',', '.'), b = +m[2].replace(',', '.'); if (a > 0 && b > 0) return { n: b / a, texto: m[1] + ':' + m[2] }; }
  m = /(?:ESC(?:ALA|\.)?\s*:?\s*)?(\d+\s+\d+\/\d+|\d+\/\d+|\d+(?:[.,]\d+)?)\s*(?:"|''|”|IN)\s*=\s*1\s*(?:'|’|FT)/.exec(t);
  if (m) {
    const s = m[1].trim(); let v;
    if (/^\d+\s+\d+\/\d+$/.test(s)) { const [e, f] = s.split(/\s+/); const [a, b] = f.split('/').map(Number); v = +e + a / b; }
    else if (/^\d+\/\d+$/.test(s)) { const [a, b] = s.split('/').map(Number); v = a / b; }
    else v = +s.replace(',', '.');
    if (v > 0) return { n: 12 / v, texto: s + '"=1\'' };
  }
  return null;
}
export async function detectarEscala(planoId, pagina, rect, textosPagina) {
  const items = await textosPagina(planoId, pagina); if (!items.length) return null;
  const [x0, y0, x1, y1] = rect, mx = (x1 - x0) * 0.08, my = (y1 - y0) * 0.15;
  const dentro = items.filter(o => o.x1 >= x0 - mx && o.x0 <= x1 + mx && o.y1 >= y0 - my && o.y0 <= y1 + my);
  // líneas de texto (misma base), de abajo arriba: el rótulo de escala suele ir bajo la vista
  const lineas = [];
  for (const o of dentro.sort((a, b) => a.y1 - b.y1 || a.x0 - b.x0)) {
    const l = lineas.find(l => Math.abs(l.y - o.y1) < Math.max(2, o.alto * 0.5) && o.x0 - l.x1 < o.alto * 6);
    if (l) { l.txt += ' ' + o.str; l.x1 = Math.max(l.x1, o.x1); } else lineas.push({ y: o.y1, x1: o.x1, txt: o.str });
  }
  lineas.sort((a, b) => b.y - a.y);
  for (const l of lineas) { const r = leerEscalaTexto(l.txt); if (r) return r; }
  return null;
}
