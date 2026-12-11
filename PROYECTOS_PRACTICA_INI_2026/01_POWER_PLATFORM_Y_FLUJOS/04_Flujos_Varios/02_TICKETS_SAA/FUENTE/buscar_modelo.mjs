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
    Grupos: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: {}, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "ListGroups" }, authentication: "@parameters('$authentication')" } },
    Iniciar_hallazgos: { type: "InitializeVariable", runAfter: { Grupos: ["Succeeded"] }, inputs: { variables: [{ name: "hallazgos", type: "array", value: [] }] } },
    Por_grupo: { type: "Foreach", runAfter: { Iniciar_hallazgos: ["Succeeded"] }, foreach: "@body('Grupos')?['value']", runtimeConfiguration: { concurrency: { repetitions: 10 } },
      actions: {
        Datasets: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { groupid: "@items('Por_grupo')?['id']" }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "ListDatasets" }, authentication: "@parameters('$authentication')" } },
        Reportes: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { groupid: "@items('Por_grupo')?['id']" }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "GetReportsInGroup" }, authentication: "@parameters('$authentication')" } },
        Filtrar: { type: "Query", runAfter: { Datasets: ["Succeeded", "Failed"], Reportes: ["Succeeded", "Failed"] }, inputs: { from: "@union(coalesce(body('Datasets')?['value'], createArray()), coalesce(body('Reportes')?['value'], createArray()))", where: "@or(contains(toLower(string(item()?['name'])), 'af26'), contains(toLower(string(item()?['name'])), 'dashboard af'))" } },
        Guardar: { type: "AppendToArrayVariable", runAfter: { Filtrar: ["Succeeded"] }, inputs: { name: "hallazgos", value: { grupo: "@items('Por_grupo')?['name']", grupoId: "@items('Por_grupo')?['id']", items: "@body('Filtrar')" } } },
      } },
    Resultado: { type: "Compose", runAfter: { Por_grupo: ["Succeeded", "Failed"] }, inputs: { grupos: "@length(body('Grupos')?['value'])", hallazgos: "@variables('hallazgos')" } },
  },
};
const connectionReferences = { shared_powerbi: { connectionName: "shared-powerbi-29bf5c83-1fd1-4fbb-b8aa-43a7843786ff", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_powerbi", tier: "NotSpecified" } };
const c = await call("POST", B, { properties: { displayName: "TEMP_Buscar_modelo_AF26", definition, connectionReferences, state: "Started" } });
if (c.status >= 300) { console.log("Error creando flujo:", c.status, JSON.stringify(c.body).slice(0, 800)); process.exit(1); }
const id = c.body.name;
try {
  await call("POST", `${B}/${id}/triggers/Recurrence/run`);
  let run;
  for (let i = 0; i < 100; i++) { await sleep(3000); run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0]; if (run && run.properties.status !== "Running") break; }
  console.log("Estado:", run?.properties.status);
  for (const a of ["Grupos"]) {
    const p = (await call("GET", `${B}/${id}/runs/${run.name}/actions/${a}`)).body?.properties;
    if (p?.status !== "Succeeded") { const o = p?.outputsLink ? (await (await fetch(p.outputsLink.uri)).text()).slice(0, 700) : JSON.stringify(p?.error); console.log(a, p?.status, o); }
  }
  const a = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Resultado`)).body?.properties;
  if (a?.outputsLink) { const o = JSON.parse(await (await fetch(a.outputsLink.uri)).text()); const r = o.body ?? o; console.log("Áreas de trabajo:", r.grupos); for (const h of r.hallazgos || []) for (const it of h.items || []) console.log(`${h.grupo} | grupo ${h.grupoId} | ${it.webUrl ? "REPORTE" : "MODELO"} ${it.name} | id ${it.id} | datasetId ${it.datasetId || "-"} | refrescable ${it.isRefreshable ?? "-"} | owner ${it.configuredBy || "-"}`); }
} finally {
  const d = await call("DELETE", `${B}/${id}`); console.log("Flujo temporal eliminado:", d.status);
}
