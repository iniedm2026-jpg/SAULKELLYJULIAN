import { simular } from "./simular.mjs";
const base = { Legend: "Pendiente", "Unpaid Hours": "0.50" };
const filas = [{},
  // 1) Igual a Daisy: con turno y descanso, sin salida → fin de turno
  { ...base, Date: "11/26/2026", "Employee Name": "A - Con turno", "Clock In Time": "11/26/2026 7:39 AM", "Clock Out Time": "", "Shift Start Time": "11/26/2026 8:00 AM", "Shift End Time": "11/26/2026 4:30 PM", "Break Start Time": "11/26/2026 12:05 PM", "Break End Time": "11/26/2026 12:38 PM" },
  // 2) Sin turno ese día pero con turnos otros días (7:00–3:30) → entrada + 8.5 h
  { ...base, Date: "11/24/2026", "Employee Name": "B - Sin turno", "Clock In Time": "11/24/2026 7:00 AM", "Clock Out Time": "4:00 PM", "Shift Start Time": "11/24/2026 7:00 AM", "Shift End Time": "11/24/2026 3:30 PM" },
  { ...base, Date: "11/25/2026", "Employee Name": "B - Sin turno", "Clock In Time": "11/25/2026 6:50 AM", "Clock Out Time": "", "Shift Start Time": "", "Shift End Time": "" },
  // 3) Entró después del fin de turno y no marcó salida → entrada + su duración habitual (9 h)
  { ...base, Date: "11/23/2026", "Employee Name": "C - Tarde", "Clock In Time": "11/23/2026 6:00 AM", "Clock Out Time": "11/23/2026 3:00 PM", "Shift Start Time": "11/23/2026 6:00 AM", "Shift End Time": "11/23/2026 3:00 PM" },
  { ...base, Date: "11/24/2026", "Employee Name": "C - Tarde", "Clock In Time": "11/24/2026 4:00 PM", "Clock Out Time": "", "Shift Start Time": "11/24/2026 6:00 AM", "Shift End Time": "11/24/2026 3:00 PM" },
  // 4) Normal (no se toca) y 5) dos descansos (la 2.ª fila de descanso se sigue eliminando como antes)
  { ...base, Date: "11/23/2026", "Employee Name": "D - Normal", "Clock In Time": "11/23/2026 7:00 AM", "Clock Out Time": "11/23/2026 3:30 PM", "Shift Start Time": "11/23/2026 7:00 AM", "Shift End Time": "11/23/2026 3:30 PM", Notes: "texto previo" },
  { ...base, Date: "11/23/2026", "Employee Name": "E - Dos descansos", "Clock In Time": "11/23/2026 7:00 AM", "Clock Out Time": "11/23/2026 3:30 PM", "Shift Start Time": "11/23/2026 7:00 AM", "Shift End Time": "11/23/2026 3:30 PM", "Break Start Time": "11/23/2026 12:00 PM<br>11/23/2026 2:00 PM", "Break End Time": "11/23/2026 12:30 PM<br>11/23/2026 2:10 PM" },
  // 6) Sin salida y con nota previa de Teams → se agrega la constancia a la nota
  { ...base, Date: "11/27/2026", "Employee Name": "F - Con nota", "Clock In Time": "11/27/2026 7:10 AM", "Clock Out Time": "", "Shift Start Time": "11/27/2026 7:00 AM", "Shift End Time": "11/27/2026 3:30 PM", Notes: "Cita médica" },
];
filas[2]["Clock Out Time"] = "11/24/2026 4:00 PM";
const s2t = s => typeof s === "number" ? new Date(Date.UTC(1899, 11, 30) + Math.round(s * 864e5)).toISOString().slice(5, 16).replace("T", " ") : JSON.stringify(s);
for (const v of ["dayoff.original.ts", "dayoff.nuevo.ts"]) {
  const { rD, T } = simular(filas, v); const c = n => T.cols.indexOf(n);
  console.log(`\n== ${v}: ${rD.message}`);
  T.rows.forEach((r, i) => console.log(`  ${String(r[c("Employee Name")]).padEnd(18)} entrada ${s2t(r[c("Clock In Time")])} salida ${s2t(r[c("Clock Out Time")])} descanso ${s2t(r[c("Break Start Time")])} fmt-salida=${T.fmt[`${i},${c("Clock Out Time")}`] ?? "-"} | ${r[c("Notes")]}`));
}
