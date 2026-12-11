// Entregables: crea, ejecuta, revisa y elimina los flujos nuevos (solo los de pp6/flujos_nuevos; nunca toca los existentes).
// Uso: node publicar.mjs crear <Nombre> | ejecutar <Nombre> | ver <Nombre> | borrar <Nombre>
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";

const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
const DIR = "D:/ClaudeTemp/Entregables";
const IDS = `${DIR}/flujos_ids.json`;
const [accion, nombre] = process.argv.slice(2);
const ids = fs.existsSync(IDS) ? JSON.parse(fs.readFileSync(IDS, "utf8")) : {};
const token = await getAccessToken();
const call = async (method, url, body) => {
  const full = url.includes("api.flow") ? `${url}${url.includes("?") ? "&" : "?"}api-version=2016-11-01` : url;
  const r = await fetch(full, { method, headers: url.includes("api.flow") ? { Authorization: `Bearer ${token}`, "Content-Type": "application/json" } : {}, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); let j; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { status: r.status, body: j };
};
const todos = async () => [
  ...((await call("GET", `${B}?$filter=search('personal')`)).body?.value || []),
  ...((await call("GET", `${B}?$filter=search('team')`)).body?.value || []),
];

if (accion === "crear") {
  const snap = JSON.parse(fs.readFileSync(`${DIR}/flujos_nuevos/${nombre}.json`, "utf8"));
  const ya = (await todos()).find(f => f.properties?.displayName === nombre);
  if (ya) { console.log("Ya existe:", ya.name, ya.properties.state); ids[nombre] = ya.name; }
  else {
    const c = await call("POST", B, { properties: { displayName: nombre, definition: snap.definition, connectionReferences: snap.connectionReferences, state: "Started" } });
    if (c.status >= 300) { console.log("Error:", c.status, JSON.stringify(c.body).slice(0, 2000)); process.exit(1); }
    console.log("Creado:", c.body.name, c.body.properties?.state);
    ids[nombre] = c.body.name;
  }
  fs.writeFileSync(IDS, JSON.stringify(ids, null, 2));
} else if (accion === "ejecutar") {
  const r = await call("POST", `${B}/${ids[nombre]}/triggers/manual/run`, {});
  console.log("ejecutar:", r.status, JSON.stringify(r.body).slice(0, 500));
} else if (accion === "ver") {
  const runs = (await call("GET", `${B}/${ids[nombre]}/runs?$top=1`)).body.value;
  if (!runs?.length) { console.log("sin ejecuciones"); process.exit(0); }
  const run = runs[0];
  console.log("ejecución", run.name, run.properties.status, run.properties.startTime);
  const acts = (await call("GET", `${B}/${ids[nombre]}/runs/${run.name}/actions`)).body.value;
  for (const a of acts) {
    const p = a.properties;
    const o = p.outputsLink ? (await call("GET", p.outputsLink.uri)).body : null;
    console.log(`- ${a.name}: ${p.status} ${p.error ? JSON.stringify(p.error).slice(0, 400) : ""}`);
    if (o) console.log("   ", JSON.stringify(o.body ?? o).slice(0, 1500));
  }
} else if (accion === "borrar") {
  if (!/^(OPPStmp|ENTtmp)/.test(nombre)) { console.log("Solo se borran los flujos temporales OPPStmp*"); process.exit(1); }
  const r = await call("DELETE", `${B}/${ids[nombre]}`);
  console.log("borrar:", r.status);
  if (r.status < 300) { delete ids[nombre]; fs.writeFileSync(IDS, JSON.stringify(ids, null, 2)); }
} else console.log("Uso: node publicar.mjs crear|ejecutar|ver|borrar <Nombre>");
