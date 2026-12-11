// Solo lectura: respalda todos los flujos relacionados con Entregables en los entornos con flujos
// (nombre ENT* / "entreg", o que usen el sitio ENTgestionEntregables o la lista Entregables1).
// Uso: node respaldar_flujos.mjs <carpeta destino>
import fs from "node:fs";
import path from "node:path";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const DEST = path.join(process.argv[2], "flujos");
fs.mkdirSync(DEST, { recursive: true });
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const ENVS = { IN_Prod: "9abd7fc3-6832-e290-b7fb-b9274ab38415", IN_DevTest: "e42f9227-da75-e921-a616-9693cdb45315", ProductividadPersonal: "Default-e9d094df-e4a7-405f-aeaf-13ec2fb28cef" };
const resumen = [];
for (const [en, env] of Object.entries(ENVS)) {
  const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${env}`;
  let url = `${B}/flows?api-version=2016-11-01`; const fl = [];
  while (url) { const j = await (await fetch(url, H)).json(); fl.push(...(j.value || [])); url = j.nextLink || null; }
  for (const f of fl) {
    const j = await (await fetch(`${B}/flows/${f.name}?api-version=2016-11-01&$expand=properties.connectionreferences`, H)).json();
    const p = j.properties || {}; const s = JSON.stringify(p.definition || {});
    const porNombre = /^ENT|entreg/i.test(p.displayName || "");
    const porSitio = /ENTgestionEntregables|Entregables1/i.test(s);
    if (!porNombre && !porSitio) continue;
    const out = { flowId: f.name, environment: env, displayName: p.displayName, state: p.state, createdTime: p.createdTime, lastModifiedTime: p.lastModifiedTime, definition: p.definition, connectionReferences: p.connectionReferences };
    const archivo = `${en}__${String(p.displayName).replace(/[<>:"/\\|?*]/g, "_")}__${f.name}.json`;
    fs.writeFileSync(path.join(DEST, archivo), JSON.stringify(out, null, 2));
    const disparador = Object.entries(p.definition?.triggers || {}).map(([k, v]) => `${k} (${v.type}${v.kind ? "/" + v.kind : ""}${v.recurrence ? " cada " + v.recurrence.interval + " " + v.recurrence.frequency : ""})`).join(", ");
    const correo = /SendEmail|sendMail/i.test(s);
    resumen.push({ entorno: en, nombre: p.displayName, id: f.name, estado: p.state, modificado: p.lastModifiedTime, disparador, envia_correo: correo, motivo: [porNombre && "nombre", porSitio && "sitio/lista"].filter(Boolean).join("+") });
    console.log(en.padEnd(22), (p.state || "").padEnd(8), (p.lastModifiedTime || "").slice(0, 19), p.displayName, f.name, "|", disparador, correo ? "| CORREO" : "");
  }
}
fs.writeFileSync(path.join(DEST, "_resumen_flujos.json"), JSON.stringify(resumen, null, 2));
console.log("respaldados:", resumen.length);
