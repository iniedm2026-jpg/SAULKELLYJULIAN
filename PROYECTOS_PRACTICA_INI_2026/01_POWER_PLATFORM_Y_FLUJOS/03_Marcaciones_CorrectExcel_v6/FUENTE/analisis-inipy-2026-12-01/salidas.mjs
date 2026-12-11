// Solo lectura: entradas y salidas de acciones de una corrida de Get_Teams_TimeCards_INI-PY.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import fs from "node:fs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const [flujo, run, ...acciones] = process.argv.slice(2);
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const dir = "D:/ClaudeTemp/marcaciones/inipy-2026-12-01/" + run;
fs.mkdirSync(dir, { recursive: true });
for (const ac of acciones) {
  const a = await (await fetch(`${B}/environments/${ENV}/flows/${flujo}/runs/${run}/actions/${ac}?api-version=2016-11-01`, H)).json();
  const p = a.properties || {};
  console.log("==", ac, p.status, p.startTime);
  for (const k of ["inputsLink", "outputsLink"]) if (p[k]?.uri) {
    const t = await (await fetch(p[k].uri)).text();
    fs.writeFileSync(`${dir}/${ac}.${k}.json`, t);
    console.log("  ", k, t.length, "bytes");
  }
}
