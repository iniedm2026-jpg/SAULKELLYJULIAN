// Vista previa (solo local) del correo de rechazo y del informe con los colores nuevos: las expresiones @{...} se
// cambian por valores de ejemplo.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
const D = "D:/ClaudeTemp/OPPS-final/flujos_rechazo/despues";
const leer = p => JSON.parse(fs.readFileSync(path.join(D, fs.readdirSync(D).find(x => x.startsWith(p + "__"))), "utf8"));
const A1 = (d => (d.properties || d).definition.actions)(leer("OPPSconsolidadoPDF"));
const A2 = (d => (d.properties || d).definition.actions)(leer("OPPSguardadofinal"));
// Reemplaza @{...} (con llaves balanceadas) usando f(expresión).
function evaluar(t, f) {
  let out = "", i = 0;
  while (i < t.length) {
    const k = t.indexOf("@{", i);
    if (k < 0) { out += t.slice(i); break; }
    out += t.slice(i, k);
    let j = k + 2, depth = 1, enCadena = false;
    for (; j < t.length && depth > 0; j++) {
      const c = t[j];
      if (c === "'") enCadena = !enCadena;
      else if (!enCadena && c === "{") depth++;
      else if (!enCadena && c === "}") depth--;
    }
    out += f(t.slice(k + 2, j - 1));
    i = j;
  }
  return out;
}
const correo = evaluar(A1.Condicion_tipo_correo.actions.Enviar_correo_rechazo.inputs.parameters["emailMessage/Body"],
  e => /Motivos_rechazo/.test(e) ? "El plano no muestra la puerta de emergencia." : /\['body\/No'\]/.test(e) ? "Proyecto 145" : "Nombre Apellido");
const item = (estado, nombre) => evaluar(A2.Condition_AprobadoRechazado.else.actions.Apply_to_each_1.actions.Append_to_string_variable_1.inputs.value,
  e => {
    if (/' rechazado'/.test(e)) return estado === "Rechazar" ? " rechazado" : "";
    if (/'estado-rechazado'/.test(e)) return estado === "Rechazar" ? "estado-rechazado" : "";
    if (/'Aprobado'/.test(e)) return estado === "Rechazar" ? "Rechazado" : "Aprobado";
    if (/Nombre/.test(e)) return nombre;
    if (/Comentario/.test(e)) return estado === "Rechazar" ? "Falta la cota del pasillo." : "Correcto.";
    return "<div style='width:350px;height:120px;background:#e8eef5;display:flex;align-items:center;justify-content:center'>(imagen del documento)</div>";
  });
const inicio = evaluar(A2.Initialize_variable_varHTML_1.inputs.variables[0].value, e => /Logo/.test(e) ? "" : "Proyecto 145");
const fin = evaluar(A2.Condition_AprobadoRechazado.else.actions.Append_to_string_variable_Final_1.inputs.value, () => "No cumple con la norma de accesos.");
const informe = inicio + item("Aprobar", "Plano_1_img.svg") + item("Rechazar", "Plano_2_img.svg") + fin;
const html = `<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;display:flex;gap:20px;background:#eee;font-family:Segoe UI">
<div style="width:620px;background:#fff;padding:16px"><b>Correo de rechazo</b><hr>${correo}</div>
<div style="width:680px;background:#fff;zoom:0.8"><b>Informe (PDF)</b><hr>${informe.replace(/<\/?(html|head|body)[^>]*>/g, "").replace(/<meta[^>]*>/g, "")}</div></body></html>`;
const out = "D:/ClaudeTemp/OPPS-final/flujos_rechazo/vista_previa.html";
fs.writeFileSync(out, html);
execFileSync("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless", "--disable-gpu",
  "--user-data-dir=D:/ClaudeTemp/OPPS-final/flujos_rechazo/perfil", "--window-size=1380,1500",
  "--screenshot=D:\\ClaudeTemp\\OPPS-final\\flujos_rechazo\\vista_previa.png", "file:///" + out], { stdio: "ignore" });
console.log("ok");
