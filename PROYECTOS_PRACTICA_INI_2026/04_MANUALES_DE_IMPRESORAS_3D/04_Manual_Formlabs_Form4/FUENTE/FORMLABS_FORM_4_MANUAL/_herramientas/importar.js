/* =====================================================================
   Importador del contenido del manual Formlabs Form 4.
   Uso:  node importar.js contenido_fuente [--sin-descarga]   (los JSON verificados están en _herramientas/contenido_fuente)
   1. Lee los JSON de contenido (capítulos, guías, catálogos).
   2. Registra cada imagen oficial (URL de Formlabs) con un código único,
      la descarga a 03_Imagenes_Formlabs/<carpeta>/ (originales) y anota
      las fotografías pendientes del equipo institucional.
   3. Genera los archivos data/*.js del manual interactivo.
   La optimización de imágenes la hace optimizar_imagenes.py.
   ===================================================================== */
'use strict';
const fs = require('fs'), path = require('path');
const SRC = process.argv[2];
const NO_DL = process.argv.includes('--sin-descarga');
if (!SRC) { console.error('Uso: node importar.js <carpeta_contenido_json>'); process.exit(1); }
const ROOT = path.resolve(__dirname, '..');
const ORIG = path.join(ROOT, '03_Imagenes_Formlabs');
const DATA = path.join(ROOT, '02_Manual_Interactivo', 'data');
const rd = (f) => JSON.parse(fs.readFileSync(path.join(SRC, f), 'utf8'));
const has = (f) => fs.existsSync(path.join(SRC, f));

/* ---------- Contenido ---------- */
const chapters = [].concat(...['caps_01-08', 'caps_09-16', 'caps_17-22', 'caps_23-30', 'caps_31-35'].filter((f) => has(f + '.json')).map((f) => rd(f + '.json'))).sort((a, b) => a.n - b.n);
const guias = Object.assign({}, ...['guias_1', 'guias_2', 'guias_3'].filter((f) => has(f + '.json')).map((f) => rd(f + '.json')));
const L = (f) => (has(f) ? rd(f) : []);
const components = L('componentes.json'), materials = L('materiales.json'), washCure = L('wash_cure.json'), defects = L('defectos.json');
const errors = L('errores.json'), tools = L('herramientas.json'), diag = L('diagnosticos.json'), maint = L('mantenimiento.json'), verify = L('verificar.json');

/* ---------- Carpetas ---------- */
const CAP_DIR = { 1: '01_Impresora', 2: '02_Seguridad', 3: '01_Impresora', 4: '03_Componentes', 5: '04_Instalacion', 6: '04_Instalacion', 7: '05_Pantalla', 8: '06_Red', 9: '08_Resinas', 10: '07_Cartuchos', 11: '09_Tanques', 12: '10_Mezclador', 13: '11_Plataforma', 14: '12_PreForm', 15: '13_Impresion', 16: '13_Impresion', 17: '14_Form_Wash', 18: '15_Secado', 19: '16_Form_Cure', 20: '17_Acabados', 21: '13_Impresion', 22: '20_Diagnostico', 27: '18_LPU', 30: '21_Derrames', 31: '20_Diagnostico', 33: '22_Herramientas' };
const capDir = (n) => CAP_DIR[n] || (n >= 23 && n <= 32 ? '19_Mantenimiento' : '01_Impresora');

