/* =====================================================================
   Genera guia_resumida.html: composición editorial propia (tamaño carta)
   de «Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento»
   a partir de los datos verificados del manual (02_Manual_Interactivo/data).
   No es una impresión del HTML interactivo.

   ENLACE AL MANUAL WEB (plantilla preparada, desactivada):
   El PDF NO incluye todavía ningún enlace ni QR hacia el manual web.
   Cuando exista la URL definitiva publicada, ejecútese:
       set FL4_URL_MANUAL=https://...   (Windows)   y luego   py generar_pdf.py
   o edite la constante ENLACE_MANUAL_WEB. Solo entonces se añaden un
   recuadro en la portada y otro en la página final (no en el pie).
   ===================================================================== */
'use strict';
const fs = require('fs'), path = require('path');
const ENLACE_MANUAL_WEB = (process.env.FL4_URL_MANUAL || '').trim(); // vacío = sin enlace (estado actual)
const VERSION = '1.0', FECHA = 'Diciembre de 2026';
const AQUI = __dirname, APP = path.resolve(AQUI, '..', '..', '02_Manual_Interactivo');
global.window = {};
['chapters', 'photos', 'guias', 'components', 'materials', 'washcure', 'defects', 'errors', 'tools', 'diagnostics', 'maintenance', 'verify', 'modules', 'videos', 'referencias']
  .forEach((f) => eval(fs.readFileSync(path.join(APP, 'data', f + '.js'), 'utf8')));
const F = window.FL4;
const CH = {}; F.chapters.forEach((c) => { CH[c.n] = c; });
const P = {}; F.photos.forEach((p) => { P[p.c] = p; if (p.k) P[p.k] = p; });

