import { ejecutarTemporal, CONEXIONES, spGet } from "file:///D:/ClaudeTemp/FLUJOS-OPPS/herramientas/flujo_temporal.mjs";
const SITIO = "https://pancanal.sharepoint.com/sites/InventariodeEquipo";
const r = await ejecutarTemporal({ nombre: "MARC_ver_carpeta_prueba", connectionReferences: CONEXIONES.sharepoint,
  actions: { Lista: spGet(SITIO, "_api/web/lists?$select=Title,RootFolder/ServerRelativeUrl&$expand=RootFolder&$filter=BaseTemplate eq 101") ,
             Buscar: spGet(SITIO, "_api/web/GetFolderByServerRelativeUrl('Prueba Marcaciones/_PRUEBA_salida_no_marcada')/Files?$select=Name,ServerRelativeUrl,TimeCreated", { Lista: ["Succeeded", "Failed"] }),
             Buscar2: spGet(SITIO, "_api/web/GetFolderByServerRelativeUrl('Shared Documents/Prueba Marcaciones/_PRUEBA_salida_no_marcada')/Files?$select=Name,ServerRelativeUrl,TimeCreated", { Buscar: ["Succeeded", "Failed"] }) },
  resultado: { lista: "@body('Lista')", buscar: "@body('Buscar')", buscar2: "@body('Buscar2')" } });
console.log(JSON.stringify(r.salida, null, 1).slice(0, 3000));
