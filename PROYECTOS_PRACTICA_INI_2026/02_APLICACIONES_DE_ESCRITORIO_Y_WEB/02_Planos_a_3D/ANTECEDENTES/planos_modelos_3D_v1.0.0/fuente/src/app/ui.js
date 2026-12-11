/* Interfaz: barra superior, panel lateral (piezas, planos y modelos), ficha de la pieza, barra de la vista 3D,
   separador ajustable entre el modelo 3D y el plano, bienvenida y ayuda. La lógica vive en principal.js (acciones). */
import { h, ICONOS, num, mm, leerNum, aviso, dialogo, confirmar, clamp } from './util.js';
import * as ST from './estado.js';
import { S } from './estado.js';
import { medidasTrazo } from './geometria.js';
import { UNIDADES, NOMBRE_UNIDAD } from './importar.js';
import { AYUDA } from './ayuda.js';

let A = null;                  // acciones (principal.js)
const D = {};                  // referencias del DOM
const abiertos = new Set();    // conjuntos desplegados en el árbol
let pestaña = 'piezas', filtro = '';
export const dom = D;

const icono = (n, cls = '') => h('span', { class: 'p3d-i ' + cls, html: ICONOS[n] });
const btn = (txt, fn, cls = '', titulo, ic) => h('button', { type: 'button', class: 'p3d-btn ' + cls, title: titulo || null, onclick: fn }, ic ? icono(ic) : null, txt ? h('span', { text: txt }) : null);
const ico = (n, titulo, fn, cls = '') => h('button', { type: 'button', class: 'p3d-ico ' + cls, title: titulo, 'aria-label': titulo, html: ICONOS[n], onclick: fn });

