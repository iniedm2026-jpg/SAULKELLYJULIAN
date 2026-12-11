#!/usr/bin/env node
/* =====================================================================
   Generador de documentos de la Fase 1 — Manual Bambu Lab H2S
   Uso (desde la carpeta H2S_Manual_Fase1):   node _herramientas/generar.js
   Fuente única: _herramientas/fuente_fotografias.js + 02_Prototipo_Navegable/data/*.js
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
const APP = path.join(ROOT, '02_Prototipo_Navegable');
const DOCS = path.join(ROOT, '01_Documentos_Fase1');
const FOTOS = path.join(ROOT, 'BAMBULAB_H2S_MANUAL');
const HOY = new Date().toISOString().slice(0, 10);
const VERSION = 'v0.2 (Fase 1)';

const { ESTADOS, ANGULOS, CARPETAS, photos } = require('./lista_imagenes.js');

// ---- Cargar datos del prototipo (capítulos, verificación) en un contexto aislado
const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
['chapters.js', 'verify.js', 'components.js', 'modules.js', 'diagnostics.js', 'maintenance.js'].forEach((f) => vm.runInContext(fs.readFileSync(path.join(APP, 'data', f), 'utf8'), ctx, { filename: f }));
const H = ctx.H2S;
const SECCIONES = {};
H.chapters.forEach((c) => c.secciones.forEach((s) => { SECCIONES[s.id] = { cap: c, s }; }));

const TIPOS = { F: 'Vista general', D: 'Detalle', S: 'Paso de procedimiento', P: 'Pantalla táctil', B: 'Captura de Bambu Studio', H: 'Captura de Bambu Handy', M: 'Pieza impresa de referencia', L: 'Archivo institucional' };
const ANG_TIPO = { F: 'Vista general publicada por Bambu Lab', D: 'Detalle publicado por Bambu Lab (con marcas del fabricante)', S: 'Paso del procedimiento oficial', P: 'Captura oficial de la pantalla táctil', B: 'Captura oficial de Bambu Studio', H: 'Captura de Bambu Handy', M: 'Pieza de referencia publicada por Bambu Lab', L: 'Archivo digital original: PNG con transparencia (≥ 1000 px) o SVG' };
const PRIO = { A: 'Alta — imprescindible', M: 'Media — recomendable', B: 'Baja — complementaria', O: 'Oportunista' };
const PRIO_CORTA = { A: 'Alta', M: 'Media', B: 'Baja', O: 'Oportunista' };
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ---- Validar la lista maestra
const errores = [];
const claves = new Set();
photos.forEach((p) => {
  if (claves.has(p.k)) errores.push('Clave duplicada: ' + p.k);
  claves.add(p.k);
  if (!SECCIONES[p.sec]) errores.push(p.c + ' sección inexistente: ' + p.sec);
  p.usos.forEach((u) => { if (!SECCIONES[u]) errores.push(p.c + ' uso inexistente: ' + u); });
  if (!TIPOS[p.tipo]) errores.push(p.c + ' tipo inválido: ' + p.tipo);
  if (!ESTADOS[p.est]) errores.push(p.c + ' estado inválido: ' + p.est);
  if (!PRIO[p.p]) errores.push(p.c + ' prioridad inválida: ' + p.p);
  p.ang = ANG_TIPO[p.tipo];
  p.ok = fs.existsSync(path.join(FOTOS, p.d, p.f));
});
// Referencias desde los módulos del prototipo
const refs = [];
H.componentViews.forEach((v) => refs.push(['vista ' + v.id, v.foto]));
H.components.forEach((v) => refs.push(['componente ' + v.id, v.foto]));
H.defects.forEach((v) => refs.push(['defecto ' + v.id, v.foto]));
Object.keys(H.tutorials).forEach((tk) => H.tutorials[tk].pasos.forEach((s, i) => refs.push(['tutorial ' + tk + ' paso ' + (i + 1), s.foto])));
refs.forEach(([donde, k]) => { if (k && !claves.has(k)) errores.push('Referencia a foto inexistente en ' + donde + ': ' + k); });
// Archivos únicos
const nombres = new Set(); photos.forEach((p) => { if (nombres.has(p.f)) errores.push('Nombre de archivo duplicado: ' + p.f); nombres.add(p.f); });

if (errores.length) { console.error('ERRORES DE VALIDACIÓN:\n - ' + errores.join('\n - ')); process.exit(1); }

const secTitle = (id) => { const x = SECCIONES[id]; return x ? id + ' ' + x.s.t : id; };
const espacio = (p) => [p.sec].concat(p.usos).map(secTitle).join('; ');
const capDe = (p) => { const x = SECCIONES[p.sec]; return 'Cap. ' + x.cap.n + ' · ' + x.cap.titulo; };

// ---- 1. data/photos.js para el prototipo
fs.writeFileSync(path.join(APP, 'data', 'photos.js'),
  '/* GENERADO AUTOMÁTICAMENTE por _herramientas/generar.js (' + HOY + '). No editar a mano. */\n' +
  'var H2S = window.H2S = window.H2S || {};\nH2S.ESTADOS = ' + JSON.stringify(ESTADOS, null, 1) + ';\n' +
  'H2S.photoFolders = ' + JSON.stringify(CARPETAS.map((c) => ({ d: c.d, t: c.t }))) + ';\n' +
  'H2S.photos = [\n' + photos.map((p) => { const o = Object.assign({}, p); delete o.ok; delete o.src; return ' ' + JSON.stringify(o); }).join(',\n') + '\n];\n');

