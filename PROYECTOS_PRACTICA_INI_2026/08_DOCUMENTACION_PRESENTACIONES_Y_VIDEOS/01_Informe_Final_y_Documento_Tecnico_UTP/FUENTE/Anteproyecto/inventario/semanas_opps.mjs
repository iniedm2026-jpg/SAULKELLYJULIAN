import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows";
const ids = {"OPPSconsolidadoPDF":"620d373f-4f78-4880-94f1-d8001e3dda4f","OPPScreateEncargado":"681ed372-775d-4c8c-ad2e-dec6a32d3890","OPPScreateFolderProy":"2d9882a8-baf7-4f4b-b873-23247cb1ed29","OPPScreateMultiples":"0e65537a-94c4-408a-a0f2-a03ff27add71","OPPScreateSupEncargados":"0bc40847-9883-422f-9dc3-b3cfaf710088","OPPSdiasfaltantes":"1eae07e6-76e4-426c-9f20-7386a00df327","OPPSfinalizarRevisión":"1723d498-bdcf-4ad0-a94c-20ee0e73fa8e","OPPSgetImg":"976dab32-2e2c-48b1-85d8-441f41b5159f","OPPSgetPdf":"59fb2387-b239-4c2a-9a33-dafffbf355c9","OPPSguardadofinal":"5ed619dc-754d-4005-bab9-b8b9e181383e","OPPSpdf":"d63c89fb-7e81-4ba7-94f7-aaae5c622e8a","OPPSpreCreateMultiples":"74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd","OPPStrazabilidad":"ad146232-0cd5-4fb9-8c2d-fac61206cea9"};
const semanas = {}, porFlujo = {};
for (const [n, id] of Object.entries(ids)) {
  let u = `${B}/${id}/runs?api-version=2016-11-01&$top=50`;
  for (let i = 0; i < 8 && u; i++) { const p = await (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
    for (const r of p.value || []) { const k = new Date(r.properties.startTime.slice(0, 10)); k.setDate(k.getDate() - ((k.getDay() + 6) % 7)); const s = k.toISOString().slice(0, 10);
      semanas[s] = semanas[s] || { t: 0, f: 0 }; semanas[s].t++; if (r.properties.status === "Failed") semanas[s].f++;
      porFlujo[n] = porFlujo[n] || { t: 0, f: 0 }; porFlujo[n].t++; if (r.properties.status === "Failed") porFlujo[n].f++; }
    u = p.nextLink; }
}
console.log("Por semana:", Object.entries(semanas).sort().map(([s, v]) => `${s}: ${v.f}/${v.t} (${(100 * v.f / v.t).toFixed(1)} %)`).join(" | "));
console.log("Por flujo:", Object.entries(porFlujo).map(([n, v]) => `${n} ${v.f}/${v.t}`).join(" | "));
