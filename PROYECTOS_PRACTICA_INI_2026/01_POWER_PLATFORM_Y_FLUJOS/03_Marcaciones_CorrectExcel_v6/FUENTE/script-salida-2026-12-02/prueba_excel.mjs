// Prueba real en Excel Online (flujo temporal que se borra): plantilla de marcaciones + 84 filas reales de INI-PY (23–29/11)
// → Fórmulas (producción) → copia de PRUEBA del script nuevo → leer filas → borrar archivo y script de prueba.
import fs from "node:fs";
import { ejecutarTemporal } from "./flujo_temporal_largo.mjs";
const OD = "https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com";
const SITIO = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const XL = { source: "sites/pancanal.sharepoint.com,d2fa0199-ea48-4ff3-a4bc-5cd0b19d3d58,44963e75-9a74-4de8-b9fc-89657d391cfc", drive: "b!mQH60kjq80-kvFzQsZ09WHU-lkR0muhNufyJZX05HPxpao0EKbAySYHTAw6RfOUk" };
const NOMBRE_SCRIPT = "PRUEBA_SalidaNoMarcada.osts";
const R = JSON.parse(fs.readFileSync("D:/ClaudeTemp/marcaciones/inipy-2026-12-01/sem_08584055668846526182299389184CU04/Add_a_row_into_a_table.repeticiones.json", "utf8"));
const items = R.map(r => r.inputsLink.parameters.item);
const sp = (op, parameters, runAfter) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const xl = (op, parameters, runAfter) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters: { ...XL, ...parameters }, host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: op }, authentication: "@parameters('$authentication')" } });
const spHttp = (site, method, uri, runAfter) => sp("HttpRequest", { dataset: site, "parameters/method": method, "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } }, runAfter);
const SIEMPRE = ["Succeeded", "Failed", "Skipped", "TimedOut"];
const FILE = "@outputs('CrearPrueba')?['body/Id']";
const r = await ejecutarTemporal({
  nombre: "MARC_prueba_salida_no_marcada",
  connectionReferences: {
    shared_sharepointonline: { connectionName: "d991022512f4426b83cdc04b1f790f98", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", tier: "NotSpecified" },
    shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" },
  },
  actions: {
    LimpiarAntes: sp("HttpRequest", { dataset: SITIO, "parameters/method": "POST", "parameters/uri": "_api/web/GetFolderByServerRelativeUrl('/sites/InventariodeEquipo/Prueba Marcaciones/_PRUEBA_salida_no_marcada')/recycle()", "parameters/headers": { Accept: "application/json;odata=nometadata" } }, {}),
    DatosScript: { type: "Compose", runAfter: { LimpiarAntes: SIEMPRE }, inputs: { "$content-type": "application/octet-stream", "$content": fs.readFileSync("dayoff.nuevo.osts").toString("base64") } },
    SubirScript: sp("CreateFile", { dataset: OD, folderPath: "/Documents/Documents/Office Scripts", name: NOMBRE_SCRIPT, body: "@outputs('DatosScript')" }, { DatosScript: ["Succeeded"] }),
    ItemScript: spHttp(OD, "GET", `_api/v2.0/drive/root:/Documents/Office Scripts/${NOMBRE_SCRIPT}?$select=id,name,size`, { SubirScript: ["Succeeded"] }),
    Plantilla: sp("GetFileContent", { dataset: SITIO, id: "%252fShared%2bDocuments%252fTemplates%252fmarcacionesTemplate.xlsx", inferContentType: true }, { ItemScript: ["Succeeded"] }),
    CrearPrueba: sp("CreateFile", { dataset: SITIO, folderPath: "/Prueba Marcaciones/_PRUEBA_salida_no_marcada", name: `Prueba_INI-PY_${Date.now()}.xlsx`, body: "@body('Plantilla')" }, { Plantilla: ["Succeeded"] }),
    Espera: { type: "Wait", runAfter: { CrearPrueba: ["Succeeded"] }, inputs: { interval: { count: 45, unit: "Second" } } },
    P_Script7: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMAO7WC5476CJRC3LGY2ZJ7XEYGV" }, { Espera: ["Succeeded"] }),
    P_Idioma: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMC6KHAXSNX7FBDKB5C6IW4E72ZG" }, { P_Script7: ["Succeeded"] }),
    P_Idcolumn: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMEO4YTXD5CCHBG3OMNIRDF5OL3R" }, { P_Idioma: ["Succeeded"] }),
    P_DiasLibres: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMCZRCSIPIYTINFJKL3XZDZWZKP7" }, { P_Idcolumn: ["Succeeded"] }),
    P_Duplicados: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMGEE7RM4VYKB5GLTT5LXMCDUD33" }, { P_DiasLibres: ["Succeeded"] }),
    Filas: { type: "Compose", runAfter: { P_Duplicados: ["Succeeded"] }, inputs: items },
    Agregar: { type: "Foreach", foreach: "@outputs('Filas')", runAfter: { Filas: ["Succeeded"] }, runtimeConfiguration: { concurrency: { repetitions: 1 } },
      actions: { Fila: (a => (a.inputs.retryPolicy = { type: "fixed", count: 4, interval: "PT20S" }, a))(xl("AddRowV2", { file: FILE, table: "AutoTable", item: "@item()" }, {})) } },
    Formulas: xl("RunScriptProd", { file: FILE, scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMC4TVUGJNDHZFHKJGROYKAGAIHS" }, { Agregar: ["Succeeded"] }),
    NuevoDayOff: xl("RunScriptProd", { file: FILE, scriptId: "@{concat('ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F', body('ItemScript')?['id'])}", ScriptParameters: {} }, { Formulas: ["Succeeded"] }),
    Listar: xl("GetItems", { file: FILE, table: "AutoTable" }, { NuevoDayOff: ["Succeeded"] }),
    BorrarPrueba: sp("HttpRequest", { dataset: SITIO, "parameters/method": "POST", "parameters/uri": "@{concat('_api/web/GetFileByServerRelativeUrl(''/sites/InventariodeEquipo', body('CrearPrueba')?['Path'], ''')/recycle()')}", "parameters/headers": { Accept: "application/json;odata=nometadata" } }, { Listar: SIEMPRE }),
    BorrarScript: spHttp(OD, "DELETE", "@{concat('_api/v2.0/drive/items/', body('ItemScript')?['id'])}", { BorrarPrueba: SIEMPRE }),
  },
  resultado: {
    script: "@body('ItemScript')", agregar: "@actions('Agregar')?['status']", crear: "@outputs('CrearPrueba')?['body']", borrarDetalle: "@outputs('BorrarPrueba')?['body']", errFila: "@string(first(result('Agregar')))", limpiarAntes: "@actions('LimpiarAntes')?['status']", prep: "@createArray(actions('P_Script7')?['status'], actions('P_Idioma')?['status'], actions('P_Idcolumn')?['status'], actions('P_DiasLibres')?['status'], actions('P_Duplicados')?['status'])", errPrep: "@string(outputs('P_Script7'))",
    formulas: "@if(equals(actions('Formulas')?['status'],'Succeeded'), body('Formulas')?['result'], outputs('Formulas'))",
    dayoff: "@if(equals(actions('NuevoDayOff')?['status'],'Succeeded'), body('NuevoDayOff')?['result'], outputs('NuevoDayOff'))",
    filas: "@body('Listar')?['value']",
    borrarPrueba: "@actions('BorrarPrueba')?['status']", borrarScript: "@outputs('BorrarScript')?['statusCode']",
  },
});
fs.writeFileSync("resultado_prueba_excel.json", JSON.stringify(r, null, 1));
const s = r.salida || {};
console.log("estado:", r.estado, "| filas agregadas:", s.agregar, "| script prueba:", JSON.stringify(s.script));
console.log("preparación:", JSON.stringify(s.prep)); if (JSON.stringify(s.prep).includes("Failed")) console.log(String(s.errPrep).slice(0, 800));
console.log("Fórmulas:", JSON.stringify(s.formulas).slice(0, 300));
console.log("DayOff nuevo:", JSON.stringify(s.dayoff).slice(0, 400));
const f = s.filas || []; console.log("filas en Excel:", f.length, "| personas:", new Set(f.map(x => x["Employee Name"])).size);
for (const x of f) if (String(x.Notes || "").includes("Salida no marcada")) console.log("  ", x["Employee Name"], x.Date, "entrada", x["Clock In Time"], "salida", x["Clock Out Time"], "fin turno", x["Shift End Time"], "horas", x["Hours Worked"], "|", x.Notes);
console.log("limpieza: antes", s.limpiarAntes, "| archivo", s.borrarPrueba, "| script", s.borrarScript, "| id archivo", s.crear);
if (s.borrarPrueba !== "Succeeded") console.log("borrar:", JSON.stringify(s.borrarDetalle).slice(0, 400));
if (s.agregar !== "Succeeded") console.log("error fila:", String(s.errFila).slice(0, 1500));
