// Respaldo 01/12/2026 antes de PP-18 (DXF → símbolos): app (últimas 3 versiones + pantallas) y flujos OPP-S (incluye OPPSdxfASvg).
import fs from "node:fs";
import path from "node:path";
import { getAccessToken, loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const DEST = process.argv[2];
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const mk = d => (fs.mkdirSync(d, { recursive: true }), d);
const t = loadToken();
const paTok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const flowTok = await getAccessToken();
const getJ = async (u, tok) => { const r = await fetch(u, { headers: { Authorization: `Bearer ${tok}` } }); if (!r.ok) throw new Error(`${r.status} ${u}`); return r.json(); };
const sinSas = o => JSON.parse(JSON.stringify(o, (k, v) => (typeof v === "string" && /sig=/.test(v) ? v.replace(/\?.*$/, "?[SAS omitido]") : v)));
const man = { fecha: new Date().toISOString(), app: {}, flujos: [] };
// App
const dApp = mk(path.join(DEST, "app", "OPP-S"));
const app = await getJ(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, paTok);
const vers = await getJ(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, paTok);
fs.writeFileSync(path.join(dApp, "app_metadatos.json"), JSON.stringify(sinSas(app), null, 2));
fs.writeFileSync(path.join(dApp, "app_versiones.json"), JSON.stringify(vers.value.map(v => { const p = v.properties.appDefinition?.properties || {};
  return { version: v.name, appVersion: v.properties.appVersion, estado: p.lifeCycleId, publicada: p.lastPublishTime }; }), null, 2));
for (const v of vers.value.slice(0, 3)) {
  const p = v.properties.appDefinition.properties;
  const buf = Buffer.from(await (await fetch(p.appUris.documentUri.value)).arrayBuffer());
  const et = `${p.lifeCycleId === "Published" ? "publicada" : "version"}_${v.name}`;
  fs.writeFileSync(path.join(dApp, `OPP-S__${et}.msapp`), buf);
  const dP = mk(path.join(dApp, `pantallas_${et}`));
  for (const [n, b] of Object.entries(leerZip(buf))) if (/^Src[\/]/.test(n)) fs.writeFileSync(path.join(dP, n.split(/[\/]/).pop()), b);
  man.app[et] = buf.length;
}
// Flujos OPP-S
const dFl = mk(path.join(DEST, "flujos"));
let url = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows?api-version=2016-11-01`, todos = [];
while (url) { const r = await getJ(url, flowTok); todos.push(...r.value); url = r.nextLink; }
for (const f of todos.filter(f => /^OPPS/.test(f.properties.displayName))) {
  const d = await getJ(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${f.name}?api-version=2016-11-01`, flowTok);
  const p = d.properties;
  fs.writeFileSync(path.join(dFl, `${p.displayName}__${f.name}.json`), JSON.stringify({ flowId: f.name, environment: ENV, displayName: p.displayName, state: p.state,
    lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences }, null, 2));
  man.flujos.push([p.displayName, f.name, p.state, p.lastModifiedTime]);
}
fs.writeFileSync(path.join(DEST, "manifiesto.json"), JSON.stringify(man, null, 2));
console.log(JSON.stringify(man.app), "\nflujos:", man.flujos.length, "\n" + man.flujos.map(x => x.join(" | ")).join("\n"));
