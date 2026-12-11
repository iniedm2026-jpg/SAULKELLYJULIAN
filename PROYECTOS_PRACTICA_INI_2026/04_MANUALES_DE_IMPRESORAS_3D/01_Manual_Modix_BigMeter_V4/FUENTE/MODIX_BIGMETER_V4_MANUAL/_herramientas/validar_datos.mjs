// Valida los archivos de 02_Manual_Interactivo/data: sintaxis, bloques, claves de imagen, enlaces internos,
// ids de videos/guías/diagnósticos y textos prohibidos. Uso: node validar_datos.mjs [--estricto]
// Sin dependencias. No modifica ningún archivo.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const AQUI = dirname(fileURLToPath(import.meta.url));
const DATA = join(AQUI, '..', '02_Manual_Interactivo', 'data');
const estricto = process.argv.includes('--estricto');
const ctx = { console };
ctx.window = ctx;
vm.createContext(ctx);
const errores = [], avisos = [];
const archivos = ['_base.js'];
for (const f of readdirSync(DATA).sort()) if (f.endsWith('.js') && f !== '_base.js') archivos.push(f);
if (existsSync(join(DATA, 'caps'))) for (const f of readdirSync(join(DATA, 'caps')).sort()) if (f.endsWith('.js')) archivos.push('caps/' + f);
for (const f of archivos) {
  try { vm.runInContext(readFileSync(join(DATA, f), 'utf8'), ctx, { filename: f }); }
  catch (e) { errores.push(`${f}: error de sintaxis o ejecución: ${e.message}`); }
}
const M = ctx.window.MDX || {};
const mapaC = JSON.parse(readFileSync(join(AQUI, 'fuentes_imagenes', 'mapa_C.json'), 'utf8'));
const mapaE = JSON.parse(readFileSync(join(AQUI, 'fuentes_imagenes', 'mapa_E.json'), 'utf8'));
const WEB = ['BIG-Meter-V4_web.jpg', 'IMG_20221030_120855.jpg', 'IMG_20221030_122351.jpg', 'IMG_20221030_123658.jpg', 'Modix-Logo.jpg',
  'Modix_Air_Filter.jpg', 'Modix_IDEX.jpg', 'Printer-BIG-Meter-V4.jpg', 'Smart_PDU.jpg', 'Z-Rails-upgrade-scaled.jpg', 'advanced-maintenance-kit.jpg',
  'basic-maintenance-kit.jpg', 'brass-nozzles.jpg', 'casters.jpg', 'filament-dryer.jpg', 'hardened-nozzles.jpg', 'idex_calibration_tool.jpg',
  'magnetic-bed.jpg', 'spool-shelf.jpg', 'tilt-screen.jpg'];
