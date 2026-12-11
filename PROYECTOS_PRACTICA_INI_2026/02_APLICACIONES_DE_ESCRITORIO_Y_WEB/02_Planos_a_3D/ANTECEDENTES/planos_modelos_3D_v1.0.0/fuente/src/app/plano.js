/* Visor de planos (panel derecho). Basado en el visor del plano del simulador del pasamanos (pm-plano.js):
   - pdf.js incluido en el archivo; el worker se arranca como script clásico (funciona abierto con doble clic);
   - cada hoja se dibuja solo en la zona visible y, mientras se arrastra o amplía, se transforma el último mapa de bits;
   - el resaltado se dibuja en SVG encima, en coordenadas de la página, y sigue en su sitio con cualquier zoom.
   Además del PDF admite imágenes (PNG, JPG, WEBP, GIF, BMP, SVG y TIFF de varias páginas) y las herramientas para
   trazar piezas, marcar ubicaciones, definir vistas con su escala y origen, calibrar y medir. */
import { h, sv, clamp, crearEmisor, aviso, num, mm, ICONOS, dentroPoligono, cajaDe, esperar } from './util.js';
import { detectarContorno } from './varita.js';
import { poligonoDe } from './geometria.js';
import * as ST from './estado.js';
import UTIF from 'three/addons/libs/utif.module.js';

export const PL = crearEmisor();
const docs = new Map();             // planoId → { tipo, doc, imagenes:[], paginas:[[w,h]], textos: Map }
const vista = { esc: 0.3, ox: 0, oy: 0 };
let actual = { planoId: null, pagina: 1 };
let herramienta = 'mano';
const op = { verTodo: false, seguir: true, tipoZona: 'llamada', umbral: 170, cierre: 1, modoHueco: false };
let sitioActivo = null;             // { elementoId, idx, sitios, propio, de }
let el = {};                        // referencias del DOM

// ---------------------------------------------------------------- pdf.js
let pdfjs = null, cargandoPdfjs = null;
const workerClasico = wkTxt => new Promise(res => {
  // Edge y Chrome no dejan que un worker cargue módulos desde file://: se quita el «export» final del worker de pdf.js
  // (no importa nada) y se arranca como script clásico; pdf.js espera su aviso «ready».
  const txt = wkTxt.replace(/export\s*\{\s*WorkerMessageHandler\s*\};?\s*$/, '').replace(/import\.meta\.url/g, 'self.location.href');
  if (/\bexport\s*\{/.test(txt.slice(-400))) return res(null);
  let w; try { w = new Worker(URL.createObjectURL(new Blob([txt], { type: 'text/javascript' }))); } catch (e) { return res(null); }
  const fin = ok => { clearTimeout(t); w.removeEventListener('message', alMensaje); if (!ok) w.terminate(); res(ok ? w : null); };
  const alMensaje = e => { if (e.data && e.data.action === 'ready') fin(true); };
  const t = setTimeout(() => fin(false), 20000);
  w.addEventListener('message', alMensaje); w.addEventListener('error', () => fin(false), { once: true });
});
export function cargarPdfjs() {
  if (pdfjs) return Promise.resolve(pdfjs);
  if (cargandoPdfjs) return cargandoPdfjs;
  cargandoPdfjs = (async () => {
    const lib = await import(window.__p3dModulo('pdfjs/pdf.min.mjs'));
    const wkTxt = window.__p3dTexto('pdfjs/pdf.worker.min.mjs');
    const port = await workerClasico(wkTxt);
    if (port) lib.GlobalWorkerOptions.workerPort = port;
    else { const u = URL.createObjectURL(new Blob([wkTxt], { type: 'text/javascript' })); globalThis.pdfjsWorker = await import(u); lib.GlobalWorkerOptions.workerSrc = u; }
    pdfjs = lib; return lib;
  })().catch(e => { cargandoPdfjs = null; throw e; });
  return cargandoPdfjs;
}

// ---------------------------------------------------------------- documentos
export function tipoDeArchivo(nombre, mime) {
  const ext = (nombre.match(/\.([^.]+)$/) || [, ''])[1].toLowerCase();
  if (ext === 'pdf' || mime === 'application/pdf') return 'pdf';
  if (['png', 'jpg', 'jpeg', 'webp', 'gif', 'bmp', 'svg', 'tif', 'tiff'].includes(ext) || /^image\//.test(mime || '')) return 'imagen';
  return null;
}
const MIME = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif', bmp: 'image/bmp', svg: 'image/svg+xml', tif: 'image/tiff', tiff: 'image/tiff', pdf: 'application/pdf' };
export const mimeDe = nombre => MIME[(nombre.match(/\.([^.]+)$/) || [, ''])[1].toLowerCase()] || 'application/octet-stream';

// abre el archivo de un plano y devuelve sus páginas [{ancho, alto}]
export async function abrirDocumento(planoId, archivo) {
  const tipo = tipoDeArchivo(archivo.nombre, archivo.mime);
  if (tipo === 'pdf') {
    const lib = await cargarPdfjs();
    // el worker es compartido: hay que esperar a que terminen de cerrarse los documentos anteriores
    await destruccion;
    // pdf.js se queda con el ArrayBuffer que recibe: se le pasa una copia para conservar el original
    const doc = await lib.getDocument({ data: archivo.bytes.slice(), isEvalSupported: false, enableXfa: false }).promise;
    const paginas = [];
    for (let i = 1; i <= doc.numPages; i++) { const vp = (await doc.getPage(i)).getViewport({ scale: 1 }); paginas.push([vp.width, vp.height]); }
    docs.set(planoId, { tipo, doc, paginas, textos: new Map() });
    return paginas.map(([w, hh]) => ({ ancho: w, alto: hh }));
  }
  if (tipo === 'imagen') {
    let imagenes;
    if (/tiff?$/i.test(archivo.nombre) || archivo.mime === 'image/tiff') imagenes = decodificarTiff(archivo.bytes);
    else imagenes = [await cargarImagen(archivo.bytes, archivo.mime || mimeDe(archivo.nombre))];
    docs.set(planoId, { tipo, imagenes, paginas: imagenes.map(i => [i.ancho, i.alto]), textos: new Map() });
    return imagenes.map(i => ({ ancho: i.ancho, alto: i.alto }));
  }
  throw new Error('Formato de plano no admitido: ' + archivo.nombre + '. Usa PDF o una imagen (PNG, JPG, TIFF, SVG…).');
}
async function cargarImagen(bytes, mime) {
  const url = URL.createObjectURL(new Blob([bytes], { type: mime }));
  const img = new Image(); img.decoding = 'async'; img.src = url;
  await img.decode();
  let w = img.naturalWidth, hh = img.naturalHeight;
  if (mime === 'image/svg+xml' && (!w || !hh)) { w = 1600; hh = 1131; }
  return { fuente: img, ancho: w, alto: hh };
}
function decodificarTiff(bytes) {
  const buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  const ifds = UTIF.decode(buf);
  const out = [];
  for (const ifd of ifds) {
    UTIF.decodeImage(buf, ifd, ifds);
    if (!ifd.width || !ifd.height) continue;
    const rgba = UTIF.toRGBA8(ifd);
    const c = document.createElement('canvas'); c.width = ifd.width; c.height = ifd.height;
    c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rgba.buffer, rgba.byteOffset, ifd.width * ifd.height * 4), ifd.width, ifd.height), 0, 0);
    out.push({ fuente: c, ancho: ifd.width, alto: ifd.height });
  }
  if (!out.length) throw new Error('No se pudo leer el TIFF.');
  return out;
}
// Precarga (como el simulador): unos segundos después de abrir un PDF se prepara en el worker la lista de operaciones de
// dibujo de cada hoja, que es lo más lento (varios segundos por hoja la primera vez). Así ir a una pieza es inmediato.
const precargados = new Set();
export function precargar(planoId, retraso = 2500) {
  const d = docs.get(planoId); if (!d || d.tipo !== 'pdf' || precargados.has(planoId)) return;
  precargados.add(planoId);
  setTimeout(() => {
    const ir = async () => {
      for (let i = 1; i <= d.paginas.length; i++) {
        if (!docs.has(planoId)) return;
        try { const pg = await d.doc.getPage(i); await pg.getOperatorList(); } catch (e) { /* se preparará al dibujarla */ }
      }
      PL.emit('precargado', planoId);
    };
    if (window.requestIdleCallback) requestIdleCallback(ir, { timeout: 8000 }); else ir();
  }, retraso);
}
// pdf.js 6: un documento se destruye con su tarea de carga; abrir otro antes de que termine falla («the worker is being
// destroyed»), por eso las aperturas esperan a «destruccion»
let destruccion = Promise.resolve();
export function cerrarDocumento(planoId) {
  precargados.delete(planoId);
  const d = docs.get(planoId);
  if (d && d.doc) { const p = Promise.resolve().then(() => d.doc.loadingTask.destroy()).catch(() => {}); destruccion = destruccion.then(() => p); }
  docs.delete(planoId); limpiarCache(planoId);
}
export function cerrarTodos() { for (const id of [...docs.keys()]) cerrarDocumento(id); actual = { planoId: null, pagina: 1 }; sitioActivo = null; }
const tamPag = (planoId, pagina) => { const d = docs.get(planoId); return d && d.paginas[pagina - 1] ? d.paginas[pagina - 1] : [1000, 700]; };