/* ---------- utilidades ---------- */
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const TAG = { oficial: '', SDS: ['sds', 'SDS'], TDS: ['tds', 'TDS'], ACP: ['acp', 'Recomendación ACP'], opcional: ['op', 'Opcional'], verificar: ['vf', 'Por verificar'], tecnico: ['tec', 'Técnico autorizado'] };
const tg = (s) => esc(String(s == null ? '' : s).replace(/etiqueta: \[oficial\],/, 'etiqueta: oficial (en esta guía no lleva distintivo),')).replace(/\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)([^\]]*)\]\.?/g, (m, k) => { const t = TAG[k]; return t ? ' <span class="tg ' + t[0] + '">' + t[1] + '</span>' : ''; });
const plain = (s) => String(s || '').replace(/\s*\[(oficial|SDS|TDS|ACP|opcional|verificar|tecnico)[^\]]*\]\.?/g, '').trim();
const cut = (s, n) => { s = plain(s); return s.length > n ? s.slice(0, n - 1).replace(/[\s,;:]+\S*$/, '') + '…' : s; };
const NIV = { PELIGRO: 'peligro', ADVERTENCIA: 'adv', 'PRECAUCIÓN': 'prec', AVISO: 'aviso', NOTA: 'nota', CONSEJO: 'nota' };
const av = (a) => '<div class="av ' + (NIV[a.nivel] || 'nota') + '"><span class="s">' + esc(a.nivel) + '</span>' + tg(a.txt) + '</div>';
const IMGS = new Set();
function imgFile(code) {
  const p = P[code]; if (!p || p.pend) return '';
  const src = path.join(APP, 'assets', 'img', p.d, p.vid ? p.poster : p.f);
  if (!fs.existsSync(src) || /\.svg$/i.test(src)) return '';
  IMGS.add(JSON.stringify({ c: p.c, src })); return 'img/' + p.c + '.jpg';
}
const fig = (code, cap, cls) => { const f = imgFile(code); if (!f) return ''; const p = P[code]; return '<figure' + (cls ? ' class="' + cls + '"' : '') + '><img src="' + f + '" alt=""><figcaption>' + esc(cap || cut(p.comp || p.t, 150)) + (p.vid ? ' (fotograma de la animación oficial)' : '') + ' <span class="cr">© Formlabs</span></figcaption></figure>'; };
const tabla = (cab, filas, cls) => '<table' + (cls ? ' class="' + cls + '"' : '') + '><thead><tr>' + cab.map((c) => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' + filas.map((r) => '<tr>' + r.map((c, i) => '<td' + (i === 0 ? ' class="k"' : '') + '>' + c + '</td>').join('') + '</tr>').join('') + '</tbody></table>';
const chapterFotos = (n, max) => { const out = []; (CH[n] ? CH[n].secciones : []).forEach((s) => (s.fotos || []).forEach((k) => { if (out.length < max && out.indexOf(k) < 0 && imgFile(k)) out.push(k); })); return out; };

/* Bloque de capítulo: secciones resumidas en dos columnas. */
function capBlock(n, o) {
  o = o || {}; const c = CH[n]; if (!c) return '';
  const max = o.max || 4, secs = c.secciones.filter((s) => !o.solo || o.solo.indexOf(s.id) >= 0).filter((s) => !o.sin || o.sin.indexOf(s.id) < 0);
  const fotos = o.fotos === 0 ? [] : (o.fotosCodes || chapterFotos(n, o.fotos || 3));
  const tablas = [];
  const body = secs.map((s) => {
    const items = (s.items || []).slice(0, max);
    if (s.tabla && o.tablas !== false) tablas.push({ t: s.id + ' ' + s.t, tabla: s.tabla });
    return '<div class="ss"><h3><span class="sn">' + s.id + '</span> ' + esc(s.t) + '</h3>' + (s.p && !o.sinP ? '<p>' + tg(cut(s.p, 320)) + '</p>' : '') +
      (items.length ? '<ul>' + items.map((it) => '<li>' + tg(it) + '</li>').join('') + '</ul>' : '') + (s.av || []).filter((a) => o.todosAv || /PELIGRO|ADVERTENCIA|PRECAUCI/.test(a.nivel)).map(av).join('') + '</div>';
  }).join('');
  return (o.sub ? '<h3 class="cap-sub">' + esc(o.sub) + ' <span class="ref">Capítulo ' + n + '</span></h3>' : '') +
    (fotos.length ? '<div class="figs f' + Math.min(fotos.length, 3) + '">' + fotos.map((k) => fig(k)).join('') + '</div>' : '') +
    '<div class="cols">' + body + '</div>' +
    tablas.map((t) => '<h4>' + esc(t.t) + '</h4>' + tabla(t.tabla.cab || [], (t.tabla.filas || []).map((r) => r.map((x) => tg(x)))) + (t.tabla.nota ? '<p class="small muted">' + tg(t.tabla.nota) + '</p>' : '')).join('');
}

/* Procedimiento numerado a partir de una guía. */
function proc(id, o) {
  o = o || {}; const g = F.guias[id]; if (!g) return '';
  const thumbs = g.pasos.map((s, i) => ({ s, i })).filter((x) => imgFile(x.s.foto)).slice(0, o.thumbs == null ? 4 : o.thumbs);
  return '<div class="proc"><h4>' + esc(g.t) + '<span class="pm">' + esc(g.autorizacion || '') + (g.tiempo && !/No indicado/i.test(g.tiempo) ? ' · ' + esc(g.tiempo) : '') + '</span></h4>' +
    (g.objetivo ? '<p class="meta">' + tg(cut(g.objetivo, 260)) + '</p>' : '') +
    ((g.epp || []).length ? '<p class="meta"><b>EPP:</b> ' + g.epp.map((x) => esc(plain(x))).join(' · ') + '</p>' : '') +
    (g.av || []).slice(0, 2).map(av).join('') +
    '<ol class="pasos">' + g.pasos.map((s) => '<li><b>' + esc(s.t) + '.</b> ' + tg(o.corto ? cut(s.txt, 230) : s.txt) + '</li>').join('') + '</ol>' +
    (thumbs.length ? '<div class="thumbs">' + thumbs.map((x) => '<figure><img src="' + imgFile(x.s.foto) + '" alt=""><figcaption>Paso ' + (x.i + 1) + '</figcaption></figure>').join('') + '</div>' : '') +
    '<p class="src">Fuente: ' + [].concat(g.fuente || []).slice(0, 2).map((u) => '<a href="' + esc(u) + '">' + esc(u.replace(/^https:\/\/(www\.)?/, '')) + '</a>').join(' · ') + (g.oficial ? '' : ' · <span class="tg acp">Procedimiento compuesto a partir de fuentes oficiales</span>') + '</p></div>';
}

/* ---------- secciones de la guía ---------- */
const S = []; // [num, título, html, nuevaPágina]
const sec = (t, html, np) => S.push([S.length + 1, t, html, np]);

sec('Introducción y alcance',
  '<div class="g2"><div>' + capBlock(1, { max: 4, fotos: 0, sinP: true }) + '</div></div>' +
  '<div class="caja az"><h4>Cómo leer esta guía</h4><p>Salvo indicación en contrario, el contenido procede de la documentación oficial de Formlabs para la generación Form 4, traducida y resumida. Las etiquetas indican otra procedencia: <span class="tg sds">SDS</span> hoja de datos de seguridad · <span class="tg tds">TDS</span> hoja de datos técnicos · <span class="tg acp">Recomendación ACP</span> propuesta interna no aprobada · <span class="tg op">Opcional</span> · <span class="tg vf">Por verificar</span> dato que debe confirmarse en el equipo o con el área responsable · <span class="tg tec">Técnico autorizado</span> tarea reservada.</p>' +
  '<p>Esta guía resume el manual interactivo de la Form 4. Ante cualquier discrepancia prevalece la documentación oficial vigente de Formlabs. No sustituye la capacitación ni constituye aprobación institucional o del fabricante.</p></div>', true);

const SP = F.specs;
sec('Especificaciones técnicas', '<p class="intro">Valores publicados por Formlabs en su página oficial de especificaciones (consultada en ' + esc(SP.fecha) + '). ' + esc(plain(SP.nota)) + '</p>' +
  '<div class="g2">' + SP.grupos.map((g) => '<div><h4>' + esc(g.t) + '</h4>' + tabla(['Característica', 'Valor'], g.filas.map((r) => [esc(r[0]), tg(r[1])]), 'spec') + '</div>').join('') + '</div>' +
  '<p class="src">Fuente: <a href="' + esc(SP.fuente) + '">' + esc(SP.fuente.replace('https://', '')) + '</a></p>');

const LFD_SVG = '<svg viewBox="0 0 640 330" class="diagram"><rect x="0" y="0" width="640" height="330" rx="12" fill="#F4F5F7"/>' +
  '<rect x="200" y="22" width="240" height="24" rx="4" fill="#9AA0A8"/><rect x="306" y="6" width="28" height="18" fill="#9AA0A8"/><text x="452" y="40" class="l">Plataforma de impresión</text>' +
  '<path d="M262 46h116v50l-14 20h-88l-14-20Z" fill="#FFB42A" opacity=".9"/><text x="452" y="84" class="l">Pieza (crece hacia abajo, capa a capa)</text>' +
  '<path d="M120 116h400v78H120Z" fill="#E99A17" opacity=".28"/><text x="530" y="152" class="l">Resina en el tanque</text>' +
  '<path d="M120 194h400" stroke="#25272B" stroke-width="3"/><text x="530" y="198" class="l">Película flexible</text>' +
  '<rect x="120" y="206" width="400" height="9" fill="#C9CDD3"/><text x="530" y="215" class="l">Release Texture</text>' +
  '<rect x="120" y="222" width="400" height="16" rx="2" fill="#3B3F46"/><text x="530" y="234" class="l">LPU (pantalla LCD)</text>' +
  '<rect x="120" y="262" width="400" height="30" rx="4" fill="#6B4FD8" opacity=".8"/><text x="530" y="281" class="l">Unidad de retroiluminación</text>' +
  '<path d="M150 262 L176 216 M230 262 L256 216 M310 262 L320 216 M390 262 L384 216 M470 262 L464 216" stroke="#8F7BFF" stroke-width="2" stroke-dasharray="4 4"/>' +
  '<text x="14" y="318" class="s">Ilustración educativa propia basada en la documentación oficial de Formlabs. No está a escala.</text></svg>';
const compRows = F.components.map((c) => [esc(c.nombre) + (c.en ? '<span class="da">' + esc(c.en) + '</span>' : ''), tg(cut(c.funcion, 210)), tg(cut((c.precauciones || [])[0] || '', 150))]);
sec('Componentes principales',
  '<div class="g2"><div>' + fig((F.componentViews.find((v) => v.id === 'exterior') || {}).foto, 'Componentes de la Form 4 (Quick Start Guide oficial): 1 cartucho de resina, 2 plataforma, 3 tanque, 4 mezclador, 5 pantalla táctil, 6 pestillos del tanque, 7 cámara, 8 cubierta, 9 portaherramientas.') + '</div><div>' +
  fig((F.componentViews.find((v) => v.id === 'posterior') || {}).foto, 'Parte trasera (Quick Start Guide oficial): 10 puerto opcional de extracción de humos, 11 interruptor, 12 toma de alimentación, 13 filtro de malla trasero, 14 puertos USB y Ethernet.') + '</div></div>' +
  '<h3>Cómo funciona la tecnología Low Force Display (LFD)</h3><div class="g2 mid"><div>' + LFD_SVG + '</div><div>' + capBlock(4, { solo: CH[4].secciones.filter((s) => /LFD|Low Force|LPU|luz|funciona/i.test(s.t)).map((s) => s.id).slice(0, 2), max: 5, fotos: 0 }) + '</div></div>' +
  '<h3>Resumen de componentes</h3>' + tabla(['Componente', 'Función', 'Precaución principal'], compRows, 'compact'));

sec('Seguridad y manejo de resinas', capBlock(2, { max: 5, fotos: 2, todosAv: true }), true);
sec('Instalación', capBlock(5, { max: 4, fotos: 2 }) + proc('instalar-impresora', { corto: true }));
sec('Encendido y apagado', capBlock(6, { max: 4, fotos: 1 }) + '<div class="g2">' + proc('encender', { corto: true, thumbs: 2 }) + proc('apagar', { corto: true, thumbs: 2 }) + '</div>');
sec('Pantalla y conexión', capBlock(7, { max: 3, fotos: 2, sub: 'Pantalla táctil' }) + capBlock(8, { max: 3, fotos: 0, sub: 'Red, PreForm y Dashboard' }) +
  '<div class="av adv"><span class="s">ADVERTENCIA</span>No conecte la impresora a la red institucional, a Dashboard ni a la nube sin autorización del área de Tecnología de la Información y Seguridad Informática. No registre SSID, contraseñas, direcciones IP ni números de serie en materiales de capacitación.</div>');
sec('Cartuchos', capBlock(10, { max: 4, fotos: 2 }) + proc('instalar-cartucho', { corto: true }));
sec('Tanques y mezcladores', capBlock(11, { max: 3, fotos: 2, sub: 'Tanque de resina' }) + capBlock(12, { max: 3, fotos: 1, sub: 'Mezclador' }) + '<div class="g2">' + proc('instalar-tanque', { corto: true, thumbs: 2 }) + proc('inspeccionar-tanque', { corto: true, thumbs: 2 }) + '</div>');
sec('Plataforma', capBlock(13, { max: 3, fotos: 2 }) + proc('instalar-plataforma', { corto: true, thumbs: 3 }));

const matRows = F.materials.map((m) => [esc(m.nombre) + '<span class="da">' + esc(m.version || '') + '</span>', esc(m.familia_es || m.familia || ''), tg(cut(m.descripcion, 170)), m.estado === 'oficial' ? '<span class="ok">Compatible (Formlabs)</span>' : '<span class="tg vf">Por verificar</span>']);
sec('Materiales y resinas', capBlock(9, { max: 3, fotos: 0, solo: CH[9].secciones.slice(0, 7).map((s) => s.id) }) + '<h3>Catálogo resumido de resinas</h3>' + tabla(['Resina', 'Familia', 'Descripción', 'Estado'], matRows, 'compact') +
  '<p class="small muted">Las propiedades mecánicas, las condiciones de ensayo y los datos de seguridad de cada material se encuentran en su TDS y su SDS oficiales (carpeta 06_Fuentes_y_Referencias). La clasificación UL 94 de Flame Retardant Resin se obtuvo en una Form 3: <span class="tg vf">Por verificar</span> para la Form 4.</p>', true);
sec('PreForm', capBlock(14, { max: 3, fotos: 3 }) + proc('preparar-modelo-preform', { corto: true }), true);
sec('Primera impresión', '<p class="intro">Procedimiento completo, desde la preparación del puesto hasta el registro final. Para cada paso, el manual interactivo muestra la imagen correspondiente o la fotografía pendiente del equipo institucional.</p>' + proc('primera-impresion', { thumbs: 4 }));
sec('Monitoreo, retiro de piezas e impresiones fallidas', capBlock(16, { max: 3, fotos: 2 }) + proc('imprimir-lamina-limpieza', { corto: true, thumbs: 3 }));

// Lavado y curado (tabla oficial)
const nn = (s) => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\s*resin\s*/g, ' ').replace(/\s+/g, ' ').trim();
const wcFor = (m) => { const n = nn(m.nombre); return F.washCure.filter((w) => { const k = nn(w.material); return k === n || (k.length > 3 && (n.indexOf(k) === 0 || k.indexOf(n) === 0)); }); };
const seen = new Set(); const wcRows = [];
F.materials.forEach((m) => wcFor(m).forEach((w) => {
  if (seen.has(w.material)) return; seen.add(w.material);
  const wash = (w.wash || []).map((x) => esc(x.tiempo) + (x.solvente && !/No especificado/i.test(x.solvente) ? ' (' + esc(x.solvente) + ')' : '')).join('<br>') || '—';
  const cure = (gen) => (w.cure || []).filter((x) => gen.test(x.equipo)).map((x) => (x.ajuste ? '<i>' + esc(x.ajuste) + ':</i> ' : '') + esc(x.tiempo) + ' · ' + esc(x.temp)).join('<br>') || '—';
  wcRows.push([esc(w.material), wash, cure(/2\.ª|2nd|V2/i), cure(/1\.ª|1st|V1|primera/i)]);
}));
sec('Form Wash: lavado de piezas', capBlock(17, { max: 3, fotos: 2 }) + proc('usar-form-wash', { corto: true, thumbs: 3 }) + proc('cambiar-solvente', { corto: true, thumbs: 0 }), true);
sec('Secado', capBlock(18, { max: 4, fotos: 1 }));
sec('Form Cure: poscurado', capBlock(19, { max: 3, fotos: 2 }) + proc('usar-form-cure', { corto: true, thumbs: 3 }) +
  '<h3>Tabla oficial de lavado y poscurado de los materiales del catálogo</h3><p class="small muted">Tiempos de Form Wash y combinaciones de tiempo y temperatura de Form Cure según las tablas oficiales de Formlabs. Use siempre el ajuste indicado para el material, la versión y el equipo instalados; no existen valores universales.</p>' +
  tabla(['Material', 'Form Wash', 'Form Cure (2.ª generación)', 'Form Cure (1.ª generación)'], wcRows, 'compact wc') +
  '<p class="src">Fuentes: <a href="https://formlabs.com/global/support/Form-Wash-Time-Settings/">Form Wash time settings</a> · tablas oficiales de Form Cure de 1.ª y 2.ª generación.</p>', true);
