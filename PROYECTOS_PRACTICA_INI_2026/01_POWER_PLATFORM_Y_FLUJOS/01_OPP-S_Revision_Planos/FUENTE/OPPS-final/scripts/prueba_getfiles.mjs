// Solo lectura: comprueba qué formato de folderPath acepta GetFileItems en OPPSrepositorio.
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";

const carpeta = "Plano Prueba_Conceptual_26_10_2026_18_48";
const getFiles = (folderPath, runAfter = {}) => ({
  type: "OpenApiConnection", runAfter,
  inputs: {
    parameters: { dataset: "https://pancanal.sharepoint.com/sites/OPPS", table: "d0f1b4ee-a9ec-4044-83d3-edec01daae65", folderPath, viewScopeOption: "RecursiveAll" },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetFileItems" },
    authentication: "@parameters('$authentication')",
  },
});
const r = await ejecutarTemporal({
  nombre: "probar_getfiles",
  actions: {
    SoloNombre: getFiles(carpeta),
    ConBiblioteca: getFiles(`/OPPSrepositorio/${carpeta}`, { SoloNombre: ["Succeeded", "Failed"] }),
  },
  resultado: {
    soloNombre: "@if(equals(outputs('SoloNombre')?['statusCode'], 200), length(body('SoloNombre')?['value']), outputs('SoloNombre')?['statusCode'])",
    conBiblioteca: "@if(equals(outputs('ConBiblioteca')?['statusCode'], 200), length(body('ConBiblioteca')?['value']), outputs('ConBiblioteca')?['statusCode'])",
  },
  connectionReferences: CONEXIONES.sharepoint,
});
console.log(JSON.stringify(r, null, 2));
