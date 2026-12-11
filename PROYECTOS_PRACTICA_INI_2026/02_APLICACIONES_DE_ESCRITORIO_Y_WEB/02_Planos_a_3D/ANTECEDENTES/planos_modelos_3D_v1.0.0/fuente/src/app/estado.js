/* Estado del proyecto: planos, vistas, modelos y elementos (conjuntos y piezas) con sus ubicaciones en el plano.
   Coordenadas del plano: unidades de la página (puntos PDF a escala 1 o píxeles de la imagen), origen arriba a la
   izquierda, x hacia la derecha e y hacia abajo. Unidades del modelo 3D: milímetros, Y hacia arriba.
   Toda modificación pasa por estas funciones, que avisan con eventos y guardan una copia para deshacer. */
import { crearEmisor, uid, copia } from './util.js';

export const E = crearEmisor();
export const S = {
  P: null,                 // proyecto
  archivos: new Map(),     // id → { nombre, mime, bytes: Uint8Array }
  sel: null,               // { id, instancia: {modeloId, nodo} | null, origen }
  sucio: false,
};

export const TIPOS_VISTA = [
  ['planta', 'Planta (vista superior)'],
  ['frontal', 'Alzado frontal'],
  ['posterior', 'Alzado posterior'],
  ['derecha', 'Lateral derecho'],
  ['izquierda', 'Lateral izquierdo'],
  ['inferior', 'Vista inferior'],
];
export const NOMBRE_TIPO_VISTA = Object.fromEntries(TIPOS_VISTA);
export const TIPOS_UBICACION = {
  contorno: 'Contorno trazado',
  llamada: 'Llamada (globo)',
  detalle: 'Vista de detalle',
  lista: 'Lista de partes',
  zona: 'Zona marcada',
  texto: 'Texto encontrado',
};
const PESO_UB = { contorno: 0, llamada: 1, detalle: 2, lista: 4, zona: 3, texto: 3.5 };
export const PALETA = ['#7f9cb0', '#c9a15a', '#6fa38a', '#b97a6a', '#8c84b8', '#5e9fb8', '#b5a46a', '#9a7fa3', '#6c8f6c', '#c08a4a'];

export function proyectoVacio(nombre = 'Proyecto sin título') {
  const t = new Date().toISOString();
  return { formato: 'planos-modelos-3d', version: 1, nombre, descripcion: '', unidades: 'mm', creado: t, modificado: t,
    planos: [], vistas: [], modelos: [], elementos: [], ajustes: {} };
}

// ---------------------------------------------------------------- deshacer / rehacer
const pilaDeshacer = [], pilaRehacer = [];
const LIMITE = 40;
const instantanea = () => JSON.stringify({ vistas: S.P.vistas, elementos: S.P.elementos, planos: S.P.planos.map(p => ({ id: p.id, nombre: p.nombre, paginas: p.paginas })), modelos: S.P.modelos });
function guardarDeshacer() {
  pilaDeshacer.push(instantanea()); if (pilaDeshacer.length > LIMITE) pilaDeshacer.shift();
  pilaRehacer.length = 0; E.emit('historial');
}
function restaurar(txt) {
  const o = JSON.parse(txt);
  S.P.vistas = o.vistas; S.P.elementos = o.elementos;
  for (const p of o.planos) { const q = S.P.planos.find(x => x.id === p.id); if (q) { q.nombre = p.nombre; q.paginas = p.paginas; } }
  // los modelos se conservan (sus archivos siguen cargados); solo se restauran sus propiedades
  for (const m of o.modelos) { const q = S.P.modelos.find(x => x.id === m.id); if (q) Object.assign(q, m); }
  indexar();
  if (S.sel && !elemento(S.sel.id)) S.sel = null;
  marcarSucio(); E.emit('restaurado'); E.emit('seleccion', S.sel);
}
export function deshacer() { if (!pilaDeshacer.length) return false; pilaRehacer.push(instantanea()); restaurar(pilaDeshacer.pop()); E.emit('historial'); return true; }
export function rehacer() { if (!pilaRehacer.length) return false; pilaDeshacer.push(instantanea()); restaurar(pilaRehacer.pop()); E.emit('historial'); return true; }
export const puedeDeshacer = () => pilaDeshacer.length > 0;
export const puedeRehacer = () => pilaRehacer.length > 0;
export { guardarDeshacer as puntoDeshacer };

function marcarSucio() { S.sucio = true; if (S.P) S.P.modificado = new Date().toISOString(); E.emit('sucio'); }

