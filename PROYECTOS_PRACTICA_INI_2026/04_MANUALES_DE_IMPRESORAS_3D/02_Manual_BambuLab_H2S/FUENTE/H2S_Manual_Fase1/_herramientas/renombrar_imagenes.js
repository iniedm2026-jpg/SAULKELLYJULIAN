#!/usr/bin/env node
/* =====================================================================
   Ajusta los nombres de los archivos de imagen cuando se agregan o quitan
   filas en fuente_fotografias.js. Los códigos H2S_### son correlativos y,
   al insertar una imagen, los de las siguientes cambian.

   El script busca en cada carpeta el archivo con el mismo nombre descriptivo
   (lo que va después de «H2S_###_») y lo renombra al código nuevo.
   No descarga nada ni borra archivos.

   Uso (desde la carpeta H2S_Manual_Fase1):
     node _herramientas/renombrar_imagenes.js
   Después:  node _herramientas/descargar_imagenes.js  y  node _herramientas/generar.js
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const { photos } = require('./lista_imagenes.js');

const FOTOS = path.join(path.resolve(__dirname, '..'), 'BAMBULAB_H2S_MANUAL');
const sinCodigo = (f) => f.replace(/^H2S_\d{3}_/, '');
const pasos = [];
for (const p of photos) {
  const dir = path.join(FOTOS, p.d);
  if (!fs.existsSync(dir) || fs.existsSync(path.join(dir, p.f))) continue;
  const cand = fs.readdirSync(dir).filter((x) => /^H2S_\d{3}_/.test(x) && sinCodigo(x) === sinCodigo(p.f));
  if (cand.length === 1) pasos.push({ dir, de: cand[0], a: p.f });
}
// Dos fases para evitar choques entre nombres.
pasos.forEach((s) => fs.renameSync(path.join(s.dir, s.de), path.join(s.dir, s.de + '.tmp_ren')));
pasos.forEach((s) => fs.renameSync(path.join(s.dir, s.de + '.tmp_ren'), path.join(s.dir, s.a)));
console.log('Renombrados: ' + pasos.length);
pasos.slice(0, 200).forEach((s) => console.log('  ' + path.basename(s.dir) + '/' + s.de + ' → ' + s.a));
