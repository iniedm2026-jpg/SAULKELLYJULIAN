// Sube los adornos (PNG transparentes) a Documents/Calendarios OBS/Adornos del sitio de cumpleaños (flujo temporal que se borra).
import fs from "node:fs";
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const S = "https://pancanal.sharepoint.com/sites/CumpleaosdivisionINI";
const sp = (op, parameters, runAfter = {}) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters: { dataset: S, ...parameters },
  host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: op }, authentication: "@parameters('$authentication')" } });
const archivos = ["Adornos general.png"];
const acciones = {}; let prev = null;
archivos.forEach((n, i) => {
  acciones[`Datos_${i}`] = { type: "Compose", runAfter: prev ? { [prev]: ["Succeeded"] } : {}, inputs: { "$content-type": "image/png", "$content": fs.readFileSync(`adornos4k/${n}`).toString("base64") } };
  acciones[`Crear_${i}`] = sp("CreateFile", { folderPath: "/Shared Documents/Calendarios OBS/Adornos", name: n, body: `@outputs('Datos_${i}')` }, { [`Datos_${i}`]: ["Succeeded"] });
  prev = `Crear_${i}`;
});
const r = await ejecutarTemporal({ nombre: "OBS_subir_adornos", connectionReferences: CONEXIONES.sharepoint, actions: acciones,
  resultado: Object.fromEntries(archivos.map((n, i) => [n, `@{body('Crear_${i}')?['Path']} | @{body('Crear_${i}')?['Size']}`])) });
console.log(r.estado, JSON.stringify(r.salida), "| local", archivos.map(n => fs.statSync(`adornos4k/${n}`).size));
