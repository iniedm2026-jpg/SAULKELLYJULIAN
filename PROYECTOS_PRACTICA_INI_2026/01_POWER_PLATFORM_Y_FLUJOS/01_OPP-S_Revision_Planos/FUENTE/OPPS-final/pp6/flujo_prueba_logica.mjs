// Genera OPPStmpPruebasPP6b: prueba la lógica nueva sin escribir en SharePoint.
// Lee informes reales (comentarios 103 y 104 del proyecto 161), arma los adjuntos como lo harán los flujos y
// envía 2 correos de prueba SOLO a caejaen@pancanal.com. También prueba la búsqueda del registro de trazabilidad
// (Estado con tilde) y el filtro por sello del informe de revisión con nombres de ejemplo.
import fs from "node:fs";
const base = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp6/flujos_antes/OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json", "utf8"));
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const T_PROY = "be121953-9e1f-452d-b92a-fb760c3d72aa", T_COM = "c67a28d6-724b-4def-bbcb-8f2803887b0c";
const S = ["Succeeded"], ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const sp = (op, params, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, ...params }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const correo = (asunto, adjuntos, runAfter) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { "emailMessage/To": "caejaen@pancanal.com", "emailMessage/Subject": asunto, "emailMessage/Body": "<p>Prueba técnica de adjuntos OPP-S (PP-6). No requiere acción.</p>", ...(adjuntos ? { "emailMessage/Attachments": adjuntos } : {}), "emailMessage/Importance": "Normal" }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: "shared_office365", operationId: "SendEmailV2" }, authentication: "@parameters('$authentication')" } });
const uno = { concurrency: { repetitions: 1 } };
const actions = {
  Inicializar_varInformes: { runAfter: {}, type: "InitializeVariable", inputs: { variables: [{ name: "varInformes", type: "array", value: [] }] } },
  Para_cada_comentario: { runAfter: { Inicializar_varInformes: S }, type: "Foreach", foreach: "@createArray(103, 104)", runtimeConfiguration: uno, actions: {
    Adjuntos_del_comentario: sp("GetItemAttachments", { table: T_COM, itemId: "@items('Para_cada_comentario')" }),
    Informes_del_comentario: { runAfter: { Adjuntos_del_comentario: S }, type: "Query", inputs: { from: "@coalesce(body('Adjuntos_del_comentario'), json('[]'))", where: "@or(startsWith(item()?['DisplayName'], 'Informe edición - '), startsWith(item()?['DisplayName'], 'Informe corrección - '))" } },
    Para_cada_informe: { runAfter: { Informes_del_comentario: S }, type: "Foreach", foreach: "@body('Informes_del_comentario')", runtimeConfiguration: uno, actions: {
      Contenido_informe: sp("GetAttachmentContent", { table: T_COM, itemId: "@items('Para_cada_comentario')", attachmentId: "@items('Para_cada_informe')?['Id']" }),
      Agregar_informe: { runAfter: { Contenido_informe: S }, type: "AppendToArrayVariable", inputs: { name: "varInformes", value: { Name: "@items('Para_cada_informe')?['DisplayName']", ContentBytes: "@body('Contenido_informe')", Adjunto: "@concat(items('Para_cada_comentario'), '_', items('Para_cada_informe')?['DisplayName'])", IdComentario: "@items('Para_cada_comentario')" } } },
    } },
  } },
  Resumen_informes: { runAfter: { Para_cada_comentario: ALL }, type: "Select", inputs: { from: "@variables('varInformes')", select: { Name: "@item()?['Name']", Adjunto: "@item()?['Adjunto']", Largo: "@length(string(item()?['ContentBytes']))", Tipo: "@item()?['ContentBytes']?['$content-type']" } } },
  Informes_para_correo: { runAfter: { Resumen_informes: S }, type: "Select", inputs: { from: "@variables('varInformes')", select: { Name: "@item()?['Name']", ContentBytes: "@item()?['ContentBytes']" } } },
  Correo_A_informes: correo("[PRUEBA OPP-S] A: informes de edición/corrección", "@body('Informes_para_correo')", { Informes_para_correo: S }),
  Correo_A_sin_informes: correo("[PRUEBA OPP-S] A2: respaldo sin informes (el A falló)", null, { Correo_A_informes: ["Failed", "TimedOut"] }),
  Correo_vacio: correo("[PRUEBA OPP-S] C: sin informes (lista vacía)", "@createArray()", { Correo_A_sin_informes: ALL }),
  Buscar_registro: sp("HttpRequest", { "parameters/method": "GET", "parameters/uri": "_api/web/lists/getbytitle('OPP-S trazabilidad')/items?$select=ID,Estado,CantidadAdjuntos&$filter=ProyectoID eq 161 and Estado eq 'Pendiente de aprobación posterior a rechazo' and Created ge datetime'@{formatDateTime(addMinutes('2026-11-19T19:03:50Z', -5), 'yyyy-MM-ddTHH:mm:ssZ')}'&$orderby=ID desc&$top=1", "parameters/headers": { Accept: "application/json;odata=nometadata" } }, { Correo_vacio: ALL }),
  Objetos_informes_traza: { runAfter: { Buscar_registro: ALL }, type: "Select", inputs: { from: "@variables('varInformes')", select: { Nombre: "@item()?['Name']", Adjunto: "@item()?['Adjunto']", Ruta: "", Extension: "@toLower(last(split(item()?['Name'], '.')))", Tipo: "Informe corrección", IdRepositorio: null, ModificadoRepositorio: "@utcNow()", IdComentario: "@item()?['IdComentario']", Comentario: "", CreadorComentario: "", UnidadComentario: "", AprobadoRechazado: "", ComentarioRechazado: "" } } },
  Datos_actualizar_simulado: { runAfter: { Objetos_informes_traza: S }, type: "Compose", inputs: { AdjuntosJSON: "@string(union(json(coalesce('[{\"Nombre\":\"x.svg\",\"Tipo\":\"SVG\"}]', '[]')), body('Objetos_informes_traza')))", CantidadAdjuntos: "@add(length(json('[{\"Nombre\":\"x.svg\"}]')), length(body('Objetos_informes_traza')))" } },
  Nombres_ejemplo: { runAfter: { Datos_actualizar_simulado: S }, type: "Compose", inputs: [{ DisplayName: "Informe revisión 20261119-140533 - a.pdf" }, { DisplayName: "Informe revisión 20261119-135959 - b.pdf" }, { DisplayName: "Informe edición 20261119-141000 - c.pdf" }, { DisplayName: "SP500_Consolidado.pdf" }, { DisplayName: "Informe revisión 20261120-080000 - d.docx" }] },
  Filtro_revision: { runAfter: { Nombres_ejemplo: S }, type: "Query", inputs: { from: "@outputs('Nombres_ejemplo')", where: "@and(startsWith(item()?['DisplayName'], 'Informe revisión '), greaterOrEquals(item()?['DisplayName'], concat('Informe revisión ', formatDateTime(convertFromUtc(addMinutes('2026-11-19T19:30:00Z', -30), 'SA Pacific Standard Time'), 'yyyyMMdd-HHmmss'))))" } },
  Adjuntos_proyecto: sp("GetItemAttachments", { table: T_PROY, itemId: 161 }, { Filtro_revision: S }),
  Contenido_consolidado: sp("GetAttachmentContent", { table: T_PROY, itemId: 161, attachmentId: "@first(body('Adjuntos_proyecto'))?['Id']" }, { Adjuntos_proyecto: S }),
  Adjunto_documento_final: { runAfter: { Contenido_consolidado: S }, type: "Compose", inputs: { Name: "@first(body('Adjuntos_proyecto'))?['DisplayName']", ContentBytes: "@body('Contenido_consolidado')" } },
  Adjuntos_correo_revision: { runAfter: { Adjunto_documento_final: S }, type: "Compose", inputs: "@union(createArray(outputs('Adjunto_documento_final')), take(body('Informes_para_correo'), 1))" },
  Correo_B_revision: correo("[PRUEBA OPP-S] B: documento + informe de revisión", "@outputs('Adjuntos_correo_revision')", { Adjuntos_correo_revision: S }),
};
const def = { ...base.definition, triggers: { manual: { type: "Request", kind: "Button", inputs: { schema: { type: "object", properties: {}, required: [] } } } }, actions };
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp6/flujos_nuevos/OPPStmpPruebasPP6b.json", JSON.stringify({ definition: def, connectionReferences: base.connectionReferences }, null, 2));
console.log("ok");
