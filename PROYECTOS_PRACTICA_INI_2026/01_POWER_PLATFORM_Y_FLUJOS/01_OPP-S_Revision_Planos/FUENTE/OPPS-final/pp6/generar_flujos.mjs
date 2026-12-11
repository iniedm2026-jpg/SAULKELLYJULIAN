// PP-6: genera las definiciones nuevas de OPPSinformeAdjunto, OPPSfinalizarRevisión y OPPSconsolidadoPDF
// a partir del respaldo de hoy (pp6/flujos_antes). Solo agrega acciones; las existentes se mantienen.
import fs from "node:fs";
const A = "D:/ClaudeTemp/OPPS-final/pp6/flujos_antes";
const OUT = "D:/ClaudeTemp/OPPS-final/pp6/flujos_nuevos";
const load = pre => { const f = fs.readdirSync(A).find(x => x.startsWith(pre + "__")); return JSON.parse(fs.readFileSync(`${A}/${f}`, "utf8")); };
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const T_PROY = "be121953-9e1f-452d-b92a-fb760c3d72aa", T_COM = "c67a28d6-724b-4def-bbcb-8f2803887b0c";
const S = ["Succeeded"], ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const sp = (op, params, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, ...params }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const http = (method, uri, runAfter = {}, body) => sp("HttpRequest", {
  "parameters/method": method, "parameters/uri": uri,
  "parameters/headers": method === "GET" ? { Accept: "application/json;odata=nometadata" } : { Accept: "application/json;odata=nometadata", "Content-Type": "application/json;odata=nometadata", "IF-MATCH": "*", "X-HTTP-Method": "MERGE" },
  ...(body ? { "parameters/body": body } : {}),
}, runAfter);
const uno = { concurrency: { repetitions: 1 } };
const copia = o => JSON.parse(JSON.stringify(o));
const guardar = (nombre, f) => fs.writeFileSync(`${OUT}/${nombre}.json`, JSON.stringify({ displayName: f.displayName, definition: f.definition, connectionReferences: f.connectionReferences }, null, 2));

// ---------- OPPSinformeAdjunto: guarda también el informe en los adjuntos del proyecto y responde después de guardarlo ----------
{
  const f = load("OPPSinformeAdjunto"); const a = f.definition.actions;
  const idProy = "@int(trim(coalesce(triggerBody()?['text_2'], '0')))";
  a.Datos_informe.runAfter = {};
  a.Datos_informe.inputs.selloProyecto = "@formatDateTime(convertFromUtc(utcNow(), 'SA Pacific Standard Time'), 'yyyyMMdd-HHmmss')";
  a.Obtener_proyecto = sp("GetItem", { table: T_PROY, id: idProy }, { Datos_informe: S });
  // Paso del informe: revisión; corrección si el proyecto está en "Comentarios rechazados"; si no, edición.
  a.Etiqueta = { runAfter: { Obtener_proyecto: ["Succeeded", "Failed"] }, type: "Compose",
    inputs: "@if(equals(outputs('Datos_informe')?['tipo'], 'revision'), 'revisión', if(equals(coalesce(outputs('Obtener_proyecto')?['body/Estado/Value'], ''), 'Comentarios rechazados'), 'corrección', 'edición'))" };
  a.Adjuntar_al_proyecto = sp("CreateAttachment", { table: T_PROY, itemId: idProy,
    displayName: "@concat('Informe ', outputs('Etiqueta'), ' ', outputs('Datos_informe')?['selloProyecto'], ' - ', triggerBody()?['file']?['name'])",
    body: "@triggerBody()?['file']?['contentBytes']" }, { Etiqueta: S });
  a.Responder_a_la_app.runAfter = { Adjuntar_al_proyecto: ALL };
  a.Inicializar_idComentario.runAfter = { Responder_a_la_app: S };
  a.Es_revision.else.actions.Se_encontro_comentario.actions.Agregar_informe_edicion.inputs.parameters.displayName =
    "@concat('Informe ', outputs('Etiqueta'), ' - ', triggerBody()?['file']?['name'])";
  guardar("OPPSinformeAdjunto", f);
}