// dibuja una página con la transformación dada (px de lienzo por unidad de página y desplazamiento en px de lienzo)
async function dibujarPagina(ctx, planoId, pagina, esc, ox, oy) {
  const d = docs.get(planoId); if (!d) return;
  const [pw, ph] = tamPag(planoId, pagina);
  ctx.fillStyle = '#ffffff'; ctx.fillRect(ox, oy, pw * esc, ph * esc);
  if (d.tipo === 'pdf') {
    const page = await d.doc.getPage(pagina);
    const vp = page.getViewport({ scale: esc, offsetX: ox, offsetY: oy });
    await page.render({ canvasContext: ctx, viewport: vp, background: 'rgba(0,0,0,0)' }).promise;
  } else {
    const im = d.imagenes[pagina - 1];
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = esc < 1 ? 'high' : 'medium';
    ctx.drawImage(im.fuente, ox, oy, pw * esc, ph * esc);
  }
}

// textos de una página PDF (unidades de página, origen arriba a la izquierda)
export async function textosPagina(planoId, pagina) {
  const d = docs.get(planoId); if (!d || d.tipo !== 'pdf') return [];
  if (d.textos.has(pagina)) return d.textos.get(pagina);
  const pg = await d.doc.getPage(pagina), vp = pg.getViewport({ scale: 1 }), tc = await pg.getTextContent();
  const out = [];
  for (const it of tc.items) {
    if (!it.str || !it.str.trim()) continue;
    const [x, y] = vp.convertToViewportPoint(it.transform[4], it.transform[5]);
    const alto = Math.hypot(it.transform[2], it.transform[3]) || 8;
    out.push({ str: it.str.trim(), x0: x, y0: y - alto, x1: x + (it.width || alto * it.str.length * 0.5), y1: y, alto });
  }
  d.textos.set(pagina, out); return out;
}
export const esPdf = planoId => { const d = docs.get(planoId); return !!(d && d.tipo === 'pdf'); };

// ---------------------------------------------------------------- interfaz
const HERRAMIENTAS = [
  ['mano', 'Mano: desplazar y elegir piezas en el plano (V)', 'v'],
  ['rect', 'Rectángulo: arrastra para trazar una pieza (R)', 'r'],
  ['poligono', 'Polígono: clic en cada vértice; doble clic, Intro o clic en el primero para cerrar (P)', 'p'],
  ['circulo', 'Círculo: arrastra desde el centro (C)', 'c'],
  ['varita', 'Contorno automático: clic dentro de una pieza cerrada del dibujo (W)', 'w'],
  ['editar', 'Editar vértices de la pieza seleccionada: arrastra; Alt+clic borra un vértice (E)', 'e'],
  ['zona', 'Ubicación: arrastra un recuadro sobre un globo, una vista de detalle o la lista de partes (U)', 'u'],
  ['vista', 'Vista: recuadra una vista del plano (planta, alzado…) para darle escala y orientación (Q)', 'q'],
  ['origen', 'Origen: clic en el punto de referencia de la vista (O)', 'o'],
  ['escala', 'Escala: clic en dos puntos de una cota conocida (K)', 'k'],
  ['medir', 'Medir: clic en dos puntos (M)', 'm'],
];
export const TECLAS_HERRAMIENTA = Object.fromEntries(HERRAMIENTAS.map(([id, , k]) => [k, id]));
const PISTAS = {
  mano: 'Arrastra para desplazar · rueda para ampliar · clic en una pieza marcada para seleccionarla',
  rect: 'Arrastra de una esquina a la opuesta. La pieza se crea en la vista que contiene el trazo.',
  poligono: 'Clic en cada vértice · Mayús: horizontal/vertical · doble clic, Intro o clic en el primer vértice para cerrar · Retroceso borra el último · Esc cancela',
  circulo: 'Pulsa en el centro y arrastra hasta el borde.',
  varita: 'Clic dentro de una zona cerrada del dibujo. Si se escapa por un hueco, sube «Cierre»; amplía la vista para más precisión.',
  editar: 'Arrastra los vértices de la pieza seleccionada · arrastra un punto medio para añadir vértice · Alt+clic borra un vértice',
  zona: 'Arrastra un recuadro. Se añade como ubicación de la pieza seleccionada.',
  vista: 'Recuadra una vista completa del plano (con sus cotas). Después indica tipo, escala y origen.',
  origen: 'Clic en el punto que será el origen (0, 0) de la vista: un eje, una esquina o un punto de referencia.',
  escala: 'Clic en los dos extremos de una cota conocida y escribe su valor real.',
  medir: 'Clic en dos puntos. La distancia usa la escala de la vista.',
};

