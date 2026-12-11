// Genera la versión sin conexión de PUZZLEVERSE: un solo archivo HTML con el juego, three.js y las piezas.
// Uso: node tools/build_offline.mjs <carpeta-proyecto> <archivo-salida.html>
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(process.argv[2] || '.');
const out = path.resolve(process.argv[3] || 'PUZZLEVERSE_1930_OFFLINE.html');
const read = (p) => fs.readFileSync(path.join(root, p), 'utf8');
const inline = (js) => '<script>\n' + js.replace(/<\/script/gi, '<\\/script') + '\n</script>';

let page = read('web/index.html');
const swaps = [
  [/<link rel="preconnect"[^>]*>\n?/, ''],
  [/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]*>\n?/, ''],
  ['<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js"></script>', () => inline(read('vendor/three.min.js'))],
  ['<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/controls/OrbitControls.js"></script>', () => inline(read('vendor/OrbitControls.js'))]
];
for (const [find, repl] of swaps) {
  const before = page;
  page = typeof repl === 'function' ? page.replace(find, () => repl()) : page.replace(find, repl);
  if (page === before) throw new Error('No se encontró en index.html: ' + find);
}

const chunks = fs.readdirSync(path.join(root, 'web')).filter((f) => /^pv-\d+\.txt$/.test(f))
  .sort((a, b) => parseInt(a.slice(3)) - parseInt(b.slice(3)));
const data = chunks.map((f) => read('web/' + f).trim()).join('');
if (!/^[A-Za-z0-9+/=]+$/.test(data)) throw new Error('El paquete de piezas no es base64 válido');

const head = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="format-detection" content="telephone=no">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style>
</head>
<body>
<script type="text/plain" id="pv-data">${data}</script>
`;
const html = head + page + '\n</body>\n</html>\n';
const external = html.match(/(?:src|href)="https?:\/\/[^"]+"/g);
if (external) throw new Error('Quedan recursos externos: ' + external.join(', '));
fs.writeFileSync(out, html);
console.log('Generado', out, (fs.statSync(out).size / 1e6).toFixed(2), 'MB');
