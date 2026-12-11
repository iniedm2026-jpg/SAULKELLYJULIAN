import { ejecutarTemporal, graph, CONEXIONES } from "../herramientas/flujo_temporal.mjs";
const cid = "AAQkADA2MmQyNWU4LWM1ZWMtNDM1MS04N2I5LWMyZTAxNWZlY2Q2MAAQAA_gyzT3-BhKimbwnWrLx0g=";
const r = await ejecutarTemporal({
  nombre: "Probar_conversacion_RMCID",
  connectionReferences: CONEXIONES.outlook,
  actions: { Mensajes: graph("GET", `https://graph.microsoft.com/v1.0/me/messages?$filter=conversationId eq '${cid}'&$select=id,subject,receivedDateTime,from&$top=50`) },
  resultado: { m: "@body('Mensajes')", o: "@outputs('Mensajes')?['statusCode']" },
});
console.log("Estado:", r.estado, "| HTTP:", r.salida.o);
for (const m of r.salida.m?.value || []) console.log(m.receivedDateTime, "|", m.from?.emailAddress?.address, "|", m.subject);
if (!r.salida.m?.value) console.log(JSON.stringify(r.salida.m).slice(0, 600));
