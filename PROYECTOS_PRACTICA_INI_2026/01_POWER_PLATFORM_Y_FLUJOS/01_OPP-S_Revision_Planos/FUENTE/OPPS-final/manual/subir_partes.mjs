// Sube el manual por partes (StartUpload / ContinueUpload / FinishUpload de SharePoint) con flujos temporales que se borran solos.
import fs from "node:fs";
import crypto from "node:crypto";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITIO = "https://pancanal.sharepoint.com/sites/OPPS";
const CARPETA = "/sites/OPPS/Shared Documents";
const NOMBRE = "Manual_usuario_OPP-S.pdf";
const buf = fs.readFileSync("D:/ClaudeTemp/OPPS-final/manual/Manual_usuario_OPP-S.pdf");
const TAM = 1_000_000;
const partes = [];
for (let o = 0; o < buf.length; o += TAM) partes.push({ offset: o, datos: buf.subarray(o, o + TAM) });
const id = crypto.randomUUID();
console.log("bytes", buf.length, "partes", partes.length, "uploadId", id);
const http = (metodo, uri, cuerpo, runAfter = {}) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: { dataset: SITIO, "parameters/method": metodo, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" }, ...(cuerpo !== undefined ? { "parameters/body": cuerpo } : {}) },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" } });
const archivo = `_api/web/GetFileByServerRelativeUrl('${CARPETA}/${NOMBRE}')`;
for (const [i, p] of partes.entries()) {
  const ultima = i === partes.length - 1;
  const op = i === 0 ? `StartUpload(uploadId=guid'${id}')` : ultima ? `FinishUpload(uploadId=guid'${id}',fileOffset=${p.offset})` : `ContinueUpload(uploadId=guid'${id}',fileOffset=${p.offset})`;
  const actions = { Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/octet-stream", "$content": p.datos.toString("base64") } } };
  let prev = "Datos";
  if (i === 0) {
    actions.Crear_vacio = http("POST", `_api/web/GetFolderByServerRelativeUrl('${CARPETA}')/Files/add(url='${NOMBRE}',overwrite=true)`, "", { Datos: ["Succeeded"] });
    prev = "Crear_vacio";
  }
  actions.Parte = http("POST", `${archivo}/${op}`, "@outputs('Datos')", { [prev]: ["Succeeded"] });
  const r = await ejecutarTemporal({ nombre: `OPPS_manual_parte_${i + 1}`, connectionReferences: CONEXIONES.sharepoint, actions,
    resultado: { parte: "@body('Parte')", estadoParte: "@outputs('Parte')?['statusCode']", crear: i === 0 ? "@outputs('Crear_vacio')?['statusCode']" : "" } });
  console.log(`parte ${i + 1}/${partes.length} (${op.split("(")[0]}):`, r.estado, JSON.stringify(r.salida).slice(0, 300));
  if (r.estado !== "Succeeded") throw new Error("falló la parte " + (i + 1));
}
// Comprobación: tamaño del archivo en SharePoint.
const v = await ejecutarTemporal({ nombre: "OPPS_manual_verificar", connectionReferences: CONEXIONES.sharepoint,
  actions: { Ver: http("GET", `${archivo}?$select=Length,ServerRelativeUrl,TimeLastModified`) }, resultado: "@body('Ver')" });
console.log("verificación:", v.estado, JSON.stringify(v.salida), "| local:", buf.length);
