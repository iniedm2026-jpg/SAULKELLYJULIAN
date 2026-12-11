import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const r = await fetch("https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/apis/shared_commondataserviceforapps?api-version=2016-11-01&$expand=swagger", { headers: { Authorization: `Bearer ${token}` } });
const sw = (await r.json()).properties.swagger;
for (const [p, ops] of Object.entries(sw.paths)) for (const [m, op] of Object.entries(ops)) if (/aibuilder/i.test(op.operationId)) {
  const ps = (op.parameters || []).map(x => x.$ref ? sw.parameters[x.$ref.split("/").pop()] : x).filter(x => x.name !== "connectionId").map(x => `${x.name}(${x.in}${x.required ? ",REQ" : ""})`);
  console.log(op.operationId, "|", op.summary, "|", op["x-ms-visibility"] || "", op.deprecated ? "DEPRECATED" : "", "|", ps.join(" "));
}
