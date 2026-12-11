// OPPSguardadofinal: el comentario de una imagen puede llegar vacío (null) desde la app.
// Con el esquema anterior ("type": "string", obligatorio) Parse_JSON fallaba DESPUÉS de marcar el
// proyecto como Completado, y no se generaban el consolidado ni el correo (proyecto 145, 26/10/2026).
// Uso: node guardadofinal.mjs <carpeta destino>
import fs from "node:fs";
import path from "node:path";

const ORIGEN = "D:/FLUJOS OPPS/backup final/flujos/OPPSguardadofinal__5ed619dc-754d-4005-bab9-b8b9e181383e.json";
const destino = process.argv[2];
const snap = JSON.parse(fs.readFileSync(ORIGEN, "utf8"));
const cambios = [];
(function recorrer(acciones, ruta) {
  for (const [nombre, a] of Object.entries(acciones || {})) {
    if (a.type === "ParseJson") {
      const item = a.inputs.schema.properties.Imagenes.items;
      if (JSON.stringify(item.properties.Comentario) !== JSON.stringify({ type: "string" })) throw new Error(`${nombre}: esquema inesperado`);
      item.properties.Comentario = { type: ["string", "null"] };
      item.required = item.required.filter(r => r !== "Comentario");
      cambios.push(`${ruta}${nombre}: Comentario admite null y deja de ser obligatorio`);
    }
    recorrer(a.actions, ruta + nombre + "/");
    if (a.else) recorrer(a.else.actions, ruta + nombre + "(no)/");
  }
})(snap.definition.actions, "");
if (cambios.length !== 2) throw new Error(`Se esperaban 2 Parse_JSON y se cambiaron ${cambios.length}`);
fs.mkdirSync(destino, { recursive: true });
fs.writeFileSync(path.join(destino, path.basename(ORIGEN)), JSON.stringify(snap, null, 2));
console.log(cambios.join("\n"));
