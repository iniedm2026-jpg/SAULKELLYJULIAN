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
    Sitio: sp("_api/site?$select=Id"),
    Web: sp("_api/web?$select=Id,ServerRelativeUrl"),
    Archivo: sp(`_api/web/GetFileById('${FILE}')?$select=Name,ServerRelativeUrl,UniqueId,TimeLastModified`),
    Biblioteca: sp(`_api/web/GetFileById('${FILE}')/ListItemAllFields/ParentList?$select=Id,Title&$expand=RootFolder&$select=RootFolder/ServerRelativeUrl`),
    Consulta_modelo: { type: "OpenApiConnection", runAfter: {},
      inputs: { parameters: { groupid: "02b16798-2d99-4045-9810-33e42e8412dd", datasetid: "985f940f-2c9f-4ad5-bc1a-4631f295fa37",
          "specification/query": "EVALUATE TOPN(3, 'TICKETS')", "specification/serializerSettings/includeNulls": true },
        host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "ExecuteDatasetQuery" },
        authentication: "@parameters('$authentication')" } },
    Conteo_modelo: { type: "OpenApiConnection", runAfter: {},
      inputs: { parameters: { groupid: "02b16798-2d99-4045-9810-33e42e8412dd", datasetid: "985f940f-2c9f-4ad5-bc1a-4631f295fa37",
          "specification/query": "EVALUATE ROW(\"filas\", COUNTROWS('TICKETS'))", "specification/serializerSettings/includeNulls": true },
        host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "ExecuteDatasetQuery" },
        authentication: "@parameters('$authentication')" } },
    Resultado: { type: "Compose", runAfter: { Sitio: ["Succeeded", "Failed"], Web: ["Succeeded", "Failed"], Archivo: ["Succeeded", "Failed"], Biblioteca: ["Succeeded", "Failed"], Consulta_modelo: ["Succeeded", "Failed"], Conteo_modelo: ["Succeeded", "Failed"] },
      inputs: { sitio: "@body('Sitio')", web: "@body('Web')", archivo: "@body('Archivo')", biblioteca: "@body('Biblioteca')", modelo: "@body('Consulta_modelo')", conteo: "@body('Conteo_modelo')" } },
  },
};
const connectionReferences = {
  shared_sharepointonline: { connectionName: "d991022512f4426b83cdc04b1f790f98", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" },
  shared_powerbi: { connectionName: "shared-powerbi-29bf5c83-1fd1-4fbb-b8aa-43a7843786ff", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_powerbi", tier: "NotSpecified" },
};
const c = await call("POST", B, { properties: { displayName: "TEMP_Descubrir_TICKETS", definition, connectionReferences, state: "Started" } });
if (c.status >= 300) { console.log("Error creando flujo:", c.status, JSON.stringify(c.body).slice(0, 800)); process.exit(1); }
const id = c.body.name;
try {
  await call("POST", `${B}/${id}/triggers/Recurrence/run`);
  let run;
  for (let i = 0; i < 100; i++) { await sleep(3000); run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0]; if (run && run.properties.status !== "Running") break; }
  console.log("Estado:", run?.properties.status);
  for (const a of ["Consulta_modelo", "Conteo_modelo", "Sitio", "Archivo"]) {
    const p = (await call("GET", `${B}/${id}/runs/${run.name}/actions/${a}`)).body?.properties;
    if (p?.status !== "Succeeded") { const o = p?.outputsLink ? (await (await fetch(p.outputsLink.uri)).text()).slice(0, 700) : JSON.stringify(p?.error); console.log(a, p?.status, o); }
  }
  const a = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Resultado`)).body?.properties;
  if (a?.outputsLink) { const o = JSON.parse(await (await fetch(a.outputsLink.uri)).text()); console.log(JSON.stringify(o.body ?? o, null, 1).slice(0, 6000)); }
} finally {
  const d = await call("DELETE", `${B}/${id}`); console.log("Flujo temporal eliminado:", d.status);
}
