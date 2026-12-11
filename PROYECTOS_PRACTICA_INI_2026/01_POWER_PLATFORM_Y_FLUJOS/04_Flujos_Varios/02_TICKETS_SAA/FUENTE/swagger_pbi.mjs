import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const r = await fetch("https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/apis/shared_powerbi?api-version=2016-11-01&$expand=swagger", { headers: { Authorization: `Bearer ${token}` } });
const sw = (await r.json()).properties.swagger;
for (const [p, ops] of Object.entries(sw.paths)) for (const [m, op] of Object.entries(ops)) if (/query/i.test(op.operationId + op.summary)) {
  console.log(op.operationId, m, p, "|", op.summary, op.deprecated ? "(DEPRECATED)" : "");
  for (let x of op.parameters) { if (x.$ref) x = sw.parameters[x.$ref.split("/").pop()]; console.log("   ", x.name, x.in, x.type || x.schema?.type, x.required ? "REQ" : "", (x["x-ms-summary"]||""), JSON.stringify(x.default ?? "")); }
  const ref = op.parameters.find(x => x.in === "body")?.schema?.$ref; if (ref) { const def = sw.definitions[ref.split("/").pop()]; console.log("    body:", JSON.stringify(def).slice(0, 700)); }
}
