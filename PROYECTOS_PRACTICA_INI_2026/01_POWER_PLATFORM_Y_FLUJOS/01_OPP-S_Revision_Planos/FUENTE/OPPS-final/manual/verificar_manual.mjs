import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const b64 = fs.readFileSync("D:/ClaudeTemp/OPPS-final/manual/Manual_usuario_OPP-S.pdf").toString("base64");
const pos = [0, 1333332, 3500000, b64.length - 80];
const r = await ejecutarTemporal({ nombre: "OPPS_manual_comprobar", connectionReferences: CONEXIONES.sharepoint,
  actions: { Leer: { type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { dataset: "https://pancanal.sharepoint.com/sites/OPPS", path: "/Shared Documents/Manual_usuario_OPP-S.pdf", inferContentType: false },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "GetFileContentByPath" }, authentication: "@parameters('$authentication')" } } },
  resultado: { largo: "@length(body('Leer')?['$content'])", ...Object.fromEntries(pos.map(p => [`p${p}`, `@substring(body('Leer')?['$content'], ${p}, 80)`])) } });
console.log(r.estado, "largo remoto", r.salida.largo, "local", b64.length);
for (const p of pos) console.log(p, r.salida[`p${p}`] === b64.substr(p, 80) ? "igual" : "DISTINTO");
