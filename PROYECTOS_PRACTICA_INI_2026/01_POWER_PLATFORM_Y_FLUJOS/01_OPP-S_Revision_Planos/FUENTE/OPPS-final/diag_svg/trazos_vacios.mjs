// ¿Los trazos guardados están vacíos (PNG totalmente transparente)? Tamaño de cada uno.
import fs from "node:fs";
import zlib from "node:zlib";
const DIR = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
function transparente(b64) {
  const b = Buffer.from(b64, "base64");
  let p = 8, w = 0, h = 0, ct = 0, idat = [];
  while (p < b.length) {
    const len = b.readUInt32BE(p), tipo = b.toString("ascii", p + 4, p + 8);
    const d = b.subarray(p + 8, p + 8 + len);
    if (tipo === "IHDR") { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ct = d[9]; }
    if (tipo === "IDAT") idat.push(d);
    p += 12 + len;
  }
  if (ct !== 6) return `ct${ct}`;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const fila = w * 4 + 1;
  // con filtros, un alfa 0 en todo el PNG deja los bytes de alfa en 0 solo con filtro None/Sub; se revisa decodificando
  let prev = Buffer.alloc(w * 4), op = 0;
  for (let y = 0; y < h; y++) {
    const f = raw[y * fila], cur = Buffer.from(raw.subarray(y * fila + 1, (y + 1) * fila));
    for (let i = 0; i < cur.length; i++) {
      const a = i >= 4 ? cur[i - 4] : 0, up = prev[i], c = i >= 4 ? prev[i - 4] : 0;
      if (f === 1) cur[i] = (cur[i] + a) & 255; else if (f === 2) cur[i] = (cur[i] + up) & 255;
      else if (f === 3) cur[i] = (cur[i] + ((a + up) >> 1)) & 255;
      else if (f === 4) { const pa = Math.abs(up - c), pb = Math.abs(a - c), pc = Math.abs(a + up - 2 * c); cur[i] = (cur[i] + (pa <= pb && pa <= pc ? a : pb <= pc ? up : c)) & 255; }
    }
    for (let i = 3; i < cur.length; i += 4) if (cur[i]) op++;
    prev = cur;
  }
  return `${w}x${h} opacos=${op}`;
}
const filas = [];
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".svg")).sort()) {
  const s = fs.readFileSync(`${DIR}/${f}`, "utf8");
  for (const m of s.matchAll(/<image x='(-?\d+)' y='(-?\d+)' width='(\d+)' height='(\d+)' preserveAspectRatio='none' xlink:href='data:image\/png;base64,([^']*)'\/>/g)) {
    filas.push(`${f.slice(0, 19)} ${m[1]},${m[2]} ${m[3]}x${m[4]} b64=${m[5].length} ${transparente(m[5])}`);
  }
}
console.log(filas.join("\n"));
