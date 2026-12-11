import fs from "node:fs";
import { simular } from "./simular.mjs";
const run = process.argv[2];
const R = JSON.parse(fs.readFileSync(`D:/ClaudeTemp/marcaciones/inipy-2026-12-01/sem_${run}/Add_a_row_into_a_table.repeticiones.json`, "utf8")).filter(r => r.inputsLink);
const filas = [{}, ...R.map(r => r.inputsLink.parameters.item)]; // la plantilla trae 1 fila vacía
const s2t = s => { if (typeof s !== "number") return s; const d = new Date(Date.UTC(1899, 11, 30) + Math.round(s * 864e5)); return d.toISOString().slice(5, 16).replace("T", " "); };
for (const v of ["dayoff.original.ts", "dayoff.nuevo.ts"]) {
  const { rF, rD, T } = simular(filas, v);
  const c = n => T.cols.indexOf(n);
  console.log(`\n== ${v}\n  Fórmulas: ${JSON.stringify(rF)}\n  DayOff:   ${JSON.stringify(rD)}`);
  const conEntrada = T.rows.filter(r => r[c("Clock In Time")] !== "");
  console.log(`  filas finales: ${T.rows.length} | con entrada: ${conEntrada.length} | personas: ${new Set(T.rows.map(r => r[c("Employee Name")])).size}`);
  for (const r of T.rows) if (String(r[c("Notes")]).includes("Salida no marcada") || r[c("Clock Out Time")] === "" && r[c("Clock In Time")] !== "")
    console.log("   ", r[c("Employee Name")], "| entrada", s2t(r[c("Clock In Time")]), "| salida", s2t(r[c("Clock Out Time")]), "| fin turno", s2t(r[c("Shift End Time")]), "|", r[c("Notes")]);
}
