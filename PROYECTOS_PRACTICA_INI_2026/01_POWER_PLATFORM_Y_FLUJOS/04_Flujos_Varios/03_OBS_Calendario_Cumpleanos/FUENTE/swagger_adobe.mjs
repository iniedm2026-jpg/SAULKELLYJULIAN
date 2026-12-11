// Solo lectura: definición del conector Adobe PDF Services (parámetros de HTML→PDF y PDF→imagen).
import fs from "node:fs";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const r = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/shared_adobepdftools?api-version=2016-11-01&$filter=environment eq '9abd7fc3-6832-e290-b7fb-b9274ab38415'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
const sw = r.properties?.swagger;
fs.writeFileSync("adobe_swagger.json", JSON.stringify(sw, null, 1));
for (const [p, ops] of Object.entries(sw.paths)) for (const [m, op] of Object.entries(ops)) if (["CreatePDFFromStaticHtml", "ExportPDFToImage", "CreatePDFFromDynamicHtml"].includes(op.operationId)) {
  console.log("==", op.operationId, m, p, op.summary);
  console.log(JSON.stringify(op.parameters, null, 0).slice(0, 3000));
  console.log("resp:", JSON.stringify(op.responses?.["200"] || op.responses, null, 0).slice(0, 600));
}
