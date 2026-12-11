// Solo lectura: descarga todos los flujos OPPS* y ENT* de IN_Prod a original/ y lista sus acciones de correo.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const DIR = "D:/ClaudeTemp/correos_pa/original";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
let url = `${API}/environments/${ENV}/flows?api-version=2016-11-01&$top=50`; const fl = [];
while (url) { const j = await (await fetch(url, H)).json(); fl.push(...(j.value || [])); url = j.nextLink || null; }
const sel = fl.filter(f => /opps|^ENT/i.test(f.properties.displayName));
for (const f of sel) {
  const p = (await (await fetch(`${API}/environments/${ENV}/flows/${f.name}?api-version=2016-11-01`, H)).json()).properties;
  const nom = p.displayName.replace(/[^\w.-]+/g, "_");
  fs.writeFileSync(`${DIR}/${nom}.json`, JSON.stringify({ flowId: f.name, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences }, null, 2));
  const s = JSON.stringify(p.definition);
  const ops = [...s.matchAll(/"operationId":"([^"]*(?:Mail|Email|mail)[^"]*)"/g)].map(m => m[1]);
  const graph = /sendMail|\/messages/.test(s) ? " [Graph/HTTP correo?]" : "";
  console.log(p.displayName.padEnd(30), p.state.padEnd(9), ops.join(",") || "-", graph);
}
console.log("total", sel.length);
