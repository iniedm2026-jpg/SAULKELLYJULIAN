import { loadToken, tokenRequest } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
const t = loadToken();
const tok = async scope => (await tokenRequest(t.tenant_id, { grant_type: "refresh_token", refresh_token: t.refresh_token, scope })).access_token;
const pa = await tok("https://service.powerapps.com//.default");
const env = "e42f9227-da75-e921-a616-9693cdb45315";
const conn = process.env.CONN || "shared-sharepointonl-d6a16fd5-9dbe-4254-a6a5-09128718c62e";
const c = await (await fetch(`https://api.powerapps.com/providers/Microsoft.PowerApps/apis/shared_sharepointonline/connections/${conn}?api-version=2016-11-01&$filter=environment eq '${env}'`, { headers: { Authorization: `Bearer ${pa}` } })).json();
const tl = c.properties.testLinks?.[0]?.requestUri || "";
const i = tl.indexOf(conn);
const rt = i > 0 ? tl.slice(0, i + conn.length) : null;
console.log("runtime:", rt ? rt.replace(conn, "<conn>") : "none", "| testLink:", tl.replace(conn, "<conn>"));
if (!rt) process.exit();
const hub = await tok("https://api.powerplatform.com//.default");
const H = { headers: { Authorization: `Bearer ${hub}` } };
const enc = s => encodeURIComponent(encodeURIComponent(s));
const mode = process.argv[2];
if (mode === "tables") {
  for (const site of process.argv.slice(3)) {
    const r = await fetch(`${rt}/datasets/${enc(site)}/tables`, H);
    const j = await r.json();
    console.log(site, r.status, (j.value || []).map(x => `${x.DisplayName}=${x.Name}`).join(" ; ") || JSON.stringify(j).slice(0, 300));
  }
} else if (mode === "datasets") {
  const r = await fetch(`${rt}/datasets`, H);
  const j = await r.json();
  console.log(r.status, (j.value || []).map(x => `${x.DisplayName}=${x.Name}`).join("\n") || JSON.stringify(j).slice(0, 300));
}
