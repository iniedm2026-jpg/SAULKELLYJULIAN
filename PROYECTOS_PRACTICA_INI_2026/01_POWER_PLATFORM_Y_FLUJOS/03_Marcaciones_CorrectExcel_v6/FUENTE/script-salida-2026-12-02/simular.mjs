// Simulación local: tabla AutoTable con las filas que el flujo agregó (Add_a_row) → Fórmulas → DayOff (original o nuevo).
import fs from "node:fs";
import ts from "file:///D:/ClaudeTemp/tsc/node_modules/typescript/lib/typescript.js";
const COLS = ["Legend","Date","Schedule Group","Employee Name","Shift Label","Clock In Time","Clock Out Time","Shift Start Time","Shift End Time","Unpaid Hours","Paid Hours","Hours Scheduled","Hours Worked","Hours Worked Minus Break Hours","Hours Worked Past Scheduled Shift","Break Start Time","Break End Time","Break Notes","Breaks Hours Taken","Break Hours Taken Past Scheduled Break","Clocked In On Location","Clocked Out On Location","Break Started On Location","Break Ended On Location","Notes","DayOff","Id","HrsExtrDuplicadoMarcaciones","Change"];
const L = i => String.fromCharCode(65 + i);
// Excel convierte "M/D/YYYY h:mm AM" a serial y "0.50" a número.
function excelValor(v) {
  if (typeof v !== "string") return v ?? "";
  const t = v.trim(); if (t === "") return "";
  let m = t.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})(?:\s+(\d{1,2}):(\d{2})\s*([AP]M))?$/i);
  if (m) { let h = +(m[4] || 0); const ap = (m[6] || "").toUpperCase(); if (ap === "PM" && h < 12) h += 12; if (ap === "AM" && h === 12) h = 0;
    return (Date.UTC(+m[3], +m[1] - 1, +m[2], h, +(m[5] || 0)) - Date.UTC(1899, 11, 30)) / 864e5; }
  if (/^-?\d+(\.\d+)?$/.test(t)) return Number(t);
  return t;
}
function crearLibro(filas) {
  const T = { cols: [...COLS], rows: [] , fmt: {} };
  const evalCelda = (r, c) => { const v = T.rows[r][c]; if (typeof v === "string" && v.startsWith("=")) return evalFormula(v); return v; };
  const ref = s => { const m = s.match(/^([A-Z])(\d+)$/); const v = evalCelda(+m[2] - 2, m[1].charCodeAt(0) - 65); return typeof v === "number" ? v : (v === "" ? 0 : Number(v) || 0); };
  const evalFormula = f => { const js = f.slice(1).replace(/\b([A-Z]\d+)\b/g, "ref('$1')"); return Function("ref", "ROUND", "IF", `return ${js}`)(ref, (x, n) => Math.round(x * 10 ** n) / 10 ** n, (c, a, b) => (c ? a : b)); };
  const rango = (r0, c0, nr, nc) => ({
    getRowCount: () => nr, getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => evalCelda(r0 + i, c0 + j))),
    setValues: vals => vals.forEach((row, i) => row.forEach((v, j) => { T.rows[r0 + i][c0 + j] = v; })),
    getValue: () => evalCelda(r0, c0), setValue: v => { T.rows[r0][c0] = v; }, setFormula: f => { T.rows[r0][c0] = f; },
    getCell: (i, j) => rango(r0 + i, c0 + j, 1, 1), getRowIndex: () => r0 + 1,
    getNumberFormat: () => T.fmt[`${r0},${c0}`] ?? "General", setNumberFormat: f => { T.fmt[`${r0},${c0}`] = f; },
    setNumberFormatLocal: () => {}, clear: () => { T.rows[r0][c0] = ""; }, getFormat: () => ({ getFont: () => ({ setBold: () => {} }) }),
  });
  const cuerpo = () => (T.rows.length ? rango(0, 0, T.rows.length, T.cols.length) : undefined);
  const col = name => { const c = T.cols.indexOf(name); return c < 0 ? undefined : { getName: () => name, getRangeBetweenHeaderAndTotal: () => rango(0, c, T.rows.length, 1) }; };
  const tabla = { getName: () => "AutoTable", getColumnByName: col, addColumn: (i, v, name) => { T.cols.push(name); T.rows.forEach(r => r.push("")); return col(name); },
    getRangeBetweenHeaderAndTotal: cuerpo, deleteRowsAt: (i, n = 1) => T.rows.splice(i, n), addRow: (i, row) => T.rows.push([...row]),
    getHeaderRowRange: () => ({ getValues: () => [T.cols] }) };
  for (const f of filas) { const row = T.cols.map(c => excelValor(f[c])); T.rows.push(row); const r = T.rows.length - 1;
    for (const c of ["Date","Clock In Time","Clock Out Time","Shift Start Time","Shift End Time","Break Start Time","Break End Time"]) T.fmt[`${r},${T.cols.indexOf(c)}`] = "m/d/yyyy h:mm AM/PM"; }
  return { T, libro: { getTables: () => [tabla], getTable: n => (n === "AutoTable" ? tabla : undefined) } };
}
const cargar = archivo => { const js = ts.transpileModule(fs.readFileSync(archivo, "utf8"), { compilerOptions: { target: ts.ScriptTarget.ES2019 } }).outputText;
  return Function("ExcelScript", `${js}; return main;`)({ ClearApplyTo: { contents: "contents" } }); };
export function simular(filas, dayoff) {
  const { T, libro } = crearLibro(filas);
  const rF = cargar("formulas.original.ts")(libro);
  const rD = cargar(dayoff)(libro);
  const c = n => T.cols.indexOf(n);
  const ver = T.rows.map((_, i) => Object.fromEntries(["Employee Name","Date","Clock In Time","Clock Out Time","Shift End Time","Hours Worked","Break Start Time","Notes"].map(k => {
    const v = T.rows[i][c(k)]; return [k, typeof v === "string" && v.startsWith("=") ? crearValor(T, i, c(k)) : v]; })));
  return { rF, rD, filas: ver, T };
}
function crearValor(T, i, j) { return "(fórmula)"; }
