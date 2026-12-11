import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const DIR = process.argv[2];
const FLOWS = {
  "INI-CA":"b1f7ffd0-3d8a-4eb0-8d67-23464852df8c","INI-PY":"500ed6e2-6048-4208-b2b1-bf495fb3dac6",
  "INIC-AR":"e2c40a76-5c95-46c7-bc34-fd93dae6e513","INIC-IC":"84f7783c-db9d-4fc1-a422-8b83d0359a97",
  "INIC-IE":"1d978bc5-9596-4885-a35c-8cdf11edfde8","INIC-IH":"483922a0-0cb6-4dd7-9902-13bd3ba2a68a",
  "INIE-EE":"50f27aea-e047-41c1-a2a3-28c7b7782a2f","INIE-SM":"7d946d7f-5af0-4925-ba69-dcda253586e8",
  "INIE-SUPERVISORES":"006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd","INIG-GE":"db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1",
  "INIG-IG":"ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b","INIG-LS":"8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957",
  "INIO-CE":"9180b348-1c2e-460d-8f10-fa5892c0b0d1","INIO-ES":"499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f",
  "INIT-HI":"1366e1a5-ae12-4a06-a328-f64f751212a9" };
const POL = { type: "exponential", count: 6, interval: "PT30S", minimumInterval: "PT30S", maximumInterval: "PT5M" };
const token = await getAccessToken();
for (const [sec, id] of Object.entries(FLOWS)) {
  const r = await fetch(`${API}/environments/${ENV}/flows/${id}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } });
  if (!r.ok) { console.log(sec, "ERROR descarga", r.status); continue; }
  const p = (await r.json()).properties;
  const snap = { flowId: id, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences };
  fs.writeFileSync(path.join(DIR, `${sec}__original.json`), JSON.stringify(snap, null, 2));
  const mod = JSON.parse(JSON.stringify(snap));
  const log = { sec, name: p.displayName, state: p.state, acciones: [], polAgregada: 0, polExistente: [], dependientes: [], problemas: [] };
  (function walk(o) {
    if (!o || typeof o !== "object") return;
    if (o.actions && typeof o.actions === "object" && !Array.isArray(o.actions)) {
      const acts = o.actions;
      for (const x of Object.keys(acts).filter(k => k.startsWith("Update_a_row"))) {
        const a = acts[x];
        if (a.type !== "OpenApiConnection" || a.inputs?.host?.operationId !== "PatchItem" || !String(a.inputs?.host?.apiId).includes("excelonlinebusiness")) { log.problemas.push(`${x} no es Excel PatchItem (${a.type}/${a.inputs?.host?.operationId}/${a.inputs?.host?.apiId})`); continue; }
        const delay = `Delay_15min_${x}`, retry = `${x}_Reintento`;
        if (acts[delay] || acts[retry]) { log.problemas.push(`${x}: ya tiene reintento`); continue; }
        if (a.inputs.retryPolicy) log.polExistente.push(`${x}=${JSON.stringify(a.inputs.retryPolicy)}`); else { a.inputs.retryPolicy = { ...POL }; log.polAgregada++; }
        for (const [n, d] of Object.entries(acts)) {
          if (d.runAfter && x in d.runAfter) {
            const st = d.runAfter[x];
            if (!st.includes("Succeeded")) { log.problemas.push(`${n} depende de ${x} con ${st}`); continue; }
            d.runAfter[x] = [...new Set([...st, "Failed", "TimedOut"])];
            d.runAfter[retry] = ["Succeeded", "Skipped"];
            log.dependientes.push(`${n}<-${x}`);
          }
        }
        acts[delay] = { runAfter: { [x]: ["Failed", "TimedOut"] }, metadata: { operationMetadataId: crypto.randomUUID() }, type: "Wait", inputs: { interval: { count: 15, unit: "Minute" } } };
        const c = JSON.parse(JSON.stringify(a));
        c.runAfter = { [delay]: ["Succeeded"] };
        if (c.metadata?.operationMetadataId) c.metadata.operationMetadataId = crypto.randomUUID();
        acts[retry] = c;
        log.acciones.push(x);
      }
    }
    for (const v of Object.values(o)) walk(v);
  })(mod.definition);
  // Verificación: solo se agregan acciones nuevas, retryPolicy y estados de runAfter en dependientes
  const extra = [];
  (function cmp(x, y, pth) {
    if (x && typeof x === "object") {
      for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) {
        if (!(k in y)) { extra.push("- " + pth + "/" + k); continue; }
        if (!(k in x)) {
          const ok = (k === "retryPolicy" && /Update_a_row[^/]*\/inputs$/.test(pth)) || /^(Delay_15min_Update_a_row.*|Update_a_row.*_Reintento)$/.test(k) && pth.endsWith("/actions") || (/_Reintento$/.test(k) && pth.endsWith("/runAfter")) || /\/runAfter\/Update_a_row[^/]*$/.test(pth);
          if (!ok) extra.push("+ " + pth + "/" + k); continue; }
        cmp(x[k], y[k], pth + "/" + k);
      }
    } else if (x !== y) extra.push("~ " + pth);
  })(snap.definition, mod.definition, "");
  if (extra.length) log.problemas.push("Diferencias inesperadas: " + extra.slice(0, 5).join(" | "));
  fs.writeFileSync(path.join(DIR, `${sec}__modificado.json`), JSON.stringify(mod, null, 2));
  console.log(JSON.stringify({ ...log, acciones: log.acciones.length }));
}
