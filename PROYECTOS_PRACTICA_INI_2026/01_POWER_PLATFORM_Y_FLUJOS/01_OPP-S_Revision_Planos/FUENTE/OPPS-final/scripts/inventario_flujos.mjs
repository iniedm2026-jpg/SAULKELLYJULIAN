// Solo lectura: inventario de los flujos OPPS del respaldo + estado actual y últimas ejecuciones.
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const DIR = "D:/FLUJOS OPPS/backup final/flujos";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const token = await getAccessToken();
const get = async url => (await fetch(url + (url.includes("?") ? "&" : "?") + "api-version=2016-11-01", { headers: { Authorization: `Bearer ${token}` } })).json();

const salida = [];
for (const archivo of fs.readdirSync(DIR).filter(f => f.endsWith(".json"))) {
  const s = JSON.parse(fs.readFileSync(path.join(DIR, archivo), "utf8"));
  const [nombreT, trig] = Object.entries(s.definition.triggers)[0];
  const tipo = trig.kind || trig.type;
  const op = trig.inputs?.host?.operationId || (trig.recurrence ? `cada ${trig.recurrence.interval} ${trig.recurrence.frequency}` : "");
  const actual = await get(`${B}/${s.flowId}`);
  const runs = (await get(`${B}/${s.flowId}/runs?$top=10`)).value || [];
  const conteo = runs.reduce((a, r) => ((a[r.properties.status] = (a[r.properties.status] || 0) + 1), a), {});
  salida.push({
    flujo: s.displayName, id: s.flowId, estado: actual.properties?.state, modificadoRespaldo: s.lastModifiedTime,
    modificadoAhora: actual.properties?.lastModifiedTime, disparador: `${nombreT} (${tipo}${op ? ", " + op : ""})`,
    ultimas10: conteo, ultima: runs[0] ? `${runs[0].properties.startTime} ${runs[0].properties.status}` : "sin ejecuciones",
  });
}
fs.writeFileSync("D:/ClaudeTemp/OPPS-final/analisis/inventario_flujos.json", JSON.stringify(salida, null, 2));
for (const f of salida) console.log(`${f.flujo} | ${f.estado} | resp ${f.modificadoRespaldo?.slice(0, 19)} | ahora ${f.modificadoAhora?.slice(0, 19)} | ${f.disparador} | ${JSON.stringify(f.ultimas10)} | ${f.ultima}`);
