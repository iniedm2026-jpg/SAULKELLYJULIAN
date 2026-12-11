import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${token}` } };
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
for (const env of ["e42f9227-da75-e921-a616-9693cdb45315", "9abd7fc3-6832-e290-b7fb-b9274ab38415"]) {
  const r = await fetch(`${B}/environments/${env}/apis/shared_sharepointonline/connections?api-version=2016-11-01`, H);
  const j = await r.json();
  console.log("ENV", env, "conexiones SP:", r.status, (j.value || []).map(c => `${c.name} [${c.properties.displayName}] ${c.properties.statuses?.map(s => s.status)}`).join(" ; ") || JSON.stringify(j).slice(0, 200));
  let url = `${B}/environments/${env}/flows?api-version=2016-11-01`; const flows = [];
  while (url) { const p = await (await fetch(url, H)).json(); flows.push(...(p.value || [])); url = p.nextLink; }
  for (const fl of flows) {
    const d = await (await fetch(`${B}/environments/${env}/flows/${fl.name}?api-version=2016-11-01`, H)).json();
    const s = JSON.stringify(d.properties?.definition || {});
    if (!/VMO|LM[-_ ]?Proyectos|Lista ?Maestra/i.test(s)) continue;
    const ds = [...new Set([...s.matchAll(/"dataset":"([^"]+)"/g)].map(m => m[1]))];
    const tb = [...new Set([...s.matchAll(/"table":"([^"]+)"/g)].map(m => m[1]))];
    const names = [...new Set([...s.matchAll(/"([0-9a-f-]{36})":"([^"]{1,80})"/g)].map(m => m[2] + "=" + m[1]))];
    console.log(" FLOW", fl.properties.displayName, "| sitios:", ds.join(", "), "| tablas:", tb.join(", "), "| meta:", names.slice(0, 10).join(", "));
  }
}
