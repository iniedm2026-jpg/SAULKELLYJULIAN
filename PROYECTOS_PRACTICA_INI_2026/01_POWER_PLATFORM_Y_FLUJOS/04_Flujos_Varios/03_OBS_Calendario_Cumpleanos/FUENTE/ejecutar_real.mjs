// Ejecuta una vez el flujo real (disparo manual de la recurrencia) y espera el resultado.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/6a4f0a16-d479-4941-8118-bfa6a1b7c91f";
const V = "api-version=2016-11-01";
const call = async (m, u) => { const t = await getAccessToken(); const r = await fetch(`${B}${u}${u.includes("?") ? "&" : "?"}${V}`, { method: m, headers: { Authorization: `Bearer ${t}` } }); const x = await r.text(); try { return { s: r.status, b: JSON.parse(x) }; } catch { return { s: r.status, b: x }; } };
const antes = (await call("GET", "/runs?$top=1")).b?.value?.[0]?.name;
const d = await call("POST", "/triggers/Recurrence/run");
console.log("disparo", d.s, typeof d.b === "string" ? d.b.slice(0, 200) : JSON.stringify(d.b).slice(0, 200));
let run;
for (let i = 0; i < 100; i++) {
  await new Promise(r => setTimeout(r, 5000));
  run = (await call("GET", "/runs?$top=1")).b?.value?.[0];
  if (run && run.name !== antes && run.properties.status !== "Running") break;
}
console.log("run", run?.name, run?.properties.status, run?.properties.startTime, run?.properties.endTime);
const acc = (await call("GET", `/runs/${run.name}/actions?$top=100`)).b?.value || [];
for (const a of acc) if (a.properties.status !== "Succeeded") console.log(" ", a.name, a.properties.status, JSON.stringify(a.properties.error || "").slice(0, 300));
const res = acc.find(a => a.name === "Png_valido");
console.log("Png_valido:", res?.properties.status);
