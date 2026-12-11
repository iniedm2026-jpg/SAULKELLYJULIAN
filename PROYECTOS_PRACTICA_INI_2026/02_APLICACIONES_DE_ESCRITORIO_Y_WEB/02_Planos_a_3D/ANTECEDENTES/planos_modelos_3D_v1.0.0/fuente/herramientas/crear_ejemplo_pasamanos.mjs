// Ejemplo real de «Planos y modelos 3D»: el pasamanos de la hoja MG 57 con su modelo CAD (GLB del simulador 5.1.2),
// el plano 5184-0002-M-(0001-0014) y los vínculos pieza → plano del simulador (315 ubicaciones extraídas del texto
// vectorial del PDF). Genera «planos modelos 3D\ejemplos\pasamanos_mg57.js», que la herramienta carga con
// «Ejemplo: pasamanos MG 57» (funciona con doble clic: es un script clásico, no una descarga).
// Uso (desde «planos modelos 3D\fuente»):  node herramientas\crear_ejemplo_pasamanos.mjs [carpeta fuente del simulador]
// Por defecto lee la fuente del simulador en ..\..\fuente (base, plano y catálogo). No modifica nada de allí.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const fuente = path.resolve(aqui, '..');
const sim = path.resolve(process.argv[2] || path.join(fuente, '..', '..', 'fuente'));
const { zipSync, strToU8 } = await import(pathToFileURL(path.join(fuente, 'vendor/three/addons/libs/fflate.module.js')).href);

// GLB del modelo, incrustado en el HTML base del simulador
const base = fs.readFileSync(path.join(sim, 'base', 'PASAMANOS_BASE_5.1.2.html'), 'utf8');
const marca = 'data-path="models/pasamanos_simulator.glb"', p = base.indexOf(marca);
if (p < 0) throw new Error('No se encontró el modelo en el HTML base');
const a = base.indexOf('>', p) + 1, z = base.indexOf('</script>', a);
const glb = Buffer.from(base.slice(a, z).trim(), 'base64');
const jl = glb.readUInt32LE(12), gltf = JSON.parse(glb.subarray(20, 20 + jl).toString('utf8'));
const nodoDeClave = new Map();
// (algunas ocurrencias son nodos sin malla propia cuya malla cuelga de un hijo: se usa el nodo de la ocurrencia)
gltf.nodes.forEach((n, i) => { if (n.extras && n.extras.inventorKey != null) nodoDeClave.set(String(n.extras.inventorKey), i); });
const subarbol = i => [i, ...(gltf.nodes[i].children || []).flatMap(subarbol)];

const pdf = fs.readFileSync(path.join(sim, 'plano', '5184-0002-M-(0001-0014).pdf'));
const cat = JSON.parse(fs.readFileSync(path.join(sim, 'catalogo', 'catalogo_piezas.json'), 'utf8'));
const vin = JSON.parse(fs.readFileSync(path.join(sim, 'plano', 'vinculos_plano.json'), 'utf8'));
const paginas = vin.paginas.map(x => ({ ancho: x.ancho, alto: x.alto, hoja: x.hoja }));