sec('Acabado y retiro de soportes', capBlock(20, { max: 3, fotos: 2 }) + proc('retirar-soportes', { corto: true, thumbs: 2 }));
sec('Calibración y precisión', capBlock(21, { max: 4, fotos: 1 }));
sec('Mantenimiento preventivo', capBlock(23, { max: 3, fotos: 0 }), true);
sec('Mantenimiento del tanque y del mezclador', capBlock(25, { max: 3, fotos: 2 }) + proc('limpiar-tanque', { corto: true, thumbs: 2 }));
sec('Mantenimiento óptico', capBlock(27, { max: 3, fotos: 2 }) + proc('limpiar-release-texture', { corto: true, thumbs: 3 }));
sec('Mantenimiento mecánico', capBlock(26, { max: 3, fotos: 1, sub: 'Plataforma' }) + capBlock(28, { max: 3, fotos: 1, sub: 'Eje Z' }) + proc('limpiar-husillo-z', { corto: true, thumbs: 2 }));
sec('Mantenimiento de accesorios: Form Wash y Form Cure', capBlock(29, { max: 3, fotos: 2 }));
sec('Derrames de resina', capBlock(30, { max: 3, fotos: 2, todosAv: true }) + proc('derrame', { corto: true, thumbs: 2 }), true);