/* ---------- Registro de imágenes ---------- */
const photos = [], byUrl = {}, counters = {};
const pad = (n) => String(n).padStart(2, '0');
const extOf = (u) => { const m = u.split('?')[0].match(/\.(jpe?g|png|webp|gif|svg|mp4)$/i); return m ? m[1].toLowerCase().replace('jpeg', 'jpg') : 'jpg'; };
const pageOf = (f) => (Array.isArray(f) ? f[0] : f) || '';
function tipoOf(u, ctx) {
  const n = u.toLowerCase();
  if (ctx.tipo) return ctx.tipo;
  if (/preform|dashboard|pse-|slicer|job-setup/.test(n)) return 'W';
  if (/[-_]ui[-_.]|touchscreen|screen|display-|-prompt|menu/.test(n)) return 'P';
  if (/wash|cure/.test(n)) return 'E';
  return ctx.def || 'F';
}
/* Originales que optimizar_imagenes.py detectó como no válidos (p. ej., la URL devuelve una página web). */
const INVALID = new Set((() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'imagenes_invalidas.json'), 'utf8')).map((x) => x.url); } catch (e) { return []; } })());
/* Imágenes oficiales retiradas tras revisión (p. ej., muestran otra generación de equipo). Se consume su número para no alterar los demás códigos. */
const EXCL = new Map(((has('imagenes_complementarias.json') ? rd('imagenes_complementarias.json').excluir : null) || []).map((x) => [x.u, x.motivo || '']));
const excluidas = [];
function reg(u, ctx) {
  if (!u || typeof u !== 'string') return null;
  if (EXCL.has(u.trim()) && !ctx.revisada) { if (!excluidas.some((x) => x.u === u.trim())) { counters[ctx.pre] = (counters[ctx.pre] || 0) + 1; excluidas.push({ u: u.trim(), c: ctx.code || ctx.pre + '-' + pad(counters[ctx.pre]), motivo: EXCL.get(u.trim()) }); } return null; }
  if (!/^https:\/\/([a-z0-9-]+\.)*formlabs\.com\//i.test(u.trim())) { console.warn('  URL de imagen descartada (dominio no oficial): ' + u); return null; }
  u = u.trim();
  if (INVALID.has(u)) { console.warn('  Imagen oficial no disponible (se trata como pendiente): ' + u); return null; }
  if (byUrl[u]) { const p = byUrl[u]; if (ctx.uso && p.usos.indexOf(ctx.uso) < 0) p.usos.push(ctx.uso); return p.c; }
  const pre = ctx.pre; counters[pre] = (counters[pre] || 0) + 1;
  const c = ctx.code || pre + '-' + pad(counters[pre]);
  const ext = extOf(u), vid = ext === 'mp4';
  const p = { c, t: ctx.t || '', d: ctx.d, f: vid ? c + '.mp4' : ext === 'svg' ? c + '.svg' : c + '.jpg', ext, tipo: tipoOf(u, ctx), usos: ctx.uso ? [ctx.uso] : [], comp: ctx.comp || '', pag: ctx.pag || '', origen: 'Formlabs', url: u };
  if (vid) { p.vid = true; p.poster = c + '_poster.jpg'; }
  if (ctx.guia) { p.guia = ctx.guia; p.paso = ctx.paso; }
  if (ctx.k) p.k = ctx.k;
  photos.push(p); byUrl[u] = p; return c;
}
/* Fotografía del equipo institucional: si ya existe en 03_Imagenes_Formlabs/<carpeta>/<código>.jpg|png, se incorpora; si no, queda pendiente. */
const instFile = (c, d) => ['jpg', 'jpeg', 'png'].map((e) => path.join(ORIG, d, c + '.' + e)).find((f) => fs.existsSync(f));
function pend(c, ctx) {
  const base = { c, t: ctx.t, d: ctx.d, f: c + '.jpg', usos: ctx.uso ? [ctx.uso] : [], comp: ctx.comp || ctx.t, guia: ctx.guia, paso: ctx.paso };
  photos.push(instFile(c, ctx.d) ? Object.assign(base, { tipo: 'S', inst: true, origen: 'Autoridad del Canal de Panamá' }) : Object.assign(base, { tipo: 'X', pend: true }));
  return c;
}
const short = (s, n) => { s = String(s || '').replace(/\s*\[[^\]]*\]/g, '').trim(); return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s; };

/* Fotografías de portada y marca */
reg('https://formlabs-media.formlabs.com/filer_public/85/9e/859ed97e-9f47-42b5-9a57-f0daa2b5ad51/form4_seo.jpg', { pre: 'F4', code: 'F4-PORTADA', k: 'hero', d: '01_Impresora', tipo: 'F', t: 'Impresora Formlabs Form 4', comp: 'Fotografía oficial de producto de la impresora Form 4.', pag: 'https://formlabs.com/3d-printers/form-4/' });

