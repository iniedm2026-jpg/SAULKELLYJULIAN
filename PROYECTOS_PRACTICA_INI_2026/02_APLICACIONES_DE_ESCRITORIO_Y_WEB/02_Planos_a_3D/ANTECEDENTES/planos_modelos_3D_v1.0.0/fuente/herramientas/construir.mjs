// Construye «planos modelos 3D\PLANOS_MODELOS_3D.html» (un solo archivo, sin conexión) y el complemento
// «complementos\lector_step.js» a partir de fuente\src y fuente\vendor. Cada módulo se incrusta en base64 en una
// etiqueta <script data-mod="ruta">; el cargador de la plantilla los enlaza con URL blob (funciona con doble clic).
// Uso (desde fuente\):  node herramientas\construir.mjs
// Requisitos: Node 18 o superior. Sin Internet ni dependencias.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = path.resolve(aqui, '..');
const raiz = path.resolve(fuente, '..');
const VERSION = '1.0.0';
const leer = r => fs.readFileSync(path.join(fuente, r));

// módulo (ruta con la que se importa) → archivo
const T = 'vendor/three/addons/';
const MODULOS = [
  ['three', 'vendor/three/three.module.min.js'],
  ...['controls/OrbitControls.js', 'controls/TransformControls.js', 'loaders/GLTFLoader.js', 'loaders/DRACOLoader.js', 'loaders/OBJLoader.js',
    'loaders/MTLLoader.js', 'loaders/STLLoader.js', 'loaders/PLYLoader.js', 'loaders/FBXLoader.js', 'loaders/3MFLoader.js',
    'loaders/ColladaLoader.js', 'loaders/TGALoader.js', 'exporters/GLTFExporter.js', 'utils/BufferGeometryUtils.js',
    'environments/RoomEnvironment.js', 'helpers/ViewHelper.js', 'curves/NURBSCurve.js', 'curves/NURBSUtils.js',
    'libs/meshopt_decoder.module.js', 'libs/fflate.module.js', 'libs/utif.module.js',
    'libs/draco/gltf/draco_wasm_wrapper.js', 'libs/draco/gltf/draco_decoder.wasm'].map(f => ['three/addons/' + f, T + f]),
  ['pdfjs/pdf.min.mjs', 'vendor/pdfjs/pdf.min.mjs'],
  ['pdfjs/pdf.worker.min.mjs', 'vendor/pdfjs/pdf.worker.min.mjs'],
  ...fs.readdirSync(path.join(fuente, 'src/app')).filter(f => f.endsWith('.js')).sort().map(f => ['app/' + f, 'src/app/' + f]),
];

// comprobación: todo import relativo o de «three…» de la aplicación debe existir
const disponibles = new Set(MODULOS.map(m => m[0]));
for (const [mod, arch] of MODULOS.filter(m => m[0].startsWith('app/'))) {
  const txt = leer(arch).toString('utf8');
  for (const m of txt.matchAll(/\b(?:from|import)\s*\(?\s*['"]([^'"]+)['"]/g)) {
    let spec = m[1];
    if (spec.startsWith('./')) spec = 'app/' + spec.slice(2);
    if (!disponibles.has(spec)) throw new Error(`${arch} importa «${m[1]}», que no está en la lista de módulos`);
  }
  void mod;
}

let html = leer('src/plantilla.html').toString('utf8');
const css = leer('src/estilos.css').toString('utf8');
html = html.replace('/*ESTILOS*/', () => css);
html = html.replace('<meta charset="utf-8">', `<meta charset="utf-8">\n<meta name="generator" content="Planos y modelos 3D ${VERSION}">`);
let bytesMods = 0;
const bloques = MODULOS.map(([mod, arch]) => {
  const b = leer(arch); bytesMods += b.length;
  return `<script type="application/octet-stream" data-mod="${mod}">${b.toString('base64')}</script>`;
}).join('\n');
html = html.replace('<!--MODULOS-->', () => bloques);
// ejemplo incluido (soporte): proyecto .p3d generado con herramientas\crear_ejemplo_soporte.py
const ej = path.join(fuente, 'ejemplos', 'ejemplo_soporte.p3d');
const datos = fs.existsSync(ej) ? `<script type="application/octet-stream" data-p3d="ejemplo" id="p3d-ejemplo-soporte">${fs.readFileSync(ej).toString('base64')}</script>` : '';
if (!datos) console.warn('AVISO: no está ejemplos\\ejemplo_soporte.p3d; el HTML se genera sin el ejemplo del soporte.');
html = html.replace('<!--DATOS-->', () => datos);

const salida = path.join(raiz, 'PLANOS_MODELOS_3D.html');
fs.writeFileSync(salida, html);
const sha = crypto.createHash('sha256').update(html).digest('hex');
console.log(`Módulos: ${MODULOS.length} (${(bytesMods / 1048576).toFixed(2)} MB) · aplicación: ${MODULOS.filter(m => m[0].startsWith('app/')).map(m => m[0].slice(4)).join(', ')}`);
console.log(`Salida:  ${salida}\n         ${(html.length / 1048576).toFixed(2)} MB · sha256 ${sha}`);

// complemento STEP/IGES/BREP (OpenCascade, occt-import-js): se carga solo si se importa uno de esos formatos
const occt = path.join(fuente, 'vendor', 'occt-import-js');
fs.mkdirSync(path.join(raiz, 'complementos'), { recursive: true });
const comp = `/* Complemento de «Planos y modelos 3D»: lector de STEP, IGES y BREP.\n   occt-import-js 0.0.23 (OpenCascade compilado a WebAssembly), licencia LGPL-2.1: ver LICENCIA_occt-import-js.txt y\n   LICENCIA_OCCT.txt. Se carga solo al importar uno de esos formatos; no hace falta para abrir proyectos. */\n` +
  `window.__p3dComplementos = window.__p3dComplementos || {};\nwindow.__p3dComplementos.step = { version: '0.0.23',\n  js: '${fs.readFileSync(path.join(occt, 'occt-import-js.js')).toString('base64')}',\n  wasm: '${fs.readFileSync(path.join(occt, 'occt-import-js.wasm')).toString('base64')}' };\n`;
fs.writeFileSync(path.join(raiz, 'complementos', 'lector_step.js'), comp);
fs.copyFileSync(path.join(occt, 'license.occt-import-js.txt'), path.join(raiz, 'complementos', 'LICENCIA_occt-import-js.txt'));
fs.copyFileSync(path.join(occt, 'license.occt.txt'), path.join(raiz, 'complementos', 'LICENCIA_OCCT.txt'));
console.log(`Complemento: complementos\\lector_step.js (${(comp.length / 1048576).toFixed(1)} MB)`);