const TIPO = { llamada: 'llamada', titulo: 'detalle', lista: 'lista' };
function ubicaciones(id) {
  const v = vin.vinculos[id]; if (!v) return [];
  return v.sitios.map((s, i) => {
    const pg = paginas[s.pagina - 1], W = pg.ancho, H = pg.alto, dn = ([x, y]) => [x * W, y * H];
    const u = { id: 'u-' + id.replace(/[^\w-]/g, '_') + '-' + i, planoId: 'p-5184', pagina: s.pagina, tipo: TIPO[s.tipo] || s.tipo, texto: s.texto || '' };
    if (s.rect) u.rect = [s.rect[0] * W, s.rect[1] * H, s.rect[2] * W, s.rect[3] * H];
    if (s.globo) u.globo = [s.globo[0] * W, s.globo[1] * H, s.globo[2] * W];
    if (s.guia) u.guia = s.guia.map(dn);
    if (s.destino) u.destino = dn(s.destino);
    return u;
  });
}
const elementos = [];
let nInst = 0, sinNodo = 0;
function visitar(n, padreId) {
  const id = 'c:' + n.id;
  const instancias = [];
  n.instancias.forEach((ins, k) => { for (const clave of ins.keys) { const nodo = nodoDeClave.get(String(clave)); if (nodo == null) { sinNodo++; continue; } instancias.push({ modeloId: 'm-pasamanos', nodo, inst: k + 1 }); nInst++; } });
  const primero = instancias.length ? gltf.nodes[instancias[0].nodo].extras : null;
  const datos = {};
  if (n.hoja) datos['Hoja de detalle'] = n.hoja;
  if (n.q2 != null) datos['Cantidad en M-0002'] = n.q2;
  if (n.q1 != null) datos['Cantidad (lista de partes)'] = n.q1;
  if (n.instancias.length) datos['Instancias en el modelo'] = n.instancias.length;
  if (primero && primero.partNumber) datos['Número de pieza (Inventor)'] = primero.partNumber;
  if (primero && primero.inventorFile) datos['Archivo de Inventor'] = primero.inventorFile;
  elementos.push({ id, padreId, tipo: n.hijos.length ? 'conjunto' : 'pieza', codigo: n.code || '', nombre: n.name, descripcion: [n.desc, n.nota].filter(Boolean).join(' '),
    color: null, visible: true, instancias, datos: Object.keys(datos).length ? datos : null, modeloOrigen: 'm-pasamanos', ubicaciones: ubicaciones(n.id) });
  for (const h of n.hijos) visitar(h, id);
}
elementos.push({ id: 'c:raiz', padreId: null, tipo: 'conjunto', codigo: '', nombre: 'PASAMANOS CON CONTRAPESO · MG 57', descripcion: 'Pasamanos con contrapeso de la compuerta de inglete (hoja MG 57, vía oeste, Esclusas de Pedro Miguel). Modelo de Inventor del simulador 5.1.2 y plano 5184-0002-M-(0001-0014).', color: null, visible: true, instancias: [], ubicaciones: [] });
for (const n of cat.nodos) visitar(n, 'c:raiz');
const usados = new Set(elementos.flatMap(e => e.instancias.flatMap(i => subarbol(i.nodo))));
const sueltos = gltf.nodes.map((n, i) => i).filter(i => gltf.nodes[i].mesh !== undefined && !usados.has(i));
if (sueltos.length) {
  elementos.push({ id: 'c:sueltos', padreId: 'c:raiz', tipo: 'conjunto', codigo: '', nombre: 'Objetos del modelo sin pieza del catálogo', descripcion: '', color: null, visible: true, instancias: [], ubicaciones: [] });
  sueltos.forEach((i, k) => elementos.push({ id: 'c:suelto-' + k, padreId: 'c:sueltos', tipo: 'pieza', codigo: '', nombre: gltf.nodes[i].extras.inventorName || gltf.nodes[i].name, color: null, visible: true, instancias: [{ modeloId: 'm-pasamanos', nodo: i }], ubicaciones: [] }));
}
const proyecto = {
  formato: 'planos-modelos-3d', version: 1, nombre: 'Ejemplo · pasamanos MG 57 (CAD + plano 5184-0002)', unidades: 'mm',
  descripcion: 'Modelo CAD del pasamanos con contrapeso (Inventor, del simulador 5.1.2) y plano 5184-0002-M-(0001-0014). Ubicaciones: las del simulador 5.8.4 (vinculos_plano.json), extraídas del texto vectorial del PDF. Uso interno ACP.',
  creado: '2026-10-26T00:00:00.000Z', modificado: '2026-10-26T00:00:00.000Z',
  planos: [{ id: 'p-5184', nombre: '5184-0002-M-(0001-0014) · pasamanos con contrapeso', archivo: 'a-plano', tipo: 'pdf', mime: 'application/pdf', paginas }],
  vistas: [],
  modelos: [{ id: 'm-pasamanos', nombre: 'Pasamanos MG 57 (Inventor)', archivo: 'a-modelo', formato: 'glb', unidad: 'm', escala: 1000, posicion: [0, 0, 0], rotacion: [0, 0, 0], visible: true }],
  elementos, ajustes: { paginaInicial: 2 },
  archivos: [
    { id: 'a-plano', nombre: '5184-0002-M-(0001-0014).pdf', mime: 'application/pdf', ruta: 'archivos/a-plano__5184-0002-M-(0001-0014).pdf', bytes: pdf.length },
    { id: 'a-modelo', nombre: 'pasamanos_simulator.glb', mime: 'model/gltf-binary', ruta: 'archivos/a-modelo__pasamanos_simulator.glb', bytes: glb.length },
  ],
};
const zip = zipSync({
  'proyecto.json': [strToU8(JSON.stringify(proyecto)), { level: 6 }],
  'archivos/a-plano__5184-0002-M-(0001-0014).pdf': [new Uint8Array(pdf), { level: 0 }],
  'archivos/a-modelo__pasamanos_simulator.glb': [new Uint8Array(glb), { level: 0 }],
  'LEEME.txt': [strToU8('Ejemplo de «Planos y modelos 3D»: pasamanos MG 57 con el plano 5184-0002. Uso interno ACP.\r\n'), { level: 6 }],
});
const destino = path.join(fuente, '..', 'ejemplos');
fs.mkdirSync(destino, { recursive: true });
const js = '/* Ejemplo de «Planos y modelos 3D»: pasamanos MG 57 (modelo CAD + plano 5184-0002 + vínculos del simulador 5.8.4).\n   Uso interno ACP. Lo carga PLANOS_MODELOS_3D.html con «Ejemplo: pasamanos MG 57». Generado con\n   fuente\\herramientas\\crear_ejemplo_pasamanos.mjs. */\n' +
  `window.__p3dEjemplos = window.__p3dEjemplos || {};\nwindow.__p3dEjemplos.pasamanos_mg57 = '${Buffer.from(zip).toString('base64')}';\n`;
fs.writeFileSync(path.join(destino, 'pasamanos_mg57.js'), js);
const conSitio = elementos.filter(e => e.ubicaciones.length).length;
console.log(`Modelo: ${(glb.length / 1048576).toFixed(1)} MB, ${gltf.nodes.filter(n => n.mesh !== undefined).length} objetos con malla · plano: ${(pdf.length / 1048576).toFixed(1)} MB, ${paginas.length} hojas`);
console.log(`Elementos: ${elementos.length} (${conSitio} con ubicaciones, ${elementos.reduce((s, e) => s + e.ubicaciones.length, 0)} ubicaciones) · instancias: ${nInst} · claves sin nodo: ${sinNodo} · objetos sueltos: ${sueltos.length}`);
console.log(`Salida: ${path.join(destino, 'pasamanos_mg57.js')} (${(js.length / 1048576).toFixed(1)} MB)`);
