// Solo lectura (flujo temporal que se borra): estructura y datos de la lista de cumpleaños y de la de feriados.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const CUMP = "https://pancanal.sharepoint.com/sites/CumpleaosdivisionINI", TT = "https://pancanal.sharepoint.com/sites/TestTeam";
const LC = "/sites/CumpleaosdivisionINI/Lists/Lista cumpleaeros INI";
const campos = "Fields?$filter=Hidden eq false and ReadOnlyField eq false&$select=Title,InternalName,TypeAsString";
const r = await ejecutarTemporal({ nombre: "OBS_leer_listas", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    C_lista: spGet(CUMP, `_api/web/GetList('${LC}')?$select=Title,Id,ItemCount`),
    C_campos: spGet(CUMP, `_api/web/GetList('${LC}')/${campos}`, { C_lista: ["Succeeded", "Failed"] }),
    C_items: spGet(CUMP, `_api/web/GetList('${LC}')/items?$top=500`, { C_campos: ["Succeeded", "Failed"] }),
    F_lista: spGet(TT, `_api/web/lists(guid'8b058874-06cc-490e-acc1-05fa8658cfc6')?$select=Title,Id,ItemCount`, { C_items: ["Succeeded", "Failed"] }),
    F_campos: spGet(TT, `_api/web/lists(guid'8b058874-06cc-490e-acc1-05fa8658cfc6')/${campos}`, { F_lista: ["Succeeded", "Failed"] }),
    F_items: spGet(TT, `_api/web/lists(guid'8b058874-06cc-490e-acc1-05fa8658cfc6')/items?$top=500&$orderby=Fecha`, { F_campos: ["Succeeded", "Failed"] }),
  },
  resultado: { C_lista: "@body('C_lista')", C_campos: "@body('C_campos')", C_items: "@body('C_items')", F_lista: "@body('F_lista')", F_campos: "@body('F_campos')", F_items: "@body('F_items')" } });
fs.writeFileSync("listas.json", JSON.stringify(r, null, 1));
console.log(r.estado);
const s = r.salida || {};
console.log("CUMPLEAÑOS:", JSON.stringify(s.C_lista));
console.log((s.C_campos?.value || []).map(f => `${f.Title}=${f.InternalName}(${f.TypeAsString})`).join(" | "));
console.log("FERIADOS:", JSON.stringify(s.F_lista));
console.log((s.F_campos?.value || []).map(f => `${f.Title}=${f.InternalName}(${f.TypeAsString})`).join(" | "));