// ---------------------------------------------------------------- índices
const idx = { el: new Map(), hijos: new Map(), vista: new Map(), plano: new Map(), modelo: new Map() };
export function indexar() {
  idx.el = new Map(S.P.elementos.map(e => [e.id, e]));
  idx.hijos = new Map();
  for (const e of S.P.elementos) { const k = e.padreId || ''; if (!idx.hijos.has(k)) idx.hijos.set(k, []); idx.hijos.get(k).push(e); }
  idx.vista = new Map(S.P.vistas.map(v => [v.id, v]));
  idx.plano = new Map(S.P.planos.map(p => [p.id, p]));
  idx.modelo = new Map(S.P.modelos.map(m => [m.id, m]));
}
export const elemento = id => idx.el.get(id);
export const hijos = id => idx.hijos.get(id || '') || [];
export const vista = id => idx.vista.get(id);
export const plano = id => idx.plano.get(id);
export const modelo = id => idx.modelo.get(id);
export function ancestros(e) { const r = []; for (let x = e && elemento(e.padreId); x; x = elemento(x.padreId)) r.push(x); return r; }
export function descendientes(e, incluirse = true) {
  const r = incluirse ? [e] : []; const pila = [...hijos(e.id)];
  while (pila.length) { const x = pila.pop(); r.push(x); pila.push(...hijos(x.id)); }
  return r;
}
export const etiqueta = e => e ? (e.codigo ? e.codigo + ' · ' : '') + (e.nombre || 'Sin nombre') : '';

// ---------------------------------------------------------------- proyecto
export function nuevo(nombre) {
  S.P = proyectoVacio(nombre); S.archivos = new Map(); S.sel = null; S.sucio = false;
  pilaDeshacer.length = pilaRehacer.length = 0;
  indexar(); E.emit('proyecto'); E.emit('historial'); E.emit('seleccion', null);
}
export function cargar(P, archivos) {
  if (!P || P.formato !== 'planos-modelos-3d') throw new Error('El archivo no es un proyecto de «Planos y modelos 3D».');
  for (const k of ['planos', 'vistas', 'modelos', 'elementos']) if (!Array.isArray(P[k])) P[k] = [];
  for (const e of P.elementos) { if (!Array.isArray(e.ubicaciones)) e.ubicaciones = []; if (e.visible == null) e.visible = true; }
  P.ajustes = P.ajustes || {};
  S.P = P; S.archivos = archivos || new Map(); S.sel = null; S.sucio = false;
  pilaDeshacer.length = pilaRehacer.length = 0;
  indexar(); E.emit('proyecto'); E.emit('historial'); E.emit('seleccion', null);
}
export function renombrarProyecto(nombre) { S.P.nombre = nombre || 'Proyecto sin título'; marcarSucio(); E.emit('nombre'); }
export function marcarGuardado() { S.sucio = false; E.emit('sucio'); }

export function agregarArchivo(nombre, mime, bytes, id = uid('a')) { S.archivos.set(id, { nombre, mime, bytes }); return id; }

// ---------------------------------------------------------------- planos
export function agregarPlano(datos) {
  const p = { id: uid('p'), nombre: datos.nombre, archivo: datos.archivo, tipo: datos.tipo, mime: datos.mime, paginas: datos.paginas };
  S.P.planos.push(p); indexar(); marcarSucio(); E.emit('planos'); return p;
}
export function actualizarPlano(id, cambios) { const p = plano(id); if (!p) return; guardarDeshacer(); Object.assign(p, cambios); marcarSucio(); E.emit('planos'); }
export function quitarPlano(id) {
  const vs = S.P.vistas.filter(v => v.planoId === id).map(v => v.id);
  S.P.planos = S.P.planos.filter(p => p.id !== id);
  S.P.vistas = S.P.vistas.filter(v => v.planoId !== id);
  const afectados = [];
  for (const e of S.P.elementos) {
    const n = e.ubicaciones.length; e.ubicaciones = e.ubicaciones.filter(u => u.planoId !== id);
    if (e.trazo && vs.includes(e.trazo.vistaId)) { delete e.trazo; afectados.push(e.id); }
    else if (n !== e.ubicaciones.length) afectados.push(e.id);
  }
  // piezas que solo existían por su trazo en ese plano
  S.P.elementos = S.P.elementos.filter(e => !(afectados.includes(e.id) && e.tipo === 'pieza' && !e.trazo && !(e.instancias || []).length && !hijos(e.id).length));
  pilaDeshacer.length = pilaRehacer.length = 0; E.emit('historial');
  indexar(); if (S.sel && !elemento(S.sel.id)) S.sel = null;
  marcarSucio(); E.emit('planos'); E.emit('vistas'); E.emit('elementos'); E.emit('trazos'); E.emit('seleccion', S.sel);
}

