// Solo lectura: metadatos y contenido de los Office Scripts DayOff+ID+Change+ErrorMarcaciones y Fórmulas (flujo temporal que se borra).
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const ids = { dayoff: "01ZI33NMCSZ2THJJGDKBH2SKFFHLG7VEWG", formulas: "01ZI33NMC4TVUGJNDHZFHKJGROYKAGAIHS" };
const acciones = {}; let prev = null;
for (const [k, id] of Object.entries(ids)) {
  acciones[`M_${k}`] = spGet(OD, `_api/v2.0/drive/items/${id}?$select=id,name,size,lastModifiedDateTime,parentReference,sharepointIds`, prev ? { [prev]: ["Succeeded", "Failed"] } : {}); prev = `M_${k}`;
  acciones[`C_${k}`] = spGet(OD, `_api/web/GetFileById('@{body('M_${k}')?['sharepointIds']?['listItemUniqueId']}')/$value`, { [prev]: ["Succeeded", "Failed"] }); prev = `C_${k}`;
}
const r = await ejecutarTemporal({ nombre: "MARC_leer_scripts", connectionReferences: CONEXIONES.sharepoint, actions: acciones,
  resultado: Object.fromEntries(Object.keys(ids).flatMap(k => [[`meta_${k}`, `@body('M_${k}')`], [`cont_${k}`, `@body('C_${k}')`]])) });
console.log("estado", r.estado);
for (const k of Object.keys(ids)) {
  const m = r.salida?.[`meta_${k}`]; console.log(k, JSON.stringify(m).slice(0, 400));
  const v = r.salida?.[`cont_${k}`]; const t = typeof v === "string" ? v : (v?.["$content"] ? Buffer.from(v["$content"], "base64").toString("utf8") : JSON.stringify(v));
  fs.writeFileSync(`${k}.original.osts`, t); console.log("  guardado", `${k}.original.osts`, t.length);
}
