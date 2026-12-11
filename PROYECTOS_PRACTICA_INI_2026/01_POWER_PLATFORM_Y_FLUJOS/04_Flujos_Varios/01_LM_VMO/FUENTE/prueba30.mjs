import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "e42f9227-da75-e921-a616-9693cdb45315";
const FLOW = "792dfa4b-8daf-43a8-b68d-efd330b64b22";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${FLOW}`;
const V = "api-version=2016-11-01";
const LIMITE = 30;
const call = async (method, path) => {
  const token = await getAccessToken();
  const r = await fetch(`${B}${path}${path.includes("?") ? "&" : "?"}${V}`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" } });
  const t = await r.text();
  let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

const antes = new Set(((await call("GET", "/runs?$top=5")).body?.value || []).map(r => r.name));
const disparo = await call("POST", "/triggers/Recurrence/run");
log("Disparo:", disparo.status, disparo.status >= 300 ? JSON.stringify(disparo.body).slice(0, 400) : "");
if (disparo.status >= 300) process.exit(1);

let runId = null;
for (let i = 0; i < 30 && !runId; i++) {
  await sleep(2000);
  const runs = (await call("GET", "/runs?$top=5")).body?.value || [];
  runId = runs.find(r => !antes.has(r.name))?.name;
}
if (!runId) { log("No apareció la ejecución nueva"); process.exit(1); }
log("Ejecución:", runId);

const contar = async () => {
  let path = `/runs/${runId}/actions/Crear_proyecto_LM/repetitions`, ok = 0, fallos = [], total = 0;
  while (path) {
    const p = await call("GET", path);
    if (p.status === 404) return { ok: 0, fallos: [], total: 0 };
    for (const r of p.body?.value || []) {
      total++;
      if (r.properties.status === "Succeeded") ok++;
      else if (r.properties.status === "Failed") fallos.push(r.properties.repetitionIndexes?.[0]?.itemIndex);
    }
    path = p.body?.nextLink ? p.body.nextLink.replace(B, "").replace(/[?&]api-version=[^&]*/, "") : null;
  }
  return { ok, fallos, total };
};

let ultimo = -1;
for (let i = 0; i < 900; i++) {
  const run = (await call("GET", `/runs/${runId}`)).body?.properties;
  const c = await contar();
  if (c.ok !== ultimo) { log(`Estado ${run?.status} | creados ${c.ok} | fallidos ${c.fallos.length}`); ultimo = c.ok; }
  if (c.fallos.length && c.ok === 0 && c.fallos.length >= 3) { log("Fallan las creaciones; cancelo. Iteraciones:", c.fallos.join(",")); await call("POST", `/runs/${runId}/cancel`); break; }
  if (run?.status && run.status !== "Running") {
    log("La ejecución terminó sola:", run.status, JSON.stringify(run.error || "").slice(0, 400));
    break;
  }
  if (c.ok >= LIMITE) {
    const r = await call("POST", `/runs/${runId}/cancel`);
    log(`Llegó a ${c.ok} creados; cancelación:`, r.status);
    break;
  }
  await sleep(1500);
}
await sleep(4000);
const fin = (await call("GET", `/runs/${runId}`)).body?.properties;
const c = await contar();
log("FINAL estado:", fin?.status, "| creados:", c.ok, "| fallidos:", c.fallos.length, "| runId:", runId);
