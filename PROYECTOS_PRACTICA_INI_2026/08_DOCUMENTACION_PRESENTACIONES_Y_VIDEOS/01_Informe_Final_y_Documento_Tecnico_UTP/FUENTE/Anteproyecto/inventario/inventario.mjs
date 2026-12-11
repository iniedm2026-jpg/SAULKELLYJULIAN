import fs from "node:fs";
import { getAccessToken, loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const flowTok = await getAccessToken();
const t = loadToken();
const paTok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const envs = { IN_Prod: "9abd7fc3-6832-e290-b7fb-b9274ab38415", IN_DevTest: "e42f9227-da75-e921-a616-9693cdb45315", "SHIFTS-INIE-DM": "afe25557-7e05-ee4a-8e8b-7b5c97ebdf00", Default: "Default-e9d094df-e4a7-405f-aeaf-13ec2fb28cef" };
const out = { flows: {}, apps: {} };
for (const [n, e] of Object.entries(envs)) {
  let u = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${e}/flows?api-version=2016-11-01&$top=250`, fl = [];
  while (u) { const p = await (await fetch(u, { headers: { Authorization: `Bearer ${flowTok}` } })).json(); fl.push(...(p.value || [])); u = p.nextLink; }
  out.flows[n] = fl.map(f => ({ id: f.name, nombre: f.properties.displayName, estado: f.properties.state, creado: f.properties.createdTime, modificado: f.properties.lastModifiedTime, creador: f.properties.creator?.userId }));
  const a = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps?api-version=2016-11-01&$filter=environment eq '${e}'`, { headers: { Authorization: `Bearer ${paTok}` } })).json();
  out.apps[n] = (a.value || []).map(x => ({ id: x.name, nombre: x.properties.displayName, tipo: x.properties.appType, creado: x.properties.createdTime, modificado: x.properties.lastModifiedTime, publicado: x.properties.appVersion, propietario: x.properties.owner?.email || x.properties.owner?.displayName, conexiones: Object.values(x.properties.connectionReferences || {}).map(c => c.displayName).join(", ") }));
}
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 1));
for (const [n, fl] of Object.entries(out.flows)) console.log(`== Flujos ${n}: ${fl.length}`);
for (const [n, ap] of Object.entries(out.apps)) { console.log(`== Apps ${n}: ${ap.length}`); for (const a of ap) console.log(`   ${a.nombre} | ${a.tipo} | creada ${a.creado?.slice(0,10)} | mod ${a.modificado?.slice(0,10)} | ${a.conexiones}`); }
