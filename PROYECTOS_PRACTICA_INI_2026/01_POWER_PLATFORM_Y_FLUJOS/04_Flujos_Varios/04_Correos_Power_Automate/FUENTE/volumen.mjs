// Solo lectura: cuántos correos enviaron (acciones SendEmailV2 con éxito) los 13 flujos en los últimos 30 días; picos por día y por 5 minutos.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const get = async u => (await fetch(u.startsWith("http") ? u : API + u, H)).json();
const desde = new Date(Date.now() - 30 * 864e5).toISOString();
const envios = [];
for (const f of fs.readdirSync("original")) {
  const d = JSON.parse(fs.readFileSync("original/" + f, "utf8"));
  const s = JSON.stringify(d.definition); if (!s.includes('"SendEmailV2"')) continue;
  const nombres = []; (function w(a) { for (const [k, v] of Object.entries(a || {})) { if (v.inputs?.host?.operationId === "SendEmailV2") nombres.push(k); w(v.actions); w(v.else?.actions); for (const c of Object.values(v.cases || {})) w(c.actions); } })(d.definition.actions);
  let u = `/environments/${ENV}/flows/${d.flowId}/runs?api-version=2016-11-01&$top=50`; const runs = [];
  while (u) { const j = await get(u); const v = j.value || []; runs.push(...v); u = (v.length && v[v.length - 1].properties.startTime > desde) ? j.nextLink : null; }
  let n = 0;
  for (const r of runs.filter(r => r.properties.startTime > desde && r.properties.status !== "Running")) {
    for (const a of nombres) {
      const x = await get(`/environments/${ENV}/flows/${d.flowId}/runs/${r.name}/actions/${encodeURIComponent(a)}?api-version=2016-11-01`);
      if (x.properties?.repetitionCount) {
        const rep = await get(`/environments/${ENV}/flows/${d.flowId}/runs/${r.name}/actions/${encodeURIComponent(a)}/repetitions?api-version=2016-11-01`);
        for (const y of rep.value || []) if (y.properties.status === "Succeeded") { envios.push({ flujo: d.displayName, t: y.properties.startTime }); n++; }
      } else if (x.properties?.status === "Succeeded") { envios.push({ flujo: d.displayName, t: x.properties.startTime }); n++; }
    }
  }
  console.log(d.displayName.padEnd(26), "corridas 30d:", runs.filter(r => r.properties.startTime > desde).length, "correos:", n);
}
envios.sort((a, b) => a.t.localeCompare(b.t));
const porDia = {}; for (const e of envios) porDia[e.t.slice(0, 10)] = (porDia[e.t.slice(0, 10)] || 0) + 1;
console.log("total 30d:", envios.length, "| máx/día:", Math.max(0, ...Object.values(porDia)), JSON.stringify(Object.entries(porDia).sort((a, b) => b[1] - a[1]).slice(0, 5)));
let pico = 0, cuando = ""; for (let i = 0; i < envios.length; i++) { let j = i; while (j < envios.length && new Date(envios[j].t) - new Date(envios[i].t) < 300000) j++; if (j - i > pico) { pico = j - i; cuando = envios[i].t; } }
console.log("máx en 5 min:", pico, "desde", cuando);
const veces = {}; for (let i = 0; i < envios.length; i++) { let j = i; while (j < envios.length && new Date(envios[j].t) - new Date(envios[i].t) < 300000) j++; if (j - i > 5) veces[envios[i].t.slice(0, 10)] = 1; }
console.log("días con más de 5 en 5 min:", Object.keys(veces).join(", ") || "ninguno");
fs.writeFileSync("envios_30d.json", JSON.stringify(envios, null, 1));