/* Logotipos (tipo L). El de Formlabs proviene de su sitio web oficial; confirmar su uso con comunicación corporativa. */
photos.push({ c: 'LOGO-ACP', k: 'logo-acp', t: 'Logotipo de la Autoridad del Canal de Panamá', d: 'marca', f: 'logo-acp.png', tipo: 'L', usos: [], comp: 'Logotipo institucional.', origen: 'Autoridad del Canal de Panamá', logo: true });
photos.push({ c: 'LOGO-FL', k: 'logo-formlabs', t: 'Logotipo de Formlabs', d: 'marca', f: 'formlabs-logo-negro.svg', tipo: 'L', usos: [], comp: 'Logotipo de Formlabs tomado del sitio web oficial (versión blanca recoloreada en negro para fondos claros).', pag: 'https://formlabs.com/', origen: 'Formlabs', logo: true });

/* Capítulos */
const outCh = chapters.map((ch) => {
  const d = capDir(ch.n);
  const secciones = (ch.secciones || []).map((s) => {
    const fotos = (s.imgs || []).map((im) => reg(im.u, { pre: 'C' + pad(ch.n), d, t: short(im.desc, 90), comp: im.desc, pag: im.fuente || pageOf(s.fuentes), uso: s.id })).filter(Boolean);
    const o = { id: s.id, t: s.t };
    ['p', 'items', 'av', 'tabla', 'guias', 'fuentes'].forEach((k) => { if (s[k] != null && !(Array.isArray(s[k]) && !s[k].length)) o[k] = s[k]; });
    if (fotos.length) o.fotos = Array.from(new Set(fotos));
    return o;
  });
  return { n: ch.n, id: ch.id, icon: ch.icon, nivel: ch.nivel, titulo: ch.titulo, resumen: ch.resumen, secciones };
});

/* Módulos interactivos incrustados (sección donde aparecen). */
const MODS = {
  2: [['last', 'senales'], ['last', 'checklist:seguridad']], 3: [['last', 'ficha']], 4: [['first', 'componentes'], ['find:LFD|Low Force', 'lfd']],
  9: [['first', 'materiales']], 15: [['first', 'checklist:antes-imprimir'], ['last', 'checklist:despues-imprimir'], ['first', 'flujo']], 17: [['find:tiempo|Time', 'lavado-curado']], 19: [['find:tiempo|Time|temperatura', 'lavado-curado'], ['last', 'checklist:lavado-curado']],
  22: [['first', 'defectos']], 23: [['first', 'mantenimiento']], 31: [['first', 'diagnostico'], ['find:mensaje|error|Error', 'errores']], 33: [['first', 'herramientas']],
  34: [['find:inventario|Inventario', 'inventario'], ['find:tanque|Tanque', 'tanques'], ['find:bit[aá]cora|Bit[aá]cora', 'bitacora']], 35: [['find:verific', 'verificar']]
};
outCh.forEach((ch) => {
  const ms = MODS[ch.n]; if (!ms) return;
  ch.modulos = ms.map(([where, m]) => {
    let s = ch.secciones[0];
    if (where === 'last') s = ch.secciones[ch.secciones.length - 1];
    else if (where.indexOf('find:') === 0) { const re = new RegExp(where.slice(5), 'i'); s = ch.secciones.find((x) => re.test(x.t)) || ch.secciones[ch.secciones.length - 1]; }
    return { sec: s.id, m };
  });
});

/* Guías: cada paso con su imagen oficial o su fotografía pendiente. */
const outG = {};
Object.keys(guias).forEach((id) => {
  const g = guias[id], d = '30_Guias_Paso_a_Paso/' + id;
  const pasos = (g.pasos || []).map((s, i) => {
    const c = 'G-' + id + '-' + pad(i + 1), ctx = { pre: 'G-' + id, code: c, d, t: short(s.t, 80), comp: s.desc || s.pend || s.t, pag: pageOf(g.fuente), guia: id, paso: i + 1, tipo: 'S' };
    let foto = s.img ? reg(s.img, ctx) : null;
    if (!foto) foto = pend(c, Object.assign(ctx, { t: short(s.pend || s.t, 110), comp: s.pend || ('Fotografía del paso: ' + s.t) }));
    const o = { t: s.t, txt: s.txt, foto };
    if (s.img) o.desc = s.desc || ''; else o.desc = s.pend || '';
    if (s.av && s.av.length) o.av = s.av;
    return o;
  });
  const o = Object.assign({}, g, { pasos }); delete o.id;
  outG[id] = o;
});

