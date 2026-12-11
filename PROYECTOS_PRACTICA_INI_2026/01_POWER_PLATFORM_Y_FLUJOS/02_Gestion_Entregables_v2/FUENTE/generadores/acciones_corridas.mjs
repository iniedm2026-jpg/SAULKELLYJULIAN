// Solo lectura: estado de cada acción en las corridas de hoy de los flujos ENT*.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const res = JSON.parse(fs.readFileSync(process.argv[2] + "/_resumen.json", "utf8"));
const tok = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${tok}` } };
const get = async u => (await fetch(B + u, H)).json();
for (const [n, r] of Object.entries(res)) {
  if (!r.corridas) continue;
  const runs = (await get(`/environments/${ENV}/flows/${r.id}/runs?api-version=2016-11-01&$top=20`)).value || [];
  for (const run of runs.filter(x => x.properties.startTime >= (process.env.DESDE || "2026-11-23"))) {
    const a = (await get(`/environments/${ENV}/flows/${r.id}/runs/${run.name}/actions?api-version=2016-11-01`)).value || [];
    const malos = a.filter(x => !["Succeeded", "Skipped"].includes(x.properties.status)).map(x => `${x.name}=${x.properties.status}${x.properties.error ? " (" + x.properties.error.message.slice(0, 160) + ")" : ""}`);
    const correo = a.filter(x => /Enviar|Aviso_nueva/.test(x.name)).map(x => `${x.name}=${x.properties.status}`);
    const sk = a.filter(x => x.properties.status === "Skipped").map(x => x.name);
    console.log(`${n} ${run.properties.startTime.slice(11, 16)} ${run.properties.status} | correo: ${correo.join(",") || "-"} | no OK: ${malos.join("; ") || "ninguna"} | omitidas: ${sk.join(",") || "-"} | trigger: ${run.properties.trigger?.name}`);
  }
}