// ---------------------------------------------------------------- vistas
export function crearVista(datos) {
  guardarDeshacer();
  const v = Object.assign({ id: uid('v'), nombre: 'Vista', tipo: 'planta', rect: null, origen: null, mmPorUnidad: 25.4 / 72, escalaFuente: null, desfase: [0, 0, 0] }, datos);
  S.P.vistas.push(v); indexar(); marcarSucio(); E.emit('vistas', v.id); return v;
}
export function actualizarVista(id, cambios, deshacer = true) {
  const v = vista(id); if (!v) return;
  if (deshacer) guardarDeshacer();
  Object.assign(v, cambios); marcarSucio(); E.emit('vistas', id);
  // las piezas trazadas en la vista se reconstruyen
  E.emit('trazos', S.P.elementos.filter(e => e.trazo && e.trazo.vistaId === id).map(e => e.id));
}
export function quitarVista(id) {
  guardarDeshacer();
  const dep = S.P.elementos.filter(e => e.trazo && e.trazo.vistaId === id);
  S.P.vistas = S.P.vistas.filter(v => v.id !== id);
  S.P.elementos = S.P.elementos.filter(e => !dep.includes(e) || hijos(e.id).length);
  for (const e of dep) delete e.trazo;
  indexar(); if (S.sel && !elemento(S.sel.id)) S.sel = null;
  marcarSucio(); E.emit('vistas', id); E.emit('elementos'); E.emit('trazos'); E.emit('seleccion', S.sel);
}
export function vistasDePagina(planoId, pagina) { return S.P.vistas.filter(v => v.planoId === planoId && v.pagina === pagina); }
// vista que contiene un punto (la de menor área si se solapan)
export function vistaEn(planoId, pagina, x, y) {
  let mejor = null, am = Infinity;
  for (const v of vistasDePagina(planoId, pagina)) {
    const r = v.rect; if (!r) continue;
    if (x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]) { const a = (r[2] - r[0]) * (r[3] - r[1]); if (a < am) { am = a; mejor = v; } }
  }
  return mejor;
}

// ---------------------------------------------------------------- modelos
export function agregarModelo(datos) {
  const m = Object.assign({ id: uid('m'), nombre: 'Modelo', archivo: null, formato: '', unidad: 'mm', escala: 1, posicion: [0, 0, 0], rotacion: [0, 0, 0], visible: true }, datos);
  S.P.modelos.push(m); indexar(); marcarSucio(); E.emit('modelos'); return m;
}
export function actualizarModelo(id, cambios) { const m = modelo(id); if (!m) return; guardarDeshacer(); Object.assign(m, cambios); marcarSucio(); E.emit('modelo', id); }
export function quitarModelo(id) {
  S.P.modelos = S.P.modelos.filter(m => m.id !== id);
  for (const e of S.P.elementos) if (e.instancias) e.instancias = e.instancias.filter(i => i.modeloId !== id);
  // se quitan las piezas que se quedan sin geometría ni ubicaciones, y los conjuntos vacíos que creó la importación
  let cambio = true;
  while (cambio) {
    cambio = false; indexar();
    const quitar = S.P.elementos.filter(e => e.modeloOrigen === id && !hijos(e.id).length && !e.trazo && !(e.instancias || []).length);
    if (quitar.length) { S.P.elementos = S.P.elementos.filter(e => !quitar.includes(e)); cambio = true; }
  }
  pilaDeshacer.length = pilaRehacer.length = 0; E.emit('historial');
  indexar(); if (S.sel && !elemento(S.sel.id)) S.sel = null;
  marcarSucio(); E.emit('modelos'); E.emit('elementos'); E.emit('seleccion', S.sel);
}

