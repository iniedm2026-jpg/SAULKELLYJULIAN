import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const pa = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const env = process.argv[2];
for (const api of ["shared_onedriveforbusiness"]) {
  const r = await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/${api}/connections?api-version=2016-11-01&$filter=environment eq '${env}'`, { headers: { Authorization: `Bearer ${pa}` } });
  const o = await r.json();
  console.log("==", api, r.status);
  for (const c of o.value || []) console.log("  ", c.name, "|", c.properties.displayName, "|", (c.properties.statuses || []).map(s => s.status).join(","), "|", c.properties.createdBy?.userPrincipalName || "", "|", c.properties.createdTime?.slice(0, 10));
}
