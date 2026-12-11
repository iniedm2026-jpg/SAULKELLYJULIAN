// Solo lectura: conexiones de Office 365 Outlook y Mail visibles para la cuenta en IN_Prod (dueño y estado).
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
for (const api of ["shared_office365", "shared_sendmail"]) {
  const j = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/${api}/connections?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
  if (!j.value) { console.log(api, JSON.stringify(j).slice(0, 300)); continue; }
  for (const c of j.value) console.log(api, c.name, "|", c.properties.displayName, "|", c.properties.createdBy?.userPrincipalName || c.properties.createdBy?.email, "|", (c.properties.statuses || []).map(s => s.status).join(","));
}
