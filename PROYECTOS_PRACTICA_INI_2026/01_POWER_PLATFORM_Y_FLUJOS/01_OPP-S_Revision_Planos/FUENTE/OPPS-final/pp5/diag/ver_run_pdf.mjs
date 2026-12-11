// Solo lectura: entradas del disparador y salida de Create_file de una ejecución de OPPSpdf.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/d63c89fb-7e81-4ba7-94f7-aaae5c622e8a";
const token = await getAccessToken();
const get = async u => (await fetch(u.includes("api.flow") ? u + (u.includes("?") ? "&" : "?") + "api-version=2016-11-01" : u, { headers: u.includes("api.flow") ? { Authorization: `Bearer ${token}` } : {} })).json();
const run = await get(`${B}/runs/${process.argv[2]}`);
const t = (await get(run.properties.trigger.outputsLink.uri)).body;
console.log({ nombre: t.text, ruta: t.text_4, proy: t.text_5, attach: t.text_6, pdf: t.text_10 });
const acts = (await get(`${B}/runs/${process.argv[2]}/actions`)).value;
for (const a of acts.filter(a => /Create_file|Create_item/.test(a.name) && a.properties.status === "Succeeded")) {
  const o = (await get(a.properties.outputsLink.uri)).body;
  console.log(a.name, JSON.stringify({ ItemId: o.ItemId, Path: o.Path, Name: o.Name, ID: o.ID, Created: o.Created }));
}
