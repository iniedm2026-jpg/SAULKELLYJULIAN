// Solo lectura: destinatarios reales (To/Cc) de los correos enviados en las últimas ejecuciones de los flujos con correo.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const F = {
  "OPPSfinalizarRevisión": ["1723d498-bdcf-4ad0-a94c-20ee0e73fa8e", ["Send_an_email_(V2)", "Send_an_email_(V2)_1", "Correo_sin_informes", "Correo_sin_informes_1"]],
  "OPPSconsolidadoPDF": ["620d373f-4f78-4880-94f1-d8001e3dda4f", ["Enviar_correo_rechazo", "Enviar_correo_consolidado", "Enviar_correo_rechazo_sin_informe", "Enviar_correo_consolidado_sin_informe"]],
  "OPPScreateFolderProy": ["2d9882a8-baf7-4f4b-b873-23247cb1ed29", ["Send_an_email_(V2)"]],
  "OPPScreateEncargado": ["681ed372-775d-4c8c-ad2e-dec6a32d3890", ["Send_an_email_(V2)"]],
  "OPPSdiasFaltantesDiario": ["df55d5f9-6802-471c-b7b1-1bf383b78b62", ["Enviar_aviso"]],
};
for (const [nom, [id, accs]] of Object.entries(F)) {
  const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${id}`;
  const runs = ((await (await fetch(`${B}/runs?$top=6&api-version=2016-11-01`, H)).json()).value || []);
  console.log(`\n### ${nom}`);
  for (const r of runs) {
    for (const a of accs) {
      const reps = await (await fetch(`${B}/runs/${r.name}/actions/${a}/repetitions?api-version=2016-11-01`, H)).json();
      const lista = reps.value?.length ? reps.value : [await (await fetch(`${B}/runs/${r.name}/actions/${a}?api-version=2016-11-01`, H)).json()];
      for (const x of lista) {
        const p = x.properties || {};
        if (!p.status || p.status === "Skipped" || !p.inputsLink) continue;
        const i = await (await fetch(p.inputsLink.uri)).json();
        const q = i.parameters || {};
        console.log(" ", r.properties.startTime.slice(0, 16), a, p.status, "| To:", q["emailMessage/To"], "| Cc:", q["emailMessage/Cc"] || "—", "|", String(q["emailMessage/Subject"]).slice(0, 70));
      }
    }
  }
}
