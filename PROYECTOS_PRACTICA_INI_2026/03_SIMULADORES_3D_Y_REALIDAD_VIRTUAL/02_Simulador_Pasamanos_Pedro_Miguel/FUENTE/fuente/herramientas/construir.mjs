// Construye PASAMANOS_PEDRO_MIGUEL.html a partir del HTML autocontenido 5.1.2, que viaja con la fuente
// (fuente\base\PASAMANOS_BASE_5.1.2.html, no se modifica). Incrusta además el plano PDF original (fuente\plano),
// pdf.js (fuente\vendor\pdfjs), los vínculos pieza → plano (fuente\plano\vinculos_plano.json) y las fotos y videos de la
// galería «Referencias» (fuente\recursos\referencias): el HTML no depende de ningún otro archivo.
// Uso (desde fuente\):  node herramientas\construir.mjs [ruta del HTML 5.1.2] [ruta de salida]
// No necesita Internet ni dependencias: solo Node 18 o superior.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { aplicarParches, PARCHES } from '../parches/parches.mjs';
import { PARCHES_53 } from '../parches/parches53.mjs';
import { PARCHES_54 } from '../parches/parches54.mjs';
import { actualizarGuia } from '../parches/guia.mjs';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = path.resolve(aqui, '..');
const SHA_ORIGINAL = '38621356febabfb06999e666001b57b529bc3b32800ee182024c60214b1afb04';
const VERSION = '5.8.4';
// Tope inferior del barandal: el de diseño del modelo («ras de piso», parte superior del tubo al nivel de la rejilla).
// En esa posición solo hay contactos de pasadores con sus alojamientos (ver Documentacion\CAMBIOS_PRUEBAS_LIMITACIONES.txt).
const CILINDRO_MIN = +(process.env.PM_CIL_MIN || 0.04255);

function buscarBase() {
  const candidatas = [process.argv[2], process.env.PASAMANOS_HTML_512,
    path.join(fuente, 'base/PASAMANOS_BASE_5.1.2.html'),
    path.join(fuente, '../../PASAMANOS_NUEVA_VERSION_5.1.2/PASAMANOS_NUEVA_VERSION.html'),
    path.join(fuente, '../../../PASAMANOS_NUEVA_VERSION_5.1.2/PASAMANOS_NUEVA_VERSION.html')].filter(Boolean);
  for (const c of candidatas) if (fs.existsSync(c)) return path.resolve(c);
  throw new Error('No se encontró el HTML 5.1.2. Indique su ruta: node herramientas\\construir.mjs <ruta>');
}
const entrada = buscarBase();
const salida = path.resolve(process.argv[3] || path.join(fuente, '../PASAMANOS_PEDRO_MIGUEL.html'));

// Orden de carga de las extensiones (un único <script> clásico, antes del módulo de la aplicación).
const EXTENSIONES = ['pm-base.js', 'pm-disposicion.js', 'pm-escaleras.js', 'pm-replicas.js', 'pm-operacion.js', 'pm-entorno.js', 'pm-compuertas.js', 'pm-crucero.js', 'pm-region.js', 'pm-camara.js', 'pm-piezas.js', 'pm-plano.js', 'pm-referencias54.js', 'pm-ui.js', 'pm-modos.js', 'pm-tutorial.js', 'pm-vr.js'];

const bytes = fs.readFileSync(entrada);
const sha = crypto.createHash('sha256').update(bytes).digest('hex');
if (sha !== SHA_ORIGINAL) console.warn(`AVISO: la huella del HTML de entrada (${sha}) no coincide con la versión 5.1.2 esperada. Se intentará igualmente; los parches se validan uno a uno.`);
let html = bytes.toString('utf8');

// recurso embebido (base64) por su ruta
function editarRecurso(ruta, fn) {
  const tag = `data-path="${ruta}"`, p = html.indexOf(tag);
  if (p < 0) throw new Error('No se encontró ' + ruta);
  const a = html.indexOf('>', p) + 1, z = html.indexOf('</script>', a);
  const nuevo = fn(Buffer.from(html.slice(a, z).trim(), 'base64').toString('utf8'));
  html = html.slice(0, a) + Buffer.from(nuevo, 'utf8').toString('base64') + html.slice(z);
}
// 0) guía de uso embebida y cinemática (tope inferior del barandal)
editarRecurso('guia.html', g => { const { html: guia, cambios } = actualizarGuia(g); console.log('Guía actualizada: ' + cambios.join(', ')); return guia; });
editarRecurso('data/kinematics.json', txt => {
  const k = JSON.parse(txt);
  const antes = k.sim.cylinder_extension_min;
  k.sim.cylinder_extension_min = CILINDRO_MIN;
  k.sim.lower_stop = 'ras_de_piso';
  k.sim.note_5_6 = `Versión 5.6: tope inferior de diseño (cilindro ${CILINDRO_MIN}, barandal a ras de la rejilla). La 5.3 a 5.5 lo dejaban en 0.103, con el barandal unos 20 cm por encima del piso.`;
  console.log(`Cinemática: tope inferior del cilindro ${antes} → ${CILINDRO_MIN}`);
  return JSON.stringify(k);
});
// 1) parches sobre el script de módulo de la aplicación
const ini = html.indexOf('<script type="module">');
const fin = html.lastIndexOf('</script>');
if (ini < 0 || fin < ini) throw new Error('No se encontró el script de la aplicación');
const app = html.slice(ini + '<script type="module">'.length, fin);
const r52 = aplicarParches(app, PARCHES);
const r53 = aplicarParches(r52.codigo, PARCHES_53);
const r54 = aplicarParches(r53.codigo, PARCHES_54);