// Resolución de problemas
const diagRows = F.diagTrees.map((t) => {
  const N = Object.values(t.nodos); const causas = []; N.forEach((n) => (n.causas || []).forEach((c) => { if (causas.length < 3 && causas.indexOf(c) < 0) causas.push(c); }));
  const acc = N.filter((n) => n.tipo === 'accion').map((n) => n.txt)[0] || '';
  const stop = N.some((n) => n.tipo === 'stop'), esc_ = N.some((n) => n.tipo === 'escalar');
  return [esc(t.titulo), esc(cut(t.nodos.inicio && t.nodos.inicio.q, 140)), causas.map((c) => esc(cut(c, 110))).join('<br>') + (acc && !causas.length ? esc(cut(acc, 180)) : ''), (stop ? '<span class="tg sds">Detener si hay peligro</span> ' : '') + (esc_ ? '<span class="tg tec">Escalar al técnico</span>' : '') + ' Cap. ' + t.cap];
});
const defRows = F.defects.map((d) => [esc(d.nombre) + (d.en ? '<span class="da">' + esc(d.en) + '</span>' : ''), tg(cut(d.sintomas, 150)), (d.causas || []).slice(0, 2).map((c) => tg(cut(c, 120))).join('<br>'), (d.soluciones || []).slice(0, 2).map((c) => tg(cut(c, 130))).join('<br>')]);
sec('Resolución de problemas', '<div class="av peligro"><span class="s">PELIGRO</span>Antes de diagnosticar: si hay olor a quemado, humo, chispas, cables dañados, derrame sobre la electrónica o resina dentro de la cavidad óptica, apague la impresora con el interruptor posterior, desconéctela si es seguro hacerlo y avise al técnico autorizado. No abra cubiertas ni desmonte componentes internos.</div>' +
  capBlock(31, { max: 3, fotos: 0, solo: CH[31].secciones.slice(0, 4).map((s) => s.id) }) +
  '<h3>Diagnóstico por síntoma</h3><p class="small muted">Resumen de los ' + F.diagTrees.length + ' árboles de diagnóstico del manual interactivo: primera pregunta, causas posibles y si el caso puede requerir detener el equipo o escalar.</p>' +
  tabla(['Problema', 'Primera comprobación', 'Causas posibles', 'Atención'], diagRows, 'compact') +
  '<h3>Defectos de impresión</h3>' + tabla(['Defecto', 'Síntomas', 'Causas posibles', 'Qué hacer'], defRows, 'compact'), true);