export function crearPanel(contenedor) {
  const boton = (icono, titulo, fn, cls = '') => h('button', { type: 'button', class: 'p3d-ico ' + cls, title: titulo, 'aria-label': titulo, html: ICONOS[icono], onclick: fn });
  el.selPlano = h('select', { class: 'p3d-sel', 'aria-label': 'Plano', title: 'Plano' });
  el.selPagina = h('select', { class: 'p3d-sel', 'aria-label': 'Hoja', title: 'Hoja' });
  el.zoom = h('span', { class: 'pp-zoom', title: 'Ampliación respecto a la hoja completa' }, '');
  el.btnIr = h('button', { type: 'button', class: 'p3d-btn chico', html: ICONOS.objetivo + '<span>Ir a la pieza</span>', title: 'Centrar la ubicación de la pieza seleccionada', onclick: () => { if (sitioActivo) enfocarSitio(sitioActivo.sitios[sitioActivo.idx]); } });
  el.btnSeguir = h('button', { type: 'button', class: 'p3d-ico activo', html: ICONOS.fijar, title: 'Seguir la selección: al elegir una pieza, el plano va a su ubicación', 'aria-pressed': 'true', onclick: () => { op.seguir = !op.seguir; el.btnSeguir.classList.toggle('activo', op.seguir); el.btnSeguir.setAttribute('aria-pressed', op.seguir); } });
  el.btnTodo = h('button', { type: 'button', class: 'p3d-ico', html: ICONOS.todo, title: 'Ver en el plano todas las piezas y vistas marcadas (y elegirlas con un clic)', 'aria-pressed': 'false', onclick: () => { verTodo(!op.verTodo); } });
  const cab = h('div', { class: 'pp-cab' },
    h('div', { class: 'pp-cab-izq' }, el.selPlano, boton('izq', 'Hoja anterior', () => irPagina(actual.pagina - 1)), el.selPagina, boton('der', 'Hoja siguiente', () => irPagina(actual.pagina + 1))),
    h('div', { class: 'pp-cab-der' }, boton('menos', 'Alejar', () => zoomCentro(1 / 1.4)), el.zoom, boton('mas', 'Acercar', () => zoomCentro(1.4)), boton('ajustar', 'Ajustar hoja', () => ajustar()), el.btnIr, el.btnTodo, el.btnSeguir));
  el.ficha = h('div', { class: 'pp-ficha', hidden: true });
  el.herr = h('div', { class: 'pp-herr', role: 'toolbar', 'aria-label': 'Herramientas del plano', 'aria-orientation': 'vertical' },
    HERRAMIENTAS.map(([id, t]) => h('button', { type: 'button', class: 'p3d-ico' + (id === 'mano' ? ' activo' : ''), 'data-herr': id, title: t, 'aria-label': t, html: ICONOS[id], onclick: () => usarHerramienta(id) })));
  el.lienzo = h('canvas', { class: 'pp-lienzo', 'aria-hidden': 'true' });
  el.svg = sv('svg', { class: 'pp-svg', 'aria-hidden': 'true' });
  el.estado = h('div', { class: 'pp-estado', role: 'status', hidden: true });
  el.vacio = h('div', { class: 'pp-vacio' },
    h('div', { html: ICONOS.plano }), h('b', { text: 'Aún no hay planos' }),
    h('p', { text: 'Pulsa «+ Plano» o arrastra aquí un PDF o una imagen (PNG, JPG, TIFF, SVG).' }));
  el.area = h('div', { class: 'pp-area', tabindex: '0', 'aria-label': 'Hoja del plano. Arrastra para desplazar y usa la rueda para ampliar.' }, el.lienzo, el.svg, el.estado, el.vacio);
  el.pista = h('div', { class: 'pp-pista' });
  el.opHerr = h('div', { class: 'pp-opherr' });
  el.panel = h('section', { class: 'pp', 'aria-label': 'Plano' }, cab, el.ficha, h('div', { class: 'pp-cuerpo' }, el.herr, h('div', { class: 'pp-centro' }, el.area, h('div', { class: 'pp-pie' }, el.pista, el.opHerr))));
  contenedor.append(el.panel);
  el.selPlano.addEventListener('change', () => mostrarPagina(el.selPlano.value, 1, { ajustar: true }));
  el.selPagina.addEventListener('change', () => irPagina(+el.selPagina.value));
  instalarEventos();
  new ResizeObserver(() => { vistaPrevia(); programarRender(); }).observe(el.area);
  actualizarPista();
  return el.panel;
}

// ---------------------------------------------------------------- navegación
const tam = () => { const r = el.area.getBoundingClientRect(); return { w: Math.max(50, r.width), h: Math.max(50, r.height) }; };
const ESC_MIN = 0.005, ESC_MAX = 40;
export function ajustar() {
  if (!actual.planoId) return;
  const { w, h: hh } = tam(), [pw, ph] = tamPag(actual.planoId, actual.pagina);
  vista.esc = Math.min(w / pw, hh / ph) * 0.96; vista.ox = (w - pw * vista.esc) / 2; vista.oy = (hh - ph * vista.esc) / 2;
  vistaPrevia(); programarRender(true);
}
function zoomEn(f, cx, cy) {
  const e2 = clamp(vista.esc * f, ESC_MIN, ESC_MAX); f = e2 / vista.esc;
  vista.ox = cx - (cx - vista.ox) * f; vista.oy = cy - (cy - vista.oy) * f; vista.esc = e2;
  vistaPrevia(); programarRender();
}
function zoomCentro(f) { const { w, h: hh } = tam(); zoomEn(f, w / 2, hh / 2); }
export function enfocarCaja(x0, y0, x1, y1, { margen = 0.18, minimo = 0.08 } = {}) {
  const { w, h: hh } = tam(), [pw, ph] = tamPag(actual.planoId, actual.pagina), ref = Math.max(pw, ph);
  const bw = Math.max((x1 - x0) * (1 + 2 * margen), ref * minimo), bh = Math.max((y1 - y0) * (1 + 2 * margen), ref * minimo * 0.65);
  vista.esc = clamp(Math.min(w / bw, hh / bh), ESC_MIN, ESC_MAX * 0.6);
  vista.ox = w / 2 - (x0 + x1) / 2 * vista.esc; vista.oy = hh / 2 - (y0 + y1) / 2 * vista.esc;
  vistaPrevia(); programarRender(true);
}
export async function mostrarPagina(planoId, pagina = 1, { ajustar: aj = true } = {}) {
  if (!docs.has(planoId)) return false;
  const cambioPlano = planoId !== actual.planoId;
  const n = docs.get(planoId).paginas.length;
  actual = { planoId, pagina: clamp(pagina | 0, 1, n) };
  if (cambioPlano) rellenarPaginas();
  el.selPlano.value = planoId; el.selPagina.value = String(actual.pagina);
  el.vacio.hidden = true;
  if (aj) ajustar(); else { vistaPrevia(); programarRender(true); }
  PL.emit('pagina', actual);
  return true;
}
function irPagina(n) { if (!actual.planoId) return; const t = docs.get(actual.planoId).paginas.length; n = clamp(n | 0, 1, t); if (n !== actual.pagina) mostrarPagina(actual.planoId, n); }
export const paginaActual = () => ({ ...actual });

export function rellenarPlanos() {
  const P = ST.S.P;
  el.selPlano.replaceChildren(...P.planos.map(p => h('option', { value: p.id, text: p.nombre })));
  if (actual.planoId && !docs.has(actual.planoId)) actual = { planoId: null, pagina: 1 };
  if (actual.planoId) el.selPlano.value = actual.planoId;
  el.vacio.hidden = P.planos.length > 0;
  if (!P.planos.length) { actual = { planoId: null, pagina: 1 }; el.selPagina.replaceChildren(); limpiarLienzo(); dibujarCapa(); }
  rellenarPaginas();
}
function rellenarPaginas() {
  const p = actual.planoId && ST.plano(actual.planoId);
  el.selPagina.replaceChildren(...(p ? p.paginas.map((pg, i) => h('option', { value: i + 1, text: pg.hoja ? pg.hoja : 'Hoja ' + (i + 1) })) : []));
  if (p) el.selPagina.value = String(actual.pagina);
  el.selPagina.disabled = !p || p.paginas.length < 2;
}

