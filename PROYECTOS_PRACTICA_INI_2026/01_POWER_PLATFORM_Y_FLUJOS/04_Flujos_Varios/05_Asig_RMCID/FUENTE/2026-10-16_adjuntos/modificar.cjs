const fs = require("fs"), crypto = require("crypto");
const [src, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(src, "utf8"));
const fe = d.definition.actions.Condition.actions.For_each.actions;
const send = fe["Send_an_email_(V2)"];
const p = send.inputs.parameters;
const conn = send.inputs.host.connectionName;
const id = () => ({ operationMetadataId: crypto.randomUUID() });
fe.Filtrar_adjuntos_correo_original = {
  runAfter: { Create_item: ["Succeeded"] }, metadata: id(), type: "Query",
  inputs: { from: "@coalesce(body('Send_an_HTTP_request_1')?['value'], createArray())", where: "@equals(item()?['@odata.type'], '#microsoft.graph.fileAttachment')" },
};
fe.Adjuntos_correo_asignacion = {
  runAfter: { Filtrar_adjuntos_correo_original: ["Succeeded"] }, metadata: id(), type: "Select",
  inputs: { from: "@body('Filtrar_adjuntos_correo_original')", select: {
    "@@odata.type": "#microsoft.graph.fileAttachment",
    name: "@item()?['name']", contentType: "@item()?['contentType']", contentBytes: "@item()?['contentBytes']",
    isInline: "@item()?['isInline']", contentId: "@item()?['contentId']" } },
};
fe.Correo_asignacion_con_adjuntos = {
  runAfter: { Adjuntos_correo_asignacion: ["Succeeded"] }, metadata: id(), type: "Compose",
  inputs: { message: {
    subject: p["emailMessage/Subject"],
    body: { contentType: "HTML", content: p["emailMessage/Body"] },
    toRecipients: [ { emailAddress: { address: "@{items('For_each')?['Asignado_mail']}" } }, { emailAddress: { address: "caejaen@pancanal.com" } } ],
    importance: "normal",
    attachments: "@body('Adjuntos_correo_asignacion')" }, saveToSentItems: true },
};
fe.Enviar_correo_asignacion_con_adjuntos = {
  runAfter: { Correo_asignacion_con_adjuntos: ["Succeeded"] }, metadata: id(), type: "OpenApiConnection",
  inputs: { parameters: { Uri: "https://graph.microsoft.com/v1.0/me/sendMail", Method: "POST", Body: "@{string(outputs('Correo_asignacion_con_adjuntos'))}", ContentType: "application/json" },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: conn, operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" },
};
// Respaldo: si el envío con imágenes falla, se envía el correo como hasta ahora
send.runAfter = { Create_item: ["Succeeded"], Enviar_correo_asignacion_con_adjuntos: ["Failed", "TimedOut", "Skipped"] };
fs.writeFileSync(out, JSON.stringify(d, null, 2));
