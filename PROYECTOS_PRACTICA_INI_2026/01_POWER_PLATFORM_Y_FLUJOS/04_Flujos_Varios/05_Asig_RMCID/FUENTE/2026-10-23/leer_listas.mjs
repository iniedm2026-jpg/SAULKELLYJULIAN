import { ejecutarTemporal, spGet, CONEXIONES } from "../herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const campos = "$select=Title,InternalName,TypeAsString,Required,Choices,LookupList,LookupField&$filter=Hidden eq false and ReadOnlyField eq false";
const r = await ejecutarTemporal({
  nombre: "Leer_listas_RMCID",
  connectionReferences: CONEXIONES.sharepoint,
  actions: {
    Listas: spGet(SITE, "_api/web/lists?$select=Id,Title,ItemCount&$filter=substringof('RMCID',Title)"),
    Campos_personas: spGet(SITE, `_api/web/lists(guid'f3075947-bfcc-40fb-b3ab-cb3c30c45c30')/fields?${campos}`),
    Campos_asignaciones: spGet(SITE, `_api/web/lists(guid'c2cb02c7-4a40-4041-9a81-964d167df14f')/fields?${campos}`),
    Items_personas: spGet(SITE, "_api/web/lists(guid'f3075947-bfcc-40fb-b3ab-cb3c30c45c30')/items?$top=3&$orderby=ID desc"),
    Items_asignaciones: spGet(SITE, "_api/web/lists(guid'c2cb02c7-4a40-4041-9a81-964d167df14f')/items?$top=5&$orderby=ID desc"),
  },
  resultado: { listas: "@body('Listas')", cp: "@body('Campos_personas')", ca: "@body('Campos_asignaciones')", ip: "@body('Items_personas')", ia: "@body('Items_asignaciones')" },
});
console.log("Estado:", r.estado);
const s = r.salida;
console.log("Listas:", JSON.stringify(s.listas?.value));
for (const [n, k] of [["PERSONAS (f3075947)", "cp"], ["ASIGNACIONES (c2cb02c7)", "ca"]]) {
  console.log(`--- Campos ${n}`);
  for (const f of s[k]?.value || []) console.log(`  ${f.InternalName} | ${f.Title} | ${f.TypeAsString}${f.Required ? " | REQ" : ""}${f.Choices?.length ? " | " + f.Choices.join("/") : ""}${f.LookupList ? " | lookup " + f.LookupList + "." + f.LookupField : ""}`);
}
const limpiar = it => Object.fromEntries(Object.entries(it).filter(([k, v]) => v !== null && !/^(OData_|FileSystemObjectType|ServerRedirectedEmbed|ContentTypeId|ComplianceAssetId|GUID|Attachments|AuthorId|EditorId)/.test(k)));
console.log("--- Items personas:", JSON.stringify((s.ip?.value || []).map(limpiar)));
console.log("--- Items asignaciones:", JSON.stringify((s.ia?.value || []).map(limpiar)));
