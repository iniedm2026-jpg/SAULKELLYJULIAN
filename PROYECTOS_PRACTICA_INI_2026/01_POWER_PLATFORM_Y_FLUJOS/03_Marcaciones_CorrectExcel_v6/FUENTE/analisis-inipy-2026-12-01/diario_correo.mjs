// Solo lectura: baja Compose_EmailBody (el correo) de cada corrida diaria ya listada en diario/_resumen.json.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import fs from "node:fs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", FLUJO = "905b9f25-d9b9-4d9c-9dc2-ca4a2e06a94b";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const dir = "D:/ClaudeTemp/marcaciones/inipy-2026-12-01/diario";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
for (const r of JSON.parse(fs.readFileSync(`${dir}/_resumen.json`, "utf8"))) {
  for (const ac of ["Compose_EmailBody", "Send_an_email_notification_(V3)"]) {
    const a = await (await fetch(`${B}/environments/${ENV}/flows/${FLUJO}/runs/${r.run}/actions/${encodeURIComponent(ac)}?api-version=2016-11-01`, H)).json();
    const p = a.properties || {};
    const o = p.outputsLink?.uri;
    if (o) fs.writeFileSync(`${dir}/${r.run}.${ac.startsWith("Compose") ? "correo" : "envio"}.json`, await (await fetch(o)).text());
    console.log(r.fecha, ac, p.status || a.error?.code);
  }
}
