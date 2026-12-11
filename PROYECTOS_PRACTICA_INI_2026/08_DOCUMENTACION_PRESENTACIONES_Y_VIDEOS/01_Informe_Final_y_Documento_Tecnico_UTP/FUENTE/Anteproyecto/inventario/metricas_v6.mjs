import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows";
const ids = ["b1f7ffd0-3d8a-4eb0-8d67-23464852df8c","500ed6e2-6048-4208-b2b1-bf495fb3dac6","e2c40a76-5c95-46c7-bc34-fd93dae6e513","84f7783c-db9d-4fc1-a422-8b83d0359a97","1d978bc5-9596-4885-a35c-8cdf11edfde8","483922a0-0cb6-4dd7-9902-13bd3ba2a68a","3167b5bf-8158-4b48-ac91-8546803166fc","50f27aea-e047-41c1-a2a3-28c7b7782a2f","7d946d7f-5af0-4925-ba69-dcda253586e8","db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1","ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b","8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957","9180b348-1c2e-460d-8f10-fa5892c0b0d1","499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f","1366e1a5-ae12-4a06-a328-f64f751212a9","006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd"];
const runs = [];
for (const id of ids) { let u = `${B}/${id}/runs?api-version=2016-11-01&$top=50`; for (let i = 0; i < 6 && u; i++) { const p = await (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json(); for (const r of p.value || []) runs.push({ id, e: r.properties.status, i: r.properties.startTime, f: r.properties.endTime, err: r.properties.error?.code }); u = p.nextLink; } }
const dur = r => r.f ? (new Date(r.f) - new Date(r.i)) / 60000 : null;
const proc = runs.filter(r => dur(r) !== null && dur(r) > 5);
const d = proc.map(dur).sort((a, b) => a - b);
console.log("Ejecuciones con procesamiento (>5 min):", proc.length, "| mediana h:", (d[Math.floor(d.length / 2)] / 60).toFixed(1), "| p25 h:", (d[Math.floor(d.length * .25)] / 60).toFixed(1), "| p75 h:", (d[Math.floor(d.length * .75)] / 60).toFixed(1), "| por estado:", JSON.stringify(proc.reduce((m, r) => (m[r.e] = (m[r.e] || 0) + 1, m), {})));
const cortas = runs.filter(r => dur(r) !== null && dur(r) <= 5);
console.log("Ejecuciones de verificación (<=5 min):", cortas.length, JSON.stringify(cortas.reduce((m, r) => (m[r.e] = (m[r.e] || 0) + 1, m), {})));
const antes = runs.filter(r => r.i < "2026-10-14T14:30"), despues = runs.filter(r => r.i >= "2026-10-14T14:30");
const tasa = a => { const t = a.filter(r => r.e !== "Running"); const f = t.filter(r => r.e === "Failed").length; return `${f}/${t.length} = ${(100 * f / t.length).toFixed(1)} %`; };
console.log("Fallas antes del 14-oct 14:30:", tasa(antes), "| después:", tasa(despues));
console.log("Fallas por semana:", JSON.stringify(Object.entries(runs.reduce((m, r) => { const w = r.i.slice(0, 10); const k = new Date(w); k.setDate(k.getDate() - ((k.getDay() + 6) % 7)); const s = k.toISOString().slice(0, 10); m[s] = m[s] || { t: 0, f: 0 }; if (r.e !== "Running") m[s].t++; if (r.e === "Failed") m[s].f++; return m; }, {})).sort()));
console.log("Códigos de error:", JSON.stringify(runs.filter(r => r.e === "Failed").reduce((m, r) => (m[r.err] = (m[r.err] || 0) + 1, m), {})));
