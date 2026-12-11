// Busca en las acciones de un flujo los textos con "Rechaz"/"Estado" y muestra el contexto (solo lectura).
// Uso: node buscar.mjs <flujo.json> [patrón]
import fs from "node:fs";
const d = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const patron = new RegExp(".{0,200}(" + (process.argv[3] || "Rechaz|RECHAZ|Estado|ESTADO") + ").{0,160}", "g");
const defn = (d.properties || d).definition;
(function rec(a) {
  for (const [k, v] of Object.entries(a || {})) {
    const t = JSON.stringify(v.inputs || "").replace(/\\r|\\n/g, " ").replace(/\\"/g, '"');
    const ms = [...t.matchAll(patron)].map(m => m[0].replace(/\s+/g, " "));
    if (ms.length) { console.log("==", k, v.type, ms.length); for (const m of ms.slice(0, 8)) console.log("   ", m.slice(0, 380)); }
    rec(v.actions); if (v.else) rec(v.else.actions);
  }
})(defn.actions);