const errRows = F.errors.map((e) => ['<span class="mono">' + esc(e.codigo || '—') + '</span>', '<b>' + esc(e.en || '') + '</b><span class="da">' + esc(e.es || '') + '</span>', tg(cut(e.significado, 170)), tg(cut((e.procedimiento || e.comprobaciones || [])[0] || '', 150))]);
sec('Mensajes de error', '<p class="intro">Mensajes documentados por Formlabs para la generación Form 4 (' + F.errors.length + '). El texto en inglés es el que muestra la pantalla. Si un mensaje persiste tras las comprobaciones, contacte al soporte oficial con el código y el registro de diagnóstico.</p>' +
  tabla(['Código', 'Mensaje en pantalla', 'Significado', 'Primera acción'], errRows, 'compact err'), true);

const GN = { 'entre-impresiones': 'Entre impresiones', 'cambio-resina': 'Al cambiar de resina', incidental: 'Incidental (según evento)', periodica: 'Periódica', uso: 'Según uso o desgaste', area: 'Área de trabajo', almacenamiento: 'Almacenamiento' };
const mRows = []; Object.keys(GN).forEach((g) => { const xs = F.maintActivities.filter((m) => m.g === g); if (!xs.length) return; mRows.push(['__grp', GN[g]]); xs.forEach((m) => mRows.push([esc(m.comp), tg(m.nombre), esc(plain(m.frecuencia)), m.fuente === 'acp' ? '<span class="tg acp">ACP</span>' : 'Oficial', esc(m.autorizacion || ''), '☐'])); });
sec('Calendario de mantenimiento', '<p class="intro">Programa oficial de mantenimiento de Formlabs para la Form 4 y recomendaciones ACP propuestas (sujetas a aprobación), diferenciadas. Tanques, mezcladores y cartuchos se controlan por uso, desgaste o evento, no por una vida útil universal. Use la columna final para marcar la tarea al realizarla.</p>' +
  '<table class="compact mant"><thead><tr><th>Componente</th><th>Actividad</th><th>Frecuencia</th><th>Fuente</th><th>Autorización</th><th>✓</th></tr></thead><tbody>' +
  mRows.map((r) => r[0] === '__grp' ? '<tr class="grp"><td colspan="6">' + esc(r[1]) + '</td></tr>' : '<tr>' + r.map((c, i) => '<td' + (i === 0 ? ' class="k"' : i === 5 ? ' class="ck"' : '') + '>' + c + '</td>').join('') + '</tr>').join('') + '</tbody></table>', true);

