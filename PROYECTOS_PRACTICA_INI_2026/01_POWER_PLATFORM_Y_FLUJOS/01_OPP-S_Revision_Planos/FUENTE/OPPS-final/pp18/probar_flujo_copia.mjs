// Copia temporal del flujo OPPSdxfASvg (misma definición; entrada por Compose y respuestas como Compose) para probar su lógica.
import fs from "node:fs";
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const real = JSON.parse(fs.readFileSync("OPPSdxfASvg.json", "utf8"));
for (const f of process.argv.slice(2)) {
  let txt = JSON.stringify(real.definition.actions).replaceAll("triggerBody()?['file']?['contentBytes']", "outputs('Entrada')").replaceAll("outputs('Resultado')", "outputs('ResultadoDxf')").replaceAll('"Resultado":', '"ResultadoDxf":');
  const acciones = JSON.parse(txt);
  const convertirRespuestas = o => { for (const [k, v] of Object.entries(o)) { if (v.type === "Response") o[k] = { type: "Compose", runAfter: v.runAfter, inputs: v.inputs.body };
    if (v.actions) convertirRespuestas(v.actions); if (v.else?.actions) convertirRespuestas(v.else.actions); } };
  convertirRespuestas(acciones);
  acciones.Tamano_valido.runAfter = { Entrada: ["Succeeded"] };
  const todas = { Entrada: { type: "Compose", runAfter: {}, inputs: fs.readFileSync(f).toString("base64") }, ...acciones };
  const t0 = Date.now();
  const r = await ejecutarTemporal({ nombre: "OPPSdxfASvg_copia", connectionReferences: real.connectionReferences, actions: todas,
    resultado: { r: "@coalesce(outputs('Responder'), outputs('Responder_error'), outputs('Responder_muy_grande'))" } });
  const j = r.salida?.r || {};
  console.log(f.split("/").pop(), r.estado, Math.round((Date.now() - t0) / 1000) + " s | ok", j.ok, "|", j.mensaje, "| omitidas", j.omitidas, "| svg", (j.svg || "").length);
}