// ---- 2. Estructura de carpetas + checklist por carpeta
fs.mkdirSync(FOTOS, { recursive: true });
const conteo = (arr) => { const o = { A: 0, M: 0, B: 0, O: 0 }; arr.forEach((p) => o[p.p]++); return o; };
const AVISO_DERECHOS = 'Imágenes © Bambu Lab, tomadas de su wiki oficial (wiki.bambulab.com) para uso interno de capacitación, con atribución. Antes de distribuir el manual fuera de la institución, confirme los permisos de uso con Bambu Lab o con el área legal.';
CARPETAS.forEach((carp, ci) => {
  const dir = path.join(FOTOS, carp.d);
  fs.mkdirSync(dir, { recursive: true });
  const ps = photos.filter((p) => p.d === carp.d);
  let md = '# Imágenes de la carpeta ' + carp.d + '\n\n';
  md += '**Manual interactivo Bambu Lab H2S · División de Ingeniería** — ' + carp.t + '  \n';
  md += 'Generado: ' + HOY + ' · ' + VERSION + '\n\n';
  if (!ps.length) {
    md += 'Esta carpeta **no tiene imágenes propias** en la versión reducida de la lista. Los capítulos relacionados reutilizan imágenes de otras carpetas (vea `01_Documentos_Fase1/03_Lista_Maestra_Imagenes.html`).\n\n';
    md += 'Se conserva la carpeta para respetar la estructura acordada (01 a 25) y para agregar imágenes en el futuro.\n';
    fs.writeFileSync(path.join(dir, '00_CHECKLIST_' + carp.d + '.md'), md);
    return;
  }
  md += '**Total:** ' + ps.length + ' · en la carpeta: ' + ps.filter((p) => p.ok).length + ' · pendientes: ' + ps.filter((p) => !p.ok).length + '\n\n';
  md += '> ' + (ps.some((p) => p.src) ? AVISO_DERECHOS : 'Archivo institucional: solicitarlo al área correspondiente y guardarlo aquí con el nombre exacto.') + '\n\n';
  md += '| Revisada | Código | Nombre exacto del archivo | Estado | Origen |\n|:---:|---|---|---|---|\n';
  ps.forEach((p) => { md += '| ☐ | ' + p.c + ' | `' + p.f + '` | ' + (p.ok ? 'En la carpeta' : 'Pendiente') + ' | ' + (p.pag ? '[' + p.origen + '](' + p.pag + ')' : p.origen) + ' |\n'; });
  md += '\n---\n\n## Fichas\n\n';
  ps.forEach((p) => {
    md += '### ' + p.c + ' — ' + p.t + '\n\n';
    md += '- **Nombre del archivo:** `' + p.f + '`\n';
    md += '- **Capítulo:** ' + capDe(p) + '\n';
    md += '- **Tipo:** ' + TIPOS[p.tipo] + '\n';
    md += '- **Vista o ángulo:** ' + p.ang + '\n';
    md += '- **Contenido de la imagen:** ' + p.comp + '\n';
    md += '- **Estado de la impresora:** ' + ESTADOS[p.est] + '\n';
    md += '- **Finalidad:** ' + p.fin + '\n';
    md += '- **Prioridad:** ' + PRIO[p.p] + '\n';
    if (p.cond) md += '- **Condición:** ' + p.cond + '\n';
    md += '- **Espacio reservado en el manual:** ' + espacio(p) + '\n';
    if (p.pag) md += '- **Fuente:** ' + p.pag + '\n- **Archivo original:** ' + p.src + '\n';
    if (p.nota) md += '- **Aviso:** ' + p.nota + '\n';
    md += '\n';
  });
  fs.writeFileSync(path.join(dir, '00_CHECKLIST_' + carp.d + '.md'), md);
});