// ---------- OPPSfinalizarRevisión: informes de la vuelta (comentarios sin revisar) en el correo y en la trazabilidad ----------
{
  const f = load("OPPSfinalizarRevisión"); const a = f.definition.actions;
  a.Inicializar_varInformes = { runAfter: { Get_item: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varInformes", type: "array", value: [] }] } };
  a.Inicializar_varRegTraza = { runAfter: { Inicializar_varInformes: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varRegTraza", type: "integer", value: 0 }] } };
  a.Condition.runAfter = { Inicializar_varRegTraza: S };
  const rama = (acts, s, etiqueta, estado, correo, ultimo) => {
    const n = x => x + s;
    // Espera a que OPPSinformeAdjunto termine de adjuntar el informe de la última edición (tarda ~25 s).
    acts[n("Esperar_informes")] = { runAfter: { [ultimo]: S }, type: "Wait", inputs: { interval: { count: 1, unit: "Minute" } } };
    acts[n("Recopilar_informes")] = { runAfter: { [n("Esperar_informes")]: S }, type: "Scope", actions: {
      [n("Proyecto_comentarios")]: http("GET", `_api/web/lists(guid'${T_PROY}')/items(@{outputs('Get_item')?['body/ID']})?$select=ID,Comentarios/Id&$expand=Comentarios`),
      [n("Ids_comentarios")]: { runAfter: { [n("Proyecto_comentarios")]: S }, type: "Select",
        inputs: { from: `@coalesce(body('${n("Proyecto_comentarios")}')?['Comentarios'], json('[]'))`, select: "@int(coalesce(item()?['Id'], 0))" } },
      [n("Comentarios_proyecto")]: http("GET", `_api/web/lists(guid'${T_COM}')/items?$select=ID,AprobadoRechazado&$top=5000&$filter=ID ge @{min(union(createArray(2147483647), body('${n("Ids_comentarios")}')))} and ID le @{max(union(createArray(-1), body('${n("Ids_comentarios")}')))}`, { [n("Ids_comentarios")]: S }),
      [n("Comentarios_sin_revisar")]: { runAfter: { [n("Comentarios_proyecto")]: S }, type: "Query",
        inputs: { from: `@coalesce(body('${n("Comentarios_proyecto")}')?['value'], json('[]'))`, where: `@and(contains(body('${n("Ids_comentarios")}'), item()?['ID']), empty(coalesce(item()?['AprobadoRechazado'], '')))` } },
      [n("Para_cada_comentario_sin_revisar")]: { runAfter: { [n("Comentarios_sin_revisar")]: S }, type: "Foreach", foreach: `@body('${n("Comentarios_sin_revisar")}')`, runtimeConfiguration: uno, actions: {
        [n("Adjuntos_del_comentario")]: sp("GetItemAttachments", { table: T_COM, itemId: `@items('${n("Para_cada_comentario_sin_revisar")}')?['ID']` }),
        [n("Informes_del_comentario")]: { runAfter: { [n("Adjuntos_del_comentario")]: S }, type: "Query",
          inputs: { from: `@coalesce(body('${n("Adjuntos_del_comentario")}'), json('[]'))`, where: "@or(startsWith(item()?['DisplayName'], 'Informe edición - '), startsWith(item()?['DisplayName'], 'Informe corrección - '))" } },
        [n("Para_cada_informe")]: { runAfter: { [n("Informes_del_comentario")]: S }, type: "Foreach", foreach: `@body('${n("Informes_del_comentario")}')`, runtimeConfiguration: uno, actions: {
          [n("Contenido_informe")]: sp("GetAttachmentContent", { table: T_COM, itemId: `@items('${n("Para_cada_comentario_sin_revisar")}')?['ID']`, attachmentId: `@items('${n("Para_cada_informe")}')?['Id']` }),
          [n("Agregar_informe")]: { runAfter: { [n("Contenido_informe")]: S }, type: "AppendToArrayVariable", inputs: { name: "varInformes", value: {
            Name: `@items('${n("Para_cada_informe")}')?['DisplayName']`,
            ContentBytes: `@body('${n("Contenido_informe")}')`,
            Adjunto: `@concat(items('${n("Para_cada_comentario_sin_revisar")}')?['ID'], '_', items('${n("Para_cada_informe")}')?['DisplayName'])`,
            IdComentario: `@items('${n("Para_cada_comentario_sin_revisar")}')?['ID']`,
          } } },
        } },
      } },
    } };
    acts[n("Informes_para_correo")] = { runAfter: { [n("Recopilar_informes")]: ALL }, type: "Select",
      inputs: { from: "@variables('varInformes')", select: { Name: "@item()?['Name']", ContentBytes: "@item()?['ContentBytes']" } } };
    const original = copia(acts[correo]);
    acts[correo].runAfter = { [n("Informes_para_correo")]: S };
    acts[correo].inputs.parameters["emailMessage/Attachments"] = `@body('${n("Informes_para_correo")}')`;
    // Si el correo con informes falla (p. ej. por tamaño), sale el mismo correo de siempre sin ellos.
    acts[n("Correo_sin_informes")] = { ...original, runAfter: { [correo]: ["Failed", "TimedOut"] } };
    // Los informes también quedan en el registro de trazabilidad de este paso (como el PDF consolidado).
    acts[n("Hay_informes")] = { runAfter: { [n("Correo_sin_informes")]: ALL }, type: "If",
      expression: { and: [{ greater: ["@length(variables('varInformes'))", 0] }] }, actions: {
        [n("Hasta_registro_trazabilidad")]: { runAfter: {}, type: "Until", expression: "@greater(variables('varRegTraza'), 0)", limit: { count: 20, timeout: "PT30M" }, actions: {
          [n("Esperar_registro")]: { runAfter: {}, type: "Wait", inputs: { interval: { count: 1, unit: "Minute" } } },
          [n("Buscar_registro_trazabilidad")]: http("GET", `_api/web/lists/getbytitle('OPP-S trazabilidad')/items?$select=ID,AdjuntosJSON,CantidadAdjuntos&$filter=ProyectoID eq @{outputs('Get_item')?['body/ID']} and Estado eq '${estado}' and Created ge datetime'@{formatDateTime(addMinutes(trigger()?['startTime'], -5), 'yyyy-MM-ddTHH:mm:ssZ')}'&$orderby=ID desc&$top=1`, { [n("Esperar_registro")]: S }),
          [n("Guardar_id_registro")]: { runAfter: { [n("Buscar_registro_trazabilidad")]: S }, type: "SetVariable", inputs: { name: "varRegTraza",
            value: `@if(and(greater(length(coalesce(body('${n("Buscar_registro_trazabilidad")}')?['value'], json('[]'))), 0), not(empty(first(coalesce(body('${n("Buscar_registro_trazabilidad")}')?['value'], json('[]')))?['AdjuntosJSON']))), first(body('${n("Buscar_registro_trazabilidad")}')?['value'])?['ID'], 0)` } },
        } },
        [n("Registro_encontrado")]: { runAfter: { [n("Hasta_registro_trazabilidad")]: ["Succeeded", "Failed", "TimedOut"] }, type: "If",
          expression: { and: [{ greater: ["@variables('varRegTraza')", 0] }] }, actions: {
            [n("Para_cada_informe_traza")]: { runAfter: {}, type: "Foreach", foreach: "@variables('varInformes')", runtimeConfiguration: uno, actions: {
              [n("Adjuntar_informe_traza")]: sp("CreateAttachment", { table: "OPP-S trazabilidad", itemId: "@variables('varRegTraza')", displayName: `@items('${n("Para_cada_informe_traza")}')?['Adjunto']`, body: `@items('${n("Para_cada_informe_traza")}')?['ContentBytes']` }),
            } },
            [n("Objetos_informes_traza")]: { runAfter: { [n("Para_cada_informe_traza")]: ["Succeeded", "Failed"] }, type: "Select", inputs: { from: "@variables('varInformes')", select: {
              Nombre: "@item()?['Name']", Adjunto: "@item()?['Adjunto']", Ruta: "", Extension: "@toLower(last(split(item()?['Name'], '.')))",
              Tipo: `Informe ${etiqueta}`, IdRepositorio: null, ModificadoRepositorio: "@utcNow()", IdComentario: "@item()?['IdComentario']",
              Comentario: "", CreadorComentario: "", UnidadComentario: "", AprobadoRechazado: "", ComentarioRechazado: "" } } },
            [n("Datos_actualizar_trazabilidad")]: { runAfter: { [n("Objetos_informes_traza")]: S }, type: "Compose", inputs: {
              AdjuntosJSON: `@string(union(json(coalesce(first(body('${n("Buscar_registro_trazabilidad")}')?['value'])?['AdjuntosJSON'], '[]')), body('${n("Objetos_informes_traza")}')))`,
              CantidadAdjuntos: `@add(length(json(coalesce(first(body('${n("Buscar_registro_trazabilidad")}')?['value'])?['AdjuntosJSON'], '[]'))), length(body('${n("Objetos_informes_traza")}')))` } },
            [n("Actualizar_registro_trazabilidad")]: http("POST", "_api/web/lists/getbytitle('OPP-S trazabilidad')/items(@{variables('varRegTraza')})", { [n("Datos_actualizar_trazabilidad")]: S }, `@string(outputs('${n("Datos_actualizar_trazabilidad")}'))`),
          } },
      } };
  };
  rama(a.Condition.actions, "", "corrección", "Pendiente de aprobación posterior a rechazo", "Send_an_email_(V2)", "Get_item_EncargadoINI");
  rama(a.Condition.else.actions, "_1", "edición", "Pendiente aprobación", "Send_an_email_(V2)_1", "Get_item_EncargadoINI_1");
  guardar("OPPSfinalizarRevisión", f);
}

// ---------- OPPSconsolidadoPDF: el informe de la revisión va en el correo (con el PDF) y en la trazabilidad ----------
{
  const f = load("OPPSconsolidadoPDF"); const a = f.definition.actions;
  a.Inicializar_varInformesRev = { runAfter: { Inicializar_varRegTraza: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varInformesRev", type: "array", value: [] }] } };
  a.Esperar_propiedades.runAfter = { Inicializar_varInformesRev: S };
  // Informe de esta revisión: adjunto del proyecto "Informe revisión <sello>" de los 30 min previos al documento.
  a.Informes_revision = { runAfter: { Motivos_rechazo: S }, type: "Query", inputs: {
    from: "@coalesce(body('Adjuntos_del_proyecto'), json('[]'))",
    where: "@and(startsWith(item()?['DisplayName'], 'Informe revisión '), greaterOrEquals(item()?['DisplayName'], concat('Informe revisión ', formatDateTime(convertFromUtc(addMinutes(triggerBody()?['Created'], -30), 'SA Pacific Standard Time'), 'yyyyMMdd-HHmmss'))))" } };
  a.Para_cada_informe_revision = { runAfter: { Informes_revision: S }, type: "Foreach", foreach: "@body('Informes_revision')", runtimeConfiguration: uno, actions: {
    Contenido_informe_revision: sp("GetAttachmentContent", { table: T_PROY, itemId: "@outputs('Obtener_propiedades_html')?['body/ProyectoId/Id']", attachmentId: "@items('Para_cada_informe_revision')?['Id']" }),
    Agregar_informe_revision: { runAfter: { Contenido_informe_revision: S }, type: "AppendToArrayVariable", inputs: { name: "varInformesRev", value: {
      Name: "@items('Para_cada_informe_revision')?['DisplayName']", ContentBytes: "@body('Contenido_informe_revision')" } } },
  } };
  a.Adjunto_documento_final = { runAfter: { Motivos_rechazo: S, Para_cada_informe_revision: ALL }, type: "Compose",
    inputs: { Name: "@outputs('Documento_final')?['Nombre']", ContentBytes: "@outputs('Documento_final')?['Contenido']" } };
  a.Adjuntos_correo_revision = { runAfter: { Adjunto_documento_final: S }, type: "Compose", inputs: "@union(createArray(outputs('Adjunto_documento_final')), variables('varInformesRev'))" };
  a.Condicion_tipo_correo.runAfter = { Adjuntos_correo_revision: S };
  const c = a.Condicion_tipo_correo;
  for (const [cont, nom] of [[c.actions, "Enviar_correo_rechazo"], [c.else.actions, "Enviar_correo_consolidado"]]) {
    const orig = copia(cont[nom]);
    cont[nom].inputs.parameters["emailMessage/Attachments"] = "@outputs('Adjuntos_correo_revision')";
    cont[nom + "_sin_informe"] = { ...orig, runAfter: { [nom]: ["Failed", "TimedOut"] } };
  }
  const r = a.Condicion_registro_encontrado.actions;
  r.Adjuntar_informes_revision_traza = { runAfter: { Objeto_adjunto_trazabilidad: S }, type: "Foreach", foreach: "@variables('varInformesRev')", runtimeConfiguration: uno, actions: {
    Adjuntar_informe_revision_traza: sp("CreateAttachment", { table: "OPP-S trazabilidad", itemId: "@variables('varRegTraza')", displayName: "@items('Adjuntar_informes_revision_traza')?['Name']", body: "@items('Adjuntar_informes_revision_traza')?['ContentBytes']" }),
  } };
  r.Objetos_informes_revision_traza = { runAfter: { Adjuntar_informes_revision_traza: ["Succeeded", "Failed"] }, type: "Select", inputs: { from: "@variables('varInformesRev')", select: {
    Nombre: "@item()?['Name']", Adjunto: "@item()?['Name']", Ruta: "", Extension: "@toLower(last(split(item()?['Name'], '.')))",
    Tipo: "Informe revisión", IdRepositorio: null, ModificadoRepositorio: "@utcNow()", IdComentario: null,
    Comentario: "", CreadorComentario: "", UnidadComentario: "", AprobadoRechazado: "", ComentarioRechazado: "" } } };
  r.Datos_actualizar_trazabilidad.runAfter = { Objetos_informes_revision_traza: S };
  r.Datos_actualizar_trazabilidad.inputs = {
    AdjuntosJSON: "@string(union(json(coalesce(first(body('Buscar_registro_trazabilidad')?['value'])?['AdjuntosJSON'], '[]')), createArray(outputs('Objeto_adjunto_trazabilidad')), body('Objetos_informes_revision_traza')))",
    CantidadAdjuntos: "@add(length(json(coalesce(first(body('Buscar_registro_trazabilidad')?['value'])?['AdjuntosJSON'], '[]'))), add(1, length(body('Objetos_informes_revision_traza'))))",
  };
  guardar("OPPSconsolidadoPDF", f);
}
console.log("ok");