const CK = F.checklists;
sec('Listas de verificación', '<div class="g2">' + Object.keys(CK).map((k) => '<div class="caja"><h4>' + esc(CK[k].t) + '</h4><ul class="chk">' + CK[k].items.map((i) => '<li>' + tg(i) + '</li>').join('') + '</ul><p class="small muted">' + esc(CK[k].nota) + '</p></div>').join('') + '</div>', true);

const vRows = F.verify.map((v) => ['<span class="mono">' + esc(v.id) + '</span>', esc(v.cat), tg(v.dato), tg(cut(v.como, 150)), '<span class="tg ' + (/ACP/.test(v.tag) ? 'acp' : /OPCIONAL/.test(v.tag) ? 'op' : /T[ÉE]CNICO/.test(v.tag) ? 'tec' : 'vf') + '">' + esc(v.tag) + '</span>', '']);
sec('Datos por verificar', '<p class="intro">Datos de la configuración institucional que no pueden asumirse desde la documentación oficial. Anote el valor observado en el equipo, sin registrar direcciones IP, contraseñas, nombres de red ni números de serie.</p>' +
  tabla(['ID', 'Categoría', 'Dato', 'Cómo verificarlo', 'Etiqueta', 'Valor observado'], vRows, 'compact ver'), true);

const RG = Array.from(new Set(F.referencias.map((r) => r.g)));
sec('Referencias', '<p class="intro">Fuentes oficiales consultadas en diciembre de 2026. Las hojas SDS y TDS descargadas se conservan en la carpeta 06_Fuentes_y_Referencias del proyecto. Los videos oficiales están en los canales «Formlabs» y «Formlabs Support» de YouTube.</p>' +
  RG.map((g) => '<h4>' + esc(g) + ' (' + F.referencias.filter((r) => r.g === g).length + ')</h4><div class="vlist"><ul>' + F.referencias.filter((r) => r.g === g).map((r) => '<li><a href="' + esc(r.u) + '">' + esc(r.t) + '</a></li>').join('') + '</ul></div>').join('') +
  '<h4>Videos oficiales recomendados</h4><div class="vlist"><ul>' + F.videos.filter((v) => /Form 4/.test(v.modelo)).slice(0, 24).map((v) => '<li><a href="' + esc(v.url) + '">' + esc(v.t) + '</a> <span class="muted">(' + esc(v.dur) + ')</span></li>').join('') + '</ul></div>' +
  (ENLACE_MANUAL_WEB ? '<div class="caja az enlace"><h4>Manual interactivo completo</h4><p>Versión interactiva con guías paso a paso, diagnóstico, calendario y registros: <a href="' + esc(ENLACE_MANUAL_WEB) + '">' + esc(ENLACE_MANUAL_WEB) + '</a></p></div>' : '') +
  '<div class="caja cierre"><p><b>Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento.</b> Versión ' + VERSION + ', ' + FECHA.toLowerCase() + '. División de Ingeniería, Autoridad del Canal de Panamá. Material de consulta interna elaborado a partir de documentación oficial de Formlabs; no constituye aprobación institucional ni del fabricante. Las recomendaciones ACP son propuestas pendientes de aprobación. Imágenes © Formlabs, usadas con fines internos de capacitación; el diagrama LFD es una ilustración propia. Formlabs, Form 4, PreForm, Low Force Display, Form Wash y Form Cure son marcas de Formlabs.</p></div>');

