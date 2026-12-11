// Solo lectura: cuenta todas las versiones de la app (con paginación) y numera como el portal (1 = la más antigua).
import fs from "node:fs";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
let url = `https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`;
const todas = [];
while (url) { const j = await (await fetch(url, { headers: { Authorization: `Bearer ${tok}` } })).json(); todas.push(...(j.value || [])); url = j.nextLink || null; }
const filas = todas.map(v => { const p = v.properties.appDefinition?.properties || {}; return { name: v.name, ciclo: p.lifeCycleId, publicada: p.lastPublishTime || "", modificada: p.lastModifiedTime || "", appVersion: v.properties.appVersion || p.appVersion || "" }; })
  .sort((a, b) => a.name.localeCompare(b.name));
filas.forEach((f, i) => f.numero = i + 1);
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp5/publicacion/versiones_antes.json", JSON.stringify(filas, null, 2));
console.log("total:", filas.length);
for (const f of filas.slice(-5)) console.log(f.numero, f.name, f.ciclo, f.publicada);
const app = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
console.log("app.appVersion:", app.properties?.appVersion, "| nombre:", app.properties?.displayName, "| propietario:", app.properties?.owner?.email || app.properties?.createdBy?.email);
console.log("keys:", Object.keys(app.properties || {}).join(","));
