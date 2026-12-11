import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
let u = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows?api-version=2016-11-01&$top=250", fl = [];
while (u) { const p = await (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json(); fl.push(...(p.value || [])); u = p.nextLink; }
console.log("Total flujos IN_Prod:", fl.length);
for (const f of fl.filter(f => /opp|esi/i.test(f.properties.displayName)).sort((a, b) => a.properties.displayName.localeCompare(b.properties.displayName)))
  console.log(f.name, "|", f.properties.displayName, "|", f.properties.state, "| mod", f.properties.lastModifiedTime?.slice(0, 19));
console.log("--- modificados desde 2026-10-23:");
for (const f of fl.filter(f => f.properties.lastModifiedTime >= "2026-10-23T20")) console.log(f.name, "|", f.properties.displayName, "|", f.properties.lastModifiedTime);