// ---------------------------------------------------------------- estructura
export function construir(acciones) {
  A = acciones;
  document.body.classList.add('p3d');
  // barra superior
  D.nombre = h('input', { class: 'p3d-nombre', type: 'text', 'aria-label': 'Nombre del proyecto', spellcheck: 'false' });
  D.nombre.addEventListener('change', () => ST.renombrarProyecto(D.nombre.value.trim()));
  D.nombre.addEventListener('keydown', e => { if (e.key === 'Enter') D.nombre.blur(); });
  D.menuArchivo = h('div', { class: 'p3d-menu', role: 'menu', hidden: true });
  const bArchivo = h('button', { type: 'button', class: 'p3d-btn', 'aria-haspopup': 'true', onclick: e => { e.stopPropagation(); alternarMenu(); } }, icono('carpeta'), h('span', { text: 'Archivo' }), icono('abajo', 'chico'));
  D.deshacer = ico('deshacer', 'Deshacer (Ctrl+Z)', () => ST.deshacer());
  D.rehacer = ico('rehacer', 'Rehacer (Ctrl+Y)', () => ST.rehacer());
  D.modoEdicion = btn('Modo edición', () => A.modoVisor(false), 'solo-visor', 'Mostrar las herramientas para trazar y editar');
  const barra = h('header', { class: 'p3d-barra' },
    h('div', { class: 'p3d-marca' }, h('span', { class: 'p3d-logo', html: '<svg viewBox="0 0 64 64" width="26" height="26" aria-hidden="true"><path d="M10 46 26 38V14L10 22zM26 38l14 6V20l-14-6M40 44l14-8V12l-14 8" fill="none" stroke="#e4b04b" stroke-width="4.5" stroke-linejoin="round"/></svg>' }),
      h('div', { class: 'p3d-titulo' }, h('b', { text: 'Planos y modelos 3D' }), h('span', { text: 'Esclusas · uso interno ACP' }))),
    D.nombre,
    h('nav', { class: 'p3d-acciones', 'aria-label': 'Acciones' },
      h('div', { class: 'p3d-menu-cont' }, bArchivo, D.menuArchivo),
      btn('Plano', () => A.añadirPlanos(), 'solo-edicion', 'Añadir un plano (PDF o imagen)', 'mas'),
      btn('Modelo 3D', () => A.adjuntarModelo(), 'solo-edicion', 'Adjuntar un modelo 3D (GLB, OBJ, STL, STEP…)', 'cubo'),
      h('span', { class: 'p3d-sep solo-edicion' }), h('span', { class: 'solo-edicion p3d-grupo' }, D.deshacer, D.rehacer),
      D.modoEdicion,
      btn('Ayuda', () => mostrarAyuda(), '', 'Ayuda y atajos (F1)', 'ayuda')));
  document.addEventListener('click', () => { D.menuArchivo.hidden = true; });
  // panel lateral
  D.tabs = h('div', { class: 'p3d-tabs', role: 'tablist' }, ['piezas', 'planos', 'modelos'].map(t => h('button', { type: 'button', role: 'tab', class: 'p3d-tab', 'data-tab': t, onclick: () => cambiarPestaña(t) }, h('span', { text: { piezas: 'Piezas', planos: 'Planos', modelos: 'Modelos' }[t] }), h('small', { class: 'p3d-cuenta', 'data-cuenta': t }))));
  D.buscar = h('input', { type: 'search', class: 'p3d-buscar', placeholder: 'Buscar por código o nombre (p. ej. 24C, tubo)', 'aria-label': 'Buscar piezas' });
  D.buscar.addEventListener('input', () => { filtro = D.buscar.value.trim(); refrescarArbol(); });
  D.arbol = h('div', { class: 'p3d-arbol', role: 'tree', 'aria-label': 'Piezas y conjuntos' });
  D.ficha = h('div', { class: 'p3d-ficha' });
  D.pPiezas = h('div', { class: 'p3d-pest', 'data-pest': 'piezas' },
    h('div', { class: 'p3d-buscador' }, icono('buscar', 'lupa'), D.buscar),
    h('div', { class: 'p3d-fila-btn' },
      btn('Conjunto', () => A.nuevoConjunto(), 'chico solo-edicion', 'Crear un conjunto para agrupar piezas', 'mas'),
      btn('Ver todo', () => A.mostrarTodo(), 'chico', 'Mostrar todas las piezas (Mayús+H)', 'ojo'),
      btn('Contraer', () => { abiertos.clear(); refrescarArbol(); }, 'chico', 'Contraer el árbol')),
    D.arbol, D.ficha);
  D.pPlanos = h('div', { class: 'p3d-pest', 'data-pest': 'planos', hidden: true });
  D.pModelos = h('div', { class: 'p3d-pest', 'data-pest': 'modelos', hidden: true });
  D.lado = h('aside', { class: 'p3d-lado', 'aria-label': 'Panel lateral' }, D.tabs, D.pPiezas, D.pPlanos, D.pModelos);
  // vista 3D
  D.v3d = h('div', { class: 'p3d-v3d' });
  D.etiqueta3d = h('div', { class: 'p3d-etq3d', hidden: true });
  D.explosion = h('input', { type: 'range', min: 0, max: 1, step: 0.01, value: 0, 'aria-label': 'Explosión' });
  D.explosion.addEventListener('input', () => A.explosion(+D.explosion.value));
  const conmutador = (ic, titulo, fn, id) => { const b = ico(ic, titulo, () => { const v = !b.classList.contains('activo'); b.classList.toggle('activo', v); b.setAttribute('aria-pressed', v); fn(v); }); b.setAttribute('aria-pressed', 'false'); if (id) D[id] = b; return b; };
  D.barra3d = h('div', { class: 'p3d-barra3d', role: 'toolbar', 'aria-label': 'Vista 3D' },
    h('div', { class: 'p3d-grupo' }, btn('Iso', () => A.vista3d('iso'), 'chico', 'Vista isométrica'), btn('Planta', () => A.vista3d('planta'), 'chico', 'Vista superior'), btn('Frente', () => A.vista3d('frontal'), 'chico', 'Alzado frontal'), btn('Lateral', () => A.vista3d('derecha'), 'chico', 'Lateral derecho')),
    h('div', { class: 'p3d-grupo' }, ico('encuadrar', 'Encuadrar (F: la selección)', () => A.encuadrar()),
      conmutador('rayos', 'Rayos X: ver la pieza seleccionada a través de las demás (X)', v => A.rayosX(v), 'bRayos'),
      conmutador('planos3d', 'Planos en 3D: dibuja cada vista del plano en su posición, detrás del modelo', v => A.planos3d(v), 'bPlanos3d'),
      conmutador('rejilla', 'Rejilla', v => A.rejilla(v), 'bRejilla')),
    h('label', { class: 'p3d-grupo p3d-explosion', title: 'Separar las piezas (explosión)' }, icono('explosion'), D.explosion),
    h('div', { class: 'p3d-grupo' }, ico('aislar', 'Aislar la selección (I)', () => A.aislar()), ico('todo', 'Mostrar todo (Mayús+H)', () => A.mostrarTodo())));
  D.bRejilla.classList.add('activo'); D.bRejilla.setAttribute('aria-pressed', 'true');
  D.pista3d = h('div', { class: 'p3d-pista3d', text: 'Arrastrar: girar · rueda: acercar · botón derecho: desplazar · clic: elegir pieza · doble clic: enfocar' });
  D.cont3d = h('div', { class: 'p3d-cont3d' });
  D.v3d.append(D.cont3d, D.barra3d, D.etiqueta3d, D.pista3d);
  // separador y plano
  D.sep = h('div', { class: 'p3d-separador', role: 'separator', 'aria-orientation': 'vertical', 'aria-label': 'Ajustar el ancho del plano', tabindex: '0', title: 'Arrastra para cambiar el reparto entre el modelo 3D y el plano (doble clic: mitad y mitad)' });
  D.contPlano = h('div', { class: 'p3d-cont-plano' });
  // bienvenida
  D.bienvenida = h('div', { class: 'p3d-bienvenida', hidden: true });
  D.main = h('main', { class: 'p3d-main' }, D.lado, h('div', { class: 'p3d-centro' }, D.v3d, D.sep, D.contPlano, D.bienvenida));
  D.estado = h('span', { class: 'p3d-estado-msg', role: 'status' });
  D.stats = h('span', { class: 'p3d-stats' });
  D.pie = h('footer', { class: 'p3d-pie' }, ico('panel', 'Mostrar u ocultar el panel lateral', () => document.body.classList.toggle(matchMedia('(max-width:900px)').matches ? 'con-lado-movil' : 'sin-lado')), D.estado, D.stats);
  document.body.append(barra, D.main, D.pie);
  instalarSeparador();
  instalarArrastrar();
  rellenarMenu();
  cambiarPestaña('piezas');
  return { cont3d: D.cont3d, contPlano: D.contPlano };
}

function rellenarMenu() {
  const item = (txt, fn, atajo, cls = '') => h('button', { type: 'button', role: 'menuitem', class: 'p3d-menu-item ' + cls, onclick: () => { D.menuArchivo.hidden = true; fn(); } }, h('span', { text: txt }), atajo ? h('kbd', { text: atajo }) : null);
  D.menuArchivo.replaceChildren(
    item('Nuevo proyecto', () => A.nuevo(), '', 'solo-edicion'),
    item('Abrir proyecto (.p3d)…', () => A.abrir(), 'Ctrl+O'),
    item('Guardar proyecto', () => A.guardar(), 'Ctrl+S'),
    h('hr'),
    item('Exportar modelo 3D (GLB)', () => A.exportarGLB()),
    item('Exportar visor autónomo (HTML)', () => A.exportarHTML()),
    item('Exportar vínculos pieza → plano (JSON)', () => A.exportarVinculos('json')),
    item('Exportar vínculos pieza → plano (CSV)', () => A.exportarVinculos('csv')),
    item('Importar vínculos (vinculos_plano.json)…', () => A.importarVinculos(), '', 'solo-edicion'),
    item('Vincular piezas por código con los planos', () => A.vincularPorCodigo(), '', 'solo-edicion'),
    h('hr'),
    item('Ejemplo: soporte modelado desde su plano', () => A.ejemplo('soporte')),
    item('Ejemplo: pasamanos MG 57 (CAD + plano 5184-0002)', () => A.ejemplo('pasamanos')),
    h('hr'),
    item('Capturar imagen de la vista 3D (PNG)', () => A.captura()));
}
function alternarMenu() { D.menuArchivo.hidden = !D.menuArchivo.hidden; if (!D.menuArchivo.hidden) D.menuArchivo.querySelector('button').focus(); }

