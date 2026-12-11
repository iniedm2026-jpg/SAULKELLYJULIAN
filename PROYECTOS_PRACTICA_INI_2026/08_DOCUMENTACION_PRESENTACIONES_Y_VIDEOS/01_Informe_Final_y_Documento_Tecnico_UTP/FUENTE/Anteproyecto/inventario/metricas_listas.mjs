// Métricas de volumen (solo conteos) de las listas de Marcaciones y OPP-S mediante un flujo temporal de solo lectura.
import fs from "node:fs";
import { ejecutarTemporal, spGet, CONEXIONES } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const INV = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const OPPS = "https://pancanal.sharepoint.com/sites/OPPS";
const meta = "?$select=Title,ItemCount,Created,LastItemModifiedDate";
const actions = {
  L_PruebaMarc: spGet(INV, `_api/web/lists/getbytitle('Prueba Marcaciones')${meta}`),
  I_PruebaMarc: spGet(INV, "_api/web/lists/getbytitle('Prueba Marcaciones')/items?$select=Created,FSObjType,tipoArchivo,File_x0020_Type&$top=5000"),
  L_SupMarc: spGet(INV, `_api/web/lists/getbytitle('SupervisoresMarcaciones')${meta}`),
  I_SupMarc: spGet(INV, "_api/web/lists/getbytitle('SupervisoresMarcaciones')/items?$select=Seccion,Recurrencia/Value&$top=500"),
  L_SupMarc2: spGet(INV, `_api/web/lists/getbytitle('Supervisores-marcaciones')${meta}`),
  L_ShiftsCol: spGet(INV, `_api/web/lists/getbytitle('Shifts Colaboradores')${meta}`),
  L_Proy: spGet(OPPS, `_api/web/lists/getbytitle('OPPSproyectos')${meta}`),
  I_Proy: spGet(OPPS, "_api/web/lists/getbytitle('OPPSproyectos')/items?$select=Estado,ConceptualFinal,Created&$top=5000"),
  L_Coment: spGet(OPPS, `_api/web/lists/getbytitle('OPPScomentarios')${meta}`),
  I_Coment: spGet(OPPS, "_api/web/lists/getbytitle('OPPScomentarios')/items?$select=AprobadoRechazado,UnidadComentario&$top=5000"),
  L_Enc: spGet(OPPS, `_api/web/lists/getbytitle('OPPSencargados')${meta}`),
  I_Enc: spGet(OPPS, "_api/web/lists/getbytitle('OPPSencargados')/items?$select=Seccion&$top=500"),
  L_Traza: spGet(OPPS, `_api/web/lists/getbytitle('OPP-S trazabilidad')${meta}`),
  L_Repo: spGet(OPPS, `_api/web/lists/getbytitle('OPPSrepositorio')${meta}`),
  L_AdjF: spGet(OPPS, `_api/web/lists/getbytitle('OPPSadjuntosFinales')${meta}`),
};
const resultado = Object.fromEntries(Object.keys(actions).map(k => [k, `@coalesce(body('${k}'), outputs('${k}'))`]));
const r = await ejecutarTemporal({ nombre: "Metricas_documentacion", connectionReferences: CONEXIONES.sharepoint, actions, resultado });
fs.writeFileSync(process.argv[2], JSON.stringify(r, null, 1));
console.log("Estado:", r.estado);
for (const [k, v] of Object.entries(r.salida)) {
  if (k.startsWith("L_")) console.log(k, "→", v?.Title, "| elementos:", v?.ItemCount, "| creada:", v?.Created?.slice(0, 10), "| última modificación:", v?.LastItemModifiedDate?.slice(0, 10), v?.ItemCount === undefined ? JSON.stringify(v).slice(0, 200) : "");
  else {
    const it = v?.value;
    if (!it) { console.log(k, "→ error", JSON.stringify(v).slice(0, 250)); continue; }
    const cuenta = campo => it.reduce((m, x) => { const val = typeof campo === "function" ? campo(x) : x[campo]; const s = (val && typeof val === "object") ? val.Value : val; m[s ?? "(vacío)"] = (m[s ?? "(vacío)"] || 0) + 1; return m; }, {});
    if (k === "I_PruebaMarc") console.log(k, "→", it.length, "| tipo:", JSON.stringify(cuenta("tipoArchivo")), "| carpetas:", it.filter(x => x.FSObjType === 1).length, "| por mes:", JSON.stringify(cuenta(x => x.FSObjType === 0 ? x.Created?.slice(0, 7) : "carpeta")));
    if (k === "I_SupMarc") console.log(k, "→", it.length, "| recurrencia:", JSON.stringify(cuenta(x => x.Recurrencia?.Value ?? x.Recurrencia)), "| secciones:", Object.keys(cuenta("Seccion")).length);
    if (k === "I_Proy") console.log(k, "→", it.length, "| estado:", JSON.stringify(cuenta("Estado")), "| tipo:", JSON.stringify(cuenta("ConceptualFinal")), "| por mes:", JSON.stringify(cuenta(x => x.Created?.slice(0, 7))));
    if (k === "I_Coment") console.log(k, "→", it.length, "| decisión:", JSON.stringify(cuenta("AprobadoRechazado")), "| unidad:", JSON.stringify(cuenta("UnidadComentario")));
    if (k === "I_Enc") console.log(k, "→", it.length, "| sección:", JSON.stringify(cuenta("Seccion")));
  }
}
