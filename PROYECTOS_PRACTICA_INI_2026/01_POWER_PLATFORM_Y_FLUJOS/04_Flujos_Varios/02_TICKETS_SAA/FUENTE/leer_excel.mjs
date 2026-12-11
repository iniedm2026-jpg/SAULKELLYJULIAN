// Flujo temporal de solo lectura en IN_Prod: prueba la consulta al modelo y obtiene los IDs del archivo TICKETS.xlsx.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const V = "api-version=2016-11-01";
const SITE = "https://pancanal.sharepoint.com/sites/Ingenieria/ini";
const FILE = "0026e4ce-e488-4727-a2e3-7e3b28ef0128";
const call = async (method, url, body) => {
  const token = await getAccessToken();
  const r = await fetch(`${url}${url.includes("?") ? "&" : "?"}${V}`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sp = uri => ({ type: "OpenApiConnection", runAfter: {},
  inputs: { parameters: { dataset: SITE, "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" } });
const definition = {
  $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  contentVersion: "1.0.0.0",
  parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
  triggers: { Recurrence: { type: "Recurrence", recurrence: { frequency: "Month", interval: 1, startTime: "2030-01-01T00:00:00Z" } } },
  actions: {
    Filas_texto: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { source: "sites/pancanal.sharepoint.com,66a21c7b-3057-4a55-b2c5-0c2f10cc0d02,ea64de86-2f71-42f8-bc52-cd07baa307ac", drive: "b!exyiZlcwVUqyxQwvEMwNAobeZOpxL_hCvFLNB7qjB6x9cJKjYog4Tp8jNtV-KhcH", file: "%252fTICKETS.xlsx", table: "Table1", "$top": 2 }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: "GetItems" }, authentication: "@parameters('$authentication')" } },
    Filas_serial: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { source: "sites/pancanal.sharepoint.com,66a21c7b-3057-4a55-b2c5-0c2f10cc0d02,ea64de86-2f71-42f8-bc52-cd07baa307ac", drive: "b!exyiZlcwVUqyxQwvEMwNAobeZOpxL_hCvFLNB7qjB6x9cJKjYog4Tp8jNtV-KhcH", file: "%252fTICKETS.xlsx", table: "Table1", "$top": 2 }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: "GetItems" }, authentication: "@parameters('$authentication')" } },
    Resultado: { type: "Compose", runAfter: { Filas_texto: ["Succeeded", "Failed"], Filas_serial: ["Succeeded", "Failed"] }, inputs: { iso: "@body('Filas_texto')?['value']", serial: "@body('Filas_serial')?['value']", err: "@body('Filas_texto')?['message']" } },
  },
};
const connectionReferences = { shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" } };
const c = await call("POST", B, { properties: { displayName: "TEMP_Leer_TICKETS", definition, connectionReferences, state: "Started" } });
if (c.status >= 300) { console.log("Error creando flujo:", c.status, JSON.stringify(c.body).slice(0, 800)); process.exit(1); }
const id = c.body.name;
try {
  await call("POST", `${B}/${id}/triggers/Recurrence/run`);
  let run;
  for (let i = 0; i < 100; i++) { await sleep(3000); run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0]; if (run && run.properties.status !== "Running") break; }
  console.log("Estado:", run?.properties.status);
  for (const a of []) {
    const p = (await call("GET", `${B}/${id}/runs/${run.name}/actions/${a}`)).body?.properties;
    if (p?.status !== "Succeeded") { const o = p?.outputsLink ? (await (await fetch(p.outputsLink.uri)).text()).slice(0, 700) : JSON.stringify(p?.error); console.log(a, p?.status, o); }
  }
  const a = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Resultado`)).body?.properties;
  if (a?.outputsLink) { const o = JSON.parse(await (await fetch(a.outputsLink.uri)).text()); console.log(JSON.stringify(o.body ?? o, null, 1).slice(0, 6000)); }
} finally {
  const d = await call("DELETE", `${B}/${id}`); console.log("Flujo temporal eliminado:", d.status);
}
