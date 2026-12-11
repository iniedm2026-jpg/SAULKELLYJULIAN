// Reenvía (resubmit) una corrida con las mismas entradas del desencadenador y la definición actual del flujo.
// Uso: node reenviar_corrida.mjs <flowId> <runId>
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const [FLOW, RUN] = process.argv.slice(2);
const H = { Authorization: `Bearer ${await getAccessToken()}`, "Content-Type": "application/json" };
const run = await (await fetch(`${B}/environments/${ENV}/flows/${FLOW}/runs/${RUN}?api-version=2016-11-01`, { headers: H })).json();
const trig = run.properties?.trigger?.name;
console.log("corrida", RUN, run.properties?.status, "trigger", trig);
const r = await fetch(`${B}/environments/${ENV}/flows/${FLOW}/triggers/${encodeURIComponent(trig)}/histories/${RUN}/resubmit?api-version=2016-11-01`, { method: "POST", headers: H, body: "{}" });
console.log("resubmit", r.status, (await r.text()).slice(0, 300));