function instalarSeparador() {
  const centro = D.sep.parentElement;
  let guardado = null; try { guardado = localStorage.getItem('p3d.anchoPlano'); } catch (e) { }
  const poner = f => { f = clamp(f, 0.22, 0.78); centro.style.setProperty('--plano', (f * 100).toFixed(2) + '%'); try { localStorage.setItem('p3d.anchoPlano', f); } catch (e) { } };
  centro.style.setProperty('--plano', ((+guardado || 0.46) * 100) + '%');
  let arr = null;
  D.sep.addEventListener('pointerdown', e => { arr = { id: e.pointerId }; D.sep.setPointerCapture(e.pointerId); document.body.classList.add('redimensionando'); });
  D.sep.addEventListener('pointermove', e => { if (!arr) return; const r = centro.getBoundingClientRect(); poner((r.right - e.clientX) / r.width); });
  const fin = () => { arr = null; document.body.classList.remove('redimensionando'); };
  D.sep.addEventListener('pointerup', fin); D.sep.addEventListener('pointercancel', fin);
  D.sep.addEventListener('dblclick', () => poner(0.5));
  D.sep.addEventListener('keydown', e => { const r = centro.getBoundingClientRect(), act = parseFloat(centro.style.getPropertyValue('--plano')) / 100 || 0.46; if (e.key === 'ArrowLeft') poner(act + 0.03); if (e.key === 'ArrowRight') poner(act - 0.03); void r; });
}
function instalarArrastrar() {
  const capa = h('div', { class: 'p3d-soltar', hidden: true }, h('div', {}, h('b', { text: 'Suelta los archivos' }), h('span', { text: 'Planos (PDF, PNG, JPG, TIFF, SVG) · modelos 3D (GLB, OBJ, STL, STEP…) · proyecto .p3d' })));
  document.body.append(capa);
  let n = 0;
  window.addEventListener('dragenter', e => { if (![...(e.dataTransfer.types || [])].includes('Files')) return; n++; capa.hidden = false; });
  window.addEventListener('dragleave', () => { n = Math.max(0, n - 1); if (!n) capa.hidden = true; });
  window.addEventListener('dragover', e => { if ([...(e.dataTransfer.types || [])].includes('Files')) e.preventDefault(); });
  window.addEventListener('drop', e => { e.preventDefault(); n = 0; capa.hidden = true; const f = [...(e.dataTransfer.files || [])]; if (f.length) A.archivosSoltados(f); });
}

export function cambiarPestaña(t) {
  pestaña = t;
  D.tabs.querySelectorAll('.p3d-tab').forEach(b => { b.classList.toggle('activo', b.dataset.tab === t); b.setAttribute('aria-selected', b.dataset.tab === t); });
  D.pPiezas.hidden = t !== 'piezas'; D.pPlanos.hidden = t !== 'planos'; D.pModelos.hidden = t !== 'modelos';
  if (t === 'planos') refrescarPlanos(); if (t === 'modelos') refrescarModelos();
}
export function refrescarCuentas() {
  if (!S.P) return;
  const c = { piezas: S.P.elementos.length, planos: S.P.planos.length, modelos: S.P.modelos.length };
  D.tabs.querySelectorAll('[data-cuenta]').forEach(x => { x.textContent = c[x.dataset.cuenta] || ''; });
}
export function refrescarNombre() { if (S.P && document.activeElement !== D.nombre) D.nombre.value = S.P.nombre; document.title = (S.P ? S.P.nombre + ' · ' : '') + 'Planos y modelos 3D'; }
export function refrescarHistorial() { D.deshacer.disabled = !ST.puedeDeshacer(); D.rehacer.disabled = !ST.puedeRehacer(); }
export function estado(msg, ms = 0) { D.estado.textContent = msg || ''; if (ms) { const t = msg; setTimeout(() => { if (D.estado.textContent === t) D.estado.textContent = ''; }, ms); } }
export function stats(txt) { D.stats.textContent = txt; }

