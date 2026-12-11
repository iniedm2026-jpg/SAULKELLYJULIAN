// Solo lectura (GET): historial de sondeos del desencadenador de OPPScreateMultiples.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const flowId = "0e65537a-94c4-408a-a0f2-a03ff27add71";
const trig = encodeURIComponent("When_a_file_is_created_or_modified_(properties_only)");
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/${flowId}`;
const token = await getAccessToken();
const r = await fetch(`${B}/triggers/${trig}/histories?api-version=2016-11-01&$top=250`, { headers: { Authorization: `Bearer ${token}` } });
const j = await r.json();
if (!j.value) { console.log(r.status, JSON.stringify(j).slice(0, 800)); process.exit(0); }
for (const h of j.value) {
  const p = h.properties;
  if (p.startTime >= "2026-10-26T18:40" && p.startTime <= "2026-10-26T18:52") console.log(p.startTime, p.status, "fired:", p.fired, p.run?.name ?? "");
}
console.log("total historial:", j.value.length, "primero:", j.value[0]?.properties.startTime, "ultimo:", j.value.at(-1)?.properties.startTime);
