// Solo lectura: todas las acciones de una ejecución (estado y salida resumida).
// Uso: node ver_acciones.mjs <flowId> <runId> [filtroRegex] [largo]
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [id, run, filtro, largo] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}/runs/${run}`;
let url = `${B}/actions?api-version=2016-11-01`; const acts = [];
while (url) { const j = await (await fetch(url, H)).json(); acts.push(...(j.value || [])); url = j.nextLink || null; }
acts.sort((a, b) => (a.properties.startTime || "").localeCompare(b.properties.startTime || ""));
const re = filtro ? new RegExp(filtro) : null;
const L = Number(largo || 300);
const corta = (k, v) => typeof v === "string" && v.length > 150 ? v.slice(0, 70) + "…(" + v.length + ")" : v;
for (const a of acts) {
  const p = a.properties;
  let out = "";
  if (!re || re.test(a.name)) {
    if (p.outputsLink) { try { const o = await (await fetch(p.outputsLink.uri)).json(); out = JSON.stringify(o.body ?? o, corta).slice(0, L); } catch { } }
    if (p.inputsLink && /Compose|Query|Select|HttpRequest|Http|Seleccionar/i.test(a.name + (p.type || ""))) { try { const o = await (await fetch(p.inputsLink.uri)).json(); out = "IN " + JSON.stringify(o, corta).slice(0, L) + " | OUT " + out; } catch { } }
  }
  console.log((p.startTime || "").slice(11, 19), p.status.padEnd(9), a.name, p.repetitionCount ? `(rep ${p.repetitionCount})` : "", out);
}
