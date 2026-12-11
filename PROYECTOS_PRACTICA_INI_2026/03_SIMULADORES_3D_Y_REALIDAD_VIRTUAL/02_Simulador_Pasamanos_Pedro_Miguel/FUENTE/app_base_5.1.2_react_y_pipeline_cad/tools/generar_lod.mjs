// generar_lod.mjs - niveles de detalle (LOD) precalculados para el modelo del pasamanos.
// Para cada primitiva del GLB con muchos triangulos calcula hasta tres listas de indices simplificadas (meshoptimizer,
// modo "sloppy": agrupa vertices por celdas, valido aunque la malla sea una reja de miles de barras sueltas).
// Los niveles reutilizan los MISMOS vertices del modelo original: en el visor solo se cambia el indice, sin
// memoria extra de vertices. No se modifica el GLB.
// Formato de salida (pasamanos_lod.bin): u32 longitud de cabecera + cabecera JSON + relleno a 4 bytes + datos.
//   cabecera = { version, entradas: [{ m, p, n0, v, niveles: [{ err, n, off, bytes }] }] }
//   m/p = indice de malla y primitiva glTF, n0 = indices originales, v = vertices, err = error relativo a la
//   diagonal de la malla, n = indices del nivel, off = desplazamiento en los datos, bytes = 2 (Uint16) o 4 (Uint32).
// Uso: node tools/generar_lod.mjs <entrada.glb> <salida.bin>
import { fileURLToPath, pathToFileURL } from 'url'
import fs from 'fs'
import path from 'path'

const ROOT = fileURLToPath(new URL('..', import.meta.url)).slice(0, -1)
const mod = (p) => pathToFileURL(path.join(ROOT, 'tools', 'node', 'node_modules', p)).href
const { NodeIO } = await import(mod('@gltf-transform/core/dist/index.js'))
const { ALL_EXTENSIONS } = await import(mod('@gltf-transform/extensions/dist/index.js'))
const { dequantize } = await import(mod('@gltf-transform/functions/dist/index.js'))
const { MeshoptDecoder, MeshoptSimplifier } = await import(mod('meshoptimizer/index.js'))
await MeshoptDecoder.ready
await MeshoptSimplifier.ready

const [input, output] = process.argv.slice(2)
if (!input || !output) throw new Error('uso: node tools/generar_lod.mjs <entrada.glb> <salida.bin>')
const MIN_TRIS = 1500
// [proporcion objetivo de triangulos, error maximo relativo a la diagonal de la malla]
// el primer nivel (error muy pequeno) sustituye al original a pocos metros: la escalera de referencia y las
// rejillas tienen cientos de miles de triangulos que no se distinguen a esa distancia
const LEVELS = [
  [0.3, 0.0006],
  [0.06, 0.004],
  [0.015, 0.015],
]

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
const doc = await io.read(input)
await doc.transform(dequantize({ pattern: /^POSITION$/ }))
const meshes = doc.getRoot().listMeshes()
const entries = []
const chunks = []
let offset = 0
let total0 = 0
const totals = LEVELS.map(() => 0)
meshes.forEach((mesh, m) => {
  mesh.listPrimitives().forEach((prim, p) => {
    const idxAcc = prim.getIndices()
    const posAcc = prim.getAttribute('POSITION')
    if (!idxAcc || !posAcc || prim.getMode() !== 4) return
    const n0 = idxAcc.getCount()
    const tris = n0 / 3
    if (tris < MIN_TRIS) return
    const pos = new Float32Array(posAcc.getArray())
    const v = posAcc.getCount()
    const idx = new Uint32Array(idxAcc.getArray())
    let mn = [Infinity, Infinity, Infinity]
    let mx = [-Infinity, -Infinity, -Infinity]
    for (let i = 0; i < pos.length; i += 3) for (let k = 0; k < 3; k++) {
      mn[k] = Math.min(mn[k], pos[i + k])
      mx[k] = Math.max(mx[k], pos[i + k])
    }
    const niveles = []
    let prev = n0
    LEVELS.forEach(([ratio, err], li) => {
      const target = Math.max(36, Math.floor((n0 * ratio) / 3) * 3)
      const [out, e] = MeshoptSimplifier.simplifySloppy(idx, pos, 3, null, target, err)
      // solo vale la pena si reduce al menos un tercio respecto al nivel anterior
      if (out.length === 0 || out.length > prev * 0.66) return
      const bytes = v <= 65535 ? 2 : 4
      const arr = bytes === 2 ? Uint16Array.from(out) : Uint32Array.from(out)
      const buf = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength)
      const pad = (4 - (buf.length % 4)) % 4
      chunks.push(buf, Buffer.alloc(pad))
      niveles.push({ err: +e.toFixed(6), n: out.length, off: offset, bytes })
      offset += buf.length + pad
      totals[li] += out.length / 3
      prev = out.length
    })
    if (!niveles.length) return
    total0 += tris
    entries.push({ m, p, n0, v, nombre: mesh.getName(), niveles })
  })
})
const header = Buffer.from(JSON.stringify({ version: 1, minTris: MIN_TRIS, entradas: entries }), 'utf8')
const headPad = (4 - ((4 + header.length) % 4)) % 4
const len = Buffer.alloc(4)
len.writeUInt32LE(header.length + headPad, 0)
fs.writeFileSync(output, Buffer.concat([len, header, Buffer.alloc(headPad, 0x20), ...chunks]))
console.log(`LOD: ${entries.length} primitivas con niveles · triangulos originales ${Math.round(total0)} -> ` + totals.map((t, i) => `N${i + 1} ${Math.round(t)}`).join(' · ') + ` · ${(fs.statSync(output).size / 1048576).toFixed(2)} MB`)
