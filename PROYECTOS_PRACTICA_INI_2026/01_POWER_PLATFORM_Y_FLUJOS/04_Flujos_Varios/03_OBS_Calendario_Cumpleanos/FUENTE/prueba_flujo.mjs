// Prueba completa en un flujo temporal (se borra): diciembre 2026, guarda «PRUEBA - …», verifica, devuelve el PNG y lo manda a la papelera.
import fs from "node:fs";
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const def = JSON.parse(fs.readFileSync("definicion_prueba.json", "utf8"));
const con = JSON.parse(fs.readFileSync("definicion.json", "utf8")).connectionReferences;
const nombres = Object.keys(def.actions);
const r = await ejecutarTemporal({ nombre: "OBS_prueba_calendario", connectionReferences: con, actions: def.actions,
  resultado: { estados: Object.fromEntries(nombres.map(n => [n, `@actions('${n}')?['status']`])),
    errores: Object.fromEntries(nombres.map(n => [n, `@actions('${n}')?['error']`])), resultado: "@outputs('Resultado_calendario')", pagos: "@outputs('Pagos_texto')", feriados: "@outputs('Feriados_texto')",
    adornos: "@outputs('Nombres_adornos')", png: "@body('Verificar_png')?['$content']", borrar: "@outputs('Borrar_prueba')?['statusCode']" } });
const s = r.salida || {};
console.log("estado", r.estado);
console.log(JSON.stringify(s.estados)); for (const [k, v] of Object.entries(s.errores || {})) if (v) console.log("ERROR", k, JSON.stringify(v).slice(0, 700));
console.log("resultado", JSON.stringify(s.resultado), "| pagos", s.pagos, "| feriados", s.feriados, "| adornos", JSON.stringify(s.adornos), "| borrar", s.borrar);
if (s.png) { fs.writeFileSync("flujo_2026-12.png", Buffer.from(s.png, "base64")); console.log("png guardado", fs.statSync("flujo_2026-12.png").size); }
