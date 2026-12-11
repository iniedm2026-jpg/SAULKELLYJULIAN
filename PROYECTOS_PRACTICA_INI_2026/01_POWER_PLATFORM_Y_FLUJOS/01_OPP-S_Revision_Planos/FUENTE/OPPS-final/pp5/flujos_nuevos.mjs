// Genera las definiciones de los flujos nuevos de PP-5 (no publica nada):
//   OPPSinformeAdjunto   (punto 4) agrega el informe adjunto a los comentarios de una edición o de una revisión.
//   OPPSeliminarProyecto (punto 2) envía a la papelera de reciclaje un proyecto NUEVO y su carpeta del repositorio.
//   OPPStmpTiposDiseno   (punto 1, temporal) cambia las opciones de la columna ConceptualFinal de OPPSproyectos.
// Salida: pp5/flujos_nuevos/<nombre>.json con {displayName, definition, connectionReferences}.
import fs from "node:fs";

const SITIO = "https://pancanal.sharepoint.com/sites/OPPS";
const L_PROY = "be121953-9e1f-452d-b92a-fb760c3d72aa";
const L_REPO = "d0f1b4ee-a9ec-4044-83d3-edec01daae65";
const L_COM = "c67a28d6-724b-4def-bbcb-8f2803887b0c";
const OUT = "D:/ClaudeTemp/OPPS-final/pp5/flujos_nuevos";
fs.mkdirSync(OUT, { recursive: true });

// La misma conexión de SharePoint que usan OPPSpdf y OPPSdiasFaltantesDiario.
const conexiones = {
  shared_sharepointonline: {
    connectionName: "shared-sharepointonl-3538674a-4124-4dcf-ac56-75fb35460c0e",
    source: "Embedded",
    id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
    tier: "NotSpecified",
  },
};
const host = op => ({ apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op });
const sp = (op, parameters, runAfter = {}) => ({ runAfter, type: "OpenApiConnection", inputs: { parameters: { dataset: SITIO, ...parameters }, host: host(op), authentication: "@parameters('$authentication')" } });
const http = (method, uri, runAfter = {}, extra = {}) => sp("HttpRequest", {
  "parameters/method": method, "parameters/uri": uri,
  "parameters/headers": { Accept: "application/json;odata=nometadata", ...(extra.headers || {}) },
  ...(extra.body !== undefined ? { "parameters/body": extra.body } : {}),
}, runAfter);
const texto = (titulo, descripcion) => ({ title: titulo, type: "string", "x-ms-dynamically-added": true, description: descripcion, "x-ms-content-hint": "TEXT" });
const disparadorApp = (props, requeridos) => ({ manual: { type: "Request", kind: "PowerAppV2", inputs: { schema: { type: "object", properties: props, required: requeridos } } } });
const respuesta = (cuerpo, runAfter) => ({
  runAfter, type: "Response", kind: "PowerApp",
  inputs: {
    statusCode: 200,
    schema: { type: "object", properties: Object.fromEntries(Object.keys(cuerpo).map(k => [k, { title: k, type: "string", "x-ms-dynamically-added": true }])), additionalProperties: {} },
    body: cuerpo,
  },
});
const base = (triggers, actions) => ({
  $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
  contentVersion: "1.0.0.0",
  parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
  triggers, actions,
});
const ok = n => ({ [n]: ["Succeeded"] });