// ---------------------------------------------------------------- elementos
export function crearElemento(datos, { deshacer = true, avisar = true } = {}) {
  if (deshacer) guardarDeshacer();
  const n = S.P.elementos.length;
  const e = Object.assign({ id: uid('e'), padreId: null, tipo: 'pieza', codigo: '', nombre: 'Pieza ' + (n + 1), descripcion: '', color: PALETA[n % PALETA.length], visible: true, ubicaciones: [] }, datos);
  S.P.elementos.push(e); indexar(); marcarSucio();
  if (avisar) { E.emit('elementos'); if (e.trazo) E.emit('trazos', [e.id]); }
  return e;
}
export function crearElementos(lista) {
  // alta masiva (importación de modelos): un solo aviso
  for (const d of lista) S.P.elementos.push(Object.assign({ id: uid('e'), padreId: null, tipo: 'pieza', codigo: '', nombre: 'Pieza', descripcion: '', color: null, visible: true, ubicaciones: [] }, d));
  indexar(); marcarSucio(); E.emit('elementos');
}
export function actualizarElemento(id, cambios, { deshacer = true } = {}) {
  const e = elemento(id); if (!e) return;
  if (deshacer) guardarDeshacer();
  const trazoAntes = JSON.stringify(e.trazo || null);
  for (const [k, v] of Object.entries(cambios)) { if (v === undefined) delete e[k]; else e[k] = v; }
  if (cambios.padreId !== undefined) indexar();
  marcarSucio(); E.emit('elemento', id);
  if (JSON.stringify(e.trazo || null) !== trazoAntes) E.emit('trazos', [id]);
  if ('padreId' in cambios || 'codigo' in cambios || 'nombre' in cambios || 'tipo' in cambios) E.emit('elementos');
}
export function actualizarTrazo(id, cambios, opciones) { const e = elemento(id); if (!e || !e.trazo) return; actualizarElemento(id, { trazo: Object.assign(copia(e.trazo), cambios) }, opciones); }
export function quitarElemento(id) {
  const e = elemento(id); if (!e) return;
  guardarDeshacer();
  const todos = new Set(descendientes(e).map(x => x.id));
  S.P.elementos = S.P.elementos.filter(x => !todos.has(x.id));
  indexar(); if (S.sel && todos.has(S.sel.id)) S.sel = null;
  marcarSucio(); E.emit('elementos'); E.emit('trazos', [...todos]); E.emit('seleccion', S.sel);
}
export function duplicarElemento(id) {
  const e = elemento(id); if (!e || !e.trazo) return null;
  const d = copia(e); d.id = uid('e'); d.nombre = e.nombre + ' (copia)'; d.ubicaciones = [];
  d.trazo.desplazamiento = (d.trazo.desplazamiento || 0) + (d.trazo.profundidad || 10);
  return crearElemento(d);
}
export function agregarUbicacion(id, ub, opciones = {}) {
  const e = elemento(id); if (!e) return null;
  if (opciones.deshacer !== false) guardarDeshacer();
  const u = Object.assign({ id: uid('u') }, ub); e.ubicaciones.push(u);
  marcarSucio(); E.emit('ubicaciones', id); return u;
}
export function quitarUbicacion(id, ubId) {
  const e = elemento(id); if (!e) return;
  guardarDeshacer(); e.ubicaciones = e.ubicaciones.filter(u => u.id !== ubId);
  marcarSucio(); E.emit('ubicaciones', id);
}
export function visibilidad(ids, visible) {
  for (const id of ids) { const e = elemento(id); if (e) e.visible = visible; }
  marcarSucio(); E.emit('visibilidad', ids);
}

// ---------------------------------------------------------------- ubicaciones de un elemento
// Lista de sitios en el plano: el contorno trazado (si lo hay) y las ubicaciones añadidas, ordenados por utilidad.
// Si el elemento no tiene ninguno se usan los del conjunto que lo contiene (como en el simulador del pasamanos).
export function sitiosPropios(e) {
  const r = [];
  if (e.trazo) {
    const v = vista(e.trazo.vistaId);
    if (v) r.push({ id: 'contorno', tipo: 'contorno', planoId: v.planoId, pagina: v.pagina, texto: v.nombre, trazo: e.trazo });
  }
  for (const u of e.ubicaciones) r.push(u);
  return r.sort((a, b) => (PESO_UB[a.tipo] ?? 5) + (a.tipo === 'llamada' && !a.destino ? 1.5 : 0) - ((PESO_UB[b.tipo] ?? 5) + (b.tipo === 'llamada' && !b.destino ? 1.5 : 0)));
}
export function sitiosDe(e) {
  if (!e) return { sitios: [], propio: false };
  const propios = sitiosPropios(e);
  if (propios.length) return { sitios: propios, propio: true, de: e };
  for (const a of ancestros(e)) { const s = sitiosPropios(a); if (s.length) return { sitios: s, propio: false, de: a }; }
  return { sitios: [], propio: false };
}

// ---------------------------------------------------------------- selección
export function seleccionar(id, opciones = {}) {
  const e = id ? elemento(id) : null;
  S.sel = e ? { id: e.id, instancia: opciones.instancia || null, origen: opciones.origen || 'app', sitio: opciones.sitio ?? 0 } : null;
  E.emit('seleccion', S.sel);
}
export const seleccionado = () => S.sel ? elemento(S.sel.id) : null;
