// Prueba de SOLO LECTURA: ejecuta en un flujo temporal las mismas expresiones de ENTcrearEntregable (sigla, código,
// carpeta, nombre del archivo, editores y destinatarios) con datos de ejemplo. No escribe en SharePoint ni envía correos.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const def = JSON.parse(fs.readFileSync("D:/ClaudeTemp/Entregables/flujos_nuevos/ENTcrearEntregable.json", "utf8")).definition;
const usar = ["Ahora", "Sigla", "Enviar", "Codigo", "Carpeta", "Extension", "Nombre_archivo", "Editores", "Correos_editores", "Nombres_editores", "Editores_emails"];
const casos = [
  { text: "Planta: eléctrica / 704 #2 <final>", text_2: "Plano final y especificaciones", text_4: "CAEJAEN@pancanal.com", text_5: "Carlos Jaen", text_7: "est-kreyes@pancanal.com", text_8: "Kelly Reyes",
    text_10: JSON.stringify([{ Email: "est-jfumarola@pancanal.com", Nombre: "Julian Fumarola", Seccion: "INIEEE" }, { Email: "caejaen@pancanal.com", Nombre: "Carlos (repetido)", Seccion: "INIEDM" }]),
    text_11: "Sí", file: { name: "Plano Final v3.1 (rev).dwg" } },
  { text: "Informe de cargas", text_2: "Informe técnico", text_4: "caejaen@pancanal.com", text_5: "Carlos Jaen", text_7: "est-kreyes@pancanal.com", text_8: "Kelly Reyes", text_10: "[]", text_11: "No", file: { name: "LEEME" } },
];
for (const [i, caso] of casos.entries()) {
  const acciones = { Datos: { type: "Compose", runAfter: {}, inputs: caso } };
  let prev = "Datos";
  for (const k of usar) {
    const a = JSON.parse(JSON.stringify(def.actions[k]).replace(/triggerBody\(\)/g, "outputs('Datos')"));
    a.runAfter = { [prev]: ["Succeeded"] }; acciones[k] = a; prev = k;
  }
  acciones.Para_crear = { type: "Compose", runAfter: { [prev]: ["Succeeded"] }, inputs: { ResponsableActualEmails: def.actions.Crear_entregable.inputs.parameters["item/ResponsableActualEmails"].replace(/triggerBody\(\)/g, "outputs('Datos')"), ResponsableActualNombres: def.actions.Crear_entregable.inputs.parameters["item/ResponsableActualNombres"].replace(/triggerBody\(\)/g, "outputs('Datos')"), Estado: def.actions.Crear_entregable.inputs.parameters["item/Estado/Value"] } };
  const r = await ejecutarTemporal({ nombre: `ENT_prueba_nombres_${i + 1}`, connectionReferences: CONEXIONES.sharepoint, actions: acciones, resultado: Object.fromEntries([...usar, "Para_crear"].map(k => [k, `@coalesce(body('${k}'), outputs('${k}'))`])) });
  console.log(`\n### caso ${i + 1}: ${r.estado}`);
  for (const [k, v] of Object.entries(r.salida || {})) if (k !== "Ahora") console.log(" ", k.padEnd(18), JSON.stringify(v));
}