// ---------------------------------------------------------------------------------------------------------------
// OPPSinformeAdjunto (Tipo, Destino, Proyecto, Informe)
//   Tipo "revision": Destino = IDs de OPPScomentarios separados por coma. El informe se agrega a cada uno.
//   Tipo "edicion":  Destino = ruta del .svg guardado (como la columna 'Full Path' de OPPSrepositorio). OPPSpdf crea
//                    el comentario unos segundos después: se espera a que el archivo apunte a un comentario creado
//                    durante este envío (así no se confunde con el comentario anterior de un archivo rechazado).
// Responde enseguida: la app no espera a que termine.
// ---------------------------------------------------------------------------------------------------------------
const nombreInforme = "@triggerBody()?['file']?['name']";
const informe = base(
  disparadorApp({
    text: texto("Tipo", "edicion o revision"),
    text_1: texto("Destino", "Ruta del archivo editado (edicion) o IDs de comentarios separados por coma (revision)"),
    text_2: texto("Proyecto", "ID del proyecto"),
    file: { title: "Informe", type: "object", "x-ms-dynamically-added": true, description: "Informe adjunto", "x-ms-content-hint": "FILE",
      properties: { name: { type: "string" }, contentBytes: { type: "string", format: "byte" } } },
  }, ["text", "text_1", "text_2", "file"]),
  {
    Responder_a_la_app: respuesta({ resultado: "recibido" }, {}),
    Datos_informe: {
      runAfter: ok("Responder_a_la_app"), type: "Compose",
      inputs: {
        tipo: "@toLower(trim(coalesce(triggerBody()?['text'], '')))",
        sello: "@formatDateTime(convertFromUtc(utcNow(), 'SA Pacific Standard Time'), 'yyyyMMdd_HHmm')",
        ruta: "@trim(coalesce(triggerBody()?['text_1'], ''))",
      },
    },
    Inicializar_idComentario: {
      runAfter: ok("Datos_informe"), type: "InitializeVariable",
      inputs: { variables: [{ name: "idComentario", type: "integer", value: 0 }] },
    },
    Es_revision: {
      runAfter: ok("Inicializar_idComentario"), type: "If",
      expression: { and: [{ equals: ["@outputs('Datos_informe')?['tipo']", "revision"] }] },
      actions: {
        Comentarios_de_la_revision: {
          runAfter: {}, type: "Query",
          inputs: { from: "@split(outputs('Datos_informe')?['ruta'], ',')", where: "@not(empty(trim(item())))" },
        },
        Para_cada_comentario: {
          runAfter: ok("Comentarios_de_la_revision"), type: "Foreach", foreach: "@body('Comentarios_de_la_revision')",
          actions: {
            Agregar_informe_revision: sp("CreateAttachment", {
              table: L_COM, itemId: "@int(trim(items('Para_cada_comentario')))",
              displayName: `@concat('Informe revisión ', outputs('Datos_informe')?['sello'], ' - ', ${nombreInforme.slice(1)})`,
              body: "@triggerBody()?['file']?['contentBytes']",
            }),
          },
        },
      },
      else: {
        actions: {
          Partes_ruta: {
            runAfter: {}, type: "Compose",
            inputs: {
              carpeta: "@concat('/sites/OPPS/', substring(outputs('Datos_informe')?['ruta'], 0, lastIndexOf(outputs('Datos_informe')?['ruta'], '/')))",
              archivo: "@toLower(last(split(outputs('Datos_informe')?['ruta'], '/')))",
            },
          },
          Hasta_encontrar_comentario: {
            runAfter: ok("Partes_ruta"), type: "Until",
            expression: "@greater(variables('idComentario'), 0)",
            limit: { count: 60, timeout: "PT20M" },
            actions: {
              Esperar_10_segundos: { runAfter: {}, type: "Wait", inputs: { interval: { count: 10, unit: "Second" } } },
              Archivos_de_la_carpeta: http("GET",
                "_api/web/GetFolderByServerRelativePath(decodedurl='@{encodeUriComponent(replace(outputs('Partes_ruta')?['carpeta'], '''', ''''''))}')/Files?$select=Name,ListItemAllFields/ComentariosImagenId&$expand=ListItemAllFields",
                ok("Esperar_10_segundos")),
              Archivo_editado: {
                runAfter: { Archivos_de_la_carpeta: ["Succeeded", "Failed"] }, type: "Query",
                inputs: {
                  from: "@coalesce(body('Archivos_de_la_carpeta')?['value'], json('[]'))",
                  where: "@and(equals(toLower(item()?['Name']), outputs('Partes_ruta')?['archivo']), greater(coalesce(item()?['ListItemAllFields']?['ComentariosImagenId'], 0), 0))",
                },
              },
              Hay_comentario: {
                runAfter: ok("Archivo_editado"), type: "If",
                expression: { and: [{ greater: ["@length(body('Archivo_editado'))", 0] }] },
                actions: {
                  Obtener_comentario: http("GET",
                    `_api/web/lists(guid'${L_COM}')/items(@{first(body('Archivo_editado'))?['ListItemAllFields']?['ComentariosImagenId']})?$select=ID,Created`),
                  Es_de_este_envio: {
                    runAfter: ok("Obtener_comentario"), type: "If",
                    // Creado a partir de 15 min antes de este envío: el de un rechazo anterior es más viejo.
                    expression: { and: [{ greaterOrEquals: ["@ticks(body('Obtener_comentario')?['Created'])", "@ticks(addMinutes(trigger()?['startTime'], -15))"] }] },
                    actions: {
                      Guardar_idComentario: {
                        runAfter: {}, type: "SetVariable",
                        inputs: { name: "idComentario", value: "@body('Obtener_comentario')?['ID']" },
                      },
                    },
                    else: { actions: {} },
                  },
                },
                else: { actions: {} },
              },
            },
          },
          Se_encontro_comentario: {
            runAfter: ok("Hasta_encontrar_comentario"), type: "If",
            expression: { and: [{ greater: ["@variables('idComentario')", 0] }] },
            actions: {
              Agregar_informe_edicion: sp("CreateAttachment", {
                table: L_COM, itemId: "@variables('idComentario')",
                displayName: `@concat('Informe edición - ', ${nombreInforme.slice(1)})`,
                body: "@triggerBody()?['file']?['contentBytes']",
              }),
            },
            else: {
              actions: {
                Sin_comentario: {
                  runAfter: {}, type: "Terminate",
                  inputs: { runStatus: "Failed", runError: { code: "SinComentario", message: "@concat('No se encontró el comentario de la edición ', outputs('Datos_informe')?['ruta'])" } },
                },
              },
            },
          },
        },
      },
    },
  },
);