// 2) extensiones, catálogo y estilos
const leer = f => fs.readFileSync(path.join(fuente, 'extensiones', f), 'utf8');
const catalogo = fs.readFileSync(path.join(fuente, 'catalogo', 'catalogo_piezas.json'), 'utf8');
JSON.parse(catalogo); // valida
const js = EXTENSIONES.map(f => `// ---- ${f}\n${leer(f)}`).join('\n');
if (/<\/script/i.test(js)) throw new Error('Una extensión contiene "</script": no se puede incrustar');
const css = leer('pm.css');
// plano PDF original, pdf.js y vínculos (base64 / JSON: no dependen de Internet ni de archivos externos)
const PDF = path.join(fuente, 'plano', '5184-0002-M-(0001-0014).pdf');
const pdfBytes = fs.readFileSync(PDF);
const vinculos = fs.readFileSync(path.join(fuente, 'plano', 'vinculos_plano.json'), 'utf8'); JSON.parse(vinculos);
const b64 = f => fs.readFileSync(path.join(fuente, 'vendor', 'pdfjs', f)).toString('base64');
const bloquePlano = `<script type="application/octet-stream" id="pm-plano-pdf">${pdfBytes.toString('base64')}</script>\n` +
  `<script type="application/octet-stream" id="pm-pdfjs-lib">${b64('pdf.min.mjs')}</script>\n` +
  `<script type="application/octet-stream" id="pm-pdfjs-worker">${b64('pdf.worker.min.mjs')}</script>\n` +
  `<script type="application/json" id="pm-plano-vinculos">${vinculos.replace(/</g, '\\u003c')}</script>\n`;
// logotipo del Canal de Panamá para la fachada de la torre de control (recursoslogo_canal_de_panama.png)
const logo = fs.readFileSync(path.join(fuente, 'recursos', 'logo_canal_de_panama.png')).toString('base64');
// CAD de la escalera y su mecanismo (recursosescalera_cad.bin, generado con herramientasescalera_cad)
const escaleraCad = fs.readFileSync(path.join(fuente, 'recursos', 'escalera_cad.bin')).toString('base64');
// fotos y videos de la galería «Referencias» (recursos\referencias): con la misma forma que los recursos incluidos de la
// base (data-path), así los sirve su cargador (window.__visitAsset y fetch) y el HTML no necesita la carpeta al lado.
// Van antes de las extensiones y de la aplicación, que son las que leen el índice de recursos.
const TIPOS_REF = { '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png' };
const dirRef = path.join(fuente, 'recursos', 'referencias');
const archivosRef = fs.readdirSync(dirRef).filter(f => TIPOS_REF[path.extname(f).toLowerCase()]).sort();
let bytesRef = 0;
const bloqueRef = archivosRef.map((f, i) => {
  const b = fs.readFileSync(path.join(dirRef, f)); bytesRef += b.length;
  return `<script type="application/octet-stream" id="pm-ref-${i}" data-path="referencias/${f}" data-type="${TIPOS_REF[path.extname(f).toLowerCase()]}">${b.toString('base64')}</script>\n`;
}).join('');
const bloqueExt = bloqueRef + bloquePlano + `<script type="application/octet-stream" id="pm-logo-canal">${logo}</script>
<script type="application/octet-stream" id="pm-escalera-cad">${escaleraCad}</script>
<script type="application/json" id="pm-catalogo">${catalogo.replace(/</g, '\\u003c')}</script>\n<script>window.__pmVersion=${JSON.stringify(VERSION)};\n${js}\n</script>\n`;

let out = html.slice(0, ini) + bloqueExt + '<script type="module">' + r54.codigo + html.slice(fin);
const finEstilo = out.indexOf('</style>');
out = out.slice(0, finEstilo) + '\n' + css + '\n' + out.slice(finEstilo);
out = out.replace('<title>Pasamanos y compuertas · Recorrido de las instalaciones</title>', '<title>Pasamanos · Pedro Miguel</title>');

const icono = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#142b38"/><path d="M12 48V19l20 7 20-7v29M12 35l20 7 20-7M32 26v22" fill="none" stroke="#e4b04b" stroke-width="5"/></svg>';
out = out.replace('</head>', '<link rel="icon" href="data:image/svg+xml,' + encodeURIComponent(icono) + '"></head>');
fs.writeFileSync(salida, out);
const shaOut = crypto.createHash('sha256').update(out).digest('hex');
console.log(`Entrada:  ${entrada}\n          sha256 ${sha}`);
console.log(`Parches 5.2 (${r52.informe.length}/${PARCHES.length}) y 5.3 (${r53.informe.length}/${PARCHES_53.length})`);
console.log(`Parches 5.4 (${r54.informe.length}/${PARCHES_54.length})`);
console.log(`Plano: ${path.basename(PDF)} (${(pdfBytes.length / 1048576).toFixed(1)} MB) · ${fs.readFileSync(path.join(fuente, 'vendor', 'pdfjs', 'VERSION.txt'), 'utf8').split(' (')[0]} · ${Object.keys(JSON.parse(vinculos).vinculos).length} códigos vinculados`);
console.log(`Referencias incluidas: ${archivosRef.length} archivos (${(bytesRef / 1048576).toFixed(1)} MB)`);
console.log(`Extensiones: ${EXTENSIONES.join(', ')} · catálogo ${(catalogo.length / 1024).toFixed(0)} KB`);
console.log(`Salida:   ${salida}\n          ${(out.length / 1048576).toFixed(1)} MB · sha256 ${shaOut}`);
