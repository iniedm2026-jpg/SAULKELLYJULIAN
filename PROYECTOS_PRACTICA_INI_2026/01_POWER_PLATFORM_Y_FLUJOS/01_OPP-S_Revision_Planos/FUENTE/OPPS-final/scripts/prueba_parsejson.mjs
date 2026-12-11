// Solo lectura: comprueba el esquema nuevo de OPPSguardadofinal con la entrada real que falló (proyecto 145).
import fs from "node:fs";
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const snap = JSON.parse(fs.readFileSync("D:/ClaudeTemp/OPPS-final/borradores/flujos/OPPSguardadofinal__5ed619dc-754d-4005-bab9-b8b9e181383e.json", "utf8"));
const esquema = snap.definition.actions.Condition_AprobadoRechazado.actions?.Parse_JSON?.inputs.schema
  ?? JSON.parse(JSON.stringify(snap.definition.actions)).Condition_AprobadoRechazado.actions.Parse_JSON.inputs.schema;
const entrada = JSON.stringify({ EmailEncargado: "6", EmailINI: "1", EmailSUPOPPS: "6", IDProyecto: 145, Imagenes: [
  { Comentario: "<p>PROYECTO EDITADO</p>", ComentarioRechazado: "", Estado: "Aprobar", Nombre: "a.svg", RutaAbsoluta: "x/a.svg" },
  { Comentario: null, ComentarioRechazado: "", Estado: "Aprobar", Nombre: "b.svg", RutaAbsoluta: "x/b.svg" }] });
const r = await ejecutarTemporal({
  nombre: "probar_parsejson",
  actions: {
    Parse_JSON: { type: "ParseJson", runAfter: {}, inputs: { content: entrada, schema: esquema } },
    Texto: { type: "Compose", runAfter: { Parse_JSON: ["Succeeded"] }, inputs: "@concat('[', body('Parse_JSON')?['Imagenes']?[1]?['Comentario'], ']')" },
  },
  resultado: { parse: "@actions('Parse_JSON')?['status']", texto: "@outputs('Texto')" },
  connectionReferences: {},
});
console.log(JSON.stringify(r, null, 2));
