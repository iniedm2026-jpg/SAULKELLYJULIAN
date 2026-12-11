import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/e42f9227-da75-e921-a616-9693cdb45315/flows/792dfa4b-8daf-43a8-b68d-efd330b64b22";
const RUN = process.argv[2];
const token = await getAccessToken();
const get = async u => (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
let u = `${B}/runs/${RUN}/actions/Crear_proyecto_LM/repetitions?api-version=2016-11-01`, reps = [];
while (u) { const p = await get(u); reps.push(...(p.value || [])); u = p.nextLink; }
reps = reps.filter(r => r.properties.status !== "Skipped").sort((a, b) => a.properties.repetitionIndexes[0].itemIndex - b.properties.repetitionIndexes[0].itemIndex);
for (const r of reps) {
  const pr = r.properties, idx = pr.repetitionIndexes[0].itemIndex;
  const inp = pr.inputsLink ? JSON.parse(await (await fetch(pr.inputsLink.uri)).text()) : {};
  const out = pr.outputsLink ? JSON.parse(await (await fetch(pr.outputsLink.uri)).text()) : {};
  let b = inp.parameters?.["parameters/body"] ?? inp.body; try { b = typeof b === "string" ? JSON.parse(b) : b; } catch {}
  const o = out.body || {};
  console.log(JSON.stringify({ iter: idx, est: pr.status, idLM: o.ID ?? o.Id, Title: b?.Title, CC: b?.CodigoCC, NIP: b?.NIP, SR: b?.SR, SIA: b?.SIA, AF: b?.AF, Tipo: b?.TipoProyecto, Estado: b?.Estado, IniDR: b?.InicioDR_Real, EntPlan: b?.EntregaCliente_Plan, EntReal: b?.EntregaCliente_Real, Com: b?.Comentarios ? b.Comentarios.length + " car" : null, LM_Title: o.Title }));
}
