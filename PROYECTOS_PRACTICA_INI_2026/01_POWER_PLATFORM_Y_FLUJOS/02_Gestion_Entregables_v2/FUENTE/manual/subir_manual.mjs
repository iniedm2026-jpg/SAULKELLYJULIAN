// Sube el manual en partes binarias (Crear archivo) y las une en SharePoint concatenando su base64
// (cada parte mide un múltiplo de 3 bytes, así base64(A+B) = base64(A)+base64(B)). Luego manda las partes a la papelera.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITIO = "https://pancanal.sharepoint.com/sites/ENTgestionEntregables";
const CARPETA = "/Shared Documents";
const SR = "/sites/ENTgestionEntregables/Shared Documents";
const NOMBRE = "Manual_usuario_Gestion_Entregables.pdf";
const buf = fs.readFileSync("D:/ClaudeTemp/Entregables/manual/Manual_usuario_Gestion_Entregables.pdf");
const TAM = 999_999;
const partes = [];
for (let o = 0; o < buf.length; o += TAM) partes.push(buf.subarray(o, o + TAM));
const nombreParte = i => `_manual_ent_parte_${i + 1}.bin`;
const sp = (op, parameters, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: SITIO, ...parameters }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op },
    authentication: "@parameters('$authentication')" } });
const http = (metodo, uri, runAfter = {}) => sp("HttpRequest", { "parameters/method": metodo, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const temporal = (nombre, actions, resultado) => ejecutarTemporal({ nombre, connectionReferences: CONEXIONES.sharepoint, actions, resultado });

console.log("bytes", buf.length, "partes", partes.length);
for (const [i, p] of partes.entries()) {
  const r = await temporal(`ENT_manual_bin_${i + 1}`, {
    Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/octet-stream", "$content": p.toString("base64") } },
    Crear_parte: sp("CreateFile", { folderPath: CARPETA, name: nombreParte(i), body: "@outputs('Datos')" }, { Datos: ["Succeeded"] }),
  }, { tam: "@body('Crear_parte')?['Size']", ruta: "@body('Crear_parte')?['Path']" });
  console.log(`parte ${i + 1}:`, r.estado, JSON.stringify(r.salida), "| esperado", p.length);
  if (r.estado !== "Succeeded" || Number(r.salida?.tam) !== p.length) throw new Error("parte incorrecta " + (i + 1));
}
const acciones = { Papelera_anterior: http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${NOMBRE}')/recycle()`) };
let prev = "Papelera_anterior";
partes.forEach((_, i) => { acciones[`Leer_${i + 1}`] = sp("GetFileContentByPath", { path: `${CARPETA}/${nombreParte(i)}`, inferContentType: false }, { [prev]: ["Succeeded", "Failed"] }); prev = `Leer_${i + 1}`; });
acciones.Unir = { type: "Compose", runAfter: { [prev]: ["Succeeded"] },
  inputs: { "$content-type": "application/pdf", "$content": `@{concat(${partes.map((_, i) => `body('Leer_${i + 1}')?['$content']`).join(", ")})}` } };
acciones.Crear_pdf = sp("CreateFile", { folderPath: CARPETA, name: NOMBRE, body: "@outputs('Unir')" }, { Unir: ["Succeeded"] });
prev = "Crear_pdf";
partes.forEach((_, i) => { acciones[`Borrar_parte_${i + 1}`] = http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${nombreParte(i)}')/recycle()`, { [prev]: ["Succeeded"] }); prev = `Borrar_parte_${i + 1}`; });
const u = await temporal("ENT_manual_unir", acciones, { tam: "@body('Crear_pdf')?['Size']", ruta: "@body('Crear_pdf')?['Path']", papelera: "@outputs('Papelera_anterior')?['statusCode']" });
console.log("unir:", u.estado, JSON.stringify(u.salida), "| local", buf.length);
