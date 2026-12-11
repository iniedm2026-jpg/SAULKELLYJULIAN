// Solo lectura (GET): horas de inicio/fin de acciones de una ejecución.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [flowId, runId, accionesTxt] = process.argv.slice(2);
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/${flowId}`;
const token = await getAccessToken();
const get = async u => (await fetch(`${u}${u.includes("?") ? "&" : "?"}api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
const run = (await get(`${B}/runs/${runId}`)).properties;
console.log("RUN", runId, run?.status, run?.startTime, run?.endTime);
const trig = run?.trigger;
if (trig) console.log("TRIGGER", trig.name, trig.startTime, trig.endTime, trig.status);
for (const n of accionesTxt.split(",")) {
  const a = (await get(`${B}/runs/${runId}/actions/${encodeURIComponent(n)}`)).properties;
  console.log(n.padEnd(34), a?.status, a?.startTime, a?.endTime, a?.code ?? "");
}
