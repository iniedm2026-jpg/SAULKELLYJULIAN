// Reemplaza el contenido de DayOff+ID+Change+ErrorMarcaciones.osts (mismo archivo y mismo id) y verifica leyendo de vuelta.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const NOMBRE = "DayOff+ID+Change+ErrorMarcaciones.osts", ID = "01ZI33NMCSZ2THJJGDKBH2SKFFHLG7VEWG";
const contenido = fs.readFileSync("dayoff.nuevo.osts");
const r = await ejecutarTemporal({ nombre: "MARC_aplicar_salida_no_marcada", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Antes: spGet(OD, `_api/v2.0/drive/items/${ID}?$select=id,name,size,lastModifiedDateTime`),
    Datos: { type: "Compose", runAfter: { Antes: ["Succeeded"] }, inputs: { "$content-type": "application/octet-stream", "$content": contenido.toString("base64") } },
    Subir: { type: "OpenApiConnection", runAfter: { Datos: ["Succeeded"] }, inputs: { parameters: { dataset: OD, folderPath: "/Documents/Documents/Office Scripts", name: NOMBRE, body: "@outputs('Datos')" },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "CreateFile" }, authentication: "@parameters('$authentication')" } },
    Despues: spGet(OD, `_api/v2.0/drive/items/${ID}?$select=id,name,size,lastModifiedDateTime,sharepointIds`, { Subir: ["Succeeded", "Failed"] }),
    Leer: spGet(OD, `_api/web/GetFileById('@{body('Despues')?['sharepointIds']?['listItemUniqueId']}')/$value`, { Despues: ["Succeeded", "Failed"] }),
  },
  resultado: { antes: "@body('Antes')", subir: "@outputs('Subir')?['statusCode']", subirErr: "@outputs('Subir')?['body']", despues: "@body('Despues')", leido: "@body('Leer')" } });
const s = r.salida || {};
const leido = typeof s.leido === "string" ? s.leido : (s.leido?.["$content"] ? Buffer.from(s.leido["$content"], "base64").toString("utf8") : JSON.stringify(s.leido));
fs.writeFileSync("dayoff.publicado.osts", leido);
console.log("estado:", r.estado, "| subir:", s.subir);
console.log("antes:", JSON.stringify({ id: s.antes?.id, size: s.antes?.size, mod: s.antes?.lastModifiedDateTime }));
console.log("después:", JSON.stringify({ id: s.despues?.id, size: s.despues?.size, mod: s.despues?.lastModifiedDateTime }));
console.log("mismo id:", s.despues?.id === ID, "| contenido publicado = probado:", leido === contenido.toString("utf8"));
if (s.subir !== 200) console.log("error:", JSON.stringify(s.subirErr).slice(0, 800));