// ---------------------------------------------------------------- dibujo con caché (como pm-plano.js)
let ultimo = null, ocupado = false, pendiente = false, temporizador = 0;
const imagenes = new Map();           // 'plano:pagina' → { lienzo, esc, ox, oy, w, h, dpr }
const clave = () => actual.planoId + ':' + actual.pagina;
function limpiarCache(planoId) { for (const k of [...imagenes.keys()]) if (!planoId || k.startsWith(planoId + ':')) imagenes.delete(k); }
function limpiarLienzo() { ultimo = null; el.lienzo.getContext('2d').clearRect(0, 0, el.lienzo.width, el.lienzo.height); }
function mostrarImagen(k) {
  const im = imagenes.get(k);
  if (!im) { limpiarLienzo(); return false; }
  el.lienzo.width = im.lienzo.width; el.lienzo.height = im.lienzo.height; el.lienzo.style.width = im.w + 'px'; el.lienzo.style.height = im.h + 'px';
  el.lienzo.getContext('2d').drawImage(im.lienzo, 0, 0);
  ultimo = { k, esc: im.esc, ox: im.ox, oy: im.oy };
  return true;
}
function vistaPrevia() {
  if (!actual.planoId) { dibujarCapa(); return; }
  const k = clave();
  if (!ultimo || ultimo.k !== k) mostrarImagen(k);
  if (ultimo && ultimo.k === k) {
    const f = vista.esc / ultimo.esc;
    el.lienzo.style.transform = `translate(${vista.ox - ultimo.ox * f}px, ${vista.oy - ultimo.oy * f}px) scale(${f})`;
  } else el.lienzo.style.transform = '';
  dibujarCapa();
  const { w, h: hh } = tam(), [pw, ph] = tamPag(actual.planoId, actual.pagina), aj = Math.min(w / pw, hh / ph) * 0.96;
  el.zoom.textContent = Math.round(vista.esc / aj * 100) + ' %';
}
function programarRender(inmediato) { clearTimeout(temporizador); temporizador = setTimeout(renderizar, inmediato ? 0 : 200); }
let esperas = [];
async function renderizar() {
  if (!actual.planoId || !docs.has(actual.planoId)) return;
  if (ocupado) { pendiente = true; return; }
  ocupado = true; pendiente = false;
  const foto = { k: clave(), planoId: actual.planoId, pagina: actual.pagina, esc: vista.esc, ox: vista.ox, oy: vista.oy };
  if (!imagenes.has(foto.k)) { el.estado.hidden = false; el.estado.textContent = 'Dibujando la hoja…'; }
  try {
    const { w, h: hh } = tam(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    const fuera = document.createElement('canvas'); fuera.width = Math.round(w * dpr); fuera.height = Math.round(hh * dpr);
    const ctx = fuera.getContext('2d', { willReadFrequently: false });
    ctx.fillStyle = '#5d6a71'; ctx.fillRect(0, 0, fuera.width, fuera.height);
    await dibujarPagina(ctx, foto.planoId, foto.pagina, foto.esc * dpr, foto.ox * dpr, foto.oy * dpr);
    imagenes.delete(foto.k); imagenes.set(foto.k, { lienzo: fuera, esc: foto.esc, ox: foto.ox, oy: foto.oy, w, h: hh, dpr });
    while (imagenes.size > 6) imagenes.delete(imagenes.keys().next().value);
    if (clave() === foto.k) { mostrarImagen(foto.k); vistaPrevia(); el.estado.hidden = true; }
    PL.emit('render', foto);
  } catch (e) {
    console.error('[p3d] plano: dibujo', e);
    el.estado.hidden = false; el.estado.textContent = 'No se pudo dibujar la hoja. Pulsa «Ajustar hoja» para reintentar.';
  } finally {
    ocupado = false;
    const cambio = clave() !== foto.k || Math.abs(vista.esc - foto.esc) > 1e-9 || Math.abs(vista.ox - foto.ox) > 0.5 || Math.abs(vista.oy - foto.oy) > 0.5;
    if (pendiente || cambio) programarRender(true);
    else { const e = esperas; esperas = []; e.forEach(f => f()); }
  }
}
// espera a que el mapa de bits mostrado corresponda exactamente a la vista actual
export function renderListo() {
  const im = imagenes.get(clave());
  if (im && !ocupado && Math.abs(im.esc - vista.esc) < 1e-9 && Math.abs(im.ox - vista.ox) < 0.5 && Math.abs(im.oy - vista.oy) < 0.5) return Promise.resolve();
  return new Promise(r => { esperas.push(r); programarRender(true); });
}

// imagen de la zona de una vista para dibujarla en 3D: líneas del plano sobre fondo transparente
export async function rasterizarVista(v, maxPx = 2048) {
  if (!docs.has(v.planoId) || !v.rect) return null;
  const [x0, y0, x1, y1] = v.rect, w = x1 - x0, hh = y1 - y0;
  const d = docs.get(v.planoId);
  let s = maxPx / Math.max(w, hh); if (d.tipo === 'pdf') s = Math.min(s, 6);
  const c = document.createElement('canvas'); c.width = Math.max(2, Math.round(w * s)); c.height = Math.max(2, Math.round(hh * s));
  const ctx = c.getContext('2d', { willReadFrequently: true });
  await dibujarPagina(ctx, v.planoId, v.pagina, s, -x0 * s, -y0 * s);
  const img = ctx.getImageData(0, 0, c.width, c.height), p = img.data;
  for (let i = 0; i < p.length; i += 4) {
    const lum = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2];
    const a = clamp((255 - lum) * 1.7, 0, 255);
    p[i] = p[i] * 0.55; p[i + 1] = p[i + 1] * 0.55; p[i + 2] = p[i + 2] * 0.6; p[i + 3] = a;
  }
  ctx.putImageData(img, 0, 0);
  return c;
}
// imagen opaca de una zona de la hoja (para detectar piezas): ImageData y la transformación píxel → página
export async function imagenRegion(planoId, pagina, rect, maxPx = 2400) {
  const [x0, y0, x1, y1] = rect, w = x1 - x0, hh = y1 - y0, d = docs.get(planoId);
  let s = maxPx / Math.max(w, hh); if (d && d.tipo === 'pdf') s = Math.min(s, 8);
  const c = document.createElement('canvas'); c.width = Math.max(2, Math.round(w * s)); c.height = Math.max(2, Math.round(hh * s));
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, c.width, c.height);
  await dibujarPagina(ctx, planoId, pagina, s, -x0 * s, -y0 * s);
  return { img: ctx.getImageData(0, 0, c.width, c.height), s, x0, y0 };
}
// miniatura de una página (para la lista de planos)
export async function miniatura(planoId, pagina, ancho = 160) {
  const [pw, ph] = tamPag(planoId, pagina); const s = ancho / pw;
  const c = document.createElement('canvas'); c.width = Math.round(pw * s); c.height = Math.round(ph * s);
  await dibujarPagina(c.getContext('2d'), planoId, pagina, s, 0, 0);
  return c;
}

// ---------------------------------------------------------------- conversión pantalla ↔ página
const aPagina = (cx, cy) => [(cx - vista.ox) / vista.esc, (cy - vista.oy) / vista.esc];
const X = x => vista.ox + x * vista.esc, Y = y => vista.oy + y * vista.esc;
function puntoEvento(e) { const r = el.area.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }

