// Descarga (solo lectura) la definición actual de los 16 flujos de marcaciones.
import fs from "node:fs"; import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const API = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple";
const DIR = "D:/ClaudeTemp/marcaciones/correccion-2026-11-23/original";
export const FLOWS = {
  "INI-CA":"b1f7ffd0-3d8a-4eb0-8d67-23464852df8c","INI-PY":"500ed6e2-6048-4208-b2b1-bf495fb3dac6",
  "INIC-AR":"e2c40a76-5c95-46c7-bc34-fd93dae6e513","INIC-IC":"84f7783c-db9d-4fc1-a422-8b83d0359a97",
  "INIC-IE":"1d978bc5-9596-4885-a35c-8cdf11edfde8","INIC-IH":"483922a0-0cb6-4dd7-9902-13bd3ba2a68a",
  "INIE-DM":"3167b5bf-8158-4b48-ac91-8546803166fc","INIE-EE":"50f27aea-e047-41c1-a2a3-28c7b7782a2f",
  "INIE-SM":"7d946d7f-5af0-4925-ba69-dcda253586e8","INIE-SUPERVISORES":"006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd",
  "INIG-GE":"db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1","INIG-IG":"ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b",
  "INIG-LS":"8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957","INIO-CE":"9180b348-1c2e-460d-8f10-fa5892c0b0d1",
  "INIO-ES":"499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f","INIT-HI":"1366e1a5-ae12-4a06-a328-f64f751212a9" };
const token = await getAccessToken();
for (const [sec, id] of Object.entries(FLOWS)) {
  const r = await fetch(`${API}/environments/${ENV}/flows/${id}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } });
  if (!r.ok) { console.log(sec, "ERROR", r.status); continue; }
  const p = (await r.json()).properties;
  fs.writeFileSync(path.join(DIR, `${sec}.json`), JSON.stringify({ flowId: id, environment: ENV, displayName: p.displayName, state: p.state, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences }, null, 2));
  console.log(sec.padEnd(18), p.state.padEnd(10), p.lastModifiedTime);
}