// ---------------------------------------------------------------- árbol de piezas
const normal = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
export function refrescarArbol() {
  if (!S.P) return;
  refrescarCuentas();
  const sel = S.sel && S.sel.id;
  const filas = [];
  const q = normal(filtro);
  let visibles = null;
  if (q) {
    visibles = new Set();
    for (const e of S.P.elementos) if (normal(e.codigo) === q || normal(e.codigo).startsWith(q) || normal(e.nombre).includes(q)) { visibles.add(e.id); for (const a of ST.ancestros(e)) visibles.add(a.id); }
  }
  const ordenar = l => l.slice().sort((a, b) => (a.codigo && b.codigo ? a.codigo.localeCompare(b.codigo, 'es', { numeric: true }) : a.codigo ? -1 : b.codigo ? 1 : 0));
  let total = 0;
  const pintar = (lista, prof) => {
    for (const e of ordenar(lista)) {
      if (visibles && !visibles.has(e.id)) continue;
      if (++total > 1500) return;
      const hs = ST.hijos(e.id), abierto = q ? true : abiertos.has(e.id);
      const inst = new Set((e.instancias || []).map(x => x.modeloId + ':' + (x.inst != null ? 'i' + x.inst : x.nodo))).size;
      const conSitio = ST.sitiosPropios(e).length > 0;
      const visible = e.visible !== false;
      const fila = h('div', { class: 'p3d-fila' + (e.id === sel ? ' sel' : '') + (visible ? '' : ' oculta'), role: 'treeitem', 'aria-selected': e.id === sel, 'aria-expanded': hs.length ? String(abierto) : null, 'data-id': e.id, style: { paddingLeft: (4 + prof * 14) + 'px' }, tabindex: '-1' },
        hs.length ? h('button', { type: 'button', class: 'p3d-caret' + (abierto ? ' abierto' : ''), 'aria-label': abierto ? 'Contraer' : 'Desplegar', html: ICONOS.der, onclick: ev => { ev.stopPropagation(); if (abiertos.has(e.id)) abiertos.delete(e.id); else abiertos.add(e.id); refrescarArbol(); } }) : h('span', { class: 'p3d-caret-vacio' }),
        h('span', { class: 'p3d-tipo ' + (e.tipo === 'conjunto' ? 'conj' : e.trazo ? 'trazo' : 'modelo'), title: e.tipo === 'conjunto' ? 'Conjunto' : e.trazo ? 'Pieza trazada en el plano' : 'Pieza de un modelo 3D', style: e.trazo ? { background: e.color } : null }),
        e.codigo ? h('span', { class: 'p3d-codigo', text: e.codigo }) : null,
        h('span', { class: 'p3d-fila-nombre', text: e.nombre || 'Sin nombre' }),
        inst > 1 ? h('span', { class: 'p3d-mult', text: '×' + inst }) : null,
        h('span', { class: 'p3d-pin' + (conSitio ? ' si' : ''), title: conSitio ? 'Tiene ubicación en el plano' : 'Sin ubicación propia en el plano', html: ICONOS.plano }),
        h('button', { type: 'button', class: 'p3d-ojo', title: visible ? 'Ocultar' : 'Mostrar', 'aria-label': visible ? 'Ocultar' : 'Mostrar', html: visible ? ICONOS.ojo : ICONOS.ojoNo, onclick: ev => { ev.stopPropagation(); A.visible(e.id, !visible); } }));
      fila.addEventListener('click', () => A.seleccionar(e.id, 'arbol'));
      fila.addEventListener('dblclick', () => A.enfocarElemento(e.id));
      filas.push(fila);
      if (hs.length && abierto) pintar(hs, prof + 1);
    }
  };
  pintar(ST.hijos(null), 0);
  if (!filas.length) filas.push(h('p', { class: 'p3d-nota p3d-vacio-arbol', text: q ? 'Sin resultados.' : 'Aún no hay piezas. Traza una en el plano (herramientas a la izquierda del plano) o adjunta un modelo 3D.' }));
  if (total > 1500) filas.push(h('p', { class: 'p3d-nota', text: 'Se muestran las primeras 1500 filas. Usa el buscador.' }));
  D.arbol.replaceChildren(...filas);
}
export function expandirRaices() {
  abiertos.clear();
  const raices = ST.hijos(null);
  if (raices.length <= 3) for (const r of raices) if (ST.hijos(r.id).length && ST.hijos(r.id).length <= 80) abiertos.add(r.id);
}
export function revelarEnArbol(id) {
  const e = ST.elemento(id); if (!e) return;
  let cambio = false; for (const a of ST.ancestros(e)) if (!abiertos.has(a.id)) { abiertos.add(a.id); cambio = true; }
  if (cambio || !D.arbol.querySelector(`[data-id="${id}"]`)) refrescarArbol();
  D.arbol.querySelectorAll('.p3d-fila.sel').forEach(f => { f.classList.remove('sel'); f.setAttribute('aria-selected', 'false'); });
  const f = D.arbol.querySelector(`[data-id="${CSS.escape(id)}"]`);
  if (f) { f.classList.add('sel'); f.setAttribute('aria-selected', 'true'); f.scrollIntoView({ block: 'nearest' }); }
}
export function marcarSeleccionArbol() {
  D.arbol.querySelectorAll('.p3d-fila').forEach(f => { const s = S.sel && f.dataset.id === S.sel.id; f.classList.toggle('sel', !!s); f.setAttribute('aria-selected', !!s); });
}

