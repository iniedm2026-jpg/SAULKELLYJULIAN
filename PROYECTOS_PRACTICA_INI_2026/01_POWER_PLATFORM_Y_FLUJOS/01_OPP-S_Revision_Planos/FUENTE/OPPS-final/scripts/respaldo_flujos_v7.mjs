// Solo lectura: copia la definición vigente de todos los flujos OPPS del entorno (antes de los cambios del 28/10, v7).
// Uso: node respaldo_flujos_v7.mjs <carpeta destino>
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const DEST = process.argv[2];
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const token = await getAccessToken();
const getJ = async url => {
  const r = await fetch(url + (url.includes("?") ? "&" : "?") + "api-version=2016-11-01", { headers: { Authorization: `Bearer ${token}` } });
  if (!r.ok) throw new Error(`${r.status} ${url}: ${(await r.text()).slice(0, 300)}`);
  return r.json();
};
fs.mkdirSync(DEST, { recursive: true });
// Todos los flujos del entorno cuyo nombre empieza por OPPS (incluye los creados después del respaldo del 26/10).
let lista = [], url = `${B}?$top=50`;
while (url) {
  const j = await getJ(url);
  lista.push(...j.value);
  url = j.nextLink ? j.nextLink.replace(/[?&]api-version=[^&]*/, "") : null;
}
const opps = lista.filter(f => /^OPPS/i.test(f.properties.displayName));
for (const f0 of opps) {
  const f = await getJ(`${B}/${f0.name}`);
  const p = f.properties;
  const snap = { flowId: f0.name, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences };
  const archivo = `${p.displayName}__${f0.name}.json`;
  fs.writeFileSync(path.join(DEST, archivo), JSON.stringify(snap, null, 2));
  console.log(`${p.displayName} | ${p.state} | ${p.lastModifiedTime} | ${archivo}`);
}
console.log(`${opps.length} flujos OPPS de ${lista.length} en el entorno`);
