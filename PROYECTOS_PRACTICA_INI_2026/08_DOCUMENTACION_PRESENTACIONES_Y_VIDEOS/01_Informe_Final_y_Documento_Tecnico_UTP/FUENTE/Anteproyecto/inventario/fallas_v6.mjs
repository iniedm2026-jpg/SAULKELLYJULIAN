import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const token = await getAccessToken();
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows";
const ids = {"INI-CA":"b1f7ffd0-3d8a-4eb0-8d67-23464852df8c","INI-PY":"500ed6e2-6048-4208-b2b1-bf495fb3dac6","INIC-AR":"e2c40a76-5c95-46c7-bc34-fd93dae6e513","INIC-IC":"84f7783c-db9d-4fc1-a422-8b83d0359a97","INIC-IE":"1d978bc5-9596-4885-a35c-8cdf11edfde8","INIC-IH":"483922a0-0cb6-4dd7-9902-13bd3ba2a68a","INIE-DM":"3167b5bf-8158-4b48-ac91-8546803166fc","INIE-EE":"50f27aea-e047-41c1-a2a3-28c7b7782a2f","INIE-SM":"7d946d7f-5af0-4925-ba69-dcda253586e8","INIG-GE":"db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1","INIG-IG":"ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b","INIG-LS":"8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957","INIO-CE":"9180b348-1c2e-460d-8f10-fa5892c0b0d1","INIO-ES":"499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f","INIT-HI":"1366e1a5-ae12-4a06-a328-f64f751212a9","SUPERVISORES":"006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd"};
const get = async u => (await fetch(u, { headers: { Authorization: `Bearer ${token}` } })).json();
for (const [sec, id] of Object.entries(ids)) {
  let u = `${B}/${id}/runs?api-version=2016-11-01&$top=50`, runs = [];
  for (let i = 0; i < 3 && u; i++) { const p = await get(u); runs.push(...(p.value || [])); u = p.nextLink; }
  const f = runs.filter(r => r.properties.status === "Failed");
  if (!f.length) { console.log(sec.padEnd(13), "sin fallas en", runs.length); continue; }
  const ult = f[0];
  const acts = (await get(`${B}/${id}/runs/${ult.name}/actions?api-version=2016-11-01`)).value || [];
  const fa = acts.filter(a => a.properties.status === "Failed" && !["If", "Scope", "Foreach", "Until"].includes(a.properties.type)).map(a => a.name);
  let msg = "";
  const a0 = acts.find(a => a.name === fa[0]);
  if (a0?.properties.outputsLink) { try { const o = JSON.parse(await (await fetch(a0.properties.outputsLink.uri)).text()); msg = JSON.stringify(o.body?.error?.message || o.body?.message || o.body || "").slice(0, 160); } catch {} }
  if (!msg && a0?.properties.error) msg = JSON.stringify(a0.properties.error).slice(0, 160);
  console.log(sec.padEnd(13), `fallas ${f.length}/${runs.length}`, "| última:", ult.properties.startTime.slice(0, 16), "| acción:", fa.join(","), "|", msg);
}