// ---------------------------------------------------------------- ficha de la pieza
export function refrescarFicha(forzar = false) {
  if (!forzar && D.ficha.contains(document.activeElement) && document.activeElement.tagName !== 'BUTTON') return;
  const e = ST.seleccionado();
  if (!e) { D.ficha.replaceChildren(h('p', { class: 'p3d-nota', text: 'Haz clic en una pieza del modelo 3D, del árbol o del plano para ver su ficha y su ubicación en el plano.' })); return; }
  const visor = document.body.classList.contains('modo-visor');
  const nodos = [];
  // cabecera y ruta
  const ruta = ST.ancestros(e).reverse();
  if (ruta.length) nodos.push(h('div', { class: 'p3d-ruta' }, ruta.map(a => h('button', { type: 'button', class: 'p3d-enlace', text: ST.etiqueta(a), onclick: () => A.seleccionar(a.id, 'arbol') }))));
  nodos.push(h('div', { class: 'p3d-ficha-cab' }, e.codigo ? h('span', { class: 'p3d-codigo grande', text: e.codigo }) : null, h('b', { text: e.nombre || 'Sin nombre' })));
  const inst = e.instancias || [];
  const grupos = [...new Set(inst.map(x => x.modeloId + ':' + (x.inst != null ? 'i' + x.inst : x.nodo)))];
  if (S.sel && S.sel.instancia && grupos.length > 1) {
    const si = S.sel.instancia, i = grupos.indexOf(si.modeloId + ':' + (si.inst != null ? 'i' + si.inst : si.nodo));
    if (i >= 0) nodos.push(h('p', { class: 'p3d-nota', text: `Instancia ${i + 1} de ${grupos.length} (resaltada; las demás, en tono suave).` }));
  }
  if (visor) {
    if (e.descripcion) nodos.push(h('p', { class: 'p3d-desc', text: e.descripcion }));
  } else {
    const campo = (et, input) => h('label', { class: 'p3d-campo' }, h('span', { text: et }), input);
    const txt = (prop, ph) => { const i = h('input', { type: 'text', value: e[prop] || '', placeholder: ph || '', spellcheck: 'false' }); i.addEventListener('change', () => ST.actualizarElemento(e.id, { [prop]: i.value.trim() })); i.addEventListener('keydown', ev => { if (ev.key === 'Enter') i.blur(); }); return i; };
    const conjuntos = S.P.elementos.filter(x => x.tipo === 'conjunto' && x.id !== e.id && !ST.descendientes(e, false).includes(x));
    const selPadre = h('select', {}, h('option', { value: '', text: '(sin conjunto)' }), conjuntos.map(c => h('option', { value: c.id, text: ST.etiqueta(c), selected: c.id === e.padreId })));
    selPadre.addEventListener('change', () => ST.actualizarElemento(e.id, { padreId: selPadre.value || null }));
    const selTipo = h('select', {}, h('option', { value: 'pieza', text: 'Pieza', selected: e.tipo !== 'conjunto' }), h('option', { value: 'conjunto', text: 'Conjunto', selected: e.tipo === 'conjunto' }));
    selTipo.addEventListener('change', () => ST.actualizarElemento(e.id, { tipo: selTipo.value }));
    const desc = h('textarea', { rows: 2, value: e.descripcion || '', placeholder: 'Material, norma, observaciones…' });
    desc.addEventListener('change', () => ST.actualizarElemento(e.id, { descripcion: desc.value }));
    nodos.push(h('div', { class: 'p3d-campos2' }, campo('Código', txt('codigo', 'p. ej. 24C')), campo('Tipo', selTipo)));
    nodos.push(campo('Nombre', txt('nombre')));
    nodos.push(campo('Conjunto', selPadre));
    nodos.push(campo('Descripción', desc));
  }
  // pieza trazada
  if (e.trazo) {
    const t = e.trazo, v = ST.vista(t.vistaId);
    const med = v ? medidasTrazo(v, t) : null;
    const sec = [h('h3', { class: 'p3d-h3', text: 'Pieza trazada en el plano' })];
    if (v && v.sinEscala) sec.push(h('p', { class: 'p3d-aviso', text: `La vista «${v.nombre}» no tiene escala: las medidas son provisionales. Usa la herramienta Escala (K) o define 1:N en la pestaña Planos.` }));
    if (!visor) {
      const numInput = (val, fn, titulo) => {
        const i = h('input', { type: 'text', inputmode: 'decimal', value: num(val, 2), title: titulo || '' });
        const aplicar = () => { const n = leerNum(i.value); if (isFinite(n)) fn(n); else i.value = num(val, 2); };
        i.addEventListener('change', aplicar);
        i.addEventListener('keydown', ev => {
          if (ev.key === 'Enter') { i.blur(); return; }
          if (ev.key === 'ArrowUp' || ev.key === 'ArrowDown') { ev.preventDefault(); const paso = ev.shiftKey ? 10 : ev.altKey ? 0.1 : 1; const n = (leerNum(i.value, 0) || 0) + (ev.key === 'ArrowUp' ? paso : -paso); i.value = num(n, 2); fn(n); }
        });
        return i;
      };
      const selVista = h('select', {}, S.P.vistas.map(x => h('option', { value: x.id, text: x.nombre + ' · ' + (ST.NOMBRE_TIPO_VISTA[x.tipo] || x.tipo), selected: x.id === t.vistaId })));
      selVista.addEventListener('change', () => ST.actualizarTrazo(e.id, { vistaId: selVista.value }));
      const selOp = h('select', {}, h('option', { value: 'extruir', text: 'Extruir (prisma)', selected: t.operacion !== 'revolucion' }), h('option', { value: 'revolucion', text: 'Revolución (torno)', selected: t.operacion === 'revolucion' }));
      selOp.addEventListener('change', () => ST.actualizarTrazo(e.id, { operacion: selOp.value }));
      const color = h('input', { type: 'color', value: e.color || '#8aa4b2', title: 'Color de la pieza' });
      color.addEventListener('change', () => ST.actualizarElemento(e.id, { color: color.value }));
      sec.push(h('label', { class: 'p3d-campo' }, h('span', { text: 'Vista' }), selVista));
      sec.push(h('div', { class: 'p3d-campos2' }, h('label', { class: 'p3d-campo' }, h('span', { text: 'Operación' }), selOp), h('label', { class: 'p3d-campo' }, h('span', { text: 'Color' }), color)));
      if (t.operacion === 'revolucion') {
        const selEje = h('select', {}, h('option', { value: 'vertical', text: 'Vertical (centro del trazo)', selected: t.eje !== 'horizontal' }), h('option', { value: 'horizontal', text: 'Horizontal (centro del trazo)', selected: t.eje === 'horizontal' }));
        selEje.addEventListener('change', () => ST.actualizarTrazo(e.id, { eje: selEje.value, ejeValor: undefined }));
        sec.push(h('div', { class: 'p3d-campos2' }, h('label', { class: 'p3d-campo' }, h('span', { text: 'Eje de giro' }), selEje),
          h('label', { class: 'p3d-campo', title: 'Posición del eje a lo largo de la profundidad de la vista' }, h('span', { text: 'Eje a (mm)' }), numInput(t.desplazamiento || 0, n => ST.actualizarTrazo(e.id, { desplazamiento: n }), 'Distancia del eje de giro al plano de la vista, hacia el observador'))));
      } else {
        sec.push(h('div', { class: 'p3d-campos2' },
          h('label', { class: 'p3d-campo' }, h('span', { text: 'Profundidad (mm)' }), numInput(t.profundidad || 0, n => ST.actualizarTrazo(e.id, { profundidad: n }), 'Espesor de la extrusión, hacia el observador de la vista. ↑/↓ cambia 1 mm; Mayús, 10 mm')),
          h('label', { class: 'p3d-campo' }, h('span', { text: 'Desde (mm)' }), numInput(t.desplazamiento || 0, n => ST.actualizarTrazo(e.id, { desplazamiento: n }), 'Posición de la cara de partida a lo largo de la profundidad de la vista (elevación en planta)'))));
      }
      sec.push(h('div', { class: 'p3d-fila-btn' },
        btn('Vértices', () => A.herramientaPlano('editar'), 'chico', 'Editar los vértices en el plano (E)', 'editar'),
        btn('Hueco', () => A.añadirHueco(), 'chico', 'Dibujar un agujero dentro de la pieza', 'hueco'),
        (t.huecos || []).length ? btn('Quitar huecos (' + t.huecos.length + ')', () => ST.actualizarTrazo(e.id, { huecos: [] }), 'chico') : null,
        btn('Duplicar', () => A.duplicar(e.id), 'chico', 'Copia la pieza a continuación (por su profundidad)', 'copiar')));
    }
    if (med) sec.push(h('p', { class: 'p3d-medidas', text: t.forma === 'circulo' ? `Ø ${mm(med.diametro)} · área ${num(med.area / 100, 1)} cm²` : `${mm(med.ancho)} × ${mm(med.alto)} · área ${num(med.area / 100, 1)} cm²` + (t.operacion !== 'revolucion' ? ` · volumen ${num(med.area * Math.abs(t.profundidad || 0) / 1e6, 2)} dm³` : '') }));
    nodos.push(h('section', { class: 'p3d-sec' }, sec));
  }
  // pieza de modelo
  if (inst.length) {
    const nombres = [...new Set(inst.map(i => (ST.modelo(i.modeloId) || {}).nombre).filter(Boolean))];
    const sec = [h('h3', { class: 'p3d-h3', text: 'Modelo 3D' }), h('p', { class: 'p3d-nota', text: `${inst.length} objeto${inst.length > 1 ? 's' : ''} de ${nombres.join(', ') || 'un modelo'}.` })];
    if (e.datos) sec.push(h('dl', { class: 'p3d-datos' }, Object.entries(e.datos).slice(0, 14).flatMap(([k, v]) => [h('dt', { text: k }), h('dd', { text: String(v) })])));
    nodos.push(h('section', { class: 'p3d-sec' }, sec));
  }
  // ubicaciones
  const sitios = ST.sitiosPropios(e);
  const secU = [h('h3', { class: 'p3d-h3', text: 'Ubicaciones en el plano' })];
  if (!sitios.length) {
    const r = ST.sitiosDe(e);
    secU.push(h('p', { class: 'p3d-nota', text: r.sitios.length ? `Sin ubicación propia: el plano muestra la del conjunto ${ST.etiqueta(r.de)}.` : 'Sin ubicaciones.' }));
  }
  secU.push(h('div', { class: 'p3d-ubis' }, sitios.map((s, i) => {
    const p = ST.plano(s.planoId), hoja = p && p.paginas[s.pagina - 1] ? (p.paginas[s.pagina - 1].hoja || 'hoja ' + s.pagina) : 'hoja ' + s.pagina;
    return h('div', { class: 'p3d-ubi' },
      h('button', { type: 'button', class: 'p3d-ubi-ver', title: 'Ver en el plano', onclick: () => A.verSitio(e.id, i) },
        h('span', { class: 'p3d-ubi-tipo', text: ST.TIPOS_UBICACION[s.tipo] || s.tipo }), h('span', { text: hoja + (s.texto && s.tipo !== 'contorno' ? ' · ' + s.texto.slice(0, 40) : s.tipo === 'contorno' ? ' · ' + (s.texto || '') : '') })),
      !visor && s.tipo !== 'contorno' ? ico('basura', 'Quitar esta ubicación', () => ST.quitarUbicacion(e.id, s.id), 'chico') : null);
  })));
  if (!visor) secU.push(h('div', { class: 'p3d-fila-btn' },
    btn('Marcar en el plano', () => A.herramientaPlano('zona'), 'chico', 'Recuadra en el plano el globo, la vista de detalle o la fila de la lista de partes (U)', 'zona'),
    e.codigo ? btn('Buscar «' + e.codigo + '»', () => A.buscarCodigo(e.id), 'chico', 'Buscar el código en el texto de los planos PDF', 'buscar') : null));
  nodos.push(h('section', { class: 'p3d-sec' }, secU));
  // acciones
  nodos.push(h('div', { class: 'p3d-fila-btn p3d-acciones-ficha' },
    btn('Enfocar', () => A.enfocarElemento(e.id), 'chico', 'Acercar la cámara (F)', 'encuadrar'),
    btn('Aislar', () => A.aislar(), 'chico', 'Ver solo esta pieza (I)', 'aislar'),
    btn(e.visible === false ? 'Mostrar' : 'Ocultar', () => A.visible(e.id, e.visible === false), 'chico', 'H', e.visible === false ? 'ojo' : 'ojoNo'),
    !visor ? btn('Eliminar', () => A.eliminar(e.id), 'chico peligro', 'Supr', 'basura') : null));
  D.ficha.replaceChildren(...nodos);
}
export function enfocarCampo(nombre) {
  const l = [...D.ficha.querySelectorAll('.p3d-campo')].find(x => x.querySelector('span') && x.querySelector('span').textContent.startsWith(nombre));
  const i = l && l.querySelector('input'); if (i) { i.focus(); i.select(); }
}

