// Genera OPPStmpPruebasPP6 (solo lectura) para el proyecto 161: comentarios + adjuntos, adjuntos del proyecto, registros de trazabilidad.
import fs from "node:fs";
const base = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp6/flujos_antes/OPPSinformeAdjunto__fdc1695e-8c22-4661-9328-c76859ba50e1.json", "utf8"));
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const http = (uri, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" }, authentication: "@parameters('$authentication')" } });
const ok = n => ({ [n]: ["Succeeded", "Failed"] });
const actions = {
  Proyecto: http("_api/web/lists(guid'be121953-9e1f-452d-b92a-fb760c3d72aa')/items(161)?$select=ID,No,Estado,Comentarios/Id&$expand=Comentarios"),
  Comentarios: http("_api/web/lists(guid'c67a28d6-724b-4def-bbcb-8f2803887b0c')/items?$select=ID,AprobadoRechazado,EstadoAnterior,Created,Modified,AttachmentFiles&$expand=AttachmentFiles&$filter=ID ge 95&$top=50", ok("Proyecto")),
  Adjuntos_proyecto: http("_api/web/lists(guid'be121953-9e1f-452d-b92a-fb760c3d72aa')/items(161)/AttachmentFiles", ok("Comentarios")),
  Trazabilidad: http("_api/web/lists/getbytitle('OPP-S trazabilidad')/items?$select=ID,Estado,Created,FechaCambio,CantidadAdjuntos,AdjuntosJSON&$filter=ProyectoID eq 161&$top=50", ok("Adjuntos_proyecto")),
  Largo_informe_edicion: http("_api/web/GetFileByServerRelativePath(decodedurl='/sites/OPPS/Lists/OPPScomentarios/Attachments/@{last(body('Comentarios')?['value'])?['ID']}/@{first(last(body('Comentarios')?['value'])?['AttachmentFiles'])?['FileName']}')?$select=Name,Length", ok("Trazabilidad")),
  Contenido_informe_edicion: http("_api/web/GetFileByServerRelativePath(decodedurl='/sites/OPPS/Lists/OPPScomentarios/Attachments/@{last(body('Comentarios')?['value'])?['ID']}/@{first(last(body('Comentarios')?['value'])?['AttachmentFiles'])?['FileName']}')/$value", ok("Largo_informe_edicion")),
  Inicio_contenido: { runAfter: ok("Contenido_informe_edicion"), type: "Compose", inputs: "@substring(string(body('Contenido_informe_edicion')?['$content']), 0, 40)" },
};
const def = { ...base.definition, triggers: { manual: { type: "Request", kind: "Button", inputs: { schema: { type: "object", properties: {}, required: [] } } } }, actions };
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp6/flujos_nuevos/OPPStmpPruebasPP6.json", JSON.stringify({ definition: def, connectionReferences: base.connectionReferences }, null, 2));
console.log("ok");
