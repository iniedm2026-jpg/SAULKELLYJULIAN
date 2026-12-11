// Solo lectura: descarga entradas/salidas (y repeticiones dentro de bucles) de las corridas semanales de INI-PY.
import { getAccessToken } from "file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs";
import fs from "node:fs";
const ENV = "9abd7fc3-6832-e290-b7fb-b9274ab38415", FLOW = "500ed6e2-6048-4208-b2b1-bf495fb3dac6";
const B = `https://api.flow.microsoft.com/providers/Microsoft.ProcessSimple/environments/${ENV}/flows/${FLOW}/runs`;
const RUNS = process.argv.slice(2);
const SIMPLES = ["HTTP_TimeCards", "Parse_JSON_TimeCards", "HTTP_Shifts", "Parse_JSON_Shifts", "Condition_EvaluaLength", "Condition_EvaluLengthShifts",
  "List_rows_present_in_a_table", "List_rows_present_in_a_table_1", "Create_file", "Inicializar_variable_de_Fechas", "Set_variable_FechaInicio"];
const BUCLE = ["HTTP_Shifts_1", "Parse_JSON_Shifts_1", "Get_user_profile_(V2)", "Get_user_profile_(V2)_1", "Add_a_row_into_a_table", "Add_a_row_into_a_table_1", "Filter_array", "Filter_array_1"];
const tok = await getAccessToken(); const H = { headers: { Authorization: `Bearer ${tok}` } };
const bajar = async (p, base) => { for (const k of ["inputsLink", "outputsLink"]) if (p?.[k]?.uri) fs.writeFileSync(`${base}.${k}.json`, await (await fetch(p[k].uri)).text()); };
for (const run of RUNS) {
  const dir = `D:/ClaudeTemp/marcaciones/inipy-2026-12-01/sem_${run}`; fs.mkdirSync(dir, { recursive: true });
  const resumen = {};
  for (const ac of [...SIMPLES, ...BUCLE]) {
    const a = await (await fetch(`${B}/${run}/actions/${encodeURIComponent(ac)}?api-version=2016-11-01`, H)).json();
    const p = a.properties; if (!p) { resumen[ac] = "no existe"; continue; }
    resumen[ac] = p.status;
    if (SIMPLES.includes(ac)) { await bajar(p, `${dir}/${ac}`); continue; }
    if (p.status === "Skipped") continue;
    let url = `${B}/${run}/actions/${encodeURIComponent(ac)}/repetitions?api-version=2016-11-01`, reps = [];
    while (url) { const j = await (await fetch(url, H)).json(); reps.push(...(j.value || [])); url = j.nextLink; }
    resumen[ac] += ` (${reps.length} repeticiones)`;
    const out = [];
    for (const r of reps) {
      const q = r.properties, o = { indice: r.name, status: q.status };
      for (const k of ["inputsLink", "outputsLink"]) if (q[k]?.uri) o[k] = JSON.parse(await (await fetch(q[k].uri)).text());
      out.push(o);
    }
    fs.writeFileSync(`${dir}/${ac}.repeticiones.json`, JSON.stringify(out));
  }
  fs.writeFileSync(`${dir}/_resumen.json`, JSON.stringify(resumen, null, 1));
  console.log(run, JSON.stringify(resumen));
}
