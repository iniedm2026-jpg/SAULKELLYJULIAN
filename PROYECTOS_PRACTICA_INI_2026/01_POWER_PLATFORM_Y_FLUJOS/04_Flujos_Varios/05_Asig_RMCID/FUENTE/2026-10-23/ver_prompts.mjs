import { ejecutarTemporal } from "../herramientas/flujo_temporal.mjs";
const dv = (entity, params) => ({ type: "OpenApiConnection", runAfter: {},
  inputs: { parameters: Object.assign({ entityName: entity }, params),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", connectionName: "shared_commondataserviceforapps", operationId: "ListRecords" },
    authentication: "@parameters('$authentication')" } });
const r = await ejecutarTemporal({
  nombre: "Ver_prompts",
  connectionReferences: { shared_commondataserviceforapps: { connectionName: "shared-commondataser-1bacdf30-1c72-417f-a776-a93c97ff6bc9", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", tier: "NotSpecified" } },
  actions: { Config: dv("msdyn_aiconfigurations", { $select: "msdyn_name,_msdyn_aimodelid_value,msdyn_type,statuscode,msdyn_customconfiguration,createdon",
    $filter: "_msdyn_aimodelid_value eq 2bcd7b94-50bc-4767-af4a-367c63fb5487 or _msdyn_aimodelid_value eq 3fbd4e5c-32bc-40fc-acce-59c2821cf113 or _msdyn_aimodelid_value eq 3571d5e5-edb6-49af-a567-3cfb44e005ff", $top: 20 }) },
  resultado: { c: "@outputs('Config')?['body/value']", e: "@outputs('Config')?['body']" },
});
console.log("Estado:", r.estado);
for (const c of r.salida.c || []) console.log("\n===", c._msdyn_aimodelid_value, "| tipo", c.msdyn_type, "| estado", c.statuscode, "|", c.createdon, "\n", String(c.msdyn_customconfiguration || "").slice(0, 2500));
if (!r.salida.c) console.log(JSON.stringify(r.salida.e).slice(0, 800));
