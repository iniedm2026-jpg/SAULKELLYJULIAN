// Envía a la papelera la carpeta de prueba _PRUEBA_salida_no_marcada (biblioteca Prueba Marcaciones) y verifica.
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITIO = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const CARP = "/sites/InventariodeEquipo/Prueba Marcaciones/_PRUEBA_salida_no_marcada";
const http = (method, uri, headers, runAfter) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters: { dataset: SITIO, "parameters/method": method, "parameters/uri": uri, "parameters/headers": headers },
  host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" }, authentication: "@parameters('$authentication')" } });
const r = await ejecutarTemporal({ nombre: "MARC_limpiar_prueba", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Antes: spGet(SITIO, `_api/web/GetFolderByServerRelativeUrl('${CARP}')/Files?$select=Name`),
    Papelera: http("POST", `_api/web/GetFolderByServerRelativeUrl('${CARP}')/recycle()`, { Accept: "application/json;odata=nometadata", "Content-Type": "application/json;odata=nometadata" }, { Antes: ["Succeeded", "Failed"] }),
    Despues: spGet(SITIO, `_api/web/GetFolderByServerRelativeUrl('${CARP}')/Exists`, { Papelera: ["Succeeded", "Failed"] }),
  },
  resultado: { antes: "@body('Antes')", papelera: "@outputs('Papelera')", despues: "@body('Despues')" } });
const o = r.salida || {};
console.log(JSON.stringify({ antes: (o.antes?.value || []).map(f => f.Name), papelera: o.papelera?.statusCode, error: String(o.papelera?.body?.message || '').slice(0, 160), despues: { value: o.despues?.value } }));
