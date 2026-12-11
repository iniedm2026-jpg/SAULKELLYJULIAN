// Entregables v2: genera las definiciones de los flujos (no publica nada).
// Actualizados: ENTcrearEntregable, ENTreemplazarArchivo, ENTnotificarEstado, ENTtrazabilidad.
// Nuevos: ENTrecordatorioSemanal, ENTnotificarComentario, ENTnotificarEquipo.
import fs from "node:fs";
const R = "D:/FLUJOS OPPS/Entregables/00_Respaldo_19-11-2026/flujos";
const OUT = "D:/ClaudeTemp/Entregables/flujos_nuevos";
fs.mkdirSync(OUT, { recursive: true });
const load = n => JSON.parse(fs.readFileSync(`${R}/${fs.readdirSync(R).find(f => f.startsWith(`IN_Prod__${n}__`))}`, "utf8"));
const SITE = "https://pancanal.sharepoint.com/sites/ENTgestionEntregables";
const APP = "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/3d28b61a-4e7b-4830-a461-8f3e474c3913?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef";
const TZ = "SA Pacific Standard Time";
const S = ["Succeeded"], ALL = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const CONEX = load("ENTnotificarEstado").connectionReferences; // SharePoint + Office 365 Outlook
const CONEX_SP = { shared_sharepointonline: CONEX.shared_sharepointonline };
const sp = (op, params, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, ...params }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const correo = (to, cc, asunto, cuerpo, importancia, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { "emailMessage/To": to, ...(cc ? { "emailMessage/Cc": cc } : {}), "emailMessage/Subject": asunto, "emailMessage/Body": cuerpo, "emailMessage/Importance": importancia }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: "shared_office365", operationId: "SendEmailV2" }, authentication: "@parameters('$authentication')" } });
const compose = (inputs, runAfter = {}) => ({ runAfter, type: "Compose", inputs });
const query = (from, where, runAfter = {}) => ({ runAfter, type: "Query", inputs: { from, where } });
const select = (from, sel, runAfter = {}) => ({ runAfter, type: "Select", inputs: { from, select: sel } });
const base = () => ({ $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#", contentVersion: "1.0.0.0", parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } }, outputs: {} });
const guardar = (nombre, definition, connectionReferences) => fs.writeFileSync(`${OUT}/${nombre}.json`, JSON.stringify({ displayName: nombre, definition, connectionReferences }, null, 2));
// Encadena acciones en el orden dado (cada una corre después de la anterior, salvo runAfter propio).
const cadena = (lista) => { const o = {}; let prev = null; for (const [k, a] of lista) { if (a.runAfter === undefined || (Object.keys(a.runAfter).length === 0 && prev && !a._primera)) a.runAfter = prev ? { [prev]: S } : {}; delete a._primera; o[k] = a; prev = k; } return o; };
const disparadorApp = (params, conArchivo) => {
  const properties = {}; const required = [];
  params.forEach(([titulo, desc], i) => { const k = i === 0 ? "text" : `text_${i}`; properties[k] = { description: desc, title: titulo, type: "string", "x-ms-content-hint": "TEXT", "x-ms-dynamically-added": true }; required.push(k); });
  if (conArchivo) { properties.file = { description: "Archivo del entregable.", title: "Archivo", type: "object", properties: { contentBytes: { type: "string", format: "byte" }, name: { type: "string" } }, "x-ms-content-hint": "FILE", "x-ms-dynamically-added": true }; required.push("file"); }
  return { manual: { type: "Request", kind: "PowerAppV2", inputs: { schema: { type: "object", properties, required } } } };
};
const disparadorLista = (tabla, op) => ({ [op === "GetOnNewItems" ? "Cuando_se_crea_un_elemento" : "Cuando_se_crea_o_modifica_un_elemento"]: { recurrence: { frequency: "Minute", interval: 1 }, evaluatedRecurrence: { frequency: "Minute", interval: 1 }, splitOn: "@triggerOutputs()?['body/value']", type: "OpenApiConnection", inputs: { parameters: { dataset: SITE, table: tabla }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } } });

// ---------- Expresiones comunes ----------
const sigla = cat => `if(equals(${cat}, 'Diseño conceptual'), 'DC', if(equals(${cat}, 'Diseño de plano final'), 'DPF', if(equals(${cat}, 'Especificación'), 'E', if(equals(${cat}, 'Plano final y especificaciones'), 'PFE', if(equals(${cat}, 'Informe técnico'), 'IT', 'ENT')))))`;
// Quita los caracteres que SharePoint no admite en nombres de archivo/carpeta y recorta.
const limpio = (x, max = 80) => { let e = `trim(coalesce(${x}, ''))`; for (const c of ['"', "*", ":", "<", ">", "?", "/", "\\", "|", "#", "%", "~", "&", "{", "}"]) e = `replace(${e}, '${c === "'" ? "''" : c}', '-')`; return `substring(${e}, 0, min(length(${e}), ${max}))`; };
const lista = x => `split(toLower(coalesce(${x}, '')), ';')`; // ";a;b;" -> ['', 'a', 'b', '']
const td = 'style="padding:10px;border:1px solid #d9d9d9;"', th = 'style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;"';
const tabla = (t1, t2, filas) => `<table style="width:100%;border-collapse:collapse;margin-top:15px;"><tbody><tr><th ${th}>${t1}</th><th ${th}>${t2}</th></tr>${filas.map(([a, b]) => `<tr><td ${td}>${a}</td><td ${td}>${b}</td></tr>`).join("")}</tbody></table>`;
const pie = `<p style="margin-top:18px;">Ingrese a la aplicación <a href="${APP}">Gestión de Entregables</a> para ver el detalle, las versiones y los comentarios.</p><p style="color:#605e5c;font-size:12px;">Mensaje automático de Gestión de Entregables. No responda este correo.</p>`;
// Bloques de información del entregable; f(n) = campo de texto, fc(n) = valor de opción.
const info = (f, fc) => tabla("Información general", "Detalle", [
  ["Código", `@{${f("Codigo")}}`],
  ["Nombre", `<strong>@{${f("Title")}}</strong>`],
  ["Categoría", `@{coalesce(${fc("Categoria")}, '')} (@{coalesce(${f("Sigla")}, '')})`],
  ["Proyecto", `@{coalesce(${f("Proyecto")}, '—')}`],
  ["Descripción", `@{coalesce(${f("Descripcion")}, '—')}`],
  ["Versión vigente", `V@{${f("VersionActual")}} - <a href="@{${f("ArchivoURL")}}">@{${f("ArchivoNombre")}}</a>`],
]);
const responsables = (f, fc) => tabla("Participantes", "Persona", [
  ["Ingeniero responsable", `@{${f("EncargadoNombre")}} (@{coalesce(${fc("EncargadoSeccion")}, '—')})`],
  ["Supervisor", `@{coalesce(${f("SupervisorNombre")}, '—')} (@{coalesce(${fc("SupervisorSeccion")}, '—')})`],
  ["Editores", `@{if(empty(coalesce(${f("EditoresNombres")}, '')), '—', ${f("EditoresNombres")})}`],
  ["Gerente", `@{if(empty(coalesce(${f("GerenteNombre")}, '')), '—', concat(${f("GerenteNombre")}, ' (', coalesce(${fc("GerenteSeccion")}, '—'), ')'))}`],
  ["Debe actuar ahora", `<strong>@{if(empty(coalesce(${f("ResponsableActualNombres")}, '')), '—', ${f("ResponsableActualNombres")})}</strong>`],
]);
const T = n => `triggerBody()?['${n}']`, TC = n => `triggerBody()?['${n}']?['Value']`;
const E = n => `outputs('Obtener_entregable')?['body/${n}']`, EC = n => `outputs('Obtener_entregable')?['body/${n}/Value']`;

// =====================================================================================
// 1) ENTcrearEntregable
// =====================================================================================
{
  const viejo = load("ENTcrearEntregable");
  const P = ["Titulo", "Descripcion", "Categoria", "Proyecto", "EncargadoEmail", "EncargadoNombre", "EncargadoSeccion", "SupervisorEmail", "SupervisorNombre", "SupervisorSeccion", "EditoresJSON", "EnviarRevision", "Mensaje"];
  const D = ["Nombre del entregable.", "Descripción.", "Categoría (Diseño conceptual, Diseño de plano final, Especificación, Plano final y especificaciones, Informe técnico).", "Proyecto o referencia (opcional, puede ir vacío).", "Correo del ingeniero responsable.", "Nombre del ingeniero responsable.", "Sección del responsable (INIEDM, INIEEE, INIESM).", "Correo del supervisor.", "Nombre del supervisor.", "Sección del supervisor.", "Editores en JSON: [{Email, Nombre, Seccion}] o [].", "Sí = enviar a revisión al crear; No = queda En edición.", "Mensaje para el supervisor (opcional)."];
  const tb = n => `triggerBody()?['${P.indexOf(n) === 0 ? "text" : "text_" + P.indexOf(n)}']`;
  const enviar = "@or(equals(toLower(trim(coalesce(" + tb("EnviarRevision") + ", ''))), 'sí'), equals(toLower(trim(coalesce(" + tb("EnviarRevision") + ", ''))), 'si'))";
  const nomArch = `coalesce(triggerBody()?['file']?['name'], 'archivo')`;
  const acciones = cadena([
    ["Ahora", compose(`@convertFromUtc(utcNow(), '${TZ}')`)],
    ["Sigla", compose(`@${sigla(tb("Categoria"))}`)],
    ["Enviar", compose(enviar)],
    ["Codigo", compose(`@concat(outputs('Sigla'), '-', formatDateTime(outputs('Ahora'), 'yyyyMMdd-HHmmss'))`)],
    ["Carpeta", compose(`@concat(outputs('Sigla'), '_', ${limpio(tb("Titulo"), 60)}, '_', formatDateTime(outputs('Ahora'), 'dd_MM_yyyy_HH_mm'))`)],
    ["Extension", compose(`@if(greater(lastIndexOf(${nomArch}, '.'), 0), substring(${nomArch}, lastIndexOf(${nomArch}, '.')), '')`)],
    ["Nombre_archivo", compose(`@concat(outputs('Sigla'), '_', ${limpio(`if(greater(lastIndexOf(${nomArch}, '.'), 0), substring(${nomArch}, 0, lastIndexOf(${nomArch}, '.')), ${nomArch})`, 80)}, '_', formatDateTime(outputs('Ahora'), 'dd_MM_yyyy_HH_mm_ss'), outputs('Extension'))`)],
    ["Editores", query(`@json(if(empty(trim(coalesce(${tb("EditoresJSON")}, ''))), '[]', ${tb("EditoresJSON")}))`, `@and(not(empty(trim(coalesce(item()?['Email'], '')))), not(equals(toLower(trim(item()?['Email'])), toLower(trim(${tb("EncargadoEmail")})))), not(equals(toLower(trim(item()?['Email'])), toLower(trim(${tb("SupervisorEmail")})))))`)],
    ["Correos_editores", select("@body('Editores')", "@toLower(trim(item()?['Email']))")],
    ["Nombres_editores", select("@body('Editores')", "@coalesce(item()?['Nombre'], item()?['Email'])")],
    ["Editores_emails", compose(`@if(equals(length(body('Correos_editores')), 0), '', concat(';', join(body('Correos_editores'), ';'), ';'))`)],
    ["Crear_carpeta", sp("CreateNewFolder", { table: "ENTrepositorio", "parameters/path": "@outputs('Carpeta')" })],
    ["Crear_archivo", sp("CreateFile", { folderPath: "/ENTrepositorio/@{outputs('Carpeta')}", name: "@{outputs('Nombre_archivo')}", body: "@triggerBody()?['file']?['contentBytes']" })],
    ["Datos_archivo", compose({ Nombre: "@outputs('Crear_archivo')?['body/Name']", Ruta: "@concat('/sites/ENTgestionEntregables', outputs('Crear_archivo')?['body/Path'])", URL: "@concat('https://pancanal.sharepoint.com/sites/ENTgestionEntregables', replace(outputs('Crear_archivo')?['body/Path'], ' ', '%20'))", Carpeta: "@concat('/sites/ENTgestionEntregables/ENTrepositorio/', outputs('Carpeta'))" })],
    ["Crear_entregable", sp("PostItem", {
      table: "ENTentregables",
      "item/Title": `@trim(${tb("Titulo")})`, "item/Codigo": "@outputs('Codigo')", "item/Descripcion": `@${tb("Descripcion")}`, "item/Proyecto": `@${tb("Proyecto")}`,
      "item/Categoria/Value": `@${tb("Categoria")}`, "item/Sigla": "@outputs('Sigla')",
      "item/Estado/Value": "@if(outputs('Enviar'), 'Pendiente de revisión', 'En edición')", "item/NivelRevision/Value": "Supervisor",
      "item/EncargadoEmail": `@toLower(trim(${tb("EncargadoEmail")}))`, "item/EncargadoNombre": `@${tb("EncargadoNombre")}`, "item/EncargadoSeccion/Value": `@${tb("EncargadoSeccion")}`,
      "item/SupervisorEmail": `@toLower(trim(${tb("SupervisorEmail")}))`, "item/SupervisorNombre": `@${tb("SupervisorNombre")}`, "item/SupervisorSeccion/Value": `@${tb("SupervisorSeccion")}`,
      "item/EditoresEmails": "@outputs('Editores_emails')", "item/EditoresNombres": "@join(body('Nombres_editores'), ', ')",
      "item/ResponsableActualEmails": `@if(outputs('Enviar'), concat(';', toLower(trim(${tb("SupervisorEmail")})), ';'), concat(';', toLower(trim(${tb("EncargadoEmail")})), ';', if(empty(outputs('Editores_emails')), '', substring(outputs('Editores_emails'), 1))))`,
      "item/ResponsableActualNombres": `@if(outputs('Enviar'), ${tb("SupervisorNombre")}, if(equals(length(body('Nombres_editores')), 0), ${tb("EncargadoNombre")}, concat(${tb("EncargadoNombre")}, ', ', join(body('Nombres_editores'), ', '))))`,
      "item/EnviadoPorEmail": `@toLower(trim(${tb("EncargadoEmail")}))`, "item/EnviadoPorNombre": `@${tb("EncargadoNombre")}`,
      "item/FechaEstado": "@utcNow()", "item/FechaEnvioRevision": "@if(outputs('Enviar'), utcNow(), null)",
      "item/VersionActual": 1,
      "item/ComentarioEstado": `@if(empty(trim(coalesce(${tb("Mensaje")}, ''))), if(outputs('Enviar'), 'Enviado a revisión al registrar el entregable.', 'Registro inicial del entregable.'), ${tb("Mensaje")})`,
      "item/UltimoCambioPor": `@toLower(trim(${tb("EncargadoEmail")}))`,
      "item/ArchivoNombre": "@outputs('Datos_archivo')?['Nombre']", "item/ArchivoRuta": "@outputs('Datos_archivo')?['Ruta']", "item/ArchivoURL": "@outputs('Datos_archivo')?['URL']", "item/CarpetaRuta": "@outputs('Datos_archivo')?['Carpeta']",
    })],
    ["Propiedades_archivo", sp("PatchFileItem", { table: "ENTrepositorio", id: "@outputs('Crear_archivo')?['body/ItemId']", "item/EntregableID": "@outputs('Crear_entregable')?['body/ID']", "item/Version": 1, "item/Vigente": true, "item/Motivo": "Versión inicial." })],
    ["Registrar_version", sp("PostItem", { table: "ENTversiones", "item/Title": "@outputs('Datos_archivo')?['Nombre']", "item/EntregableID": "@outputs('Crear_entregable')?['body/ID']", "item/Codigo": "@outputs('Codigo')", "item/Version": 1, "item/ArchivoNombre": "@outputs('Datos_archivo')?['Nombre']", "item/ArchivoRuta": "@outputs('Datos_archivo')?['Ruta']", "item/ArchivoURL": "@outputs('Datos_archivo')?['URL']", "item/Motivo": "Versión inicial.", "item/SubidoPorEmail": `@toLower(trim(${tb("EncargadoEmail")}))`, "item/SubidoPorNombre": `@${tb("EncargadoNombre")}`, "item/EstadoEntregable": "@if(outputs('Enviar'), 'Pendiente de revisión', 'En edición')", "item/Vigente": true })],
    ["Equipo_responsable", sp("PostItem", { table: "ENTencargados", "item/Title": `@${tb("EncargadoNombre")}`, "item/Email": `@toLower(trim(${tb("EncargadoEmail")}))`, "item/Rol/Value": "Responsable", "item/Seccion/Value": `@${tb("EncargadoSeccion")}`, "item/EntregableID": "@outputs('Crear_entregable')?['body/ID']", "item/Activo": true, "item/NotificarAlta": false, "item/AgregadoPor": `@toLower(trim(${tb("EncargadoEmail")}))` })],
    ["Equipo_supervisor", sp("PostItem", { table: "ENTencargados", "item/Title": `@${tb("SupervisorNombre")}`, "item/Email": `@toLower(trim(${tb("SupervisorEmail")}))`, "item/Rol/Value": "Supervisor", "item/Seccion/Value": `@${tb("SupervisorSeccion")}`, "item/EntregableID": "@outputs('Crear_entregable')?['body/ID']", "item/Activo": true, "item/NotificarAlta": false, "item/AgregadoPor": `@toLower(trim(${tb("EncargadoEmail")}))` })],
    ["Equipo_editores", { type: "Foreach", foreach: "@body('Editores')", runtimeConfiguration: { concurrency: { repetitions: 1 } }, actions: {
      Equipo_editor: sp("PostItem", { table: "ENTencargados", "item/Title": "@coalesce(items('Equipo_editores')?['Nombre'], items('Equipo_editores')?['Email'])", "item/Email": "@toLower(trim(items('Equipo_editores')?['Email']))", "item/Rol/Value": "Editor", "item/Seccion/Value": "@items('Equipo_editores')?['Seccion']", "item/EntregableID": "@outputs('Crear_entregable')?['body/ID']", "item/Activo": true, "item/NotificarAlta": false, "item/AgregadoPor": `@toLower(trim(${tb("EncargadoEmail")}))` }),
    } }],
    ["Responder_a_la_app", { type: "Response", kind: "PowerApp", inputs: { statusCode: 200, schema: { type: "object", properties: Object.fromEntries(["id", "codigo", "archivourl", "archivonombre"].map(k => [k, { title: k, type: "string", "x-ms-content-hint": "TEXT", "x-ms-dynamically-added": true }])), additionalProperties: {} }, body: { id: "@{outputs('Crear_entregable')?['body/ID']}", codigo: "@{outputs('Codigo')}", archivourl: "@{outputs('Datos_archivo')?['URL']}", archivonombre: "@{outputs('Datos_archivo')?['Nombre']}" } } }],
  ]);
  acciones.Ahora.runAfter = {};
  const def = { ...base(), triggers: disparadorApp(P.map((p, i) => [p, D[i]]), true), actions: acciones };
  guardar("ENTcrearEntregable", def, viejo.connectionReferences);
}

// =====================================================================================
// 2) ENTreemplazarArchivo (nueva versión; misma firma que antes)
// =====================================================================================
{
  const viejo = load("ENTreemplazarArchivo");
  const nomArch = `coalesce(triggerBody()?['file']?['name'], 'archivo')`;
  const acciones = cadena([
    ["Obtener_entregable", sp("GetItem", { table: "ENTentregables", id: "@int(triggerBody()?['text'])" })],
    ["Ahora", compose(`@convertFromUtc(utcNow(), '${TZ}')`)],
    ["Nueva_version", compose("@add(int(coalesce(outputs('Obtener_entregable')?['body/VersionActual'], 0)), 1)")],
    ["Carpeta", compose(`@if(empty(coalesce(${E("CarpetaRuta")}, '')), concat('/ENTrepositorio/', ${E("Codigo")}), replace(${E("CarpetaRuta")}, '/sites/ENTgestionEntregables', ''))`)],
    ["Extension", compose(`@if(greater(lastIndexOf(${nomArch}, '.'), 0), substring(${nomArch}, lastIndexOf(${nomArch}, '.')), '')`)],
    ["Nombre_archivo", compose(`@concat(coalesce(${E("Sigla")}, 'ENT'), '_', ${limpio(`if(greater(lastIndexOf(${nomArch}, '.'), 0), substring(${nomArch}, 0, lastIndexOf(${nomArch}, '.')), ${nomArch})`, 80)}, '_', formatDateTime(outputs('Ahora'), 'dd_MM_yyyy_HH_mm_ss'), outputs('Extension'))`)],
    ["Crear_archivo", sp("CreateFile", { folderPath: "@outputs('Carpeta')", name: "@{outputs('Nombre_archivo')}", body: "@triggerBody()?['file']?['contentBytes']" })],
    ["Datos_archivo", compose({ Nombre: "@outputs('Crear_archivo')?['body/Name']", Ruta: "@concat('/sites/ENTgestionEntregables', outputs('Crear_archivo')?['body/Path'])", URL: "@concat('https://pancanal.sharepoint.com/sites/ENTgestionEntregables', replace(outputs('Crear_archivo')?['body/Path'], ' ', '%20'))" })],
  ]);
  // Lo demás (vigencia de archivos y versiones, registro y actualización) se conserva del flujo actual,
  // cambiando solo el comentario y quién respondió; luego se avisa por correo.
  const va = viejo.definition.actions;
  for (const k of ["Obtener_archivos_entregable", "Filtrar_archivos_anteriores", "Para_cada_archivo_anterior", "Propiedades_archivo", "Obtener_versiones_vigentes", "Para_cada_version_vigente", "Registrar_version", "Actualizar_entregable"]) acciones[k] = JSON.parse(JSON.stringify(va[k]));
  acciones.Obtener_archivos_entregable.runAfter = { Datos_archivo: S };
  const ae = acciones.Actualizar_entregable.inputs.parameters;
  delete ae["item/FechaEnvioRevision"];
  ae["item/Estado/Value"] = "@if(empty(triggerBody()?['text_4']), outputs('Obtener_entregable')?['body/Estado/Value'], triggerBody()?['text_4'])";
  ae["item/ComentarioEstado"] = "@concat('Versión V', outputs('Nueva_version'), ' cargada por ', coalesce(triggerBody()?['text_3'], triggerBody()?['text_2']), '. Motivo: ', coalesce(triggerBody()?['text_1'], ''))";
  acciones.Responder_a_la_app = { ...JSON.parse(JSON.stringify(va.Respond_to_a_Power_App_or_flow)), runAfter: { Actualizar_entregable: S } };
  // Aviso de la nueva versión a todos los participantes (equipo, supervisor, gerente).
  acciones.Avisados = query(`@union(createArray(toLower(coalesce(${E("EncargadoEmail")}, '')), toLower(coalesce(${E("SupervisorEmail")}, '')), toLower(coalesce(${E("GerenteEmail")}, ''))), ${lista(E("EditoresEmails"))})`, "@not(empty(item()))", { Responder_a_la_app: S });
  const cuerpo = `<p>Estimados,</p><p><strong>@{coalesce(triggerBody()?['text_3'], triggerBody()?['text_2'])}</strong> cargó la versión <strong>V@{outputs('Nueva_version')}</strong> del entregable <strong>@{${E("Codigo")}} - @{${E("Title")}}</strong>.</p>`
    + tabla("Nueva versión", "Detalle", [["Archivo", `<a href="@{outputs('Datos_archivo')?['URL']}">@{outputs('Datos_archivo')?['Nombre']}</a>`], ["Motivo", "@{coalesce(triggerBody()?['text_1'], '—')}"], ["Estado del entregable", `@{if(empty(triggerBody()?['text_4']), ${EC("Estado")}, triggerBody()?['text_4'])}`], ["Fecha", `@{formatDateTime(outputs('Ahora'), 'dd/MM/yyyy HH:mm')}`]])
    + "<br>" + responsables(E, EC) + pie;
  acciones.Aviso_nueva_version = correo("@join(body('Avisados'), ';')", null, `[Entregables] Nueva versión V@{outputs('Nueva_version')} - @{${E("Codigo")}} - @{${E("Title")}}`, cuerpo, "Normal", { Avisados: S });
  const def = { ...base(), triggers: viejo.definition.triggers, actions: acciones };
  guardar("ENTreemplazarArchivo", def, { ...viejo.connectionReferences, shared_office365: CONEX.shared_office365 });
}

// =====================================================================================
// 3) ENTnotificarEstado (cada cambio de estado o de nivel de revisión)
// =====================================================================================
{
  const viejo = load("ENTnotificarEstado");
  const va = viejo.definition.actions;
  const est = TC("Estado"), nivel = `coalesce(${TC("NivelRevision")}, 'Supervisor')`;
  const nuevo = "equals(outputs('Obtener_cambios')?['body/SinceVersionExisted'], false)";
  const acc = {
    Obtener_cambios: va.Obtener_cambios,
    Condicion_cambio_de_estado: {
      runAfter: { Obtener_cambios: S }, type: "If",
      expression: { and: [{ or: [{ equals: ["@outputs('Obtener_cambios')?['body/ColumnHasChanged/Estado']", true] }, { equals: ["@outputs('Obtener_cambios')?['body/ColumnHasChanged/NivelRevision']", true] }, { equals: [`@${nuevo}`, true] }] }, { not: { equals: [`@coalesce(${est}, '')`, ""] } }] },
      actions: cadena([
        ["Obtener_versiones", JSON.parse(JSON.stringify(va.Condicion_cambio_de_estado.actions.Obtener_versiones))],
        ["Filtrar_estado_distinto", JSON.parse(JSON.stringify(va.Condicion_cambio_de_estado.actions.Filtrar_estado_distinto))],
        ["Estado_anterior", compose(`@if(${nuevo}, 'Nuevo registro', coalesce(first(body('Filtrar_estado_distinto'))?['Estado'], ${est}))`)],
        ["Equipo", compose(`@union(createArray(toLower(coalesce(${T("EncargadoEmail")}, ''))), ${lista(T("EditoresEmails"))})`)],
        ["Revisor_actual", compose(`@toLower(coalesce(if(equals(${nivel}, 'Gerencia'), ${T("GerenteEmail")}, ${T("SupervisorEmail")}), ''))`)],
        ["Revisores", compose(`@createArray(toLower(coalesce(${T("SupervisorEmail")}, '')), if(equals(${nivel}, 'Gerencia'), toLower(coalesce(${T("GerenteEmail")}, '')), ''))`)],
        ["Todos", compose(`@union(outputs('Equipo'), createArray(toLower(coalesce(${T("SupervisorEmail")}, '')), toLower(coalesce(${T("GerenteEmail")}, ''))), ${lista(T("InformadosEmails"))})`)],
        ["Para_bruto", compose(`@if(equals(${est}, 'Pendiente de revisión'), createArray(outputs('Revisor_actual')), if(or(equals(${est}, 'Completado'), equals(${est}, 'Anulado')), outputs('Todos'), outputs('Equipo')))`)],
        ["Copia_bruto", compose(`@if(equals(${est}, 'Pendiente de revisión'), union(outputs('Equipo'), if(equals(${nivel}, 'Gerencia'), createArray(toLower(coalesce(${T("SupervisorEmail")}, ''))), createArray(''))), if(or(equals(${est}, 'Con observaciones'), equals(${est}, 'En revisión'), equals(${est}, 'En edición')), outputs('Revisores'), createArray('')))`)],
        ["Para", query("@outputs('Para_bruto')", "@not(empty(item()))")],
        ["Copia", query("@outputs('Copia_bruto')", "@and(not(empty(item())), not(contains(body('Para'), item())))")],
        ["Mensajes", compose({
          "En edición": `El entregable se encuentra <strong>en edición</strong>. El equipo (responsable y editores) puede cargar nuevas versiones y enviarlo a revisión desde la aplicación.`,
          "Pendiente de revisión": `@{${T("EnviadoPorNombre")}} envió el entregable a revisión con la versión <strong>V@{${T("VersionActual")}}</strong>. Se solicita a <strong>@{if(equals(${nivel}, 'Gerencia'), ${T("GerenteNombre")}, ${T("SupervisorNombre")})}</strong> (@{if(equals(${nivel}, 'Gerencia'), 'gerencia', 'supervisor')}) revisarlo y aprobarlo o devolverlo con observaciones desde la aplicación.`,
          "En revisión": `<strong>@{if(equals(${nivel}, 'Gerencia'), ${T("GerenteNombre")}, ${T("SupervisorNombre")})}</strong> comenzó la revisión del entregable (versión V@{${T("VersionActual")}}).`,
          "Con observaciones": `<strong>@{${T("EnviadoPorNombre")}}</strong> devolvió el entregable con observaciones. Se solicita al equipo atender los comentarios, cargar una nueva versión y enviarlo nuevamente a revisión desde la aplicación.`,
          "Completado": `El entregable fue <strong>aprobado y completado</strong> por <strong>@{${T("EnviadoPorNombre")}}</strong> con la versión <strong>V@{${T("VersionActual")}}</strong>, que queda como versión vigente en el repositorio.`,
          "Anulado": `El entregable fue <strong>anulado</strong> por @{${T("EnviadoPorNombre")}}. No requiere acciones adicionales; su historial y versiones se conservan para consulta.`,
        })],
        ["Titulo_estado", compose(`@if(${nuevo}, 'Nuevo entregable', concat(${est}, if(and(equals(${nivel}, 'Gerencia'), or(equals(${est}, 'Pendiente de revisión'), equals(${est}, 'En revisión'))), ' (gerencia)', '')))`)],
        ["Hay_destinatarios", { type: "If", expression: { and: [{ greater: ["@length(body('Para'))", 0] }] }, actions: {
          Enviar_correo: correo("@join(body('Para'), ';')", "@if(equals(length(body('Copia')), 0), null, join(body('Copia'), ';'))",
            `[Entregables] @{outputs('Titulo_estado')} - @{${T("Codigo")}} - @{${T("Title")}}`,
            `<p>Estimados,</p><p>@{if(${nuevo}, concat('Se registró el entregable <strong>', ${T("Codigo")}, ' - ', ${T("Title")}, '</strong>.'), concat('El entregable <strong>', ${T("Codigo")}, ' - ', ${T("Title")}, '</strong> pasó de <strong>', outputs('Estado_anterior'), '</strong> a <strong>', outputs('Titulo_estado'), '</strong>.'))}</p><p>@{outputs('Mensajes')?[${est}]}</p>`
            + tabla("Movimiento", "Detalle", [["Enviado por", `@{coalesce(${T("EnviadoPorNombre")}, ${T("UltimoCambioPor")}, '')}`], ["Recibido por (debe actuar)", `<strong>@{if(empty(coalesce(${T("ResponsableActualNombres")}, '')), '—', ${T("ResponsableActualNombres")})}</strong>`], ["Motivo / comentario", `@{coalesce(${T("ComentarioEstado")}, 'Sin comentarios.')}`], ["Fecha", `@{formatDateTime(convertFromUtc(${T("Modified")}, '${TZ}'), 'dd/MM/yyyy HH:mm')}`]])
            + "<br>" + info(T, TC) + "<br>" + responsables(T, TC) + pie,
            `@if(equals(${est}, 'Con observaciones'), 'High', 'Normal')`),
        }, else: { actions: {} } }],
      ]),
      else: { actions: {} },
    },
  };
  acc.Condicion_cambio_de_estado.actions.Obtener_versiones.runAfter = {};
  const def = { ...base(), triggers: viejo.definition.triggers, actions: acc };
  guardar("ENTnotificarEstado", def, viejo.connectionReferences);
}

// =====================================================================================
// 4) ENTtrazabilidad: se agregan las columnas nuevas a las rastreadas.
// =====================================================================================
{
  const viejo = load("ENTtrazabilidad");
  const def = JSON.parse(JSON.stringify(viejo.definition));
  const col = def.actions.Condicion_creacion.else.actions.Columnas_rastreadas;
  const nuevas = [["Categoria", "Categoría"], ["NivelRevision", "Nivel de revisión"], ["SupervisorNombre", "Supervisor"], ["GerenteNombre", "Gerente"], ["EditoresNombres", "Editores"], ["ResponsableActualNombres", "Debe actuar"], ["InformadosEmails", "Informados"]];
  for (const [c, e] of nuevas) if (!col.inputs.some(x => x.Columna === c)) col.inputs.push({ Columna: c, Etiqueta: e, Tipo: "Texto", Cambio: `@outputs('Obtener_cambios')?['body/ColumnHasChanged/${c}']` });
  guardar("ENTtrazabilidad", def, viejo.connectionReferences);
}

// =====================================================================================
// 5) ENTrecordatorioSemanal (nuevo): cada día 7:00; avisa cada 7 días en el mismo estado.
// =====================================================================================
{
  const I = n => `items('Para_cada_entregable')?['${n}']`, IC = n => `items('Para_cada_entregable')?['${n}']?['Value']`;
  const dia = x => `ticks(concat(formatDateTime(convertFromUtc(${x}, '${TZ}'), 'yyyy-MM-dd'), 'T00:00:00Z'))`;
  const acciones = cadena([
    ["Obtener_pendientes", sp("GetItems", { table: "ENTentregables", $filter: "Estado ne 'Completado' and Estado ne 'Anulado'", $top: 5000 })],
    ["Para_cada_entregable", { type: "Foreach", foreach: "@outputs('Obtener_pendientes')?['body/value']", runtimeConfiguration: { concurrency: { repetitions: 1 } }, actions: cadena([
      ["Dias_en_estado", compose(`@div(sub(${dia("utcNow()")}, ${dia(`coalesce(${I("FechaEstado")}, ${I("Modified")})`)}), 864000000000)`)],
      ["Destinatarios", query(`@${lista(I("ResponsableActualEmails"))}`, "@not(empty(item()))")],
      ["Toca_recordatorio", { type: "If", expression: { and: [{ greater: ["@outputs('Dias_en_estado')", 0] }, { equals: ["@mod(outputs('Dias_en_estado'), 7)", 0] }, { greater: ["@length(body('Destinatarios'))", 0] }] }, actions: {
        Copia: query(`@createArray(toLower(coalesce(${I("SupervisorEmail")}, '')))`, "@and(not(empty(item())), not(contains(body('Destinatarios'), item())))"),
        Enviar_recordatorio: correo("@join(body('Destinatarios'), ';')", "@if(equals(length(body('Copia')), 0), null, join(body('Copia'), ';'))",
          `[Entregables] Recordatorio semanal - @{${I("Codigo")}} - @{${I("Title")}}`,
          `<table style="width:100%;border-collapse:collapse;margin:10px 0;"><tbody><tr><td style="background-color:#DEECF9;border-left:6px solid #0F6CBD;padding:12px;"><strong>Recordatorio semanal.</strong><br>El entregable <strong>@{${I("Codigo")}} - @{${I("Title")}}</strong> lleva <strong>@{div(outputs('Dias_en_estado'), 7)} semana(s)</strong> en estado <strong>@{${IC("Estado")}}</strong>@{if(and(equals(${IC("NivelRevision")}, 'Gerencia'), or(equals(${IC("Estado")}, 'Pendiente de revisión'), equals(${IC("Estado")}, 'En revisión'))), ' (gerencia)', '')}. Tiene una acción pendiente: @{if(or(equals(${IC("Estado")}, 'Pendiente de revisión'), equals(${IC("Estado")}, 'En revisión')), 'revisarlo y aprobarlo o devolverlo con observaciones', 'completar la edición y enviarlo a revisión')}.</td></tr></tbody></table>`
          + tabla("Movimiento", "Detalle", [["Último envío por", `@{coalesce(${I("EnviadoPorNombre")}, '—')}`], ["Debe actuar", `<strong>@{coalesce(${I("ResponsableActualNombres")}, '—')}</strong>`], ["Último motivo / comentario", `@{coalesce(${I("ComentarioEstado")}, '—')}`], ["Desde", `@{formatDateTime(convertFromUtc(coalesce(${I("FechaEstado")}, ${I("Modified")}), '${TZ}'), 'dd/MM/yyyy HH:mm')}`]])
          + "<br>" + info(I, IC) + "<br>" + responsables(I, IC) + pie, "Normal", { Copia: S }),
      }, else: { actions: {} } }],
    ]) }],
  ]);
  acciones.Para_cada_entregable.actions.Dias_en_estado.runAfter = {};
  const def = { ...base(), triggers: { Recurrencia_diaria: { recurrence: { frequency: "Day", interval: 1, timeZone: TZ, schedule: { hours: ["7"], minutes: [0] } }, evaluatedRecurrence: { frequency: "Day", interval: 1, timeZone: TZ, schedule: { hours: ["7"], minutes: [0] } }, type: "Recurrence" } }, actions: acciones };
  guardar("ENTrecordatorioSemanal", def, CONEX);
}

// =====================================================================================
// 6) ENTnotificarComentario (nuevo): comentario con Modo "Correo prioridad alta" -> correo inmediato.
// =====================================================================================
{
  const acciones = {
    Es_correo: { runAfter: {}, type: "If", expression: { and: [{ equals: [`@${TC("Modo")}`, "Correo prioridad alta"] }] }, actions: cadena([
      ["Obtener_entregable", sp("GetItem", { table: "ENTentregables", id: `@int(${T("EntregableID")})` })],
      ["Destinatarios", query(`@${lista(T("DestinatariosEmails"))}`, "@not(empty(item()))")],
      ["Hay_destinatarios", { type: "If", expression: { and: [{ greater: ["@length(body('Destinatarios'))", 0] }] }, actions: {
        Enviar_comentario: correo("@join(body('Destinatarios'), ';')", null,
          `[Entregables] Comentario de @{${T("AutorNombre")}} - @{${E("Codigo")}} - @{${E("Title")}}`,
          `<p>Estimados,</p><p><strong>@{${T("AutorNombre")}}</strong> dejó un comentario sobre el entregable <strong>@{${E("Codigo")}} - @{${E("Title")}}</strong>:</p><table style="width:100%;border-collapse:collapse;margin:10px 0;"><tbody><tr><td style="background-color:#FFF4CE;border-left:6px solid #C19C00;padding:12px;">@{replace(coalesce(${T("Comentario")}, ''), decodeUriComponent('%0A'), '<br>')}</td></tr></tbody></table>`
          + tabla("Detalle", "Valor", [["Para", `@{coalesce(${T("DestinatariosNombres")}, '')}`], ["Estado del entregable", `@{${EC("Estado")}}`], ["Versión", `V@{${E("VersionActual")}} - <a href="@{${E("ArchivoURL")}}">@{${E("ArchivoNombre")}}</a>`], ["Fecha", `@{formatDateTime(convertFromUtc(${T("Created")}, '${TZ}'), 'dd/MM/yyyy HH:mm')}`]])
          + pie, "High"),
      }, else: { actions: {} } }],
    ]), else: { actions: {} } },
  };
  acciones.Es_correo.actions.Obtener_entregable.runAfter = {};
  const def = { ...base(), triggers: disparadorLista("ENTcomentarios", "GetOnNewItems"), actions: acciones };
  guardar("ENTnotificarComentario", def, CONEX);
}

// =====================================================================================
// 7) ENTnotificarEquipo (nuevo): persona agregada después de crear el entregable (NotificarAlta = Sí).
// =====================================================================================
{
  const rol = TC("Rol");
  const acciones = {
    Es_alta_nueva: { runAfter: {}, type: "If", expression: { and: [{ equals: [`@coalesce(${T("NotificarAlta")}, false)`, true] }, { greater: [`@int(coalesce(${T("EntregableID")}, 0))`, 0] }, { not: { equals: [`@coalesce(${T("Email")}, '')`, ""] } }] }, actions: cadena([
      ["Obtener_entregable", sp("GetItem", { table: "ENTentregables", id: `@int(${T("EntregableID")})` })],
      ["Copia", query(`@createArray(toLower(coalesce(${T("AgregadoPor")}, '')))`, `@and(not(empty(item())), not(equals(item(), toLower(${T("Email")}))))`)],
      ["Enviar_aviso", correo(`@toLower(${T("Email")})`, "@if(equals(length(body('Copia')), 0), null, join(body('Copia'), ';'))",
        `[Entregables] Fue agregado como @{toLower(${rol})} - @{${E("Codigo")}} - @{${E("Title")}}`,
        `<p>Estimado(a) <strong>@{${T("Title")}}</strong>,</p><p>Fue agregado(a) como <strong>@{${rol}}</strong> (sección @{coalesce(${TC("Seccion")}, '—')}) al entregable <strong>@{${E("Codigo")}} - @{${E("Title")}}</strong> por @{${T("AgregadoPor")}}.</p><p>@{if(equals(${rol}, 'Editor'), 'Como editor puede cargar nuevas versiones del archivo y enviarlo a revisión cuando esté listo.', if(equals(${rol}, 'Informado'), 'Se le comparte para su información: puede consultar el entregable, sus versiones y comentarios en la aplicación.', if(equals(${rol}, 'Supervisor'), 'Como supervisor le corresponde revisar el entregable y aprobarlo o devolverlo con observaciones.', 'Puede consultar el entregable en la aplicación.')))}</p>`
        + info(E, EC) + "<br>" + responsables(E, EC) + pie, "Normal")],
    ]), else: { actions: {} } },
  };
  acciones.Es_alta_nueva.actions.Obtener_entregable.runAfter = {};
  const def = { ...base(), triggers: disparadorLista("ENTencargados", "GetOnNewItems"), actions: acciones };
  guardar("ENTnotificarEquipo", def, CONEX);
}
console.log("ok:", fs.readdirSync(OUT).join(", "));