// ---------------------------------------------------------------- capa SVG
function caminoPoligono(pts) { return pts.length ? 'M' + pts.map(([x, y]) => X(x).toFixed(1) + ',' + Y(y).toFixed(1)).join('L') + 'Z' : ''; }
function caminoTrazo(t) {
  let d = caminoPoligono(poligonoDe(t, 96));
  for (const hu of t.huecos || []) d += caminoPoligono(poligonoDe(hu, 48));
  return d;
}
function centroSitio(s) {
  if (s.tipo === 'contorno') { const pts = poligonoDe(s.trazo, 48); const [a, b, c, d] = cajaDe(pts); return [(a + c) / 2, (b + d) / 2]; }
  if (s.globo) return [s.globo[0], s.globo[1]];
  if (s.rect) return [(s.rect[0] + s.rect[2]) / 2, (s.rect[1] + s.rect[3]) / 2];
  if (s.puntos) { const [a, b, c, d] = cajaDe(s.puntos); return [(a + c) / 2, (b + d) / 2]; }
  return null;
}
function cajaSitio(s) {
  if (s.tipo === 'contorno') return cajaDe(poligonoDe(s.trazo, 48));
  const xs = [], ys = [];
  if (s.rect) { xs.push(s.rect[0], s.rect[2]); ys.push(s.rect[1], s.rect[3]); }
  if (s.globo) { xs.push(s.globo[0] - s.globo[2], s.globo[0] + s.globo[2]); ys.push(s.globo[1] - s.globo[2], s.globo[1] + s.globo[2]); }
  if (s.puntos) for (const [x, y] of s.puntos) { xs.push(x); ys.push(y); }
  if (s.destino) { xs.push(s.destino[0]); ys.push(s.destino[1]); }
  if (!xs.length) return null;
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}
function dibujarSitio(g, s, clase, etiqueta) {
  if (s.tipo === 'contorno') g.append(sv('path', { d: caminoTrazo(s.trazo), class: 'pp-contorno ' + clase, 'fill-rule': 'evenodd' }));
  else if (s.globo) {
    const [gx, gy, gr] = s.globo;
    if (s.guia && clase === 'activo') g.append(sv('polyline', { points: s.guia.map(([a, b]) => X(a) + ',' + Y(b)).join(' '), class: 'pp-guia' }));
    g.append(sv('circle', { cx: X(gx), cy: Y(gy), r: Math.max(gr * vista.esc, 6) + 4, class: 'pp-globo ' + clase }));
  } else if (s.puntos) g.append(sv('path', { d: caminoPoligono(s.puntos), class: 'pp-caja ' + clase }));
  else if (s.rect) { const [a, b, c, d] = s.rect; g.append(sv('rect', { x: X(a) - 3, y: Y(b) - 3, width: (c - a) * vista.esc + 6, height: (d - b) * vista.esc + 6, rx: 4, class: 'pp-caja ' + clase })); }
  if (clase === 'activo') {
    const p = s.destino || centroSitio(s);
    if (p) { g.append(sv('circle', { cx: X(p[0]), cy: Y(p[1]), r: 11, class: 'pp-punto' })); g.append(sv('circle', { cx: X(p[0]), cy: Y(p[1]), r: 11, class: 'pp-pulso' })); }
  }
  if (etiqueta) { const c = centroSitio(s); if (c) { const t = sv('text', { x: X(c[0]), y: Y(c[1]), class: 'pp-etq' }); t.textContent = etiqueta; g.append(t); } }
}
let previa = null;                 // dibujo provisional de la herramienta
function dibujarCapa() {
  const svg = el.svg; if (!svg) return;
  const { w, h: hh } = tam(); svg.setAttribute('width', w); svg.setAttribute('height', hh); svg.setAttribute('viewBox', `0 0 ${w} ${hh}`);
  svg.replaceChildren();
  if (!actual.planoId || !ST.S.P) return;
  const pagina = actual.pagina, planoId = actual.planoId;
  // vistas de la hoja
  const verVistas = op.verTodo || ['vista', 'origen', 'escala', 'medir', 'rect', 'poligono', 'circulo', 'varita'].includes(herramienta);
  if (verVistas) for (const v of ST.vistasDePagina(planoId, pagina)) {
    if (!v.rect) continue;
    const [a, b, c, d] = v.rect, g = sv('g', { class: 'pp-vista' });
    g.append(sv('rect', { x: X(a), y: Y(b), width: (c - a) * vista.esc, height: (d - b) * vista.esc }));
    const t = sv('text', { x: X(a) + 4, y: Y(b) - 5 }); t.textContent = v.nombre + ' · ' + (ST.NOMBRE_TIPO_VISTA[v.tipo] || v.tipo) + (v.escalaTexto ? ' · ' + v.escalaTexto : '') + (v.sinEscala ? ' · sin escala' : ''); g.append(t);
    const o = v.origen || [a, d];
    g.append(sv('path', { d: `M${X(o[0]) - 9},${Y(o[1])}h18M${X(o[0])},${Y(o[1]) - 9}v18`, class: 'pp-origen' }));
    g.append(sv('circle', { cx: X(o[0]), cy: Y(o[1]), r: 4, class: 'pp-origen' }));
    svg.append(g);
  }
  // todas las piezas (si se pide) para poder elegirlas en el plano
  if (op.verTodo) {
    const g = sv('g', { class: 'pp-todos' });
    for (const e of ST.S.P.elementos) for (const s of ST.sitiosPropios(e)) if (s.planoId === planoId && s.pagina === pagina && !(sitioActivo && sitioActivo.de && sitioActivo.de.id === e.id)) dibujarSitio(g, s, 'tenue', e.codigo || '');
    svg.append(g);
  }
  // selección
  if (sitioActivo) {
    const g = sv('g', { class: 'pp-sel' });
    sitioActivo.sitios.forEach((s, i) => { if (s.planoId === planoId && s.pagina === pagina && i !== sitioActivo.idx) dibujarSitio(g, s, 'otro'); });
    const s = sitioActivo.sitios[sitioActivo.idx];
    if (s && s.planoId === planoId && s.pagina === pagina) dibujarSitio(g, s, 'activo');
    svg.append(g);
  }
  // asas de edición
  if (herramienta === 'editar') dibujarAsas(svg);
  if (previa) previa(svg);
}

// ---------------------------------------------------------------- ficha de la selección (arriba del plano)
const NOMBRE_SITIO = ST.TIPOS_UBICACION;
function textoSitio(s) {
  const p = ST.plano(s.planoId), hoja = p && p.paginas[s.pagina - 1] && p.paginas[s.pagina - 1].hoja;
  const dondeTxt = (hoja || 'hoja ' + s.pagina) + (ST.S.P.planos.length > 1 && p ? ' · ' + p.nombre : '');
  if (s.tipo === 'contorno') return { tipo: 'Contorno', txt: s.texto ? 'Vista «' + s.texto + '»' : 'Contorno', donde: dondeTxt };
  return { tipo: NOMBRE_SITIO[s.tipo] || s.tipo, txt: s.texto ? '«' + s.texto.slice(0, 48) + '»' : '', donde: dondeTxt };
}
function pintarFicha() {
  const f = el.ficha;
  const e = ST.seleccionado();
  if (!e) { f.hidden = true; f.replaceChildren(); return; }
  f.hidden = false;
  const cab = h('div', { class: 'pp-ficha-cab' }, e.codigo ? h('span', { class: 'p3d-codigo', text: e.codigo }) : null, h('b', { text: e.nombre || 'Sin nombre' }));
  const nodos = [cab];
  if (!sitioActivo || !sitioActivo.sitios.length) {
    nodos.push(h('p', { class: 'pp-ficha-nota', text: 'Esta pieza todavía no tiene ubicación en el plano. Márcala con la herramienta «Ubicación» o busca su código en los planos (ficha de la izquierda).' }));
  } else {
    if (!sitioActivo.propio) nodos.push(h('p', { class: 'pp-ficha-nota aviso', text: `No tiene ubicación propia: se señala el conjunto que la contiene (${ST.etiqueta(sitioActivo.de)}).` }));
    nodos.push(h('div', { class: 'pp-sitios', role: 'list' }, sitioActivo.sitios.map((s, i) => {
      const t = textoSitio(s);
      return h('button', { type: 'button', role: 'listitem', class: 'pp-sitio' + (i === sitioActivo.idx ? ' activo' : ''), 'data-sitio': i, title: [t.tipo, t.txt, t.donde].filter(Boolean).join(' · '), onclick: () => { sitioActivo.idx = i; pintarFicha(); enfocarSitio(s); } },
        h('span', { class: 'pp-sitio-tipo', text: t.tipo }), h('span', { class: 'pp-sitio-txt', text: [t.txt, t.donde].filter(Boolean).join(' · ') }));
    })));
  }
  f.replaceChildren(...nodos);
}

