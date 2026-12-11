import { ejecutarTemporal } from "../herramientas/flujo_temporal.mjs";
export const CATEGORIAS = "TERMINADA (solo si la persona afirma de forma explícita que ya completó, finalizó, cerró o entregó la tarea asignada), NO_TERMINADA (cualquier otro caso: agradece o acepta la asignación, acusa recibo, dice que ya tiene o recibió la tarea o los documentos, dice enterado u ok, pregunta, pide información, dice que está trabajando en ello, que la terminará después, que no puede hacerla o habla de otro tema)";
const textos = [
  "Gracias Carlos, ya la tengo.",
  "Gracias por la asignación.",
  "Ya recibí los documentos, empiezo mañana.",
  "Tarea finalizada.",
  "Ya terminé lo que me pediste.",
  "Quedó listo el informe, ya se lo envié a Rodrigo.",
  "Listo Carlos, ya cumplí con la JTE y se entregó el informe de evaluación.",
];
const ai = (t, i) => ({ type: "OpenApiConnection", runAfter: {},
  inputs: { parameters: { recordId: "2bcd7b94-50bc-4767-af4a-367c63fb5487", "item/requestv2/inputText": t, "item/requestv2/inputCategories": CATEGORIAS },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", connectionName: "shared_commondataserviceforapps", operationId: "aibuilderpredict_customprompt" },
    authentication: "@parameters('$authentication')" } });
const actions = Object.fromEntries(textos.map((t, i) => [`IA_${i}`, ai(t, i)]));
const r = await ejecutarTemporal({
  nombre: "Probar_clasificacion_terminada",
  connectionReferences: { shared_commondataserviceforapps: { connectionName: "shared-commondataser-1bacdf30-1c72-417f-a776-a93c97ff6bc9", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_commondataserviceforapps", tier: "NotSpecified" } },
  actions,
  resultado: Object.fromEntries(textos.map((t, i) => [`r${i}`, `@coalesce(outputs('IA_${i}')?['body/responsev2/predictionOutput/text'], string(outputs('IA_${i}')?['body']))`])),
});
console.log("Estado:", r.estado);
textos.forEach((t, i) => console.log(JSON.stringify(r.salida[`r${i}`]).slice(0, 200).padEnd(30), "<=", t));
