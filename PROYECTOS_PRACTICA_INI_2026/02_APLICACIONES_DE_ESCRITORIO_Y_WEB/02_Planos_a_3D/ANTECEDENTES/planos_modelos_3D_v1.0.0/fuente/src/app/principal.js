/* Planos y modelos 3D · módulo principal: arranque, eventos y acciones.
   Conecta el estado del proyecto (estado.js) con la vista 3D (visor3d.js), el plano (plano.js) y la interfaz (ui.js).
   Regla de la pantalla: la vista 3D nunca se oculta; el plano ocupa el panel derecho y, al elegir una pieza, se centra en
   su ubicación. */
import * as ST from './estado.js';
import { S, E } from './estado.js';
import * as V3D from './visor3d.js';
import * as PLN from './plano.js';
import * as UI from './ui.js';
import * as PRY from './proyecto.js';
import * as IMP from './importar.js';
import { aviso, dialogo, confirmar, elegirArchivos, leerArchivo, descargar, extension, sinExtension, nombreArchivoSeguro, debounce, num, mm, leerNum, b64ABytes, h, cajaDe, esperar } from './util.js';
import { medidasTrazo } from './geometria.js';

const VERSION = '1.0.0';
let cargaActual = Promise.resolve();
let manejadorArchivo = null;          // archivo .p3d abierto con el selector del sistema (para «Guardar» en el mismo)

// ---------------------------------------------------------------- arranque
async function iniciar() {
  const { cont3d, contPlano } = UI.construir(acciones);
  V3D.iniciar(cont3d);
  V3D.configurar({ visible: visibleEfectivo, profundidad: id => { const e = ST.elemento(id); return e ? ST.ancestros(e).length : 0; } });
  PLN.crearPanel(contPlano);
  conectar();
  ST.nuevo();
  await cargaActual;
  const inc = document.getElementById('p3d-proyecto');
  if (inc) {
    try { await abrirBytes(b64ABytes(inc.textContent), { preguntar: false }); } catch (e) { aviso('No se pudo abrir el proyecto incluido: ' + e.message, 8000, 'error'); }
    if (inc.dataset.modo === 'visor') acciones.modoVisor(true);
  } else {
    UI.bienvenida(true, { autoguardado: await PRY.infoAutoguardado() });
  }
  const carga = document.getElementById('p3d-carga'); if (carga) carga.remove();
  window.P3D = { version: VERSION, S, ST, V3D, PLN, UI, PRY, IMP, acciones, abrirBytes, importarArchivos, agregarPlanoArchivo, generarGLB, esperarCarga: () => cargaActual, listo: true };
  window.addEventListener('beforeunload', e => { if (S.sucio && !window.__p3dSinAviso) { e.preventDefault(); e.returnValue = ''; } });
}

function visibleEfectivo(id) {
  for (let e = ST.elemento(id); e; e = ST.elemento(e.padreId)) if (e.visible === false) return false;
  return true;
}

// ---------------------------------------------------------------- eventos
function conectar() {
  E.on('proyecto', () => { cargaActual = reconstruirTodo(); });
  E.on('elementos', () => { V3D.reindexar(S.P.elementos); reaplicarSeleccion(); UI.refrescarArbol(); UI.refrescarPlanos(); UI.refrescarModelos(); actualizarStats(); PLN.redibujar(); });
  E.on('trazos', ids => {
    for (const id of ids || []) {
      const e = ST.elemento(id);
      if (e && e.trazo) V3D.construirTrazo(e, ST.vista(e.trazo.vistaId)); else V3D.quitarTrazo(id);
    }
    V3D.reindexar(S.P.elementos); reaplicarSeleccion();
    UI.refrescarFicha(); PLN.refrescarSeleccion(); actualizarStats();
    if (V3D.internos().gPlanos.visible) planos3dDiferido();
  });
  E.on('elemento', id => {
    const e = ST.elemento(id); if (!e) return;
    if (e.trazo) V3D.colorTrazo(id, e.color);
    UI.refrescarArbol();
    if (S.sel && S.sel.id === id) { UI.refrescarFicha(); UI.etiqueta3d(e); PLN.refrescarSeleccion(); }
  });
  E.on('ubicaciones', id => { UI.refrescarArbol(); if (S.sel && (S.sel.id === id || ST.ancestros(ST.seleccionado()).some(a => a.id === id))) { UI.refrescarFicha(true); PLN.refrescarSeleccion(); } else PLN.redibujar(); });
  E.on('vistas', () => { UI.refrescarPlanos(); PLN.redibujar(); if (V3D.internos().gPlanos.visible) planos3dDiferido(); });
  E.on('planos', () => { UI.refrescarPlanos(); PLN.rellenarPlanos(); });
  E.on('modelos', () => UI.refrescarModelos());
  E.on('modelo', id => { const m = ST.modelo(id); if (m) V3D.transformarModelo(m); UI.refrescarModelos(); V3D.actualizarRejilla(); });
  E.on('visibilidad', () => { V3D.aplicarVisibilidad(); UI.refrescarArbol(); UI.refrescarFicha(true); });
  E.on('seleccion', aplicarSeleccion);
  E.on('restaurado', () => {
    for (const id of [...V3D.internos().trazos.keys()]) V3D.quitarTrazo(id);
    for (const e of S.P.elementos) if (e.trazo) V3D.construirTrazo(e, ST.vista(e.trazo.vistaId));
    for (const m of S.P.modelos) V3D.transformarModelo(m);
    V3D.reindexar(S.P.elementos);
    UI.refrescarArbol(); UI.refrescarPlanos(); UI.refrescarModelos(); UI.refrescarFicha(true); PLN.rellenarPlanos(); PLN.refrescarSeleccion(); actualizarStats();
  });
  E.on('historial', () => UI.refrescarHistorial());
  E.on('nombre', () => UI.refrescarNombre());
  E.on('sucio', () => { autoguardar(); UI.refrescarNombre(); });

  V3D.V3.on('clic', r => { if (r) ST.seleccionar(r.elementoId, { origen: '3d', instancia: r.instancia }); else if (S.sel) ST.seleccionar(null); });
  V3D.V3.on('dobleclic', r => acciones.enfocarElemento(r.elementoId));

  PLN.PL.on('trazo', crearDesdeTrazo);
  PLN.PL.on('zona', agregarZona);
  PLN.PL.on('vistaNueva', d => dialogoVista(null, d));
  PLN.PL.on('origen', d => {
    const v = ST.vistaEn(d.planoId, d.pagina, d.punto[0], d.punto[1]);
    if (!v) return aviso('No hay ninguna vista en ese punto. Define primero la vista con la herramienta Vista (Q).', 4500, 'error');
    ST.actualizarVista(v.id, { origen: d.punto });
    aviso(`Origen de «${v.nombre}» colocado.`, 2500);
  });
  PLN.PL.on('escala', calibrar);
  PLN.PL.on('medida', medir);
  PLN.PL.on('elegir', d => ST.seleccionar(d.elementoId, { origen: 'plano', sitio: d.sitio }));
  PLN.PL.on('trazoEditando', d => { const e = ST.elemento(d.elementoId); if (e) { V3D.construirTrazo(Object.assign({}, e, { trazo: d.trazo }), ST.vista(d.trazo.vistaId)); V3D.reindexar(S.P.elementos); reaplicarSeleccion(); } });
  PLN.PL.on('trazoEditado', d => ST.actualizarElemento(d.elementoId, { trazo: d.trazo }));

  document.addEventListener('keydown', teclado);
}

