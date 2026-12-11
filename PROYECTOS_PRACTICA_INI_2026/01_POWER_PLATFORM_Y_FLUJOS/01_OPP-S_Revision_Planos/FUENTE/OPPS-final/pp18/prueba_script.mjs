// Ejecuta el Office Script DxfASvg en Excel Online desde un flujo temporal y compara con la ejecución local.
import fs from "node:fs";
import { ejecutarTemporal } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const { main } = await import("./_DxfASvg_node.ts");
const archivos = process.argv.slice(2);
const ref = { shared_excelonlinebusiness: { connectionName: "df0114f64b134220b68d852d0c62100b", source: "Embedded", id: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", tier: "NotSpecified" } };
const acciones = {}; let prev = null;
archivos.forEach((f, i) => {
  acciones[`S${i}`] = { type: "OpenApiConnection", runAfter: prev ? { [prev]: ["Succeeded", "Failed"] } : {}, inputs: { parameters: {
    source: "sites/pancanal.sharepoint.com,958fd4c5-f244-4af4-8724-92c90c061583,d6f2ad4d-5bb3-4c05-a3bf-b7c9e2e819e1",
    drive: "b!xdSPlUTy9EqHJJLJDAYVg02t8tazWwVMo7-3yeLoGeEMx9oW7kagRZ3xSV1gxQUW", file: "016BTY2DEGWSKR7LEIHZBZVWJ3RR2UEYML",
    scriptId: "ms-officescript%3A%2F%2Fonedrive_business_itemlink%2F01ZI33NMG76QGY2CK4U5GIRCOQHPHYDAGJ",
    "ScriptParameters/dxfBase64": fs.readFileSync(f).toString("base64") },
    host: { apiId: "/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness", connectionName: "shared_excelonlinebusiness", operationId: "RunScriptProd" },
    authentication: "@parameters('$authentication')" } };
  prev = `S${i}`;
});
const t0 = Date.now();
const r = await ejecutarTemporal({ nombre: "OPPS_prueba_dxf", connectionReferences: ref, actions: acciones,
  resultado: Object.fromEntries(archivos.map((f, i) => [`r${i}`, `@if(equals(actions('S${i}')?['status'], 'Succeeded'), body('S${i}')?['result'], string(outputs('S${i}')))`])) });
console.log(r.estado, Math.round((Date.now() - t0) / 1000), "s");
archivos.forEach((f, i) => {
  const remoto = r.salida?.[`r${i}`] || "";
  const local = main(null, fs.readFileSync(f).toString("base64"));
  console.log(f, "| igual a local:", remoto === local, "|", remoto.slice(0, 160));
});