// ---------------------------------------------------------------------------------------------------------------
// OPPSeliminarProyecto (IDProyecto): solo si sigue NUEVO (Pendiente por asignar especialista, sin especialista OPP-S y
// sin comentarios). Recicla la carpeta del proyecto en OPPSrepositorio (con sus archivos y páginas), los archivos
// sueltos con ese ProyID y el elemento de OPPSproyectos. Todo queda en la papelera de reciclaje del sitio.
// ---------------------------------------------------------------------------------------------------------------
const idProy = "@{int(triggerBody()?['text'])}";
const eliminar = base(
  disparadorApp({ text: texto("IDProyecto", "ID del proyecto en OPPSproyectos") }, ["text"]),
  {
    Obtener_proyecto: sp("GetItem", { table: L_PROY, id: "@int(triggerBody()?['text'])" }),
    Es_nuevo: {
      runAfter: ok("Obtener_proyecto"), type: "If",
      expression: {
        and: [
          { equals: ["@outputs('Obtener_proyecto')?['body/Estado/Value']", "Pendiente por asignar especialista"] },
          { equals: ["@empty(outputs('Obtener_proyecto')?['body/Encargado_OPPS'])", true] },
          { equals: ["@length(coalesce(outputs('Obtener_proyecto')?['body/Comentarios'], json('[]')))", 0] },
        ],
      },
      actions: {
        Carpetas_del_proyecto: http("GET",
          `_api/web/lists(guid'${L_REPO}')/items?$select=ID,FileRef&$filter=ProyIDId eq ${idProy} and FSObjType eq 1&$top=5000`),
        Para_cada_carpeta: {
          runAfter: ok("Carpetas_del_proyecto"), type: "Foreach", foreach: "@body('Carpetas_del_proyecto')?['value']",
          actions: {
            Reciclar_carpeta: http("POST", `_api/web/lists(guid'${L_REPO}')/items(@{items('Para_cada_carpeta')?['ID']})/recycle()`),
          },
        },
        Archivos_sueltos: http("GET",
          `_api/web/lists(guid'${L_REPO}')/items?$select=ID,FileRef&$filter=ProyIDId eq ${idProy} and FSObjType eq 0&$top=5000`,
          ok("Para_cada_carpeta")),
        Para_cada_archivo: {
          runAfter: ok("Archivos_sueltos"), type: "Foreach", foreach: "@body('Archivos_sueltos')?['value']",
          actions: {
            Reciclar_archivo: http("POST", `_api/web/lists(guid'${L_REPO}')/items(@{items('Para_cada_archivo')?['ID']})/recycle()`),
          },
        },
        Reciclar_proyecto: http("POST", `_api/web/lists(guid'${L_PROY}')/items(${idProy})/recycle()`, ok("Para_cada_archivo")),
        Responder_eliminado: respuesta({ resultado: "eliminado", mensaje: "El proyecto y sus archivos se enviaron a la papelera de reciclaje del sitio OPPS." }, ok("Reciclar_proyecto")),
      },
      else: {
        actions: {
          Responder_no_nuevo: respuesta({ resultado: "no", mensaje: "El proyecto ya no es nuevo (tiene especialista, comentarios o cambió de estado). No se eliminó." }, {}),
        },
      },
    },
    Responder_error: respuesta({ resultado: "error", mensaje: "No se pudo eliminar el proyecto. Intente de nuevo o avise al administrador." },
      { Es_nuevo: ["Failed", "TimedOut"] }),
  },
);
// Si falla al obtener el proyecto (por ejemplo, ya no existe) también se responde a la app.
eliminar.actions.Responder_error.runAfter = { Es_nuevo: ["Failed", "TimedOut", "Skipped"] };

