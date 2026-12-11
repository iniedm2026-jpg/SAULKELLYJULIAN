// Descarga definiciones de flujos (solo lectura) y genera un resumen compacto por flujo.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const [, , salidaDir, ...ids] = process.argv;
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const token = await getAccessToken();
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows`;
fs.mkdirSync(salidaDir, { recursive: true });

function recorrer(acts, nivel, out) {
  for (const [n, a] of Object.entries(acts || {})) {
    const h = a.inputs?.host || {};
    const p = a.inputs?.parameters || {};
    const api = (h.apiId || "").split("/").pop();
    let det = "";
    if (api === "shared_sharepointonline") det = [p.table && `lista=${a.metadata?.[p.table] || p.table}`, p["parameters/uri"] && `uri=${String(p["parameters/uri"]).split("?")[0]}`, p.$filter && `filtro=${String(p.$filter).slice(0, 80)}`, p.folderPath && `carpeta=${p.folderPath}`, p.name && `nombre=${String(p.name).slice(0, 60)}`].filter(Boolean).join(" ");
    else if (api === "shared_excelonlinebusiness") det = [p.table && `tabla=${p.table}`, p.scriptId && "script", p.file && `archivo=${String(p.file).slice(0, 70)}`].filter(Boolean).join(" ");
    else if (api === "shared_office365") det = [p.Uri && `uri=${String(p.Uri).replace(/\?.*/, "")}`, p["emailMessage/Subject"] && `asunto=${String(p["emailMessage/Subject"]).slice(0, 60)}`].filter(Boolean).join(" ");
    else if (api === "shared_teams") det = [p["body/recipient"] && "chat/canal", p.poster && `de=${p.poster}`, p.location && `en=${p.location}`].filter(Boolean).join(" ");
    else if (a.type === "Http") det = `${a.inputs?.method} ${String(a.inputs?.uri || "").replace(/\?.*/, "").slice(0, 110)}`;
    else if (a.type === "Response") det = `respuesta=${JSON.stringify(a.inputs?.body || "").slice(0, 120)}`;
    else if (a.type === "Recurrence") det = JSON.stringify(a.recurrence);
    else if (a.type === "Wait") det = JSON.stringify(a.inputs?.interval || "");
    else if (a.type === "Terminate") det = JSON.stringify(a.inputs || "");
    out.push(`${"  ".repeat(nivel)}- ${n} [${a.type}${h.operationId ? ": " + api.replace("shared_", "") + "." + h.operationId : ""}] ${det}`.slice(0, 260));
    recorrer(a.actions, nivel + 1, out);
    if (a.else) { out.push(`${"  ".repeat(nivel)}  [si no]`); recorrer(a.else.actions, nivel + 1, out); }
    if (a.cases) for (const [c, v] of Object.entries(a.cases)) { out.push(`${"  ".repeat(nivel)}  [caso ${c}]`); recorrer(v.actions, nivel + 1, out); }
    if (a.default) { out.push(`${"  ".repeat(nivel)}  [predeterminado]`); recorrer(a.default.actions, nivel + 1, out); }
  }
}

for (const id of ids) {
  const r = await (await fetch(`${B}/${id}?api-version=2016-11-01`, { headers: { Authorization: `Bearer ${token}` } })).json();
  const p = r.properties;
  if (!p) { console.log("No se pudo leer", id, JSON.stringify(r).slice(0, 200)); continue; }
  fs.writeFileSync(`${salidaDir}/${p.displayName.replace(/[^A-Za-z0-9_+-]/g, "_")}.json`, JSON.stringify({ displayName: p.displayName, created: p.createdTime, modified: p.lastModifiedTime, state: p.state, definition: p.definition, connectionReferences: p.connectionReferences }, null, 1));
  const out = [];
  for (const [n, t] of Object.entries(p.definition.triggers || {})) {
    const h = t.inputs?.host || {};
    let det = "";
    if (t.type === "Request") det = `entradas=${Object.keys(t.inputs?.schema?.properties || {}).map(k => t.inputs.schema.properties[k].title || k).join(", ")}`;
    if (t.type === "Recurrence") det = JSON.stringify(t.recurrence);
    if (h.operationId) det += ` ${h.apiId.split("/").pop()}.${h.operationId} ${JSON.stringify(t.inputs?.parameters || {}).slice(0, 160)}`;
    out.push(`DISPARADOR ${n} [${t.type}${t.kind ? "/" + t.kind : ""}] ${det}`);
  }
  recorrer(p.definition.actions, 0, out);
  const res = `### ${p.displayName} | creado ${p.createdTime?.slice(0, 10)} | modificado ${p.lastModifiedTime?.slice(0, 10)} | ${p.state} | conexiones: ${Object.values(p.connectionReferences || {}).map(c => c.displayName || c.apiName).join(", ")}\n${out.join("\n")}\n`;
  fs.writeFileSync(`${salidaDir}/${p.displayName.replace(/[^A-Za-z0-9_+-]/g, "_")}.txt`, res);
  console.log(`${p.displayName}: ${out.length} líneas`);
}
