// Solo lectura: respalda las apps de Entregables (versión publicada vigente + lista de versiones + metadatos)
// y extrae sus pantallas (.pa.yaml). Uso: node respaldar_apps.mjs <carpeta destino>
import fs from "node:fs";
import path from "node:path";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415";
const APPS = { GestionEntregables: "3d28b61a-4e7b-4830-a461-8f3e474c3913", Entregables1: "8f559c52-b051-418c-8a9c-513f971eca72" };
const DEST = process.argv[2];
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const H = { headers: { Authorization: `Bearer ${tok}` } };
const norm = k => k.split(String.fromCharCode(92)).join("/");
for (const [nom, id] of Object.entries(APPS)) {
  const dir = path.join(DEST, "app", nom);
  fs.mkdirSync(dir, { recursive: true });
  const app = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${id}?api-version=2016-11-01&$filter=environment eq '${ENV}'&$expand=unpublishedAppDefinition`, H)).json();
  const p = app.properties;
  // Lista de versiones (con paginación), numeradas como el portal.
  let url = `https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${id}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`; const vers = [];
  while (url) { const j = await (await fetch(url, H)).json(); vers.push(...(j.value || [])); url = j.nextLink || null; }
  const filas = vers.map(v => { const q = v.properties.appDefinition?.properties || {}; return { name: v.name, ciclo: q.lifeCycleId, publicada: q.lastPublishTime || "", modificada: q.lastModifiedTime || "", uri: q.appUris?.documentUri?.value }; }).sort((a, b) => a.name.localeCompare(b.name));
  filas.forEach((f, i) => f.numero = i + 1);
  const meta = { ...app, properties: { ...p, appUris: undefined, unpublishedAppDefinition: undefined } };
  fs.writeFileSync(path.join(dir, "app_metadatos.json"), JSON.stringify(meta, null, 2));
  fs.writeFileSync(path.join(dir, "app_versiones.json"), JSON.stringify(filas.map(({ uri, ...r }) => r), null, 2));
  // Versión publicada vigente (documento del app) y, si hay, el último borrador/autoguardado posterior.
  const vig = p.appVersion.replace(/[-:]/g, "").replace(/\.\d+/, "");
  const descargar = async (uri, etiqueta) => {
    const r = await fetch(uri); const buf = Buffer.from(await r.arrayBuffer());
    if (!r.ok) { console.log(nom, etiqueta, "ERROR", r.status); return null; }
    fs.writeFileSync(path.join(dir, `${nom}__${etiqueta}.msapp`), buf);
    const z = leerZip(buf); const src = Object.keys(z).filter(k => norm(k).startsWith("Src/"));
    const sd = path.join(dir, `pantallas_${etiqueta}`); fs.mkdirSync(sd, { recursive: true });
    for (const k of src) fs.writeFileSync(path.join(sd, norm(k).slice(4)), z[k]);
    return { bytes: buf.length, pantallas: src.map(k => norm(k).slice(4)) };
  };
  const pub = await descargar(p.appUris.documentUri.value, `publicada_${vig}`);
  const ult = filas[filas.length - 1];
  let extra = null;
  if (ult && ult.name !== vig && ult.uri) extra = await descargar(ult.uri, `ultimo_${ult.ciclo}_${ult.name}`);
  console.log(`${nom}: publicada ${vig} (${p.lastPublishTime}) ${pub?.bytes} bytes; ${filas.length} versiones; última: ${ult?.name} ${ult?.ciclo}${extra ? " (descargada)" : ""}`);
  console.log("   pantallas:", pub?.pantallas.join(", "));
  console.log("   conexiones:", Object.values(p.connectionReferences || {}).map(c => `${c.displayName}${c.dataSources ? " [" + c.dataSources.join(", ") + "]" : ""}`).join(" | "));
}
