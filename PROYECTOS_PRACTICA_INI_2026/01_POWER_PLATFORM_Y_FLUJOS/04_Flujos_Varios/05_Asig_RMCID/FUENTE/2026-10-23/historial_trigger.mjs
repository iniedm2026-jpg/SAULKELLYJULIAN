import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/d2f87692-bc36-44c9-b2dd-d06fadceca59";
const token = await getAccessToken();
const get = async u => { const r = await fetch(u, { headers: { Authorization: `Bearer ${token}` } }); const t = await r.text(); try { return JSON.parse(t); } catch { return { status: r.status, t: t.slice(0, 300) }; } };
let u = `${B}/triggers/When_a_new_email_arrives_(V3)/histories?api-version=2016-11-01&$top=100`, all = [];
for (let i = 0; i < 20 && u; i++) { const p = await get(u); if (!p.value) { console.log(JSON.stringify(p).slice(0, 400)); break; } all.push(...p.value); u = p.nextLink; if (all.length && all[all.length - 1].properties.startTime < "2026-10-18") break; }
console.log("Registros:", all.length);
const filt = all.filter(h => h.properties.startTime >= "2026-10-15" || h.properties.status !== "Skipped");
const cnt = {}; for (const h of all) cnt[h.properties.status + "/" + (h.properties.code || "")] = (cnt[h.properties.status + "/" + (h.properties.code || "")] || 0) + 1;
console.log("Por estado:", JSON.stringify(cnt));
for (const h of all.filter(h => h.properties.status !== "Skipped" || (h.properties.startTime >= "2026-10-19T20:30" && h.properties.startTime <= "2026-10-19T22:00"))) {
  const p = h.properties;
  console.log(p.startTime, p.status, p.code, p.fired ? "DISPARÓ" : "", p.run?.name || "", JSON.stringify(p.error || "").slice(0, 250));
}