const autoguardar = debounce(async () => {
  if (!S.P || (!S.P.planos.length && !S.P.modelos.length && !S.P.elementos.length)) return;
  if (await PRY.autoguardar()) UI.stats(textoStats() + ' · autoguardado ' + new Date().toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' }));
}, 2500);
const planos3dDiferido = debounce(() => { if (V3D.internos().gPlanos.visible) V3D.construirPlanos3D(S.P.vistas, PLN.rasterizarVista); }, 600);
function textoStats() { const s = V3D.estadisticas(); return `${num(S.P.elementos.length, 0)} piezas · ${num(s.triangulos, 0)} triángulos`; }
function actualizarStats() { UI.stats(textoStats()); }

// ---------------------------------------------------------------- reconstrucción completa (abrir o crear proyecto)
async function reconstruirTodo() {
  PLN.cerrarTodos(); V3D.limpiarTodo();
  UI.refrescarNombre(); UI.refrescarHistorial();
  const P = S.P;
  const vacio = !P.planos.length && !P.modelos.length && !P.elementos.length;
  for (const p of P.planos) {
    const a = S.archivos.get(p.archivo);
    if (!a) { aviso(`Falta el archivo del plano «${p.nombre}».`, 6000, 'error'); continue; }
    UI.estado('Abriendo el plano ' + p.nombre + '…');
    try { const pags = await PLN.abrirDocumento(p.id, a); pags.forEach((x, i) => { if (p.paginas[i]) { p.paginas[i].ancho = x.ancho; p.paginas[i].alto = x.alto; } else p.paginas[i] = x; }); PLN.precargar(p.id); }
    catch (e) { console.error(e); aviso(`No se pudo abrir el plano «${p.nombre}»: ${e.message}`, 7000, 'error'); }
  }
  PLN.rellenarPlanos();
  const primero = P.planos.find(p => PLN.hayDocumento(p.id));
  if (primero) await PLN.mostrarPagina(primero.id, P.ajustes.paginaInicial || 1);
  for (const m of P.modelos) {
    const a = S.archivos.get(m.archivo);
    if (!a) { aviso(`Falta el archivo del modelo «${m.nombre}».`, 6000, 'error'); continue; }
    UI.estado('Cargando el modelo ' + m.nombre + '…');
    try { const { objeto, refs } = await IMP.cargarGLB(a.bytes); V3D.agregarModelo(m, objeto, refs); }
    catch (e) { console.error(e); aviso(`No se pudo cargar el modelo «${m.nombre}»: ${e.message}`, 7000, 'error'); }
  }
  for (const e of P.elementos) if (e.trazo) V3D.construirTrazo(e, ST.vista(e.trazo.vistaId));
  V3D.reindexar(P.elementos);
  V3D.actualizarRejilla();
  if (P.camara) V3D.ponerCamara(P.camara); else V3D.vistaPredefinida('iso');
  UI.expandirRaices();
  UI.refrescarArbol(); UI.refrescarPlanos(); UI.refrescarModelos(); UI.refrescarFicha(true); UI.refrescarCuentas();
  UI.bienvenida(false);
  if (vacio) UI.bienvenida(true, { autoguardado: await PRY.infoAutoguardado() });
  UI.estado(''); actualizarStats();
}

// ---------------------------------------------------------------- selección
function mallasSeleccion(sel) {
  const e = ST.elemento(sel.id); if (!e) return { fuertes: [], suaves: [] };
  const fuertes = [], suaves = [];
  const mapa = V3D.internos().elementoAMallas;
  if (sel.instancia) {
    // una instancia puede tener varias mallas (p. ej. una chumacera de cinco partes): se agrupan por «inst»
    const mismo = i => i && i.modeloId === sel.instancia.modeloId && (sel.instancia.inst != null ? i.inst === sel.instancia.inst : i.nodo === sel.instancia.nodo);
    for (const { malla, instancia } of mapa.get(e.id) || []) (mismo(instancia) ? fuertes : suaves).push(malla);
  } else for (const d of ST.descendientes(e)) for (const { malla } of mapa.get(d.id) || []) fuertes.push(malla);
  return { fuertes, suaves };
}
function reaplicarSeleccion() { if (S.sel && ST.elemento(S.sel.id)) { const { fuertes, suaves } = mallasSeleccion(S.sel); V3D.resaltar(fuertes, suaves); } else V3D.resaltar([]); }
function aplicarSeleccion(sel) {
  const e = sel && ST.elemento(sel.id);
  if (!e) { V3D.resaltar([]); PLN.mostrarElemento(null); UI.marcarSeleccionArbol(); UI.refrescarFicha(true); UI.etiqueta3d(null); return; }
  const { fuertes, suaves } = mallasSeleccion(sel);
  V3D.resaltar(fuertes, suaves);
  UI.revelarEnArbol(e.id); UI.refrescarFicha(true); UI.etiqueta3d(e);
  PLN.mostrarElemento(e.id, { idx: sel.sitio || 0, navegar: sel.origen !== 'plano' && sel.origen !== 'trazo' });
  if (V3D.estaAislado()) V3D.aislar(fuertes.concat(suaves));
  // elegida desde el árbol o el plano: si no se ve en la vista 3D, la cámara va a ella
  if ((sel.origen === 'arbol' || sel.origen === 'plano') && fuertes.length && !V3D.enPantalla(fuertes)) acciones.enfocarElemento(e.id);
}

// ---------------------------------------------------------------- planos
async function agregarPlanoArchivo(nombre, bytes) {
  const mime = PLN.mimeDe(nombre), tipo = PLN.tipoDeArchivo(nombre, mime);
  if (!tipo) throw new Error('Formato de plano no admitido: ' + nombre);
  const archivo = ST.agregarArchivo(nombre, mime, bytes);
  const p = ST.agregarPlano({ nombre: sinExtension(nombre), archivo, tipo, mime, paginas: [] });
  try {
    UI.estado('Abriendo ' + nombre + '…');
    p.paginas = await PLN.abrirDocumento(p.id, { nombre, mime, bytes });
    if (tipo === 'pdf') { await detectarRotulos(p); PLN.precargar(p.id); }
  } catch (e) { ST.quitarPlano(p.id); PLN.cerrarDocumento(p.id); throw e; }
  finally { UI.estado(''); }
  PLN.rellenarPlanos(); await PLN.mostrarPagina(p.id, 1);
  UI.bienvenida(false); UI.refrescarPlanos(); UI.refrescarCuentas();
  return p;
}
// rótulo de cada hoja (p. ej. «M-0003» al final de «5184-0002-M-0003» en el cajetín)
async function detectarRotulos(p) {
  const cands = [];
  for (let n = 1; n <= p.paginas.length; n++) {
    const { ancho: W, alto: H } = p.paginas[n - 1];
    const items = await PLN.textosPagina(p.id, n);
    cands.push(items.filter(o => o.y0 > H * 0.8 && o.x0 > W * 0.45).map(o => (o.str.match(/([A-Z]{1,3}-\d{2,5})\s*$/) || [])[1]).filter(Boolean));
  }
  const frec = new Map(); cands.flat().forEach(c => frec.set(c, (frec.get(c) || 0) + 1));
  const elegidos = cands.map(l => p.paginas.length === 1 ? l[0] : l.find(c => frec.get(c) === cands.filter(x => x.includes(c)).length && cands.filter(x => x.includes(c)).length === 1));
  if (elegidos.filter(Boolean).length >= Math.ceil(p.paginas.length / 2)) elegidos.forEach((c, i) => { if (c) p.paginas[i].hoja = c; });
}
function vistaHojaCompleta(planoId, pagina) {
  const ex = S.P.vistas.find(v => v.planoId === planoId && v.pagina === pagina && v.hojaCompleta);
  if (ex) return ex;
  const p = ST.plano(planoId), pg = p.paginas[pagina - 1];
  const otra = S.P.vistas.find(v => v.planoId === planoId && !v.sinEscala);
  const v = ST.crearVista({ planoId, pagina, nombre: 'Hoja completa', tipo: 'planta', rect: [0, 0, pg.ancho, pg.alto], origen: [0, pg.alto], mmPorUnidad: otra ? otra.mmPorUnidad : (p.tipo === 'pdf' ? 25.4 / 72 : 25.4 / 150), sinEscala: !otra, escalaTexto: otra ? otra.escalaTexto : null, hojaCompleta: true });
  aviso(otra ? 'Se creó la vista «Hoja completa» (planta) con la escala de las otras vistas.' : 'Se creó la vista «Hoja completa» (planta) sin escala. Define la escala con la herramienta Escala (K) o recuadra la vista (Q).', 6500);
  return v;
}

// pieza nueva a partir de un trazo del plano
function crearDesdeTrazo(d) {
  const { planoId, pagina, forma } = d;
  const centro = forma.forma === 'circulo' ? forma.centro : (([a, b, c, dd]) => [(a + c) / 2, (b + dd) / 2])(cajaDe(forma.puntos));
  const sel = ST.seleccionado();
  if (d.hueco) {
    if (!sel || !sel.trazo) return aviso('Selecciona primero la pieza trazada en la que va el hueco.', 4000, 'error');
    const v = ST.vista(sel.trazo.vistaId);
    if (!v || v.planoId !== planoId || v.pagina !== pagina) return aviso('El hueco debe dibujarse en la misma vista que la pieza.', 4000, 'error');
    const hu = forma.forma === 'circulo' ? { forma: 'circulo', centro: forma.centro, radio: forma.radio } : { forma: 'poligono', puntos: forma.puntos };
    ST.actualizarTrazo(sel.id, { huecos: [...(sel.trazo.huecos || []), hu] });
    return aviso('Hueco añadido. Dibuja otro o pulsa «Terminar huecos».', 2500);
  }
  if (document.body.classList.contains('modo-visor')) return;
  const v = ST.vistaEn(planoId, pagina, centro[0], centro[1]) || vistaHojaCompleta(planoId, pagina);
  const trazo = { vistaId: v.id, forma: forma.forma, operacion: 'extruir', desplazamiento: 0, eje: 'vertical', huecos: forma.huecos || [] };
  if (forma.forma === 'circulo') { trazo.centro = forma.centro; trazo.radio = forma.radio; } else trazo.puntos = forma.puntos;
  const previa = [...S.P.elementos].reverse().find(e => e.trazo && e.trazo.vistaId === v.id && e.trazo.operacion !== 'revolucion');
  const med = medidasTrazo(v, trazo);
  trazo.profundidad = previa ? previa.trazo.profundidad : Math.max(1, Math.round(Math.min(med.ancho, med.alto) * 0.25) || 10);
  const padreId = sel ? (sel.tipo === 'conjunto' ? sel.id : sel.padreId) : null;
  const n = S.P.elementos.filter(e => e.trazo).length + 1;
  const e = ST.crearElemento({ padreId, nombre: 'Pieza ' + n, trazo });
  ST.seleccionar(e.id, { origen: 'trazo' });
  UI.cambiarPestaña('piezas');
  if (n === 1) V3D.vistaPredefinida('iso');
  aviso(`Pieza creada en «${v.nombre}» (${forma.forma === 'circulo' ? 'Ø ' + mm(med.diametro) : mm(med.ancho) + ' × ' + mm(med.alto)}). Completa código, nombre y profundidad en la ficha.`, 4000);
}

async function agregarZona(d) {
  const e = ST.seleccionado();
  if (!e) return aviso('Selecciona primero la pieza (en el 3D, el árbol o el plano) y después marca su ubicación.', 4500, 'error');
  const u = { planoId: d.planoId, pagina: d.pagina, tipo: d.tipo, rect: d.rect, texto: '' };
  if (PLN.esPdf(d.planoId)) {
    const items = await PLN.textosPagina(d.planoId, d.pagina);
    const [a, b, c, dd] = d.rect;
    u.texto = items.filter(o => (o.x0 + o.x1) / 2 >= a && (o.x0 + o.x1) / 2 <= c && (o.y0 + o.y1) / 2 >= b && (o.y0 + o.y1) / 2 <= dd).sort((p, q) => p.y1 - q.y1 || p.x0 - q.x0).map(o => o.str).join(' ').slice(0, 160);
  }
  if (d.tipo === 'llamada') { const [a, b, c, dd] = d.rect; u.globo = [(a + c) / 2, (b + dd) / 2, Math.min(c - a, dd - b) / 2]; }
  ST.agregarUbicacion(e.id, u);
  aviso(`Ubicación añadida a ${ST.etiqueta(e)}${u.texto ? ' («' + u.texto.slice(0, 30) + '»)' : ''}.`, 3000);
}

async function dialogoVista(v, datos) {
  const nueva = !v;
  const planoId = nueva ? datos.planoId : v.planoId, pagina = nueva ? datos.pagina : v.pagina, rect = nueva ? datos.rect : v.rect;
  const p = ST.plano(planoId), pdf = p.tipo === 'pdf';
  let detectada = null;
  if (nueva && pdf) detectada = await PRY.detectarEscala(planoId, pagina, rect, PLN.textosPagina);
  const factorPapel = pdf ? 25.4 / 72 : 25.4 / ((v && v.ppp) || 300);
  const nActual = v && !v.sinEscala && v.escalaFuente !== 'calibrada' ? +(v.mmPorUnidad / factorPapel).toFixed(4) : '';
  const usadas = new Set(S.P.vistas.filter(x => x.planoId === planoId && x.pagina === pagina).map(x => x.tipo));
  const tipoSugerido = nueva ? (['planta', 'frontal', 'derecha', 'izquierda', 'posterior', 'inferior'].find(t => !usadas.has(t)) || 'planta') : v.tipo;
  const campos = [
    { id: 'nombre', etiqueta: 'Nombre', valor: nueva ? ST.NOMBRE_TIPO_VISTA[tipoSugerido].split(' (')[0] : v.nombre },
    { id: 'tipo', etiqueta: 'Tipo de vista (dónde está el observador)', tipo: 'select', valor: tipoSugerido, opciones: ST.TIPOS_VISTA },
    { id: 'n', etiqueta: 'Escala 1 : N  (deja vacío si aún no la sabes)', tipo: 'numero', valor: nueva ? (detectada ? +detectada.n.toFixed(4) : '') : nActual, ayuda: detectada ? `Detectada en el plano: «${detectada.texto}».` : v && v.escalaFuente === 'calibrada' ? `Calibrada con dos puntos (${num(v.mmPorUnidad, 4)} mm por unidad). Escribe N solo si quieres cambiarla.` : pdf ? 'En un PDF, 1:N significa que 1 mm de papel son N mm reales.' : 'Para imágenes también se usa la resolución (ppp). Si no la sabes, calibra con la herramienta Escala (K).' },
  ];
  if (!pdf) campos.push({ id: 'ppp', etiqueta: 'Resolución de la imagen (ppp)', tipo: 'numero', valor: (v && v.ppp) || 300 });
  const d0 = (v && v.desfase) || [0, 0, 0];
  campos.push({ id: 'desfase', etiqueta: 'Posición del origen de la vista en 3D: X; Y; Z (mm)', valor: d0.map(x => num(x, 2)).join('; '), ayuda: 'Normalmente 0; 0; 0 si todas las vistas usan el mismo punto de origen. El origen se marca en el plano con la herramienta Origen (O); por defecto es la esquina inferior izquierda del recuadro.' });
  const r = await dialogo({ titulo: nueva ? 'Nueva vista del plano' : 'Editar vista', campos, aceptar: nueva ? 'Crear vista' : 'Guardar' });
  if (!r) return null;
  const cambios = { nombre: r.nombre.trim() || 'Vista', tipo: r.tipo };
  if (!pdf) cambios.ppp = isFinite(r.ppp) && r.ppp > 0 ? r.ppp : 300;
  const fp = pdf ? 25.4 / 72 : 25.4 / (cambios.ppp || 300);
  if (isFinite(r.n) && r.n > 0) Object.assign(cambios, { mmPorUnidad: r.n * fp, sinEscala: false, escalaFuente: detectada && Math.abs(r.n - detectada.n) < 1e-6 ? 'plano' : 'manual', escalaTexto: detectada && Math.abs(r.n - detectada.n) < 1e-6 ? detectada.texto : '1:' + num(r.n, 3) });
  else if (nueva) Object.assign(cambios, { mmPorUnidad: fp, sinEscala: true, escalaTexto: null });
  const ds = String(r.desfase || '').split(/[;\s]+/).filter(Boolean).map(x => leerNum(x, 0));
  cambios.desfase = [ds[0] || 0, ds[1] || 0, ds[2] || 0];
  if (nueva) {
    const nv = ST.crearVista(Object.assign({ planoId, pagina, rect, origen: null }, cambios));
    aviso(`Vista «${nv.nombre}» creada${nv.sinEscala ? ' sin escala' : ' a escala ' + nv.escalaTexto}. Marca su origen (O) y empieza a trazar piezas dentro de ella.`, 5000);
    PLN.usarHerramienta('origen');
    return nv;
  }
  ST.actualizarVista(v.id, cambios);
  return v;
}

async function calibrar(d) {
  const mid = [(d.p0[0] + d.p1[0]) / 2, (d.p0[1] + d.p1[1]) / 2];
  let v = ST.vistaEn(d.planoId, d.pagina, d.p0[0], d.p0[1]) || ST.vistaEn(d.planoId, d.pagina, mid[0], mid[1]);
  const dist = Math.hypot(d.p1[0] - d.p0[0], d.p1[1] - d.p0[1]);
  if (dist <= 0) return;
  PLN.dibujarMedida(d.p0, d.p1, 'cota de referencia');
  const r = await dialogo({ titulo: 'Calibrar la escala', texto: v ? `Vista «${v.nombre}».` : 'No hay una vista en ese punto: se creará la vista «Hoja completa».', campos: [
    { id: 'mm', etiqueta: 'Distancia real entre los dos puntos (mm)', tipo: 'numero', valor: '', placeholder: 'p. ej. 400' },
    { id: 'todas', etiqueta: 'Aplicar también a las demás vistas sin escala de esta hoja', tipo: 'check', valor: true }], aceptar: 'Calibrar' });
  PLN.cancelar();
  if (!r || !(r.mm > 0)) return;
  if (!v) v = vistaHojaCompleta(d.planoId, d.pagina);
  const k = r.mm / dist;
  const cambios = { mmPorUnidad: k, sinEscala: false, escalaFuente: 'calibrada', escalaTexto: 'calibrada' };
  ST.actualizarVista(v.id, cambios);
  if (r.todas) for (const o of ST.vistasDePagina(d.planoId, d.pagina)) if (o.id !== v.id && o.sinEscala) ST.actualizarVista(o.id, cambios, false);
  aviso(`Escala calibrada: ${num(k, 4)} mm por unidad del plano.`, 3500);
}

function medir(d) {
  const v = ST.vistaEn(d.planoId, d.pagina, d.p0[0], d.p0[1]);
  const dist = Math.hypot(d.p1[0] - d.p0[0], d.p1[1] - d.p0[1]);
  if (!v) { PLN.dibujarMedida(d.p0, d.p1, num(dist, 1) + ' u (sin vista)'); return aviso('Distancia: ' + num(dist, 1) + ' unidades de la hoja. Define una vista con escala para medir en mm.', 4000); }
  const valor = dist * v.mmPorUnidad;
  PLN.dibujarMedida(d.p0, d.p1, mm(valor) + (v.sinEscala ? ' (sin escala)' : ''));
  const e = ST.seleccionado();
  const r = Math.round(valor * 100) / 100;
  const cuerpo = h('div', { class: 'p3d-aviso-medida' }, h('span', { text: `Distancia: ${mm(valor)}${v.sinEscala ? ' (vista sin escala)' : ''}` }));
  if (e && e.trazo) {
    cuerpo.append(
      h('button', { type: 'button', class: 'p3d-btn chico', text: 'Usar como profundidad', onclick: () => { ST.actualizarTrazo(e.id, { profundidad: r }); av.cerrar(); } }),
      h('button', { type: 'button', class: 'p3d-btn chico', text: 'Usar como «Desde»', onclick: () => { ST.actualizarTrazo(e.id, { desplazamiento: r }); av.cerrar(); } }));
  }
  const av = aviso(cuerpo, 9000);
}

// ---------------------------------------------------------------- modelos 3D
async function importarArchivos(archivos) {
  // archivos: [{nombre, bytes}] — uno o varios modelos con sus recursos (mtl, bin, texturas)
  const principales = archivos.filter(a => IMP.FORMATOS_3D.includes(extension(a.nombre)));
  const recursos = archivos.filter(a => !IMP.FORMATOS_3D.includes(extension(a.nombre)));
  const creados = [];
  for (const pr of principales) {
    const t0 = performance.now();
    UI.estado('Leyendo ' + pr.nombre + '…');
    const av = aviso('Importando ' + pr.nombre + '…', 0);
    try {
      await esperar(20);
      const { objeto } = await IMP.leerModelo([pr, ...recursos], msg => { UI.estado(msg); });
      const ext = extension(pr.nombre);
      let glb = pr.bytes;
      if (ext !== 'glb') { UI.estado('Convirtiendo ' + pr.nombre + ' a GLB…'); await esperar(20); glb = await IMP.aGLB(objeto); }
      const archivo = ST.agregarArchivo(sinExtension(pr.nombre) + '.glb', 'model/gltf-binary', glb);
      const unidad = IMP.unidadPorDefecto(ext);
      const m = ST.agregarModelo({ nombre: pr.nombre, archivo, formato: ext, unidad, escala: IMP.UNIDADES[unidad] });
      const { objeto: obj, refs } = await IMP.cargarGLB(glb);
      V3D.agregarModelo(m, obj, refs);
      const arbol = IMP.arbolDeModelo(obj, refs);
      const raizId = 'e' + m.id.slice(1) + 'r';
      const lista = [{ id: raizId, tipo: 'conjunto', nombre: sinExtension(pr.nombre), codigo: '', modeloOrigen: m.id, color: null }];
      const ids = new Map();
      for (const it of arbol) ids.set(it.clave, ST.S.P.elementos.length + lista.length + '_' + m.id + '_' + it.clave);
      for (const it of arbol) {
        const p3d = it.datos && it.datos.p3d;
        lista.push({ id: ids.get(it.clave), padreId: it.padre ? ids.get(it.padre) : raizId, tipo: it.tipo, nombre: it.nombre, codigo: IMP.codigoDeNombre(it.nombre) || '',
          instancias: it.nodo != null ? [{ modeloId: m.id, nodo: it.nodo }] : [], datos: it.datos, modeloOrigen: m.id, color: null });
        void p3d;
      }
      ST.crearElementos(lista);
      V3D.actualizarRejilla();
      const caja = V3D.cajaModelo(m.id), tam = caja.isEmpty() ? 0 : caja.getSize(new (V3D.internos().THREE.Vector3)()).length();
      V3D.encuadrar(caja);
      creados.push(m);
      UI.bienvenida(false);
      av.cerrar();
      let msg = `«${pr.nombre}» adjuntado: ${arbol.filter(x => x.nodo != null).length} piezas (${Math.round(performance.now() - t0)} ms). Unidades supuestas: ${IMP.NOMBRE_UNIDAD[unidad]}.`;
      if (tam > 2e6 || (tam > 0 && tam < 5)) msg += ' El tamaño parece raro: revisa las unidades en la pestaña «Modelos».';
      aviso(msg, 6000);
    } catch (e) { av.cerrar(); console.error(e); aviso('No se pudo importar ' + pr.nombre + ': ' + e.message, 8000, 'error'); }
    finally { UI.estado(''); }
  }
  if (creados.length) { UI.cambiarPestaña('modelos'); actualizarStats(); }
  return creados;
}

// ---------------------------------------------------------------- abrir y guardar
async function abrirBytes(u8, { preguntar = true } = {}) {
  if (preguntar && S.sucio && !(await confirmar('Abrir proyecto', 'Hay cambios sin guardar en el proyecto actual. ¿Abrir otro igualmente?', 'Abrir'))) return false;
  const { P, archivos } = PRY.desempaquetar(u8);
  PRY.olvidarPersistidos();
  ST.cargar(P, archivos);
  await cargaActual;
  return true;
}
async function guardarComo(bytes, nombre, tipos) {
  if (window.showSaveFilePicker && !window.__p3dSinSelector) {
    try {
      const m = await window.showSaveFilePicker({ suggestedName: nombre, types: tipos });
      const w = await m.createWritable(); await w.write(bytes); await w.close();
      return m;
    } catch (e) { if (e && e.name === 'AbortError') return null; console.warn('[p3d] selector de archivos', e); }
  }
  descargar(bytes, nombre);
  return true;
}

// modelo visible en GLB (metros), sin resaltados ni explosión; código, nombre y conjunto de cada pieza en «extras»
async function generarGLB() {
  const { GLTFExporter } = await import(window.__p3dModulo('three/addons/exporters/GLTFExporter.js'));
  const I = V3D.internos(), raiz = V3D.raizExportable();
  for (const [malla, info] of I.mallaAInfo) { const e = ST.elemento(info.elementoId); if (e) malla.userData.p3d = { elemento: e.id, codigo: e.codigo || '', nombre: e.nombre || '', conjunto: e.padreId ? ST.etiqueta(ST.elemento(e.padreId)) : '' }; }
  const selPrev = S.sel; V3D.resaltar([]); const exp = +UI.dom.explosion.value; V3D.explosion(0); V3D.verAristas(false);
  raiz.scale.setScalar(0.001); raiz.updateMatrixWorld(true);
  try { return new Uint8Array(await new GLTFExporter().parseAsync(raiz, { binary: true, onlyVisible: true })); }
  finally { raiz.scale.setScalar(1); raiz.updateMatrixWorld(true); V3D.verAristas(true); V3D.explosion(exp); if (selPrev) reaplicarSeleccion(); }
}

// ---------------------------------------------------------------- teclado
function teclado(e) {
  if (document.querySelector('.p3d-dlg-fondo')) return;
  const t = e.target, enCampo = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable);
  const ctrl = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
  if (ctrl && k === 's') { e.preventDefault(); acciones.guardar(); return; }
  if (ctrl && k === 'o') { e.preventDefault(); acciones.abrir(); return; }
  if (e.key === 'F1') { e.preventDefault(); UI.mostrarAyuda(); return; }
  if (enCampo) return;
  if (ctrl && k === 'z' && !e.shiftKey) { e.preventDefault(); ST.deshacer(); return; }
  if (ctrl && (k === 'y' || (k === 'z' && e.shiftKey))) { e.preventDefault(); ST.rehacer(); return; }
  if (ctrl || e.altKey) return;
  if (e.key === 'Escape') { if (!PLN.cancelar()) { if (PLN.herramientaActual() !== 'mano') PLN.usarHerramienta('mano'); else if (S.sel) ST.seleccionar(null); } return; }
  if ((e.key === 'Delete' || e.key === 'Supr') && S.sel) { e.preventDefault(); acciones.eliminar(S.sel.id); return; }
  if (k === 'f') { acciones.encuadrar(); return; }
  if (k === 'i') { acciones.aislar(); return; }
  if (k === 'h') { if (e.shiftKey) acciones.mostrarTodo(); else if (S.sel) acciones.visible(S.sel.id, false); return; }
  if (k === 'x') { UI.dom.bRayos.click(); return; }
  if (!document.body.classList.contains('modo-visor') && PLN.TECLAS_HERRAMIENTA[k]) { e.preventDefault(); PLN.usarHerramienta(PLN.TECLAS_HERRAMIENTA[k]); }
}