/* Catálogos */
const withFoto = (arr, pre, d, tipo, tf) => arr.map((x) => { const o = Object.assign({}, x); o.foto = x.img ? reg(x.img, { pre, d, tipo, t: tf(x), comp: x.desc_img || tf(x), pag: x.fuente || x.ref || x.tds || '' }) : ''; delete o.img; return o; });
const outComp = withFoto(components, 'CMP', '03_Componentes', 'D', (x) => x.nombre + (x.en ? ' (' + x.en + ')' : ''));
const outMat = withFoto(materials, 'MAT', '08_Resinas', 'M', (x) => x.nombre + (x.version ? ' ' + x.version : ''));
const outDef = withFoto(defects, 'DEF', '20_Diagnostico', 'M', (x) => x.nombre);
const outErr = withFoto(errors, 'ERR', '20_Diagnostico', 'P', (x) => 'Error ' + (x.codigo || '') + ' ' + (x.en || ''));
const outTool = withFoto(tools, 'HER', '22_Herramientas', 'D', (x) => x.nombre);

/* Vistas del mapa de componentes. Se usan las imágenes oficiales numeradas de la Quick Start Guide de la Form 4
   (componentes 1–9 al frente y 10–14 atrás) y fotografías oficiales; los puntos se colocaron sobre esos números
   o sobre la pieza visible. Coordenadas en % del ancho y alto de la imagen. */
const byBase = (b) => (photos.find((p) => p.url && p.url.split('/').pop() === b) || {}).c || '';
const componentViews = [
  { oficial: true, id: 'exterior', t: 'Vista general (numeración oficial)', foto: byBase('f4-qsg-printer-components.png'), nota: 'Imagen oficial de la Quick Start Guide de la Form 4. Números: 1 cartucho de resina, 2 plataforma, 3 tanque, 4 mezclador, 5 pantalla táctil, 6 pestillos del tanque, 7 cámara, 8 cubierta, 9 portaherramientas.' },
  { id: 'interior', t: 'Interior (fotografía)', foto: byBase('printer.jpg'), nota: 'Fotografía oficial de la Form 4 con la cubierta cerrada, sin tanque ni plataforma instalados. Puntos aproximados.' },
  { id: 'tanque', t: 'Tanque y mezclador', foto: byBase('f4-qsg-tank-mixer.png') || (outComp.find((c) => c.id === 'tanque') || {}).foto, nota: 'Fotografía oficial del Form 4 Resin Tank con el mezclador. Puntos aproximados.' },
  { id: 'posterior', oficial: true, t: 'Vista posterior (numeración oficial)', foto: byBase('f4-qsg-printer-components-rear.png'), nota: 'Imagen oficial de la Quick Start Guide. Números: 10 puerto opcional de extracción de humos, 11 interruptor, 12 toma de alimentación, 13 filtro de malla trasero, 14 puertos USB y Ethernet.' },
  { id: 'lpu', t: 'Unidad óptica (LPU)', foto: byBase('f4-lpu-standalone.jpg'), nota: 'Fotografía oficial de la Light Processing Unit 4 como repuesto. Su desmontaje corresponde al técnico autorizado.' }
].filter((v) => v.foto);
const COORDS = {
  // 4.º valor: número oficial de la Quick Start Guide (puntos azules de la imagen); coordenadas medidas sobre esos puntos
  cartucho: ['exterior', 43.2, 10.8, 1], plataforma: ['exterior', 58.8, 28.2, 2], pantalla: ['exterior', 70, 73.3, 5], camara: ['exterior', 29.8, 50.7, 7], cubierta: ['exterior', 19.3, 35, 8], portaherramientas: ['exterior', 26.8, 20, 9],
  'eje-z': ['interior', 41, 36], brazo: ['interior', 47, 14],
  tanque: ['tanque', 81, 56], pelicula: ['tanque', 44, 45], 'bandas-desgaste': ['tanque', 56, 31], mezclador: ['tanque', 39, 70],
  interruptor: ['posterior', 87.3, 27.4, 11], alimentacion: ['posterior', 88.7, 53.6, 12], ventiladores: ['posterior', 58.6, 68.3, 13], puertos: ['posterior', 16.7, 84, 14], red: ['posterior', 22, 90],
  lpu: ['lpu', 73, 70], 'release-texture': ['lpu', 45, 30]
};
outComp.forEach((c) => { const k = COORDS[c.id]; if (k) { c.vista = k[0]; c.x = k[1]; c.y = k[2]; if (k[3]) c.num = k[3]; } if (!componentViews.some((v) => v.id === c.vista)) c.vista = 'interior'; });
const cp = componentViews.find((v) => v.id === 'interior'); if (cp) { const p = photos.find((x) => x.c === cp.foto); if (p && !p.k) p.k = 'componentes-portada'; }

