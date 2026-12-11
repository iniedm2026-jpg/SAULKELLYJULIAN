// Solo lectura: entrada del disparador y salida del script en ejecuciones de OPPSdxfASvg.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/f1e191a5-e399-4ac8-8bef-df92140f7b69";
const tok = await getAccessToken();
const get = async u => (await fetch(`${B}${u}${u.includes("?") ? "&" : "?"}api-version=2016-11-01`, { headers: { Authorization: `Bearer ${tok}` } })).json();
for (const id of process.argv.slice(2)) {
  const run = await get(`/runs/${id}`);
  const tl = run.properties.trigger?.outputsLink?.uri;
  const tr = tl ? await (await fetch(tl)).json() : null;
  const f = tr?.body?.file || {};
  const cb = typeof f.contentBytes === "string" ? f.contentBytes : JSON.stringify(f.contentBytes);
  console.log("==", id, "| nombre:", f.name, "| tipo contentBytes:", typeof f.contentBytes, "| largo:", cb?.length, "| inicio:", cb?.slice(0, 80));
  try { console.log("   decodificado:", Buffer.from(cb, "base64").toString("latin1").slice(0, 60).replace(/\r?\n/g, "⏎")); } catch {}
  const acc = await get(`/runs/${id}/actions/Convertir_DXF`);
  const ol = acc.properties?.outputsLink?.uri;
  if (ol) { const o = await (await fetch(ol)).json(); console.log("   script:", String(o.body?.result).slice(0, 200)); }
}