// ---- 3. Lista maestra CSV
fs.mkdirSync(DOCS, { recursive: true });
['03_Lista_Maestra_Fotografias.csv', '03_Lista_Maestra_Fotografias.html', '04_Checklist_Imprimible_Fotografias.html', '05_Guia_Toma_Fotografias.html', '05_Guia_Toma_Fotografias.md'].forEach((v) => fs.rmSync(path.join(DOCS, v), { force: true }));
const csvq = (v) => { const s = String(v == null ? '' : v); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
const csv = [['Código', 'Nombre del archivo', 'Carpeta', 'Título', 'Capítulo', 'Sección principal', 'Reutilizada en', 'Tipo', 'Vista o ángulo', 'Contenido de la imagen', 'Estado de la impresora', 'Finalidad', 'Prioridad', 'Condición', 'Aviso', 'Origen', 'Página de origen', 'Archivo original', 'En la carpeta', 'Revisada (S/N)', 'Observaciones']]
  .concat(photos.map((p) => [p.c, p.f, p.d, p.t, capDe(p), secTitle(p.sec), p.usos.map(secTitle).join('; '), TIPOS[p.tipo], p.ang, p.comp, ESTADOS[p.est], p.fin, PRIO_CORTA[p.p], p.cond, p.nota, p.origen, p.pag, p.src, p.ok ? 'Sí' : 'No', '', '']));
fs.writeFileSync(path.join(DOCS, '03_Lista_Maestra_Imagenes.csv'), '\ufeff' + csv.map((r) => r.map(csvq).join(',')).join('\r\n'));

// ---- Estilos compartidos de los documentos HTML
const CSS = `
:root{--blue:#0B4F8C;--green:#0B8F61;--ink:#1A1E23;--ink2:#48515C;--ink3:#6A737E;--line:#DADFE5;--soft:#F3F5F8;--amber:#B26A00}
*{box-sizing:border-box}body{margin:0;font:14px/1.5 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;color:var(--ink);background:#fff}
.wrap{max-width:1180px;margin:0 auto;padding:28px 24px 60px}
header.doc{border-bottom:3px solid var(--blue);padding-bottom:14px;margin-bottom:22px;display:flex;justify-content:space-between;gap:20px;align-items:flex-end;flex-wrap:wrap}
header.doc .logo{height:46px;width:auto;align-self:center;padding-right:16px;border-right:1px solid #d5dbe2}
header.doc .k{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--green);font-weight:700}
header.doc h1{margin:4px 0 2px;font-size:26px;color:var(--blue);letter-spacing:-.01em}
header.doc .m{color:var(--ink3);font-size:12.5px}
h2{color:var(--blue);font-size:19px;margin:30px 0 8px;padding-top:6px;border-top:1px solid var(--line)}
h3{font-size:15px;margin:18px 0 6px}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:8px 0 14px}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:var(--soft);font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--ink2)}
td.mono,.mono{font-family:Consolas,"Cascadia Mono",monospace;font-size:11.5px}
td.box{width:28px;text-align:center;font-size:16px}
.tag{display:inline-block;font-size:10.5px;font-weight:700;padding:1px 7px;border-radius:10px;margin-left:4px;white-space:nowrap}
.t-oficial{background:#E5F5EE;color:#077049}.t-verificar{background:#FFF4E0;color:#8a5200}.t-opcional{background:#EEF0F3;color:#48515C;border:1px dashed #9aa3ad}.t-ACP{background:#E8F1FA;color:#0B4F8C}
.p-A{color:#fff;background:var(--blue)}.p-M{background:#E8F1FA;color:var(--blue)}.p-B{background:#EEF0F3;color:#48515C}.p-O{background:#FFF4E0;color:#8a5200}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:12px;color:var(--ink2);background:var(--soft);padding:10px 14px;border-radius:10px;margin:10px 0 16px}
.note{background:#FFF8EC;border-left:4px solid var(--amber);padding:10px 14px;border-radius:6px;margin:12px 0;font-size:13px}
.ficha{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0;break-inside:avoid;page-break-inside:avoid}
.ficha h3{margin:0 0 6px;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.ficha dl{display:grid;grid-template-columns:200px 1fr;gap:3px 12px;margin:0;font-size:12.5px}
.ficha dt{color:var(--ink3);font-weight:600}.ficha dd{margin:0}
.part{background:var(--blue);color:#fff;padding:8px 14px;border-radius:8px;margin:28px 0 6px;font-weight:700;letter-spacing:.02em}
.chap{margin:14px 0 4px;font-size:16px}.chap b{color:var(--blue)}
ul.secs{margin:4px 0 10px 0;padding-left:18px}ul.secs li{margin:3px 0}ul.items{margin:2px 0 4px;padding-left:18px;color:var(--ink2);font-size:12.5px}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 18px}.stats div{background:var(--soft);border-radius:10px;padding:10px 14px;min-width:120px}.stats b{display:block;font-size:22px;color:var(--blue)}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}.toolbar button,.toolbar a{font:inherit;font-size:13px;padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:#fff;cursor:pointer;color:var(--ink);text-decoration:none}
@media print{.wrap{padding:0;max-width:none}.toolbar{display:none}h2{break-after:avoid}tr{break-inside:avoid}@page{size:letter landscape;margin:12mm}a{color:inherit;text-decoration:none}}
`;
const page = (titulo, sub, cuerpo, extraHead) => '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + esc(titulo) + '</title><style>' + CSS + (extraHead || '') + '</style></head><body><div class="wrap">' +
  '<header class="doc"><img class="logo" src="../02_Prototipo_Navegable/assets/img/logo-acp.png" alt="Canal de Panamá"><div style="flex:1;min-width:240px"><div class="k">Manual interactivo Bambu Lab H2S · División de Ingeniería</div><h1>' + esc(titulo) + '</h1><div class="m">' + esc(sub) + '</div></div><div class="m">Generado ' + HOY + ' · ' + VERSION + '</div></header>' +
  '<div class="toolbar"><button onclick="window.print()">Imprimir / guardar como PDF</button><a href="../00_LEEME.html">← Volver al inicio de la entrega</a></div>' + cuerpo + '</div></body></html>';
const tagify = (s) => esc(s).replace(/\[(oficial|verificar|opcional|ACP)\]/g, (m, t) => '<span class="tag t-' + t + '">' + ({ oficial: 'Oficial', verificar: 'Por verificar', opcional: 'Opcional', ACP: 'Sugerencia ACP' }[t]) + '</span>').replace(/\[verificar ([^\]]+)\]/g, '<span class="tag t-verificar">Por verificar: $1</span>');
const ESTADO_CORTO = { E0: 'No aplica', E1: 'Apagada y desconectada', E2: 'Apagada y fría', E3: 'Encendida en reposo', E4: 'Imprimiendo (desde fuera)', E5: 'Calentando: no tocar', E6: 'Fin de impresión', E7: 'Mantenimiento autorizado', E8: 'Reposo, cabezal al frente', E9: 'PC + impresora vinculada', E10: 'Solo PC' };

