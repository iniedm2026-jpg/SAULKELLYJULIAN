// Genera los documentos complementarios a partir de los datos del manual:
//  01_Documentos/01–08, 04_Videos_y_QR/, 06_Fuentes_y_Referencias/ y los PDF imprimibles de 05_PDF
//  (calendario de mantenimiento, listas de operación y formato de bitácora).
// Uso: node construir_documentos.mjs        (requiere haber ejecutado construir_imagenes.mjs)
import { readFileSync, readdirSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import vm from 'node:vm';

const AQUI = dirname(fileURLToPath(import.meta.url));
const RAIZ = join(AQUI, '..');
const APP = join(RAIZ, '02_Manual_Interactivo');
const DATA = join(APP, 'data');
const DOCS = join(RAIZ, '01_Documentos');
const VQR = join(RAIZ, '04_Videos_y_QR');
const PDF = join(RAIZ, '05_PDF');
const REFS = join(RAIZ, '06_Fuentes_y_Referencias');
for (const d of [DOCS, VQR, join(VQR, 'qr'), PDF, REFS, join(AQUI, 'pdf_complementos')]) mkdirSync(d, { recursive: true });

/* ---------- Datos ---------- */
const ctx = { console }; ctx.window = ctx; vm.createContext(ctx);
const archivos = ['_base.js', ...readdirSync(DATA).filter((f) => f.endsWith('.js') && f !== '_base.js').sort(), ...readdirSync(join(DATA, 'caps')).filter((f) => f.endsWith('.js')).sort().map((f) => 'caps/' + f)];
for (const f of archivos) vm.runInContext(readFileSync(join(DATA, f), 'utf8'), ctx, { filename: f });
const M = ctx.MDX;
const caps = [...M.caps].sort((a, b) => a.n - b.n);
const capById = Object.fromEntries(caps.map((c) => [c.id, c]));
const fotos = M.fotos || [];
const fotoK = Object.fromEntries(fotos.map((p) => [p.k, p]));
const imgInfo = existsSync(join(AQUI, 'salida', 'imagenes.json')) ? JSON.parse(readFileSync(join(AQUI, 'salida', 'imagenes.json'), 'utf8')) : [];
const imgByC = Object.fromEntries(imgInfo.map((i) => [i.c, i]));
const FECHA = M.fecha || '2026-12-03';
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const fmtF = (s) => { const [a, m, d] = String(s).split('-'); return `${+d} de ${MESES[+m - 1]} de ${a}`; };

/* ---------- Utilidades ---------- */
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const TAGS = { MODIX: ['MODIX', 'red'], DUET: ['DUET3D', 'blue'], COMP: ['COMPONENTE', 'gray'], ACP: ['ACP PROPUESTA', 'green'], OPC: ['OPCIONAL', 'purple'], VERIFICAR: ['POR VERIFICAR', 'amber'], TEC: ['TÉCNICO', 'orange'], SIM: ['SIMULACIÓN', 'gray'], ILUS: ['ILUSTRACIÓN', 'gray'] };
const tag = (k) => (TAGS[k] ? `<span class="tg ${TAGS[k][1]}">${TAGS[k][0]}</span>` : '');
const md = (s) => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
  .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>').replace(/\[([^\]]+)\]\(#\/[^)]*\)/g, '$1')
  .replace(/\{(MODIX|DUET|COMP|ACP|OPC|VERIFICAR|TEC|SIM|ILUS)\}/g, (m, k) => tag(k));
const plain = (s) => String(s ?? '').replace(/\*\*|`/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\{(MODIX|DUET|COMP|ACP|OPC|VERIFICAR|TEC|SIM|ILUS)\}/g, (m, k) => '[' + TAGS[k][0] + ']');
const csv = (rows) => '\uFEFF' + rows.map((r) => r.map((c) => { const s = String(c ?? ''); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(',')).join('\r\n') + '\r\n';
const LOGOS = (pre) => `<div class="logos"><span class="chip"><img src="${pre}02_Manual_Interactivo/assets/img/logos/logo-modix.png" alt="Modix" height="30"></span><img src="${pre}02_Manual_Interactivo/assets/img/logos/logo-acp.png" alt="Autoridad del Canal de Panamá" height="30"><span class="div"><b>División de Ingeniería</b><br>Material de consulta interna</span></div>`;
const CSS = `:root{--brand:#C00000;--brand2:#95151E;--ink:#1B1D21;--muted:#5F6670;--line:#DADDE2;--alt:#F4F4F5;--graphite:#24272B;--ok:#1B7F3B;--amber:#B88600;--info:#1565C0}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;background:#fff;color:var(--ink);font:14px/1.5 "Segoe UI",system-ui,-apple-system,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:24px 20px 60px}a{color:var(--info)}h1{font-size:1.8rem;margin:14px 0 4px;line-height:1.2}h1 .r{color:var(--brand)}h2{color:var(--brand);border-bottom:2px solid var(--brand);padding-bottom:4px;margin:28px 0 10px;font-size:1.25rem}h3{color:var(--brand2);margin:18px 0 6px;font-size:1.05rem}
.logos{display:flex;align-items:center;gap:16px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:12px}.logos .chip{background:#fff;border:1px solid var(--line);border-radius:6px;padding:3px 7px;display:inline-flex}.logos img{display:block;height:30px;width:auto}.logos .div{border-left:1px solid var(--line);padding-left:14px;font-size:.82rem;color:var(--muted);line-height:1.3}.logos .div b{color:var(--ink)}
.lead{color:var(--muted);max-width:900px}.meta{font-size:.82rem;color:var(--muted)}
table{width:100%;border-collapse:collapse;margin:8px 0 18px;font-size:.86rem}th{background:var(--graphite);color:#fff;text-align:left;padding:7px 8px;font-weight:600;vertical-align:bottom;position:sticky;top:0}td{padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}tbody tr:nth-child(even) td{background:var(--alt)}tr{break-inside:avoid}
.tbl-wrap{overflow-x:auto}code{font-family:Consolas,monospace;background:#F1F1F3;border-radius:4px;padding:0 4px;font-size:.9em}
.tg{display:inline-block;font:700 .66rem/1 "Segoe UI",sans-serif;letter-spacing:.03em;padding:3px 5px 2px;border-radius:4px;vertical-align:1px;white-space:nowrap}.tg.red{background:#FBE9EA;color:#95151E}.tg.blue{background:#E6EEF9;color:#1565C0}.tg.gray{background:#ECEDEF;color:#4A4F57}.tg.green{background:#E6F3EA;color:#1B7F3B}.tg.purple{background:#EFE8F8;color:#6A3FB5}.tg.amber{background:#FFF4CF;color:#7A5A00;border:1px solid #E9C66A}.tg.orange{background:#FDEBDD;color:#A84300}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}.card{border:1px solid var(--line);border-radius:10px;padding:12px;break-inside:avoid;background:#fff}
.kpis{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}.kpi{border:1px solid var(--line);border-top:3px solid var(--brand);border-radius:8px;padding:8px 14px;min-width:120px}.kpi b{display:block;font-size:1.4rem}.kpi small{color:var(--muted)}
.thumb{width:92px;height:64px;object-fit:cover;border-radius:5px;border:1px solid var(--line);background:#fff;display:block}
.no-print{}.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.toolbar input{flex:1;min-width:220px;padding:7px 10px;border:1px solid var(--line);border-radius:6px;font:inherit}.btn{border:1px solid var(--line);background:#fff;border-radius:6px;padding:7px 12px;font:inherit;cursor:pointer}.btn:hover{border-color:var(--brand)}
.foot{margin-top:30px;border-top:1px solid var(--line);padding-top:10px;font-size:.78rem;color:var(--muted)}
input[type=checkbox]{width:16px;height:16px;accent-color:var(--ok)}
@media print{.no-print{display:none!important}body{font-size:11px}.wrap{max-width:none;padding:0}th{position:static}a{color:inherit;text-decoration:none}}
@media (max-width:640px){.wrap{padding:14px 12px 40px}h1{font-size:1.4rem}}`;
const pagina = (titulo, cuerpo, pre = '../', extraJs = '') => `<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>${esc(titulo)} · Manual Modix BIG-Meter V4</title><link rel="icon" type="image/png" href="${pre}02_Manual_Interactivo/assets/img/logos/favicon-modix-32.png"><style>${CSS}</style></head>
<body><div class="wrap">${LOGOS(pre)}${cuerpo}
<div class="foot">Manual interactivo Modix BIG-Meter V4 · versión ${esc(M.version)} · ${fmtF(FECHA)} · División de Ingeniería, Autoridad del Canal de Panamá. Documento generado automáticamente a partir de los datos del manual (<code>_herramientas/construir_documentos.mjs</code>). Material de consulta interna; no es una publicación aprobada oficialmente por la ACP ni por Modix.</div></div>${extraJs}</body></html>`;
const filtroJs = (sel) => `<script>(function(){var q=document.getElementById('q');if(!q)return;q.addEventListener('input',function(){var v=q.value.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');document.querySelectorAll('${sel}').forEach(function(r){var t=r.textContent.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');r.style.display=t.indexOf(v)>=0?'':'none';});});})();</script>`;
const checksJs = (pref) => `<script>(function(){function g(k){try{return localStorage.getItem('${pref}'+k)}catch(e){return null}}function s(k,v){try{localStorage.setItem('${pref}'+k,v)}catch(e){}}document.querySelectorAll('[data-ck]').forEach(function(c){var k=c.getAttribute('data-ck');if(c.type==='checkbox'){c.checked=g(k)==='1';c.addEventListener('change',function(){s(k,c.checked?'1':'0')})}else{c.value=g(k)||'';c.addEventListener('change',function(){s(k,c.value)})}});})();</script>`;
const escribir = (p, s) => { writeFileSync(p, s, 'utf8'); };

/* ---------- Recolección de pendientes e índices ---------- */
const pendientes = [];
for (const c of caps) for (const s of c.secs || []) for (const b of s.b || []) if (b[0] === 'pendiente') pendientes.push({ tipo: 'Capítulo', donde: `Cap. ${c.n} · ${s.t}`, ruta: `#/cap/${c.id}/${s.id}`, que: plain(b[1]), carpeta: '' });
for (const g of M.guias) (g.pasos || []).forEach((p, i) => { if (!p.img) pendientes.push({ tipo: 'Guía (paso sin imagen)', donde: `${g.t} · paso ${i + 1}`, ruta: `#/guia/${g.id}`, que: plain(p.t), carpeta: '30_Guias_Paso_a_Paso' }); });
for (const d of M.defectos) if (!d.img) pendientes.push({ tipo: 'Defecto (solo ilustración)', donde: d.t, ruta: `#/defectos?d=${d.id}`, que: 'Fotografía real de una pieza con este defecto, cuando ocurra de forma natural', carpeta: '21_Defectos_Impresion' });
for (const c of M.comps) if (!c.img) pendientes.push({ tipo: 'Componente sin foto propia', donde: c.n, ruta: `#/componentes?c=${c.id}`, que: 'Fotografía del componente instalado en el equipo de la ACP', carpeta: '03_Componentes' });
for (const h of M.herramientas) if (!h.img) pendientes.push({ tipo: 'Herramienta sin foto', donde: h.n, ruta: `#/herramientas-galeria?h=${h.id}`, que: 'Fotografía de la herramienta del inventario institucional', carpeta: '22_Herramientas' });
const nPasos = M.guias.reduce((a, g) => a + (g.pasos || []).length, 0);
const nProcCaps = caps.reduce((a, c) => a + c.secs.reduce((b, s) => b + (s.b || []).filter((x) => x[0] === 'pasos').length, 0), 0);
const nSecs = caps.reduce((a, c) => a + c.secs.length, 0);

/* ---------- 01 Índice completo ---------- */
{
  const PARTES = [['I', 'Conoce tu Modix', ['intro', 'seguridad', 'especificaciones']], ['II', 'Instalación y puesta en marcha', ['ensamblaje', 'encendido', 'pantalla', 'dwc', 'red']], ['III', 'Materiales y filamento', ['materiales', 'filamento']], ['IV', 'Calibración', ['bltouch', 'calibracion', 'idex', 'modos-idex', 'cama']], ['V', 'Laminado e impresión', ['laminador', 'laminado', 'primera-impresion', 'monitoreo', 'calidad']], ['VI', 'Mantenimiento', ['mant-plan', 'mant-extrusores', 'mant-hotends', 'mant-guias', 'mant-husillos', 'mant-correas', 'mant-sensores', 'mant-electronica', 'mant-estructura']], ['VII', 'Diagnóstico', ['finales', 'resolucion']], ['VIII', 'Referencia técnica', ['gcode', 'archivos', 'firmware', 'herramientas']]].map((p) => ({ t: 'Parte ' + p[0] + ' · ' + p[1], n: p[1], ids: p[2] }));
  let h = `<h1>Índice completo del <span class="r">Manual Modix BIG-Meter V4</span></h1><p class="lead">${caps.length} capítulos, ${nSecs} secciones, ${M.guias.length} guías paso a paso (${nPasos} pasos), ${M.diags.length} árboles de diagnóstico, ${M.gcodes.length} comandos, ${M.comps.length} componentes, ${M.mants.length} actividades de mantenimiento, ${M.videos.length} videos y ${fotos.length} imágenes catalogadas. Abra el manual con <code>02_Manual_Interactivo/Manual-Modix-BigMeter-V4.html</code>; cada entrada indica su ruta interna.</p>`;
  h += `<div class="toolbar no-print"><input id="q" placeholder="Filtrar el índice…" aria-label="Filtrar"><button class="btn" onclick="print()">Imprimir</button></div>`;
  const parteDe = (id) => PARTES.find((p) => p.ids.includes(id));
  let ultimaParte = null;
  for (const c of caps) {
    const p = parteDe(c.id); if (p && p !== ultimaParte) { h += `<h2>${esc(p.t || p.n || '')}</h2>`; ultimaParte = p; }
    h += `<div class="ent"><h3>${c.n}. ${esc(c.t)} <span class="meta">· <code>#/cap/${esc(c.id)}</code></span></h3><p class="meta">${esc(plain(c.resumen))}</p><ol>${c.secs.map((s) => `<li>${esc(s.t)} <span class="meta"><code>#/cap/${esc(c.id)}/${esc(s.id)}</code>${s.aut === 'TECNICO' ? ' ' + tag('TEC') : ''}</span></li>`).join('')}</ol></div>`;
  }
  h += `<h2>Guías paso a paso</h2><div class="tbl-wrap"><table><thead><tr><th>Guía</th><th>Capítulo</th><th>Nivel</th><th>Autorización</th><th>Pasos</th><th>Ruta</th></tr></thead><tbody>${M.guias.map((g) => `<tr class="ent"><td><b>${esc(g.t)}</b></td><td>${capById[g.cap] ? capById[g.cap].n + '. ' + esc(capById[g.cap].t) : '—'}</td><td>${esc(g.nivel || '')}</td><td>${g.aut === 'TECNICO' ? 'Técnico autorizado' : 'Operador'}</td><td>${(g.pasos || []).length}</td><td><code>#/guia/${esc(g.id)}</code></td></tr>`).join('')}</tbody></table></div>`;
  h += `<h2>Diagnóstico interactivo</h2><div class="tbl-wrap"><table><thead><tr><th>Problema</th><th>Categoría</th><th>Ruta</th></tr></thead><tbody>${M.diags.map((d) => `<tr class="ent"><td>${esc(d.t)}</td><td>${esc(d.cat)}</td><td><code>#/diagnostico/${esc(d.id)}</code></td></tr>`).join('')}</tbody></table></div>`;
  h += `<h2>Biblioteca de comandos</h2><div class="tbl-wrap"><table><thead><tr><th>Comando</th><th>Nombre</th><th>Categoría</th><th>Riesgo</th><th>Autorización</th></tr></thead><tbody>${M.gcodes.map((g) => `<tr class="ent"><td><code>${esc(g.c)}</code></td><td>${esc(g.n)}</td><td>${esc(g.cat)}</td><td>${esc(g.riesgo)}</td><td>${g.aut === 'TECNICO' ? 'Técnico' : 'Operador'}</td></tr>`).join('')}</tbody></table></div>`;
  h += `<h2>Módulos y herramientas del manual</h2><div class="tbl-wrap"><table><thead><tr><th>Módulo</th><th>Ruta</th><th>Contenido</th></tr></thead><tbody>${[
    ['Visor de componentes', '#/componentes', `${M.comps.length} componentes en ${(M.vistasComp || []).length} vistas`], ['Calendario de mantenimiento', '#/calendario', `${M.mants.length} actividades`], ['Bitácora de mantenimiento', '#/bitacora', 'Registro local con exportación CSV/JSON'],
    ['Datos por verificar', '#/verificar', `${M.vers.length} datos en 7 categorías`], ['Comparador de materiales', '#/materiales', `${M.materiales.length} materiales`], ['Galería de defectos', '#/defectos', `${M.defectos.length} defectos`],
    ['Herramientas y repuestos', '#/herramientas-galeria', `${M.herramientas.length} fichas`], ['Listas de verificación', '#/checklists', `${M.checklists.length} listas`], ['Videoteca', '#/videos', `${M.videos.length} videos con QR`],
    ['Fotografías', '#/fotos', `${fotos.length} imágenes con ficha`], ['Asistente local', '#/asistente', 'Responde solo con el contenido del manual'], ['Referencias', '#/referencias', 'Fuentes por categoría']].map((r) => `<tr class="ent"><td>${r[0]}</td><td><code>${r[1]}</code></td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div>`;
  escribir(join(DOCS, '01_Indice_Completo_Manual.html'), pagina('Índice completo', h, '../', filtroJs('.ent')));
}

/* ---------- 02 Lista maestra de imágenes ---------- */
{
  const rows = [['Código', 'Clave', 'Título', 'Carpeta', 'Archivo maestro', 'Archivo web', 'Ancho web', 'Alto web', 'Fuente', 'Página de origen', 'URL de la imagen', 'Archivo original', 'Autor', 'Fecha de consulta', 'Derechos de uso', 'Estado', 'Capítulos', 'Usos']];
  for (const p of fotos) { const i = imgByC[p.c] || {}; rows.push([p.c, p.k, p.t, p.d, i.mf || '', p.f, p.w, p.h, p.fuente_txt, p.pag, p.url, i.orig || '', p.autor, p.fecha, p.der, p.est, (p.caps || []).join('; '), (p.usos || []).map((u) => u.t).join(' | ')]); }
  escribir(join(DOCS, '02_Lista_Maestra_Imagenes.csv'), csv(rows));
  const nVer = fotos.filter((p) => p.est === 'Verificada').length;
  let h = `<h1>Lista maestra de imágenes</h1><p class="lead">${fotos.length} imágenes oficiales de Modix catalogadas con código <code>MDX-###</code>, fuente, página de origen, fecha de consulta, derechos y usos. Las copias maestras (≤1600 px) están en <code>03_Imagenes_Modix/</code> y las copias web (≤1200 px) en <code>02_Manual_Interactivo/assets/img/fotos/</code>. También disponible como <a href="02_Lista_Maestra_Imagenes.csv">CSV</a>.</p>
  <div class="kpis"><div class="kpi"><b>${fotos.length}</b><small>Imágenes catalogadas</small></div><div class="kpi"><b>${nVer}</b><small>Fuente V4 verificada</small></div><div class="kpi"><b>${fotos.length - nVer}</b><small>Referenciales (página general)</small></div><div class="kpi"><b>${pendientes.filter((x) => x.tipo === 'Capítulo').length}</b><small>Fotos institucionales pendientes</small></div></div>
  <p class="meta">Derechos: © Modix Modular Technologies Ltd. Imágenes del centro de soporte (área de clientes, acceso autorizado) y del sitio web de Modix, usadas con fines internos de capacitación. Antes de publicar el manual en un sitio público, confirme la autorización de Modix o publique en un repositorio privado.</p>
  <div class="toolbar no-print"><input id="q" placeholder="Filtrar por código, título, carpeta o capítulo…" aria-label="Filtrar"><button class="btn" onclick="print()">Imprimir</button></div>
  <div class="tbl-wrap"><table><thead><tr><th>Imagen</th><th>Código</th><th>Título y usos</th><th>Carpeta / archivo maestro</th><th>Fuente</th><th>Estado</th></tr></thead><tbody>${fotos.map((p) => { const i = imgByC[p.c] || {}; return `<tr class="ent"><td><a href="../02_Manual_Interactivo/assets/img/fotos/${esc(p.f)}" target="_blank"><img class="thumb" src="../02_Manual_Interactivo/assets/img/fotos/${esc(p.f)}" alt="" loading="lazy"></a></td><td><b>${esc(p.c)}</b><br><span class="meta">${esc(p.k)} · ${p.w}×${p.h}</span></td><td>${esc(p.t)}<br><span class="meta">${esc((p.caps || []).join(', '))}${(p.usos || []).length ? ' · ' + (p.usos || []).slice(0, 3).map((u) => esc(u.t)).join(' · ') + ((p.usos || []).length > 3 ? ' …' : '') : ''}</span></td><td><span class="meta">${esc(p.d)}/</span><br>${esc(i.mf || '')}</td><td><a href="${esc(p.pag)}" target="_blank" rel="noopener noreferrer">${esc(p.fuente_txt)}</a><br><span class="meta">Consultado: ${fmtF(p.fecha)}</span></td><td>${p.est === 'Verificada' ? tag('MODIX') + ' Verificada' : '<span class="tg amber">REFERENCIAL</span><br><span class="meta">' + esc(p.est) + '</span>'}</td></tr>`; }).join('')}</tbody></table></div>`;
  escribir(join(DOCS, '02_Lista_Maestra_Imagenes.html'), pagina('Lista maestra de imágenes', h, '../', filtroJs('.ent')));
}

/* ---------- 03 Checklist de fotografías institucionales ---------- */
{
  const grupos = [...new Set(pendientes.map((p) => p.tipo))];
  let h = `<h1>Checklist de fotografías institucionales</h1><p class="lead">Fotografías que deben tomarse en el equipo de la ACP para reemplazar los marcadores «Fotografía institucional pendiente» o completar pasos sin imagen. Marque cada foto tomada y anote la fecha, el responsable y el nombre del archivo; los datos se guardan en este navegador. Guarde las fotos en la carpeta indicada de <code>03_Imagenes_Modix/</code> y registre su uso en el manual (ver <code>04_Guia_Imagenes_y_Fuentes.md</code>).</p>
  <div class="kpis">${grupos.map((g) => `<div class="kpi"><b>${pendientes.filter((p) => p.tipo === g).length}</b><small>${esc(g)}</small></div>`).join('')}</div>
  <p class="meta"><b>Reglas:</b> fotografiar con el equipo apagado y frío salvo que el procedimiento indique lo contrario; no abrir cubiertas eléctricas para fotografiar; no mostrar pantallas con datos de red (IP, SSID), etiquetas de activos, personas identificables ni documentos internos; no usar imágenes generadas por IA para piezas reales, conexiones o procedimientos.</p>
  <div class="toolbar no-print"><input id="q" placeholder="Filtrar…" aria-label="Filtrar"><button class="btn" onclick="print()">Imprimir</button></div>`;
  for (const g of grupos) {
    h += `<h2>${esc(g)}</h2><div class="tbl-wrap"><table><thead><tr><th style="width:34px">✓</th><th>Dónde</th><th>Qué fotografiar</th><th>Carpeta sugerida</th><th style="width:120px">Fecha</th><th style="width:140px">Responsable</th><th style="width:160px">Archivo</th></tr></thead><tbody>${pendientes.filter((p) => p.tipo === g).map((p, i) => { const k = (p.ruta + '|' + p.que).replace(/[^\w|#/?=-]/g, '').slice(0, 90); return `<tr class="ent"><td><input type="checkbox" data-ck="${esc(k)}.ok" aria-label="Tomada"></td><td>${esc(p.donde)}<br><span class="meta"><code>${esc(p.ruta)}</code></span></td><td>${esc(p.que)}</td><td>${esc(p.carpeta || 'según capítulo')}</td><td><input data-ck="${esc(k)}.f" type="date" style="width:100%"></td><td><input data-ck="${esc(k)}.r" style="width:100%"></td><td><input data-ck="${esc(k)}.a" style="width:100%"></td></tr>`; }).join('')}</tbody></table></div>`;
  }
  escribir(join(DOCS, '03_Checklist_Imagenes.html'), pagina('Checklist de fotografías', h, '../', filtroJs('.ent') + checksJs('mdxdoc.fotos.')));
}

/* ---------- 05 Datos técnicos por verificar ---------- */
escribir(join(DOCS, '05_Datos_Tecnicos_Por_Verificar.csv'), csv([['Id', 'Dato', 'Categoría', 'Lo que dice la documentación', 'Cómo verificarlo en el equipo', 'Capítulo', 'Revisado (fecha)', 'Valor encontrado', 'Responsable', 'Observaciones'],
  ...M.vers.map((v) => [v.id, v.dato, v.cat, plain(v.doc), plain(v.como), capById[v.cap] ? capById[v.cap].n + '. ' + capById[v.cap].t : (v.cap || ''), '', '', '', ''])]));

/* ---------- Videos: QR, tarjetas y lista ---------- */
const qrCtx = { window: {} }; qrCtx.window.window = qrCtx.window; vm.createContext(qrCtx);
vm.runInContext(readFileSync(join(APP, 'assets', 'js', 'vendor', 'qrcode.js'), 'utf8') + ';window.qrcode=qrcode;', qrCtx);
const qrSvg = (txt) => { const q = qrCtx.window.qrcode(0, 'M'); q.addData(txt); q.make(); return q.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); };
{
  for (const f of readdirSync(join(VQR, 'qr'))) rmSync(join(VQR, 'qr', f));
  const filas = [['Id', 'Título (español)', 'Título original', 'Canal', 'Duración', 'Idioma', 'Categoría', 'Oficial Modix', 'Capítulos', 'URL', 'Archivo QR']];
  const tarjetas = M.videos.map((v) => {
    const url = 'https://www.youtube.com/watch?v=' + v.id, svg = qrSvg(url);
    writeFileSync(join(VQR, 'qr', v.id + '.svg'), '<?xml version="1.0" encoding="UTF-8"?>\n' + svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '), 'utf8');
    filas.push([v.id, v.t, v.orig || '', v.canal || '', v.dur || '', v.lang === 'es' ? 'Español' : 'Inglés', v.cat || '', v.oficial ? 'Sí' : 'No', (v.caps || []).map((c) => capById[c] ? capById[c].n : c).join('; '), url, 'qr/' + v.id + '.svg']);
    return { v, url, svg };
  });
  escribir(join(VQR, 'Lista_Videos.csv'), csv(filas));
  const cats = [...new Set(M.videos.map((v) => v.cat || 'Otros'))];
  const cuerpo = (pre, thumbPre) => `<h1>Tarjetas QR de videos</h1><p class="lead">${M.videos.length} videos enlazados (no descargados) desde YouTube, ${M.videos.filter((v) => v.oficial).length} del canal oficial de Modix. Escanee el código con la cámara del teléfono para abrir el video; requiere conexión a internet en el teléfono. Los códigos apuntan a <code>youtube.com/watch?v=…</code>. Imprima en hoja carta para colocarlas junto al equipo.</p>
  <div class="toolbar no-print"><input id="q" placeholder="Filtrar videos…" aria-label="Filtrar"><button class="btn" onclick="print()">Imprimir</button></div>
  ${cats.map((c) => `<h2>${esc(c)}</h2><div class="cards">${tarjetas.filter((t) => (t.v.cat || 'Otros') === c).map((t) => `<div class="card ent qrc"><div style="display:flex;gap:10px;align-items:flex-start"><div style="width:104px;flex:none">${t.svg}</div><div style="min-width:0"><img src="${thumbPre}${esc(t.v.id)}.jpg" alt="" style="width:100%;max-width:150px;border-radius:5px;display:block;margin-bottom:5px"><b style="display:block;line-height:1.25">${esc(t.v.t)}</b></div></div><div class="meta" style="margin-top:6px">${esc(t.v.orig || '')}<br>${esc(t.v.canal || '')} · ${esc(t.v.dur || '')} · ${t.v.lang === 'es' ? 'español' : 'inglés'}${t.v.oficial ? ' · ' + tag('MODIX') : ''}${t.v.aviso ? '<br>' + md(t.v.aviso) : ''}</div><div class="meta" style="word-break:break-all"><a href="${esc(t.url)}" target="_blank" rel="noopener noreferrer">${esc(t.url)}</a></div></div>`).join('')}</div>`).join('')}
  <style>.qrc svg{width:104px;height:104px;display:block}@media print{.cards{grid-template-columns:repeat(3,1fr)}.card{font-size:10px}}</style>`;
  escribir(join(VQR, 'Tarjetas_QR_Videos.html'), pagina('Tarjetas QR de videos', cuerpo('../', '../02_Manual_Interactivo/assets/img/videos/'), '../', filtroJs('.ent')));
  escribir(join(DOCS, '07_Tarjetas_QR_Videos.html'), pagina('Tarjetas QR de videos', cuerpo('../', '../02_Manual_Interactivo/assets/img/videos/'), '../', filtroJs('.ent')));
}

/* ---------- 08 Revisión de guías paso a paso ---------- */
{
  let h = `<h1>Registro y revisión de guías paso a paso</h1><p class="lead">${M.guias.length} guías con ${nPasos} pasos. Para cada guía se indica su nivel, autorización, pasos con imagen, fuentes y advertencias. Use las columnas de revisión para registrar la validación en el equipo de la ACP (los datos se guardan en este navegador).</p>
  <div class="toolbar no-print"><input id="q" placeholder="Filtrar guías…" aria-label="Filtrar"><button class="btn" onclick="print()">Imprimir</button></div>
  <div class="tbl-wrap"><table><thead><tr><th>Guía</th><th>Capítulo</th><th>Nivel / autorización</th><th>Pasos</th><th>Con imagen</th><th>Avisos</th><th>Fuentes</th><th>Validada en el equipo</th><th>Fecha</th><th>Revisor</th><th>Observaciones</th></tr></thead><tbody>${M.guias.map((g) => {
    const p = g.pasos || [], ci = p.filter((x) => x.img).length, av = (g.av || []).length + p.filter((x) => x.av).length;
    return `<tr class="ent"><td><b>${esc(g.t)}</b><br><span class="meta"><code>#/guia/${esc(g.id)}</code> · ${esc(g.tiempo || '')}</span></td><td>${capById[g.cap] ? capById[g.cap].n + '. ' + esc(capById[g.cap].t) : '—'}</td><td>${esc(g.nivel || '')}<br>${g.aut === 'TECNICO' ? tag('TEC') : 'Operador'}</td><td>${p.length}</td><td>${ci} de ${p.length}</td><td>${av}</td><td class="meta">${(g.fuente || []).map((f) => `<a href="${esc(f.u)}" target="_blank" rel="noopener noreferrer">${esc(f.t)}</a>`).join('<br>')}</td><td><input type="checkbox" data-ck="${esc(g.id)}.ok" aria-label="Validada"></td><td><input type="date" data-ck="${esc(g.id)}.f"></td><td><input data-ck="${esc(g.id)}.r" style="width:110px"></td><td><input data-ck="${esc(g.id)}.o" style="width:160px"></td></tr>`;
  }).join('')}</tbody></table></div>`;
  escribir(join(DOCS, '08_Revision_Guias_Paso_a_Paso.html'), pagina('Revisión de guías', h, '../', filtroJs('.ent') + checksJs('mdxdoc.guias.')));
}

/* ---------- Referencias (06_Fuentes_y_Referencias) ---------- */
const refs = (() => {
  const by = {};
  const add = (f, capId) => { if (!f || !f.u) return; const k = f.u.replace(/#.*$/, '').replace(/\/$/, ''); if (!by[k]) by[k] = { t: f.t, a: f.a || '', u: f.u.replace(/#.*$/, ''), v: f.v || '', cat: f.cat || 'Otras', caps: [] }; if (capId && !by[k].caps.includes(capId)) by[k].caps.push(capId); };
  caps.forEach((c) => (c.fuentes || []).forEach((f) => add(f, c.id)));
  M.guias.forEach((g) => (g.fuente || []).forEach((f) => add({ t: f.t, a: f.a || (/duet3d/.test(f.u) ? 'Duet3D' : 'Modix Modular Technologies'), u: f.u, cat: f.cat || (/duet3d/.test(f.u) ? 'Duet' : 'Modix') }, g.cap)));
  M.gcodes.forEach((g) => { if (g.u) add({ t: 'G-code de RepRapFirmware (referencia oficial)', a: 'Duet3D', u: g.u, cat: 'RepRapFirmware', v: 'RepRapFirmware 3.x' }, 'gcode'); });
  M.videos.forEach((v) => add({ t: v.orig || v.t, a: v.canal, u: 'https://www.youtube.com/watch?v=' + v.id, cat: 'Videos' }, (v.caps || [])[0]));
  const pags = {}; fotos.forEach((p) => { if (p.pag && !pags[p.pag]) { pags[p.pag] = 1; add({ t: 'Imágenes de: ' + p.pag.replace(/^https?:\/\/[^/]+\//, '').replace(/\/$/, ''), a: 'Modix Modular Technologies', u: p.pag, cat: 'Fotografías' }, (p.usos || [])[0] && /#\/cap\/([\w-]+)/.test(p.usos[0].h) ? p.usos[0].h.match(/#\/cap\/([\w-]+)/)[1] : ''); } });
  return Object.values(by);
})();
const ORDEN = ['Modix', 'Ensamblaje', 'IDEX', 'Duet', 'RepRapFirmware', 'BLTouch', 'Mecánica', 'Laminadores', 'Filamentos', 'Mantenimiento', 'Videos', 'Fotografías', 'Otras'];
const TIT = { Modix: 'Documentación oficial Modix', Ensamblaje: 'Guías de ensamblaje', IDEX: 'Sistema IDEX', Duet: 'Controlador Duet', RepRapFirmware: 'RepRapFirmware', BLTouch: 'BLTouch', 'Mecánica': 'Componentes mecánicos', Laminadores: 'Laminadores', Filamentos: 'Filamentos', Mantenimiento: 'Mantenimiento', Videos: 'Videos', 'Fotografías': 'Fotografías', Otras: 'Otras fuentes' };
const catDe = (r) => (ORDEN.includes(r.cat) ? r.cat : 'Otras');
escribir(join(REFS, 'Referencias.csv'), csv([['Categoría', 'Título', 'Fabricante o autor', 'URL', 'Fecha de consulta', 'Capítulos relacionados', 'Versión aplicable'],
  ...ORDEN.flatMap((c) => refs.filter((r) => catDe(r) === c).map((r) => [TIT[c], r.t, r.a, r.u, FECHA, r.caps.map((x) => capById[x] ? capById[x].n + '. ' + capById[x].t : x).join('; '), r.v]))]));
escribir(join(REFS, 'Referencias.html'), pagina('Referencias', `<h1>Referencias y fuentes</h1><p class="lead">${refs.length} fuentes organizadas por categoría, con fabricante o autor, URL exacta, fecha de consulta (${fmtF(FECHA)}), capítulos relacionados y versión aplicable. Las páginas de <code>support.modix3d.com</code> pertenecen al área de clientes de Modix y pueden requerir inicio de sesión; se consultaron con el acceso autorizado de la institución. También en <a href="Referencias.csv">CSV</a>.</p><div class="toolbar no-print"><input id="q" placeholder="Filtrar…"><button class="btn" onclick="print()">Imprimir</button></div>` +
  ORDEN.filter((c) => refs.some((r) => catDe(r) === c)).map((c) => `<h2>${TIT[c]} <span class="meta">(${refs.filter((r) => catDe(r) === c).length})</span></h2><div class="tbl-wrap"><table><thead><tr><th>Título</th><th>Autor</th><th>URL</th><th>Capítulos</th><th>Versión</th></tr></thead><tbody>${refs.filter((r) => catDe(r) === c).map((r) => `<tr class="ent"><td>${esc(r.t)}</td><td>${esc(r.a)}</td><td style="word-break:break-all"><a href="${esc(r.u)}" target="_blank" rel="noopener noreferrer">${esc(r.u)}</a></td><td>${esc(r.caps.map((x) => capById[x] ? capById[x].n : x).join(', '))}</td><td>${esc(r.v)}</td></tr>`).join('')}</tbody></table></div>`).join(''), '../', filtroJs('.ent')));

/* ---------- PDF imprimibles (05_PDF) ---------- */
const GRUPOS = [['antes', 'Antes de cada impresión'], ['despues', 'Después de cada impresión'], ['semanal', 'Semanal'], ['mensual', 'Mensual'], ['trimestral', 'Trimestral'], ['semestral', 'Semestral'], ['anual', 'Anual'], ['horas', 'Por horas de funcionamiento'], ['desgaste', 'Según desgaste'], ['reparacion', 'Después de reparaciones'], ['traslado', 'Después de traslados']];
const PCSS = `@page{size:letter;margin:13mm 12mm 15mm 12mm;@bottom-left{content:"Manual Modix BIG-Meter V4 · División de Ingeniería · Material de consulta interna";font:7.5pt "Segoe UI",sans-serif;color:#5F6670}@bottom-right{content:"Página " counter(page) " de " counter(pages);font:7.5pt "Segoe UI",sans-serif;color:#5F6670}}
@page wide{size:letter landscape}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;font:8.6pt/1.35 "Segoe UI",sans-serif;color:#1B1D21}
.head{display:flex;align-items:center;gap:12pt;border-bottom:2pt solid #C00000;padding-bottom:6pt;margin-bottom:8pt}.head img{height:24pt}.head .chip{border:.6pt solid #DADDE2;border-radius:4pt;padding:2pt 5pt;display:inline-flex}.head .t{margin-left:auto;text-align:right}.head h1{font-size:15pt;margin:0;color:#1B1D21}.head .s{font-size:8pt;color:#5F6670}
h2{font-size:11pt;color:#C00000;margin:10pt 0 4pt;break-after:avoid}table{width:100%;border-collapse:collapse;margin:0 0 6pt}th{background:#24272B;color:#fff;text-align:left;padding:3pt 4pt;font-weight:600;font-size:7.6pt}td{padding:3pt 4pt;border-bottom:.5pt solid #DADDE2;vertical-align:top;font-size:7.8pt}tbody tr:nth-child(even) td{background:#F4F4F5}tr{break-inside:avoid}thead{display:table-header-group}
.tg{display:inline-block;font:700 6pt/1 "Segoe UI",sans-serif;padding:1.5pt 3pt;border-radius:2pt;white-space:nowrap}.tg.red{background:#FBE9EA;color:#95151E}.tg.green{background:#E6F3EA;color:#1B7F3B}.tg.amber{background:#FFF4CF;color:#7A5A00}.tg.orange{background:#FDEBDD;color:#A84300}.tg.gray{background:#ECEDEF;color:#4A4F57}.tg.blue{background:#E6EEF9;color:#1565C0}.tg.purple{background:#EFE8F8;color:#6A3FB5}
table.form td{background:#fff!important;border:.6pt solid #C8CBD0}table.form td.l{background:#F4F4F5!important;font-weight:600;width:15%}table.form td.c1{height:20pt}table.form td.c2{height:34pt}.box{width:9pt;height:9pt;border:.8pt solid #24272B;border-radius:1.5pt;display:inline-block}.cell{height:14pt}.nota{border-left:3pt solid #5F6670;background:#F4F4F5;padding:4pt 7pt;margin:4pt 0 8pt;font-size:7.8pt}.nota.adv{border-color:#D35400;background:#FDEFE6}
.cols{columns:2;column-gap:14pt}.cl{break-inside:avoid;margin-bottom:8pt}.cl ul{list-style:none;padding:0;margin:0}.cl li{display:flex;gap:5pt;padding:2pt 0;border-bottom:.4pt dotted #C8CBD0;break-inside:avoid}.cl li .box{flex:none;margin-top:1pt}code{font-family:Consolas,monospace;font-size:7.6pt}`;
const encabezado = (t, s) => `<div class="head"><span class="chip"><img src="../../02_Manual_Interactivo/assets/img/logos/logo-modix.png" alt="Modix"></span><img src="../../02_Manual_Interactivo/assets/img/logos/logo-acp.png" alt="Autoridad del Canal de Panamá"><div class="t"><h1>${esc(t)}</h1><div class="s">${esc(s)}</div></div></div>`;
const docPdf = (t, cuerpo) => `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>${esc(t)}</title><style>${PCSS}</style></head><body>${cuerpo}</body></html>`;
const fuenteTag = (a) => (a.fuente === 'ACP' ? '<span class="tg green">ACP</span>' : a.fuente === 'COMP' ? '<span class="tg gray">COMP.</span>' : '<span class="tg red">MODIX</span>');
const calHtml = docPdf('Calendario de mantenimiento — Modix BIG-Meter V4', encabezado('Calendario de mantenimiento preventivo', `Modix BIG-Meter V4 · versión ${M.version} · ${fmtF(FECHA)}`) +
  `<div class="nota">Frecuencias con su fuente: <span class="tg red">MODIX</span> documentada por Modix; <span class="tg green">ACP</span> propuesta de la División para el clima húmedo de Panamá (no es política aprobada); <span class="tg orange">TÉC.</span> solo técnico autorizado. Registre cada realización (fecha, horas y responsable) en el calendario interactivo o en el formato de bitácora. Equipo apagado y frío para toda intervención mecánica, salvo indicación expresa del procedimiento.</div>` +
  GRUPOS.filter((g) => M.mants.some((a) => a.grupo === g[0])).map((g) => `<h2>${g[1]}</h2><table><thead><tr><th style="width:27%">Actividad</th><th style="width:12%">Componente</th><th style="width:17%">Frecuencia y fuente</th><th>Observaciones</th><th style="width:9%">Última fecha</th><th style="width:10%">Responsable</th></tr></thead><tbody>${M.mants.filter((a) => a.grupo === g[0]).map((a) => `<tr><td><b>${esc(a.n)}</b>${a.aut === 'TECNICO' ? ' <span class="tg orange">TÉC.</span>' : ''}</td><td>${esc(a.comp || '')}</td><td>${a.dias ? '<b>Cada ' + a.dias + ' días</b><br>' : a.horas ? '<b>Cada ' + a.horas + ' h</b><br>' : ''}${fuenteTag(a)} <span style="color:#5F6670;font-size:7pt">${esc(a.fuenteTxt || '')}</span></td><td>${md(a.obs || '')}</td><td class="cell"></td><td class="cell"></td></tr>`).join('')}</tbody></table>`).join(''));
const chkHtml = docPdf('Listas de verificación de operación — Modix BIG-Meter V4', encabezado('Listas de verificación de operación', `Modix BIG-Meter V4 · versión ${M.version} · ${fmtF(FECHA)}`) +
  `<div class="nota adv"><b>Seguridad:</b> ante humo, olor a quemado o chispas, pulse el paro de emergencia, corte la alimentación si es seguro y avise al técnico. Pausa ≠ paro de emergencia: la pausa detiene el trabajo con calentadores activos; el paro detiene el firmware (estado «Halted»). Los ítems «(criterio ACP)» son propuesta de la División; «(por verificar)», pendientes de confirmar en el equipo.</div>` +
  `<div class="cols">${M.checklists.map((c) => `<div class="cl"><h2>${esc(c.t)}</h2><ul>${(c.items || []).map((x) => `<li><span class="box"></span><span>${md(x)}</span></li>`).join('')}</ul></div>`).join('')}</div>` +
  `<table style="margin-top:8pt"><tbody><tr><td style="width:25%"><b>Fecha</b></td><td class="cell"></td><td style="width:25%"><b>Operador</b></td><td class="cell"></td></tr><tr><td><b>Trabajo / archivo</b></td><td class="cell"></td><td><b>Material T0 / T1</b></td><td class="cell"></td></tr></tbody></table>`);
const CAMPOS_B = ['Fecha', 'Tipo de actividad', 'Componente', 'Descripción', 'Problema encontrado', 'Acción realizada', 'Repuestos utilizados', 'Horas de funcionamiento', 'Resultado', 'Próxima revisión', 'Responsable', 'Observaciones'];
const bitHtml = docPdf('Formato de bitácora de mantenimiento — Modix BIG-Meter V4', [1, 2].map((n) => encabezado('Formato de bitácora de mantenimiento', `Modix BIG-Meter V4 · hoja ${n} · equipo: ______________________ · n.º de serie: ______________`) +
  `<div class="nota">Un registro por intervención. Tipos: inspección, limpieza, lubricación, calibración, mantenimiento preventivo o correctivo, sustitución de repuesto, reparación, cambio de configuración (solo técnico) e incidente o falla. Transcriba luego los registros a la bitácora del manual interactivo para conservar el historial y exportarlo.</div>` +
  [1, 2].map(() => `<table class="form" style="margin-bottom:12pt"><tbody>${[[0, 1, 2], [10, 7, 9]].map((r) => `<tr>${r.map((i) => `<td class="l">${CAMPOS_B[i]}</td><td class="c1"></td>`).join('')}</tr>`).join('')}${[3, 4, 5, 6, 8, 11].map((i) => `<tr><td class="l">${CAMPOS_B[i]}</td><td colspan="5" class="${[4, 5, 11].includes(i) ? 'c2' : 'c1'}"></td></tr>`).join('')}</tbody></table>`).join('') + (n === 1 ? '<div style="break-after:page"></div>' : '')).join(''));
const PDFS = [['Calendario_Mantenimiento', calHtml], ['Checklist_Operacion', chkHtml], ['Formato_Bitacora', bitHtml]];
const NAV = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(existsSync);
for (const [nom, html] of PDFS) {
  const src = join(AQUI, 'pdf_complementos', nom + '.html'); escribir(src, html);
  const perfil = join(tmpdir(), 'mdx_doc_' + Date.now());
  const r = spawnSync(NAV, ['--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--user-data-dir=' + perfil, '--virtual-time-budget=8000', '--print-to-pdf=' + join(PDF, nom + '.pdf'), pathToFileURL(src).href], { encoding: 'utf8' });
  try { rmSync(perfil, { recursive: true, force: true }); } catch { /* */ }
  if (r.status !== 0 || !existsSync(join(PDF, nom + '.pdf'))) console.error('No se generó ' + nom + '.pdf', r.stderr);
}
console.log(`Documentos: índice, lista maestra (${fotos.length}), checklist de fotos (${pendientes.length} pendientes), datos por verificar (${M.vers.length}), QR de videos (${M.videos.length}), revisión de guías (${M.guias.length}), referencias (${refs.length}), 3 PDF imprimibles.`);
writeFileSync(join(AQUI, 'salida', 'conteos.json'), JSON.stringify({ caps: caps.length, secciones: nSecs, guias: M.guias.length, pasosGuias: nPasos, procedimientosCaps: nProcCaps, diags: M.diags.length, nodosDiag: M.diags.reduce((a, d) => a + Object.keys(d.nodos || {}).length, 0), gcodes: M.gcodes.length, comps: M.comps.length, vistas: (M.vistasComp || []).length, mants: M.mants.length, vers: M.vers.length, videos: M.videos.length, videosOficiales: M.videos.filter((v) => v.oficial).length, materiales: M.materiales.length, defectos: M.defectos.length, herramientas: M.herramientas.length, checklists: M.checklists.length, ilustraciones: Object.keys(M.ilustraciones || {}).length, fotos: fotos.length, fotosVerificadas: fotos.filter((p) => p.est === 'Verificada').length, pendientes: pendientes.length, pendientesCaps: pendientes.filter((p) => p.tipo === 'Capítulo').length, pendientesPasos: pendientes.filter((p) => p.tipo.startsWith('Guía')).length, refs: refs.length }, null, 1));
