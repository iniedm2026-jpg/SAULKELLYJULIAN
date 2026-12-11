import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const u = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/apis/shared_office365?api-version=2016-11-01&$expand=swagger";
const r = await fetch(u, { headers: { Authorization: `Bearer ${token}` } });
const j = await r.json();
const sw = j.properties?.swagger;
if (!sw) { console.log(r.status, JSON.stringify(j).slice(0, 500)); process.exit(); }
for (const [p, ops] of Object.entries(sw.paths)) for (const [m, op] of Object.entries(ops)) if (["HttpRequest","SendEmailV2"].includes(op.operationId)) console.log(op.operationId, m, p, JSON.stringify(op.parameters.map(x => ({ n: x.name, in: x.in, t: x.type, schema: x.schema?.$ref || x.schema?.type, fmt: x.format, req: x.required }))));
const def = sw.definitions?.["ClientSendHtmlMessage"]; if (def) console.log("ClientSendHtmlMessage:", Object.keys(def.properties));
const att = sw.definitions?.["ClientSendAttachment"]; if (att) console.log("ClientSendAttachment:", JSON.stringify(att.properties));
