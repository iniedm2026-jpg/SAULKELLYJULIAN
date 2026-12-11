// Guarda completa la salida de Leer_opciones (esquema de la columna ConceptualFinal antes del cambio).
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const ids = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp5/flujos_ids.json", "utf8"));
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${ids[process.argv[2]]}`;
const tok = await getAccessToken(); const h = { Authorization: `Bearer ${tok}` };
const run = (await (await fetch(`${B}/runs?$top=1&api-version=2016-11-01`, { headers: h })).json()).value[0];
const a = await (await fetch(`${B}/runs/${run.name}/actions/${process.argv[3]}?api-version=2016-11-01`, { headers: h })).json();
const o = await (await fetch(a.properties.outputsLink.uri)).json();
fs.writeFileSync(process.argv[4], JSON.stringify(o.body, null, 2));
console.log("Choices:", JSON.stringify(o.body.Choices ?? o.body.d?.Choices), "FillInChoice:", o.body.FillInChoice ?? o.body.d?.FillInChoice);
console.log((o.body.SchemaXml || "").slice(0, 600));
