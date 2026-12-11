// Solo lectura: guarda las entradas/salidas de ejecuciones recientes de OPPSpdf y OPPSgetImg (Flow API, mismo
// acceso que el servidor MCP power-automate) para revisar qué SVG se guardó y qué recibió el editor.
// Uso: node leer_ejecuciones.mjs <desde ISO>
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const ENV = "Default-9abd7fc3-6832-e290-b7fb-b9274ab38415";
const DEST = "D:/ClaudeTemp/OPPS-final/diag_svg/runs";
const desde = new Date(process.argv[2] || "2026-10-28T15:45:00Z");
const token = await getAccessToken();
const api = async url => {
  const full = url.startsWith("http") ? url : `${API}${url}${url.includes("?") ? "&" : "?"}api-version=2016-11-01`;
  const r = await fetch(full, { headers: url.startsWith("http") && !url.includes("api.flow") ? {} : { Authorization: `Bearer ${token}` } });
  const t = await r.text();
  if (!r.ok) throw new Error(`${r.status} ${url.slice(0, 120)}: ${t.slice(0, 300)}`);
  try { return JSON.parse(t); } catch { return t; }
};
let envs = (await api("/environments")).value;
const env = envs.find(e => e.name.includes("9abd7fc3"))?.name || ENV;
const flujos = [{ name: "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a", properties: { displayName: "OPPSpdf" } }, { name: "976dab32-2e2c-48b1-85d8-441f41b5159f", properties: { displayName: "OPPSgetImg" } }];
fs.mkdirSync(DEST, { recursive: true });
for (const nombre of ["OPPSpdf", "OPPSgetImg"]) {
  const f = flujos.find(x => x.properties.displayName === nombre);
  if (!f) { console.log("no está", nombre); continue; }
  const runs = (await api(`/environments/${env}/flows/${f.name}/runs?$top=15`)).value
    .filter(r => new Date(r.properties.startTime) >= desde);
  for (const r of runs) {
    const base = path.join(DEST, `${nombre}_${r.properties.startTime.replace(/[:.]/g, "-")}`);
    const trig = r.properties.trigger;
    const out = {};
    if (trig?.outputsLink?.uri) out.trigger = await api(trig.outputsLink.uri);
    const acts = (await api(`/environments/${env}/flows/${f.name}/runs/${r.name}/actions`)).value;
    for (const a of acts) {
      const p = a.properties;
      out[a.name] = { status: p.status };
      if (p.inputsLink?.uri) out[a.name].inputs = await api(p.inputsLink.uri);
      if (p.outputsLink?.uri) out[a.name].outputs = await api(p.outputsLink.uri);
    }
    fs.writeFileSync(base + ".json", JSON.stringify(out, null, 1));
    console.log(nombre, r.properties.startTime, r.properties.status, base + ".json");
  }
}
