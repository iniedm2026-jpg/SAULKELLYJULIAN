// Solo lectura: lista las versiones de la app OPP-S y prueba la descarga del documento de la primera.
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const vers = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
for (const v of vers.value.slice(0, 8)) { const p = v.properties.appDefinition?.properties || {}; console.log(v.name, p.lifeCycleId, p.lastPublishTime || "", p.lastModifiedTime || v.properties.lastModifiedTime || ""); }
const app = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
console.log("app:", app.properties?.appVersion, app.properties?.lastPublishTime, app.properties?.lastModifiedTime);
const u = vers.value[0].properties.appDefinition.properties.appUris.documentUri.value;
const r = await fetch(u); const b = Buffer.from(await r.arrayBuffer()); console.log(r.status, b.length, b.slice(0, 400).toString());
