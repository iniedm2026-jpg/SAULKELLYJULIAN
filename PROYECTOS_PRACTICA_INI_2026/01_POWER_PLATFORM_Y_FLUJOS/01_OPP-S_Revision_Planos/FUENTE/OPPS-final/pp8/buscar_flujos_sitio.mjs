// Solo lectura: revisa TODOS los flujos del entorno y lista los que usan el sitio /sites/OPPS o las listas OPP-S
// (aunque no tengan "OPPS" en el nombre), indicando si envían correo.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}`;
let url = `${B}/flows?api-version=2016-11-01`; const flujos = [];
while (url) { const j = await (await fetch(url, H)).json(); flujos.push(...(j.value || [])); url = j.nextLink || null; }
const claves = ["sites/OPPS", "be121953-9e1f-452d-b92a-fb760c3d72aa", "c67a28d6-724b-4def-bbcb-8f2803887b0c", "61031f68-c626-41e3-8141-6981e945fa30", "OPP-S", "OPPS"];
for (const f of flujos) {
  const j = await (await fetch(`${B}/flows/${f.name}?api-version=2016-11-01`, H)).json();
  const s = JSON.stringify(j.properties?.definition || {});
  const usa = claves.filter(c => s.includes(c));
  if (!usa.length) continue;
  const correo = /SendEmail|SendMail|sendMail|PostMessage/i.test(s);
  console.log((j.properties.state || "").padEnd(8), correo ? "CORREO" : "      ", j.properties.displayName, f.name, "| usa:", usa.join(","));
}
console.log("revisados:", flujos.length);
