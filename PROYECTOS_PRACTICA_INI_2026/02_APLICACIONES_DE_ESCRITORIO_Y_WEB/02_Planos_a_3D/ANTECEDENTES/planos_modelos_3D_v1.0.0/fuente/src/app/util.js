/* Utilidades comunes: creación de elementos, eventos, avisos, archivos, números y diálogos. */

// h('div', {class: 'x', onclick: fn, text: 'hola'}, hijo1, hijo2…)
export function h(tag, attrs, ...hijos) {
  const el = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'text') el.textContent = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k === 'class') el.className = v;
    else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
    else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
    else if (k === 'value') el.value = v;
    else if (k === 'checked') el.checked = !!v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of hijos.flat(Infinity)) if (c != null && c !== false) el.append(c.nodeType ? c : document.createTextNode(String(c)));
  return el;
}
export const svgNS = 'http://www.w3.org/2000/svg';
export function sv(tag, attrs) { const e = document.createElementNS(svgNS, tag); if (attrs) for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v); return e; }

export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
let contador = 0;
export const uid = (p = 'e') => p + Date.now().toString(36).slice(-5) + (contador++).toString(36) + Math.random().toString(36).slice(2, 5);
export const copia = o => JSON.parse(JSON.stringify(o));

export function crearEmisor() {
  const m = new Map();
  return {
    on(ev, fn) { if (!m.has(ev)) m.set(ev, new Set()); m.get(ev).add(fn); return () => m.get(ev).delete(fn); },
    emit(ev, ...a) { for (const fn of m.get(ev) || []) { try { fn(...a); } catch (e) { console.error('[p3d] evento ' + ev, e); } } },
  };
}

