// Prueba de la versión nueva de OPPSdiasfaltantes en un flujo temporal: SIN escribir en SharePoint (se quita la
// actualización de días), umbral 30 días (para que el proyecto activo de 20 días dispare el correo) y correo SOLO a
// caejaen@pancanal.com. El flujo temporal se borra al terminar.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const def = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/pp9/flujos_nuevos/OPPSdiasfaltantes.json", "utf8")).definition;
const a = JSON.parse(JSON.stringify(def.actions));
const t = a.Para_cada_proyecto.actions.Tiene_fecha_de_vencimiento.actions;
t.Cambio_de_dias.actions = { Sin_escribir: { type: "Compose", runAfter: {}, inputs: "no se escribe en la prueba" } };
t.Recordatorio_urgente.expression = { and: [{ lessOrEquals: ["@outputs('Dias_faltantes')", 100000] }] };
const env = t.Recordatorio_urgente.actions.Hay_destinatarios.actions.Enviar_recordatorio_urgente.inputs.parameters;
env["emailMessage/Subject"] = "[PRUEBA - no requiere acción] " + env["emailMessage/Subject"];
env["emailMessage/Body"] = "<p><b>PRUEBA técnica. Destinatarios reales serían: Para @{join(body('Destinatarios_principales'), '; ')} / CC @{join(body('Destinatarios_en_copia'), '; ')}</b></p>" + env["emailMessage/Body"];
env["emailMessage/To"] = "caejaen@pancanal.com";
delete env["emailMessage/Cc"];
const s = JSON.stringify(a);
if (/Dias_Faltantes"\s*:/.test(s) || /PatchItem/.test(s)) throw new Error("la prueba todavía escribe en SharePoint");
a.Obtener_proyectos_activos.inputs.parameters["$filter"] = "Fecha_vencimiento ne null"; a.Obtener_proyectos_activos.inputs.parameters["$orderby"] = "ID desc"; a.Obtener_proyectos_activos.inputs.parameters["$top"] = 1;
const r = await ejecutarTemporal({ nombre: "OPPS_prueba_dias_urgente", connectionReferences: { ...CONEXIONES.sharepoint, ...CONEXIONES.outlook }, actions: a,
  resultado: { proyectos: "@length(outputs('Obtener_proyectos_activos')?['body/value'])", primero: "@first(outputs('Obtener_proyectos_activos')?['body/value'])?['No']" } });
console.log("estado:", r.estado, "| salida:", JSON.stringify(r.salida));
