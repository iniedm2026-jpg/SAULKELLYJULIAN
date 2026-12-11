// Ejecuta el script de PRODUCCIÓN (id 01ZI33NMCSZ2...) sobre el archivo de prueba ya procesado: debe responder con el mensaje nuevo.
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const r = await ejecutarTemporal({ nombre: "MARC_verificar_script_produccion",
  connectionReferences: { shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" } },
  actions: { S: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: {
    source: "sites/pancanal.sharepoint.com,d2fa0199-ea48-4ff3-a4bc-5cd0b19d3d58,44963e75-9a74-4de8-b9fc-89657d391cfc", drive: "b!mQH60kjq80-kvFzQsZ09WHU-lkR0muhNufyJZX05HPxpao0EKbAySYHTAw6RfOUk",
    file: "%252fPrueba%2bMarcaciones%252f_PRUEBA_salida_no_marcada%252fPrueba_INI-PY_1796227864857.xlsx",
    scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMCSZ2THJJGDKBH2SKFFHLG7VEWG" },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: "RunScriptProd" }, authentication: "@parameters('$authentication')" } } },
  resultado: { r: "@if(equals(actions('S')?['status'],'Succeeded'), body('S')?['result'], outputs('S'))" } });
console.log(r.estado, JSON.stringify(r.salida).slice(0, 600));
