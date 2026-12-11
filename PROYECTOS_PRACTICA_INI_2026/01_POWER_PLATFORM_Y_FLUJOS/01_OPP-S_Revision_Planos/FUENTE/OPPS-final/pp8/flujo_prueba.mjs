// Genera OPPStmpPruebasPP8 (SOLO LECTURA: no escribe en SharePoint ni envía correos).
// Repite con datos reales del proyecto 163 la lógica nueva:
//  A) consolidado: HTML de la revisión anterior (ProyectoIdId) y qué informes de revisión toma cada revisión
//     (243 = rechazo 21:41:47Z debe tomar solo DAM; 249 = completado 21:43:53Z debe tomar solo V1).
//  B) finalizar: comentarios pendientes y el filtro nuevo con varIdsRonda = [105] (comentario ya revisado).
import fs from "node:fs";
const base = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp8/flujos_nuevos/OPPSconsolidadoPDF.json", "utf8"));
const fin = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp8/flujos_nuevos/OPPSfinalizarRevisión.json", "utf8"));
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const T_PROY = "be121953-9e1f-452d-b92a-fb760c3d72aa", T_FIN = "3c81d773-0665-4319-a183-aeea95ed40b2";
const S = ["Succeeded"], ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const sp = (op, params, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, ...params }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const get = (uri, runAfter = {}) => sp("HttpRequest", { "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const sello = t => `formatDateTime(convertFromUtc(${t}, 'SA Pacific Standard Time'), 'yyyyMMdd-HHmmss')`;
const where = base.definition.actions.Informes_revision.inputs.where;
const actions = {
  Adjuntos_proyecto: sp("GetItemAttachments", { table: T_PROY, itemId: 163 }),
};
let prev = "Adjuntos_proyecto";
for (const [id, created] of [[243, "2026-11-19T21:41:47Z"], [249, "2026-11-19T21:43:53Z"]]) {
  const s30 = sello(`addMinutes('${created}', -30)`);
  actions[`Html_anteriores_${id}`] = get(`_api/web/lists(guid'${T_FIN}')/items?$select=ID,Created,FileLeafRef&$filter=ProyectoIdId eq 163 and ID lt ${id}&$orderby=ID desc&$top=100`, { [prev]: ALL });
  actions[`Html_revision_anterior_${id}`] = { runAfter: { [`Html_anteriores_${id}`]: S }, type: "Query", inputs: { from: `@coalesce(body('Html_anteriores_${id}')?['value'], json('[]'))`, where: base.definition.actions.Buscar_revision_anterior.actions.Html_revision_anterior.inputs.where } };
  actions[`Sello_min_${id}`] = { runAfter: { [`Html_revision_anterior_${id}`]: S }, type: "Compose", inputs: `@if(greater(length(body('Html_revision_anterior_${id}')), 0), if(greater(${sello(`first(body('Html_revision_anterior_${id}'))?['Created']`)}, ${s30}), ${sello(`first(body('Html_revision_anterior_${id}'))?['Created']`)}, ${s30}), ${s30})` };
  const w = where.replace("variables('varSelloMinRev')", `outputs('Sello_min_${id}')`).replace("addMinutes(triggerBody()?['Created'], 1)", `addMinutes('${created}', 1)`);
  if (w.includes("triggerBody") || w.includes("variables(")) throw new Error("where sin reemplazar: " + w);
  actions[`Informes_revision_${id}`] = { runAfter: { [`Sello_min_${id}`]: S }, type: "Query", inputs: { from: "@coalesce(body('Adjuntos_proyecto'), json('[]'))", where: w } };
  actions[`Nombres_${id}`] = { runAfter: { [`Informes_revision_${id}`]: S }, type: "Select", inputs: { from: `@body('Informes_revision_${id}')`, select: "@item()?['DisplayName']" } };
  prev = `Nombres_${id}`;
}
// B) finalizar: misma consulta de comentarios al finalizar (proyecto 163) y filtro nuevo con [105].
const ca = fin.definition.actions.Comentarios_al_finalizar.actions;
const uriP = ca.Proyecto_comentarios_al_finalizar.inputs.parameters["parameters/uri"].replace("@{outputs('Get_item')?['body/ID']}", "163");
actions.Proyecto_comentarios_al_finalizar = get(uriP, { [prev]: ALL });
actions.Ids_comentarios_al_finalizar = { ...ca.Ids_comentarios_al_finalizar, runAfter: { Proyecto_comentarios_al_finalizar: S } };
actions.Estado_comentarios_al_finalizar = { ...ca.Estado_comentarios_al_finalizar, runAfter: { Ids_comentarios_al_finalizar: S } };
actions.Pendientes_al_finalizar = { ...ca.Pendientes_al_finalizar, runAfter: { Estado_comentarios_al_finalizar: S } };
actions.Inicializar_varIdsRonda = { runAfter: { Pendientes_al_finalizar: S }, type: "InitializeVariable", inputs: { variables: [{ name: "varIdsRonda", type: "array", value: [105] }] } };
const wFin = fin.definition.actions.Condition.else.actions.Recopilar_informes_1.actions.Comentarios_sin_revisar_1.inputs.where.replace("body('Ids_comentarios_1')", "body('Ids_comentarios_al_finalizar')");
actions.Comentarios_de_la_ronda = { runAfter: { Inicializar_varIdsRonda: S }, type: "Query", inputs: { from: "@coalesce(body('Estado_comentarios_al_finalizar')?['value'], json('[]'))", where: wFin } };
// InitializeVariable debe ir arriba: se mueve al inicio.
const { Inicializar_varIdsRonda, ...resto } = actions;
Inicializar_varIdsRonda.runAfter = {};
resto.Adjuntos_proyecto.runAfter = { Inicializar_varIdsRonda: S };
resto.Comentarios_de_la_ronda.runAfter = { Pendientes_al_finalizar: S };
const def = { ...base.definition, triggers: { manual: { type: "Request", kind: "Button", inputs: { schema: { type: "object", properties: {}, required: [] } } } }, actions: { Inicializar_varIdsRonda, ...resto } };
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/pp8/flujos_nuevos/OPPStmpPruebasPP8.json", JSON.stringify({ displayName: "OPPStmpPruebasPP8", definition: def, connectionReferences: base.connectionReferences }, null, 2));
console.log("ok", Object.keys(def.actions).length, "acciones;", JSON.stringify(def).includes("SendEmail") ? "CON CORREO" : "sin correo", JSON.stringify(def).match(/"operationId":"(\w+)"/g).filter((v, i, a) => a.indexOf(v) === i).join(" "));