// ---- 4. Lista maestra HTML (fichas con miniatura)
const totales = conteo(photos);
const nOk = photos.filter((p) => p.ok).length;
const statsHtml = '<div class="stats"><div><b>' + photos.length + '</b>imágenes en total</div><div><b>' + photos.filter((p) => p.src).length + '</b>oficiales de Bambu Lab</div><div><b>' + nOk + '</b>ya en las carpetas</div><div><b>' + photos.filter((p) => !p.ok).length + '</b>pendientes</div><div><b>' + totales.A + '</b>prioridad alta</div><div><b>' + CARPETAS.length + '</b>carpetas</div></div>';
const thumb = (p) => p.ok ? '<a href="../BAMBULAB_H2S_MANUAL/' + p.d + '/' + p.f + '"><img class="th" src="../BAMBULAB_H2S_MANUAL/' + p.d + '/' + p.f + '" alt="' + esc(p.t) + '" loading="lazy"></a>' : '<div class="th none">Pendiente</div>';
let maestra = statsHtml + '<div class="note">' + esc(AVISO_DERECHOS) + '</div>';
maestra += '<div class="note">Cada imagen aparece <b>una sola vez</b> y se reutiliza en todas las secciones indicadas en «Espacio reservado». Todas se revisaron para confirmar que muestran la H2S (una sola boquilla). Las capturas genéricas de Bambu Studio y las piezas de referencia lo indican en su aviso.</div>';
CARPETAS.forEach((carp) => {
  const ps = photos.filter((p) => p.d === carp.d);
  maestra += '<h2>' + esc(carp.d) + ' <span class="m" style="font-weight:400;color:#6A737E;font-size:13px">· ' + esc(carp.t) + ' · ' + ps.length + '</span></h2>';
  if (!ps.length) maestra += '<p class="m" style="color:#6A737E">Sin imágenes propias en la versión reducida; los capítulos relacionados reutilizan imágenes de otras carpetas.</p>';
  ps.forEach((p) => {
    maestra += '<div class="ficha fx">' + thumb(p) + '<div><h3><span class="mono">' + p.c + '</span> ' + esc(p.t) + ' <span class="tag p-' + p.p + '">' + PRIO_CORTA[p.p] + '</span>' + (p.cond ? '<span class="tag t-opcional">Condicionada</span>' : '') + '</h3><dl>' +
      '<dt>Nombre del archivo</dt><dd class="mono">' + esc(p.f) + '</dd>' +
      '<dt>Capítulo</dt><dd>' + esc(capDe(p)) + '</dd>' +
      '<dt>Tipo</dt><dd>' + esc(TIPOS[p.tipo]) + '</dd>' +
      '<dt>Vista o ángulo</dt><dd>' + esc(p.ang) + '</dd>' +
      '<dt>Contenido de la imagen</dt><dd>' + esc(p.comp) + '</dd>' +
      '<dt>Estado de la impresora</dt><dd>' + esc(ESTADOS[p.est]) + '</dd>' +
      '<dt>Finalidad</dt><dd>' + esc(p.fin) + '</dd>' +
      (p.cond ? '<dt>Condición</dt><dd>' + esc(p.cond) + '</dd>' : '') +
      '<dt>Espacio reservado</dt><dd>' + esc(espacio(p)) + '</dd>' +
      '<dt>Origen</dt><dd>' + (p.pag ? '<a href="' + esc(p.pag) + '">' + esc(p.origen) + ' · ' + esc(p.pag.replace('https://wiki.bambulab.com/en/', '')) + '</a>' : esc(p.origen)) + '</dd>' +
      (p.nota ? '<dt>Aviso</dt><dd>' + esc(p.nota) + '</dd>' : '') + '</dl></div></div>';
  });
});
const CSS_FX = '.fx{display:grid;grid-template-columns:240px 1fr;gap:14px;align-items:start}.th{width:240px;height:150px;object-fit:contain;background:#F3F5F8;border:1px solid #DADFE5;border-radius:8px;display:flex;align-items:center;justify-content:center;color:#6A737E;font-size:12px}@media (max-width:700px){.fx{grid-template-columns:1fr}.th{width:100%}}@media print{.th{width:200px;height:125px}}';
fs.writeFileSync(path.join(DOCS, '03_Lista_Maestra_Imagenes.html'), page('Lista maestra de imágenes', 'Ficha de cada imagen con miniatura: código, archivo, capítulo, tipo, vista, contenido, estado, finalidad, prioridad, espacio reservado y fuente.', maestra, CSS_FX));