/* ---------- Imágenes complementarias (contenido_fuente/imagenes_complementarias.json) ----------
   Imágenes oficiales elegidas, una por una, para los elementos que no tenían imagen propia.
   Se registran después de las originales para no alterar sus códigos. En los pasos con fotografía
   institucional pendiente, la imagen oficial queda como referencia («ref») y la fotografía sigue pendiente.
   Valores admitidos: {u: URL oficial, desc}, {c: código existente}, {guia}, {comp}, {defecto}, {herramienta}, {cap},
   {ilus: archivo SVG de 03_Imagenes_Formlabs/90_Ilustraciones, t, desc} (ilustración educativa propia, solo donde no hay imagen
   oficial adecuada) o una lista de alternativas: se usa la primera que tenga imagen. */
const EXTRA = has('imagenes_complementarias.json') ? rd('imagenes_complementarias.json') : {};
const PH = (c) => photos.find((x) => x.c === c);
const oficial = (c) => { const p = PH(c); return p && !p.pend ? c : ''; };
const addUso = (c, uso) => { const p = PH(c); if (p && uso && p.usos.indexOf(uso) < 0) p.usos.push(uso); };
const portadaGuia = (gid) => { const g = outG[gid]; if (!g) return ''; const s = g.pasos.find((p) => oficial(p.foto)) || g.pasos.find((p) => PH(p.foto) && PH(p.foto).ref); return s ? oficial(s.foto) || PH(s.foto).ref : ''; };
const fotoCap = (n) => { const ch = outCh.find((c) => c.n === +n); if (!ch) return ''; for (const s of ch.secciones) for (const c of s.fotos || []) if (oficial(c) && !PH(c).vid) return c; return ''; };
const deLista = (arr, id) => { const o = arr.find((x) => x.id === id); return o ? oficial(o.foto) : ''; };
const ILUS = {};
function ilustracion(v, ctx) {
  const f = String(v.ilus).replace(/[^\w.-]/g, '');
  if (!/\.svg$/i.test(f) || !fs.existsSync(path.join(ORIG, '90_Ilustraciones', f))) { console.warn('  Ilustración no encontrada: ' + f); return ''; }
  if (ILUS[f]) { addUso(ILUS[f], ctx.uso); return ILUS[f]; }
  counters.ILU = (counters.ILU || 0) + 1;
  const c = 'ILU-' + pad(counters.ILU);
  photos.push({ c, t: v.t || short(v.desc, 110), d: '90_Ilustraciones', f, ext: 'svg', tipo: 'I', usos: ctx.uso ? [ctx.uso] : [], comp: (v.desc || v.t || '') + ' Ilustración educativa elaborada para este manual a partir de la documentación oficial de Formlabs; no es una fotografía.', pag: ctx.pag || '', origen: 'Ilustración educativa del manual' });
  const web = path.join(ROOT, '02_Manual_Interactivo', 'assets', 'img', '90_Ilustraciones');
  fs.mkdirSync(web, { recursive: true }); fs.copyFileSync(path.join(ORIG, '90_Ilustraciones', f), path.join(web, f));
  ILUS[f] = c; return c;
}
function resolver(v, ctx) {
  if (!v) return '';
  if (Array.isArray(v)) { for (const x of v) { const c = resolver(x, ctx); if (c) return c; } return ''; }
  if (v.ilus) return ilustracion(v, ctx);
  if (v.c) return oficial(v.c);
  if (v.u) return reg(v.u, Object.assign({ t: short(v.desc, 110), comp: v.desc || '', def: 'F', revisada: true }, ctx)) || '';
  if (v.guia) return portadaGuia(v.guia);
  if (v.comp) return deLista(outComp, v.comp);
  if (v.defecto) return deLista(outDef, v.defecto);
  if (v.herramienta) return deLista(outTool, v.herramienta);
  if (v.cap) return fotoCap(v.cap);
  return '';
}
const nEx = { pasos: 0, general: 0, secciones: 0, catalogos: 0, mantenimiento: 0, diagnosticos: 0 };
// Pasos de guía: referencia oficial para la fotografía institucional pendiente
Object.keys(outG).forEach((gid) => outG[gid].pasos.forEach((s, i) => {
  const p = PH(s.foto); if (!p || !p.pend) return;
  const c = resolver((EXTRA.pasos || {})[gid + '/' + (i + 1)], { pre: 'R-' + gid, d: '30_Guias_Paso_a_Paso/' + gid, pag: pageOf(guias[gid].fuente), uso: 'ref:' + gid + '/' + (i + 1) });
  if (c && c !== s.foto) { p.ref = c; nEx.pasos++; }
}));
// Pasos sin referencia propia: imagen oficial general de su guía, etiquetada como general (la fotografía sigue pendiente)
Object.keys(outG).forEach((gid) => outG[gid].pasos.forEach((s) => {
  const p = PH(s.foto); if (!p || !p.pend || p.ref) return;
  const g = outG[gid].pasos.map((x) => oficial(x.foto)).find((c) => c && !PH(c).vid) || portadaGuia(gid);
  if (g && g !== s.foto) { p.ref = g; p.refGen = true; nEx.general++; }
}));
// Catálogos: errores, defectos, herramientas y componentes
[[outErr, 'error', 'ERR', '20_Diagnostico'], [outDef, 'defecto', 'DEF', '20_Diagnostico'], [outTool, 'herramienta', 'HER', '22_Herramientas'], [outComp, 'componente', 'CMP', '03_Componentes']].forEach(([arr, k, pre, d]) => arr.forEach((x) => {
  if (oficial(x.foto)) return;
  const c = resolver((EXTRA.catalogos || {})[k + ':' + x.id], { pre, d, pag: x.fuente || x.ref || '' });
  if (c) {
    x.foto = c; nEx.catalogos++;
    // El pie describía la falta de imagen: ahora muestra la imagen asignada y conserva la foto real pendiente, si la había.
    if (x.desc_img) { const m = String(x.desc_img).match(/Foto pendiente:\s*(.+)$/i); x.desc_img = PH(c).t + (m ? ' · Foto real pendiente: ' + m[1] : ''); }
  }
}));
// Secciones de capítulo sin imagen
outCh.forEach((ch) => ch.secciones.forEach((s) => {
  if ((s.fotos || []).some(oficial)) return;
  const c = resolver((EXTRA.secciones || {})[s.id], { pre: 'S' + pad(ch.n), d: capDir(ch.n), uso: s.id, pag: pageOf(s.fuentes) });
  if (c) { s.fotos = (s.fotos || []).filter(oficial).concat(c); addUso(c, s.id); nEx.secciones++; }
}));
// Mantenimiento: imagen indicada, portada de su guía o imagen del componente
const outMaint = maint.map((m) => {
  const o = Object.assign({}, m);
  o.foto = resolver((EXTRA.mantenimiento || {})[m.id], { pre: 'MNT', d: '19_Mantenimiento' }) || (m.guia ? portadaGuia(m.guia) : '') || resolver((EXTRA.mantenimiento_por_componente || {})[m.comp], {});
  if (o.foto) nEx.mantenimiento++; else delete o.foto;
  return o;
});
// Diagnóstico: imagen representativa de cada caso
const outDiag = diag.map((t) => {
  const o = Object.assign({}, t);
  o.foto = resolver((EXTRA.diagnosticos || {})[t.id], { pre: 'DIA', d: '20_Diagnostico' });
  if (o.foto) nEx.diagnosticos++; else delete o.foto;
  return o;
});

