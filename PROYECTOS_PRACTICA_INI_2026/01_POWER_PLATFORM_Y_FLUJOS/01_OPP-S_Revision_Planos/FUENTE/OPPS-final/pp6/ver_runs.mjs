// Solo lectura: entradas del disparador y salidas clave de las últimas ejecuciones de un flujo.
// Uso: node ver_runs.mjs <flowId> <n> [accion1,accion2]
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [id, n, accs] = process.argv.slice(2);
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}`;
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const runs = (await (await fetch(`${B}/runs?$top=${n}&api-version=2016-11-01`, H)).json()).value;
for (const r of runs) {
  console.log("##", r.name, r.properties.status, r.properties.startTime);
  const t = r.properties.trigger;
  if (t?.outputsLink) { const o = await (await fetch(t.outputsLink.uri)).json(); const b = o.body || {}; console.log("  trigger:", JSON.stringify(b, (k, v) => typeof v === "string" && v.length > 200 ? v.slice(0, 80) + "…" : v).slice(0, 600)); }
  for (const a of (accs || "").split(",").filter(Boolean)) {
    const j = await (await fetch(`${B}/runs/${r.name}/actions/${a}?api-version=2016-11-01`, H)).json();
    const p = j.properties || {};
    let out = "";
    if (p.outputsLink) { const o = await (await fetch(p.outputsLink.uri)).json(); out = JSON.stringify(o.body ?? o, (k, v) => typeof v === "string" && v.length > 200 ? v.slice(0, 80) + "…" : v).slice(0, 700); }
    console.log("  ", a, p.status, out);
  }
}