/* ---------- documento ---------- */
const cover = '<section class="cover"><div class="top"><img src="../../02_Manual_Interactivo/assets/img/marca/logo-acp.png" alt="Canal de Panamá"><div class="div"><b>División de Ingeniería</b><br>Autoridad del Canal de Panamá</div><img class="fl" src="../../02_Manual_Interactivo/assets/img/marca/formlabs-logo-negro.svg" alt="Formlabs"></div>' +
  '<div class="banda"><div><div class="kick">Impresión 3D de resina · Low Force Display™</div><h1>Manual Formlabs Form 4</h1><p class="sub">Guía resumida de operación y mantenimiento</p>' +
  '<div class="chips"><span>Tecnología LFD (Low Force Display)</span><span>Software PreForm</span><span>Form Wash · Form Cure</span></div></div>' +
  '<div class="foto">' + (imgFile('F4-PORTADA') ? '<img src="' + imgFile('F4-PORTADA') + '" alt="Impresora Form 4">' : '') + '<span>Fotografía oficial © Formlabs</span></div></div>' +
  '<div class="datos"><div class="caja"><b>Fecha</b><br>' + FECHA + '</div><div class="caja"><b>Versión</b><br>' + VERSION + '</div><div class="caja"><b>Clasificación</b><br>Material de consulta interna</div><div class="caja"><b>Equipo</b><br>Formlabs Form 4 (impresora de resina MSLA)</div></div>' +
  (ENLACE_MANUAL_WEB ? '<div class="caja az enlace"><b>Manual interactivo:</b> <a href="' + esc(ENLACE_MANUAL_WEB) + '">' + esc(ENLACE_MANUAL_WEB) + '</a></div>' : '') +
  '<div class="bloques">' + [
    ['1', 'Primeros pasos', 'Alcance, seguridad química, especificaciones oficiales, componentes y tecnología LFD, instalación, encendido y conexión.'],
    ['2', 'Operación', 'Cartuchos, tanques, mezclador, plataforma, resinas compatibles, PreForm, primera impresión y monitoreo.'],
    ['3', 'Posprocesamiento', 'Form Wash, secado, Form Cure con la tabla oficial de tiempos y temperaturas, acabado y precisión dimensional.'],
    ['4', 'Mantenimiento', 'Programa oficial, tanque y mezclador, Release Texture y sistema óptico, eje Z, accesorios y derrames.'],
    ['5', 'Diagnóstico', 'Resolución de problemas por síntoma, defectos de impresión y ' + F.errors.length + ' mensajes de error documentados.'],
    ['6', 'Control', 'Calendario de mantenimiento, listas de verificación, datos institucionales por verificar y referencias oficiales.']
  ].map((b) => '<div class="bl"><span>' + b[0] + '</span><b>' + b[1] + '</b><p>' + esc(b[2]) + '</p></div>').join('') + '</div>' +
  '<div class="flujo">' + ['Preparar en PreForm', 'Imprimir (LFD)', 'Retirar piezas', 'Lavar (Form Wash)', 'Secar', 'Poscurar (Form Cure)', 'Acabar'].map((t, i) => '<span><i>' + (i + 1) + '</i>' + t + '</span>').join('') + '</div>' +
  '<div class="cov-imgs">' + [[(F.components.find((c) => c.id === 'tanque') || {}).foto, 'Tanque de resina con mezclador'], [chapterFotos(17, 1)[0], 'Form Wash'], [chapterFotos(19, 1)[0], 'Form Cure']].filter((x) => x[0] && imgFile(x[0])).map((x) => '<figure><img src="' + imgFile(x[0]) + '" alt=""><figcaption>' + esc(x[1]) + ' · © Formlabs</figcaption></figure>').join('') + '</div>' +
  '<div class="av peligro cov-av"><span class="s">ANTES DE OPERAR</span>La resina líquida y los solventes (IPA, TPM) son peligrosos: use guantes de nitrilo y gafas de seguridad, trabaje con ventilación, lea la SDS de cada material y nunca limpie la piel con IPA (use agua y jabón). No vierta resina ni solvente por el desagüe. Las tareas marcadas <span class="tg tec">Técnico autorizado</span> no deben realizarlas los operadores.</div>' +
  '<div class="pie">Elaborado a partir de la documentación oficial de Formlabs para la generación Form 4. No constituye aprobación institucional ni del fabricante; ante discrepancias prevalece la documentación oficial vigente. Las recomendaciones ACP son propuestas pendientes de aprobación.</div></section>';
