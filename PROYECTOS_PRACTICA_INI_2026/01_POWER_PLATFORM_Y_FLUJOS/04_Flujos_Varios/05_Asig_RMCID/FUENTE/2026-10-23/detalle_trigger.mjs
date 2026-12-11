import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/d2f87692-bc36-44c9-b2dd-d06fadceca59";
const token = await getAccessToken();
const get = async u => (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
let u = `${B}/triggers/When_a_new_email_arrives_(V3)/histories?api-version=2016-11-01&$top=100`, all = [];
for (let i = 0; i < 10 && u; i++) { const p = await get(u); all.push(...(p.value || [])); u = p.nextLink; if (all[all.length - 1].properties.startTime < "2026-10-19T20") break; }
const sel = all.filter(h => h.properties.startTime >= "2026-10-19T20:25" && h.properties.startTime <= "2026-10-19T22:00");
for (const h of sel.reverse()) {
  const p = { ...h.properties };
  const out = p.outputsLink ? await (await fetch(p.outputsLink.uri)).text() : "";
  let resumen = "";
  try {
    const o = JSON.parse(out); const v = o.body?.value ?? (o.body ? [o.body] : []);
    resumen = v.map(m => `[${m.from} | ${m.subject} | adj:${m.hasAttachments}]`).join(" ");
    if (!v.length) resumen = out.slice(0, 200);
  } catch { resumen = out.slice(0, 200); }
  delete p.outputsLink; delete p.inputsLink; delete p.correlation;
  console.log(p.startTime, p.status, p.code, "fired=" + p.fired, p.run?.name || "", "|", resumen.slice(0, 400));
}
