// Solo lectura: descarga la versión PUBLICADA actual de la app OPP-S (documento de la app, con SAS vigente)
// y extrae sus pantallas en app_actual/<versión>/Src.
import fs from "node:fs";
import path from "node:path";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "./zip.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const DEST = "D:/ClaudeTemp/OPPS-final/app_actual";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const H = { headers: { Authorization: `Bearer ${tok}` } };
const app = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, H)).json();
const p = app.properties;
const nombre = p.appVersion.replace(/[-:]/g, "").replace(/\.\d+/, "");
const dir = path.join(DEST, nombre);
fs.mkdirSync(path.join(dir, "Src"), { recursive: true });
const r = await fetch(p.appUris.documentUri.value);
const buf = Buffer.from(await r.arrayBuffer());
if (!r.ok) throw new Error(`${r.status} ${buf.slice(0, 300)}`);
fs.writeFileSync(path.join(dir, `OPP-S__${nombre}.msapp`), buf);
const archivos = leerZip(buf);
const src = Object.keys(archivos).filter(k => k.startsWith("Src\\") || k.startsWith("Src/"));
for (const k of src) fs.writeFileSync(path.join(dir, "Src", k.slice(4)), archivos[k]);
fs.writeFileSync(path.join(dir, "version.json"), JSON.stringify({ version: nombre, appVersion: p.appVersion, publicada: p.lastPublishTime, modificada: p.lastModifiedTime }, null, 2));
console.log(nombre, buf.length, "bytes;", src.map(k => k.slice(4)).join(", "));