export function debounce(fn, ms) { let t = 0; const f = (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; f.ahora = (...a) => { clearTimeout(t); fn(...a); }; return f; }
export const esperar = ms => new Promise(r => setTimeout(r, ms));
export const cuadro = () => new Promise(r => requestAnimationFrame(() => r()));

// ---------------------------------------------------------------- números (coma decimal, como la documentación)
export function num(v, dec = 1) {
  if (v == null || !isFinite(v)) return '—';
  const r = Math.round(v * 10 ** dec) / 10 ** dec;
  return r.toLocaleString('es-ES', { minimumFractionDigits: 0, maximumFractionDigits: dec, useGrouping: Math.abs(r) >= 10000 });
}
export function leerNum(txt, defecto = NaN) {
  if (typeof txt === 'number') return txt;
  const t = String(txt || '').trim().replace(/\s/g, '').replace(',', '.');
  if (!t) return defecto;
  if (/^-?\d+(\.\d+)?\/\d+(\.\d+)?$/.test(t)) { const [a, b] = t.split('/').map(Number); return b ? a / b : defecto; }
  const v = Number(t); return isFinite(v) ? v : defecto;
}
export const mm = v => num(v, Math.abs(v) < 10 ? 2 : 1) + ' mm';
export const tamTexto = b => b < 1024 ? b + ' B' : b < 1048576 ? num(b / 1024, 0) + ' KB' : num(b / 1048576, 1) + ' MB';

// ---------------------------------------------------------------- archivos
export function b64ABytes(b64) { const s = atob(b64.trim()); const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
export function bytesAB64(u8) {
  let s = ''; const paso = 0x8000;
  for (let i = 0; i < u8.length; i += paso) s += String.fromCharCode.apply(null, u8.subarray(i, i + paso));
  return btoa(s);
}
export const leerArchivo = f => f.arrayBuffer().then(b => new Uint8Array(b));
export function descargar(datos, nombre, tipo = 'application/octet-stream') {
  const blob = datos instanceof Blob ? datos : new Blob([datos], { type: tipo });
  const u = URL.createObjectURL(blob);
  const a = h('a', { href: u, download: nombre, style: 'display:none' });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(u), 60000);
}
export function elegirArchivos(accept, multiple = true) {
  return new Promise(res => {
    const i = h('input', { type: 'file', accept, style: 'display:none' }); if (multiple) i.multiple = true;
    i.addEventListener('change', () => { res([...i.files]); i.remove(); }, { once: true });
    // si se cancela el diálogo no hay evento: se resuelve vacío al volver el foco
    window.addEventListener('focus', () => setTimeout(() => { if (!i.files || !i.files.length) { res([]); i.remove(); } }, 800), { once: true });
    document.body.append(i); i.click();
  });
}
export const extension = n => (n.match(/\.([^.\\/]+)$/) || [, ''])[1].toLowerCase();
export const sinExtension = n => n.replace(/\.[^.\\/]+$/, '');
export function nombreArchivoSeguro(n) { return (n || 'proyecto').replace(/[\\/:*?"<>|]+/g, '_').replace(/\s+/g, ' ').trim().slice(0, 80) || 'proyecto'; }

// ---------------------------------------------------------------- avisos y diálogos
let capaAvisos = null;
export function aviso(msg, ms = 3200, tipo = '') {
  if (!capaAvisos) { capaAvisos = h('div', { class: 'p3d-avisos', role: 'status', 'aria-live': 'polite' }); document.body.append(capaAvisos); }
  const el = h('div', { class: 'p3d-aviso ' + tipo }, typeof msg === 'string' ? h('span', { text: msg }) : msg);
  capaAvisos.append(el);
  const quitar = () => { el.classList.add('fuera'); setTimeout(() => el.remove(), 250); };
  if (ms > 0) setTimeout(quitar, ms);
  el.cerrar = quitar;
  return el;
}

// Diálogo modal: campos [{id, etiqueta, tipo:'texto'|'numero'|'select'|'area'|'color'|'check'|'nota', valor, opciones:[[v,txt]], ayuda}]
// Devuelve los valores o null si se cancela.
export function dialogo({ titulo, texto, campos = [], aceptar = 'Aceptar', cancelar = 'Cancelar', ancho, contenido, alAbrir, peligro = false }) {
  return new Promise(res => {
    const prev = document.activeElement;
    const entradas = {};
    const filas = campos.map(c => {
      if (c.tipo === 'nota') return h('p', { class: 'p3d-nota', html: c.html, text: c.html ? null : c.texto });
      let inp;
      if (c.tipo === 'select') inp = h('select', { id: 'dlg-' + c.id }, (c.opciones || []).map(([v, t]) => h('option', { value: v, text: t, selected: String(v) === String(c.valor) })));
      else if (c.tipo === 'area') inp = h('textarea', { id: 'dlg-' + c.id, rows: c.filas || 3, value: c.valor ?? '' });
      else if (c.tipo === 'check') inp = h('input', { id: 'dlg-' + c.id, type: 'checkbox', checked: !!c.valor });
      else if (c.tipo === 'color') inp = h('input', { id: 'dlg-' + c.id, type: 'color', value: c.valor || '#8aa4b2' });
      else inp = h('input', { id: 'dlg-' + c.id, type: 'text', inputmode: c.tipo === 'numero' ? 'decimal' : null, value: c.valor ?? '', placeholder: c.placeholder || '', autocomplete: 'off', spellcheck: 'false' });
      entradas[c.id] = { el: inp, c };
      if (c.tipo === 'check') return h('label', { class: 'p3d-dlg-check' }, inp, h('span', { text: c.etiqueta }), c.ayuda ? h('small', { text: c.ayuda }) : null);
      return h('label', { class: 'p3d-dlg-campo', for: 'dlg-' + c.id }, h('span', { text: c.etiqueta }), inp, c.ayuda ? h('small', { text: c.ayuda }) : null);
    });
    const btnOk = h('button', { type: 'submit', class: 'p3d-btn ' + (peligro ? 'peligro' : 'primario'), text: aceptar });
    const btnNo = cancelar ? h('button', { type: 'button', class: 'p3d-btn', text: cancelar }) : null;
    const form = h('form', { class: 'p3d-dlg', style: ancho ? { width: ancho } : null, role: 'dialog', 'aria-modal': 'true', 'aria-label': titulo },
      h('h2', { text: titulo }), texto ? h('p', { class: 'p3d-dlg-texto', text: texto }) : null, contenido || null, ...filas,
      h('div', { class: 'p3d-dlg-botones' }, btnNo, btnOk));
    const fondo = h('div', { class: 'p3d-dlg-fondo' }, form);
    const cerrar = v => { fondo.remove(); document.removeEventListener('keydown', tecla, true); if (prev && prev.focus) prev.focus(); res(v); };
    const tecla = e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); cerrar(null); } };
    document.addEventListener('keydown', tecla, true);
    form.addEventListener('submit', e => {
      e.preventDefault();
      const out = {};
      for (const [id, { el, c }] of Object.entries(entradas)) out[id] = c.tipo === 'check' ? el.checked : c.tipo === 'numero' ? leerNum(el.value) : el.value;
      cerrar(out);
    });
    if (btnNo) btnNo.addEventListener('click', () => cerrar(null));
    fondo.addEventListener('pointerdown', e => { if (e.target === fondo) cerrar(null); });
    document.body.append(fondo);
    const primero = form.querySelector('input:not([type=checkbox]),select,textarea') || btnOk;
    setTimeout(() => { primero.focus(); if (primero.select) primero.select(); }, 30);
    if (alAbrir) alAbrir(form, entradas);
  });
}
export const confirmar = (titulo, texto, aceptar = 'Aceptar', peligro = false) => dialogo({ titulo, texto, aceptar, peligro }).then(r => r !== null);

// ---------------------------------------------------------------- geometría 2D
export function areaPoligono(pts) { let a = 0; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) a += (pts[j][0] + pts[i][0]) * (pts[j][1] - pts[i][1]); return a / 2; }
export function dentroPoligono(p, pts) {
  let d = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, yi] = pts[i], [xj, yj] = pts[j];
    if ((yi > p[1]) !== (yj > p[1]) && p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi) d = !d;
  }
  return d;
}
export function cajaDe(pts) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of pts) { if (x < x0) x0 = x; if (y < y0) y0 = y; if (x > x1) x1 = x; if (y > y1) y1 = y; }
  return [x0, y0, x1, y1];
}
// Ramer–Douglas–Peucker sobre una polilínea abierta
export function simplificar(pts, eps) {
  if (pts.length < 3) return pts.slice();
  const marcar = new Uint8Array(pts.length); marcar[0] = marcar[pts.length - 1] = 1;
  const pila = [[0, pts.length - 1]];
  while (pila.length) {
    const [a, b] = pila.pop(); let dmax = 0, idx = -1;
    const [ax, ay] = pts[a], [bx, by] = pts[b], dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1e-9;
    for (let i = a + 1; i < b; i++) { const d = Math.abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / L; if (d > dmax) { dmax = d; idx = i; } }
    if (dmax > eps) { marcar[idx] = 1; pila.push([a, idx], [idx, b]); }
  }
  return pts.filter((_, i) => marcar[i]);
}
// simplificación de un polígono cerrado: se parte por el punto más alejado del primero
export function simplificarCerrado(pts, eps) {
  if (pts.length < 4) return pts.slice();
  let k = 0, dm = -1; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]); if (d > dm) { dm = d; k = i; } }
  const a = simplificar(pts.slice(0, k + 1), eps), b = simplificar(pts.slice(k).concat([pts[0]]), eps);
  return a.slice(0, -1).concat(b.slice(0, -1));
}
// círculo por mínimos cuadrados (Kåsa); devuelve {cx, cy, r, rms}
export function ajustarCirculo(pts) {
  const n = pts.length; if (n < 6) return null;
  let sx = 0, sy = 0; for (const [x, y] of pts) { sx += x; sy += y; }
  const mx = sx / n, my = sy / n;
  let suu = 0, svv = 0, suv = 0, suuu = 0, svvv = 0, suvv = 0, svuu = 0;
  for (const [x, y] of pts) { const u = x - mx, v = y - my; suu += u * u; svv += v * v; suv += u * v; suuu += u * u * u; svvv += v * v * v; suvv += u * v * v; svuu += v * u * u; }
  const det = suu * svv - suv * suv; if (Math.abs(det) < 1e-12) return null;
  const b1 = 0.5 * (suuu + suvv), b2 = 0.5 * (svvv + svuu);
  const uc = (b1 * svv - b2 * suv) / det, vc = (b2 * suu - b1 * suv) / det;
  const cx = uc + mx, cy = vc + my, r = Math.sqrt(uc * uc + vc * vc + (suu + svv) / n);
  let e = 0; for (const [x, y] of pts) { const d = Math.hypot(x - cx, y - cy) - r; e += d * d; }
  return { cx, cy, r, rms: Math.sqrt(e / n) };
}

