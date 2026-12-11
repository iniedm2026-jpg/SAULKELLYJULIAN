import { ejecutarTemporal } from "../herramientas/flujo_temporal.mjs";
const dv = (entity, params) => ({ type: "OpenApiConnection", runAfter: {},
  inputs: { parameters: Object.assign({ entityName: entity }, params),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", connectionName: "shared_commondataserviceforapps", operationId: "ListRecords" },
    authentication: "@parameters('$authentication')" } });
const r = await ejecutarTemporal({
  nombre: "Listar_prompts",
  connectionReferences: { shared_commondataserviceforapps: { connectionName: "shared-commondataser-1bacdf30-1c72-417f-a776-a93c97ff6bc9", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", tier: "NotSpecified" } },
  actions: { Modelos: dv("msdyn_aimodels", { $select: "msdyn_aimodelid,msdyn_name,createdon,_msdyn_templateid_value,statecode", $orderby: "createdon desc", $top: 30 }) },
  resultado: { m: "@outputs('Modelos')?['body/value']", e: "@outputs('Modelos')?['body']" },
});
console.log("Estado:", r.estado);
for (const m of r.salida.m || []) console.log(m.createdon?.slice(0, 10), "|", m.msdyn_name, "|", m.msdyn_aimodelid, "| plantilla:", m._msdyn_templateid_value, "| estado:", m.statecode);
if (!r.salida.m) console.log(JSON.stringify(r.salida.e).slice(0, 600));
