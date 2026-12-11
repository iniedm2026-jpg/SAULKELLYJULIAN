/* =====================================================================
   Construye la lista de imágenes (códigos H2S_### y nombres de archivo)
   a partir de fuente_fotografias.js. La usan generar.js y descargar_imagenes.js.
   ===================================================================== */
'use strict';
const { ESTADOS, ANGULOS, CARPETAS } = require('./fuente_fotografias.js');

const STOP = new Set(['de', 'del', 'la', 'el', 'los', 'las', 'y', 'en', 'con', 'a', 'al', 'por', 'para', 'un', 'una', 'o', 'e', 'su', 'sus']);
const KEEP = new Set(['mm']);
const WIKI = 'https://wiki.bambulab.com/en/';

function slug(t) {
  const clean = t.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ñ/gi, 'n')
    .replace(/(\d)\.(\d)/g, '$1$2').replace(/[›«»()\/:,.;"'¿?¡!]/g, ' ').replace(/-/g, '');
  const words = clean.split(/\s+/).filter(Boolean).filter((w) => !STOP.has(w.toLowerCase()));
  const out = [];
  for (const w of words) {
    const ww = KEEP.has(w.toLowerCase()) ? w.toLowerCase() : (/^[A-Z0-9]+$/.test(w) || /\d/.test(w) ? w : w.charAt(0).toUpperCase() + w.slice(1));
    if ((out.join('_') + '_' + ww).length > 52) break;
    out.push(ww);
  }
  return out.join('_').replace(/[^A-Za-z0-9_]/g, '');
}

const photos = [];
let n = 0;
CARPETAS.forEach((carp) => {
  carp.filas.forEach((r) => {
    const [k, t, tipo, sec, usos, comp, est, fin, p, extra] = r;
    const x = extra || {};
    n++;
    const c = 'H2S_' + String(n).padStart(3, '0');
    const ext = x.ext || (tipo === 'B' || tipo === 'L' ? 'png' : 'jpg');
    photos.push({
      c, k, t, f: c + '_' + slug(t) + '.' + ext, d: carp.d, tipo, sec,
      usos: (usos || '').split(/\s+/).filter(Boolean), comp, est, fin, p,
      cond: x.cond || '', nota: x.nota || '', hero: !!x.hero, logo: !!x.logo,
      src: x.src || '', pag: x.pag ? (/^https?:/.test(x.pag) ? x.pag : WIKI + x.pag) : '', frame: x.frame == null ? null : x.frame,
      origen: x.logo ? (x.src ? 'Sitio oficial de la ACP (pancanal.com)' : 'Institucional (ACP)') : (x.src ? 'Bambu Lab Wiki' : 'Por definir')
    });
  });
});

module.exports = { ESTADOS, ANGULOS, CARPETAS, photos, slug };
