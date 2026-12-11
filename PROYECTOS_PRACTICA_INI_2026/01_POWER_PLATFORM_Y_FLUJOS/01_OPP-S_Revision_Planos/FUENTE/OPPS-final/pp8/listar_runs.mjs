// Solo lectura: ejecuciones desde una hora dada de varios flujos, con las entradas del disparador.
// Uso: node listar_runs.mjs <desdeISO> <flowId>[,<flowId>...]
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [desde, ids] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const filas = [];
for (const id of ids.split(",")) {
  const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}`;
  const f = await (await fetch(`${B}?api-version=2016-11-01`, H)).json();
  const runs = (await (await fetch(`${B}/runs?$top=60&api-version=2016-11-01`, H)).json()).value || [];
  for (const r of runs.filter(r => r.properties.startTime >= desde)) {
    let trig = "";
    const t = r.properties.trigger;
    if (t?.outputsLink) { try { const o = await (await fetch(t.outputsLink.uri)).json(); trig = JSON.stringify(o.body ?? {}, (k, v) => typeof v === "string" && v.length > 120 ? v.slice(0, 60) + "…" : v).slice(0, 400); } catch { } }
    filas.push({ t: r.properties.startTime, fin: r.properties.endTime, flujo: f.properties.displayName, run: r.name, st: r.properties.status, trig });
  }
}
filas.sort((a, b) => a.t.localeCompare(b.t));
for (const x of filas) console.log(x.t.slice(11, 19), (x.fin || "").slice(11, 19), x.st.padEnd(9), x.flujo.padEnd(22), x.run, "\n    ", x.trig);
