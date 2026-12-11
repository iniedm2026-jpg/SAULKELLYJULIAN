// Solo lectura: extrae del .msapp los archivos de metadatos (no imágenes ni pantallas) y lista las fuentes de datos.
import fs from "node:fs";
import { leerZip } from "../scripts/zip.mjs";
const z = leerZip(fs.readFileSync(process.argv[2]));
const BS = String.fromCharCode(92);
for (const k of Object.keys(z)) if (!k.startsWith("Assets") && !k.startsWith("Src")) fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp5/msapp/" + k.split(BS).join("__"), z[k]);
const ds = JSON.parse(z["References" + BS + "DataSources.json"]);
for (const d of ds.DataSources) console.log(d.Name, "|", d.Type, "|", d.ApiId || "", d.TableName || "");
