// Solo lectura: estado, disparador y última corrida de los flujos ENT*.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const tok = await getAccessToken();
const H = { headers: { Authorization: `Bearer ${tok}` } };
let url = `${B}/environments/${ENV}/flows?api-version=2016-11-01&$top=50`; const fl = []; 
while (url) { const j = await (await fetch(url, H)).json(); fl.push(...(j.value || [])); url = j.nextLink || null; }
console.log("flujos:", fl.length);
for (const f of fl.filter(f => /^ENT/.test(f.properties.displayName)).sort((a, b) => a.properties.displayName.localeCompare(b.properties.displayName))) {
  const r = await (await fetch(`${B}/environments/${ENV}/flows/${f.name}/runs?api-version=2016-11-01&$top=3`, H)).json();
  const corr = (r.value || []).map(x => `${x.properties.startTime?.slice(0, 16)} ${x.properties.status}`).join(" | ");
  const trig = Object.keys(f.properties.definitionSummary?.triggers ? {} : {});
  const t = (f.properties.definitionSummary?.triggers || []).map(x => x.swaggerOperationId || x.kind || x.type).join(",");
  console.log(f.properties.displayName.padEnd(26), f.properties.state.padEnd(9), (t || "").padEnd(28), corr || "sin corridas");
}
