import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/OPPS";
const sp = uri => ({ type: "OpenApiConnection", runAfter: {}, inputs: { parameters: { dataset: SITE, "parameters/method": "GET", "parameters/uri": uri, "parameters/headers": { Accept: "application/json;odata=nometadata" } },
  host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" }, authentication: "@parameters('$authentication')", retryPolicy: { type: "none" } } });
const L = "_api/web/lists(guid'61031f68-c626-41e3-8141-6981e945fa30')/items";
const pruebas = {
  A: `${L}?$top=5000`,
  B: `${L}?$top=5000&$select=*,Author/EMail,Author/Title&$expand=Author`,
  C: `${L}?$top=5000&$select=*,Encargado/EMail,Encargado/Title&$expand=Encargado`,
  D: `${L}?$top=5000&$select=Id,FieldValuesAsText&$expand=FieldValuesAsText`,
  E: `${L}(1)/FieldValuesAsText`,
  F: `${L}?$top=5000&$select=*,AttachmentFiles&$expand=AttachmentFiles`,
  G: `${L}?$top=5000&$select=*,Author/EMail,Encargado/EMail,AttachmentFiles&$expand=Author,Encargado,AttachmentFiles`,
};
const acc = Object.fromEntries(Object.entries(pruebas).map(([k, u]) => [k, sp(u)]));
const r = await ejecutarTemporal({ nombre: "SP_prueba_items", connectionReferences: CONEXIONES.sharepoint, actions: acc, resultado: Object.fromEntries(Object.keys(acc).map(k => [k, `@coalesce(body('${k}'), outputs('${k}'))`])) });
for (const k of Object.keys(pruebas)) { const v = r.salida[k]; console.log(k, v?.value ? `OK ${v.value.length} filas; claves: ${Object.keys(v.value[0] || {}).slice(0, 40).join(",")}` : JSON.stringify(v).slice(0, 300)); }
