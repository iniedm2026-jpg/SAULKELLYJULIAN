// Solo lectura: intenta descargar una versión concreta (p. ej. el borrador) con un SAS nuevo.
import fs from "node:fs";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c", VER = process.argv[2], DEST = process.argv[3];
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const H = { headers: { Authorization: `Bearer ${tok}` } };
const v = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions/${VER}?api-version=2016-11-01&$filter=environment eq '${ENV}'`, H)).json();
const p = v.properties?.appDefinition?.properties || v.properties || {};
const uri = p.appUris?.documentUri?.value;
console.log("ciclo:", p.lifeCycleId, "uri:", !!uri);
const r = await fetch(uri); const buf = Buffer.from(await r.arrayBuffer());
console.log("descarga:", r.status, buf.length);
if (!r.ok) process.exit(1);
const z = leerZip(buf);
for (const k of Object.keys(z).filter(k => /^Src[\/]/.test(k))) fs.writeFileSync(`${DEST}/${k.slice(4)}`, z[k]);
console.log(Object.keys(z).filter(k => /^Src[\/]/.test(k)).join(", "));
