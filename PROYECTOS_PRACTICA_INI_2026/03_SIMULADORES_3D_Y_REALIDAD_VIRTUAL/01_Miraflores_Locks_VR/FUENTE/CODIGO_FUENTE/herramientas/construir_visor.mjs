// Construye el VISOR CAMINABLE de una fase (HTML único, sin servidor): incrusta el GLB y los datos (colisionadores, puerta,
// sondas) exportados desde Blender y usa el controlador del jugador y la física del juego (src/visor/visor_fase.js).
//   node herramientas/construir_visor.mjs <modelo.glb> <datos.json> <salida.html> [título]
import { build } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';

const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const [glb, datos, salida, titulo = 'PE-3 · Fase 01 · Estructura (visor caminable)'] = process.argv.slice(2);
if (!glb || !datos || !salida) { console.error('uso: node herramientas/construir_visor.mjs <modelo.glb> <datos.json> <salida.html> [título]'); process.exit(1); }
const t0 = Date.now();
const fase = { name: 'fase', setup(b) {
  b.onResolve({ filter: /^fase:(glb|datos)$/ }, a => ({ path: path.resolve(a.path === 'fase:glb' ? glb : datos) }));
} };
const res = await build({
  entryPoints: [path.join(root, 'src/visor/visor_fase.js')], plugins: [fase],
  bundle: true, format: 'iife', target: ['chrome110', 'edge110'], minify: true, write: false,
  legalComments: 'none', logLevel: 'warning', charset: 'utf8', loader: { '.png': 'dataurl', '.webp': 'dataurl', '.glb': 'binary', '.wav': 'binary' },
});
const js = res.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const html = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${titulo}</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #1b1f24; font-family: Segoe UI, Arial, sans-serif; }
  #lienzo { display: block; }
  #hud { position: fixed; left: 14px; top: 12px; color: #fff; background: rgba(0,0,0,.45); padding: 8px 12px; border-radius: 8px; font-size: 13px; line-height: 1.5; max-width: 460px; }
  #hud b { color: #ffd34d; }
  #estado { position: fixed; left: 14px; bottom: 12px; color: #fff; background: rgba(0,0,0,.45); padding: 5px 10px; border-radius: 6px; font: 12px Consolas, monospace; }
  #aviso { position: fixed; left: 50%; top: 58%; transform: translateX(-50%); color: #fff; background: rgba(0,0,0,.55); padding: 6px 14px; border-radius: 8px; font-size: 16px; display: none; }
  kbd { background: #fff; color: #111; border-radius: 4px; padding: 1px 6px; font-weight: 700; margin-right: 4px; }
  #carga { position: fixed; inset: 0; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 18px; background: #1b1f24; }
</style>
</head>
<body>
<div id="hud"><b>${titulo}</b><br>Modelo de revisión: estructura arquitectónica ficticia, sin maquinaria.<br>
Clic para mirar con el ratón · <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> caminar · <kbd>Shift</kbd> correr · <kbd>Espacio</kbd> saltar<br>
<kbd>E</kbd> abrir/cerrar puerta · <kbd>C</kbd> 1.ª/3.ª persona · <kbd>K</kbd> ver colisionadores · <kbd>R</kbd> volver al inicio · <kbd>Esc</kbd> soltar ratón</div>
<div id="aviso"></div><div id="estado"></div><div id="carga">Cargando el modelo…</div>
<script>${js}</script>
</body>
</html>
`;
fs.mkdirSync(path.dirname(path.resolve(salida)), { recursive: true });
fs.writeFileSync(salida, html);
console.log(`${path.basename(salida)} · ${(html.length / 1024 / 1024).toFixed(2)} MB · ${Date.now() - t0} ms`);