// muestra la ubicación de un elemento (llamado al seleccionar)
export async function mostrarElemento(id, { idx = 0, navegar = true } = {}) {
  const e = id ? ST.elemento(id) : null;
  if (!e) { sitioActivo = null; pintarFicha(); dibujarCapa(); return; }
  const r = ST.sitiosDe(e);
  sitioActivo = { elementoId: id, idx: Math.min(idx, Math.max(0, r.sitios.length - 1)), sitios: r.sitios, propio: r.propio, de: r.de };
  pintarFicha();
  if (navegar && op.seguir && r.sitios.length) await enfocarSitio(r.sitios[sitioActivo.idx]);
  else dibujarCapa();
}
export function refrescarSeleccion() { const e = ST.seleccionado(); if (!e) { sitioActivo = null; pintarFicha(); dibujarCapa(); return; } const idx = sitioActivo && sitioActivo.elementoId === e.id ? sitioActivo.idx : 0; const r = ST.sitiosDe(e); sitioActivo = { elementoId: e.id, idx: Math.min(idx, Math.max(0, r.sitios.length - 1)), sitios: r.sitios, propio: r.propio, de: r.de }; pintarFicha(); dibujarCapa(); }
export async function enfocarSitio(s) {
  if (!s || !docs.has(s.planoId)) return false;
  if (s.planoId !== actual.planoId || s.pagina !== actual.pagina) await mostrarPagina(s.planoId, s.pagina, { ajustar: false });
  const c = cajaSitio(s); if (!c) { ajustar(); return true; }
  if (s.tipo === 'contorno') enfocarCaja(c[0], c[1], c[2], c[3], { margen: 0.35, minimo: 0.06 });
  else if (s.tipo === 'lista') enfocarCaja(c[0], c[1], c[2], c[3], { margen: 0.25, minimo: 0.15 });
  else enfocarCaja(c[0], c[1], c[2], c[3], { margen: 0.4, minimo: 0.1 });
  PL.emit('enfocado', s);
  return true;
}
export function estadoVisor() {
  // datos para las pruebas: transformación y posición en pantalla del resaltado activo
  const r = el.area.getBoundingClientRect();
  const s = sitioActivo && sitioActivo.sitios[sitioActivo.idx];
  const c = s ? cajaSitio(s) : null;
  return { planoId: actual.planoId, pagina: actual.pagina, esc: vista.esc, ox: vista.ox, oy: vista.oy, area: [r.left, r.top, r.width, r.height],
    sitio: s ? { tipo: s.tipo, texto: s.texto || '', caja: c, pantalla: c ? [r.left + X(c[0]), r.top + Y(c[1]), r.left + X(c[2]), r.top + Y(c[3])] : null } : null,
    renderizado: !!(ultimo && ultimo.k === clave()), herramienta, verTodo: op.verTodo };
}
export function aPantallaPagina(x, y) { const r = el.area.getBoundingClientRect(); return [r.left + X(x), r.top + Y(y)]; }

// ---------------------------------------------------------------- herramientas
export function usarHerramienta(id) {
  if (!HERRAMIENTAS.some(([x]) => x === id)) return;
  herramienta = id; previa = null; poli = null; dosPuntos = null; arrastre = null;
  el.herr.querySelectorAll('[data-herr]').forEach(b => { b.classList.toggle('activo', b.dataset.herr === id); b.setAttribute('aria-pressed', b.dataset.herr === id); });
  el.area.dataset.herr = id;
  if (id !== 'rect' && id !== 'poligono' && id !== 'circulo' && id !== 'varita') op.modoHueco = false;
  actualizarPista(); dibujarCapa(); PL.emit('herramienta', id);
}
export const herramientaActual = () => herramienta;
export function modoHueco(v) { op.modoHueco = v; if (v && !['rect', 'poligono', 'circulo', 'varita'].includes(herramienta)) usarHerramienta('poligono'); actualizarPista(); }
export function verTodo(v) { op.verTodo = v; if (el.btnTodo) { el.btnTodo.classList.toggle('activo', v); el.btnTodo.setAttribute('aria-pressed', v); } dibujarCapa(); }
export const opciones = op;
function actualizarPista() {
  el.pista.textContent = (op.modoHueco ? 'Hueco: dibuja el agujero dentro de la pieza seleccionada. ' : '') + (PISTAS[herramienta] || '');
  const ctrl = [];
  if (herramienta === 'zona') {
    const s = h('select', { class: 'p3d-sel chico', 'aria-label': 'Tipo de ubicación' }, Object.entries(ST.TIPOS_UBICACION).filter(([k]) => k !== 'contorno').map(([k, t]) => h('option', { value: k, text: t, selected: k === op.tipoZona })));
    s.addEventListener('change', () => { op.tipoZona = s.value; });
    ctrl.push(h('label', { class: 'pp-op' }, h('span', { text: 'Tipo' }), s));
  }
  if (herramienta === 'varita') {
    const u = h('input', { type: 'range', min: 90, max: 240, step: 5, value: op.umbral, 'aria-label': 'Umbral de línea' }); u.addEventListener('input', () => { op.umbral = +u.value; });
    const c = h('input', { type: 'range', min: 0, max: 6, step: 1, value: op.cierre, 'aria-label': 'Cierre de huecos' }); c.addEventListener('input', () => { op.cierre = +c.value; });
    ctrl.push(h('label', { class: 'pp-op', title: 'Qué tan oscura debe ser una línea para contar como borde' }, h('span', { text: 'Umbral' }), u), h('label', { class: 'pp-op', title: 'Cierra huecos de hasta este número de píxeles en las líneas (líneas discontinuas, cortes)' }, h('span', { text: 'Cierre' }), c));
  }
  if (op.modoHueco) ctrl.push(h('button', { type: 'button', class: 'p3d-btn chico', text: 'Terminar huecos', onclick: () => modoHueco(false) }));
  el.opHerr.replaceChildren(...ctrl);
}

