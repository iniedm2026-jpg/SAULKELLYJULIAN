// Solo lectura: contenido de los .osts por REST ($value).
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const nombres = ["CrearZipHtml.osts", "ActualizarTICKETS.osts"];
const acciones = {}; let prev = null;
nombres.forEach((n, i) => { acciones[`L${i}`] = spGet(OD, `_api/web/GetFileByServerRelativeUrl('/personal/caejaen_pancanal_com/Documents/Documents/Office Scripts/${n}')/$value`, prev ? { [prev]: ["Succeeded", "Failed"] } : {}); prev = `L${i}`; });
const r = await ejecutarTemporal({ nombre: "OPPS_leer_osts3", connectionReferences: CONEXIONES.sharepoint, actions: acciones,
  resultado: Object.fromEntries(nombres.map((n, i) => [n, `@body('L${i}')`])) });
for (const n of nombres) { const v = r.salida?.[n]; const t = typeof v === "string" ? v : (v?.["$content"] ? Buffer.from(v["$content"], "base64").toString("utf8") : JSON.stringify(v)); fs.writeFileSync(n, t); console.log("==", n, t.length); console.log(t.slice(0, 2500)); }
