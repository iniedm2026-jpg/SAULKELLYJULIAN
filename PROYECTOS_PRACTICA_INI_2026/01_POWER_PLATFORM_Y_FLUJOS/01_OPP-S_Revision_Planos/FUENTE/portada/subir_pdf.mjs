// Sube un PDF a SharePoint reemplazando el archivo con el mismo nombre y ruta (partes binarias + unión con un flujo temporal).
// Uso: node subir_pdf.mjs <pdf local> <url del sitio> <ruta relativa al servidor de la carpeta> <nombre> <prefijo de partes>
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const [LOCAL, SITIO, SR, NOMBRE, PREF] = process.argv.slice(2);
const CARPETA = "/Shared Documents";
const buf = fs.readFileSync(LOCAL);
const TAM = 999_999;
const partes = [];
for (let o = 0; o < buf.length; o += TAM) partes.push(buf.subarray(o, o + TAM));
const nombreParte = i => `_${PREF}_parte_${i + 1}.bin`;
const sp = (op, parameters, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: SITIO, ...parameters }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op },
    authentication: "@parameters('$authentication')" } });
const http = (metodo, uri, runAfter = {}) => sp("HttpRequest", { "parameters/method": metodo, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const temporal = (nombre, actions, resultado) => ejecutarTemporal({ nombre, connectionReferences: CONEXIONES.sharepoint, actions, resultado });
console.log(NOMBRE, "bytes", buf.length, "partes", partes.length);
for (const [i, p] of partes.entries()) {
  const r = await temporal(`${PREF}_bin_${i + 1}`, {
    Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/octet-stream", "$content": p.toString("base64") } },
    Crear_parte: sp("CreateFile", { folderPath: CARPETA, name: nombreParte(i), body: "@outputs('Datos')" }, { Datos: ["Succeeded"] }),
  }, { tam: "@body('Crear_parte')?['Size']" });
  console.log(`parte ${i + 1}:`, r.estado, JSON.stringify(r.salida), "| esperado", p.length);
  if (r.estado !== "Succeeded" || Number(r.salida?.tam) !== p.length) throw new Error("parte incorrecta " + (i + 1));
}
const acciones = {}; let prev = null;
partes.forEach((_, i) => { acciones[`Leer_${i + 1}`] = sp("GetFileContentByPath", { path: `${CARPETA}/${nombreParte(i)}`, inferContentType: false }, prev ? { [prev]: ["Succeeded"] } : {}); prev = `Leer_${i + 1}`; });
acciones.Unir = { type: "Compose", runAfter: { [prev]: ["Succeeded"] },
  inputs: { "$content-type": "application/pdf", "$content": `@{concat(${partes.map((_, i) => `body('Leer_${i + 1}')?['$content']`).join(", ")})}` } };
// Sin papelera previa: CreateFile sobrescribe y conserva el historial de versiones.
acciones.Crear_pdf = sp("CreateFile", { folderPath: CARPETA, name: NOMBRE, body: "@outputs('Unir')" }, { Unir: ["Succeeded"] });
prev = "Crear_pdf";
partes.forEach((_, i) => { acciones[`Borrar_parte_${i + 1}`] = http("POST", `_api/web/GetFileByServerRelativeUrl('${SR}/${nombreParte(i)}')/recycle()`, { [prev]: ["Succeeded"] }); prev = `Borrar_parte_${i + 1}`; });
const u = await temporal(`${PREF}_unir`, acciones, { tam: "@body('Crear_pdf')?['Size']", ruta: "@body('Crear_pdf')?['Path']" });
console.log("unir:", u.estado, JSON.stringify(u.salida), "| local", buf.length);
