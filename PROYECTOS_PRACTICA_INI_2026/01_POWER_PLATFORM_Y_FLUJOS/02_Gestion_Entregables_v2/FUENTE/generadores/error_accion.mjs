// Solo lectura: error y salida de una acción en la última corrida fallida de un flujo.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const [flujo, accion] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const runs = (await (await fetch(`${B}/environments/${ENV}/flows/${flujo}/runs?api-version=2016-11-01&$top=10`, H)).json()).value;
const r = runs.find(x => x.properties.status === "Failed");
console.log("corrida:", r.name, r.properties.startTime, r.properties.endTime);
const a = await (await fetch(`${B}/environments/${ENV}/flows/${flujo}/runs/${r.name}/actions/${accion}?api-version=2016-11-01`, H)).json();
const p = a.properties;
console.log("estado:", p.status, p.code, "inicio", p.startTime, "fin", p.endTime, "reintentos:", (p.retryHistory || []).length, JSON.stringify((p.retryHistory || []).map(x => x.code)));
console.log("error:", JSON.stringify(p.error));
for (const k of ["inputsLink", "outputsLink"]) if (p[k]?.uri) { const t = await (await fetch(p[k].uri)).text(); console.log(k, t.slice(0, 1500)); }