// ---------------------------------------------------------------- acciones (botones de la interfaz)
const acciones = {
  async nuevo() {
    if (S.sucio && !(await confirmar('Nuevo proyecto', 'Hay cambios sin guardar. ¿Empezar un proyecto nuevo igualmente?', 'Nuevo proyecto'))) return;
    manejadorArchivo = null; PRY.olvidarPersistidos(); ST.nuevo(); await cargaActual;
  },
  async abrir() {
    let u8 = null;
    if (window.showOpenFilePicker && !window.__p3dSinSelector) {
      try { const [m] = await window.showOpenFilePicker({ types: [{ description: 'Proyecto de Planos y modelos 3D', accept: { 'application/zip': ['.p3d'] } }] }); u8 = new Uint8Array(await (await m.getFile()).arrayBuffer()); manejadorArchivo = m; }
      catch (e) { if (e && e.name === 'AbortError') return; }
    }
    if (!u8) { const [f] = await elegirArchivos('.p3d,.zip', false); if (!f) return; u8 = await leerArchivo(f); manejadorArchivo = null; }
    try { await abrirBytes(u8); } catch (e) { aviso('No se pudo abrir: ' + e.message, 7000, 'error'); }
  },
  async guardar() {
    if (!S.P) return;
    S.P.camara = V3D.estadoCamara();
    const bytes = PRY.empaquetar(), nombre = nombreArchivoSeguro(S.P.nombre) + '.p3d';
    let ok = false;
    if (manejadorArchivo && manejadorArchivo.createWritable) {
      try { const w = await manejadorArchivo.createWritable(); await w.write(bytes); await w.close(); ok = true; } catch (e) { manejadorArchivo = null; }
    }
    if (!ok) { const r = await guardarComo(bytes, nombre, [{ description: 'Proyecto de Planos y modelos 3D', accept: { 'application/zip': ['.p3d'] } }]); if (!r) return; if (r !== true) manejadorArchivo = r; }
    ST.marcarGuardado(); aviso('Proyecto guardado (' + num(bytes.length / 1048576, 1) + ' MB).', 3000);
  },
  async recuperar() {
    try { const r = await PRY.recuperarAutoguardado(); if (!r) return aviso('No hay trabajo guardado en este navegador.', 3000); ST.cargar(r.P, r.archivos); await cargaActual; S.sucio = true; aviso('Trabajo recuperado. Guárdalo como proyecto (.p3d) para conservarlo.', 5000); }
    catch (e) { aviso('No se pudo recuperar: ' + e.message, 6000, 'error'); }
  },
  async añadirPlanos(files) {
    const fs = files || await elegirArchivos('.pdf,.png,.jpg,.jpeg,.webp,.gif,.bmp,.svg,.tif,.tiff');
    for (const f of fs) { try { await agregarPlanoArchivo(f.name, await leerArchivo(f)); } catch (e) { aviso(e.message, 7000, 'error'); } }
  },
  async adjuntarModelo(files) {
    const fs = files || await elegirArchivos(IMP.ACCEPT_3D);
    if (!fs.length) return;
    await importarArchivos(await Promise.all(fs.map(async f => ({ nombre: f.name, bytes: await leerArchivo(f) }))));
  },
  async archivosSoltados(fs) {
    const p3d = fs.find(f => /\.(p3d)$/i.test(f.name));
    if (p3d) { try { await abrirBytes(await leerArchivo(p3d)); } catch (e) { aviso(e.message, 7000, 'error'); } return; }
    const planos = fs.filter(f => PLN.tipoDeArchivo(f.name, f.type) && !(IMP.FORMATOS_3D.includes(extension(f.name))));
    const tresD = fs.filter(f => IMP.FORMATOS_3D.includes(extension(f.name)));
    const recursos = fs.filter(f => /\.(mtl|bin)$/i.test(f.name) || (tresD.length && /\.(png|jpe?g)$/i.test(f.name) && tresD.some(t => /\.(obj|gltf|fbx|dae)$/i.test(t.name))));
    const soloPlanos = planos.filter(f => !recursos.includes(f));
    if (soloPlanos.length) await acciones.añadirPlanos(soloPlanos);
    if (tresD.length) await acciones.adjuntarModelo([...tresD, ...recursos]);
    const json = fs.find(f => /\.json$/i.test(f.name));
    if (json) await acciones.importarVinculos(json);
    if (!soloPlanos.length && !tresD.length && !json) aviso('Formato no reconocido.', 3000, 'error');
  },
  async quitarPlano(id) {
    const p = ST.plano(id); if (!p) return;
    const vs = S.P.vistas.filter(v => v.planoId === id).map(v => v.id), n = S.P.elementos.filter(e => e.trazo && vs.includes(e.trazo.vistaId)).length;
    if (!(await confirmar('Quitar plano', `Se quitará «${p.nombre}»${n ? `, sus vistas y las ${n} piezas trazadas en él` : ''} y sus ubicaciones. No se puede deshacer.`, 'Quitar', true))) return;
    PLN.cerrarDocumento(id); ST.quitarPlano(id); PLN.rellenarPlanos();
    const otro = S.P.planos[0]; if (otro) await PLN.mostrarPagina(otro.id, 1);
  },
  async quitarModelo(id) {
    const m = ST.modelo(id); if (!m) return;
    if (!(await confirmar('Quitar modelo', `Se quitará «${m.nombre}» y sus piezas. No se puede deshacer.`, 'Quitar', true))) return;
    V3D.quitarModelo(id); ST.quitarModelo(id); V3D.actualizarRejilla(); actualizarStats();
  },
  async quitarVista(id) {
    const v = ST.vista(id); if (!v) return;
    const n = S.P.elementos.filter(e => e.trazo && e.trazo.vistaId === id).length;
    if (n && !(await confirmar('Quitar vista', `La vista «${v.nombre}» tiene ${n} piezas trazadas, que también se quitarán.`, 'Quitar', true))) return;
    ST.quitarVista(id);
  },
  editarVista(id) { const v = ST.vista(id); if (v) dialogoVista(v); },
  // modelado automático de una vista: una pieza extruida por cada zona cerrada del dibujo
  async detectarPiezas(id, opciones) {
    const v = ST.vista(id); if (!v || !v.rect) return;
    const r = opciones || await dialogo({ titulo: `Detectar piezas en «${v.nombre}»`, texto: 'Se buscan todas las zonas cerradas del dibujo de esta vista y se crea una pieza extruida por cada una, dentro de un conjunto nuevo. Después revisa: borra lo que sobre (por ejemplo, zonas entre cotas) y ajusta la profundidad de cada pieza midiendo en otra vista.' + (v.hojaCompleta ? ' Esta vista es la hoja completa: también encontrará cajetín, tablas y rótulos; mejor recuadra antes la vista con la herramienta Vista (Q).' : ''),
      campos: [{ id: 'prof', etiqueta: 'Profundidad de cada pieza (mm)', tipo: 'numero', valor: 10 }, { id: 'desde', etiqueta: 'Desde (mm)', tipo: 'numero', valor: 0 },
        { id: 'huecos', tipo: 'check', etiqueta: 'No crear piezas dentro de los agujeros', valor: true }, { id: 'globos', tipo: 'check', etiqueta: 'Ignorar los globos (círculos pequeños con texto)', valor: true }], aceptar: 'Detectar' });
    if (!r) return null;
    const av = aviso('Buscando zonas cerradas en «' + v.nombre + '»…', 0);
    try {
      await esperar(30);
      const { detectarRegiones } = await import(window.__p3dModulo('app/varita.js'));
      const { img, s, x0, y0 } = await PLN.imagenRegion(v.planoId, v.pagina, v.rect, 2400);
      const cierre = Math.max(1, Math.round(s * (PLN.esPdf(v.planoId) ? 0.4 : 1)));   // ver plano.js › varita
      const regs = detectarRegiones(img, { sinHuecos: r.huecos !== false, sinGlobos: r.globos !== false, cierre }).sort((a, b) => b.area - a.area);
      av.cerrar();
      if (!regs.length) { aviso('No se encontraron zonas cerradas en la vista.', 4000); return []; }
      const aP = ([px, py]) => [x0 + px / s, y0 + py / s];
      const forma = z => z.circulo ? { forma: 'circulo', centro: aP([z.circulo.cx, z.circulo.cy]), radio: z.circulo.r / s } : { forma: 'poligono', puntos: z.puntos ? z.puntos.map(aP) : z.exterior.map(aP) };
      ST.puntoDeshacer();
      const conj = ST.crearElemento({ tipo: 'conjunto', nombre: `Detectadas en ${v.nombre}`, color: null }, { deshacer: false, avisar: false });
      const ids = [];
      regs.forEach((z, i) => {
        const t = Object.assign({ vistaId: v.id, operacion: 'extruir', profundidad: isFinite(r.prof) && r.prof ? r.prof : 10, desplazamiento: isFinite(r.desde) ? r.desde : 0, eje: 'vertical', huecos: (z.huecos || []).map(hu => forma(hu.circulo ? { circulo: hu.circulo } : { puntos: hu.puntos })) }, forma(z));
        ids.push(ST.crearElemento({ padreId: conj.id, nombre: (z.circulo ? 'Círculo ' : 'Zona ') + (i + 1), trazo: t }, { deshacer: false, avisar: false }).id);
      });
      E.emit('elementos'); E.emit('trazos', ids);
      UI.expandirRaices(); UI.revelarEnArbol(conj.id); UI.refrescarArbol();
      ST.seleccionar(conj.id, { origen: 'trazo' });
      aviso(`${ids.length} piezas creadas en «${conj.nombre}». Revisa y borra las que sobren (Supr); Ctrl+Z deshace todo.`, 6000);
      return ids;
    } catch (e) { av.cerrar(); console.error(e); aviso('No se pudo detectar: ' + e.message, 6000, 'error'); return null; }
  },
  async verVista(id) { const v = ST.vista(id); if (!v) return; await PLN.mostrarPagina(v.planoId, v.pagina, { ajustar: false }); PLN.enfocarCaja(...v.rect, { margen: 0.04, minimo: 0.05 }); },
  verHoja(planoId, n) { PLN.mostrarPagina(planoId, n); },
  planosCambiados() { PLN.rellenarPlanos(); PLN.redibujar(); PLN.refrescarSeleccion(); },
  verSitio(id, i) { if (!S.sel || S.sel.id !== id) ST.seleccionar(id, { origen: 'arbol', sitio: i }); else PLN.mostrarElemento(id, { idx: i }); },
  seleccionar(id, origen) { ST.seleccionar(id, { origen }); },
  herramientaPlano(t) { PLN.usarHerramienta(t); },
  añadirHueco() { PLN.modoHueco(true); },
  duplicar(id) { const d = ST.duplicarElemento(id); if (d) ST.seleccionar(d.id, { origen: 'trazo' }); },
  async eliminar(id) {
    const e = ST.elemento(id); if (!e) return;
    const n = ST.descendientes(e).length - 1;
    if ((e.instancias || []).length || n) { if (!(await confirmar('Eliminar', `¿Eliminar ${ST.etiqueta(e)}${n ? ` y sus ${n} elementos` : ''}? Puedes deshacerlo con Ctrl+Z.`, 'Eliminar', true))) return; }
    ST.quitarElemento(id);
  },
  async nuevoConjunto() {
    const r = await dialogo({ titulo: 'Nuevo conjunto', campos: [{ id: 'codigo', etiqueta: 'Código del plano (opcional)', valor: '' }, { id: 'nombre', etiqueta: 'Nombre', valor: 'Conjunto' }] });
    if (!r) return;
    const sel = ST.seleccionado();
    const e = ST.crearElemento({ tipo: 'conjunto', codigo: r.codigo.trim(), nombre: r.nombre.trim() || 'Conjunto', padreId: sel && sel.tipo === 'conjunto' ? sel.id : null, color: null });
    ST.seleccionar(e.id, { origen: 'arbol' });
  },
  visible(id, v) { ST.visibilidad([id], v); },
  mostrarTodo() { const ocultos = S.P.elementos.filter(e => e.visible === false).map(e => e.id); if (ocultos.length) ST.visibilidad(ocultos, true); V3D.aislar(null); },
  aislar() {
    if (V3D.estaAislado()) { V3D.aislar(null); return; }
    if (!S.sel) return aviso('Selecciona una pieza para aislarla.', 2500);
    const { fuertes, suaves } = mallasSeleccion(S.sel); V3D.aislar(fuertes.concat(suaves)); acciones.enfocarElemento(S.sel.id);
  },
  enfocarElemento(id) {
    const e = ST.elemento(id); if (!e) return;
    const ms = ST.descendientes(e).flatMap(d => V3D.mallasDe(d.id)).filter(m => { for (let x = m; x; x = x.parent) if (!x.visible) return false; return true; });
    if (!ms.length) return aviso('La pieza no tiene geometría visible.', 2500);
    V3D.encuadrar(V3D.cajaDe(ms));
  },
  encuadrar() { if (S.sel) acciones.enfocarElemento(S.sel.id); else V3D.encuadrar(null); },
  vista3d(n) { V3D.vistaPredefinida(n); },
  rayosX(v) { V3D.rayosX(v); },
  rejilla(v) { V3D.verRejilla(v); },
  explosion(f) { V3D.explosion(f); },
  async planos3d(v) {
    if (v) {
      const vs = S.P.vistas.filter(x => x.rect);
      if (!vs.length) aviso('No hay vistas definidas. Recuadra las vistas del plano con la herramienta Vista (Q).', 4000);
      await V3D.construirPlanos3D(vs, PLN.rasterizarVista);
    }
    V3D.verPlanos3D(v);
  },
  async apoyarModelo(id) {
    const m = ST.modelo(id); const c = V3D.cajaModelo(id); if (c.isEmpty()) return;
    const ctr = c.getCenter(new (V3D.internos().THREE.Vector3)());
    ST.actualizarModelo(id, { posicion: [m.posicion[0] - ctr.x, m.posicion[1] - c.min.y, m.posicion[2] - ctr.z] });
    V3D.encuadrar(V3D.cajaModelo(id));
  },
  async exportarGLB() {
    try {
      const bytes = await generarGLB();
      await guardarComo(bytes, nombreArchivoSeguro(S.P.nombre) + '.glb', [{ description: 'Modelo glTF binario', accept: { 'model/gltf-binary': ['.glb'] } }]);
      aviso('Modelo exportado en GLB (metros, como pide glTF). Cada pieza lleva su código y nombre en «extras».', 4500);
    } catch (e) { aviso('No se pudo exportar: ' + e.message, 6000, 'error'); }
  },
  async exportarHTML() {
    S.P.camara = V3D.estadoCamara();
    const html = PRY.htmlAutonomo(PRY.empaquetar(), { titulo: S.P.nombre, modoVisor: true });
    await guardarComo(new Blob([html], { type: 'text/html' }), nombreArchivoSeguro(S.P.nombre) + '.html', [{ description: 'Página HTML', accept: { 'text/html': ['.html'] } }]);
    aviso('Visor autónomo exportado: un solo archivo HTML que se abre con doble clic (Edge o Chrome), sin conexión.', 5000);
  },
  async exportarVinculos(fmt) {
    if (fmt === 'csv') await guardarComo(new Blob([PRY.vinculosCSV()], { type: 'text/csv' }), nombreArchivoSeguro(S.P.nombre) + '_vinculos.csv', [{ description: 'CSV', accept: { 'text/csv': ['.csv'] } }]);
    else await guardarComo(new Blob([JSON.stringify(PRY.vinculosJSON(), null, 1)], { type: 'application/json' }), nombreArchivoSeguro(S.P.nombre) + '_vinculos.json', [{ description: 'JSON', accept: { 'application/json': ['.json'] } }]);
  },
  async importarVinculos(archivo) {
    const f = archivo || (await elegirArchivos('.json', false))[0]; if (!f) return;
    let j; try { j = JSON.parse(new TextDecoder().decode(await leerArchivo(f))); } catch (e) { return aviso('El JSON no es válido.', 4000, 'error'); }
    if (!j.vinculos) return aviso('El JSON no tiene «vinculos».', 4000, 'error');
    if (!S.P.planos.length) return aviso('Añade primero el plano al que se refieren los vínculos.', 4000, 'error');
    let planoId = S.P.planos[0].id;
    if (S.P.planos.length > 1) { const r = await dialogo({ titulo: 'Importar vínculos', campos: [{ id: 'p', etiqueta: 'Plano al que se refieren', tipo: 'select', opciones: S.P.planos.map(p => [p.id, p.nombre]), valor: (S.P.planos.find(p => p.nombre === j.plano) || S.P.planos[0]).id }] }); if (!r) return; planoId = r.p; }
    const r = PRY.importarVinculos(j, planoId);
    aviso(`Vínculos importados: ${r.añadidos} ubicaciones en ${r.elementos} piezas${r.sinPieza ? ` · ${r.sinPieza} códigos sin pieza en el proyecto` : ''}.`, 6000);
    UI.refrescarArbol(); UI.refrescarFicha(true); PLN.refrescarSeleccion();
  },
  async buscarCodigo(id) {
    const e = ST.elemento(id); if (!e || !e.codigo) return;
    if (!S.P.planos.some(p => p.tipo === 'pdf')) return aviso('La búsqueda de códigos necesita un plano PDF con texto.', 4000);
    UI.estado('Buscando «' + e.codigo + '» en los planos…');
    const res = (await PRY.buscarCodigo(e, PLN.textosPagina)).filter(u => !e.ubicaciones.some(x => x.planoId === u.planoId && x.pagina === u.pagina && PRY.solapan(x.rect, u.rect)));
    UI.estado('');
    if (!res.length) return aviso(`No se encontró «${e.codigo}» (nuevo) en el texto de los planos.`, 4000);
    const hoja = u => { const p = ST.plano(u.planoId); return (p && p.paginas[u.pagina - 1] && p.paginas[u.pagina - 1].hoja) || 'hoja ' + u.pagina; };
    const r = await dialogo({ titulo: `«${e.codigo}» en los planos`, texto: 'Marca las apariciones que quieres añadir como ubicaciones de la pieza.', campos: res.slice(0, 40).map((u, i) => ({ id: 'u' + i, tipo: 'check', etiqueta: `${ST.TIPOS_UBICACION[u.tipo]} · ${hoja(u)}`, ayuda: u.texto.slice(0, 90), valor: true })), aceptar: 'Añadir' });
    if (!r) return;
    ST.puntoDeshacer();
    let n = 0; res.slice(0, 40).forEach((u, i) => { if (r['u' + i]) { ST.agregarUbicacion(e.id, u, { deshacer: false }); n++; } });
    aviso(`${n} ubicaciones añadidas.`, 2500);
  },
  async vincularPorCodigo() {
    if (!S.P.planos.some(p => p.tipo === 'pdf')) return aviso('Hace falta un plano PDF con texto.', 4000);
    const cand = S.P.elementos.filter(e => e.codigo && !e.ubicaciones.length);
    if (!cand.length) return aviso('No hay piezas con código y sin ubicación.', 3500);
    ST.puntoDeshacer();
    let n = 0, piezas = 0;
    for (const [i, e] of cand.entries()) {
      UI.estado(`Buscando códigos en los planos… ${i + 1}/${cand.length}`);
      const res = (await PRY.buscarCodigo(e, PLN.textosPagina)).filter(u => !e.ubicaciones.some(x => x.planoId === u.planoId && x.pagina === u.pagina && PRY.solapan(x.rect, u.rect)));
      for (const u of res) ST.agregarUbicacion(e.id, u, { deshacer: false });
      if (res.length) { n += res.length; piezas++; }
    }
    UI.estado('');
    aviso(`Vinculadas ${piezas} de ${cand.length} piezas (${n} ubicaciones).`, 5000);
  },
  async ejemplo(cual) {
    try {
      if (S.sucio && !(await confirmar('Abrir ejemplo', 'Hay cambios sin guardar. ¿Abrir el ejemplo igualmente?', 'Abrir'))) return;
      let b64;
      if (cual === 'soporte') { const el = document.getElementById('p3d-ejemplo-soporte'); if (!el) throw new Error('Este archivo no incluye el ejemplo.'); b64 = el.textContent; }
      else {
        window.__p3dEjemplos = window.__p3dEjemplos || {};
        if (!window.__p3dEjemplos.pasamanos_mg57) {
          const av = aviso('Cargando el ejemplo del pasamanos (unos 30 MB)…', 0);
          try { await new Promise((res, rej) => { const s = document.createElement('script'); s.src = 'ejemplos/pasamanos_mg57.js'; s.onload = res; s.onerror = () => rej(new Error('No se encontró «ejemplos\\pasamanos_mg57.js» junto a este HTML. Abre la herramienta desde la carpeta «planos modelos 3D».')); document.head.append(s); }); }
          finally { av.cerrar(); }
        }
        b64 = window.__p3dEjemplos.pasamanos_mg57;
      }
      const av = aviso('Abriendo el ejemplo…', 0);
      try { await abrirBytes(b64ABytes(b64), { preguntar: false }); } finally { av.cerrar(); }
      S.sucio = false;
      if (cual === 'pasamanos') aviso('Haz clic en cualquier pieza del pasamanos: el plano 5184-0002 se abre a la derecha en su llamada, vista de detalle o fila de la lista de partes.', 7000);
      else aviso('Haz clic en una pieza del soporte o en el árbol. Prueba también las herramientas del plano y «Planos en 3D».', 6000);
    } catch (e) { aviso(e.message, 8000, 'error'); }
  },
  captura() {
    V3D.pedirRender();
    requestAnimationFrame(() => { const u = V3D.lienzo3d().toDataURL('image/png'); fetch(u).then(r => r.blob()).then(b => descargar(b, nombreArchivoSeguro(S.P.nombre) + '_3d.png')); });
  },
  modoVisor(v) {
    document.body.classList.toggle('modo-visor', v);
    PLN.usarHerramienta('mano');
    UI.refrescarFicha(true); UI.refrescarPlanos(); UI.refrescarModelos();
  },
};

iniciar().catch(e => {
  console.error(e);
  const t = document.getElementById('p3d-carga-txt');
  if (t) t.textContent = 'No se pudo iniciar: ' + e.message + '. Usa Microsoft Edge o Google Chrome actualizados con WebGL.';
});
