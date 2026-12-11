import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/2ecf4dbd-8323-467c-8de4-e17fad203afd";
const token = await getAccessToken();
const p = (await (await fetch(`${B}/runs/${process.argv[2]}/actions/Actualizar_TICKETS_xlsx?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json()).properties;
const o = JSON.parse(await (await fetch(p.outputsLink.uri)).text());
console.log(JSON.stringify(o.body));
