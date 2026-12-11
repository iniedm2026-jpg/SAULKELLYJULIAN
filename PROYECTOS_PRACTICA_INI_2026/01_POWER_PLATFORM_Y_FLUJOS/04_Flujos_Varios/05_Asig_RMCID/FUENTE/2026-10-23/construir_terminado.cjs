// Asig_RMCID_Terminado: registra como terminada la asignación cuando la persona asignada lo indica por correo.
const fs = require("fs"), crypto = require("crypto");
const [src, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(src, "utf8"));
const meta = () => ({ operationMetadataId: crypto.randomUUID() });
const SITE = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const ASIG = "c2cb02c7-4a40-4041-9a81-964d167df14f";
const INBOX = "Id::AQMkADA2MmQyNWU4LWM1ZWMtNDM1MS04N2I5LWMyZTAxNWZlY2Q2MAAuAAAD-Zsx3XSTpkiBEdgFkXaZswEAXJJrjrFrMEuKOzNw0SODlwAAAXTuOwAAAA==";
const CATEGORIAS = "TERMINADA (solo si la persona afirma de forma explícita que ya completó, finalizó, cerró o entregó la tarea asignada), NO_TERMINADA (cualquier otro caso: agradece o acepta la asignación, acusa recibo, dice que ya tiene o recibió la tarea o los documentos, dice enterado u ok, pregunta, pide información, dice que está trabajando en ello, que la terminará después, que no puede hacerla o habla de otro tema)";
const auth = "@parameters('$authentication')";
const host = (api, op) => ({ apiId: `/providers/Microsoft.PowerApps/apis/${api}`, connectionName: api, operationId: op });
const REMITENTE = "toLower(coalesce(body('Leer_respuesta')?['from']?['emailAddress']?['address'], ''))";
const TEXTO = "trim(coalesce(body('Leer_respuesta')?['uniqueBody']?['content'], body('Leer_respuesta')?['bodyPreview'], ''))";

