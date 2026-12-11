/* Modelos 3D adjuntos. Formatos: GLB/GLTF (con Draco y meshopt), OBJ (+MTL), STL, PLY, FBX, 3MF, DAE y, con el
   complemento «complementos\lector_step.js» (OpenCascade compilado a WebAssembly), STEP, IGES y BREP.
   Dentro del proyecto todo modelo se guarda como GLB: los formatos distintos de glTF se convierten al importarlos, así
   el proyecto y el visor autónomo solo necesitan el lector de glTF y cada pieza se identifica por su nodo glTF. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { PLYLoader } from 'three/addons/loaders/PLYLoader.js';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { ThreeMFLoader } from 'three/addons/loaders/3MFLoader.js';
import { ColladaLoader } from 'three/addons/loaders/ColladaLoader.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { extension } from './util.js';

export const FORMATOS_3D = ['glb', 'gltf', 'obj', 'stl', 'ply', 'fbx', '3mf', 'dae', 'step', 'stp', 'iges', 'igs', 'brep', 'brp'];
export const ACCEPT_3D = FORMATOS_3D.map(x => '.' + x).join(',') + ',.mtl,.bin,.png,.jpg,.jpeg';
export const UNIDADES = { mm: 1, cm: 10, m: 1000, in: 25.4, ft: 304.8 };
export const NOMBRE_UNIDAD = { mm: 'milímetros', cm: 'centímetros', m: 'metros', in: 'pulgadas', ft: 'pies' };
export const unidadPorDefecto = ext => ({ glb: 'm', gltf: 'm', dae: 'm', fbx: 'cm' })[ext] || 'mm';

// Draco: el decodificador va incluido en el archivo; se entrega a DRACOLoader sin descargarlo
class DracoIncluido extends DRACOLoader {
  _loadLibrary(url) {
    if (url === 'draco_wasm_wrapper.js') return Promise.resolve(window.__p3dTexto('three/addons/libs/draco/gltf/draco_wasm_wrapper.js'));
    if (url === 'draco_decoder.wasm') { const b = window.__p3dBytes('three/addons/libs/draco/gltf/draco_decoder.wasm'); return Promise.resolve(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); }
    return Promise.reject(new Error('Decodificador Draco no incluido: ' + url));
  }
}
let draco = null;
function lectorGLTF(manager) {
  const l = new GLTFLoader(manager);
  if (!draco) { draco = new DracoIncluido(); draco.setDecoderConfig({ type: 'wasm' }); }
  l.setDRACOLoader(draco); l.setMeshoptDecoder(MeshoptDecoder);
  return l;
}
const materialDefecto = () => new THREE.MeshStandardMaterial({ color: 0x9aa7b0, metalness: 0.3, roughness: 0.6 });
const ab = u8 => u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength);

// archivos: [{nombre, bytes}] — el primero con extensión 3D es el principal; los demás (mtl, bin, texturas) son recursos
export function principalDe(archivos) { return archivos.find(a => FORMATOS_3D.includes(extension(a.nombre))); }

function gestorRecursos(archivos) {
  const urls = new Map();
  for (const a of archivos) urls.set(a.nombre.split(/[\\/]/).pop().toLowerCase(), URL.createObjectURL(new Blob([a.bytes])));
  const m = new THREE.LoadingManager();
  m.setURLModifier(u => {
    if (/^(blob:|data:)/.test(u)) return u;
    const base = decodeURIComponent(u.split(/[\\/]/).pop().split('?')[0]).toLowerCase();
    return urls.get(base) || u;
  });
  m.liberar = () => urls.forEach(u => URL.revokeObjectURL(u));
  return m;
}

// lee el archivo en su formato y devuelve un Object3D
export async function leerModelo(archivos, progreso = () => {}) {
  const pr = principalDe(archivos); if (!pr) throw new Error('No hay ningún archivo 3D reconocido (' + FORMATOS_3D.join(', ') + ').');
  const ext = extension(pr.nombre);
  const gestor = gestorRecursos(archivos);
  try {
    switch (ext) {
      case 'glb': case 'gltf': {
        const g = await lectorGLTF(gestor).parseAsync(ext === 'glb' ? ab(pr.bytes) : new TextDecoder().decode(pr.bytes), '');
        return { objeto: g.scene, gltf: g };
      }
      case 'obj': {
        const lector = new OBJLoader(gestor);
        const mtl = archivos.find(a => extension(a.nombre) === 'mtl');
        if (mtl) { const mats = new MTLLoader(gestor).parse(new TextDecoder().decode(mtl.bytes), ''); mats.preload(); lector.setMaterials(mats); }
        const o = lector.parse(new TextDecoder().decode(pr.bytes));
        o.traverse(x => { if (x.isMesh && !mtl) x.material = materialDefecto(); });
        return { objeto: o };
      }
      case 'stl': {
        const g = new STLLoader().parse(ab(pr.bytes));
        const mat = g.hasColors ? new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.3, roughness: 0.6 }) : materialDefecto();
        if (!g.attributes.normal) g.computeVertexNormals();
        const m = new THREE.Mesh(g, mat); m.name = pr.nombre.replace(/\.[^.]+$/, '');
        return { objeto: envolver(m, pr.nombre) };
      }
      case 'ply': {
        const g = new PLYLoader().parse(ab(pr.bytes));
        if (!g.index && !g.attributes.normal) g.computeVertexNormals();
        const mat = g.attributes.color ? new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.2, roughness: 0.7 }) : materialDefecto();
        const m = new THREE.Mesh(g, mat); m.name = pr.nombre.replace(/\.[^.]+$/, '');
        return { objeto: envolver(m, pr.nombre) };
      }
      case 'fbx': return { objeto: new FBXLoader(gestor).parse(ab(pr.bytes), '') };
      case '3mf': return { objeto: new ThreeMFLoader(gestor).parse(ab(pr.bytes)) };
      case 'dae': { const c = new ColladaLoader(gestor).parse(new TextDecoder().decode(pr.bytes), ''); return { objeto: c.scene }; }
      case 'step': case 'stp': case 'iges': case 'igs': case 'brep': case 'brp': return { objeto: await leerCAD(pr, ext, progreso) };
    }
  } finally { setTimeout(() => gestor.liberar(), 30000); }
  throw new Error('Formato no admitido: ' + ext);
}
function envolver(m, nombre) { const g = new THREE.Group(); g.name = nombre.replace(/\.[^.]+$/, ''); g.add(m); return g; }

// ---------------------------------------------------------------- STEP / IGES / BREP con occt-import-js
let occt = null;
function cargarScript(src) {
  return new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = src; s.onload = () => res(); s.onerror = () => rej(new Error('No se encontró ' + src));
    document.head.append(s);
  });
}
async function lectorCAD(progreso) {
  if (occt) return occt;
  if (!window.__p3dComplementos || !window.__p3dComplementos.step) {
    progreso('Cargando el lector STEP…');
    try { await cargarScript('complementos/lector_step.js'); }
    catch (e) { throw new Error('Para leer STEP, IGES o BREP hace falta la carpeta «complementos» junto a este archivo HTML (lector_step.js). También puedes convertir el modelo a GLB, OBJ o STL.'); }
  }
  const c = window.__p3dComplementos.step;
  const dec = s => { const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  const jsTxt = new TextDecoder().decode(dec(c.js));
  await cargarScript(URL.createObjectURL(new Blob([jsTxt + '\n;window.__occtimportjs = occtimportjs;'], { type: 'text/javascript' })));
  occt = await window.__occtimportjs({ wasmBinary: dec(c.wasm).buffer });
  return occt;
}
async function leerCAD(pr, ext, progreso) {
  const o = await lectorCAD(progreso);
  progreso('Leyendo ' + pr.nombre + ' (puede tardar con ensamblajes grandes)…');
  await new Promise(r => setTimeout(r, 30));
  const params = { linearUnit: 'millimeter', linearDeflectionType: 'bounding_box_ratio', linearDeflection: 0.0015, angularDeflection: 0.35 };
  const datos = pr.bytes.slice();
  const res = ext === 'step' || ext === 'stp' ? o.ReadStepFile(datos, params) : ext === 'iges' || ext === 'igs' ? o.ReadIgesFile(datos, params) : o.ReadBrepFile(datos, params);
  if (!res || !res.success) throw new Error('No se pudo leer el archivo CAD ' + pr.nombre + '.');
  const mallas = res.meshes.map((m, i) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(m.attributes.position.array, 3));
    if (m.attributes.normal) g.setAttribute('normal', new THREE.Float32BufferAttribute(m.attributes.normal.array, 3));
    if (m.index) g.setIndex(new THREE.Uint32BufferAttribute(Uint32Array.from(m.index.array), 1));
    if (!m.attributes.normal) g.computeVertexNormals();
    const base = m.color ? new THREE.Color(m.color[0], m.color[1], m.color[2]) : new THREE.Color(0x9aa7b0);
    let material = new THREE.MeshStandardMaterial({ color: base, metalness: 0.3, roughness: 0.55 });
    // caras con color propio: grupos con su material
    if (m.brep_faces && m.brep_faces.some(f => f.color) && m.index) {
      const mats = [material], clave = new Map();
      for (const f of m.brep_faces) {
        let mi = 0;
        if (f.color) { const k = f.color.join(','); if (!clave.has(k)) { clave.set(k, mats.length); mats.push(new THREE.MeshStandardMaterial({ color: new THREE.Color(...f.color), metalness: 0.3, roughness: 0.55 })); } mi = clave.get(k); }
        g.addGroup(f.first * 3, (f.last - f.first + 1) * 3, mi);
      }
      material = mats;
    }
    const malla = new THREE.Mesh(g, material); malla.name = m.name || ('Pieza ' + (i + 1));
    return malla;
  });
  const construir = (n, prof) => {
    const grupo = new THREE.Group(); grupo.name = n.name || (prof === 0 ? pr.nombre.replace(/\.[^.]+$/, '') : 'Conjunto');
    for (const i of n.meshes || []) { const m = mallas[i]; grupo.add(m.parent ? m.clone() : m); }
    for (const c of n.children || []) grupo.add(construir(c, prof + 1));
    return grupo;
  };
  return construir(res.root, 0);
}

// ---------------------------------------------------------------- conversión a GLB
export async function aGLB(objeto) {
  const ex = new GLTFExporter();
  const r = await ex.parseAsync(objeto, { binary: true, onlyVisible: false, maxTextureSize: 4096 });
  return new Uint8Array(r);
}
// carga un GLB del proyecto y devuelve el objeto y el mapa nodo glTF → Object3D
export async function cargarGLB(bytes) {
  const g = await lectorGLTF(new THREE.LoadingManager()).parseAsync(ab(bytes), '');
  // Nodo glTF → objeto de la escena. No se usa parser.associations: cuando varias ocurrencias comparten la misma malla
  // (piezas repetidas), los clones comparten el registro y se pierde el índice de nodo. getDependency('node', i) devuelve
  // el objeto ya creado (está en caché) y es el mismo que cuelga de la escena.
  const refs = new Map(), n = (g.parser.json.nodes || []).length;
  const enEscena = new Set(); g.scene.traverse(o => enEscena.add(o));
  for (let i = 0; i < n; i++) { const o = await g.parser.getDependency('node', i); if (o && enEscena.has(o)) refs.set(i, o); }
  return { objeto: g.scene, refs, gltf: g };
}

// Árbol de piezas a partir de los nodos glTF: cada nodo con geometría propia es una pieza; los nodos sin geometría que
// contienen piezas son conjuntos. Devuelve una lista plana [{clave, padre, tipo, nombre, nodo, datos}].
export function arbolDeModelo(escena, refs) {
  const nodoDe = new Map([...refs].map(([n, o]) => [o, n]));
  const tieneGeoPropia = o => o.isMesh || o.children.some(c => c.isMesh && !nodoDe.has(c));
  const memo = new Map();
  const conPiezas = o => { if (memo.has(o)) return memo.get(o); let r = (nodoDe.has(o) && tieneGeoPropia(o)) || o.children.some(conPiezas); memo.set(o, r); return r; };
  const lista = [];
  const visitar = (o, padre) => {
    for (const c of o.children) {
      if (!conPiezas(c)) continue;
      const n = nodoDe.get(c);
      if (n === undefined) { visitar(c, padre); continue; }
      const propia = tieneGeoPropia(c), hijosConPiezas = c.children.some(conPiezas);
      const item = { clave: 'n' + n, padre, tipo: hijosConPiezas ? 'conjunto' : 'pieza', nombre: limpiarNombre(c.userData.name || c.name) || (propia ? 'Pieza ' + n : 'Conjunto ' + n), nodo: propia ? n : null, datos: datosCAD(c.userData) };
      lista.push(item);
      if (hijosConPiezas) {
        // si un conjunto tiene geometría propia, se añade como pieza dentro de él
        if (propia) { item.nodoConjunto = n; }
        visitar(c, item.clave);
      }
    }
  };
  visitar(escena, null);
  return lista;
}
function limpiarNombre(n) { return (n || '').replace(/_/g, ' ').replace(/\s+/g, ' ').trim(); }
function datosCAD(u) {
  if (!u) return null;
  const o = {}; for (const [k, v] of Object.entries(u)) if (k !== 'name' && (typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean') && String(v).length < 300) o[k] = v;
  return Object.keys(o).length ? o : null;
}
// código del plano al principio del nombre («24C base del cilindro», «12_eje…»)
export function codigoDeNombre(n) { const m = /^(\d{1,3}[A-Z]?)(?=[\s._-])/.exec(n || ''); return m ? m[1] : ''; }
