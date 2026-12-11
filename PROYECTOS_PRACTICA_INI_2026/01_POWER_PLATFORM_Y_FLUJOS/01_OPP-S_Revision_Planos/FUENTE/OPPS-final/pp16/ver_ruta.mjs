// Solo lectura: muestra IDproy, RutaFolder y nombre de archivo de las últimas ejecuciones de OPPSpreCreateMultiples
// y la rutafolder que devolvió OPPScreateFolderProy (sin el contenido del archivo).
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const tok = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${tok}` } };
const base = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
async function runs(flow, n) {
  const r = await (await fetch(`${base}/${flow}/runs?api-version=2016-11-01&$top=${n}`, H)).json();
  return r.value || [];
}
for (const run of await runs("74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd", 3)) {
  const d = await (await fetch(`${base}/74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd/runs/${run.name}?api-version=2016-11-01&$expand=properties/trigger`, H)).json();
  const link = d.properties?.trigger?.outputsLink?.uri;
  if (!link) { console.log(run.name, "sin outputsLink"); continue; }
  const o = await (await fetch(link)).json();
  const b = o.body || {};
  console.log("preCreate", run.properties.startTime, "IDproy:", JSON.stringify(b.text), "RutaFolder:", JSON.stringify(b.text_1), "archivo:", JSON.stringify(b.file?.name));
}
for (const run of await runs("2d9882a8-baf7-4f4b-b873-23247cb1ed29", 2)) {
  const d = await (await fetch(`${base}/2d9882a8-baf7-4f4b-b873-23247cb1ed29/runs/${run.name}/actions/Respond_to_a_Power_App_or_flow?api-version=2016-11-01`, H)).json();
  const link = d.properties?.inputsLink?.uri;
  if (!link) { console.log(run.name, "sin inputsLink", d.properties?.status); continue; }
  const o = await (await fetch(link)).json();
  console.log("createFolder", run.properties.startTime, JSON.stringify(o.body));
}
