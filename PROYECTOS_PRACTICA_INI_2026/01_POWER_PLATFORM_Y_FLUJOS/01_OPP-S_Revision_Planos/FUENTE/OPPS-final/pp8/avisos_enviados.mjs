// Solo lectura: todos los avisos enviados por OPPSdiasFaltantesDiario (proyecto, estado, tipo, destinatarios).
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", ID = "df55d5f9-6802-471c-b7b1-1bf383b78b62";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${ID}`;
const runs = (await (await fetch(`${B}/runs?$top=100&api-version=2016-11-01`, H)).json()).value || [];
console.log("ejecuciones:", runs.length, runs.map(r => r.properties.startTime.slice(5, 10) + " " + r.properties.status[0]).join(" | "));
for (const r of runs) {
  const reps = await (await fetch(`${B}/runs/${r.name}/actions/Enviar_aviso/repetitions?api-version=2016-11-01`, H)).json();
  for (const x of reps.value || []) {
    const p = x.properties; if (p.status === "Skipped" || !p.inputsLink) continue;
    const i = (await (await fetch(p.inputsLink.uri)).json()).parameters;
    console.log(r.properties.startTime.slice(0, 10), p.status, "|", i["emailMessage/Subject"], "| To:", i["emailMessage/To"], "| Cc:", i["emailMessage/Cc"] || "—");
  }
}
