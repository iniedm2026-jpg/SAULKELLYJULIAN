#!/usr/bin/env node
/* =====================================================================
   Descarga las imágenes oficiales de la lista maestra y las guarda en
   BAMBULAB_H2S_MANUAL/<carpeta>/<nombre exacto>, convertidas a JPG (fotografías)
   o PNG (capturas) con un lado mayor de 1920 px como máximo. WebP y GIF animados se
   convierten tomando un fotograma (el indicado en «frame» o el del medio).

   Uso (desde la carpeta H2S_Manual_Fase1):
     node _herramientas/descargar_imagenes.js            solo las que faltan
     node _herramientas/descargar_imagenes.js --forzar   vuelve a descargar todas
   Requisitos: Node 18 o superior y Windows PowerShell (System.Drawing).
   Después ejecute:  node _herramientas/generar.js
   ===================================================================== */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { photos } = require('./lista_imagenes.js');

const ROOT = path.resolve(__dirname, '..');
const FOTOS = path.join(ROOT, 'BAMBULAB_H2S_MANUAL');
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'h2s_img_'));
const forzar = process.argv.includes('--forzar');
const MAX = 1920;
const PERMITIDOS = ['https://wiki.bambulab.com', 'https://public-cdn.bblmw.com'];
const PERMITIDOS_LOGO = ['https://pancanal.com']; // solo para el logotipo institucional (sitio oficial de la ACP)

(async () => {
  const jobs = [];
  const fallos = [];
  const pend = photos.filter((p) => p.src && (forzar || !fs.existsSync(path.join(FOTOS, p.d, p.f))));
  console.log('Imágenes con fuente oficial: ' + photos.filter((p) => p.src).length + ' · por descargar: ' + pend.length);
  for (const p of pend) {
    try {
      // Solo se descarga de los servidores oficiales de la wiki de Bambu Lab.
      const org = new URL(p.src).origin;
      if (!PERMITIDOS.includes(org) && !(p.logo && PERMITIDOS_LOGO.includes(org))) throw new Error('origen no permitido: ' + org);
      const res = await fetch(p.src, { headers: { 'User-Agent': 'Mozilla/5.0 (manual-h2s)' } });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const buf = Buffer.from(await res.arrayBuffer());
      const sext = (decodeURIComponent(p.src).match(/\.(png|jpe?g|webp|gif)\s*$/i) || [, 'bin'])[1].toLowerCase();
      const tmp = path.join(TMP, p.c + '.' + sext);
      fs.writeFileSync(tmp, buf);
      jobs.push({ code: p.c, in: tmp, out: path.join(FOTOS, p.d, p.f), fmt: p.f.endsWith('.png') ? 'png' : 'jpg', max: MAX, frame: p.frame });
      process.stdout.write('.');
    } catch (e) { fallos.push(p.c + ' ' + p.f + ' — ' + e.message); }
  }
  console.log('');
  if (jobs.length) {
    const jf = path.join(TMP, 'trabajos.json');
    fs.writeFileSync(jf, JSON.stringify(jobs), 'utf8');
    const r = spawnSync('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path.join(__dirname, 'convertir_imagenes.ps1'), '-Trabajos', jf], { encoding: 'utf8' });
    const out = (r.stdout || '') + (r.stderr || '');
    out.split(/\r?\n/).filter((l) => /^ERROR/.test(l)).forEach((l) => fallos.push(l));
    console.log('Convertidas: ' + out.split(/\r?\n/).filter((l) => /^OK/.test(l)).length);
  }
  fs.rmSync(TMP, { recursive: true, force: true });
  if (fallos.length) { console.log('Con problemas (' + fallos.length + '):\n - ' + fallos.join('\n - ')); process.exitCode = 1; }
  else console.log('Listo. Ahora ejecute: node _herramientas/generar.js');
})();
