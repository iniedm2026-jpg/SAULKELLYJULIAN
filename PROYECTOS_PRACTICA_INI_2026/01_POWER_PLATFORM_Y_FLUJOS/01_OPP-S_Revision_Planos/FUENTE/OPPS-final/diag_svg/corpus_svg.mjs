// Solo lectura: junta los SVG que el editor mandó a OPPSpdf (historial de ejecuciones, ~28 días) en
// diag_svg/corpus/<fecha>_<n>.svg, con un índice (corpus/indice.json). Mismo acceso que el servidor MCP.
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const FLUJO = "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a"; // OPPSpdf
const DEST = "D:/ClaudeTemp/OPPS-final/diag_svg/corpus";
const token = await getAccessToken();
async function api(url) {
  const full = url.startsWith("http") ? url : `${API}${url}${url.includes("?") ? "&" : "?"}api-version=2016-11-01`;
  for (let intento = 0; ; intento++) {
    const r = await fetch(full, { headers: full.includes("api.flow.microsoft.com") ? { Authorization: `Bearer ${token}` } : {} });
    if (r.status === 429 && intento < 5) { await new Promise(res => setTimeout(res, 3000 * (intento + 1))); continue; }
    const t = await r.text();
    if (!r.ok) throw new Error(`${r.status} ${url.slice(0, 100)}: ${t.slice(0, 200)}`);
    try { return JSON.parse(t); } catch { return t; }
  }
}
fs.mkdirSync(DEST, { recursive: true });
const indicePath = path.join(DEST, "indice.json");
const indice = fs.existsSync(indicePath) ? JSON.parse(fs.readFileSync(indicePath, "utf8")) : {};
let url = `/environments/${ENV}/flows/${FLUJO}/runs?$top=50`, total = 0;
while (url) {
  const page = await api(url);
  for (const r of page.value) {
    total++;
    if (indice[r.name] || r.properties.status !== "Succeeded") continue;
    const link = r.properties.trigger?.outputsLink?.uri;
    if (!link) continue;
    let body;
    try { body = (await api(link)).body || {}; } catch (e) { console.log("sin salida", r.name, e.message.slice(0, 80)); continue; }
    const fecha = r.properties.startTime.replace(/[:.]/g, "-").slice(0, 19);
    const archivos = [];
    for (const [k, nombreK] of [["text_1", "text"], ["text_3", "text_2"]]) {
      const v = body[k];
      if (typeof v === "string" && v.startsWith("<svg")) {
        const f = `${fecha}_${k}.svg`;
        fs.writeFileSync(path.join(DEST, f), v);
        archivos.push({ archivo: f, nombre: body[nombreK], ruta: body.text_4 });
      }
    }
    indice[r.name] = { inicio: r.properties.startTime, archivos, pdfimg: body.text_10 };
  }
  url = page.nextLink || null;
}
fs.writeFileSync(indicePath, JSON.stringify(indice, null, 1));
const n = Object.values(indice).reduce((a, x) => a + x.archivos.length, 0);
console.log(`${total} ejecuciones vistas; ${Object.keys(indice).length} con SVG leído; ${n} archivos SVG en ${DEST}`);
