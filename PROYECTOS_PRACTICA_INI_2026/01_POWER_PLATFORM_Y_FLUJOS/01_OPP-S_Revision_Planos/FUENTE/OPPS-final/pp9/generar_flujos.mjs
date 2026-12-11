// PP-9: OPPSdiasfaltantes ya no cambia el Estado: cada día 6:50 actualiza solo Dias_Faltantes (desde la fecha de
// vencimiento, igual que el aviso diario) y, si faltan 5 días o menos (o está vencida), envía un recordatorio con
// prioridad alta. OPPSdiasFaltantesDiario pasa de 7:30 a 6:40 para correr antes (si no, dejaría de enviar sus avisos,
// porque solo avisa cuando ve que los días cambiaron). Ninguna otra acción del diario cambia.
import fs from "node:fs";
const A = "D:/ClaudeTemp/OPPS-final/pp9/flujos_antes", OUT = "D:/ClaudeTemp/OPPS-final/pp9/flujos_nuevos";
fs.mkdirSync(OUT, { recursive: true });
const load = pre => JSON.parse(fs.readFileSync(`${A}/${fs.readdirSync(A).find(x => x.startsWith(pre + "__"))}`, "utf8"));
const copia = o => JSON.parse(JSON.stringify(o));
const guardar = (n, f) => fs.writeFileSync(`${OUT}/${n}.json`, JSON.stringify({ displayName: f.displayName, definition: f.definition, connectionReferences: f.connectionReferences }, null, 2));
const S = ["Succeeded"];
const TZ = "SA Pacific Standard Time";

const diario = load("OPPSdiasFaltantesDiario");
const d = diario.definition.actions;
const loop = d.Para_cada_proyecto.actions;
const tiene = loop.Tiene_fecha_de_vencimiento.actions;
const aviso = tiene.Cambio_desde_la_ultima_ejecucion.actions.Corresponde_aviso.actions;

// ---------- OPPSdiasFaltantesDiario: solo la hora (7:30 -> 6:40) ----------
{
  const f = copia(diario);
  for (const k of ["recurrence", "evaluatedRecurrence"]) f.definition.triggers.Recurrencia_diaria[k].schedule = { hours: ["6"], minutes: [40] };
  guardar("OPPSdiasFaltantesDiario", f);
}

