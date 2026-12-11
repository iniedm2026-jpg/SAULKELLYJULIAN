// Llama al flujo real OPPSdxfASvg como lo hace Power Apps (archivo en contentBytes) y muestra la respuesta.
import fs from "node:fs";
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const B = "https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/9abd7fc3-6832-e290-b7fb-b9274ab38415/flows/f1e191a5-e399-4ac8-8bef-df92140f7b69";
import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const tok = await getAccessToken();
const _t = loadToken();
const ppTok = (await tokenRequest(_t.tenant_id, { grant_type: "refresh_token", refresh_token: _t.refresh_token, scope: "https://api.powerplatform.com/.default" })).access_token;
const cb = await (await fetch(`${B}/triggers/manual/listCallbackUrl?api-version=2016-11-01`, { method: "POST", headers: { Authorization: `Bearer ${tok}` } })).json();
const url = cb.response?.value || cb.value;
console.log("host:", new URL(url).host);
if (!url) { console.log("sin URL:", JSON.stringify(cb).slice(0, 400)); process.exit(1); }
for (const f of process.argv.slice(2)) {
  const t0 = Date.now();
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${ppTok}` }, body: JSON.stringify({ file: { name: f.split("/").pop(), contentBytes: fs.readFileSync(f).toString("base64") } }) });
  const x = await r.text(); let j; try { j = JSON.parse(x); } catch { j = { crudo: x.slice(0, 300) }; }
  console.log(f.split("/").pop(), r.status, Math.round((Date.now() - t0) / 1000) + " s", "| ok", j.ok, "|", j.mensaje, "| omitidas", j.omitidas, "| svg", (j.svg || "").length);
}
