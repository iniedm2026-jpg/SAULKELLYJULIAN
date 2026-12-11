// Solo lectura: baja el HTTP_TimeCards_INI-PY de cada corrida de Get_Teams_TimeCards_INI-PY desde una fecha.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import fs from "node:fs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", FLUJO = "905b9f25-d9b9-4d9c-9dc2-ca4a2e06a94b";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const desde = process.argv[2] || "2026-11-01";
const dir = "D:/ClaudeTemp/marcaciones/inipy-2026-12-01/diario";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
let url = `${B}/environments/${ENV}/flows/${FLUJO}/runs?api-version=2016-11-01&$top=50`, runs = [];
while (url) { const j = await (await fetch(url, H)).json(); runs.push(...(j.value || [])); url = j.nextLink; if (runs.at(-1)?.properties?.startTime < desde) break; }
runs = runs.filter(r => r.properties.startTime >= desde);
const resumen = [];
for (const r of runs) {
  const p = r.properties, fila = { run: r.name, inicio: p.startTime, estado: p.status, trigger: p.trigger?.name };
  for (const ac of ["Initialize_variable_varFechaAyer", "HTTP_TimeCards_INI-PY"]) {
    const a = await (await fetch(`${B}/environments/${ENV}/flows/${FLUJO}/runs/${r.name}/actions/${ac}?api-version=2016-11-01`, H)).json();
    const o = a.properties?.outputsLink?.uri;
    if (!o) { fila[ac] = a.properties?.status || "sin salida"; continue; }
    const t = await (await fetch(o)).text();
    if (ac.startsWith("HTTP")) { fs.writeFileSync(`${dir}/${r.name}.http.json`, t); const j = JSON.parse(t); fila.http = j.statusCode; fila.n = j.body?.value?.length; fila.next = !!j.body?.["@odata.nextLink"]; }
    else fila.fecha = JSON.parse(t).variables?.[0]?.value;
  }
  resumen.push(fila); console.log(JSON.stringify(fila));
}
fs.writeFileSync(`${dir}/_resumen.json`, JSON.stringify(resumen, null, 1));
