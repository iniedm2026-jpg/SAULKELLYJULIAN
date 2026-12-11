// PP-8: corrige qué informes van en cada paso (correo + trazabilidad), a partir del respaldo de hoy (pp8/flujos_antes).
// 1) OPPSfinalizarRevisión: los comentarios de la vuelta se toman AL FINALIZAR (antes de cambiar el estado), no después
//    del minuto de espera; si el revisor revisaba dentro de ese minuto, el informe de edición/corrección se perdía.
// 2) OPPSconsolidadoPDF: el informe de revisión es solo el de ESTA revisión: posterior al HTML de la revisión anterior
//    del mismo proyecto (antes: cualquiera de los últimos 30 min) y no posterior a 1 min después del HTML actual.
// No se toca ninguna otra acción.
import fs from "node:fs";
const A = "D:/ClaudeTemp/OPPS-final/pp8/flujos_antes";
const OUT = "D:/ClaudeTemp/OPPS-final/pp8/flujos_nuevos";
fs.mkdirSync(OUT, { recursive: true });
const load = pre => { const f = fs.readdirSync(A).find(x => x.startsWith(pre + "__")); return JSON.parse(fs.readFileSync(`${A}/${f}`, "utf8")); };
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const T_PROY = "be121953-9e1f-452d-b92a-fb760c3d72aa", T_COM = "c67a28d6-724b-4def-bbcb-8f2803887b0c", T_FIN = "3c81d773-0665-4319-a183-aeea95ed40b2";
const S = ["Succeeded"], ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const sp = (op, params, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, ...params }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const get = (uri, runAfter = {}) => sp("HttpRequest", { "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const guardar = (nombre, f) => fs.writeFileSync(`${OUT}/${nombre}.json`, JSON.stringify({ displayName: f.displayName, definition: f.definition, connectionReferences: f.connectionReferences }, null, 2));
const cambiar = (obj, campo, antes, despues) => {
  if (!obj[campo].includes(antes)) throw new Error(`no encontrado: ${antes}`);
  obj[campo] = obj[campo].replace(antes, despues);
};

// ---------- 1) OPPSfinalizarRevisión ----------
{
  const f = load("OPPSfinalizarRevisión"); const a = f.definition.actions;
  a.Inicializar_varIdsRonda = { runAfter: { Inicializar_varRegTraza: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varIdsRonda", type: "array", value: [] }] } };
  // Comentarios sin revisar en el momento de finalizar (el revisor todavía no puede revisar: el estado cambia después).
  a.Comentarios_al_finalizar = {
    runAfter: { Inicializar_varIdsRonda: S }, type: "Scope",
    actions: {
      Proyecto_comentarios_al_finalizar: get(`_api/web/lists(guid'${T_PROY}')/items(@{outputs('Get_item')?['body/ID']})?$select=ID,Comentarios/Id&$expand=Comentarios`),
      Ids_comentarios_al_finalizar: { runAfter: { Proyecto_comentarios_al_finalizar: S }, type: "Select", inputs: { from: "@coalesce(body('Proyecto_comentarios_al_finalizar')?['Comentarios'], json('[]'))", select: "@int(coalesce(item()?['Id'], 0))" } },
      Estado_comentarios_al_finalizar: get(`_api/web/lists(guid'${T_COM}')/items?$select=ID,AprobadoRechazado&$top=5000&$filter=ID ge @{min(union(createArray(2147483647), body('Ids_comentarios_al_finalizar')))} and ID le @{max(union(createArray(-1), body('Ids_comentarios_al_finalizar')))}`, { Ids_comentarios_al_finalizar: S }),
      Pendientes_al_finalizar: { runAfter: { Estado_comentarios_al_finalizar: S }, type: "Query", inputs: { from: "@coalesce(body('Estado_comentarios_al_finalizar')?['value'], json('[]'))", where: "@and(contains(body('Ids_comentarios_al_finalizar'), item()?['ID']), empty(coalesce(item()?['AprobadoRechazado'], '')))" } },
      Ids_pendientes_al_finalizar: { runAfter: { Pendientes_al_finalizar: S }, type: "Select", inputs: { from: "@body('Pendientes_al_finalizar')", select: "@int(item()?['ID'])" } },
      Guardar_varIdsRonda: { runAfter: { Ids_pendientes_al_finalizar: S }, type: "SetVariable", inputs: { name: "varIdsRonda", value: "@body('Ids_pendientes_al_finalizar')" } },
    },
  };
  // Si esa consulta fallara, el flujo sigue como antes (solo con los comentarios todavía sin revisar).
  a.Condition.runAfter = { Comentarios_al_finalizar: ALL };
  for (const [ramas, suf] of [[a.Condition.actions, ""], [a.Condition.else.actions, "_1"]]) {
    const q = ramas[`Recopilar_informes${suf}`].actions[`Comentarios_sin_revisar${suf}`].inputs;
    const antes = `@and(contains(body('Ids_comentarios${suf}'), item()?['ID']), empty(coalesce(item()?['AprobadoRechazado'], '')))`;
    if (q.where !== antes) throw new Error("where distinto en rama " + suf + ": " + q.where);
    q.where = `@and(contains(body('Ids_comentarios${suf}'), item()?['ID']), or(contains(variables('varIdsRonda'), item()?['ID']), empty(coalesce(item()?['AprobadoRechazado'], ''))))`;
    // El registro de trazabilidad de esta vuelta se crea después de este flujo: margen de 1 min (antes 5) para no
    // tomar el registro de una vuelta anterior con el mismo estado.
    const b = ramas[`Hay_informes${suf}`].actions[`Hasta_registro_trazabilidad${suf}`].actions[`Buscar_registro_trazabilidad${suf}`].inputs.parameters;
    cambiar(b, "parameters/uri", "addMinutes(trigger()?['startTime'], -5)", "addMinutes(trigger()?['startTime'], -1)");
  }
  guardar("OPPSfinalizarRevisión", f);
}

// ---------- 2) OPPSconsolidadoPDF ----------
{
  const f = load("OPPSconsolidadoPDF"); const a = f.definition.actions;
  const sello = t => `formatDateTime(convertFromUtc(${t}, 'SA Pacific Standard Time'), 'yyyyMMdd-HHmmss')`;
  const sello30 = sello("addMinutes(triggerBody()?['Created'], -30)");
  a.Inicializar_varSelloMinRev = { runAfter: { Inicializar_varInformesRev: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varSelloMinRev", type: "string", value: `@{${sello30}}` }] } };
  a.Esperar_propiedades.runAfter = { Inicializar_varSelloMinRev: S };
  // HTML de la revisión anterior del mismo proyecto (Rechazo o Consolidado, ID menor que el actual).
  a.Buscar_revision_anterior = {
    runAfter: { Motivos_rechazo: S }, type: "Scope",
    actions: {
      Html_anteriores_del_proyecto: get(`_api/web/lists(guid'${T_FIN}')/items?$select=ID,Created,FileLeafRef&$filter=ProyectoIdId eq @{outputs('Obtener_propiedades_html')?['body/ProyectoId/Id']} and ID lt @{triggerBody()?['ID']}&$orderby=ID desc&$top=100`),
      Html_revision_anterior: { runAfter: { Html_anteriores_del_proyecto: S }, type: "Query", inputs: { from: "@coalesce(body('Html_anteriores_del_proyecto')?['value'], json('[]'))", where: "@and(endsWith(toLower(coalesce(item()?['FileLeafRef'], '')), '.html'), or(contains(coalesce(item()?['FileLeafRef'], ''), '_Consolidado_'), contains(coalesce(item()?['FileLeafRef'], ''), '_Rechazo_')))" } },
      Hay_revision_anterior: {
        runAfter: { Html_revision_anterior: S }, type: "If",
        expression: { and: [{ greater: ["@length(body('Html_revision_anterior'))", 0] }] },
        actions: {
          Sello_revision_anterior: { runAfter: {}, type: "Compose", inputs: `@${sello("first(body('Html_revision_anterior'))?['Created']")}` },
          Guardar_varSelloMinRev: { runAfter: { Sello_revision_anterior: S }, type: "SetVariable", inputs: { name: "varSelloMinRev", value: `@if(greater(outputs('Sello_revision_anterior'), ${sello30}), outputs('Sello_revision_anterior'), ${sello30})` } },
        },
        else: { actions: {} },
      },
    },
  };
  // Si la búsqueda falla, queda el límite de antes (30 min).
  a.Informes_revision.runAfter = { Buscar_revision_anterior: ["Succeeded", "Failed", "TimedOut"] };
  const w = a.Informes_revision.inputs;
  const antes = `@and(startsWith(item()?['DisplayName'], 'Informe revisión '), greaterOrEquals(item()?['DisplayName'], concat('Informe revisión ', ${sello30})))`;
  if (w.where !== antes) throw new Error("where de Informes_revision distinto: " + w.where);
  w.where = `@and(startsWith(item()?['DisplayName'], 'Informe revisión '), greater(item()?['DisplayName'], concat('Informe revisión ', variables('varSelloMinRev'))), lessOrEquals(item()?['DisplayName'], concat('Informe revisión ', ${sello("addMinutes(triggerBody()?['Created'], 1)")})))`;
  guardar("OPPSconsolidadoPDF", f);
}
console.log("ok");
