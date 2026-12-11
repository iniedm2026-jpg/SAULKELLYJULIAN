import zlib from "node:zlib";
export function leerZip(buf) {
  const out = {};
  let fin = buf.length - 22;
  while (buf.readUInt32LE(fin) !== 0x06054b50) fin--;
  const n = buf.readUInt16LE(fin + 10);
  let p = buf.readUInt32LE(fin + 16);
  for (let i = 0; i < n; i++) {
    const metodo = buf.readUInt16LE(p + 10), comp = buf.readUInt32LE(p + 20), lnom = buf.readUInt16LE(p + 28);
    const lext = buf.readUInt16LE(p + 30), lcom = buf.readUInt16LE(p + 32), off = buf.readUInt32LE(p + 42);
    const nombre = buf.slice(p + 46, p + 46 + lnom).toString("utf8");
    const lnL = buf.readUInt16LE(off + 26), lxL = buf.readUInt16LE(off + 28);
    const datos = buf.slice(off + 30 + lnL + lxL, off + 30 + lnL + lxL + comp);
    out[nombre] = metodo === 8 ? zlib.inflateRawSync(datos) : datos;
    p += 46 + lnom + lext + lcom;
  }
  return out;
}
