// Solo lectura: archivos del manual y partes temporales en Documentos compartidos de cada sitio.
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
for (const [sitio, sr] of [["https://pancanal.sharepoint.com/sites/OPPS", "/sites/OPPS/Shared Documents"], ["https://pancanal.sharepoint.com/sites/ENTgestionEntregables", "/sites/ENTgestionEntregables/Shared Documents"]]) {
  const r = await ejecutarTemporal({ nombre: "verificar_manual", connectionReferences: CONEXIONES.sharepoint,
    actions: { Listar: spGet(sitio, `_api/web/GetFolderByServerRelativeUrl('${sr}')/Files?$select=Name,Length,TimeLastModified`) },
    resultado: "@body('Listar')" });
  const v = (r.salida?.value || []).filter(f => /manual/i.test(f.Name));
  console.log(sitio.split("/").pop(), r.estado, JSON.stringify(v.map(f => [f.Name, f.Length, f.TimeLastModified])));
}
