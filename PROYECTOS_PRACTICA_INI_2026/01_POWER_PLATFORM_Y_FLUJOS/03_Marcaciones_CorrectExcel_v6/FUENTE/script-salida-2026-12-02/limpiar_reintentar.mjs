// Reintenta enviar a la papelera la carpeta de prueba cada 5 min (máx. 12 veces) hasta que se liberen los bloqueos de Excel.
import { execFileSync } from "node:child_process";
for (let i = 1; i <= 12; i++) {
  await new Promise(r => setTimeout(r, 5 * 60 * 1000));
  const out = execFileSync("node", ["limpiar_prueba.mjs"], { encoding: "utf8" });
  const d = JSON.parse(out);
  const existe = d?.despues?.value;
  console.log(new Date().toISOString(), "intento", i, "| archivos", JSON.stringify(d.antes), "| papelera", d?.papelera, "| carpeta existe:", existe);
  if (existe === false) { console.log("LISTO: carpeta de prueba enviada a la papelera"); process.exit(0); }
}
console.log("NO SE PUDO: siguen bloqueados");
