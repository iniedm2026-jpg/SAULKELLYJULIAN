// Crea DxfASvg.osts en «Office Scripts» del OneDrive de la cuenta (flujo temporal que se borra) y devuelve su id.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const contenido = fs.readFileSync("DxfASvg.osts");
const r = await ejecutarTemporal({ nombre: "OPPS_subir_osts", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/octet-stream", "$content": contenido.toString("base64") } },
    Crear: { type: "OpenApiConnection", runAfter: { Datos: ["Succeeded"] }, inputs: { parameters: { dataset: OD, folderPath: "/Documents/Documents/Office Scripts", name: "DxfASvg.osts", body: "@outputs('Datos')" },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "CreateFile" }, authentication: "@parameters('$authentication')" } },
    Item: spGet(OD, "_api/v2.0/drive/root:/Documents/Office Scripts/DxfASvg.osts?$select=id,name,size", { Crear: ["Succeeded", "Failed"] }),
  },
  resultado: { crear: "@body('Crear')?['Path']", tam: "@body('Crear')?['Size']", item: "@body('Item')", err: "@outputs('Crear')?['statusCode']" } });
console.log(r.estado, JSON.stringify(r.salida), "| local", contenido.length);
