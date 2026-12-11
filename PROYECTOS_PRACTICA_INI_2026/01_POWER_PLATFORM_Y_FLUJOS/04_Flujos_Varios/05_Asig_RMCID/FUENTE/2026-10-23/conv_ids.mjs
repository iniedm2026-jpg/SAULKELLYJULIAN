import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/d2f87692-bc36-44c9-b2dd-d06fadceca59";
const token = await getAccessToken();
const get = async u => (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
// disparo de la ejecución del 14-oct (asignación SMARTSERV) y del correo omitido del 19-oct
const run = (await get(`${B}/runs/08584095991049839352709994064CU25?api-version=2016-11-01`)).properties;
const t = JSON.parse(await (await fetch(run.trigger.outputsLink.uri)).text()).body;
console.log("Claves del disparador:", Object.keys(t).join(", "));
console.log("14-oct:", t.subject, "| conversationId:", t.conversationId, "| largo:", t.conversationId?.length);
let u = `${B}/triggers/When_a_new_email_arrives_(V3)/histories?api-version=2016-11-01&$filter=startTime ge 2026-10-19T21:00:00Z and startTime le 2026-10-19T21:05:00Z`;
const h = await get(u);
for (const x of h.value || []) if (x.properties.status === "Succeeded" && x.properties.outputsLink) { const o = JSON.parse(await (await fetch(x.properties.outputsLink.uri)).text()); for (const m of o.body?.value || []) console.log("19-oct:", m.subject, "| conversationId:", m.conversationId, "| id:", m.id?.slice(0, 20) + "…"); break; }
