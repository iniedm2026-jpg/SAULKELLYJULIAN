import fs from "node:fs";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const paTok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const env = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const list = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps?api-version=2016-11-01&$filter=environment eq '${env}'`, { headers: { Authorization: `Bearer ${paTok}` } })).json();
const quiero = ["OPP-S", "OPPS", "Documentos de Marcaciones", "939-INIE-DM"];
const res = {};
for (const a of list.value.filter(x => quiero.includes(x.properties.displayName))) {
  const det = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${a.name}?api-version=2016-11-01&$filter=environment eq '${env}'`, { headers: { Authorization: `Bearer ${paTok}` } })).json();
  const p = det.properties || {};
  const refs = Object.entries(p.connectionReferences || {}).map(([k, c]) => ({ k, nombre: c.displayName, id: c.id, flujo: c.flowNameOrId || c.workflowName || c.dataSources?.join?.(",") || "", apis: c.apiTier }));
  res[p.displayName] = { id: a.name, creada: p.createdTime, modificada: p.lastModifiedTime, publicada: p.lastPublishTime, version: p.appVersion, descripcion: p.description, creador: p.createdBy?.displayName, propietario: p.owner?.displayName, compartida: p.sharedUsersCount, grupos: p.sharedGroupsCount, archivo: p.appUris?.documentUri?.value ? "si" : "no", claves: Object.keys(p).join(","), refs };
  fs.writeFileSync(`${process.argv[2]}/app_${p.displayName.replace(/[^A-Za-z0-9-]/g, "_")}.json`, JSON.stringify(det, null, 1));
}
for (const [n, r] of Object.entries(res)) {
  console.log(`\n== ${n} | creada ${r.creada?.slice(0, 10)} | mod ${r.modificada?.slice(0, 10)} | publicada ${r.publicada?.slice(0, 10)} | compartida con ${r.compartida} usuarios / ${r.grupos} grupos | .msapp: ${r.archivo}`);
  for (const x of r.refs) console.log(`   ${x.nombre} | ${x.id?.split("/").pop()} | ${x.flujo}`);
}