/* Referencias: todas las fuentes citadas, con título del índice de investigación. */
const idx = (() => { for (const f of [path.join(SRC, 'indice_fuentes.json'), path.join(SRC, '..', 'research', 'index.json')]) { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { /* siguiente */ } } return []; })();
const titleOf = {}; idx.forEach((a) => { titleOf[a.url] = a.title; titleOf[a.url.replace(/\/$/, '')] = a.title; });
const urls = new Set();
const addU = (u) => { if (typeof u === 'string' && /^https:\/\/(www\.)?(formlabs\.com|support\.formlabs\.com|media\.formlabs\.com)/.test(u)) urls.add(u.trim()); };
outCh.forEach((c) => c.secciones.forEach((s) => (s.fuentes || []).forEach(addU)));
Object.values(outG).forEach((g) => [].concat(g.fuente || []).forEach(addU));
[outErr, outTool, outDef, outComp].forEach((a) => a.forEach((x) => { addU(x.fuente); addU(x.ref); }));
outMat.forEach((m) => { addU(m.tds); addU(m.sds); });
washCure.forEach((w) => (w.fuentes || []).forEach(addU)); diag.forEach((t) => (t.fuentes || []).forEach(addU)); maint.forEach((m) => addU(m.ref));
const grp = (u) => /Safety-Data-Sheet|-SDS/i.test(u) ? 'Hojas de datos de seguridad (SDS)' : /-TDS/i.test(u) ? 'Hojas de datos técnicos (TDS)' : /\/support\//.test(u) ? 'Artículos de soporte de Formlabs' : 'Páginas oficiales de producto y especificaciones';
const PAGE_T = { '/3d-printers/resin/tech-specs/': 'Especificaciones técnicas de las impresoras de resina Formlabs', '/global/3d-printers/form-4/tech-specs/': 'Especificaciones técnicas de la Form 4', '/3d-printers/form-4/tech-specs/': 'Especificaciones técnicas de la Form 4', '/global/3d-printers/form-4/': 'Página oficial de la Form 4', '/3d-printers/form-4/': 'Página oficial de la Form 4' };
const fileT = (u) => { const pth = u.replace(/^https:\/\/[^/]+/, ''); if (PAGE_T[pth]) return PAGE_T[pth];
  let t = decodeURIComponent(u.split('/').filter(Boolean).pop()).replace(/\.pdf$/i, '').replace(/^-+/, '');
  const lang = /^ES-/.test(t) ? ' (español)' : /^ENUS-/.test(t) ? ' (inglés)' : ''; t = t.replace(/^(ES|ENUS)-/, '').replace(/-/g, ' ');
  if (/^Safety Data Sheet /.test(t)) return 'SDS' + lang + ': ' + t.replace(/^Safety Data Sheet /, '');
  if (/ TDS$/.test(t)) return 'TDS: ' + t.replace(/ TDS$/, '');
  return t; };
