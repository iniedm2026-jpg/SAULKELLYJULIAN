// Solo lectura: busca apps y flujos de "Entregables" en todos los entornos.
import { loadToken, tokenRequest, getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const paTok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const flTok = await getAccessToken();
const envs = (await (await fetch("https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments?api-version=2016-11-01", { headers: { Authorization: `Bearer ${flTok}` } })).json()).value || [];
const re = /entreg/i;
for (const e of envs) {
  const nombre = e.properties.displayName;
  let url = `https://api.powerapps.com/providers/Microsoft.PowerApps/apps?api-version=2016-11-01&$filter=environment eq '${e.name}'`; const apps = [];
  while (url) { const j = await (await fetch(url, { headers: { Authorization: `Bearer ${paTok}` } })).json(); apps.push(...(j.value || [])); url = j.nextLink || null; }
  for (const a of apps.filter(a => re.test(a.properties.displayName))) console.log("APP ", nombre, "|", a.properties.displayName, a.name, "| publicada:", a.properties.lastPublishTime || a.properties.appVersion, "| dueño:", a.properties.owner?.email);
  let fu = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${e.name}/flows?api-version=2016-11-01`; const fl = [];
  while (fu) { const j = await (await fetch(fu, { headers: { Authorization: `Bearer ${flTok}` } })).json(); fl.push(...(j.value || [])); fu = j.nextLink || null; }
  for (const f of fl.filter(f => re.test(f.properties.displayName))) console.log("FLOW", nombre, "|", f.properties.displayName, f.name, f.properties.state, f.properties.lastModifiedTime);
  console.log("--", nombre, e.name, "apps:", apps.length, "flujos:", fl.length);
}