// ---- 5. Checklist imprimible de revisión
let chk = statsHtml + '<div class="note">Use esta lista para revisar y aprobar cada imagen antes de la Fase 2: que se vea bien, que corresponda al texto del manual y que coincida con la impresora instalada (variante y accesorios). Marque «N/A» si un elemento no aplica a la configuración de la ACP.</div>';
CARPETAS.forEach((carp) => {
  const ps = photos.filter((p) => p.d === carp.d);
  if (!ps.length) return;
  chk += '<h2>' + esc(carp.d) + ' <span style="font-weight:400;color:#6A737E;font-size:13px">· ' + ps.length + ' imágenes</span></h2><table><thead><tr><th>Revisada</th><th>Código</th><th>Nombre exacto del archivo</th><th>Qué muestra</th><th>En carpeta</th><th>Origen</th><th>Aprobada</th><th style="width:22%">Observaciones</th></tr></thead><tbody>';
  ps.forEach((p) => {
    chk += '<tr><td class="box">☐</td><td class="mono">' + p.c + '</td><td class="mono">' + esc(p.f) + '</td><td>' + esc(p.comp) + (p.cond ? ' <i>(' + esc(p.cond) + ')</i>' : '') + '</td><td>' + (p.ok ? '✔' : '—') + '</td><td>' + esc(p.origen) + '</td><td class="box">☐</td><td></td></tr>';
  });
  chk += '</tbody></table>';
});
fs.writeFileSync(path.join(DOCS, '04_Checklist_Imprimible_Imagenes.html'), page('Checklist imprimible de imágenes', 'Revisión y aprobación de cada imagen, agrupada por carpeta. Imprimir en tamaño carta horizontal.', chk));