// ---------------------------------------------------------------- pestaña Planos
export function refrescarPlanos() {
  refrescarCuentas();
  if (pestaña !== 'planos' || !S.P) return;
  const visor = document.body.classList.contains('modo-visor');
  const nodos = [];
  if (!visor) nodos.push(h('div', { class: 'p3d-fila-btn' }, btn('Añadir plano', () => A.añadirPlanos(), 'chico primario', 'PDF o imagen', 'mas')));
  if (!S.P.planos.length) nodos.push(h('p', { class: 'p3d-nota', text: 'Añade un plano en PDF (mejor si es vectorial, exportado desde el CAD) o una imagen escaneada.' }));
  for (const p of S.P.planos) {
    const vistas = S.P.vistas.filter(v => v.planoId === p.id);
    const nombre = h('input', { type: 'text', value: p.nombre, 'aria-label': 'Nombre del plano', disabled: visor });
    nombre.addEventListener('change', () => { ST.actualizarPlano(p.id, { nombre: nombre.value.trim() || p.nombre }); A.planosCambiados(); });
    const tarjeta = h('div', { class: 'p3d-tarjeta' },
      h('div', { class: 'p3d-tarjeta-cab' }, icono('plano'), nombre, !visor ? ico('basura', 'Quitar el plano', () => A.quitarPlano(p.id), 'chico') : null),
      h('p', { class: 'p3d-nota', text: `${p.tipo === 'pdf' ? 'PDF' : 'Imagen'} · ${p.paginas.length} hoja${p.paginas.length > 1 ? 's' : ''} · ${vistas.length} vista${vistas.length === 1 ? '' : 's'}` }),
      h('div', { class: 'p3d-hojas' }, p.paginas.map((pg, i) => {
        const vs = vistas.filter(v => v.pagina === i + 1);
        return h('div', { class: 'p3d-hoja' },
          h('div', { class: 'p3d-hoja-cab' },
            h('button', { type: 'button', class: 'p3d-enlace', text: pg.hoja || 'Hoja ' + (i + 1), title: 'Ver la hoja', onclick: () => A.verHoja(p.id, i + 1) }),
            !visor ? ico('editar', 'Cambiar el rótulo de la hoja', async () => { const r = await dialogo({ titulo: 'Rótulo de la hoja', campos: [{ id: 'h', etiqueta: 'Rótulo (p. ej. M-0003)', valor: pg.hoja || '' }] }); if (r) { const ps = p.paginas.map((x, k) => k === i ? Object.assign({}, x, { hoja: r.h.trim() || null }) : x); ST.actualizarPlano(p.id, { paginas: ps }); A.planosCambiados(); } }, 'chico') : null),
          vs.map(v => h('div', { class: 'p3d-vista-item' },
            h('button', { type: 'button', class: 'p3d-vista-ver', title: 'Ver la vista', onclick: () => A.verVista(v.id) },
              h('b', { text: v.nombre }), h('span', { text: (ST.NOMBRE_TIPO_VISTA[v.tipo] || v.tipo) + ' · ' + (v.sinEscala ? 'sin escala' : (v.escalaTexto || '1:' + num(v.mmPorUnidad / (p.tipo === 'pdf' ? 25.4 / 72 : 1), 2) + (p.tipo === 'pdf' ? '' : ' mm/px'))) + ' · ' + S.P.elementos.filter(e => e.trazo && e.trazo.vistaId === v.id).length + ' piezas' })),
            !visor ? ico('varita', 'Detectar piezas: crea en 3D todas las zonas cerradas del dibujo de esta vista', () => A.detectarPiezas(v.id), 'chico') : null,
            !visor ? ico('editar', 'Editar la vista', () => A.editarVista(v.id), 'chico') : null,
            !visor ? ico('basura', 'Quitar la vista (y sus piezas trazadas)', () => A.quitarVista(v.id), 'chico') : null)));
      })));
    nodos.push(tarjeta);
  }
  if (!visor) nodos.push(h('div', { class: 'p3d-ayuda-corta' }, h('b', { text: 'Cómo modelar desde el plano' }), h('ol', {},
    h('li', { text: 'Recuadra cada vista del plano con la herramienta Vista (Q) e indica si es planta, alzado o lateral y su escala (se lee del rótulo «ESCALA 1:N» si el PDF lo trae).' }),
    h('li', { text: 'Marca el origen común de las vistas (O): un eje o una esquina que se vea en todas.' }),
    h('li', { text: 'Traza cada pieza con rectángulo, polígono, círculo o contorno automático, o pulsa la varita junto a una vista para detectar todas sus piezas a la vez. Se crean en 3D al instante.' }),
    h('li', { text: 'Ajusta la profundidad y la posición «Desde» midiendo en otra vista (M), o elige revolución para piezas de torno.' }))));
  D.pPlanos.replaceChildren(...nodos);
}