const referencias = Array.from(urls).map((u) => ({ g: grp(u), t: titleOf[u] || titleOf[u.replace(/\/$/, '')] || fileT(u), u })).sort((a, b) => (a.g + a.t).localeCompare(b.g + b.t));

/* ---------- Escritura de datos ---------- */
const HDR = (what) => '/* ' + what + '. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */\nvar FL4 = window.FL4 = window.FL4 || {};\n';
const W = (file, what, body) => { fs.writeFileSync(path.join(DATA, file), HDR(what) + body + '\n', 'utf8'); console.log('  data/' + file); };
const J = (o) => JSON.stringify(o, null, 1);
const pubPhotos = photos.map((p) => { const o = Object.assign({}, p); delete o.url; delete o.ext; return o; });
W('chapters.js', 'Capítulos del manual', 'FL4.chapters = ' + J(outCh) + ';');
W('guias.js', 'Guías paso a paso', 'FL4.guias = ' + J(outG) + ';');
W('photos.js', 'Imágenes oficiales y fotografías pendientes', 'FL4.photos = ' + J(pubPhotos) + ';');
W('components.js', 'Componentes de la Form 4', 'FL4.components = ' + J(outComp) + ';\nFL4.componentViews = ' + J(componentViews) + ';');
W('materials.js', 'Catálogo de resinas', 'FL4.materials = ' + J(outMat) + ';');
W('washcure.js', 'Tabla oficial de lavado y curado', 'FL4.washCure = ' + J(washCure) + ';');
W('defects.js', 'Defectos de impresión', 'FL4.defects = ' + J(outDef) + ';');
W('errors.js', 'Mensajes de error de la Form 4', 'FL4.errors = ' + J(outErr) + ';');
W('tools.js', 'Herramientas, consumibles y repuestos', 'FL4.tools = ' + J(outTool) + ';');
W('diagnostics.js', 'Árboles de diagnóstico', 'FL4.diagTrees = ' + J(outDiag) + ';');
W('maintenance.js', 'Programa de mantenimiento', 'FL4.maintActivities = ' + J(outMaint) + ';');
W('verify.js', 'Datos por verificar', 'FL4.verify = ' + J(verify) + ';');
W('referencias.js', 'Referencias citadas', 'FL4.referencias = ' + J(referencias) + ';');
fs.writeFileSync(path.join(__dirname, 'imagenes_descarga.json'), JSON.stringify(photos.filter((p) => !p.pend && p.url).map((p) => ({ c: p.c, d: p.d, ext: p.ext, f: p.f, url: p.url, vid: !!p.vid })), null, 1));

