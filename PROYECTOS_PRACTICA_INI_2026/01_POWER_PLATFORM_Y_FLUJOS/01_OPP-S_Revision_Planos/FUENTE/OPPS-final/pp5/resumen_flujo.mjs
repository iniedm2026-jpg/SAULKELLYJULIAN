// Resume un flujo: disparador (parámetros) y acciones con sus parámetros principales.
import fs from "node:fs";
const f = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const d = f.definition;
for (const [n, t] of Object.entries(d.triggers)) {
  console.log("DISPARADOR", n, t.type, t.kind || "", t.inputs?.host?.operationId || "", JSON.stringify(t.inputs?.parameters || "").slice(0, 200));
  if (t.inputs?.schema) console.log("  params:", Object.entries(t.inputs.schema.properties || {}).map(([k, v]) => `${k}(${v.title}:${v.type})`).join(", "), "req:", JSON.stringify(t.inputs.schema.required));
}
const L = Number(process.argv[3] || 140);
const walk = (acts, ind) => { for (const [n, a] of Object.entries(acts || {})) {
  const ip = a.inputs?.parameters || {};
  const op = a.inputs?.host?.operationId || a.type;
  const det = Object.entries(ip).filter(([k]) => !["dataset"].includes(k)).map(([k, v]) => `${k}=${JSON.stringify(v).replace(/\r\n|\n/g, " ").replace(/\s+/g, " ").slice(0, L)}`).join(" | ");
  const extra = a.type === "If" ? " cond=" + JSON.stringify(a.expression).slice(0, L) : a.type === "Foreach" ? " foreach=" + JSON.stringify(a.foreach).slice(0, L) : ["Compose", "SetVariable", "InitializeVariable", "Response", "Select", "Query", "Http"].includes(a.type) ? " in=" + JSON.stringify(a.inputs).replace(/\s+/g, " ").slice(0, L) : "";
  console.log(`${ind}${n} [${op}] after=${Object.keys(a.runAfter || {}).join(",")}${extra} ${det}`);
  walk(a.actions, ind + "  ");
  if (a.else) { console.log(ind + "  <else>"); walk(a.else.actions, ind + "  "); }
  for (const [cn, c] of Object.entries(a.cases || {})) { console.log(ind + "  <case " + cn + ">"); walk(c.actions, ind + "  "); }
  if (a.default) { console.log(ind + "  <default>"); walk(a.default.actions, ind + "  "); }
}};
walk(d.actions, "");
