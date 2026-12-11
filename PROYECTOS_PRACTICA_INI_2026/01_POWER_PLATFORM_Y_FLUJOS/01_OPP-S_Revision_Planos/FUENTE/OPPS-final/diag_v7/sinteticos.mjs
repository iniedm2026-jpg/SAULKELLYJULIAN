// Archivos de prueba para v7 (casos que no hay entre los archivos reales). Arma los SVG "interiores"; los
// exteriores (anidados como los guardó el editor cuando el lienzo se montaba antes de llegar el archivo) los arma
// después pfx_run con formulas_carrera*.json.
import fs from "node:fs";
import zlib from "node:zlib";

const D = "D:/ClaudeTemp/OPPS-final/diag_v7/sint";
fs.mkdirSync(D, { recursive: true });
const leer = f => fs.readFileSync(f, "utf8");

// PNG RGBA pequeño (trazo rojo en diagonal sobre transparente), como los que guarda el lápiz.
function png(w, h) {
  const crcT = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = b => { let c = 0xffffffff; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const trozo = (tipo, datos) => {
    const t = Buffer.concat([Buffer.from(tipo), datos]);
    const l = Buffer.alloc(4); l.writeUInt32BE(datos.length);
    const c = Buffer.alloc(4); c.writeUInt32BE(crc(t));
    return Buffer.concat([l, t, c]);
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  const filas = [];
  for (let y = 0; y < h; y++) {
    const f = Buffer.alloc(1 + w * 4);
    for (let x = 0; x < w; x++) if (Math.abs(x * h / w - y) < 3) { f[1 + x * 4] = 220; f[4 + x * 4] = 255; }
    filas.push(f);
  }
  return "data:image/png;base64," + Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), trozo("IHDR", ihdr),
    trozo("IDAT", zlib.deflateSync(Buffer.concat(filas))), trozo("IEND", Buffer.alloc(0))]).toString("base64");
}

// S2) Archivo del 28/10 por la tarde (copia v1) con un trazo del lápiz fuera de las marcas, como los guardaba v5.
const hoja = leer("D:/ClaudeTemp/OPPS-final/diag_svg/v7_HOJA2_1__recibido.svg");
const trazo = `<image x='250' y='1000' width='400' height='200' preserveAspectRatio='none' xlink:href='${png(200, 100)}'/>`;
fs.writeFileSync(`${D}/v5_con_trazo.svg`, hoja.replace("<!--opps-formas-->", trazo + "<!--opps-formas-->"));

// S5) Archivo con la copia dañada (no se puede leer): ese nivel debe quedar como imagen.
const pa = leer("D:/ClaudeTemp/OPPS-final/diag_svg/v7_PA_Sist_img__recibido.svg");
fs.writeFileSync(`${D}/copia_rota.svg`, pa.replace(`{"esq":"ID","f":[`, `{"esq":"ID","f":[[`));
console.log("ok", fs.readdirSync(D).join(", "));
