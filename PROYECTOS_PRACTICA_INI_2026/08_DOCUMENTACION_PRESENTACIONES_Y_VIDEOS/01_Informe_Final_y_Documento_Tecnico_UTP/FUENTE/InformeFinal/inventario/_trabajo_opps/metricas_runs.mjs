// Métricas de ejecuciones de los 17 flujos OPPS (solo lectura: GET del historial de ejecuciones).
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { writeFileSync } from "node:fs";
const token = await getAccessToken();
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows";
const ids = {
  OPPSconsolidadoPDF: "620d373f-4f78-4880-94f1-d8001e3dda4f", OPPScreateEncargado: "681ed372-775d-4c8c-ad2e-dec6a32d3890",
  OPPScreateFolderProy: "2d9882a8-baf7-4f4b-b873-23247cb1ed29", OPPScreateMultiples: "0e65537a-94c4-408a-a0f2-a03ff27add71",
  OPPScreateSupEncargados: "0bc40847-9883-422f-9dc3-b3cfaf710088", OPPSdiasfaltantes: "1eae07e6-76e4-426c-9f20-7386a00df327",
  OPPSdiasFaltantesDiario: "df55d5f9-6802-471c-b7b1-1bf383b78b62", OPPSdxfASvg: "f1e191a5-e399-4ac8-8bef-df92140f7b69",
  OPPSeliminarProyecto: "3ef086fd-fef8-4e21-9bf3-d744bae77d7c", "OPPSfinalizarRevisión": "1723d498-bdcf-4ad0-a94c-20ee0e73fa8e",
  OPPSgetImg: "976dab32-2e2c-48b1-85d8-441f41b5159f", OPPSgetPdf: "59fb2387-b239-4c2a-9a33-dafffbf355c9",
  OPPSguardadofinal: "5ed619dc-754d-4005-bab9-b8b9e181383e", OPPSinformeAdjunto: "fdc1695e-8c22-4661-9328-c76859ba50e1",
  OPPSpdf: "d63c89fb-7e81-4ba7-94f7-aaae5c622e8a", OPPSpreCreateMultiples: "74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd",
  OPPStrazabilidad: "ad146232-0cd5-4fb9-8c2d-fac61206cea9",
};
const med = (a) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); const m = Math.floor(s.length / 2); return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const pct = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * (s.length - 1)))]; };
const res = { generado: new Date().toISOString(), flujos: {}, semanas: {}, meses: {}, total: { t: 0, porEstado: {} } };
for (const [n, id] of Object.entries(ids)) {
  let u = `${B}/${id}/runs?api-version=2016-11-01&$top=50`;
  const runs = [];
  for (let i = 0; i < 200 && u; i++) {
    const r = await fetch(u, { headers: { Authorization: `Bearer ${token}` } });
    const p = await r.json();
    for (const x of p.value || []) runs.push({ s: x.properties.status, ini: x.properties.startTime, fin: x.properties.endTime });
    u = p.nextLink;
  }
  const porEstado = {}; const dur = [];
  for (const x of runs) {
    porEstado[x.s] = (porEstado[x.s] || 0) + 1;
    res.total.porEstado[x.s] = (res.total.porEstado[x.s] || 0) + 1; res.total.t++;
    if (x.fin && x.s === "Succeeded") dur.push((new Date(x.fin) - new Date(x.ini)) / 1000);
    const k = new Date(x.ini.slice(0, 10)); k.setDate(k.getDate() - ((k.getDay() + 6) % 7)); const sem = k.toISOString().slice(0, 10);
    res.semanas[sem] = res.semanas[sem] || { t: 0, f: 0 }; res.semanas[sem].t++; if (x.s === "Failed") res.semanas[sem].f++;
    const mes = x.ini.slice(0, 7);
    res.meses[mes] = res.meses[mes] || { t: 0, f: 0 }; res.meses[mes].t++; if (x.s === "Failed") res.meses[mes].f++;
  }
  const fechas = runs.map((x) => x.ini).sort();
  res.flujos[n] = {
    ejecuciones: runs.length, porEstado, desde: fechas[0] || null, hasta: fechas[fechas.length - 1] || null,
    duracion_exitosas_seg: { mediana: med(dur), p25: pct(dur, 0.25), p75: pct(dur, 0.75), max: dur.length ? Math.max(...dur) : null },
    ultimasFallidas: runs.filter((x) => x.s === "Failed").slice(0, 5).map((x) => x.ini),
  };
}
writeFileSync(new URL("./metricas_ejecuciones_opps.json", import.meta.url), JSON.stringify(res, null, 1));
for (const [n, v] of Object.entries(res.flujos)) console.log(n, v.ejecuciones, JSON.stringify(v.porEstado), v.desde?.slice(0, 10), v.hasta?.slice(0, 10), "med", v.duracion_exitosas_seg.mediana);
console.log("TOTAL", JSON.stringify(res.total));
console.log("MESES", JSON.stringify(res.meses));
console.log("SEMANAS", Object.entries(res.semanas).sort().map(([s, v]) => `${s}:${v.f}/${v.t}`).join(" "));
