// Solo lectura: bibliotecas de documentos del sitio de cumpleaños.
import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const S = "https://pancanal.sharepoint.com/sites/CumpleaosdivisionINI";
const r = await ejecutarTemporal({ nombre: "OBS_bibliotecas", connectionReferences: CONEXIONES.sharepoint,
  actions: { L: spGet(S, "_api/web/lists?$filter=BaseTemplate eq 101 and Hidden eq false&$select=Title,Id,ItemCount,RootFolder/ServerRelativeUrl&$expand=RootFolder") },
  resultado: "@body('L')" });
console.log(r.estado, JSON.stringify((r.salida?.value || []).map(l => [l.Title, l.Id, l.ItemCount, l.RootFolder?.ServerRelativeUrl])));
