// Sube el manual en partes binarias (Crear archivo) y las une en SharePoint concatenando su base64
// (cada parte mide un múltiplo de 3 bytes, así base64(A+B) = base64(A)+base64(B)). Luego borra las partes.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITIO = "https://pancanal.sharepoint.com/sites/OPPS";
const CARPETA = "/Shared Documents";
const SR = "/sites/OPPS/Shared Documents";
const NOMBRE = "Manual_usuario_OPP-S.pdf";
const buf = fs.readFileSync("D:/ClaudeTemp/OPPS-final/manual/Manual_usuario_OPP-S.pdf");
const TAM = 999_999;
const partes = [];
for (let o = 0; o < buf.length; o += TAM) partes.push(buf.subarray(o, o + TAM));
const nombreParte = i => `_manual_opps_parte_${i + 1}.bin`;
const sp = (op, parameters, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: SITIO, ...parameters }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op },
    authentication: "@parameters('$authentication')" } });
const http = (metodo, uri, runAfter = {}) => sp("HttpRequest", { "parameters/method": metodo, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const temporal = (nombre, actions, resultado) => ejecutarTemporal({ nombre, connectionReferences: CONEXIONES.sharepoint, actions, resultado });

console.log("bytes", buf.length, "partes", partes.length);
// 1) Partes binarias.
for (const [i, p] of partes.entries()) {
  const r = await temporal(`OPPS_manual_bin_${i + 1}`, {
    Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/octet-stream", "$content": p.toString("base64") } },
    Crear_parte: sp("CreateFile", { folderPath: CARPETA, name: nombreParte(i), body: "@outputs('Datos')" }, { Datos: ["Succeeded"] }),
  }, { tam: "@body('Crear_parte')?['Size']", ruta: "@body('Crear_parte')?['Path']" });
  console.log(`parte ${i + 1}:`, r.estado, JSON.stringify(r.salida), "| esperado", p.length);
  if (r.estado !== "Succeeded" || Number(r.salida?.tam) !== p.length) throw new Error("parte incorrecta " + (i + 1));
}
// 2) Unir: leer cada parte, concatenar su base64 y crear el PDF (reemplaza el archivo dañado anterior, que va a la papelera).
const acciones = {
  Cancelar_carga_anterior: http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${NOMBRE}')/CancelUpload(uploadId=guid'057281fa-7b5f-4eb5-a80b-c5e0f710973f')`),
};
acciones.Papelera_anterior = http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${NOMBRE}')/recycle()`, { Cancelar_carga_anterior: ["Succeeded", "Failed"] });
let prev = "Papelera_anterior";
partes.forEach((_, i) => {
  acciones[`Leer_${i + 1}`] = sp("GetFileContentByPath", { path: `${CARPETA}/${nombreParte(i)}`, inferContentType: false }, { [prev]: ["Succeeded", "Failed"] });
  prev = `Leer_${i + 1}`;
});
acciones.Unir = { type: "Compose", runAfter: { [prev]: ["Succeeded"] },
  inputs: { "$content-type": "application/pdf", "$content": `@{concat(${partes.map((_, i) => `body('Leer_${i + 1}')?['$content']`).join(", ")})}` } };
acciones.Crear_pdf = sp("CreateFile", { folderPath: CARPETA, name: NOMBRE, body: "@outputs('Unir')" }, { Unir: ["Succeeded"] });
prev = "Crear_pdf";
partes.forEach((_, i) => {
  acciones[`Borrar_parte_${i + 1}`] = http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${nombreParte(i)}')/recycle()`, { [prev]: ["Succeeded"] });
  prev = `Borrar_parte_${i + 1}`;
});
const u = await temporal("OPPS_manual_unir", acciones, { tam: "@body('Crear_pdf')?['Size']", ruta: "@body('Crear_pdf')?['Path']", papelera: "@outputs('Papelera_anterior')?['statusCode']" });
console.log("unir:", u.estado, JSON.stringify(u.salida), "| local", buf.length);
