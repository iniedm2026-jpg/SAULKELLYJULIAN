// Solo lectura: versión actual de la app OPP-S (para comprobar que no cambió desde el respaldo).
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const r = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
for (const v of r.value.slice(0, 3)) { const p = v.properties.appDefinition?.properties || {}; console.log(v.name, v.properties.appVersion, p.lifeCycleId, p.lastPublishTime); }
