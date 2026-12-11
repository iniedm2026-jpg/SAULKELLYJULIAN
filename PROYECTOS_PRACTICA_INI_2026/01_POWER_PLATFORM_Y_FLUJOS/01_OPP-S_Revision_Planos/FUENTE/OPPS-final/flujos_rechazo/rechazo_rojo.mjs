// "Rechazado" en rojo oscuro en lo que se ve al cambiar de estado (28/10). Parte de las definiciones vigentes (antes/)
// y deja las nuevas en despues/. Solo cambia colores: ni acciones, ni condiciones, ni destinatarios.
//  - OPPSconsolidadoPDF, correo de rechazo: la celda "Estado Actual: Rechazado" (era azul #005a9e).
//  - OPPSguardadofinal, informe que se adjunta (PDF/HTML): el cuadro de cada documento rechazado (borde y
//    "Estado: Rechazado") y el cuadro "Comentario de Rechazo". Los aprobados quedan como estaban (azul).
import fs from "node:fs";
import path from "node:path";

const ROJO = "#A4262C";
const ANTES = "D:/ClaudeTemp/OPPS-final/flujos_rechazo/antes";
const DESPUES = "D:/ClaudeTemp/OPPS-final/flujos_rechazo/despues";
fs.mkdirSync(DESPUES, { recursive: true });
const cambios = [];

function una(texto, viejo, nuevo, donde) {
  const n = texto.split(viejo).length - 1;
  if (n !== 1) throw new Error(`${donde}: se esperaba 1 vez y hay ${n}: ${viejo.slice(0, 80)}`);
  cambios.push(donde);
  return texto.replace(viejo, () => nuevo);
}
const leer = prefijo => {
  const f = fs.readdirSync(ANTES).find(x => x.startsWith(prefijo + "__"));
  return [f, JSON.parse(fs.readFileSync(path.join(ANTES, f), "utf8"))];
};
const acciones = d => (d.properties || d).definition.actions;

// 1) OPPSconsolidadoPDF: celda del estado en el correo de rechazo.
{
  const [f, d] = leer("OPPSconsolidadoPDF");
  const a = acciones(d).Condicion_tipo_correo.actions.Enviar_correo_rechazo.inputs.parameters;
  a["emailMessage/Body"] = una(a["emailMessage/Body"],
    `<td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:#005a9e;">\n            Rechazado`,
    `<td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:${ROJO};">\n            Rechazado`,
    "OPPSconsolidadoPDF / Enviar_correo_rechazo: celda Estado Actual");
  fs.writeFileSync(path.join(DESPUES, f), JSON.stringify(d, null, 2));
}

// 2) OPPSguardadofinal: estilos y cuadros del informe.
{
  const [f, d] = leer("OPPSguardadofinal");
  const A = acciones(d);
  const css = `.comentario{\n    border-left: 4px solid #003e6b;\n    background: #f9f9f9;\n    padding: 12px;\n    margin-top: 10px;\n    margin-bottom: 25px;\n    font-size: 12px;\n}\n`;
  const cssNuevo = css + `\n/* Documento rechazado: el cuadro y su estado en rojo oscuro. */\n.comentario.rechazado{\n    border-left-color: ${ROJO};\n}\n\n.estado-rechazado{\n    color: ${ROJO};\n    font-weight: bold;\n}\n`;
  for (const k of ["Initialize_variable_varHTML", "Initialize_variable_varHTML_1"]) {
    const v = A[k].inputs.variables[0];
    v.value = una(v.value, css, cssNuevo, `OPPSguardadofinal / ${k}: estilos .rechazado`);
  }
  const ramas = [
    [A.Condition_AprobadoRechazado.actions.Apply_to_each.actions.Append_to_string_variable, "Apply_to_each"],
    [A.Condition_AprobadoRechazado.else.actions.Apply_to_each_1.actions.Append_to_string_variable_1, "Apply_to_each_1"],
  ];
  for (const [acc, bucle] of ramas) {
    const rech = `equals(items('${bucle}')?['Estado'],'Rechazar')`;
    let v = acc.inputs.value;
    v = una(v, "<div class='comentario'>", `<div class='comentario@{if(${rech}, ' rechazado', '')}'>`,
      `OPPSguardadofinal / ${bucle}: cuadro del documento`);
    const estado = `@{if(\n    equals(items('${bucle}')?['Estado'],'Aprobar'),\n    'Aprobado',\n    if(\n        equals(items('${bucle}')?['Estado'],'Rechazar'),\n        'Rechazado',\n        items('${bucle}')?['Estado']\n    )\n)}`;
    v = una(v, estado, `<span class='@{if(${rech}, 'estado-rechazado', '')}'>${estado}</span>`,
      `OPPSguardadofinal / ${bucle}: texto del estado`);
    acc.inputs.value = v;
  }
  const fin = A.Condition_AprobadoRechazado.else.actions.Append_to_string_variable_Final_1.inputs;
  fin.value = una(fin.value, "<div class='comentario'>", "<div class='comentario rechazado'>",
    "OPPSguardadofinal / Append_to_string_variable_Final_1: cuadro Comentario de Rechazo");
  fin.value = una(fin.value, "<strong>Comentario de Rechazo</strong>", "<strong class='estado-rechazado'>Comentario de Rechazo</strong>",
    "OPPSguardadofinal / Append_to_string_variable_Final_1: título del cuadro");
  fs.writeFileSync(path.join(DESPUES, f), JSON.stringify(d, null, 2));
}
console.log(cambios.join("\n"));
