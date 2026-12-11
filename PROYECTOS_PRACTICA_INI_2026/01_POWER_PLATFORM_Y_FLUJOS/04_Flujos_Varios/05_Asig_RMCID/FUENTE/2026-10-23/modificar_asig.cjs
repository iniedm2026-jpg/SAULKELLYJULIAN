// Asig_RMCID: corre solo con el primer correo de cada conversación y guarda las conversaciones en Asignaciones_RMCID.
const fs = require("fs"), crypto = require("crypto");
const [src, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(src, "utf8"));
const def = d.definition;
const meta = () => ({ operationMetadataId: crypto.randomUUID() });
const SITE = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const ASIG = "c2cb02c7-4a40-4041-9a81-964d167df14f";
const auth = "@parameters('$authentication')";
const graph = (method, uri, body, runAfter) => ({ runAfter, metadata: meta(), type: "OpenApiConnection",
  inputs: { parameters: Object.assign({ Uri: uri, Method: method, ContentType: "application/json" }, body ? { Body: body } : {}),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: "shared_office365", operationId: "HttpRequest" }, authentication: auth } });
const sharepoint = (op, params, runAfter) => ({ runAfter, metadata: meta(), type: "OpenApiConnection",
  inputs: { parameters: Object.assign({ dataset: SITE, table: ASIG }, params),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: auth } });

// 1. Disparador: sin el filtro por prefijo del asunto (RE:/RV:/FW:...).
const trig = def.triggers["When_a_new_email_arrives_(V3)"];
delete trig.conditions;

// 2. Solo el primer correo de la conversación.
const A = def.actions;
const primero = Object.keys(A).find(k => A[k].runAfter && "Initialize_variable_varPersonaId" in A[k].runAfter);
if (primero !== "Send_an_HTTP_request") throw new Error("Orden inesperado: " + primero);
A.Mensajes_misma_conversacion = graph("GET",
  "https://graph.microsoft.com/v1.0/me/messages?$filter=conversationId eq '@{triggerBody()?['conversationId']}'&$select=id,subject,receivedDateTime&$top=50",
  null, { Initialize_variable_varPersonaId: ["Succeeded"] });
A.Asignacion_misma_conversacion = sharepoint("GetItems",
  { $filter: "ConversacionOrigen eq '@{triggerBody()?['conversationId']}'", $top: 5 },
  { Mensajes_misma_conversacion: ["Succeeded", "Failed"] });
A.Otros_mensajes_conversacion = { runAfter: { Asignacion_misma_conversacion: ["Succeeded", "Failed"] }, metadata: meta(), type: "Query",
  inputs: { from: "@coalesce(body('Mensajes_misma_conversacion')?['value'], createArray())", where: "@not(equals(item()?['id'], triggerBody()?['id']))" } };
A.Es_primer_correo_de_la_conversacion = { runAfter: { Otros_mensajes_conversacion: ["Succeeded"] }, metadata: meta(), type: "If",
  expression: { and: [
    { equals: ["@length(body('Otros_mensajes_conversacion'))", 0] },
    { equals: ["@length(coalesce(outputs('Asignacion_misma_conversacion')?['body/value'], createArray()))", 0] },
  ] },
  actions: {},
  else: { actions: {
    Motivo_omision: { runAfter: {}, metadata: meta(), type: "Compose",
      inputs: "@concat('No se procesa: la conversación ya existía (', string(length(body('Otros_mensajes_conversacion'))), ' correo(s) previo(s), ', string(length(coalesce(outputs('Asignacion_misma_conversacion')?['body/value'], createArray()))), ' asignación(es) registrada(s)).')" },
    Terminar_sin_procesar: { runAfter: { Motivo_omision: ["Succeeded"] }, metadata: meta(), type: "Terminate", inputs: { runStatus: "Succeeded" } },
  } } };
A.Send_an_HTTP_request.runAfter = { Es_primer_correo_de_la_conversacion: ["Succeeded"] };

// 3. Registro de la asignación con estado y conversaciones.
const fe = A.Condition.actions.For_each.actions;
Object.assign(fe.Create_item.inputs.parameters, {
  "item/Estado/Value": "Asignada",
  "item/CorreoAsignado": "@items('For_each')?['Asignado_mail']",
  "item/ConversacionOrigen": "@triggerBody()?['conversationId']",
});

// 4. Envío como borrador + envío, para conocer la conversación del correo de asignación.
const conn = fe.Enviar_correo_asignacion_con_adjuntos.inputs.host.connectionName;
delete fe.Enviar_correo_asignacion_con_adjuntos;
fe.Crear_borrador_asignacion = graph("POST", "https://graph.microsoft.com/v1.0/me/messages",
  "@{string(outputs('Correo_asignacion_con_adjuntos')?['message'])}", { Correo_asignacion_con_adjuntos: ["Succeeded"] });
fe.Crear_borrador_asignacion.inputs.host.connectionName = conn;
fe.Enviar_borrador_asignacion = graph("POST", "https://graph.microsoft.com/v1.0/me/messages/@{body('Crear_borrador_asignacion')?['id']}/send",
  null, { Crear_borrador_asignacion: ["Succeeded"] });
fe.Enviar_borrador_asignacion.inputs.host.connectionName = conn;
fe.Guardar_conversacion_asignacion = { runAfter: { Enviar_borrador_asignacion: ["Succeeded"] }, metadata: meta(), type: "OpenApiConnection",
  inputs: { parameters: { dataset: SITE, table: ASIG, id: "@outputs('Create_item')?['body/ID']",
      "item/ConversacionAsignacion": "@body('Crear_borrador_asignacion')?['conversationId']" },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "PatchItem" }, authentication: auth } };
fe["Send_an_email_(V2)"].runAfter = { Create_item: ["Succeeded"], Enviar_borrador_asignacion: ["Failed", "TimedOut", "Skipped"] };

fs.writeFileSync(out, JSON.stringify(d, null, 2));
console.log("ok");
