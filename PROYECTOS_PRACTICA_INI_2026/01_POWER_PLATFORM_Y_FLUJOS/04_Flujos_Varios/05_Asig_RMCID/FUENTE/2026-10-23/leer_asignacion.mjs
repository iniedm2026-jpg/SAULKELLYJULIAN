import { ejecutarTemporal, spGet, graph, CONEXIONES } from "../herramientas/flujo_temporal.mjs";
const SITE = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const r = await ejecutarTemporal({
  nombre: "Leer_asignacion_RMCID",
  connectionReferences: { ...CONEXIONES.sharepoint, ...CONEXIONES.outlook },
  actions: {
    Persona_3: spGet(SITE, "_api/web/lists(guid'f3075947-bfcc-40fb-b3ab-cb3c30c45c30')/items(3)?$select=ID,Asignado_nombre,Asignado_mail,Nombre_Tarea,Ultima_asignacion"),
    Enviados: graph("GET", "https://graph.microsoft.com/v1.0/me/mailFolders/SentItems/messages?$filter=sentDateTime ge 2026-10-14T00:00:00Z and contains(subject,'Asignaci')&$select=subject,conversationId,sentDateTime,toRecipients&$top=10"),
  },
  resultado: { persona: "@body('Persona_3')", enviados: "@body('Enviados')", err: "@outputs('Enviados')" },
});
console.log("Estado:", r.estado);
console.log("Persona 3:", JSON.stringify(r.salida.persona));
for (const m of r.salida.enviados?.value || []) console.log(m.sentDateTime, "|", m.subject, "|", m.toRecipients.map(t => t.emailAddress.address).join(";"), "|", m.conversationId);
if (!r.salida.enviados?.value) console.log("Error:", JSON.stringify(r.salida.err).slice(0, 800));
