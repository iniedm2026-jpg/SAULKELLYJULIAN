import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/f1e191a5-e399-4ac8-8bef-df92140f7b69";
const tok = await getAccessToken();
const a = await (await fetch(`${B}/runs/${process.argv[2]}/actions/Convertir_DXF?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${tok}` } })).json();
const il = a.properties?.inputsLink?.uri;
const i = await (await fetch(il)).json();
const v = i.parameters?.["ScriptParameters/dxfBase64"];
console.log("tipo:", typeof v, "| largo:", typeof v === "string" ? v.length : JSON.stringify(v).length);
console.log("inicio:", (typeof v === "string" ? v : JSON.stringify(v)).slice(0, 200).replace(/\r?\n/g, "⏎"));