// ---------- OPPSdiasfaltantes: días + recordatorio urgente, sin tocar el Estado ----------
{
  const viejo = load("OPPSdiasfaltantes");
  const P = n => `items('Para_cada_proyecto')?['${n}']`;
  const dias = "outputs('Dias_faltantes')";
  const titulo = `if(less(${dias}, 0), concat('Planta arquitectónica vencida hace ', string(mul(${dias}, -1)), ' día(s)'), if(equals(${dias}, 0), 'La fecha de vencimiento es hoy', if(equals(${dias}, 1), 'Falta 1 día para el vencimiento', concat('Faltan ', string(${dias}), ' días para el vencimiento'))))`;
  const td = 'style="padding:10px;border:1px solid #d9d9d9;"', th = 'style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;"';
  const fila = (a, b) => `<tr><td ${td}>${a}</td><td ${td}>${b}</td></tr>`;
  const cuerpo = `<p>Estimados,</p>
<table style="width:100%;border-collapse:collapse;margin:10px 0;"><tbody><tr><td style="background-color:#FDE7E9;border-left:6px solid #A4262C;padding:12px;"><strong>URGENTE: @{${titulo}}.</strong><br>La planta arquitectónica <strong>@{outputs('Datos_proyecto')?['nombre']}</strong> vence el <strong>@{formatDateTime(concat(outputs('Fecha_vencimiento'), 'T00:00:00Z'), 'dd/MM/yyyy')}</strong> y se encuentra en estado <strong>@{outputs('Datos_proyecto')?['estado']}</strong>.<br>Acción pendiente: @{outputs('Responsable_siguiente_accion')?['texto']}</td></tr></tbody></table>
<table style="width:100%;border-collapse:collapse;margin-top:15px;"><tbody><tr><th ${th}>Información General</th><th ${th}>Detalle</th></tr>${[
    fila("Nombre de la Planta Arquitectónica", `@{outputs('Datos_proyecto')?['nombre']}`),
    fila("Descripción", `@{coalesce(${P("Descripcion")}, '')}`),
    fila("Estado actual", `<strong>@{outputs('Datos_proyecto')?['estado']}</strong>`),
    fila("Fecha de vencimiento", `@{formatDateTime(concat(outputs('Fecha_vencimiento'), 'T00:00:00Z'), 'dd/MM/yyyy')}`),
    fila("Días faltantes", `<strong>@{${dias}}</strong>`),
    fila("Supervisor OPP-S", `@{outputs('Datos_proyecto')?['supervisorNombre']}`),
    fila("Especialista OPP-S", `@{if(empty(outputs('Datos_proyecto')?['especialistaNombre']), 'Sin asignar', outputs('Datos_proyecto')?['especialistaNombre'])}`),
    fila("Encargado INI", `@{outputs('Datos_proyecto')?['iniNombre']}`),
  ].join("")}</tbody></table>
<p style="margin-top:18px;">Ingrese a la aplicación OPP-S para completar la acción pendiente.</p><p style="color:#605e5c;font-size:12px;">Recordatorio automático diario de OPP-S (proyectos con 5 días o menos para el vencimiento). No responda este correo.</p>`;

  const urgente = {
    runAfter: { Cambio_de_dias: ["Succeeded", "Failed", "Skipped"] }, type: "If",
    expression: { and: [{ lessOrEquals: [`@${dias}`, 5] }] },
    actions: {
      Responsable_siguiente_accion: { ...copia(aviso.Responsable_siguiente_accion), runAfter: {} },
      Destinatarios_principales: { ...copia(aviso.Destinatarios_principales), runAfter: { Responsable_siguiente_accion: S } },
      Destinatarios_en_copia: { ...copia(aviso.Destinatarios_en_copia), runAfter: { Destinatarios_principales: S } },
      Hay_destinatarios: { runAfter: { Destinatarios_en_copia: S }, type: "If", expression: { and: [{ greater: ["@length(body('Destinatarios_principales'))", 0] }] },
        actions: {
          Enviar_recordatorio_urgente: { runAfter: {}, type: "OpenApiConnection", inputs: { parameters: {
            "emailMessage/To": "@join(body('Destinatarios_principales'), ';')",
            "emailMessage/Cc": "@if(equals(length(body('Destinatarios_en_copia')), 0), null, join(body('Destinatarios_en_copia'), ';'))",
            "emailMessage/Subject": `[ESI] URGENTE - @{${titulo}} - @{outputs('Datos_proyecto')?['nombre']}`,
            "emailMessage/Body": cuerpo, "emailMessage/Importance": "High" },
            host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_office365", connectionName: "shared_office365", operationId: "SendEmailV2" }, authentication: "@parameters('$authentication')" } },
        }, else: { actions: {} } },
    },
    else: { actions: {} },
  };
  const actions = {
    Hoy_Panama: copia(d.Hoy_Panama),
    Obtener_encargados: copia(d.Obtener_encargados),
    Obtener_proyectos_activos: copia(d.Obtener_proyectos_activos),
    Para_cada_proyecto: {
      ...copia(d.Para_cada_proyecto),
      actions: {
        Filtrar_supervisor: copia(loop.Filtrar_supervisor),
        Filtrar_especialista: copia(loop.Filtrar_especialista),
        Filtrar_ini: copia(loop.Filtrar_ini),
        Datos_proyecto: copia(loop.Datos_proyecto),
        Fecha_vencimiento: copia(loop.Fecha_vencimiento),
        Tiene_fecha_de_vencimiento: {
          ...copia(loop.Tiene_fecha_de_vencimiento),
          runAfter: { Fecha_vencimiento: S },
          actions: {
            Dias_faltantes: copia(tiene.Dias_faltantes),
            // Solo la columna Dias_Faltantes; el Estado no se toca.
            Cambio_de_dias: { runAfter: { Dias_faltantes: S }, type: "If", expression: copia(tiene.Cambio_desde_la_ultima_ejecucion.expression),
              actions: { Actualizar_dias_faltantes: { ...copia(tiene.Cambio_desde_la_ultima_ejecucion.actions.Actualizar_dias_faltantes), runAfter: {} } }, else: { actions: {} } },
            Recordatorio_urgente: urgente,
          },
        },
      },
    },
  };
  const def = { ...copia(viejo.definition), triggers: { Recurrencia_diaria_650: { recurrence: { frequency: "Day", interval: 1, timeZone: TZ, schedule: { hours: ["6"], minutes: [50] } }, evaluatedRecurrence: { frequency: "Day", interval: 1, timeZone: TZ, schedule: { hours: ["6"], minutes: [50] } }, type: "Recurrence" } }, actions };
  // Conexiones: SharePoint y Outlook del aviso diario (el flujo viejo no enviaba correos).
  guardar("OPPSdiasfaltantes", { displayName: "OPPSdiasfaltantes", definition: def, connectionReferences: diario.connectionReferences });
  const txt = JSON.stringify(def);
  console.log("diasfaltantes: escribe Estado?", /item\/Estado/.test(txt), "| escribe Dias_Faltantes?", txt.includes("item/Dias_Faltantes"), "| importancia:", (txt.match(/"emailMessage\/Importance":"(\w+)"/) || [])[1]);
}
console.log("ok");
