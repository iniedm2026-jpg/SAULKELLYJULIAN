// Solo lectura: descarga la definición actual de todos los flujos OPPS del entorno IN_Prod.
// Uso: node respaldar_flujos.mjs <carpeta destino>
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const DEST = process.argv[2];
fs.mkdirSync(DEST, { recursive: true });
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}`;
let url = `${B}/flows?api-version=2016-11-01`; const flujos = [];
while (url) { const j = await (await fetch(url, H)).json(); flujos.push(...(j.value || [])); url = j.nextLink || null; }
const opps = flujos.filter(f => /opps/i.test(f.properties.displayName));
for (const f of opps) {
  const j = await (await fetch(`${B}/flows/${f.name}?api-version=2016-11-01&$expand=properties.connectionreferences`, H)).json();
  const p = j.properties;
  const out = { flowId: f.name, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences };
  fs.writeFileSync(`${DEST}/${p.displayName}__${f.name}.json`, JSON.stringify(out, null, 2));
  console.log(p.state.padEnd(8), p.lastModifiedTime, p.displayName, f.name);
}
console.log("total flujos entorno:", flujos.length, "| OPPS:", opps.length);
