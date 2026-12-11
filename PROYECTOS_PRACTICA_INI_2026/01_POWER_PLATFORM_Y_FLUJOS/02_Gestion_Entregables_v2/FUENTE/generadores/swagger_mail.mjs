// Solo lectura: parámetros de las operaciones de envío del conector Mail y del buzón compartido de Outlook.
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
for (const [api, ops] of [["shared_sendmail", ["SendEmailV3"]], ["shared_office365", ["SharedMailboxSendEmailV2", "SendEmailV2"]]]) {
  const j = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/${api}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, { headers: { Authorization: `Bearer ${tok}` } })).json();
  const sw = j.properties?.swagger; if (!sw) { console.log(api, JSON.stringify(j).slice(0, 200)); continue; }
  for (const [p, m] of Object.entries(sw.paths)) for (const [verb, o] of Object.entries(m)) if (ops.includes(o.operationId)) {
    console.log(`== ${api} ${o.operationId}: ${o.summary}`);
    const body = (o.parameters || []).find(x => x.in === "body");
    let ref = body?.schema?.$ref?.split("/").pop(); const def = ref ? sw.definitions[ref] : body?.schema;
    console.log("   ", Object.entries(def?.properties || {}).map(([k, v]) => `${k}${(def.required || []).includes(k) ? "*" : ""}${v["x-ms-summary"] ? "(" + v["x-ms-summary"] + ")" : ""}`).join(", "));
    if (o.operationId === "SendEmailV3") console.log(JSON.stringify(def.properties, null, 1).slice(0, 2500));
    console.log("   ", (o.description || "").slice(0, 300));
  }
}
