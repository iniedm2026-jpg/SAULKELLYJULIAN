// Solo lectura (GET): tiempos de acciones y sondeos del desencadenador para verificar F1.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const token = await getAccessToken();
const get = async u => (await fetch(`${u}${u.includes("?") ? "&" : "?"}api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
const base = f => `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${f}`;
async function tiempos(flowId, runId, acciones) {
  const run = (await get(`${base(flowId)}/runs/${runId}`)).properties;
  console.log("RUN", flowId.slice(0, 8), runId, run?.status, run?.startTime, run?.endTime);
  for (const n of acciones) {
    const a = (await get(`${base(flowId)}/runs/${runId}/actions/${encodeURIComponent(n)}`)).properties;
    console.log("  ", n.padEnd(36), a?.status, a?.startTime, a?.endTime, a?.code ?? "");
  }
}
const MULT = "0e65537a-94c4-408a-a0f2-a03ff27add71";
const FOLD = "2d9882a8-baf7-4f4b-b873-23247cb1ed29";
await tiempos(FOLD, "08584085667609903973036214080CU30", ["Respond_to_a_Power_App_or_flow", "Send_an_email_(V2)", "Delay", "Get_files_(properties_only)"]);
await tiempos(MULT, "08584085667261914814851617740CU23", ["Condition_2", "Convert_PDF_to_Image", "Delay", "Get_files_(properties_only)", "For_each"]);
// Repeticiones del For_each final: cuándo se marcó cada archivo como Creado.
const reps = await get(`${base(MULT)}/runs/08584085667261914814851617740CU23/actions/For_each/repetitions`);
console.log("repeticiones For_each:", reps.value?.length, reps.error ? JSON.stringify(reps.error).slice(0, 300) : "");
for (const r of (reps.value || []).slice(0, 5)) console.log("   rep", r.name, r.properties?.startTime, r.properties?.endTime, r.properties?.status);
if (reps.value?.length) { const l = reps.value.at(-1); console.log("   ultima rep", l.name, l.properties?.startTime, l.properties?.endTime); }
// Sondeos del desencadenador alrededor de la creación del 26/10.
const trig = encodeURIComponent("When_a_file_is_created_or_modified_(properties_only)");
const h = await get(`${base(MULT)}/triggers/${trig}/histories?$top=250`);
if (!h.value) console.log("historial:", JSON.stringify(h).slice(0, 500));
for (const x of h.value || []) { const p = x.properties; if (p.startTime >= "2026-10-26T18:40" && p.startTime <= "2026-10-26T18:52") console.log("  sondeo", p.startTime, p.status, "fired:", p.fired, p.run?.name ?? ""); }
console.log("historial total:", h.value?.length, h.value?.[0]?.properties.startTime, h.value?.at(-1)?.properties.startTime);
