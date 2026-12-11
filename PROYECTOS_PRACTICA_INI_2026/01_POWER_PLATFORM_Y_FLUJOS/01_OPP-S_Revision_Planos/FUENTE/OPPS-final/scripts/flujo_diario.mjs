// Construye el flujo nuevo OPPSdiasFaltantesDiario: actualiza Dias_Faltantes cada mañana y envía recordatorios semanales.
import fs from "node:fs";

export const ENLACE_APP = "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&sourcetime=1793037381608";
const ENLACE_HTML = ENLACE_APP.replace(/&/g, "&amp;");
const SITIO = "https://pancanal.sharepoint.com/sites/OPPS";
const LISTA = "be121953-9e1f-452d-b92a-fb760c3d72aa"; // OPPSproyectos
const ENCARGADOS = "61031f68-c626-41e3-8141-6981e945fa30"; // OPPSencargados
const SP = "shared_sharepointonline";
const O365 = "shared_office365";
const auth = "@parameters('$authentication')";
const host = (api, op) => ({ apiId: `/providers/Microsoft.PowerApps/apis/${api}`, connectionName: api, operationId: op });
const it = c => `items('Para_cada_proyecto')?['${c}']`;
const comp = (inputs, runAfter) => ({ type: "Compose", runAfter, inputs });
const celda = "padding:10px;border:1px solid #d9d9d9;";
const fila = (etiqueta, valor) => `    <tr>
        <td style="${celda}">${etiqueta}</td>
        <td style="${celda}">${valor}</td>
    </tr>`;
const encabezado = (a, b) => `    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;${celda}text-align:left;">${a}</th>
        <th style="background-color:#003e6b;color:#ffffff;${celda}text-align:left;">${b}</th>
    </tr>`;
const BOTON = `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <td align="center" bgcolor="#003e6b" style="background-color:#003e6b;padding:10px 24px;border:1px solid #d9d9d9;">
            <a href="${ENLACE_HTML}" target="_blank" style="color:#ffffff;font-weight:bold;text-decoration:none;">Abrir la aplicación OPP-S</a>
        </td>
    </tr>
</tbody></table>`;

