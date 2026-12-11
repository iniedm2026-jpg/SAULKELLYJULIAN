// Dispara TICKETS_SAA_Actualizar_Excel, espera a que termine y muestra el resultado de cada acción.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/2ecf4dbd-8323-467c-8de4-e17fad203afd";
const V = "api-version=2016-11-01";
const call = async (method, path) => {
  const token = await getAccessToken();
  const r = await fetch(`${B}${path}${path.includes("?") ? "&" : "?"}${V}`, { method, headers: { Authorization: `Bearer ${token}` } });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const antes = new Set(((await call("GET", "/runs?$top=5")).body?.value || []).map(r => r.name));
log("Disparo:", (await call("POST", "/triggers/Recurrence/run")).status);
let runId;
for (let i = 0; i < 30 && !runId; i++) { await sleep(2000); runId = ((await call("GET", "/runs?$top=5")).body?.value || []).find(r => !antes.has(r.name))?.name; }
log("Ejecución:", runId);
let run;
for (let i = 0; i < 200; i++) { await sleep(10000); run = (await call("GET", `/runs/${runId}`)).body?.properties; if (run?.status !== "Running") break; }
log("FINAL:", run?.status, JSON.stringify(run?.error || ""));
for (const a of (await call("GET", `/runs/${runId}/actions`)).body?.value || []) {
  const p = a.properties;
  let detalle = "";
  if (a.name === "Filas_modelo" && p.outputsLink) { const o = JSON.parse(await (await fetch(p.outputsLink.uri)).text()); detalle = `filas: ${(o.body ?? o).length}`; }
  if (a.name === "Actualizar_TICKETS_xlsx" && p.outputsLink) detalle = (await (await fetch(p.outputsLink.uri)).text()).slice(0, 600);
  if (a.name === "Consultar_modelo" && p.status !== "Succeeded" && p.outputsLink) detalle = (await (await fetch(p.outputsLink.uri)).text()).slice(0, 600);
  if (a.name === "Filas_para_Excel" && p.outputsLink) { const o = JSON.parse(await (await fetch(p.outputsLink.uri)).text()); const b = o.body ?? o; detalle = `filas: ${b.length} | tamaño JSON: ${(JSON.stringify(b).length / 1048576).toFixed(2)} MB | 1.ª: ${JSON.stringify(b[0]).slice(0, 250)}`; }
  log(a.name, p.status, p.code || "", detalle);
}
