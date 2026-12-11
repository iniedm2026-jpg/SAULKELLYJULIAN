#!/usr/bin/env node
/* =====================================================================
   Importa las guías paso a paso (traducciones internas de la wiki oficial
   de Bambu Lab) desde _herramientas/guias_fuente/<id>.json y genera:
     - 02_Prototipo_Navegable/data/guias.js   (H2S.guias y H2S.guiaFotos)
     - BAMBULAB_H2S_MANUAL/30_Guias_Paso_a_Paso/<cap>_<id>/GP_###_*.jpg
     - 01_Documentos_Fase1/09_Revision_Guias_Paso_a_Paso.html (dudas y descartes)
   Si la imagen de un paso ya está en la lista maestra (misma URL y fotograma),
   se reutiliza esa imagen y no se descarga otra vez.

   Uso (desde la carpeta H2S_Manual_Fase1):
     node _herramientas/importar_guias.js            importa y descarga lo que falta
     node _herramientas/importar_guias.js --sin-red  solo regenera los datos
   Requisitos: Node 18 o superior y Windows PowerShell (para convertir imágenes).
   ===================================================================== */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { photos } = require('./lista_imagenes.js');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(__dirname, 'guias_fuente');
const APP = path.join(ROOT, '02_Prototipo_Navegable');
const FOTOS = path.join(ROOT, 'BAMBULAB_H2S_MANUAL');
const DOCS = path.join(ROOT, '01_Documentos_Fase1');
const CARP = '30_Guias_Paso_a_Paso';
const WIKI = 'https://wiki.bambulab.com/en/';
const PERMITIDOS = ['https://wiki.bambulab.com', 'https://public-cdn.bblmw.com'];
const MAX = 1600;
const sinRed = process.argv.includes('--sin-red');

const pad = (n, w) => String(n).padStart(w || 3, '0');
const slug = (s) => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ñ/gi, 'n').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 42);
const limpia = (s) => (s == null ? s : String(s).replace(/\bla wiki\b/g, 'la documentación oficial').replace(/\bLa wiki\b/g, 'La documentación oficial').replace(/\bde la wiki\b/g, 'oficial'));
const avs = (a) => (a || []).filter((x) => x && x.txt).map((x) => ({ nivel: String(x.nivel || 'NOTA').toUpperCase(), txt: limpia(x.txt) }));

// Orden de presentación dentro de cada capítulo (las demás van después, por nombre).
const ORDEN = ['desembalaje-instalacion', 'desembalaje-fijaciones', 'desembalaje-portabobinas', 'desembalaje-primer-encendido', 'ams-conexion',
  'primera-impresion-ams', 'primera-impresion-externa', 'cambio-hotend-oficial', 'boquilla-obstruida', 'cold-pull', 'acumulacion-hotend', 'limpieza-extrusor', 'atasco-extrusion',
  'limpieza-puerta-pantalla-cama', 'limpieza-cabezal', 'limpieza-boquilla-bloque-calefactor', 'limpieza-interior-camara', 'limpieza-sensores-llama-camaras',
  'limpieza-cubierta-filtro-carbon', 'cambio-filtro-aire', 'limpieza-rejillas-ventilador-extraccion', 'cambio-tira-limpiadora', 'cambio-limpiador-purga',
  'limpieza-lubricacion-ejes', 'tension-correas', 'embalaje-traslado', 'embalaje-traslado-caja', 'contenido-caja',
  'laser-kit-actualizacion', 'laser-kit-actualizacion-2', 'laser-kit-actualizacion-3', 'laser-kit-actualizacion-4', 'laser-kit-actualizacion-5',
  'laser-instalacion-modulo', 'laser-instalacion-modulo-2', 'limpieza-base-modulo-laser'];

