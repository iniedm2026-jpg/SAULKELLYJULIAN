// Solo lectura: extrae las pantallas (Src/*.pa.yaml) de un .msapp descargado.
import fs from "node:fs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const dir = process.argv[2];
const z = leerZip(fs.readFileSync(`${dir}/borrador.msapp`));
fs.mkdirSync(`${dir}/Src`, { recursive: true });
const norm = k => k.split(String.fromCharCode(92)).join("/");
const src = Object.keys(z).filter(k => norm(k).startsWith("Src/") && norm(k).endsWith(".pa.yaml"));
for (const k of src) fs.writeFileSync(`${dir}/Src/${norm(k).slice(4)}`, z[k]);
console.log(src.map(norm).join(", "));