const toc = '<section class="tocp"><h2 class="toch">Contenido</h2><ol class="toc">' + S.map((s) => '<li><span class="n">' + s[0] + '.</span><span class="t">' + esc(s[1]) + '</span><span class="pg" data-sec="' + s[0] + '.">?</span></li>').join('') + '</ol></section>';
const body = S.map((s) => '<section class="sec' + (s[3] ? ' np' : '') + '"><h2><span class="num">' + s[0] + '.</span> ' + esc(s[1]) + '</h2>' + s[2] + '</section>').join('\n');
const css = fs.readFileSync(path.join(AQUI, 'estilo_guia.css'), 'utf8');
const html = '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento</title><meta name="author" content="División de Ingeniería"><style>' + css + '</style></head><body>' + cover + toc + body + '</body></html>';
fs.writeFileSync(path.join(AQUI, 'guia_resumida.html'), html, 'utf8');
fs.writeFileSync(path.join(AQUI, 'imagenes_pdf.json'), JSON.stringify(Array.from(IMGS).map((x) => JSON.parse(x)), null, 1));
fs.writeFileSync(path.join(AQUI, 'secciones.json'), JSON.stringify(S.map((s) => [s[0], s[1]])));
console.log('Secciones', S.length, '· imágenes', IMGS.size, '· enlace web', ENLACE_MANUAL_WEB ? 'SÍ' : 'no (plantilla preparada)');
