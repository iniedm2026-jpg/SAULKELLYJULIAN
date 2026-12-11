// OPPScreateSupEncargados: las búsquedas por correo solo toman filas de trabajo (OPPS o INI),
// así una fila con Seccion = Admin nunca se reescribe como OPPS/INI.
// Uso: node supencargados.mjs <carpeta destino> [probar]
import fs from "node:fs";
import path from "node:path";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";

const ORIGEN = "D:/FLUJOS OPPS/backup final/flujos/OPPScreateSupEncargados__0bc40847-9883-422f-9dc3-b3cfaf710088.json";
const SOLO_TRABAJO = " and (Seccion eq 'OPPS' or Seccion eq 'INI')";
const [destino, modo] = process.argv.slice(2);

const snap = JSON.parse(fs.readFileSync(ORIGEN, "utf8"));
const acciones = snap.definition.actions;
const cambios = [];
for (const [nombre, campo] of [["Get_items_OPPS", "text"], ["Get_items_INI", "text_1"]]) {
  const p = acciones[nombre].inputs.parameters;
  const antes = `Email eq '@{triggerBody()?['${campo}']}'`;
  if (p.$filter !== antes) throw new Error(`${nombre}: filtro inesperado ${p.$filter}`);
  p.$filter = antes + SOLO_TRABAJO;
  cambios.push({ accion: nombre, antes, despues: p.$filter });
}
fs.mkdirSync(destino, { recursive: true });
fs.writeFileSync(path.join(destino, path.basename(ORIGEN)), JSON.stringify(snap, null, 2));
console.log(JSON.stringify(cambios, null, 2));

if (modo === "probar") {
  // Prueba de solo lectura con el mismo conector (GetItems) y el filtro nuevo.
  const getItems = (correo, runAfter = {}) => ({
    type: "OpenApiConnection", runAfter,
    inputs: {
      parameters: { dataset: "https://pancanal.sharepoint.com/sites/OPPS", table: "61031f68-c626-41e3-8141-6981e945fa30", $filter: `Email eq '${correo}'` + SOLO_TRABAJO, $top: 1 },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetItems" },
      authentication: "@parameters('$authentication')",
    },
  });
  const r = await ejecutarTemporal({
    nombre: "probar_filtro_encargados",
    actions: { Ini: getItems("caejaen@pancanal.com"), Opps: getItems("est-kreyes@pancanal.com", { Ini: ["Succeeded", "Failed"] }), Nadie: getItems("nadie@pancanal.com", { Opps: ["Succeeded", "Failed"] }) },
    resultado: {
      ini: "@body('Ini')?['value']?[0]?['ID']", iniSeccion: "@body('Ini')?['value']?[0]?['Seccion']?['Value']",
      opps: "@body('Opps')?['value']?[0]?['ID']", oppsSeccion: "@body('Opps')?['value']?[0]?['Seccion']?['Value']",
      nadie: "@length(coalesce(body('Nadie')?['value'], createArray(1, 2, 3)))",
      error: "@coalesce(body('Ini')?['error'], body('Opps')?['error'], body('Nadie')?['error'])",
    },
    connectionReferences: CONEXIONES.sharepoint,
  });
  console.log(JSON.stringify(r, null, 2));
}
