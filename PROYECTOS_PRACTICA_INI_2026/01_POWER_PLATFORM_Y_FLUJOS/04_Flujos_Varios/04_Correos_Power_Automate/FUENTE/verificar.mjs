// Solo lectura: compara lo publicado con modificado/ y confirma que ningún flujo OPPS*/ENT* usa SendEmailV2.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const orden = x => Array.isArray(x) ? x.map(orden) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, orden(x[k])])) : x;
const mods = Object.fromEntries(fs.readdirSync("modificado").filter(f => f.endsWith(".json")).map(f => { const d = JSON.parse(fs.readFileSync("modificado/" + f, "utf8")); return [d.flowId, d]; }));
let url = `${API}/environments/${ENV}/flows?api-version=2016-11-01&$top=50`; const fl = [];
while (url) { const j = await (await fetch(url, H)).json(); fl.push(...(j.value || [])); url = j.nextLink || null; }
for (const f of fl.filter(f => /opps|^ENT/i.test(f.properties.displayName))) {
  const p = (await (await fetch(`${API}/environments/${ENV}/flows/${f.name}?api-version=2016-11-01`, H)).json()).properties;
  const s = JSON.stringify(p.definition);
  const v2 = (s.match(/"SendEmailV2"/g) || []).length, v3 = (s.match(/"SendEmailV3"/g) || []).length;
  const m = mods[f.name];
  let igual = "";
  if (m) {
    const def = JSON.stringify(orden(p.definition)) === JSON.stringify(orden(m.definition));
    const ref = p.connectionReferences?.shared_sendmail?.connectionName === m.connectionReferences.shared_sendmail.connectionName;
    igual = `definición igual: ${def} | conexión Mail: ${ref}`;
  }
  if (m || v2) console.log(p.displayName.padEnd(26), p.state.padEnd(8), `Outlook V2: ${v2}  Mail V3: ${v3}`, igual);
}
