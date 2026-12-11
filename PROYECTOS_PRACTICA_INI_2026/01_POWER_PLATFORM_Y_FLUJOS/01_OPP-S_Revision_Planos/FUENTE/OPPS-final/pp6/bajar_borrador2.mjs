// Solo lectura: toma el documentUri del borrador desde la lista de versiones y lo intenta descargar.
import fs from "node:fs";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import { leerZip } from "file:///D:/ClaudeTemp/OPPS-final/scripts/zip.mjs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", APP = "de1315a7-d3c1-4c5d-9a23-28e31de2af5c", VER = process.argv[2], DEST = process.argv[3];
const t = loadToken();
const tok = (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope: "https://service.powerapps.com//.default" })).access_token;
const H = { headers: { Authorization: `Bearer ${tok}` } };
const vers = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apps/${APP}/versions?api-version=2016-11-01&$filter=environment eq '${ENV}'`, H)).json();
const v = vers.value.find(x => x.name === VER);
const uri = v?.properties?.appDefinition?.properties?.appUris?.documentUri?.value;
console.log("encontrada:", !!v, "uri:", uri ? uri.replace(/sig=[^&]+/, "sig=…").slice(0, 200) : null);
const r = await fetch(uri); const buf = Buffer.from(await r.arrayBuffer());
console.log("descarga:", r.status, buf.length, r.ok ? "" : buf.slice(0, 300).toString());
if (!r.ok) process.exit(1);
fs.writeFileSync(`${DEST}/borrador.msapp`, buf);
const z = leerZip(buf);
for (const k of Object.keys(z).filter(k => /^Src[\/]/.test(k))) fs.writeFileSync(`${DEST}/${k.slice(4)}`, z[k]);
console.log(Object.keys(z).filter(k => /^Src[\/]/.test(k)).join(", "));
