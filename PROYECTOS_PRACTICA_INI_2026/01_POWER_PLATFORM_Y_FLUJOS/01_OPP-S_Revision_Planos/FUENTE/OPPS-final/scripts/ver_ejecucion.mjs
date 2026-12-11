// Solo lectura: muestra entradas/salidas de acciones de la última ejecución de un flujo.
// Uso: node ver_ejecucion.mjs <flowId> <accion1,accion2,...> [indiceEjecucion]
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [flowId, accionesTxt, indice = "0"] = process.argv.slice(2);
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${flowId}`;
const token = await getAccessToken();
const get = async url => {
  const r = await fetch(url + (url.includes("?") ? "&" : "?") + "api-version=2016-11-01", { headers: { Authorization: `Bearer ${token}` } });
  return r.json();
};
const runs = (await get(`${B}/runs?$top=5`)).value || [];
const run = runs[Number(indice)];
console.log("Ejecución:", run.name, run.properties.status, run.properties.startTime);
const enlace = async l => (l?.uri ? (await fetch(l.uri)).json() : null);
for (const nombre of accionesTxt.split(",")) {
  if (nombre === "trigger") {
    const t = (await get(`${B}/runs/${run.name}/triggers/manual`)).properties;
    console.log("== trigger (salidas) ==\n", JSON.stringify((await enlace(t?.outputsLink))?.body, null, 1));
    continue;
  }
  const a = (await get(`${B}/runs/${run.name}/actions/${encodeURIComponent(nombre)}`)).properties;
  console.log(`== ${nombre}: ${a?.status} ==`);
  console.log("entradas:", JSON.stringify((await enlace(a?.inputsLink))?.parameters ?? null, null, 1)?.slice(0, 1500));
  console.log("salidas:", JSON.stringify((await enlace(a?.outputsLink))?.body ?? null, null, 1)?.slice(0, 2500));
}
