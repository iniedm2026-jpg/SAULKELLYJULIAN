// Crea un flujo temporal que borra de LM-Proyectos los registros creados en una ventana de tiempo,
// solo si la cantidad coincide con la esperada; lo ejecuta, muestra el resultado y elimina el flujo temporal.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [, , DESDE, HASTA, ESPERADOS] = process.argv;
const ENV = "e42f9227-da75-e921-a616-9693cdb45315";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const V = "api-version=2016-11-01";
const SITE = "https://pancanal.sharepoint.com/sites/Lista_VMO";
const call = async (method, url, body) => {
  const token = await getAccessToken();
  const r = await fetch(`${url}${url.includes("?") ? "&" : "?"}${V}`, { method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sp = (method, uri, headers = {}) => ({
  type: "OpenApiConnection",
  inputs: { parameters: { dataset: SITE, "parameters/method": method, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata", ...headers } },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" },
});
const definition = {
  $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  contentVersion: "1.0.0.0",
  parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
  triggers: { Recurrence: { type: "Recurrence", recurrence: { frequency: "Month", interval: 1, startTime: "2030-01-01T00:00:00Z" } } },
  actions: {
    Buscar_creados: Object.assign(sp("GET", `_api/web/lists/getbytitle('LM-Proyectos')/items?$select=ID,Title,Created&$filter=Created ge datetime'${DESDE}' and Created le datetime'${HASTA}'&$orderby=ID asc&$top=500`), { runAfter: {} }),
    Coincide_cantidad: { runAfter: { Buscar_creados: ["Succeeded"] }, type: "If",
      expression: { and: [{ equals: [`@length(body('Buscar_creados')?['value'])`, Number(ESPERADOS)] }] },
      actions: {
        Borrar_cada_uno: { runAfter: {}, type: "Foreach", foreach: "@body('Buscar_creados')?['value']", runtimeConfiguration: { concurrency: { repetitions: 1 } },
          actions: { Borrar: Object.assign(sp("DELETE", "_api/web/lists/getbytitle('LM-Proyectos')/items(@{items('Borrar_cada_uno')?['ID']})", { "IF-MATCH": "*" }), { runAfter: {} }) } },
      },
      else: { actions: {} } },
    Resultado: { runAfter: { Coincide_cantidad: ["Succeeded", "Failed"] }, type: "Compose",
      inputs: { encontrados: "@length(body('Buscar_creados')?['value'])", borrados: `@if(equals(length(body('Buscar_creados')?['value']), ${Number(ESPERADOS)}), 'sí', 'no (la cantidad no coincide)')`, registros: "@body('Buscar_creados')?['value']" } },
  },
};
const connectionReferences = { shared_sharepointonline: { connectionName: "shared-sharepointonl-d6a16fd5-9dbe-4254-a6a5-09128718c62e", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" } };
const c = await call("POST", B, { properties: { displayName: "TEMP_Limpieza_prueba_LM_VMO", definition, connectionReferences, state: "Started" } });
if (c.status >= 300) { console.log("Error creando flujo:", c.status, JSON.stringify(c.body).slice(0, 600)); process.exit(1); }
const id = c.body.name; console.log("Flujo temporal:", id);
try {
  const t = await call("POST", `${B}/${id}/triggers/Recurrence/run`);
  console.log("Disparo:", t.status);
  let run;
  for (let i = 0; i < 120; i++) {
    await sleep(3000);
    run = ((await call("GET", `${B}/${id}/runs?$top=1`)).body?.value || [])[0];
    if (run && run.properties.status !== "Running") break;
  }
  console.log("Estado:", run?.properties.status, JSON.stringify(run?.properties.error || "").slice(0, 300));
  const a = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Resultado`)).body?.properties;
  if (a?.outputsLink) { const o = JSON.parse(await (await fetch(a.outputsLink.uri)).text()); const r = o.body ?? o; console.log("Encontrados:", r.encontrados, "| Borrados:", r.borrados); for (const x of r.registros || []) console.log(`  ID ${x.ID} | ${x.Created} | ${x.Title}`); }
  else { const b = (await call("GET", `${B}/${id}/runs/${run.name}/actions/Buscar_creados`)).body?.properties; console.log("Buscar_creados:", b?.status, JSON.stringify(b?.error || "").slice(0, 400)); }
} finally {
  const d = await call("DELETE", `${B}/${id}`); console.log("Flujo temporal eliminado:", d.status);
}