const imgOK = (k) => typeof k === 'string' && ((/^C\d+$/.test(k) && mapaC[k.slice(1)]) || (/^E\d+$/.test(k) && mapaE[k.slice(1)]) || (k.startsWith('W:') && WEB.includes(k.slice(2))));
const meta = readFileSync(join(AQUI, 'fuentes_imagenes', 'videos_meta.tsv'), 'utf8').split(/\r?\n/).map((l) => l.split('\t')[0]).filter(Boolean);
const videoIds = new Set([...(M.videos || []).map((v) => v.id), ...meta]);
const BLOQUES = new Set(['p', 'h', 'ul', 'ol', 'dl', 'tabla', 'pasos', 'av', 'fig', 'figs', 'pendiente', 'ilus', 'cmd', 'guia', 'video', 'mod', 'check', 'diag', 'code']);
const NIVELES = new Set(['peligro', 'advertencia', 'precaucion', 'info', 'ok', 'opcional', 'nota']);
const MODS = new Set(['heightmap', 'dwc', 'idex-modos', 'finales', 'materiales', 'defectos', 'componentes', 'comandos', 'calendario', 'bitacora', 'diagnostico', 'herramientas']);
const PROHIBIDO = /\bH2S\b|Bambu|\bAMS\b|Bambu Studio|Handy|Gen ?5\b|Duet ?3\b(?! *(?:Mini|6HC))/;
const caps = M.caps || [];
const capIds = new Map(caps.map((c) => [c.id, c]));
const guiaIds = new Set((M.guias || []).map((g) => g.id));
const diagIds = new Set((M.diags || []).map((d) => d.id));
const gcodes = new Set((M.gcodes || []).map((g) => g.c));
const ilus = M.ilustraciones || {};
const enlaces = [];
function texto(where, s) {
  if (typeof s !== 'string') return;
  const m = s.match(PROHIBIDO); if (m) avisos.push(`${where}: texto a revisar «${m[0]}»`);
  for (const l of s.matchAll(/\]\((#\/[^)]+)\)/g)) enlaces.push([where, l[1]]);
}
function img(where, k) { if (k && !imgOK(k)) errores.push(`${where}: clave de imagen inexistente «${k}»`); }
function bloque(where, b) {
  if (!Array.isArray(b) || !BLOQUES.has(b[0])) { errores.push(`${where}: bloque desconocido ${JSON.stringify(b).slice(0, 80)}`); return; }
  const [t, a, c] = b;
  if (t === 'p' || t === 'h' || t === 'pendiente') texto(where, a);
  else if (t === 'ul' || t === 'ol') (a || []).forEach((x) => texto(where, x));
  else if (t === 'dl') (a || []).forEach((x) => { texto(where, x[0]); texto(where, x[1]); });
  else if (t === 'tabla') { if (!Array.isArray(a) || !Array.isArray(c)) errores.push(`${where}: tabla mal formada`); else c.forEach((r) => { if (r.length !== a.length) avisos.push(`${where}: fila con ${r.length} celdas (cabecera ${a.length})`); r.forEach((x) => texto(where, String(x))); }); }
  else if (t === 'pasos') (a || []).forEach((p, i) => { if (!p.t) errores.push(`${where}: paso ${i + 1} sin título`); texto(where, p.d); img(where + ` paso ${i + 1}`, p.img); if (p.av && !NIVELES.has(p.av[0])) errores.push(`${where}: nivel de aviso «${p.av[0]}»`); });
  else if (t === 'av') { if (!NIVELES.has(a)) errores.push(`${where}: nivel de aviso «${a}»`); texto(where, c); }
  else if (t === 'fig') { img(where, a); texto(where, c); }
  else if (t === 'figs') (a || []).forEach((x) => { img(where, x[0]); texto(where, x[1]); });
  else if (t === 'ilus') { if (!ilus[a]) (estricto ? errores : avisos).push(`${where}: ilustración «${a}» no definida`); }
  else if (t === 'cmd') { if (gcodes.size && !gcodes.has(a)) avisos.push(`${where}: comando «${a}» no está en la biblioteca`); }
  else if (t === 'guia') { if (!guiaIds.has(a)) (estricto ? errores : avisos).push(`${where}: guía «${a}» no definida`); }
  else if (t === 'diag') { if (!diagIds.has(a)) (estricto ? errores : avisos).push(`${where}: diagnóstico «${a}» no definido`); }
  else if (t === 'video') { if (!videoIds.has(a)) errores.push(`${where}: video «${a}» no verificado`); }
  else if (t === 'mod') { if (!MODS.has(a)) errores.push(`${where}: módulo «${a}» desconocido`); }
  else if (t === 'check') { if (!a || !Array.isArray(c)) errores.push(`${where}: checklist mal formada`); else c.forEach((x) => texto(where, x)); }
}
const vistos = new Set();
for (const c of caps) {
  if (!c.id || !c.n || !c.t || !Array.isArray(c.secs)) { errores.push(`capítulo mal formado: ${c.id || c.t}`); continue; }
  if (vistos.has(c.id)) errores.push(`capítulo duplicado: ${c.id}`); vistos.add(c.id);
  img(`cap ${c.id} portada`, c.portada); texto(`cap ${c.id}`, c.resumen);
  const secIds = new Set();
  for (const s of c.secs) {
    if (secIds.has(s.id)) errores.push(`cap ${c.id}: sección duplicada ${s.id}`); secIds.add(s.id);
    (s.b || []).forEach((b) => bloque(`cap ${c.id}/${s.id}`, b));
  }
  (c.fuentes || []).forEach((f) => { if (!f.u || !/^https?:\/\//.test(f.u)) errores.push(`cap ${c.id}: fuente sin URL «${f.t}»`); });
}
for (const g of M.guias || []) {
  img(`guía ${g.id} portada`, g.portada);
  (g.pasos || []).forEach((p, i) => { img(`guía ${g.id} paso ${i + 1}`, p.img); texto(`guía ${g.id}`, p.d); if (!p.img) avisos.push(`guía ${g.id}: paso ${i + 1} sin imagen`); });
  if (g.cap && !capIds.has(g.cap) && caps.length) avisos.push(`guía ${g.id}: capítulo «${g.cap}» no existe`);
}
for (const d of M.diags || []) {
  const nodos = d.nodos || {};
  if (!nodos[d.ini]) errores.push(`diagnóstico ${d.id}: nodo inicial «${d.ini}» no existe`);
  for (const [k, n] of Object.entries(nodos)) (n.op || []).forEach((o) => { if (!nodos[o[1]]) errores.push(`diagnóstico ${d.id}/${k}: destino «${o[1]}» no existe`); });
}
for (const x of [...(M.comps || []), ...(M.herramientas || []), ...(M.defectos || [])]) img(`${x.id}`, x.img);
for (const v of M.videos || []) if (!/^[\w-]{11}$/.test(v.id)) errores.push(`video con id inválido: ${v.id}`);
for (const [where, h] of enlaces) {
  const m = h.match(/^#\/cap\/([\w-]+)(?:\/([\w-]+))?/);
  if (m && caps.length) {
    const c = capIds.get(m[1]);
    if (!c) (estricto ? errores : avisos).push(`${where}: enlace a capítulo inexistente ${h}`);
    else if (m[2] && !c.secs.some((s) => s.id === m[2])) (estricto ? errores : avisos).push(`${where}: enlace a sección inexistente ${h}`);
  }
  const g = h.match(/^#\/guia\/([\w-]+)/); if (g && !guiaIds.has(g[1])) (estricto ? errores : avisos).push(`${where}: enlace a guía inexistente ${h}`);
}
console.log(`Capítulos ${caps.length} · secciones ${caps.reduce((a, c) => a + (c.secs || []).length, 0)} · guías ${(M.guias || []).length} · diagnósticos ${(M.diags || []).length} · comandos ${(M.gcodes || []).length} · componentes ${(M.comps || []).length} · mantenimiento ${(M.mants || []).length} · por verificar ${(M.vers || []).length} · videos ${(M.videos || []).length} · materiales ${(M.materiales || []).length} · defectos ${(M.defectos || []).length} · herramientas ${(M.herramientas || []).length} · ilustraciones ${Object.keys(ilus).length}`);
if (avisos.length) console.log('\nAVISOS (' + avisos.length + '):\n' + avisos.slice(0, 200).join('\n'));
if (errores.length) { console.log('\nERRORES (' + errores.length + '):\n' + errores.join('\n')); process.exit(1); }
console.log('\nSin errores.');
