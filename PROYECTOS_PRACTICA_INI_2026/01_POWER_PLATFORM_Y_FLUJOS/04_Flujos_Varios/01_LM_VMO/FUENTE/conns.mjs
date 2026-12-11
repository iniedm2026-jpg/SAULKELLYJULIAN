import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const env = "e42f9227-da75-e921-a616-9693cdb45315";
const r = await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${env}/connections?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } });
const j = await r.json();
if (!j.value) { console.log(r.status, JSON.stringify(j).slice(0, 400)); process.exit(); }
for (const c of j.value) { const p = c.properties; if (/sharepoint/i.test(p.apiId)) console.log(c.name, "|", p.displayName, "|", p.statuses?.map(s => s.status).join(","), "|", p.createdBy?.userPrincipalName || p.createdBy?.email || ""); }
// flujos del entorno que usen SharePoint, para hallar sitios/listas LM y VMO
const f = await (await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${env}/flows?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
for (const fl of f.value || []) {
  const d = await (await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${env}/flows/${fl.name}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
  const s = JSON.stringify(d.properties?.definition || {});
  const hits = [...new Set([...s.matchAll(/"dataset":"([^"]+)","table":"([^"]+)"/g)].map(m => m[1] + " | " + m[2]))];
  const meta = [...new Set([...s.matchAll(/"([0-9a-f-]{36})":"([^"]*(?:LM|VMO|Proyecto)[^"]*)"/gi)].map(m => m[1] + "=" + m[2]))];
  if (hits.length || meta.length) console.log("FLOW", fl.properties.displayName, hits.slice(0, 8), meta.slice(0, 8));
}
