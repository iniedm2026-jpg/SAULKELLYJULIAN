// Dispara LM_VMO, informa el avance y espera a que termine (no cancela).
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/e42f9227-da75-e921-a616-9693cdb45315/flows/792dfa4b-8daf-43a8-b68d-efd330b64b22";
const V = "api-version=2016-11-01";
const call = async (method, path) => {
  const token = await getAccessToken();
  const u = path.startsWith("http") ? path : `${B}${path}${path.includes("?") ? "&" : "?"}${V}`;
  const r = await fetch(u, { method, headers: { Authorization: `Bearer ${token}` } });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const reps = async action => {
  let path = `/runs/${runId}/actions/${action}/repetitions`, out = [];
  while (path) { const p = await call("GET", path); out.push(...(p.body?.value || [])); path = p.body?.nextLink || null; }
  return out;
};
const antes = new Set(((await call("GET", "/runs?$top=5")).body?.value || []).map(r => r.name));
const t = await call("POST", "/triggers/Recurrence/run");
log("Disparo:", t.status);
let runId;
for (let i = 0; i < 30 && !runId; i++) { await sleep(2000); runId = ((await call("GET", "/runs?$top=5")).body?.value || []).find(r => !antes.has(r.name))?.name; }
if (!runId) { log("No apareció la ejecución"); process.exit(1); }
log("Ejecución:", runId);
let estado = "Running";
for (let i = 0; i < 400 && estado === "Running"; i++) {
  await sleep(3000);
  estado = (await call("GET", `/runs/${runId}`)).body?.properties?.status;
  const r = await reps("Crear_proyecto_LM");
  const ok = r.filter(x => x.properties.status === "Succeeded").length, ko = r.filter(x => x.properties.status === "Failed").length;
  if (ok > 0 || ko > 0) { log(`ALERTA: creados ${ok} | fallidos ${ko}; cancelo`); await call("POST", `/runs/${runId}/cancel`); break; }
  if (i % 10 === 0) log(`Estado ${estado} | creados ${ok}`);
}
const run = (await call("GET", `/runs/${runId}`)).body?.properties;
log("FINAL:", run?.status, JSON.stringify(run?.error || ""));
const res = (await call("GET", `/runs/${runId}/actions/Resumen`)).body?.properties;
if (res?.outputsLink) { const o = JSON.parse(await (await fetch(res.outputsLink.uri)).text()); log("Resumen:", JSON.stringify(o.body ?? o)); }
const fallos = (await reps("Crear_proyecto_LM")).filter(x => x.properties.status === "Failed");
for (const f of fallos.slice(0, 5)) {
  const o = f.properties.outputsLink ? (await (await fetch(f.properties.outputsLink.uri)).text()).slice(0, 400) : JSON.stringify(f.properties.error);
  log("Fallo iteración", f.properties.repetitionIndexes[0].itemIndex, o);
}
