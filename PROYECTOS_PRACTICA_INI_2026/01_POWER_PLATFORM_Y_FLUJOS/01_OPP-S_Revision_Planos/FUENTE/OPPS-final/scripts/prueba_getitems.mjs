import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const r = await ejecutarTemporal({
  nombre: "Prueba_GetItems_OPPS",
  connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Items: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { dataset: "https://pancanal.sharepoint.com/sites/OPPS", table: "be121953-9e1f-452d-b92a-fb760c3d72aa", $filter: "Estado ne 'Completado'", $top: 5 },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetItems" }, authentication: "@parameters('$authentication')" } },
  },
  resultado: { v: "@outputs('Items')?['body/value']", e: "@outputs('Items')?['body']" },
});
console.log("Estado:", r.estado);
const v = r.salida.v;
if (!v) console.log(JSON.stringify(r.salida.e).slice(0, 800));
else { console.log("filas:", v.length); console.log(JSON.stringify(v[0], null, 1).slice(0, 2500)); }