d.definition = {
  $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  contentVersion: "1.0.0.0",
  parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
  triggers: {
    "Cuando_llega_respuesta_de_asignacion": {
      splitOn: "@triggerOutputs()?['body/value']",
      metadata: { [INBOX]: "Bandeja de entrada" },
      type: "OpenApiConnectionNotification",
      inputs: {
        parameters: { folderPath: INBOX, subjectFilter: "Asignación para", importance: "Any", fetchOnlyWithAttachment: false, includeAttachments: false },
        host: host("shared_office365", "OnNewEmailV3"), authentication: auth,
      },
      conditions: [{ expression: "@not(equals(toLower(coalesce(triggerBody()?['from'], '')), 'caejaen@pancanal.com'))" }],
    },
  },
  actions: {
    Leer_respuesta: { runAfter: {}, metadata: meta(), type: "OpenApiConnection",
      inputs: { parameters: {
          Uri: "https://graph.microsoft.com/v1.0/me/messages/@{triggerBody()?['id']}?$select=id,subject,from,conversationId,uniqueBody,bodyPreview,receivedDateTime",
          Method: "GET", ContentType: "application/json", CustomHeader1: "Prefer: outlook.body-content-type=\"text\"" },
        host: host("shared_office365", "HttpRequest"), authentication: auth } },
    Asignacion_por_conversacion: { runAfter: { Leer_respuesta: ["Succeeded"] }, metadata: meta(), type: "OpenApiConnection",
      inputs: { parameters: { dataset: SITE, table: ASIG, $filter: "ConversacionAsignacion eq '@{body('Leer_respuesta')?['conversationId']}'", $top: 5 },
        host: host("shared_sharepointonline", "GetItems"), authentication: auth } },
    Asignaciones_abiertas_del_remitente: { runAfter: { Asignacion_por_conversacion: ["Succeeded"] }, metadata: meta(), type: "OpenApiConnection",
      inputs: { parameters: { dataset: SITE, table: ASIG, $filter: `CorreoAsignado eq '@{${REMITENTE}}' and Estado eq 'Asignada'`, $top: 50 },
        host: host("shared_sharepointonline", "GetItems"), authentication: auth } },
    Por_nombre_en_asunto: { runAfter: { Asignaciones_abiertas_del_remitente: ["Succeeded"] }, metadata: meta(), type: "Query",
      inputs: { from: "@coalesce(outputs('Asignaciones_abiertas_del_remitente')?['body/value'], createArray())",
        where: "@and(not(empty(trim(coalesce(item()?['Nombre_Asig'], '')))), contains(toLower(coalesce(body('Leer_respuesta')?['subject'], '')), toLower(trim(item()?['Nombre_Asig']))))" } },
    Asignacion: { runAfter: { Por_nombre_en_asunto: ["Succeeded"] }, metadata: meta(), type: "Compose",
      inputs: "@first(union(coalesce(outputs('Asignacion_por_conversacion')?['body/value'], createArray()), body('Por_nombre_en_asunto')))" },
    Es_del_asignado_y_esta_abierta: { runAfter: { Asignacion: ["Succeeded"] }, metadata: meta(), type: "If",
      expression: { and: [
        { equals: ["@empty(outputs('Asignacion'))", false] },
        { equals: ["@coalesce(outputs('Asignacion')?['Estado']?['Value'], 'Asignada')", "Asignada"] },
        { equals: [`@toLower(trim(coalesce(outputs('Asignacion')?['CorreoAsignado'], '')))`, `@${REMITENTE}`] },
        { not: { equals: [`@${TEXTO}`, ""] } },
      ] },
      actions: {
        Clasificar_respuesta: { runAfter: {}, metadata: meta(), type: "OpenApiConnection",
          inputs: { parameters: { recordId: "2bcd7b94-50bc-4767-af4a-367c63fb5487",
              "item/requestv2/inputText": `@{${TEXTO}}`, "item/requestv2/inputCategories": CATEGORIAS },
            host: host("shared_commondataserviceforapps", "aibuilderpredict_customprompt"), authentication: auth } },
        Indica_tarea_terminada: { runAfter: { Clasificar_respuesta: ["Succeeded"] }, metadata: meta(), type: "If",
          expression: { and: [
            { contains: ["@toUpper(coalesce(outputs('Clasificar_respuesta')?['body/responsev2/predictionOutput/text'], ''))", "TERMINADA"] },
            { not: { contains: ["@toUpper(coalesce(outputs('Clasificar_respuesta')?['body/responsev2/predictionOutput/text'], ''))", "NO_TERMINADA"] } },
          ] },
          actions: {
            Registrar_terminada: { runAfter: {}, metadata: meta(), type: "OpenApiConnection",
              inputs: { parameters: { dataset: SITE, table: ASIG, id: "@outputs('Asignacion')?['ID']",
                  "item/Estado/Value": "Terminada",
                  "item/FechaTerminado": "@body('Leer_respuesta')?['receivedDateTime']",
                  "item/ComentarioCierre": `@{substring(${TEXTO}, 0, min(length(${TEXTO}), 2000))}` },
                host: host("shared_sharepointonline", "PatchItem"), authentication: auth } },
          },
          else: { actions: {} } },
      },
      else: { actions: {} } },
  },
};
d.connectionReferences = {
  shared_office365: { connectionName: "b8301ce9583b4ed1beba2e67ee3eabc1", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_office365", tier: "NotSpecified" },
  shared_sharepointonline: { connectionName: "d991022512f4426b83cdc04b1f790f98", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" },
  shared_commondataserviceforapps: { connectionName: "shared-commondataser-1bacdf30-1c72-417f-a776-a93c97ff6bc9", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", tier: "NotSpecified" },
};
fs.writeFileSync(out, JSON.stringify(d, null, 2));
console.log("ok");