// ---------------------------------------------------------------- iconos (trazo 24×24)
const I = d => `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
export const ICONOS = {
  mano: I('<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V12m0-6.5v-1a1.5 1.5 0 0 1 3 0V12m0-5.5a1.5 1.5 0 0 1 3 0V12m0-3.5a1.5 1.5 0 0 1 3 0V15a7 7 0 0 1-7 7h-1.2a7 7 0 0 1-5.6-2.8L3.5 15.6a1.6 1.6 0 0 1 2.4-2.1L8 15.5"/>'),
  rect: I('<rect x="4" y="6" width="16" height="12" rx="1"/>'),
  poligono: I('<path d="M5 18 3.5 8.5 11 4l9 5-2.5 9z"/><circle cx="5" cy="18" r="1.2" fill="currentColor"/><circle cx="11" cy="4" r="1.2" fill="currentColor"/>'),
  circulo: I('<circle cx="12" cy="12" r="8"/><path d="M12 12h8"/>'),
  varita: I('<path d="m4 20 11-11M15 9l2-2M13 4v2M19 10h2M17.5 4.5l-1.5 1.5M10 6.5 8.5 5"/><path d="m14 8 2 2"/>'),
  zona: I('<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/><circle cx="12" cy="12" r="2.5"/>'),
  vista: I('<rect x="3" y="4" width="18" height="16" rx="1.5" stroke-dasharray="3 2.2"/><path d="M7 16h4M7 16V12"/>'),
  origen: I('<circle cx="12" cy="12" r="3"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5"/>'),
  escala: I('<path d="M3 17 17 3l4 4L7 21z"/><path d="m7 13 2 2M10 10l2 2M13 7l2 2"/>'),
  medir: I('<path d="M4 12h16M4 8v8M20 8v8M8 12l-2-2m2 2-2 2M16 12l2-2m-2 2 2 2"/>'),
  editar: I('<path d="M5 19 4 15 15 4l5 5L9 20z"/><circle cx="4" cy="20" r="1.4" fill="currentColor"/><path d="m13 6 5 5"/>'),
  hueco: I('<rect x="3.5" y="5" width="17" height="14" rx="1.5"/><circle cx="12" cy="12" r="3.2" stroke-dasharray="2 1.6"/>'),
  ojo: I('<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'),
  ojoNo: I('<path d="M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4.1M6.6 6.6C3.9 8.4 2 12 2 12s3.6 7 10 7a9.6 9.6 0 0 0 5.4-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2"/>'),
  encuadrar: I('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><rect x="9" y="9" width="6" height="6" rx=".5"/>'),
  rayos: I('<path d="M12 3 4 7.5v9L12 21l8-4.5v-9z" stroke-dasharray="2.5 2"/><path d="M12 12 4 7.5M12 12l8-4.5M12 12v9"/>'),
  explosion: I('<rect x="9" y="9" width="6" height="6" rx="1"/><path d="M4 4l3 3M20 4l-3 3M4 20l3-3M20 20l-3-3"/>'),
  planos3d: I('<path d="M3 17 12 21l9-4M3 12l9 4 9-4M12 3 3 7l9 4 9-4z"/>'),
  rejilla: I('<path d="M3 9h18M3 15h18M9 3v18M15 3v18"/><rect x="3" y="3" width="18" height="18" rx="1.5"/>'),
  aislar: I('<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3" stroke-dasharray="1.5 1.5"/>'),
  todo: I('<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'),
  mas: I('<path d="M12 5v14M5 12h14"/>'),
  menos: I('<path d="M5 12h14"/>'),
  ajustar: I('<rect x="4" y="5" width="16" height="14" rx="1.5"/><path d="M8 9h8v6H8z"/>'),
  objetivo: I('<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5" fill="currentColor"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>'),
  izq: I('<path d="m15 18-6-6 6-6"/>'),
  der: I('<path d="m9 18 6-6-6-6"/>'),
  abajo: I('<path d="m6 9 6 6 6-6"/>'),
  cerrar: I('<path d="M6 6l12 12M18 6 6 18"/>'),
  basura: I('<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>'),
  plano: I('<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M8 13h8M8 17h5"/>'),
  cubo: I('<path d="M12 2 3 7v10l9 5 9-5V7z"/><path d="M3 7l9 5 9-5M12 12v10"/>'),
  carpeta: I('<path d="M3 7a1 1 0 0 1 1-1h5l2 2h9a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>'),
  guardar: I('<path d="M5 3h11l3 3v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1z"/><path d="M8 3v5h7V3M8 21v-7h8v7"/>'),
  exportar: I('<path d="M12 3v12M7 8l5-5 5 5M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>'),
  deshacer: I('<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>'),
  rehacer: I('<path d="m15 14 5-5-5-5"/><path d="M20 9H9a5 5 0 0 0 0 10h3"/>'),
  ayuda: I('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.01"/>'),
  buscar: I('<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>'),
  enlace: I('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'),
  copiar: I('<rect x="8" y="8" width="12" height="12" rx="1.5"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>'),
  menu: I('<path d="M4 6h16M4 12h16M4 18h16"/>'),
  panel: I('<rect x="3" y="4" width="18" height="16" rx="1.5"/><path d="M9 4v16"/>'),
  fijar: I('<path d="M9 4h6l-1 6 3 3H7l3-3zM12 13v8"/>'),
};
