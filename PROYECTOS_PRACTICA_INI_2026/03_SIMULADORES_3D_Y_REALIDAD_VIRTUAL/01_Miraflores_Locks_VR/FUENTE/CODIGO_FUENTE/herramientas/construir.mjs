// Construye MIRAFLORES_LOCKS.html: un único archivo autocontenido (código, three.js y estilos incrustados),
// que se abre con doble clic sin servidor ni Internet.
//   node herramientas/construir.mjs            (minificado)
//   node herramientas/construir.mjs --legible  (sin minificar, para depurar)
import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';
import { sincronizar } from './sincronizar_v16.mjs';

const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const legible = process.argv.includes('--legible');
const t0 = Date.now();
sincronizar(root);                                   // v1.6: modelos (GLB) y sonidos (WAV) de la entrega
const res = await build({
  entryPoints: [path.join(root, 'src/main.js')],
  bundle: true, format: 'iife', target: ['chrome110', 'edge110'], minify: !legible, write: false,
  legalComments: 'none', logLevel: 'warning', charset: 'utf8', loader: { '.png': 'dataurl', '.webp': 'dataurl', '.glb': 'binary', '.wav': 'binary' },
});
const js = res.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const css = [fs.readFileSync(path.join(root, 'src/ui/styles.css'), 'utf8'), fs.readFileSync(path.join(root, 'src/ui/inicio.css'), 'utf8')].join('\n');   // V4.1: + pantalla de carga y menú
const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
const html = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="MIRAFLORES LOCKS · Simulador Interactivo 3D | Canal de Panamá · versión ${pkg.version}">
<title>MIRAFLORES LOCKS · Simulador Interactivo 3D | Canal de Panamá</title>
<style>${css}</style>
</head>
<body>
<div id="ui"></div>
<noscript>Este simulador necesita JavaScript y WebGL 2 (Microsoft Edge o Google Chrome).</noscript>
<script>${js}</script>
</body>
</html>
`;
const out = path.join(root, 'MIRAFLORES_LOCKS.html');
fs.writeFileSync(out, html);
console.log(`MIRAFLORES_LOCKS.html · ${(html.length / 1024 / 1024).toFixed(2)} MB · ${Date.now() - t0} ms`);
