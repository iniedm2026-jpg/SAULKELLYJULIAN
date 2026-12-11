// Borra SOLO la columna duplicada ResponsableActualEmails0 (GUID d78ebeec-…) que el esquema creó por error, tras
// comprobar que su nombre interno es el esperado. Verifica después las columnas de ENTentregables.
import { ejecutarTemporal, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/ENTgestionEntregables";
const GUID = "d78ebeec-9757-4118-8980-923f59bf6824";
const h = (method, uri, headers, runAfter = {}) => ({ type: "OpenApiConnection", runAfter, inputs: { parameters: { dataset: SITE, "parameters/method": method, "parameters/uri": uri, "parameters/headers": headers },
  host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" }, authentication: "@parameters('$authentication')" } });
const NM = { Accept: "application/json;odata=nometadata" };
const actions = {
  Campo: h("GET", `_api/web/lists/getbytitle('ENTentregables')/fields(guid'${GUID}')?$select=Id,InternalName,Title`, NM),
  Es_el_duplicado: { type: "If", runAfter: { Campo: ["Succeeded"] }, expression: { and: [{ equals: ["@body('Campo')?['InternalName']", "ResponsableActualEmails0"] }] },
    actions: { Borrar: h("POST", `_api/web/lists/getbytitle('ENTentregables')/fields(guid'${GUID}')`, { ...NM, "IF-MATCH": "*", "X-HTTP-Method": "DELETE" }) }, else: { actions: {} } },
  Campos: h("GET", "_api/web/lists/getbytitle('ENTentregables')/fields?$select=InternalName&$filter=Hidden eq false and ReadOnlyField eq false", NM, { Es_el_duplicado: ["Succeeded", "Failed", "Skipped"] }),
};
const r = await ejecutarTemporal({ nombre: "ENT_borrar_duplicado", connectionReferences: CONEXIONES.sharepoint, actions, resultado: { Campo: "@body('Campo')", Campos: "@body('Campos')" } });
console.log("estado:", r.estado, "| campo:", JSON.stringify(r.salida?.Campo));
const v = (r.salida?.Campos?.value || []).map(f => f.InternalName);
console.log("columnas:", v.length, "| ResponsableActual*:", v.filter(n => n.startsWith("ResponsableActual")).join(", "));