// Opciones de prueba (solo para validar antes de publicar): desplazar "hoy" y redirigir todos los correos a un buzón.
export function construir({ desplazarDias = 0, soloCorreo = "", prefijoPrueba = "" } = {}) {
  const hoy = desplazarDias
    ? `@formatDateTime(addDays(convertFromUtc(utcNow(), 'SA Pacific Standard Time'), ${desplazarDias}), 'yyyy-MM-dd')`
    : "@convertFromUtc(utcNow(), 'SA Pacific Standard Time', 'yyyy-MM-dd')";
  const fecha = c => `@{formatDateTime(concat(outputs('${c}'), 'T00:00:00Z'), 'dd/MM/yyyy')}`;
  const persona = rol => `@{if(empty(outputs('Datos_proyecto')?['${rol}']), 'Sin asignar', concat(outputs('Datos_proyecto')?['${rol}Nombre'], ' (', outputs('Datos_proyecto')?['${rol}'], ')'))}`;
  // Correo y nombre de cada participante: columna proyectada (Email) y persona de OPPSencargados.
  const correo = c => `@toLower(trim(coalesce(${it(c)}?['Value'], '')))`;
  const nombre = (filtro, c) => `@coalesce(first(body('${filtro}'))?['Encargado']?['DisplayName'], ${it(c)}?['Value'], '')`;
  const filtrar = (nombreAccion, columna, runAfter) => ({
    type: "Query", runAfter,
    inputs: { from: "@outputs('Obtener_encargados')?['body/value']", where: `@equals(item()?['ID'], ${it(columna)}?['Id'])` },
  });

  const cuerpo = `<p>Estimados,</p>

@{outputs('Mensaje_aviso')}

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
${encabezado("Información General", "Detalle")}
${fila("Nombre de la Planta Arquitectónica", "@{outputs('Datos_proyecto')?['nombre']}")}
${fila("Descripción", `@{${it("Descripcion")}}`)}
${fila("Estado actual", "<strong>@{outputs('Datos_proyecto')?['estado']}</strong>")}
${fila("Tipo de Revisión", `@{${it("ConceptualFinal")}?['Value']}`)}
${fila("Fecha de Recepción", fecha("Fecha_inicio"))}
${fila("Fecha de Vencimiento", fecha("Fecha_vencimiento"))}
${fila("@{if(less(outputs('Dias_faltantes'), 0), 'Días de Atraso', 'Días Restantes')}", "<strong>@{if(less(outputs('Dias_faltantes'), 0), mul(outputs('Dias_faltantes'), -1), outputs('Dias_faltantes'))}</strong>")}
${fila("Semanas Transcurridas", "@{div(outputs('Dias_transcurridos'), 7)}")}
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
${encabezado("Responsable", "Asignación")}
${fila("Supervisor OPP-S", persona("supervisor"))}
${fila("Especialista Encargado (OPP-S)", persona("especialista"))}
${fila("Ingeniero Encargado (INI)", persona("ini"))}
</tbody></table>

<br>

<p>
<strong>Acción requerida:</strong> @{outputs('Responsable_siguiente_accion')?['texto']}
</p>

<p>
Se le solicita dar seguimiento oportuno a las actividades pendientes mediante el siguiente link directo a la aplicación OPP-S: <a href="${ENLACE_HTML}" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPP-S</a>
</p>

${BOTON}

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>`;

  // Mensaje principal según el tipo de aviso, en un recuadro de color (amarillo, rojo o azul).
  const recuadro = (fondo, borde, texto) =>
    `<table style="width:100%;border-collapse:collapse;margin:10px 0;"><tbody><tr><td style="background-color:${fondo};border-left:6px solid ${borde};padding:12px;">${texto}</td></tr></tbody></table>`;
  const nombreHtml = "<strong>@{outputs('Datos_proyecto')?['nombre']}</strong>";
  const venceHtml = `<strong>${fecha("Fecha_vencimiento")}</strong>`;
  const estadoHtml = "<strong>@{outputs('Datos_proyecto')?['estado']}</strong>";
  const msjSemana = recuadro("#FFF4CE", "#C19C00",
    `<strong>@{outputs('Asunto_e_importancia')?['titulo']}.</strong><br>La planta arquitectónica ${nombreHtml} vence el ${venceHtml} y se encuentra en estado ${estadoHtml}. Se solicita completar las actividades pendientes antes de esa fecha.`);
  const msjAtraso = recuadro("#FDE7E9", "#A4262C",
    `<strong>Recordatorio: planta arquitectónica con atraso.</strong><br>Han transcurrido <strong>@{div(outputs('Dias_transcurridos'), 7)} semana(s)</strong> desde la recepción de la planta arquitectónica ${nombreHtml}. Su fecha de vencimiento fue el ${venceHtml} y acumula <strong>@{mul(outputs('Dias_faltantes'), -1)} día(s) de atraso</strong>; sigue en estado ${estadoHtml}. Se solicita atender las actividades pendientes a la brevedad.`);
  const msjSemanal = recuadro("#DEECF9", "#0F6CBD",
    `<strong>Recordatorio semanal.</strong><br>Ha(n) transcurrido <strong>@{div(outputs('Dias_transcurridos'), 7)} semana(s)</strong> desde la recepción de la planta arquitectónica ${nombreHtml}, que se encuentra en estado ${estadoHtml}. @{if(equals(outputs('Dias_faltantes'), 0), '<strong>La fecha de vencimiento es hoy.</strong>', concat('Restan <strong>', string(outputs('Dias_faltantes')), ' día(s)</strong> para la fecha de vencimiento (', formatDateTime(concat(outputs('Fecha_vencimiento'), 'T00:00:00Z'), 'dd/MM/yyyy'), ').'))}`);

  const estado = "outputs('Datos_proyecto')?['estado']";
  return {
    $schema: "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
    contentVersion: "1.0.0.0",
    parameters: { $authentication: { defaultValue: {}, type: "SecureObject" }, $connections: { defaultValue: {}, type: "Object" } },
    triggers: {
      Recurrencia_diaria: {
        type: "Recurrence",
        recurrence: { frequency: "Day", interval: 1, timeZone: "SA Pacific Standard Time", startTime: "2026-10-28T06:00:00", schedule: { hours: ["6"], minutes: [0] } },
        description: "Todos los días a las 6:00 a. m., hora de Panamá.",
      },
    },
    actions: {
      Hoy_Panama: comp(hoy, {}),
      Obtener_encargados: {
        type: "OpenApiConnection", runAfter: { Hoy_Panama: ["Succeeded"] },
        description: "Directorio de participantes (para mostrar sus nombres en el correo).",
        inputs: { parameters: { dataset: SITIO, table: ENCARGADOS, $top: 5000 }, host: host(SP, "GetItems"), authentication: auth },
      },
      Obtener_proyectos_activos: {
        type: "OpenApiConnection", runAfter: { Obtener_encargados: ["Succeeded"] },
        description: "Proyectos que todavía no están completados.",
        inputs: { parameters: { dataset: SITIO, table: LISTA, $filter: "Estado ne 'Completado'", $top: 5000 }, host: host(SP, "GetItems"), authentication: auth },
      },
      Para_cada_proyecto: {
        type: "Foreach", runAfter: { Obtener_proyectos_activos: ["Succeeded"] },
        foreach: "@outputs('Obtener_proyectos_activos')?['body/value']",
        runtimeConfiguration: { concurrency: { repetitions: 1 } },
        actions: {
          Filtrar_supervisor: filtrar("Filtrar_supervisor", "Supervisor_OPPS", {}),
          Filtrar_especialista: filtrar("Filtrar_especialista", "Encargado_OPPS", { Filtrar_supervisor: ["Succeeded"] }),
          Filtrar_ini: filtrar("Filtrar_ini", "Encargado_INI", { Filtrar_especialista: ["Succeeded"] }),
          Datos_proyecto: comp({
            id: `@${it("ID")}`,
            nombre: `@first(split(coalesce(${it("No")}, ''), '_'))`,
            estado: `@coalesce(${it("Estado")}?['Value'], '')`,
            supervisor: correo("Supervisor_OPPS_x003a__x0020_Ema"),
            supervisorNombre: nombre("Filtrar_supervisor", "Supervisor_OPPS_x003a__x0020_Ema"),
            especialista: correo("Encargado_OPPS_x003a__x0020_Emai"),
            especialistaNombre: nombre("Filtrar_especialista", "Encargado_OPPS_x003a__x0020_Emai"),
            ini: correo("Encargado_INI_x003a__x0020_Email"),
            iniNombre: nombre("Filtrar_ini", "Encargado_INI_x003a__x0020_Email"),
            diasGuardados: `@trim(coalesce(${it("Dias_Faltantes")}, ''))`,
          }, { Filtrar_ini: ["Succeeded"] }),
          Fecha_vencimiento: comp(`@if(empty(${it("Fecha_vencimiento")}), '', substring(${it("Fecha_vencimiento")}, 0, 10))`, { Datos_proyecto: ["Succeeded"] }),
          // Fecha de recepción = fecha de creación en hora de Panamá (Recibido_OPPS se guarda con la fecha UTC).
          Fecha_inicio: comp(`@convertFromUtc(${it("Created")}, 'SA Pacific Standard Time', 'yyyy-MM-dd')`, { Fecha_vencimiento: ["Succeeded"] }),
          Dias_transcurridos: comp("@div(sub(ticks(concat(outputs('Hoy_Panama'), 'T00:00:00Z')), ticks(concat(outputs('Fecha_inicio'), 'T00:00:00Z'))), 864000000000)", { Fecha_inicio: ["Succeeded"] }),
          Tiene_fecha_de_vencimiento: {
            type: "If", runAfter: { Dias_transcurridos: ["Succeeded"] },
            description: "Sin fecha de vencimiento no hay días faltantes que calcular.",
            expression: { and: [{ not: { equals: ["@outputs('Fecha_vencimiento')", ""] } }] },
            actions: {
              Dias_faltantes: comp("@div(sub(ticks(concat(outputs('Fecha_vencimiento'), 'T00:00:00Z')), ticks(concat(outputs('Hoy_Panama'), 'T00:00:00Z'))), 864000000000)", {}),
              Cambio_desde_la_ultima_ejecucion: {
                type: "If", runAfter: { Dias_faltantes: ["Succeeded"] },
                description: "Solo se actualiza y se avisa si el valor guardado es distinto: una segunda ejecución el mismo día no repite correos.",
                expression: { and: [{ not: { equals: ["@outputs('Datos_proyecto')?['diasGuardados']", "@string(outputs('Dias_faltantes'))"] } }] },
                actions: {
                  Actualizar_dias_faltantes: {
                    type: "OpenApiConnection", runAfter: {},
                    description: "Solo escribe Dias_Faltantes. Nunca toca Estado.",
                    inputs: { parameters: { dataset: SITIO, table: LISTA, id: "@outputs('Datos_proyecto')?['id']", "item/Dias_Faltantes": "@{string(outputs('Dias_faltantes'))}" }, host: host(SP, "PatchItem"), authentication: auth },
                  },
                  // 'semana': entra en la última semana (7 días o menos). Normalmente el día en que faltan 7;
                  // si ese día no hubo ejecución, en la siguiente (el valor guardado todavía era mayor que 7);
                  // y si el proyecto se creó con 7 días o menos de plazo, en la primera ejecución tras crearlo:
                  // mientras el flujo no lo haya actualizado, el valor guardado es el plazo de creación
                  // (= días faltantes + días transcurridos), aunque esa primera ejecución llegue tarde.
                  Tipo_de_aviso: comp(
                    "@if(and(lessOrEquals(outputs('Dias_faltantes'), 7), greaterOrEquals(outputs('Dias_faltantes'), 0), or(equals(outputs('Dias_faltantes'), 7), greater(if(empty(outputs('Datos_proyecto')?['diasGuardados']), 0, float(outputs('Datos_proyecto')?['diasGuardados'])), 7), lessOrEquals(outputs('Dias_transcurridos'), 1), equals(outputs('Datos_proyecto')?['diasGuardados'], string(add(outputs('Dias_faltantes'), outputs('Dias_transcurridos')))))), 'semana', if(and(greater(outputs('Dias_transcurridos'), 0), equals(mod(outputs('Dias_transcurridos'), 7), 0)), if(less(outputs('Dias_faltantes'), 0), 'atraso', 'semanal'), ''))",
                    { Actualizar_dias_faltantes: ["Succeeded"] }),
                  Corresponde_aviso: {
                    type: "If", runAfter: { Tipo_de_aviso: ["Succeeded"] },
                    expression: { and: [{ not: { equals: ["@outputs('Tipo_de_aviso')", ""] } }] },
                    actions: {
                      Responsable_siguiente_accion: comp({
                        clave: `@if(equals(${estado}, 'Pendiente por asignar especialista'), 'supervisor', if(or(equals(${estado}, 'En revisión'), equals(${estado}, 'Comentarios rechazados')), 'especialista', if(startsWith(${estado}, 'Pendiente'), 'ini', 'todos')))`,
                        texto: `@if(equals(${estado}, 'Pendiente por asignar especialista'), 'el Supervisor OPP-S debe asignar el especialista encargado de la revisión (opción «Asignar especialista»).', if(equals(${estado}, 'En revisión'), 'el Especialista OPP-S debe indicar los dispositivos y finalizar la revisión (opción «Finalizar revisión»).', if(equals(${estado}, 'Comentarios rechazados'), 'el Especialista OPP-S debe corregir las imágenes rechazadas y reenviarlas a aprobación.', if(startsWith(${estado}, 'Pendiente'), 'el Ingeniero Encargado (INI) debe evaluar las imágenes (opción «Aprobar / rechazar»).', 'todos los responsables deben revisar el estado de la planta en la aplicación.'))))`,
                      }, {}),
                      Destinatarios_principales: {
                        type: "Query", runAfter: { Responsable_siguiente_accion: ["Succeeded"] },
                        description: "Quien debe actuar según el estado (si falta, el Supervisor OPP-S).",
                        inputs: {
                          from: "@if(equals(outputs('Responsable_siguiente_accion')?['clave'], 'supervisor'), createArray(outputs('Datos_proyecto')?['supervisor']), if(equals(outputs('Responsable_siguiente_accion')?['clave'], 'especialista'), createArray(if(empty(outputs('Datos_proyecto')?['especialista']), outputs('Datos_proyecto')?['supervisor'], outputs('Datos_proyecto')?['especialista'])), if(equals(outputs('Responsable_siguiente_accion')?['clave'], 'ini'), createArray(if(empty(outputs('Datos_proyecto')?['ini']), outputs('Datos_proyecto')?['supervisor'], outputs('Datos_proyecto')?['ini'])), createArray(outputs('Datos_proyecto')?['supervisor'], outputs('Datos_proyecto')?['especialista'], outputs('Datos_proyecto')?['ini']))))",
                          where: "@not(empty(item()))",
                        },
                      },
                      Destinatarios_en_copia: {
                        type: "Query", runAfter: { Destinatarios_principales: ["Succeeded"] },
                        description: "El resto de los participantes, sin repetir a los principales.",
                        inputs: {
                          from: "@union(createArray(outputs('Datos_proyecto')?['supervisor'], outputs('Datos_proyecto')?['especialista'], outputs('Datos_proyecto')?['ini']), createArray(outputs('Datos_proyecto')?['supervisor'], outputs('Datos_proyecto')?['especialista'], outputs('Datos_proyecto')?['ini']))",
                          where: "@and(not(empty(item())), not(contains(body('Destinatarios_principales'), item())))",
                        },
                      },
                      Asunto_e_importancia: comp({
                        // Título del aviso de última semana: "Falta una semana" el día exacto; si se envía
                        // después (ejecución pendiente), indica los días que faltan de verdad.
                        titulo: "@if(equals(outputs('Dias_faltantes'), 7), 'Falta una semana para el vencimiento', if(equals(outputs('Dias_faltantes'), 0), 'La fecha de vencimiento es hoy', if(equals(outputs('Dias_faltantes'), 1), 'Falta 1 día para el vencimiento', concat('Faltan ', string(outputs('Dias_faltantes')), ' días para el vencimiento'))))",
                        asunto: `@concat('${prefijoPrueba}[ESI] ', if(equals(outputs('Tipo_de_aviso'), 'semana'), if(equals(outputs('Dias_faltantes'), 7), 'Falta una semana para el vencimiento', if(equals(outputs('Dias_faltantes'), 0), 'La fecha de vencimiento es hoy', if(equals(outputs('Dias_faltantes'), 1), 'Falta 1 día para el vencimiento', concat('Faltan ', string(outputs('Dias_faltantes')), ' días para el vencimiento')))), if(equals(outputs('Tipo_de_aviso'), 'atraso'), 'Recordatorio: Planta Arquitectónica con atraso', 'Recordatorio semanal de Planta Arquitectónica')), ' - ', outputs('Datos_proyecto')?['nombre'])`,
                        // Importancia máxima solo para "falta una semana"; atraso y semanal son recordatorios.
                        importancia: "@if(equals(outputs('Tipo_de_aviso'), 'semana'), 'High', 'Normal')",
                      }, { Destinatarios_en_copia: ["Succeeded"] }),
                      Mensaje_semana: comp(msjSemana, { Asunto_e_importancia: ["Succeeded"] }),
                      Mensaje_atraso: comp(msjAtraso, { Mensaje_semana: ["Succeeded"] }),
                      Mensaje_semanal: comp(msjSemanal, { Mensaje_atraso: ["Succeeded"] }),
                      Mensaje_aviso: comp(
                        "@if(equals(outputs('Tipo_de_aviso'), 'semana'), outputs('Mensaje_semana'), if(equals(outputs('Tipo_de_aviso'), 'atraso'), outputs('Mensaje_atraso'), outputs('Mensaje_semanal')))",
                        { Mensaje_semanal: ["Succeeded"] }),
                      Hay_destinatarios: {
                        type: "If", runAfter: { Mensaje_aviso: ["Succeeded"] },
                        expression: { and: [{ greater: ["@length(body('Destinatarios_principales'))", 0] }] },
                        actions: {
                          Enviar_aviso: {
                            type: "OpenApiConnection", runAfter: {},
                            inputs: {
                              parameters: {
                                "emailMessage/To": soloCorreo || "@join(body('Destinatarios_principales'), ';')",
                                "emailMessage/Cc": soloCorreo
                                  ? `@if(equals(length(body('Destinatarios_en_copia')), 0), null, '${soloCorreo}')`
                                  : "@if(equals(length(body('Destinatarios_en_copia')), 0), null, join(body('Destinatarios_en_copia'), ';'))",
                                "emailMessage/Subject": "@outputs('Asunto_e_importancia')?['asunto']",
                                "emailMessage/Body": cuerpo,
                                "emailMessage/Importance": "@outputs('Asunto_e_importancia')?['importancia']",
                              },
                              host: host(O365, "SendEmailV2"), authentication: auth,
                            },
                          },
                        },
                        else: { actions: {} },
                      },
                    },
                    else: { actions: {} },
                  },
                },
                else: { actions: {} },
              },
            },
            else: { actions: {} },
          },
        },
      },
    },
  };
}

export const CONEXIONES_FLUJO = {
  shared_sharepointonline: { connectionName: "shared-sharepointonl-3538674a-4124-4dcf-ac56-75fb35460c0e", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" },
  shared_office365: { connectionName: "shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_office365", tier: "NotSpecified" },
};

if (process.argv[1] && process.argv[1].replace(/\\/g, "/").split("/").pop() === "flujo_diario.mjs" && process.argv[2]) {
  const snap = { displayName: "OPPSdiasFaltantesDiario", state: "Started", definition: construir(), connectionReferences: CONEXIONES_FLUJO };
  fs.writeFileSync(process.argv[2], JSON.stringify(snap, null, 2));
  console.log("Escrito", process.argv[2], JSON.stringify(snap).length, "bytes");
}
