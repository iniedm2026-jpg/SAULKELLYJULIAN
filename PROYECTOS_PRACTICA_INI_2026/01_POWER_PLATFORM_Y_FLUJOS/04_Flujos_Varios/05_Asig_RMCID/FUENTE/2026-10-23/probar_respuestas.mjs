import { ejecutarTemporal, graph, spGet, CONEXIONES } from "../herramientas/flujo_temporal.mjs";
// Busca respuestas reales a correos de asignación y prueba la lectura del texto nuevo (uniqueBody) y la búsqueda en la lista.
const r = await ejecutarTemporal({
  nombre: "Probar_respuestas_asignacion",
  connectionReferences: { ...CONEXIONES.outlook, ...CONEXIONES.sharepoint },
  actions: {
    Respuestas: { ...graph("GET", "https://graph.microsoft.com/v1.0/me/mailFolders/Inbox/messages?$filter=receivedDateTime ge 2026-08-01T00:00:00Z and contains(subject,'Asignaci')&$select=id,subject,from,conversationId,uniqueBody,receivedDateTime&$top=10", null, {}, { CustomHeader1: "Prefer: outlook.body-content-type=\"text\"" }), },
    Por_conversacion: spGet("https://pancanal.sharepoint.com/sites/InventariodeEquipo", "_api/web/lists(guid'c2cb02c7-4a40-4041-9a81-964d167df14f')/items?$filter=ConversacionAsignacion eq 'AAQkADA2MmQyNWU4LWM1ZWMtNDM1MS04N2I5LWMyZTAxNWZlY2Q2MAAQAJbm-4vQTS5DsbwtXN4i1sI='&$select=ID,Nombre_Asig,Estado,CorreoAsignado"),
  },
  resultado: { r: "@body('Respuestas')", c: "@body('Por_conversacion')" },
});
r.estado && console.log("Estado:", r.estado);
console.log("Asignación por conversación:", JSON.stringify(r.salida.c?.value));
for (const m of r.salida.r?.value || []) console.log("\n", m.receivedDateTime, "|", m.from?.emailAddress?.address, "|", m.subject, "\n   texto nuevo:", JSON.stringify((m.uniqueBody?.content || "").slice(0, 160)));
if (!r.salida.r?.value) console.log(JSON.stringify(r.salida.r).slice(0, 500));
