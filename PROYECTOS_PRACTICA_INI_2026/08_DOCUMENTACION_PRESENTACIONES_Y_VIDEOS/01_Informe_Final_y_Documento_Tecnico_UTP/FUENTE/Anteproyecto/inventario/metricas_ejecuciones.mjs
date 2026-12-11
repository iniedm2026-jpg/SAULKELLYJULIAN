// Estadísticas del historial de ejecuciones (estado y duración) de los flujos de ambos proyectos.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows";
const grupos = {
  "Marcaciones v6 (secciones)": ["b1f7ffd0-3d8a-4eb0-8d67-23464852df8c", "500ed6e2-6048-4208-b2b1-bf495fb3dac6", "e2c40a76-5c95-46c7-bc34-fd93dae6e513", "84f7783c-db9d-4fc1-a422-8b83d0359a97", "1d978bc5-9596-4885-a35c-8cdf11edfde8", "483922a0-0cb6-4dd7-9902-13bd3ba2a68a", "3167b5bf-8158-4b48-ac91-8546803166fc", "50f27aea-e047-41c1-a2a3-28c7b7782a2f", "7d946d7f-5af0-4925-ba69-dcda253586e8", "db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1", "ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b", "8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957", "9180b348-1c2e-460d-8f10-fa5892c0b0d1", "499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f", "1366e1a5-ae12-4a06-a328-f64f751212a9"],
  "Marcaciones v6 (supervisores)": ["006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd"],
  "Marcaciones bajo demanda (v4, desde la app)": ["72945964-f3c3-4e02-9bed-e46c804bf954"],
  "Reporte SIA (app y automático)": ["3320baf2-c043-41df-983a-da2307a159f6", "8428c0ce-45d8-46a5-9faa-1277b25b37b3"],
  "OPP-S (todos los flujos)": ["620d373f-4f78-4880-94f1-d8001e3dda4f", "681ed372-775d-4c8c-ad2e-dec6a32d3890", "2d9882a8-baf7-4f4b-b873-23247cb1ed29", "0e65537a-94c4-408a-a0f2-a03ff27add71", "0bc40847-9883-422f-9dc3-b3cfaf710088", "1eae07e6-76e4-426c-9f20-7386a00df327", "1723d498-bdcf-4ad0-a94c-20ee0e73fa8e", "976dab32-2e2c-48b1-85d8-441f41b5159f", "59fb2387-b239-4c2a-9a33-dafffbf355c9", "5ed619dc-754d-4005-bab9-b8b9e181383e", "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a", "74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd", "ad146232-0cd5-4fb9-8c2d-fac61206cea9"],
};
const resultado = {};
for (const [g, ids] of Object.entries(grupos)) {
  const runs = [];
  for (const id of ids) {
    let u = `${B}/${id}/runs?api-version=2016-11-01&$top=50`;
    for (let i = 0; i < 6 && u; i++) {
      const p = await (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
      for (const r of p.value || []) runs.push({ flujo: id, estado: r.properties.status, inicio: r.properties.startTime, fin: r.properties.endTime });
      u = p.nextLink;
    }
  }
  const terminadas = runs.filter(r => r.fin);
  const dur = terminadas.map(r => (new Date(r.fin) - new Date(r.inicio)) / 60000).sort((a, b) => a - b);
  const med = dur.length ? dur[Math.floor(dur.length / 2)] : null;
  const porEstado = runs.reduce((m, r) => (m[r.estado] = (m[r.estado] || 0) + 1, m), {});
  const fechas = runs.map(r => r.inicio).sort();
  resultado[g] = { ejecuciones: runs.length, porEstado, desde: fechas[0]?.slice(0, 10), hasta: fechas[fechas.length - 1]?.slice(0, 10), mediana_min: med && +med.toFixed(1), p25_min: dur.length ? +dur[Math.floor(dur.length * 0.25)].toFixed(1) : null, p75_min: dur.length ? +dur[Math.floor(dur.length * 0.75)].toFixed(1) : null };
  console.log(g, JSON.stringify(resultado[g]));
}
fs.writeFileSync(process.argv[2], JSON.stringify(resultado, null, 1));
