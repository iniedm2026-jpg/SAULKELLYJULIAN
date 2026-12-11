import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const j = await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" });
const env = "e42f9227-da75-e921-a616-9693cdb45315";
const r = await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/shared_sharepointonline/connections?api-version=2016-11-01&$filter=environment eq '${env}'`, { headers: { Authorization: `Bearer ${j.access_token}` } });
const o = await r.json();
if (!o.value) console.log(r.status, JSON.stringify(o).slice(0, 300));
for (const c of o.value || []) console.log(c.name, "|", c.properties.displayName, "|", (c.properties.statuses || []).map(s => s.status).join(","), "|", c.properties.createdBy?.userPrincipalName || c.properties.createdBy?.email || "", "|", c.properties.createdTime);
