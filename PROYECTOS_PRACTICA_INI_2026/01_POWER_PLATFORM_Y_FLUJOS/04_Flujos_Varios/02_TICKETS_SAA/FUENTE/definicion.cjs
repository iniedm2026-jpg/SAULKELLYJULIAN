// Genera la definición del flujo TICKETS_SAA_Actualizar_Excel (IN_Prod).
const fs = require("fs"), crypto = require("crypto");
const [out, scriptItemId] = process.argv.slice(2);
const meta = () => ({ operationMetadataId: crypto.randomUUID() });
const COLS = ["TICKETID", "DESCRIPTION", "AFFECTEDPERSON", "SITEID", "STATUS", "STATUSDATE", "PMSCOFFSUMMARY", "VP", "ACTUALSTART", "ACTUALFINISH", "YEAR", "APPR", "QUEUED_INICIAL", "INPROG", "RESOLVED", "QUEUED_PRIMER_APROBACION", "QUEUED_SEGUNDO_APROBACION", "QUEUED_TERCER_APROBACION"];
const consulta = runAfter => ({
  runAfter, metadata: meta(), type: "OpenApiConnection",
  inputs: {
    parameters: { groupid: "02b16798-2d99-4045-9810-33e42e8412dd", datasetid: "985f940f-2c9f-4ad5-bc1a-4631f295fa37",
      "specification/query": "EVALUATE 'TICKETS'", "specification/serializerSettings/includeNulls": true },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_powerbi", connectionName: "shared_powerbi", operationId: "ExecuteDatasetQuery" },
    retryPolicy: { type: "exponential", count: 4, interval: "PT1M", minimumInterval: "PT1M", maximumInterval: "PT10M" },
    authentication: "@parameters('$authentication')",
  },
});
const espera = (prev, min) => ({ runAfter: { [prev]: ["Failed", "TimedOut"] }, metadata: meta(), type: "Wait", inputs: { interval: { count: min, unit: "Minute" } } });
const filas = a => `body('${a}')?['results']?[0]?['tables']?[0]?['rows']`;
const definition = {
  $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  contentVersion: "1.0.0.0",
  parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
  triggers: { Recurrence: { type: "Recurrence", recurrence: { frequency: "Day", interval: 1, timeZone: "SA Pacific Standard Time", schedule: { hours: ["6"], minutes: [0] } }, metadata: meta() } },
  actions: {
    Consultar_modelo: consulta({}),
    Esperar_15_min: espera("Consultar_modelo", 15),
    Consultar_modelo_2: consulta({ Esperar_15_min: ["Succeeded"] }),
    Esperar_30_min: espera("Consultar_modelo_2", 30),
    Consultar_modelo_3: consulta({ Esperar_30_min: ["Succeeded"] }),
    Filas_modelo: {
      runAfter: { Consultar_modelo: ["Succeeded", "Failed", "TimedOut"], Consultar_modelo_2: ["Succeeded", "Skipped", "Failed", "TimedOut"], Consultar_modelo_3: ["Succeeded", "Skipped"] },
      metadata: meta(), type: "Compose",
      inputs: `@coalesce(${filas("Consultar_modelo")}, ${filas("Consultar_modelo_2")}, ${filas("Consultar_modelo_3")}, createArray())`,
    },
    Filas_para_Excel: {
      runAfter: { Filas_modelo: ["Succeeded"] }, metadata: meta(), type: "Select",
      inputs: { from: "@outputs('Filas_modelo')", select: `@createArray(${COLS.map(c => `item()?['TICKETS[${c}]']`).join(", ")})` },
    },
    Actualizar_TICKETS_xlsx: {
      runAfter: { Filas_para_Excel: ["Succeeded"] }, metadata: meta(), type: "OpenApiConnection",
      inputs: {
        parameters: {
          source: "sites/pancanal.sharepoint.com,66a21c7b-3057-4a55-b2c5-0c2f10cc0d02,ea64de86-2f71-42f8-bc52-cd07baa307ac",
          drive: "b!exyiZlcwVUqyxQwvEMwNAobeZOpxL_hCvFLNB7qjB6x9cJKjYog4Tp8jNtV-KhcH",
          file: "%252fTICKETS.xlsx",
          scriptId: `ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F${scriptItemId}`,
          "ScriptParameters/encabezados": JSON.stringify(COLS),
          "ScriptParameters/filas": "@{string(body('Filas_para_Excel'))}",
        },
        host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: "RunScriptProd" },
        authentication: "@parameters('$authentication')",
      },
    },
  },
};
const connectionReferences = {
  shared_powerbi: { connectionName: "shared-powerbi-29bf5c83-1fd1-4fbb-b8aa-43a7843786ff", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_powerbi", tier: "NotSpecified" },
  shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" },
};
fs.writeFileSync(out, JSON.stringify({ displayName: "TICKETS_SAA_Actualizar_Excel", definition, connectionReferences }, null, 2));
console.log("ok");
