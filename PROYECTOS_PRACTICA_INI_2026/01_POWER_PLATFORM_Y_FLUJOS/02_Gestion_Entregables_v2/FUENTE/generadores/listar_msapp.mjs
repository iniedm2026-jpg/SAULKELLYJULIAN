import fs from "node:fs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const z = leerZip(fs.readFileSync(process.argv[2]));
for (const k of Object.keys(z)) console.log(k, z[k].length);
if (process.argv[3]) { const dest = process.argv[3]; fs.mkdirSync(dest, { recursive: true });
  for (const k of Object.keys(z)) { const n = k.split(String.fromCharCode(92)).join("/"); const p = dest + "/" + n; fs.mkdirSync(p.slice(0, p.lastIndexOf("/")), { recursive: true }); fs.writeFileSync(p, z[k]); } }