// ---- 6. Índice completo (Markdown y HTML)
const TAGTXT = { oficial: 'Oficial', verificar: 'Por verificar', opcional: 'Opcional', ACP: 'Sugerencia ACP' };
let imd = '# Índice completo del manual — Bambu Lab H2S\n\nManual interactivo de uso, operación, calibración, mantenimiento y diagnóstico · División de Ingeniería  \nGenerado: ' + HOY + ' · ' + VERSION + '\n\n';
imd += 'Etiquetas: **[Oficial]** documentado por Bambu Lab · **[Por verificar]** confirmar en el equipo · **[Opcional]** accesorio o función opcional · **[Sugerencia ACP]** recomendación institucional.\n\n';
let ihtml = '<div class="legend"><span><span class="tag t-oficial">Oficial</span> documentado por Bambu Lab</span><span><span class="tag t-verificar">Por verificar</span> confirmar en el equipo</span><span><span class="tag t-opcional">Opcional</span> accesorio o función opcional</span><span><span class="tag t-ACP">Sugerencia ACP</span> recomendación institucional</span></div>';
const nSec = H.chapters.reduce((a, c) => a + c.secciones.length, 0);
ihtml += '<div class="stats"><div><b>' + H.parts.length + '</b>partes</div><div><b>' + H.chapters.length + '</b>capítulos</div><div><b>' + nSec + '</b>secciones</div><div><b>' + photos.length + '</b>imágenes</div></div>';
H.parts.forEach((pt) => {
  imd += '\n## Parte ' + pt.id + ' · ' + pt.titulo + '\n';
  ihtml += '<div class="part">Parte ' + pt.id + ' · ' + esc(pt.titulo) + '</div>';
  pt.caps.forEach((n) => {
    const c = H.chapters.find((x) => x.n === n);
    const fotosCap = photos.filter((p) => parseInt(p.sec, 10) === n || p.usos.some((u) => parseInt(u, 10) === n)).length;
    imd += '\n### Capítulo ' + c.n + '. ' + c.titulo + '\n_' + c.resumen + '_ · Nivel: ' + c.nivel + ' · Imágenes: ' + fotosCap + '\n\n';
    ihtml += '<div class="chap"><b>Capítulo ' + c.n + '.</b> ' + esc(c.titulo) + ' <span class="m" style="color:#6A737E;font-size:12px">· Nivel ' + esc(c.nivel) + ' · ' + fotosCap + ' imágenes</span></div><div class="m" style="color:#48515C;font-size:12.5px">' + esc(c.resumen) + '</div><ul class="secs">';
    c.secciones.forEach((s) => {
      imd += '- **' + s.id + ' ' + s.t + '**\n' + (s.items || []).map((it) => '  - ' + it.replace(/\[(oficial|verificar|opcional|ACP)\]/g, (m, t) => '[' + TAGTXT[t] + ']')).join('\n') + '\n';
      ihtml += '<li><b>' + s.id + '</b> ' + esc(s.t) + '<ul class="items">' + (s.items || []).map((it) => '<li>' + tagify(it) + '</li>').join('') + '</ul></li>';
    });
    ihtml += '</ul>';
  });
});
fs.writeFileSync(path.join(DOCS, '01_Indice_Completo_Manual.md'), imd);
fs.writeFileSync(path.join(DOCS, '01_Indice_Completo_Manual.html'), page('Índice completo del manual', 'Organización en partes, capítulos y subcapítulos, con el contenido previsto de cada sección.', ihtml));

