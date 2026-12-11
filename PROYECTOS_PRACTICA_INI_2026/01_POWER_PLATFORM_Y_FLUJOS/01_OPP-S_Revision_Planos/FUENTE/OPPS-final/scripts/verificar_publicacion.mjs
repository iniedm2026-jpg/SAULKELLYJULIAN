// Solo lectura: compara la definición publicada de cada flujo con la del JSON entregado y revisa puntos clave.
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const DIR = "D:/FLUJOS OPPS/OPP-S entrega final/02_Flujos";
const NUEVO = "df55d5f9-6802-471c-b7b1-1bf383b78b62";
const token = await getAccessToken();
const get = async id => (await fetch(`${B}/${id}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();

// Normaliza: quita metadatos que agrega el servicio y ordena claves.
const norm = v => Array.isArray(v) ? v.map(norm) : v && typeof v === "object"
  ? Object.fromEntries(Object.keys(v).filter(k => k !== "metadata" && k !== "contentVersion").sort().map(k => [k, norm(v[k])])) : v;
const diff = (a, b, ruta = "") => {
  if (JSON.stringify(a) === JSON.stringify(b)) return [];
  if (a && b && typeof a === "object" && typeof b === "object" && !Array.isArray(a))
    return [...new Set([...Object.keys(a), ...Object.keys(b)])].flatMap(k => diff(a[k], b[k], `${ruta}/${k}`));
  return [ruta];
};

const comprobaciones = {
  OPPScreateSupEncargados: s => (s.match(/Seccion eq 'OPPS' or Seccion eq 'INI'/g) || []).length === 2,
  OPPSguardadofinal: s => (s.match(/"Comentario":\{"type":\["string","null"\]\}/g) || []).length === 2,
  OPPSconsolidadoPDF: s => !s.includes("[OPPS]") && (s.match(/\[ESI\]/g) || []).length === 2 && s.includes("sourcetime=1793037381608"),
  OPPScreateEncargado: s => !s.includes("[OPPS]") && s.includes("[ESI]") && !s.includes("8d040485") && s.includes("sourcetime=1793037381608"),
  "OPPSfinalizarRevisión": s => !s.includes("[OPPS]") && (s.match(/\[ESI\]/g) || []).length === 2 && !s.includes("8d040485") && !s.includes("nueva aprobación") && !s.includes("&lt;tr&gt;"),
  OPPScreateFolderProy: s => !s.includes("[OPPS]") && s.includes("[ESI]") && !s.includes("Get_files_(properties_only)") && s.includes("convertFromUtc(utcNow(), 'SA Pacific Standard Time')"),
  OPPSdiasFaltantesDiario: s => s.includes('"startTime":"2026-10-28T06:00:00"') && s.includes("SA Pacific Standard Time") && !s.includes("item/Estado"),
};

for (const archivo of fs.readdirSync(DIR).filter(f => f.endsWith(".json") && !f.startsWith("_"))) {
  const local = JSON.parse(fs.readFileSync(path.join(DIR, archivo), "utf8"));
  const id = local.flowId || NUEVO;
  const vivo = (await get(id)).properties;
  const difs = diff(norm(local.definition), norm(vivo.definition));
  const s = JSON.stringify(vivo.definition);
  const ok = comprobaciones[vivo.displayName]?.(s);
  console.log(`${vivo.displayName} | estado ${vivo.state} | modificado ${vivo.lastModifiedTime} | definición igual a la entregada: ${difs.length === 0 ? "sí" : "NO " + difs.slice(0, 5).join(", ")} | puntos clave: ${ok ? "OK" : "REVISAR"}`);
}