// ---------------------------------------------------------------------------------------------------------------
// OPPStmpTiposDiseno (temporal): opciones nuevas de ConceptualFinal. Se ejecuta una vez y se elimina.
// ---------------------------------------------------------------------------------------------------------------
const tipos = base(
  { manual: { type: "Request", kind: "Button", inputs: { schema: { type: "object", properties: {}, required: [] } } } },
  {
    Cambiar_opciones_ConceptualFinal: sp("HttpRequest", {
      "parameters/method": "POST",
      "parameters/uri": `_api/web/lists(guid'${L_PROY}')/fields/getbyinternalnameortitle('ConceptualFinal')`,
      "parameters/headers": { Accept: "application/json;odata=verbose", "Content-Type": "application/json;odata=verbose", "IF-MATCH": "*", "X-HTTP-Method": "MERGE" },
      "parameters/body": JSON.stringify({ __metadata: { type: "SP.FieldChoice" }, Choices: { __metadata: { type: "Collection(Edm.String)" }, results: ["Diseño conceptual", "Diseño final ACP", "Diseño final contratista"] } }),
    }),
    Leer_opciones: http("GET", `_api/web/lists(guid'${L_PROY}')/fields/getbyinternalnameortitle('ConceptualFinal')?$select=Choices,FillInChoice`, ok("Cambiar_opciones_ConceptualFinal")),
  },
);

// ---------------------------------------------------------------------------------------------------------------
// OPPStmpPruebasPP5 (temporal, SOLO LECTURA): ejecuta las mismas consultas de los dos flujos nuevos sobre un caso real
// (la edición del 16/11, proyecto 159, comentario 102) para comprobarlas antes de usarlas. Se ejecuta una vez y se elimina.
// ---------------------------------------------------------------------------------------------------------------
const bucle = informe.actions.Es_revision.else.actions.Hasta_encontrar_comentario.actions;
const pruebas = base(
  { manual: { type: "Request", kind: "Button", inputs: { schema: { type: "object", properties: {}, required: [] } } } },
  {
    Datos_informe: { runAfter: {}, type: "Compose", inputs: { ruta: "OPPSrepositorio/Proyecto 1_Conceptual_16_11_2026_19_06/5029-206 - LARGE WEDGE (DRI) - 04/5029-206 - LARGE WEDGE (DRI) - 04_1_img.svg" } },
    Partes_ruta: { ...informe.actions.Es_revision.else.actions.Partes_ruta, runAfter: ok("Datos_informe") },
    Archivos_de_la_carpeta: { ...bucle.Archivos_de_la_carpeta, runAfter: ok("Partes_ruta") },
    Archivo_editado: { ...bucle.Archivo_editado, runAfter: ok("Archivos_de_la_carpeta") },
    Obtener_comentario: { ...bucle.Hay_comentario.actions.Obtener_comentario, runAfter: ok("Archivo_editado") },
    Carpetas_del_proyecto: { ...eliminar.actions.Es_nuevo.actions.Carpetas_del_proyecto, runAfter: ok("Obtener_comentario") },
    Archivos_sueltos: { ...eliminar.actions.Es_nuevo.actions.Archivos_sueltos, runAfter: ok("Carpetas_del_proyecto") },
    Leer_opciones: { ...tipos.actions.Leer_opciones, runAfter: ok("Archivos_sueltos") },
  },
);
// En la prueba el proyecto es el 159 (el de la edición del 16/11).
for (const n of ["Carpetas_del_proyecto", "Archivos_sueltos"]) {
  const a = JSON.parse(JSON.stringify(pruebas.actions[n]));
  a.inputs.parameters["parameters/uri"] = a.inputs.parameters["parameters/uri"].replace(idProy, "159");
  pruebas.actions[n] = a;
}

for (const [nombre, def] of [["OPPSinformeAdjunto", informe], ["OPPSeliminarProyecto", eliminar], ["OPPStmpTiposDiseno", tipos], ["OPPStmpPruebasPP5", pruebas]]) {
  fs.writeFileSync(`${OUT}/${nombre}.json`, JSON.stringify({ displayName: nombre, definition: def, connectionReferences: conexiones }, null, 2));
  console.log("escrito", `${OUT}/${nombre}.json`);
}
