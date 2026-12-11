// Crea en IN_Prod el flujo nuevo OPPSdiasFaltantesDiario (activado). Ejecutar SOLO con la confirmación del usuario.
// Uso: node publicar_flujo_diario.mjs <ruta del JSON del flujo>
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const snap = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const token = await getAccessToken();
const call = async (method, url, body) => {
  const r = await fetch(`${url}${url.includes("?") ? "&" : "?"}api-version=2016-11-01`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
// No crear un duplicado si ya existe un flujo con el mismo nombre.
const existentes = [
  ...((await call("GET", `${B}?$filter=search('team')`)).body?.value || []),
  ...((await call("GET", `${B}?$filter=search('personal')`)).body?.value || []),
];
const ya = existentes.find(f => f.properties?.displayName === snap.displayName);
if (ya) { console.log("Ya existe:", ya.name, ya.properties.state); process.exit(0); }
const c = await call("POST", B, { properties: { displayName: snap.displayName, definition: snap.definition, connectionReferences: snap.connectionReferences, state: "Started" } });
if (c.status >= 300) { console.log("Error:", c.status, JSON.stringify(c.body).slice(0, 1500)); process.exit(1); }
console.log("Creado:", c.body.name, c.body.properties?.state, c.body.properties?.displayName);
