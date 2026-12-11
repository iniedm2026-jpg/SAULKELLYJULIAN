// Solo lectura: repeticiones de una acción dentro de un bucle.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [id, run, acc] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}/runs/${run}/actions/${acc}/repetitions?api-version=2016-11-01`;
const j = await (await fetch(B, H)).json();
for (const r of j.value || []) { const p = r.properties; let out = ""; if (p.outputsLink) { try { const o = await (await fetch(p.outputsLink.uri)).json(); out = JSON.stringify(o.body ?? o).slice(0, 260); } catch { } } console.log(r.name, p.status, out); }
if (!j.value) console.log(JSON.stringify(j).slice(0, 400));
