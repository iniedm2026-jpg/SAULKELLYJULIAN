// Solo lectura: compara la definición publicada con modificado/<sección>.json y muestra el estado.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const sort = x => Array.isArray(x) ? x.map(sort) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, sort(x[k])])) : x;
const token = await getAccessToken();
for (const f of fs.readdirSync("modificado").filter(f => f.endsWith(".json"))) {
  const m = JSON.parse(fs.readFileSync("modificado/" + f, "utf8"));
  const r = await fetch(`${API}/environments/${ENV}/flows/${m.flowId}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } });
  const p = (await r.json()).properties;
  const igual = JSON.stringify(sort(p.definition)) === JSON.stringify(sort(m.definition));
  const t = JSON.stringify(p.definition);
  console.log(f.replace(".json", "").padEnd(18), "publicado=preparado:", igual, "| estado:", p.state, "| filtro:", t.includes("Filtrar_filas_con_fecha"), "| guardia correo:", t.includes("coalesce(variables('varEmailSup')"));
}
