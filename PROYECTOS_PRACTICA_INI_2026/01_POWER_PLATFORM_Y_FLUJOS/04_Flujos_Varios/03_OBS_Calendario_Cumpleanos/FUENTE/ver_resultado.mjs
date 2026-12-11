// Solo lectura: archivos de «Calendarios OBS» y contenido del PNG de enero 2027.
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const S = "https://pancanal.sharepoint.com/sites/CumpleaosdivisionINI";
const r = await ejecutarTemporal({ nombre: "OBS_ver_resultado", connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Lista: spGet(S, "_api/web/GetFolderByServerRelativeUrl('/sites/CumpleaosdivisionINI/Shared Documents/Calendarios OBS')?$expand=Files,Folders&$select=Files/Name,Files/Length,Files/TimeLastModified,Folders/Name"),
    Png: { type: "OpenApiConnection", runAfter: { Lista: ["Succeeded", "Failed"] }, inputs: { parameters: { dataset: S, path: "/Shared Documents/Calendarios OBS/Cumpleaños INI Enero 2027.png", inferContentType: false },
      host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetFileContentByPath" }, authentication: "@parameters('$authentication')" } },
  },
  resultado: { lista: "@body('Lista')", png: "@body('Png')?['$content']" } });
const s = r.salida || {};
console.log(r.estado, "archivos:", JSON.stringify((s.lista?.Files || []).map(f => [f.Name, f.Length, f.TimeLastModified])), "carpetas:", JSON.stringify((s.lista?.Folders || []).map(f => f.Name)));
if (s.png) { fs.writeFileSync("real_2027-01.png", Buffer.from(s.png, "base64")); console.log("png", fs.statSync("real_2027-01.png").size); }