// ---------------------------------------------------------------- pestaña Modelos
export function refrescarModelos() {
  refrescarCuentas();
  if (pestaña !== 'modelos' || !S.P) return;
  const visor = document.body.classList.contains('modo-visor');
  const nodos = [];
  if (!visor) nodos.push(h('div', { class: 'p3d-fila-btn' }, btn('Adjuntar modelo 3D', () => A.adjuntarModelo(), 'chico primario', '', 'mas'), btn('Vincular por código', () => A.vincularPorCodigo(), 'chico', 'Buscar en los planos PDF el código de cada pieza sin ubicación', 'enlace')));
  if (!S.P.modelos.length) nodos.push(h('p', { class: 'p3d-nota', text: 'Formatos: GLB/GLTF, OBJ (+MTL), STL, PLY, FBX, 3MF, DAE y STEP/IGES (con la carpeta «complementos»). Los modelos se guardan dentro del proyecto como GLB.' }));
  for (const m of S.P.modelos) {
    const numIn = (val, fn, et) => { const i = h('input', { type: 'text', inputmode: 'decimal', value: num(val, 2), 'aria-label': et, disabled: visor }); i.addEventListener('change', () => { const n = leerNum(i.value); if (isFinite(n)) fn(n); }); return i; };
    const unidad = h('select', { disabled: visor, 'aria-label': 'Unidades del archivo' }, Object.keys(UNIDADES).map(u => h('option', { value: u, text: NOMBRE_UNIDAD[u], selected: u === m.unidad })));
    unidad.addEventListener('change', () => ST.actualizarModelo(m.id, { unidad: unidad.value, escala: UNIDADES[unidad.value] }));
    const pos = [0, 1, 2].map(k => numIn(m.posicion[k], n => { const p = m.posicion.slice(); p[k] = n; ST.actualizarModelo(m.id, { posicion: p }); }, 'Posición ' + 'XYZ'[k]));
    const rot = [0, 1, 2].map(k => numIn(m.rotacion[k], n => { const r = m.rotacion.slice(); r[k] = n; ST.actualizarModelo(m.id, { rotacion: r }); }, 'Rotación ' + 'XYZ'[k]));
    const girar = k => { const r = m.rotacion.slice(); r[k] = ((r[k] || 0) + 90) % 360; ST.actualizarModelo(m.id, { rotacion: r }); };
    const nPiezas = S.P.elementos.filter(e => (e.instancias || []).some(i => i.modeloId === m.id)).length;
    nodos.push(h('div', { class: 'p3d-tarjeta' },
      h('div', { class: 'p3d-tarjeta-cab' }, icono('cubo'), h('b', { text: m.nombre }),
        ico(m.visible === false ? 'ojoNo' : 'ojo', m.visible === false ? 'Mostrar el modelo' : 'Ocultar el modelo', () => ST.actualizarModelo(m.id, { visible: m.visible === false }), 'chico'),
        !visor ? ico('basura', 'Quitar el modelo y sus piezas', () => A.quitarModelo(m.id), 'chico') : null),
      h('p', { class: 'p3d-nota', text: `${(m.formato || 'glb').toUpperCase()}${m.formato && m.formato !== 'glb' ? ' (convertido a GLB)' : ''} · ${nPiezas} piezas` }),
      h('label', { class: 'p3d-campo' }, h('span', { text: 'Unidades del archivo' }), unidad),
      h('div', { class: 'p3d-xyz' }, h('span', { text: 'Posición (mm)' }), ...pos),
      h('div', { class: 'p3d-xyz' }, h('span', { text: 'Rotación (°)' }), ...rot),
      !visor ? h('div', { class: 'p3d-fila-btn' }, btn('Girar X 90°', () => girar(0), 'chico'), btn('Girar Y 90°', () => girar(1), 'chico'), btn('Girar Z 90°', () => girar(2), 'chico'), btn('Apoyar en el suelo', () => A.apoyarModelo(m.id), 'chico', 'Coloca el modelo sobre Y = 0 y centrado')) : null));
  }
  D.pModelos.replaceChildren(...nodos);
}

