// Solo lectura: definición, conexiones y corridas (con errores) de los flujos ENT*. Uso: node revisar_flujos.mjs <carpeta>
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const DEST = process.argv[2]; fs.mkdirSync(DEST, { recursive: true });
const tok = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${tok}` } };
const get = async u => (await fetch(u.startsWith("http") ? u : B + u, H)).json();
let url = `/environments/${ENV}/flows?api-version=2016-11-01&$top=50`; const fl = [];
while (url) { const j = await get(url); fl.push(...(j.value || [])); url = j.nextLink || null; }
const ent = fl.filter(f => /^ENT/.test(f.properties.displayName));
const res = {};
for (const f of ent) {
  const n = f.properties.displayName;
  const d = await get(`/environments/${ENV}/flows/${f.name}?api-version=2016-11-01&$expand=properties.connectionreferences.apidefinition`);
  fs.writeFileSync(`${DEST}/${n}.json`, JSON.stringify(d, null, 2));
  const runs = []; let ru = `/environments/${ENV}/flows/${f.name}/runs?api-version=2016-11-01&$top=50`;
  while (ru && runs.length < 200) { const j = await get(ru); runs.push(...(j.value || [])); ru = j.nextLink || null; }
  const fallos = [];
  for (const r of runs.filter(r => r.properties.status === "Failed").slice(0, 5)) {
    const a = await get(`/environments/${ENV}/flows/${f.name}/runs/${r.name}/actions?api-version=2016-11-01`);
    fallos.push({ run: r.name, inicio: r.properties.startTime, acciones: (a.value || []).filter(x => x.properties.status === "Failed").map(x => ({ accion: x.name, codigo: x.properties.code, error: x.properties.error?.message?.slice(0, 300) })) });
  }
  const conex = Object.entries(d.properties.connectionReferences || {}).map(([k, c]) => ({ ref: k, api: c.apiName || c.id?.split("/").pop(), conexion: c.connectionName, estado: (c.statuses || []).map(s => s.status).join(","), cuenta: c.displayName || "" }));
  res[n] = { id: f.name, estado: f.properties.state, modificado: f.properties.lastModifiedTime, corridas: runs.length, porEstado: runs.reduce((m, r) => (m[r.properties.status] = (m[r.properties.status] || 0) + 1, m), {}), ultima: runs[0]?.properties.startTime, conex, fallos };
}
fs.writeFileSync(`${DEST}/_resumen.json`, JSON.stringify(res, null, 2));
for (const [n, r] of Object.entries(res)) console.log(n.padEnd(24), r.estado, "| corridas", r.corridas, JSON.stringify(r.porEstado), "| última", r.ultima?.slice(0, 16), "| conex", r.conex.map(c => `${c.api}:${c.estado}`).join(" "));
