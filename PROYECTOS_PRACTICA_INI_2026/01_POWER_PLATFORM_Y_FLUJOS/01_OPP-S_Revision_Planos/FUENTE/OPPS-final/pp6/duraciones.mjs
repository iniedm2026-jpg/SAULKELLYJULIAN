// Solo lectura: duración de las últimas ejecuciones de flujos OPPS.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const ids = { OPPSpdf: "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a", OPPSinformeAdjunto: "fdc1695e-8c22-4661-9328-c76859ba50e1", OPPSeliminarProyecto: "3ef086fd-fef8-4e21-9bf3-d744bae77d7c", OPPSguardadofinal: "5ed619dc-754d-4005-bab9-b8b9e181383e", OPPSconsolidadoPDF: "620d373f-4f78-4880-94f1-d8001e3dda4f", OPPSfinalizarRevision: "1723d498-bdcf-4ad0-a94c-20ee0e73fa8e" };
for (const [n, id] of Object.entries(ids)) {
  const j = await (await fetch(`${B}/${id}/runs?$top=15&api-version=2016-11-01`, H)).json();
  const v = (j.value || []).map(r => `${r.properties.status[0]}${Math.round((new Date(r.properties.endTime || Date.now()) - new Date(r.properties.startTime)) / 1000)}s@${r.properties.startTime.slice(5, 16)}`);
  console.log(n, v.join(" "));
}
