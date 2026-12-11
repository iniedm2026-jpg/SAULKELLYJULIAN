// Solo lectura: lista de scripts de Office y contenido de CrearZipHtml.osts.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const r = await ejecutarTemporal({ nombre: "OPPS_leer_osts2", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Hijos: spGet(OD, `_api/v2.0/drive/items/01ZI33NMFBTYVFI3VUKVEYA6PIM7RF36IM/children?$select=id,name,size,lastModifiedDateTime`),
    Contenido: { type: "OpenApiConnection", runAfter: { Hijos: ["Succeeded", "Failed"] }, inputs: { parameters: { dataset: OD, path: "/Documents/Office Scripts/CrearZipHtml.osts", inferContentType: false },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetFileContentByPath" }, authentication: "@parameters('$authentication')" } },
  },
  resultado: { hijos: "@body('Hijos')", contenido: "@body('Contenido')" } });
const s = r.salida || {};
console.log(r.estado, JSON.stringify((s.hijos?.value || []).map(h => [h.name, h.id, h.size])));
const c = s.contenido?.["$content"] ? Buffer.from(s.contenido["$content"], "base64").toString("utf8") : JSON.stringify(s.contenido);
fs.writeFileSync("CrearZipHtml.osts", c);
console.log(c.slice(0, 3000));
