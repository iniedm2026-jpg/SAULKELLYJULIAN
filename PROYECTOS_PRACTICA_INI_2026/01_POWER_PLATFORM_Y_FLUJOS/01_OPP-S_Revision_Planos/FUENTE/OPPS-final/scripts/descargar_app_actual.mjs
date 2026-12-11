// Solo lectura: descarga las últimas versiones de la app OPP-S y extrae sus pantallas (Src/*.pa.yaml).
import fs from "node:fs";
import path from "node:path";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "./zip.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const DEST = "D:/ClaudeTemp/OPPS-final/app_actual";
const n = Number(process.argv[2] || 3);
// Las entradas del .msapp vienen como "Src\pantalla.pa.yaml" (barra invertida).
const esSrc = k => k.startsWith("Src\\") || k.startsWith("Src/");
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const vers = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
for (const v of vers.value.slice(0, n)) {
  const p = v.properties.appDefinition.properties;
  const dir = path.join(DEST, v.name);
  fs.mkdirSync(path.join(dir, "Src"), { recursive: true });
  const buf = Buffer.from(await (await fetch(p.appUris.documentUri.value)).arrayBuffer());
  fs.writeFileSync(path.join(dir, `OPP-S__${v.name}.msapp`), buf);
  const archivos = leerZip(buf);
  const src = Object.keys(archivos).filter(esSrc);
  for (const k of src) fs.writeFileSync(path.join(dir, "Src", k.slice(4)), archivos[k]);
  fs.writeFileSync(path.join(dir, "version.json"), JSON.stringify({ version: v.name, estado: p.lifeCycleId, publicada: p.lastPublishTime, comentario: p.commitMessage }, null, 2));
  console.log(v.name, p.lifeCycleId, buf.length, "bytes;", src.map(k => k.slice(4)).join(", "));
}