let arrastre = null;     // desplazamiento o rectángulo en curso
let poli = null;         // vértices del polígono en curso
let dosPuntos = null;    // primer punto (escala, medir)
let asa = null;          // asa de edición en arrastre
let espacio = false;
function instalarEventos() {
  const a = el.area;
  a.addEventListener('contextmenu', e => e.preventDefault());
  a.addEventListener('pointerdown', e => {
    if (!actual.planoId) return;
    a.focus({ preventScroll: true });
    const [cx, cy] = puntoEvento(e), p = aPagina(cx, cy);
    const desplazar = e.button === 1 || e.button === 2 || (e.button === 0 && (herramienta === 'mano' || espacio));
    if (desplazar) { arrastre = { tipo: 'mover', x: e.clientX, y: e.clientY, ox: vista.ox, oy: vista.oy, id: e.pointerId, mov: 0, b: e.button, p }; a.setPointerCapture(e.pointerId); a.classList.add('arrastrando'); return; }
    if (e.button !== 0) return;
    if (herramienta === 'rect' || herramienta === 'zona' || herramienta === 'vista') { arrastre = { tipo: 'rect', p0: p, p1: p, id: e.pointerId }; a.setPointerCapture(e.pointerId); }
    else if (herramienta === 'circulo') { arrastre = { tipo: 'circulo', p0: p, p1: p, id: e.pointerId }; a.setPointerCapture(e.pointerId); }
    else if (herramienta === 'editar') { asa = buscarAsa(cx, cy, e.altKey); if (asa) { a.setPointerCapture(e.pointerId); if (asa.borrar) { borrarVertice(asa); asa = null; } } }
  });
  a.addEventListener('pointermove', e => {
    const [cx, cy] = puntoEvento(e); let p = aPagina(cx, cy);
    if (arrastre && arrastre.tipo === 'mover' && e.pointerId === arrastre.id) {
      vista.ox = arrastre.ox + e.clientX - arrastre.x; vista.oy = arrastre.oy + e.clientY - arrastre.y; arrastre.mov = Math.max(arrastre.mov, Math.hypot(e.clientX - arrastre.x, e.clientY - arrastre.y)); vistaPrevia(); return;
    }
    if (arrastre && (arrastre.tipo === 'rect' || arrastre.tipo === 'circulo')) { arrastre.p1 = p; previaArrastre(); return; }
    if (asa) { moverAsa(asa, p); return; }
    if (poli) { if (e.shiftKey && poli.length) p = orto(poli[poli.length - 1], p); previaPoligono(p, cx, cy); return; }
    if (dosPuntos) { previaDosPuntos(p); return; }
  });
  const soltar = async e => {
    if (arrastre && arrastre.tipo === 'mover' && e.pointerId === arrastre.id) {
      const fue = arrastre; arrastre = null; a.classList.remove('arrastrando'); programarRender();
      if (fue.mov < 4 && fue.b === 0 && herramienta === 'mano') clicMano(fue.p);
      return;
    }
    if (arrastre && (arrastre.tipo === 'rect' || arrastre.tipo === 'circulo')) {
      const r = arrastre; arrastre = null; previa = null;
      const [x0, y0] = r.p0, [x1, y1] = r.p1;
      if (r.tipo === 'circulo') {
        const rad = Math.hypot(x1 - x0, y1 - y0);
        if (rad * vista.esc < 3) { dibujarCapa(); return aviso('Arrastra desde el centro hasta el borde del círculo.', 2500); }
        emitirForma({ forma: 'circulo', centro: [x0, y0], radio: rad });
      } else {
        if (Math.abs(x1 - x0) * vista.esc < 4 || Math.abs(y1 - y0) * vista.esc < 4) { dibujarCapa(); return aviso('Arrastra para dibujar el recuadro.', 2200); }
        const rr = [Math.min(x0, x1), Math.min(y0, y1), Math.max(x0, x1), Math.max(y0, y1)];
        if (herramienta === 'rect') emitirForma({ forma: 'poligono', puntos: [[rr[0], rr[1]], [rr[2], rr[1]], [rr[2], rr[3]], [rr[0], rr[3]]] });
        else if (herramienta === 'zona') PL.emit('zona', { planoId: actual.planoId, pagina: actual.pagina, rect: rr, tipo: op.tipoZona });
        else PL.emit('vistaNueva', { planoId: actual.planoId, pagina: actual.pagina, rect: rr });
      }
      dibujarCapa(); return;
    }
    if (asa) { const fin = asa; asa = null; terminarAsa(fin); return; }
  };
  a.addEventListener('pointerup', soltar); a.addEventListener('pointercancel', soltar);
  a.addEventListener('click', e => {
    if (e.button !== 0 || !actual.planoId || espacio) return;
    const [cx, cy] = puntoEvento(e); let p = aPagina(cx, cy);
    if (herramienta === 'poligono') {
      if (!poli) poli = [];
      if (e.shiftKey && poli.length) p = orto(poli[poli.length - 1], p);
      if (poli.length >= 3) { const [fx, fy] = poli[0]; if (Math.hypot(X(fx) - cx, Y(fy) - cy) < 9) return cerrarPoligono(); }
      if (e.detail >= 2) return;              // el doble clic lo gestiona dblclick
      poli.push(p); previaPoligono(p, cx, cy);
    } else if (herramienta === 'varita') varita(cx, cy);
    else if (herramienta === 'origen') PL.emit('origen', { planoId: actual.planoId, pagina: actual.pagina, punto: p });
    else if (herramienta === 'escala' || herramienta === 'medir') {
      if (!dosPuntos) { dosPuntos = { p0: p }; previaDosPuntos(p); }
      else { if (e.shiftKey) p = orto(dosPuntos.p0, p); const d = { planoId: actual.planoId, pagina: actual.pagina, p0: dosPuntos.p0, p1: p }; dosPuntos = null; PL.emit(herramienta === 'escala' ? 'escala' : 'medida', d); if (herramienta === 'escala') previa = null; dibujarCapa(); }
    }
  });
  a.addEventListener('dblclick', e => { if (herramienta === 'poligono' && poli && poli.length >= 3) { e.preventDefault(); cerrarPoligono(); } });
  a.addEventListener('wheel', e => { if (!actual.planoId) return; e.preventDefault(); const [cx, cy] = puntoEvento(e); zoomEn(Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0015)), cx, cy); }, { passive: false });
  a.addEventListener('keydown', e => {
    if (e.key === ' ' && !espacio) { espacio = true; a.classList.add('mano-temporal'); e.preventDefault(); }
    if (e.key === 'Enter' && poli && poli.length >= 3) { e.preventDefault(); cerrarPoligono(); }
    if (e.key === 'Backspace' && poli && poli.length) { e.preventDefault(); poli.pop(); previaPoligono(poli[poli.length - 1] || [0, 0]); }
    if (e.key === '+' || e.key === '=') zoomCentro(1.25); else if (e.key === '-') zoomCentro(0.8);
  });
  a.addEventListener('keyup', e => { if (e.key === ' ') { espacio = false; a.classList.remove('mano-temporal'); } });
}
export function cancelar() {
  if (poli || dosPuntos || arrastre || previa) { poli = null; dosPuntos = null; arrastre = null; previa = null; dibujarCapa(); return true; }
  if (op.modoHueco) { modoHueco(false); return true; }
  return false;
}
const orto = (a, p) => Math.abs(p[0] - a[0]) > Math.abs(p[1] - a[1]) ? [p[0], a[1]] : [a[0], p[1]];

function emitirForma(forma) {
  PL.emit('trazo', { planoId: actual.planoId, pagina: actual.pagina, forma, hueco: op.modoHueco });
}
function cerrarPoligono() {
  const pts = poli; poli = null; previa = null;
  if (!pts || pts.length < 3) { dibujarCapa(); return; }
  emitirForma({ forma: 'poligono', puntos: pts });
  dibujarCapa();
}
function previaArrastre() {
  const r = arrastre;
  previa = svg => {
    const [x0, y0] = r.p0, [x1, y1] = r.p1;
    if (r.tipo === 'circulo') {
      const rad = Math.hypot(x1 - x0, y1 - y0);
      svg.append(sv('circle', { cx: X(x0), cy: Y(y0), r: rad * vista.esc, class: 'pp-previa' }));
      svg.append(sv('line', { x1: X(x0), y1: Y(y0), x2: X(x1), y2: Y(y1), class: 'pp-previa-linea' }));
      etiquetaMedida(svg, [x0, y0], [x1, y1], 'r ');
    } else {
      svg.append(sv('rect', { x: X(Math.min(x0, x1)), y: Y(Math.min(y0, y1)), width: Math.abs(x1 - x0) * vista.esc, height: Math.abs(y1 - y0) * vista.esc, class: herramienta === 'rect' ? 'pp-previa' : 'pp-previa-zona' }));
      if (herramienta === 'rect') { etiquetaMedida(svg, [x0, y1], [x1, y1], ''); etiquetaMedida(svg, [x1, y0], [x1, y1], ''); }
    }
  };
  dibujarCapa();
}
function previaPoligono(p) {
  const pts = poli.slice();
  previa = svg => {
    if (!pts.length) return;
    const todos = p ? pts.concat([p]) : pts;
    svg.append(sv('polyline', { points: todos.map(([x, y]) => X(x) + ',' + Y(y)).join(' '), class: 'pp-previa' }));
    pts.forEach(([x, y], i) => svg.append(sv('circle', { cx: X(x), cy: Y(y), r: i === 0 ? 6 : 3.5, class: i === 0 ? 'pp-vertice primero' : 'pp-vertice' })));
    if (p && pts.length) etiquetaMedida(svg, pts[pts.length - 1], p, '');
  };
  dibujarCapa();
}
function previaDosPuntos(p) {
  const p0 = dosPuntos.p0;
  previa = svg => {
    svg.append(sv('line', { x1: X(p0[0]), y1: Y(p0[1]), x2: X(p[0]), y2: Y(p[1]), class: 'pp-medida' }));
    svg.append(sv('circle', { cx: X(p0[0]), cy: Y(p0[1]), r: 4, class: 'pp-vertice' }));
    if (herramienta === 'medir') etiquetaMedida(svg, p0, p, '');
  };
  dibujarCapa();
}
function etiquetaMedida(svg, a, b, pre) {
  const v = ST.vistaEn(actual.planoId, actual.pagina, a[0], a[1]);
  const k = v ? v.mmPorUnidad : null;
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const t = sv('text', { x: (X(a[0]) + X(b[0])) / 2 + 6, y: (Y(a[1]) + Y(b[1])) / 2 - 6, class: 'pp-etq-medida' });
  t.textContent = pre + (k ? mm(d * k) : num(d, 1) + ' u');
  svg.append(t);
}
export function dibujarMedida(a, b, texto) {
  previa = svg => {
    svg.append(sv('line', { x1: X(a[0]), y1: Y(a[1]), x2: X(b[0]), y2: Y(b[1]), class: 'pp-medida' }));
    const t = sv('text', { x: (X(a[0]) + X(b[0])) / 2 + 6, y: (Y(a[1]) + Y(b[1])) / 2 - 6, class: 'pp-etq-medida' }); t.textContent = texto; svg.append(t);
  };
  dibujarCapa();
}

