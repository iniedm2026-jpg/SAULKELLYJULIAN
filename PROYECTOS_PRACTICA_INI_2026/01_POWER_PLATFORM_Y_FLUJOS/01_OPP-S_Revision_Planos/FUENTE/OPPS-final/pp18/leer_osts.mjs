// Solo lectura: script de Office CrearZipHtml (formato .osts) y carpeta donde está, en el OneDrive de la cuenta.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const ID = "01ZI33NMDBFJLRQZPONJBZV6ZFDWUYTWIJ";
const r = await ejecutarTemporal({ nombre: "OPPS_leer_osts", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Item: spGet(OD, `_api/v2.0/drive/items/${ID}?$select=id,name,parentReference,size,file`),
    Hermanos: spGet(OD, `_api/v2.0/drive/items/${ID}/../children?$select=id,name,size`, { Item: ["Succeeded", "Failed"] }),
    Contenido: spGet(OD, `_api/v2.0/drive/items/${ID}/content`, { Hermanos: ["Succeeded", "Failed"] }),
  },
  resultado: { item: "@body('Item')", hermanos: "@body('Hermanos')", contenido: "@body('Contenido')", err: "@outputs('Hermanos')?['statusCode']" } });
fs.writeFileSync("osts_leido.json", JSON.stringify(r, null, 1));
const s = r.salida || {};
console.log(r.estado, JSON.stringify(s.item).slice(0, 500));
console.log("hermanos", s.err, JSON.stringify(s.hermanos).slice(0, 1500));
console.log("contenido:", (typeof s.contenido === "string" ? s.contenido : JSON.stringify(s.contenido)).slice(0, 1500));