// ---------------------------------------------------------------- etiqueta flotante en 3D
export function etiqueta3d(e) {
  if (!e) { D.etiqueta3d.hidden = true; return; }
  D.etiqueta3d.hidden = false;
  D.etiqueta3d.replaceChildren(e.codigo ? h('span', { class: 'p3d-codigo', text: e.codigo }) : null, h('span', { text: e.nombre || 'Sin nombre' }));
}

// ---------------------------------------------------------------- bienvenida
export function bienvenida(visible, { autoguardado } = {}) {
  D.bienvenida.hidden = !visible;
  if (!visible) return;
  const tarjeta = (ic, titulo, texto, fn, cls = '') => h('button', { type: 'button', class: 'p3d-bv-tarjeta ' + cls, onclick: fn }, icono(ic), h('b', { text: titulo }), h('span', { text: texto }));
  D.bienvenida.replaceChildren(h('div', { class: 'p3d-bv' },
    h('h1', { text: 'Planos y modelos 3D' }),
    h('p', { class: 'p3d-bv-sub', text: 'Convierte planos 2D en modelos 3D y relaciona cada pieza con su ubicación exacta en el plano: haz clic en una pieza del modelo y el plano, a la derecha, se centra en ella sin ocultar el 3D.' }),
    h('div', { class: 'p3d-bv-grid' },
      tarjeta('plano', 'Añadir un plano', 'PDF vectorial o imagen (PNG, JPG, TIFF, SVG). Después traza las piezas.', () => A.añadirPlanos(), 'primario'),
      tarjeta('cubo', 'Adjuntar un modelo 3D', 'GLB, OBJ, STL, PLY, FBX, 3MF, DAE, STEP o IGES. Luego vincula sus piezas al plano.', () => A.adjuntarModelo()),
      tarjeta('carpeta', 'Abrir un proyecto', 'Archivo .p3d guardado con esta herramienta.', () => A.abrir()),
      autoguardado ? tarjeta('deshacer', 'Recuperar el último trabajo', `${autoguardado.nombre} · ${new Date(autoguardado.fecha).toLocaleString('es-ES')}`, () => A.recuperar()) : null),
    h('h2', { text: 'Ejemplos' }),
    h('div', { class: 'p3d-bv-grid' },
      tarjeta('editar', 'Soporte modelado desde su plano', 'Plano de ejemplo con planta y alzado: piezas trazadas, extruidas y de revolución, con globos y lista de partes.', () => A.ejemplo('soporte')),
      tarjeta('enlace', 'Pasamanos MG 57', 'Modelo CAD del pasamanos (1 025 piezas) con el plano 5184-0002 y sus 315 ubicaciones. Necesita la carpeta «ejemplos».', () => A.ejemplo('pasamanos'))),
    h('p', { class: 'p3d-bv-pie', text: 'También puedes arrastrar los archivos a la ventana. Todo funciona sin conexión y sin instalar nada; el trabajo se guarda en un archivo .p3d.' })));
}

// ---------------------------------------------------------------- ayuda
export function mostrarAyuda() {
  const cont = h('div', { class: 'p3d-ayuda' }, AYUDA.map(s => h('section', {}, h('h3', { text: s.titulo }), s.html ? h('div', { html: s.html }) : null)));
  dialogo({ titulo: 'Ayuda · Planos y modelos 3D', contenido: cont, aceptar: 'Cerrar', cancelar: null, ancho: 'min(860px, calc(100vw - 32px))' });
}

export { aviso, confirmar };
