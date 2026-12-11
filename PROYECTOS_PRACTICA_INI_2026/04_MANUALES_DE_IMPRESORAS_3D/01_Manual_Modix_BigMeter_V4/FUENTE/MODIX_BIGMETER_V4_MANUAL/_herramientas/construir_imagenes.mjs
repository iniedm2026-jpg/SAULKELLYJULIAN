// Construye el catálogo de imágenes del manual a partir de las claves usadas en los datos.
//  - Asigna códigos MDX-### en orden de primera aparición (capítulos, guías, componentes, defectos, herramientas…).
//  - Copia la imagen maestra (≤1600 px) a 03_Imagenes_Modix/<carpeta>/ y la copia web (≤1200 px) a assets/img/fotos/.
//  - Genera data/photos.js (ficha de cada imagen) y _herramientas/salida/imagenes.json (para la lista maestra).
// Uso: node construir_imagenes.mjs --fuente <carpeta con img_raw, img_web, modix_*>
// Requiere Python con Pillow (py -I redimensionar.py). No descarga nada.
import { readFileSync, readdirSync, existsSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { join, dirname, extname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import vm from 'node:vm';

const AQUI = dirname(fileURLToPath(import.meta.url));
const RAIZ = join(AQUI, '..');
const APP = join(RAIZ, '02_Manual_Interactivo');
const DATA = join(APP, 'data');
const arg = (n) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
const FUENTE = arg('--fuente') || process.env.MDX_FUENTES;
if (!FUENTE || !existsSync(join(FUENTE, 'img_raw'))) { console.error('Indique --fuente <carpeta con img_raw>'); process.exit(1); }
const FECHA = '2026-12-03';

/* ---------- Cargar datos ---------- */
const ctx = { console }; ctx.window = ctx; vm.createContext(ctx);
const archivos = ['_base.js', ...readdirSync(DATA).filter((f) => f.endsWith('.js') && f !== '_base.js' && f !== 'photos.js').sort(), ...readdirSync(join(DATA, 'caps')).filter((f) => f.endsWith('.js')).sort().map((f) => 'caps/' + f)];
for (const f of archivos) vm.runInContext(readFileSync(join(DATA, f), 'utf8'), ctx, { filename: f });
const M = ctx.MDX;
const plain = (s) => String(s || '').replace(/\*\*|`/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\{[A-Z]+\}/g, '').replace(/\s+/g, ' ').trim();
const ES_CLAVE = (k) => typeof k === 'string' && /^(C\d+|E\d+|W:[\w.-]+)$/.test(k);

/* ---------- Recorrer usos en orden ---------- */
const usos = new Map(); // clave → { caps:Set, usos:[], tit, carpeta }
function uso(k, cap, h, t, carpeta, capNum) {
  if (!ES_CLAVE(k)) return;
  let u = usos.get(k);
  if (!u) { u = { k, caps: new Set(), usos: [], tit: '', carpeta }; usos.set(k, u); }
  if (capNum) u.caps.add(capNum);
  if (!u.usos.some((x) => x.h === h)) u.usos.push({ h, t });
  if (!u.tit && cap) u.tit = plain(cap).replace(/\s*\((Modix|Duet3D)\)\.?$/i, '').slice(0, 160);
}
function bloques(bs, h, t, carpeta, capNum) {
  for (const b of bs || []) {
    if (!Array.isArray(b)) continue;
    if (b[0] === 'fig') uso(b[1], b[2], h, t, carpeta, capNum);
    else if (b[0] === 'figs') for (const x of b[1] || []) uso(x[0], x[1], h, t, carpeta, capNum);
    else if (b[0] === 'pasos') for (const p of b[1] || []) if (p && p.img) uso(p.img, p.t, h, t, carpeta, capNum);
  }
}
const CARPETA_CAP = { intro: '01_Fotografias_Generales', seguridad: '02_Seguridad', especificaciones: '03_Componentes', ensamblaje: '04_Ensamblaje', encendido: '05_Encendido', pantalla: '06_Pantalla', dwc: '07_Duet_Web_Control', red: '08_Conexion',
  materiales: '09_Filamentos', filamento: '09_Filamentos', bltouch: '10_BLTouch', calibracion: '11_Bed_Leveling', idex: '12_IDEX', 'modos-idex': '12_IDEX', cama: '11_Bed_Leveling', laminador: '13_Laminadores', laminado: '13_Laminadores',
  'primera-impresion': '14_Primera_Impresion', monitoreo: '14_Primera_Impresion', calidad: '21_Defectos_Impresion', 'mant-plan': '15_Mantenimiento', 'mant-extrusores': '17_Extrusores', 'mant-hotends': '18_Boquillas', 'mant-guias': '15_Mantenimiento',
  'mant-husillos': '16_Husillos', 'mant-correas': '15_Mantenimiento', 'mant-sensores': '19_Sensores', 'mant-electronica': '20_Electronica', 'mant-estructura': '15_Mantenimiento', finales: '19_Sensores', resolucion: '15_Mantenimiento',
  gcode: '07_Duet_Web_Control', archivos: '20_Electronica', firmware: '20_Electronica', herramientas: '22_Herramientas' };
const caps = [...(M.caps || [])].sort((a, b) => a.n - b.n);
for (const c of caps) {
  const carp = CARPETA_CAP[c.id] || '01_Fotografias_Generales';
  if (c.portada) uso(c.portada, c.t, '#/cap/' + c.id, 'Cap. ' + c.n + ' · ' + c.t, carp, c.n);
  for (const s of c.secs || []) bloques(s.b, '#/cap/' + c.id + '/' + s.id, 'Cap. ' + c.n + ' · ' + s.t, carp, c.n);
}
for (const g of M.guias || []) {
  const h = '#/guia/' + g.id, t = 'Guía: ' + g.t;
  if (g.portada) uso(g.portada, g.t, h, t, '30_Guias_Paso_a_Paso');
  (g.pasos || []).forEach((p) => { if (p.img) uso(p.img, p.t, h, t, '30_Guias_Paso_a_Paso'); bloques(p.b, h, t, '30_Guias_Paso_a_Paso'); });
  bloques(g.b, h, t, '30_Guias_Paso_a_Paso');
}
for (const v of M.vistasComp || []) uso(v.img, v.t + '. ' + (v.desc || ''), '#/componentes?v=' + v.id, 'Visor de componentes: ' + v.t, '03_Componentes');
for (const c of M.comps || []) uso(c.img, c.n, '#/componentes?c=' + c.id, 'Componente: ' + c.n, '03_Componentes');
for (const d of M.defectos || []) { uso(d.img, d.imgPie || d.t, '#/defectos?d=' + d.id, 'Defecto: ' + d.t, '21_Defectos_Impresion'); for (const x of d.figs || []) uso(x[0], x[1], '#/defectos?d=' + d.id, 'Defecto: ' + d.t, '21_Defectos_Impresion'); }
for (const h of M.herramientas || []) uso(h.img, h.n, '#/herramientas-galeria?h=' + h.id, 'Herramienta: ' + h.n, '22_Herramientas');
for (const m of M.materiales || []) uso(m.img, m.n, '#/materiales?m=' + m.id, 'Material: ' + m.n, '09_Filamentos');
for (const a of M.mants || []) uso(a.img, a.n, '#/calendario?a=' + a.id, 'Mantenimiento: ' + a.n, '15_Mantenimiento');

/* ---------- Resolver archivos de origen ---------- */
const FI = join(AQUI, 'fuentes_imagenes');
const mapaC = JSON.parse(readFileSync(join(FI, 'mapa_C.json'), 'utf8'));
const mapaE = JSON.parse(readFileSync(join(FI, 'mapa_E.json'), 'utf8'));
const indice = JSON.parse(readFileSync(join(FUENTE, 'img_raw', '_indice.json'), 'utf8'));
const urlDe = new Map(indice.map(([u, p, f]) => [p + '/' + f, u]));
// Páginas rastreadas: «# Título» + URL en la segunda línea.
const paginas = [];
for (const d of ['modix_sitio', 'modix_ens', 'modix_web', 'modix_wb']) {
  const dir = join(FUENTE, d); if (!existsSync(dir)) continue;
  for (const f of readdirSync(dir).filter((x) => x.endsWith('.txt'))) {
    const txt = readFileSync(join(dir, f), 'utf8'), l = txt.split(/\r?\n/);
    paginas.push({ f: d + '/' + f, tit: (l[0] || '').replace(/^#\s*/, ''), url: (l[1] || '').trim(), txt });
  }
}
const paginaPorSlug = (slug) => paginas.find((p) => /support\.modix3d\.com/.test(p.url) && p.url.replace(/\/$/, '').endsWith('/' + slug));
const V4 = /v4|idex|meter|griffin|crash-detector|safety|warning|downloads|petg|touchscreen|power-supply|timing-belts|pulley|primary-printhead/;
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const DER_MODIX = '© Modix Modular Technologies Ltd. Imagen del centro de soporte o del sitio web de Modix, usada con fines internos de capacitación. No redistribuir públicamente sin autorización de Modix.';
function resolver(k) {
  if (k.startsWith('W:')) {
    const f = k.slice(2), stem = f.replace(/\.[a-z]+$/i, '').replace(/-scaled$/, '');
    let url = '', pag = '', tit = '';
    for (const p of paginas) { const m = p.txt.match(new RegExp('https?://[^\\s"\')]*' + esc(stem) + '[^\\s"\')]*', 'i')); if (m) { url = m[0]; pag = p.url; tit = p.tit; if (/modix3d\.com\/(big-meter|generation4|tech-specs)/.test(p.url)) break; } }
    return { src: join(FUENTE, 'img_web', f), orig: f, url, pag, pagTit: tit, fuente_txt: /web\.archive\.org/.test(pag) ? 'Copia archivada de modix3d.com (Internet Archive)' : 'Sitio web de Modix (modix3d.com)', est: 'Verificada' };
  }
  const m = (k[0] === 'C' ? mapaC : mapaE)[k.slice(1)];
  if (!m) return null;
  const [slug, file] = m, p = paginaPorSlug(slug);
  return { src: join(FUENTE, 'img_raw', slug, file), orig: file, url: urlDe.get(slug + '/' + file) || '', pag: p ? p.url : 'https://www.support.modix3d.com/' + slug + '/', pagTit: p ? p.tit : slug,
    fuente_txt: 'Centro de soporte de Modix (support.modix3d.com)' + (p ? ': ' + p.tit : ''), est: V4.test(slug) ? 'Verificada' : 'Referencial (página general de Modix, no exclusiva de la V4)' };
}

/* ---------- Trabajos de conversión ---------- */
const FOTOS = join(APP, 'assets', 'img', 'fotos');
mkdirSync(FOTOS, { recursive: true });
for (const f of readdirSync(FOTOS)) rmSync(join(FOTOS, f));
const MAESTRAS = join(RAIZ, '03_Imagenes_Modix');
for (const d of readdirSync(MAESTRAS)) { if (d === '23_Logos' || d === '01_Fotografias_Generales') { for (const f of readdirSync(join(MAESTRAS, d))) if (/^MDX-\d+/.test(f)) rmSync(join(MAESTRAS, d, f)); continue; } for (const f of readdirSync(join(MAESTRAS, d))) if (/^MDX-\d+/.test(f)) rmSync(join(MAESTRAS, d, f)); }
const trabajos = [], fichas = [], faltan = [];
let n = 0;
for (const u of usos.values()) {
  const r = resolver(u.k);
  if (!r || !existsSync(r.src)) { faltan.push(u.k + (r ? ' → ' + r.src : '')); continue; }
  const c = 'MDX-' + String(++n).padStart(3, '0');
  const slug = basename(r.orig, extname(r.orig)).replace(/^\d{4}_\d{2}_/, '').replace(/-scaled$/, '').replace(/[^\w-]+/g, '_').replace(/_+/g, '_').slice(0, 48);
  trabajos.push({ c, src: r.src, web: join(FOTOS, c), master: join(MAESTRAS, u.carpeta, c + '_' + slug) });
  fichas.push({ c, k: u.k, t: u.tit || slug, d: '03_Imagenes_Modix/' + u.carpeta, url: r.url, pag: r.pag, fuente: 'MODIX', fuente_txt: r.fuente_txt, autor: '© Modix', fecha: FECHA, der: DER_MODIX, est: r.est,
    caps: [...u.caps].sort((a, b) => a - b).map((x) => 'Cap. ' + x), usos: u.usos, orig: r.orig, carpeta: u.carpeta });
}
const SAL = join(AQUI, 'salida'); mkdirSync(SAL, { recursive: true });
writeFileSync(join(SAL, 'trabajos.json'), JSON.stringify(trabajos), 'utf8');
const py = spawnSync('py', ['-I', join(AQUI, 'redimensionar.py'), join(SAL, 'trabajos.json'), join(SAL, 'resultado.json')], { encoding: 'utf8', maxBuffer: 1 << 26 });
if (py.status !== 0) { console.error(py.stdout, py.stderr); process.exit(1); }
const res = JSON.parse(readFileSync(join(SAL, 'resultado.json'), 'utf8'));
let bytesWeb = 0;
for (const f of fichas) {
  const r = res[f.c]; if (!r) { faltan.push(f.k + ' (conversión)'); continue; }
  f.f = r.web; f.w = r.w; f.h = r.h; f.mf = r.master; f.mw = r.mw; f.mh = r.mh; bytesWeb += r.bytes;
}
const ok = fichas.filter((f) => f.f);
const pub = ok.map(({ c, k, f, t, d, w, h, url, pag, fuente, fuente_txt, autor, fecha, der, est, caps, usos }) => ({ c, k, f, t, d, w, h, url, pag, fuente, fuente_txt, autor, fecha, der, est, caps, usos }));
writeFileSync(join(DATA, 'photos.js'), '/* Catálogo de imágenes generado por _herramientas/construir_imagenes.mjs. No editar a mano. */\nMDX.fotos = ' + JSON.stringify(pub) + ';\n', 'utf8');
writeFileSync(join(SAL, 'imagenes.json'), JSON.stringify(ok, null, 1), 'utf8');
console.log(`Imágenes: ${ok.length} (web ${(bytesWeb / 1048576).toFixed(1)} MB). Claves sin archivo: ${faltan.length}` + (faltan.length ? '\n  ' + faltan.join('\n  ') : ''));
