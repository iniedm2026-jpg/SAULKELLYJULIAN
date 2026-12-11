// Sube el manual a la biblioteca Documentos (Shared Documents) del sitio OPPS con un flujo temporal (se borra al terminar).
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const ruta = "D:/ClaudeTemp/OPPS-final/manual/Manual_usuario_OPP-S.pdf";
const b64 = fs.readFileSync(ruta).toString("base64");
console.log("tamaño base64:", b64.length);
const r = await ejecutarTemporal({
  nombre: "OPPS_subir_manual",
  connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Datos: { type: "Compose", runAfter: {}, inputs: { "$content-type": "application/pdf", "$content": b64 } },
    Crear_archivo: { type: "OpenApiConnection", runAfter: { Datos: ["Succeeded"] },
      inputs: { parameters: { dataset: "https://pancanal.sharepoint.com/sites/OPPS", folderPath: "/Shared Documents", name: "Manual_usuario_OPP-S.pdf", body: "@outputs('Datos')" },
        host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "CreateFile" },
        authentication: "@parameters('$authentication')" } },
  },
  resultado: { archivo: "@body('Crear_archivo')" },
});
console.log("estado:", r.estado, "| salida:", JSON.stringify(r.salida).slice(0, 800));
