import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/d2f87692-bc36-44c9-b2dd-d06fadceca59";
const token = await getAccessToken();
const get = async u => (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
let u = `${B}/triggers/When_a_new_email_arrives_(V3)/histories?api-version=2016-11-01&$top=100`, all = [];
while (u) { const p = await get(u); all.push(...(p.value || [])); u = p.nextLink; }
console.log("Historial desde:", all[all.length - 1]?.properties.startTime, "| registros:", all.length);
const vistos = new Set();
for (const h of all.reverse()) {
  const p = h.properties;
  if (p.status !== "Succeeded" || !p.outputsLink) continue;
  let o; try { o = JSON.parse(await (await fetch(p.outputsLink.uri)).text()); } catch { continue; }
  const v = o.body?.value ?? []; 
  for (const m of v) {
    const k = m.id || m.subject; if (vistos.has(k)) continue; vistos.add(k);
    console.log(p.startTime.slice(0, 16), p.fired ? "DISPARÓ  " : "DESCARTADO", "|", m.from, "|", m.subject, "| para:", m.toRecipients);
  }
}