// elegir una pieza haciendo clic en el plano (sobre su contorno o sus ubicaciones)
function clicMano(p) {
  const cands = [];
  for (const e of ST.S.P.elementos) for (const s of ST.sitiosPropios(e)) {
    if (s.planoId !== actual.planoId || s.pagina !== actual.pagina) continue;
    let dentro = false, area = Infinity;
    if (s.tipo === 'contorno') { const pts = poligonoDe(s.trazo, 48); dentro = dentroPoligono(p, pts); const [a, b, c, d] = cajaDe(pts); area = (c - a) * (d - b); }
    else if (s.globo) { dentro = Math.hypot(p[0] - s.globo[0], p[1] - s.globo[1]) <= s.globo[2] * 1.3 + 3 / vista.esc; area = s.globo[2] ** 2 * 4; }
    else if (s.puntos) { dentro = dentroPoligono(p, s.puntos); const [a, b, c, d] = cajaDe(s.puntos); area = (c - a) * (d - b); }
    else if (s.rect) { const [a, b, c, d] = s.rect; dentro = p[0] >= a && p[0] <= c && p[1] >= b && p[1] <= d; area = (c - a) * (d - b); }
    if (dentro) cands.push({ e, s, area });
  }
  if (!cands.length) return;
  cands.sort((a, b) => a.area - b.area);
  const c = cands[0], sitios = ST.sitiosDe(c.e).sitios;
  PL.emit('elegir', { elementoId: c.e.id, sitio: Math.max(0, sitios.findIndex(s => s.id === c.s.id)) });
}

// ---------------------------------------------------------------- contorno automático
async function varita(cx, cy) {
  await renderListo();
  const im = imagenes.get(clave()); if (!im) return;
  const ctx = im.lienzo.getContext('2d', { willReadFrequently: true });
  const datos = ctx.getImageData(0, 0, im.lienzo.width, im.lienzo.height);
  // el fondo gris fuera de la hoja cuenta como pared (la región no puede salir de la hoja)
  const t0 = performance.now();
  // líneas finas (ejes, cotas) dibujadas encima de un contorno abren huecos en él: el cierre crece con la ampliación
  // (unos 0,4 puntos del PDF) para que no se escape la inundación
  const cierre = docs.get(actual.planoId).tipo === 'pdf' ? Math.max(op.cierre, Math.round(im.esc * im.dpr * 0.4)) : op.cierre;
  const r = detectarContorno(datos, cx * im.dpr, cy * im.dpr, { umbral: op.umbral, cierre });
  if (r.error) { aviso(r.error, 5000, 'error'); return; }
  const aP = ([px, py]) => [(px / im.dpr - im.ox) / im.esc, (py / im.dpr - im.oy) / im.esc];
  let forma;
  if (r.circulo) forma = { forma: 'circulo', centro: aP([r.circulo.cx, r.circulo.cy]), radio: r.circulo.r / im.dpr / im.esc };
  else forma = { forma: 'poligono', puntos: r.exterior.map(aP) };
  if (r.huecos && r.huecos.length && !op.modoHueco) forma.huecos = r.huecos.map(hh => hh.circulo ? { forma: 'circulo', centro: aP([hh.circulo.cx, hh.circulo.cy]), radio: hh.circulo.r / im.dpr / im.esc } : { forma: 'poligono', puntos: hh.puntos.map(aP) });
  console.debug('[p3d] varita', Math.round(performance.now() - t0), 'ms', r.exterior.length, 'vértices');
  emitirForma(forma);
}

// ---------------------------------------------------------------- edición de vértices
function trazoEditable() {
  const e = ST.seleccionado(); if (!e || !e.trazo) return null;
  const v = ST.vista(e.trazo.vistaId); if (!v || v.planoId !== actual.planoId || v.pagina !== actual.pagina) return null;
  return { e, t: e.trazo };
}
let trazoTemporal = null;
function dibujarAsas(svg) {
  const te = trazoEditable(); if (!te) return;
  const t = trazoTemporal || te.t, g = sv('g', { class: 'pp-asas' });
  if (t.forma === 'circulo') {
    g.append(sv('circle', { cx: X(t.centro[0]), cy: Y(t.centro[1]), r: 6, class: 'pp-asa' }));
    g.append(sv('circle', { cx: X(t.centro[0] + t.radio), cy: Y(t.centro[1]), r: 6, class: 'pp-asa' }));
  } else {
    const pts = t.puntos;
    pts.forEach(([x, y], i) => {
      const [x2, y2] = pts[(i + 1) % pts.length];
      g.append(sv('circle', { cx: X((x + x2) / 2), cy: Y((y + y2) / 2), r: 4, class: 'pp-asa medio' }));
      g.append(sv('circle', { cx: X(x), cy: Y(y), r: 6, class: 'pp-asa' }));
    });
  }
  svg.append(g);
}
function buscarAsa(cx, cy, borrar) {
  const te = trazoEditable(); if (!te) return null;
  const t = te.t, cerca = (x, y) => Math.hypot(X(x) - cx, Y(y) - cy) < 9;
  if (t.forma === 'circulo') {
    if (cerca(t.centro[0] + t.radio, t.centro[1])) return { e: te.e, tipo: 'radio' };
    if (cerca(t.centro[0], t.centro[1])) return { e: te.e, tipo: 'centro' };
    return null;
  }
  for (let i = 0; i < t.puntos.length; i++) if (cerca(...t.puntos[i])) return { e: te.e, tipo: 'vertice', i, borrar };
  for (let i = 0; i < t.puntos.length; i++) { const a = t.puntos[i], b = t.puntos[(i + 1) % t.puntos.length]; if (cerca((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) return { e: te.e, tipo: 'medio', i }; }
  return null;
}
let ultimoEnvio = 0;
function moverAsa(a, p) {
  const base = trazoTemporal || JSON.parse(JSON.stringify(a.e.trazo));
  if (a.tipo === 'vertice') base.puntos[a.i] = p;
  else if (a.tipo === 'medio') { base.puntos.splice(a.i + 1, 0, p); a.tipo = 'vertice'; a.i = a.i + 1; }
  else if (a.tipo === 'centro') base.centro = p;
  else if (a.tipo === 'radio') base.radio = Math.max(1e-3, Math.hypot(p[0] - base.centro[0], p[1] - base.centro[1]));
  trazoTemporal = base; dibujarCapa();
  const ahora = performance.now();
  if (ahora - ultimoEnvio > 90) { ultimoEnvio = ahora; PL.emit('trazoEditando', { elementoId: a.e.id, trazo: base }); }
}
function terminarAsa(a) {
  if (!trazoTemporal) return;
  const t = trazoTemporal; trazoTemporal = null;
  PL.emit('trazoEditado', { elementoId: a.e.id, trazo: t });
}
function borrarVertice(a) {
  const t = JSON.parse(JSON.stringify(a.e.trazo));
  if (t.forma !== 'poligono' || t.puntos.length <= 3) { aviso('Un polígono necesita al menos tres vértices.', 2500); return; }
  t.puntos.splice(a.i, 1);
  PL.emit('trazoEditado', { elementoId: a.e.id, trazo: t });
}

export function redibujar() { dibujarCapa(); }
export function hayDocumento(id) { return docs.has(id); }
export async function esperarDibujo() { await esperar(30); await renderListo(); }
