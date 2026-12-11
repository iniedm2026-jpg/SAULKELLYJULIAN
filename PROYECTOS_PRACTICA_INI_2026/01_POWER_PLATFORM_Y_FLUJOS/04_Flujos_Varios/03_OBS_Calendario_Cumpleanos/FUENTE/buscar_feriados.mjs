// Solo lectura: busca en las definiciones de todos los flujos de IN_Prod referencias a feriados / días libres.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const token = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${token}` } };
let url = `${B}?api-version=2016-11-01`, flows = [];
while (url) { const r = await (await fetch(url, H)).json(); flows.push(...r.value); url = r.nextLink; }
const re = /feriad|festiv|holiday|asueto|d[ií]as?\s*libres?|calendario/i;
for (const f of flows) {
  const d = await (await fetch(`${B}/${f.name}?api-version=2016-11-01`, H)).json();
  const s = JSON.stringify(d.properties?.definition || {});
  if (!re.test(s)) continue;
  const tablas = new Set();
  for (const m of s.matchAll(/"dataset":"([^"]+)","table":"([^"]+)"/g)) tablas.add(m[1] + " | " + m[2]);
  const ctx = [...s.matchAll(new RegExp(re.source, "gi"))].slice(0, 4).map(m => s.slice(Math.max(0, m.index - 80), m.index + 80));
  console.log("==", f.properties.displayName, f.name);
  for (const t of tablas) console.log("   tabla:", t);
  for (const c of ctx) console.log("   ...", c);
}
