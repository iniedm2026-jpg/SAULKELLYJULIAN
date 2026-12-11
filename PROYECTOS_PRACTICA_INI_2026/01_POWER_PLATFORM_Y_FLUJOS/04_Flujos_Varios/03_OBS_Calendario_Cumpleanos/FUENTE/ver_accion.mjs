// Solo lectura: muestra acciones de un flujo cuyo nombre contenga un texto.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [ID, TXT] = process.argv.slice(2);
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const token = await getAccessToken();
const d = await (await fetch(`https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${ID}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
const walk = (o) => { if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) { if (k.includes(TXT) && v?.type) console.log(k, JSON.stringify(v.inputs ?? v.expression ?? v, null, 1).slice(0, 1200)); walk(v); } };
walk(d.properties.definition);
