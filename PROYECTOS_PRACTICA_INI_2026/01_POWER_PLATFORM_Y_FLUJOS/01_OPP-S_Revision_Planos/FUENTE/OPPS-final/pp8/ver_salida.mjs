// Solo lectura: salida completa (JSON) de una acción de una ejecución.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const [id, run, acc, dest] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const j = await (await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}/runs/${run}/actions/${acc}?api-version=2016-11-01`, H)).json();
const p = j.properties || {};
const o = p.outputsLink ? await (await fetch(p.outputsLink.uri)).json() : null;
fs.writeFileSync(dest, JSON.stringify(o, null, 1)); console.log(p.status, "->", dest);
