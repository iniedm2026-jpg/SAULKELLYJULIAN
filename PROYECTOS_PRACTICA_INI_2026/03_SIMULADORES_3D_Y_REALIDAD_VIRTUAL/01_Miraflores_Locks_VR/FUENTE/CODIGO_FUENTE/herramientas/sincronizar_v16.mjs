// v1.6 · Copia los recursos de la entrega (modelos exportados desde Blender y sonidos propios) a recursos/v16 para que
// esbuild los incruste en el HTML único. Lo llama construir.mjs; también se puede ejecutar solo.
// Texturas compartidas: el nicho PC-4 y el actuador usan los mismos juegos PBR (mismas imágenes WEBP) que el entorno de
// exploración. Para no incrustarlas dos veces, en la copia del juego esas imágenes se sustituyen por un PNG de 1 × 1 y el
// juego vuelve a enlazar, al cargar, la imagen del entorno con el mismo nombre (nicho_pc4.js). Los GLB completos e
// independientes quedan en MODELOS_EXPORTADOS.
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';

const PNG1 = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
const COMPARTEN = { 'nicho_pc4.glb': 'pe3_replica.glb', 'actuador_compuerta.glb': 'pe3_replica.glb' };   // v1.6 fases: base = túnel PE-3 (réplica)

export function leerGLB(buf) {
  const jl = buf.readUInt32LE(12), json = JSON.parse(buf.toString('utf8', 20, 20 + jl));
  const o = 20 + jl, bl = buf.readUInt32LE(o), bin = buf.subarray(o + 8, o + 8 + bl);
  return { json, bin };
}
function escribirGLB(json, bin) {
  let js = Buffer.from(JSON.stringify(json), 'utf8'); const jp = (4 - js.length % 4) % 4; if (jp) js = Buffer.concat([js, Buffer.alloc(jp, 0x20)]);
  const bp = (4 - bin.length % 4) % 4; if (bp) bin = Buffer.concat([bin, Buffer.alloc(bp)]);
  const h = Buffer.alloc(12); h.writeUInt32LE(0x46546c67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(12 + 8 + js.length + 8 + bin.length, 8);
  const cj = Buffer.alloc(8); cj.writeUInt32LE(js.length, 0); cj.writeUInt32LE(0x4e4f534a, 4);
  const cb = Buffer.alloc(8); cb.writeUInt32LE(bin.length, 0); cb.writeUInt32LE(0x004e4942, 4);
  return Buffer.concat([h, cj, js, cb, bin]);
}
const imagenes = ({ json, bin }) => new Map((json.images || []).map(im => { const bv = json.bufferViews[im.bufferView]; return [im.name, bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength)]; }));
// copia de 'src' sin las imágenes idénticas (mismo nombre y mismos bytes) a las de 'base'
export function sinTexturasCompartidas(src, base) {
  const B = imagenes(leerGLB(fs.readFileSync(base))), G = leerGLB(fs.readFileSync(src)), { json, bin } = G;
  const repl = new Map(); let ahorro = 0;
  for (const im of json.images || []) {
    const bv = json.bufferViews[im.bufferView], data = bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength), b = B.get(im.name);
    if (b && b.length === data.length && b.equals(data)) { repl.set(im.bufferView, PNG1); im.mimeType = 'image/png'; im.extras = { ...(im.extras || {}), v16_compartida: true }; ahorro += data.length; }
  }
  const parts = []; let off = 0;
  json.bufferViews.forEach((bv, i) => {
    const data = repl.get(i) || bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength), pad = (4 - off % 4) % 4;
    if (pad) { parts.push(Buffer.alloc(pad)); off += pad; }
    bv.byteOffset = off; bv.byteLength = data.length; parts.push(data); off += data.length;
  });
  const nb = Buffer.concat(parts); json.buffers[0].byteLength = nb.length;
  return { glb: escribirGLB(json, nb), ahorro, compartidas: repl.size };
}

export function sincronizar(root) {
  const entrega = path.resolve(root, '..');                         // MIRAFLORES_LOCKS_V1_6 (o la copia de trabajo _FASES)
  const dst = path.join(root, 'recursos', 'v16'), dsnd = path.join(dst, 'sonidos');
  fs.mkdirSync(dsnd, { recursive: true });
  let n = 0;
  const viejo = (a, b) => !fs.existsSync(b) || fs.statSync(b).mtimeMs < fs.statSync(a).mtimeMs;
  const copy = (a, b) => { if (!fs.existsSync(a)) return; const sa = fs.statSync(a); if (fs.existsSync(b) && fs.statSync(b).mtimeMs >= sa.mtimeMs && fs.statSync(b).size === sa.size) return; fs.copyFileSync(a, b); n++; };
  const mod = path.join(entrega, 'MODELOS_EXPORTADOS');
  if (fs.existsSync(mod)) for (const f of fs.readdirSync(mod)) {
    if (!/\.(glb|json)$/i.test(f)) continue;
    const a = path.join(mod, f), b = path.join(dst, f), base = COMPARTEN[f] && path.join(mod, COMPARTEN[f]);
    if (base && fs.existsSync(base)) {
      if (viejo(a, b) || viejo(base, b)) { const r = sinTexturasCompartidas(a, base); fs.writeFileSync(b, r.glb); n++; console.log(`  ${f}: ${r.compartidas} imágenes compartidas con ${COMPARTEN[f]} (−${(r.ahorro / 1e6).toFixed(1)} MB)`); }
    } else copy(a, b);
  }
  const snd = path.join(entrega, 'SONIDOS');
  if (fs.existsSync(snd)) for (const f of fs.readdirSync(snd)) if (/\.wav$/i.test(f)) copy(path.join(snd, f), path.join(dsnd, f));
  return n;
}
if (process.argv[1] && url.pathToFileURL(process.argv[1]).href === import.meta.url) {
  const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
  console.log('recursos copiados:', sincronizar(root));
}
