import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const env = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
for (const aud of ["https://service.powerapps.com//.default", "https://api.bap.microsoft.com//.default"]) {
  let tok;
  try { tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: aud })).access_token; } catch (e) { console.log(aud, "token ERROR", e.message); continue; }
  const r = await fetch(`https://api.bap.microsoft.com/providers/Microsoft.BusinessAppPlatform/environments/${env}/listPackageResources?api-version=2016-11-01`, {
    method: "POST", headers: { Authorization: `Bearer ${tok}`, "Content-Type": "application/json" },
    body: JSON.stringify({ baseResourceIds: ["/providers/Microsoft.PowerApps/apps/de1315a7-d3c1-4c5d-9a23-28e31de2af5c"] }) });
  const x = await r.text();
  console.log(aud, "→", r.status, x.slice(0, 1500));
}
