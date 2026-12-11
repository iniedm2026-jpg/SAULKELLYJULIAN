// Solo lectura: qué flujos de IN_Prod usan el script DayOff (u otra copia con ese nombre) y cuándo corrieron por última vez.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
let url = `${B}?api-version=2016-11-01`, flows = [];
while (url) { const j = await (await fetch(url, H)).json(); flows.push(...j.value); url = j.nextLink; }
for (const f of flows) {
  const n = f.properties.displayName;
  if (!/Correct|Marcac|TimeCard|Listas Unificadas|Registro de Estado|Consulta de estado/i.test(n)) continue;
  const d = await (await fetch(`${B}/${f.name}?api-version=2016-11-01&$expand=properties.definition`, H)).json();
  const s = JSON.stringify(d.properties.definition || {});
  const ids = [...new Set([...s.matchAll(/onedrive_business_itemlink%2F([A-Z0-9]+)/g)].map(m => m[1]))];
  const runs = (await (await fetch(`${B}/${f.name}/runs?api-version=2016-11-01&$top=1`, H)).json()).value || [];
  console.log(`${n} | ${f.properties.state} | usa DayOff: ${s.includes("CSZ2THJJGDKBH2SKFFHLG7VEWG")} | scripts: ${ids.length} | última corrida: ${runs[0]?.properties.startTime || "-"} ${runs[0]?.properties.status || ""}`);
}