console.log('Capítulos', outCh.length, '· secciones', outCh.reduce((a, c) => a + c.secciones.length, 0), '· guías', Object.keys(outG).length, '· pasos', Object.values(outG).reduce((a, g) => a + g.pasos.length, 0));
console.log('Imágenes complementarias:', JSON.stringify(nEx));
if (excluidas.length) console.log('Imágenes retiradas tras revisión:', excluidas.map((x) => x.c + ' (' + x.motivo + ')').join('; '));
console.log('Imágenes oficiales', photos.filter((p) => !p.pend).length, '(videos', photos.filter((p) => p.vid).length + ') · pendientes', photos.filter((p) => p.pend).length, '· referencias', referencias.length);

/* ---------- Descarga de originales ---------- */
if (NO_DL) process.exit(0);
const list = photos.filter((p) => !p.pend && p.url);
let i = 0, ok = 0, skip = 0, fail = [];
async function one(p) {
  const dir = path.join(ORIG, p.d); fs.mkdirSync(dir, { recursive: true });
  const out = path.join(dir, p.c + '.' + p.ext);
  if (fs.existsSync(out) && fs.statSync(out).size > 0) { skip++; return; }
  for (let t = 0; t < 3; t++) {
    try {
      const r = await fetch(p.url, { headers: { 'User-Agent': 'Mozilla/5.0 (manual interno)' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const b = Buffer.from(await r.arrayBuffer()); if (!b.length) throw new Error('vacío');
      fs.writeFileSync(out, b); ok++; return;
    } catch (e) { if (t === 2) fail.push(p.c + ' ' + p.url + ' → ' + e.message); else await new Promise((res) => setTimeout(res, 1500)); }
  }
}
(async () => {
  const workers = Array.from({ length: 6 }, async () => { while (i < list.length) { const p = list[i++]; await one(p); } });
  await Promise.all(workers);
  // Logotipo oficial de Formlabs (versión blanca del sitio web). Confirmar su uso con comunicación corporativa.
  const lg = path.join(ORIG, '23_Logotipos'); fs.mkdirSync(lg, { recursive: true });
  for (const [u, f] of [['https://formlabs.com/logo_white.svg', 'formlabs-logo-blanco.svg'], ['https://formlabs.com/logo.svg', 'formlabs-logo.svg']]) {
    if (fs.existsSync(path.join(lg, f))) continue;
    try { const r = await fetch(u); if (r.ok) { const t = await r.text(); if (/<svg/i.test(t)) fs.writeFileSync(path.join(lg, f), t); else fail.push(f + ' no es SVG'); } else fail.push(f + ' HTTP ' + r.status); } catch (e) { fail.push(f + ' ' + e.message); }
  }
  console.log('Descargadas', ok, '· ya existentes', skip, '· fallidas', fail.length);
  if (fail.length) { console.log(fail.join('\n')); fs.writeFileSync(path.join(__dirname, 'descargas_fallidas.txt'), fail.join('\n')); }
})();
