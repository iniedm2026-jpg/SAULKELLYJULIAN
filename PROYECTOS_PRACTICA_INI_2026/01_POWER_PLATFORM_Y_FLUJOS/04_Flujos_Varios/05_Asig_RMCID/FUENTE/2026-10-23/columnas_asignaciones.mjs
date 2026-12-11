// Agrega columnas de seguimiento a Asignaciones_RMCID y completa el registro existente (ID 10, SMARTSERV).
import { ejecutarTemporal, CONEXIONES } from "../herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const LISTA = "c2cb02c7-4a40-4041-9a81-964d167df14f";
const sp = (method, uri, headers, body, runAfter) => ({ type: "OpenApiConnection", runAfter,
  inputs: { parameters: Object.assign({ dataset: SITE, "parameters/method": method, "parameters/uri": uri, "parameters/headers": headers }, body ? { "parameters/body": body } : {}),
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_sharepointonline", connectionName: "shared_sharepointonline", operationId: "HttpRequest" },
    authentication: "@parameters('$authentication')" } });
const verbose = { Accept: "application/json;odata=verbose", "Content-Type": "application/json;odata=verbose" };
const campos = [
  ["Col_Estado", `<Field Type="Choice" DisplayName="Estado" Name="Estado" StaticName="Estado" Format="Dropdown" FillInChoice="FALSE"><Default>Asignada</Default><CHOICES><CHOICE>Asignada</CHOICE><CHOICE>Terminada</CHOICE></CHOICES></Field>`],
  ["Col_CorreoAsignado", `<Field Type="Text" DisplayName="CorreoAsignado" Name="CorreoAsignado" StaticName="CorreoAsignado" MaxLength="255" />`],
  ["Col_ConversacionOrigen", `<Field Type="Text" DisplayName="ConversacionOrigen" Name="ConversacionOrigen" StaticName="ConversacionOrigen" MaxLength="255" />`],
  ["Col_ConversacionAsignacion", `<Field Type="Text" DisplayName="ConversacionAsignacion" Name="ConversacionAsignacion" StaticName="ConversacionAsignacion" MaxLength="255" />`],
  ["Col_FechaTerminado", `<Field Type="DateTime" DisplayName="FechaTerminado" Name="FechaTerminado" StaticName="FechaTerminado" Format="DateTime" />`],
  ["Col_ComentarioCierre", `<Field Type="Note" DisplayName="ComentarioCierre" Name="ComentarioCierre" StaticName="ComentarioCierre" RichText="FALSE" NumLines="6" />`],
];
const actions = {};
let previo = null;
for (const [n, xml] of campos) {
  actions[n] = sp("POST", `_api/web/lists(guid'${LISTA}')/fields/CreateFieldAsXml`, verbose,
    JSON.stringify({ parameters: { __metadata: { type: "SP.XmlSchemaFieldCreationInformation" }, SchemaXml: xml, Options: 24 } }),
    previo ? { [previo]: ["Succeeded"] } : {});
  previo = n;
}
actions.Completar_SMARTSERV = sp("POST", `_api/web/lists(guid'${LISTA}')/items(10)`,
  { Accept: "application/json;odata=nometadata", "Content-Type": "application/json;odata=nometadata", "IF-MATCH": "*", "X-HTTP-Method": "MERGE" },
  JSON.stringify({ Estado: "Asignada", CorreoAsignado: "admedina@pancanal.com",
    ConversacionOrigen: "AAQkADA2MmQyNWU4LWM1ZWMtNDM1MS04N2I5LWMyZTAxNWZlY2Q2MAAQAA_gyzT3-BhKimbwnWrLx0g=",
    ConversacionAsignacion: "AAQkADA2MmQyNWU4LWM1ZWMtNDM1MS04N2I5LWMyZTAxNWZlY2Q2MAAQAJbm-4vQTS5DsbwtXN4i1sI=" }),
  { [previo]: ["Succeeded"] });
actions.Verificar = sp("GET", `_api/web/lists(guid'${LISTA}')/items(10)?$select=ID,Nombre_Asig,Estado,CorreoAsignado,ConversacionOrigen,ConversacionAsignacion,FechaTerminado,ComentarioCierre`,
  { Accept: "application/json;odata=nometadata" }, null, { Completar_SMARTSERV: ["Succeeded", "Failed"] });
const r = await ejecutarTemporal({
  nombre: "Columnas_Asignaciones_RMCID",
  connectionReferences: CONEXIONES.sharepoint,
  actions,
  resultado: Object.fromEntries([...campos.map(([n]) => [n, `@outputs('${n}')?['statusCode']`]), ["completar", "@outputs('Completar_SMARTSERV')?['statusCode']"], ["registro", "@body('Verificar')"], ["error", "@body('Col_Estado')"]]),
});
console.log("Estado:", r.estado);
console.log(JSON.stringify(r.salida, null, 1).slice(0, 3000));
