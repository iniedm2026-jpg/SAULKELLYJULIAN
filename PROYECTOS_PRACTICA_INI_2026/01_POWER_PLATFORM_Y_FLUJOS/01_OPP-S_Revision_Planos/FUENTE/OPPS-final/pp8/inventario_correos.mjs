// Solo lectura: lista cada acción que envía correo en los flujos respaldados, con destinatarios y adjuntos.
import fs from "node:fs";
const DIR = process.argv[2] || "D:/ClaudeTemp/OPPS-final/pp8/flujos_antes";
const esCorreo = a => a.type?.startsWith("OpenApiConnection") && /office365|outlook|sendmail/i.test(a.inputs?.host?.apiId || a.inputs?.host?.connectionName || "") && /Send|Mail|Reply|Forward/i.test(a.inputs?.host?.operationId || "");
const esHttpMail = a => a.type === "OpenApiConnection" && /sendMail/i.test(JSON.stringify(a.inputs?.parameters || {}));
function walk(acts, ruta, out) {
  for (const [k, v] of Object.entries(acts || {})) {
    if (esCorreo(v) || esHttpMail(v)) out.push({ ruta: ruta + k, op: v.inputs.host.operationId, p: v.inputs.parameters, runAfter: v.runAfter });
    walk(v.actions, ruta + k + " > ", out);
    if (v.else) walk(v.else.actions, ruta + k + " (else) > ", out);
    if (v.cases) for (const [c, cv] of Object.entries(v.cases)) walk(cv.actions, ruta + k + ` [${c}] > `, out);
    if (v.default) walk(v.default.actions, ruta + k + " [default] > ", out);
  }
}
for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".json"))) {
  const j = JSON.parse(fs.readFileSync(`${DIR}/${f}`, "utf8"));
  const out = []; walk(j.definition.actions, "", out);
  if (!out.length) { console.log(`\n### ${j.displayName} (${j.state}): sin correos`); continue; }
  console.log(`\n### ${j.displayName} (${j.state}): ${out.length} correo(s)`);
  for (const c of out) {
    const p = c.p;
    console.log(`  - ${c.ruta} [${c.op}]`);
    console.log(`      To: ${p["emailMessage/To"]}`);
    if (p["emailMessage/Cc"]) console.log(`      Cc: ${p["emailMessage/Cc"]}`);
    if (p["emailMessage/Bcc"]) console.log(`      Bcc: ${p["emailMessage/Bcc"]}`);
    console.log(`      Asunto: ${String(p["emailMessage/Subject"]).slice(0, 160)}`);
    console.log(`      Adjuntos: ${p["emailMessage/Attachments"] ? JSON.stringify(p["emailMessage/Attachments"]).slice(0, 120) : "—"}`);
  }
}
