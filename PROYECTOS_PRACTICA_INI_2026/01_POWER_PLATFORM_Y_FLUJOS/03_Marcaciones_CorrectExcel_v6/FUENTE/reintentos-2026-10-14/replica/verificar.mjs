import fs from "node:fs"; import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const DIR = process.argv[2], ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const token = await getAccessToken();
const eq = (a, b) => JSON.stringify(sort(a)) === JSON.stringify(sort(b));
function sort(x) { return Array.isArray(x) ? x.map(sort) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, sort(x[k])])) : x; }
const backups = fs.readdirSync(path.join(DIR, "respaldos"));
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith("__modificado.json"))) {
  const sec = f.split("__")[0];
  const mod = JSON.parse(fs.readFileSync(path.join(DIR, f), "utf8"));
  const orig = JSON.parse(fs.readFileSync(path.join(DIR, `${sec}__original.json`), "utf8"));
  const bk = JSON.parse(fs.readFileSync(path.join(DIR, "respaldos", backups.find(b => b.includes(mod.flowId))), "utf8"));
  const r = await fetch(`${API}/environments/${ENV}/flows/${mod.flowId}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } });
  const p = (await r.json()).properties;
  const n = JSON.stringify(p.definition).match(/"Delay_15min_Update_a_row[^"]*":\{/g)?.length;
  console.log(sec.padEnd(18), "publicado=modificado:", eq(p.definition, mod.definition), "| respaldo=original:", eq(bk.definition, orig.definition), "| estado:", p.state, "| esperas 15min:", n);
}
