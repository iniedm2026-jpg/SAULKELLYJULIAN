// Solo lectura: propiedades crudas de una acción de una ejecución (incluye el error detallado).
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [flowId, runId, accion] = process.argv.slice(2);
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/${flowId}`;
const token = await getAccessToken();
const r = await (await fetch(`${B}/runs/${runId}/actions/${encodeURIComponent(accion)}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
console.log(JSON.stringify(r.properties, null, 1).slice(0, 3000));
for (const k of ["inputsLink", "outputsLink"]) if (r.properties?.[k]?.uri) { const t = await (await fetch(r.properties[k].uri)).text(); console.log(`== ${k} ==\n` + t.slice(0, 4000)); }