// ---- 1. Leer y validar
const errores = [], avisos = [];
const archivos = fs.readdirSync(SRC).filter((f) => f.endsWith('.json') && !f.startsWith('_'));
const fuentes = [];
archivos.forEach((f) => {
  let g;
  try { g = JSON.parse(fs.readFileSync(path.join(SRC, f), 'utf8')); } catch (e) { errores.push(f + ': JSON no válido (' + e.message + ')'); return; }
  const id = g.id || f.replace(/\.json$/, '');
  if (!/^[a-z0-9-]+$/.test(id)) { errores.push(f + ': id no válido'); return; }
  if (!Array.isArray(g.pasos) || !g.pasos.length) { errores.push(id + ': sin pasos'); return; }
  const malos = g.pasos.map((p, i) => (!p.img ? 'paso ' + (i + 1) + ' sin imagen' : !PERMITIDOS.includes(new URL(p.img).origin) ? 'paso ' + (i + 1) + ' con origen no permitido' : '')).filter(Boolean);
  if (malos.length) { errores.push(id + ': ' + malos.join(', ')); return; }
  const txt = JSON.stringify([g.t, g.intro, g.cuando, g.herr, g.av, g.pasos.map((p) => [p.t, p.txt, p.puntos, p.av]), g.verificacion]);
  if (/https?:\/\//.test(txt)) avisos.push(id + ': el texto contiene una URL');
  fuentes.push(Object.assign({}, g, { id }));
});
fuentes.sort((a, b) => (+a.cap - +b.cap) || ((ORDEN.indexOf(a.id) + 1 || 999) - (ORDEN.indexOf(b.id) + 1 || 999)) || a.id.localeCompare(b.id));

// ---- 2. Imágenes: reutilizar las de la lista maestra o crear fichas nuevas
const maestra = new Map();
photos.forEach((p) => { if (p.src) maestra.set(p.src + '|' + (p.frame == null ? '' : p.frame), p.k); });
const nuevas = new Map(); // src|frame -> ficha
let n = 0, reutMaestra = 0, reutGuias = 0;
const guias = {};
fuentes.forEach((g) => {
  const cap = +g.cap;
  const pasos = g.pasos.map((p, i) => {
    const key = p.img + '|' + (p.frame == null ? '' : p.frame);
    let foto;
    if (maestra.has(key)) { foto = maestra.get(key); reutMaestra++; }
    else if (nuevas.has(key)) { foto = nuevas.get(key).k; reutGuias++; }
    else {
      n++;
      const c = 'GP_' + pad(n);
      const ficha = {
        c, k: 'g.' + g.id + '.' + (i + 1), t: limpia(p.t), f: c + '_' + slug(p.t) + '.jpg', d: CARP + '/' + pad(cap, 2) + '_' + g.id,
        tipo: 'S', sec: String(cap), usos: [], comp: limpia(p.img_desc || ''), est: '', fin: 'Paso ' + (i + 1) + ' de la guía «' + limpia(g.t) + '»',
        p: 'M', cond: '', nota: '', hero: false, logo: false, pag: WIKI + g.fuente.split(';')[0].trim(), frame: p.frame == null ? null : p.frame,
        origen: 'Bambu Lab Wiki', ang: 'Paso del procedimiento oficial', guia: g.id, src: p.img
      };
      nuevas.set(key, ficha); foto = ficha.k;
    }
    const o = { t: limpia(p.t), txt: limpia(p.txt || ''), foto, desc: limpia(p.img_desc || '') };
    if (p.puntos && p.puntos.length) o.puntos = p.puntos.map(limpia);
    if (p.herr && p.herr.length) o.herr = p.herr.map(limpia);
    const a = avs(p.av); if (a.length) o.av = a;
    return o;
  });
  guias[g.id] = {
    t: limpia(g.t), cap, nivel: g.nivel || 'Básico', tiempo: g.tiempo || 'No indicado', intro: limpia(g.intro || ''), cuando: limpia(g.cuando || ''),
    herr: (g.herr || []).map(limpia), av: avs(g.av), pasos, verificacion: limpia(g.verificacion || ''),
    fuenteTitulo: g.fuente_titulo || '', actualizada: g.fuente_actualizada ? String(g.fuente_actualizada).slice(0, 10) : '', fuente: g.fuente || ''
  };
});
const fichas = Array.from(nuevas.values());

// ---- 3. Descargar y convertir las imágenes que faltan
(async () => {
  const pend = fichas.filter((p) => !fs.existsSync(path.join(FOTOS, p.d, p.f)));
  console.log('Guías: ' + fuentes.length + ' · pasos: ' + fuentes.reduce((a, g) => a + g.pasos.length, 0) + ' · imágenes propias: ' + fichas.length +
    ' (reutilizadas de la lista maestra: ' + reutMaestra + ', repetidas entre guías: ' + reutGuias + ') · por descargar: ' + pend.length);
  if (pend.length && !sinRed) {
    const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'h2s_guias_'));
    const jobs = [];
    for (const p of pend) {
      try {
        const res = await fetch(p.src, { headers: { 'User-Agent': 'Mozilla/5.0 (manual-h2s)' } });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const sext = (decodeURIComponent(p.src).match(/\.(png|jpe?g|webp|gif)\s*$/i) || [, 'bin'])[1].toLowerCase();
        const tmp = path.join(TMP, p.c + '.' + sext);
        fs.writeFileSync(tmp, Buffer.from(await res.arrayBuffer()));
        fs.mkdirSync(path.join(FOTOS, p.d), { recursive: true });
        jobs.push({ code: p.c, in: tmp, out: path.join(FOTOS, p.d, p.f), fmt: 'jpg', max: MAX, frame: p.frame });
        process.stdout.write('.');
      } catch (e) { errores.push(p.c + ' (' + p.guia + ') — ' + e.message + ' — ' + p.src); }
    }
    console.log('');
    if (jobs.length) {
      const jf = path.join(TMP, 'trabajos.json');
      fs.writeFileSync(jf, JSON.stringify(jobs), 'utf8');
      const r = spawnSync('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'convertir_imagenes.ps1'), '-Trabajos', jf], { encoding: 'utf8', maxBuffer: 1 << 26 });
      const out = (r.stdout || '') + (r.stderr || '');
      out.split(/\r?\n/).filter((l) => /^ERROR/.test(l)).forEach((l) => errores.push(l));
      console.log('Convertidas: ' + out.split(/\r?\n/).filter((l) => /^OK/.test(l)).length);
    }
    fs.rmSync(TMP, { recursive: true, force: true });
  }
  const faltan = fichas.filter((p) => !fs.existsSync(path.join(FOTOS, p.d, p.f)));
  if (faltan.length) avisos.push(faltan.length + ' imágenes de guías no están en la carpeta: ' + faltan.slice(0, 6).map((p) => p.c).join(', '));

  // ---- 4. data/guias.js
  const js = '/* Guías paso a paso: traducción interna de procedimientos oficiales de Bambu Lab para la H2S\n' +
    '   (una sola boquilla). Generado por _herramientas/importar_guias.js el ' + new Date().toISOString().slice(0, 10) + '. No editar a mano:\n' +
    '   modifique _herramientas/guias_fuente/<id>.json y vuelva a ejecutar el importador.\n' +
    '   Imágenes © Bambu Lab, uso interno de capacitación. */\n' +
    'var H2S = window.H2S = window.H2S || {};\n' +
    'H2S.guias = ' + JSON.stringify(guias, null, 1) + ';\n' +
    'H2S.guiaFotos = ' + JSON.stringify(fichas.map((p) => { const o = Object.assign({}, p); delete o.src; return o; })) + ';\n';
  fs.writeFileSync(path.join(APP, 'data', 'guias.js'), js);

  // ---- 5. Documento de revisión (dudas y descartes de cada guía)
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const html = '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Revisión de las guías paso a paso</title>' +
    '<style>body{font-family:"Segoe UI",system-ui,sans-serif;margin:0;background:#F4F6F8;color:#1A1E23}main{max-width:1000px;margin:0 auto;padding:28px 20px 60px}' +
    'header{display:flex;align-items:center;gap:16px;border-bottom:3px solid #0B4F8C;padding-bottom:14px;margin-bottom:18px}header img{height:44px}h1{margin:0;font-size:1.5rem}' +
    '.g{background:#fff;border:1px solid #E0E4E9;border-radius:12px;padding:14px 18px;margin:12px 0;break-inside:avoid}.g h2{font-size:1.05rem;margin:0 0 4px}.m{color:#6A737E;font-size:.85rem}' +
    'ul{margin:6px 0 0;padding-left:20px;font-size:.9rem}li{margin:3px 0}.b{display:inline-block;font-size:.72rem;font-weight:700;padding:2px 8px;border-radius:99px;background:#E8F1FA;color:#0B4F8C;margin-right:6px}' +
    '.chk{display:inline-block;width:14px;height:14px;border:1.5px solid #888;border-radius:3px;vertical-align:-2px;margin-right:6px}@media print{body{background:#fff}.g{border-color:#bbb}}</style></head><body><main>' +
    '<header><img src="../02_Prototipo_Navegable/assets/img/logo-acp.png" alt="Canal de Panamá"><div><h1>Revisión de las guías paso a paso</h1><div class="m">Manual Bambu Lab H2S · División de Ingeniería · ' + new Date().toISOString().slice(0, 10) + '</div></div></header>' +
    '<p>Cada guía es una traducción interna de un procedimiento oficial de Bambu Lab para la H2S. Las imágenes que mostraban la H2D u otra impresora se descartaron. Antes de usar una guía en el equipo, un técnico debe revisar sus <b>dudas</b> y marcarla como aprobada.</p>' +
    '<p class="m">' + fuentes.length + ' guías · ' + fuentes.reduce((a, g) => a + g.pasos.length, 0) + ' pasos · ' + fichas.length + ' imágenes propias en <span style="font-family:monospace">BAMBULAB_H2S_MANUAL/' + CARP + '/</span>. Imágenes y procedimientos © Bambu Lab.</p>' +
    fuentes.map((g) => '<div class="g"><h2><span class="chk"></span>' + esc(limpia(g.t)) + '</h2><div class="m"><span class="b">Cap. ' + g.cap + '</span>' + g.pasos.length + ' pasos · nivel ' + esc(g.nivel) + ' · origen: «' + esc(g.fuente_titulo || '') + '» (página ' + esc(g.fuente) + ')' + (g.fuente_actualizada ? ', actualizada el ' + esc(String(g.fuente_actualizada).slice(0, 10)) : '') + '</div>' +
      ((g.dudas || []).length ? '<b style="font-size:.85rem">Dudas por confirmar</b><ul>' + g.dudas.map((d) => '<li>' + esc(limpia(d)) + '</li>').join('') + '</ul>' : '<p class="m">Sin dudas registradas.</p>') +
      ((g.descartadas || []).length ? '<b style="font-size:.85rem">Imágenes descartadas</b><ul>' + g.descartadas.map((d) => '<li>' + esc(d.motivo || '') + '</li>').join('') + '</ul>' : '') + '</div>').join('') +
    '</main></body></html>';
  fs.writeFileSync(path.join(DOCS, '09_Revision_Guias_Paso_a_Paso.html'), html);

  if (avisos.length) console.log('Avisos:\n - ' + avisos.join('\n - '));
  if (errores.length) { console.log('Con problemas (' + errores.length + '):\n - ' + errores.join('\n - ')); process.exitCode = 1; }
  else console.log('Listo: data/guias.js y 01_Documentos_Fase1/09_Revision_Guias_Paso_a_Paso.html');
})();
