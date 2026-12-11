import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const env = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const get = async u => { const r = await fetch(u, { headers: { Authorization: `Bearer ${tok}` } }); const x = await r.text(); try { return JSON.parse(x); } catch { return { status: r.status, x: x.slice(0, 300) }; } };
for (const id of ["de1315a7-d3c1-4c5d-9a23-28e31de2af5c"]) {
  const a = await get(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${id}?api-version=2016-11-01&$filter=environment eq '${env}'`);
  const p = a.properties || {};
  console.log("APP", id, "|", p.displayName, "| creada", p.createdTime, "| modificada", p.lastModifiedTime, "| publicada", p.lastPublishTime, "| appVersion", p.appVersion, "| propietario", p.owner?.displayName);
  const v = await get(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${id}/versions?api-version=2016-11-01&$filter=environment eq '${env}'`);
  const vs = (v.value || []).map(x => ({ n: x.name, t: x.properties?.appVersion || x.properties?.lastModifiedTime, pub: x.properties?.lifeCycleId || x.properties?.published, keys: Object.keys(x.properties || {}).join(",") }));
  console.log("Versiones:", vs.length);
  for (const x of vs.slice(0, 12)) console.log("  ", JSON.stringify(x).slice(0, 300));
  if (!v.value) console.log(JSON.stringify(v).slice(0, 500));
}