// ---- 7. Datos técnicos por verificar
const vcsv = [['ID', 'Categoría', 'Dato a confirmar', 'Referencia de fuentes oficiales', 'Cómo verificarlo', 'Capítulos', 'Valor observado', 'Verificado (S/N)', 'Fecha', 'Responsable']]
  .concat(H.verify.map((v) => [v.id, v.cat, v.dato, v.ref, v.como, v.caps, '', '', '', '']));
fs.writeFileSync(path.join(DOCS, '06_Datos_Tecnicos_Por_Verificar.csv'), '\ufeff' + vcsv.map((r) => r.map(csvq).join(',')).join('\r\n'));
let vh = '<div class="note">Complete esta lista con la impresora a la vista o con el área responsable de cada dato. También puede llenarla en el prototipo (sección «Datos por verificar»), que guarda los valores y permite exportarlos.</div>';
const cats = [...new Set(H.verify.map((v) => v.cat))];
cats.forEach((cat) => {
  vh += '<h2>' + esc(cat) + '</h2><table><thead><tr><th>✓</th><th>ID</th><th>Dato a confirmar</th><th>Referencia oficial</th><th>Cómo verificarlo</th><th>Cap.</th><th style="width:22%">Valor observado</th></tr></thead><tbody>';
  H.verify.filter((v) => v.cat === cat).forEach((v) => { vh += '<tr><td class="box">☐</td><td class="mono">' + v.id + '</td><td><b>' + esc(v.dato) + '</b></td><td>' + esc(v.ref) + '</td><td>' + esc(v.como) + '</td><td class="mono">' + esc(v.caps) + '</td><td></td></tr>'; });
  vh += '</tbody></table>';
});
fs.writeFileSync(path.join(DOCS, '06_Datos_Tecnicos_Por_Verificar.html'), page('Datos técnicos por verificar', H.verify.length + ' datos que deben confirmarse en la impresora, en el software instalado o con las áreas institucionales.', vh));

// ---- 8. Documentos complementarios (bocetos, guía de fotografías, LEEME)
require('./docs_complementarios.js')({ page, esc, H, photos, CARPETAS, ESTADOS, ANGULOS, DOCS, ROOT, HOY, VERSION, totales, TIPOS, AVISO_DERECHOS });

// ---- Resumen
const porTipo = {}; photos.forEach((p) => { porTipo[p.tipo] = (porTipo[p.tipo] || 0) + 1; });
console.log('OK · ' + photos.length + ' imágenes en ' + CARPETAS.length + ' carpetas · en carpeta: ' + nOk + ' · pendientes: ' + (photos.filter((p) => !p.ok).map((p) => p.c).join(', ') || 'ninguna') + ' · A:' + totales.A + ' M:' + totales.M + ' B:' + totales.B + ' · condicionadas: ' + photos.filter((p) => p.cond).length);
console.log('Por tipo: ' + Object.keys(porTipo).map((k) => k + '=' + porTipo[k]).join(' '));
console.log('Capítulos: ' + H.chapters.length + ' · Secciones: ' + nSec + ' · Datos por verificar: ' + H.verify.length);
