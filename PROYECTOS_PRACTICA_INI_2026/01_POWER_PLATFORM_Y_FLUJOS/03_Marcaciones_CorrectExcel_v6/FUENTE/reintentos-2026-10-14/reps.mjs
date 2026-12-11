import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [,, env, flow, run, action] = process.argv;
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const token = await getAccessToken();
const get = async (u) => { const r = await fetch(u, { headers: { Authorization: `Bearer ${token}` } }); const t = await r.text(); try { return JSON.parse(t); } catch { return t; } };
let url = `${API}/environments/${env}/flows/${flow}/runs/${run}/actions/${action}/repetitions?api-version=2016-11-01`;
const reps = [];
while (url) { const p = await get(url); if (!p.value) { console.log(JSON.stringify(p).slice(0,1500)); break; } reps.push(...p.value); url = p.nextLink; }
console.log("Total repeticiones:", reps.length);
for (const r of reps) {
  const pr = r.properties; const idx = (pr.repetitionIndexes||[]).map(i=>`${i.scopeName}[${i.itemIndex}]`).join(",");
  if (pr.status !== "Skipped") console.log(idx, pr.status, pr.code, pr.startTime, pr.endTime, JSON.stringify(pr.error||""));
  if (pr.status === "Failed") {
    if (pr.inputsLink?.uri) { const i = await (await fetch(pr.inputsLink.uri)).text(); console.log("INPUTS:", i.slice(0,3000)); }
    if (pr.outputsLink?.uri) { const o = await (await fetch(pr.outputsLink.uri)).text(); console.log("OUTPUTS:", o.slice(0,4000)); }
  }
}
