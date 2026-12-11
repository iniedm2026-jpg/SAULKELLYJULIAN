# TICKETS_SAA — tabla TICKETS del modelo TICKET_SAA a TICKETS.xlsx

## Qué es

El modelo semántico de Power BI «TICKET_SAA» falla seguido, y el dashboard del usuario lee el archivo `TICKETS.xlsx`.
El flujo **TICKETS_SAA_Actualizar_Excel** (IN_Prod) corre cada día a las 6:00 (hora de Panamá) y hace esto:

1. Consulta el modelo con `EVALUATE 'TICKETS'` (Power BI ExecuteDatasetQuery). Toma
   `results[0].tables[0].rows`, porque `firstTableRows` omite los nulos. Si falla, reintenta: `retryPolicy`, luego
   tras 15 min y luego tras 30 min.
2. Arma las filas y ejecuta el Office Script **ActualizarTICKETS** sobre `TICKETS.xlsx`, tabla `Table1` de 18
   columnas, en `/sites/Ingenieria/ini/Shared Documents/`. El script:
   - reemplaza las filas;
   - convierte las fechas ISO a número de serie de Excel;
   - no toca el archivo si no llegan filas o si cambian los encabezados.

   Si el Excel está abierto, reintenta tras 15 y tras 30 min.
3. Refresca el modelo del dashboard «INI - DASHBOARD AF26» (RefreshDataset).
4. `Todo_actualizado` termina en *Failed* si fallan el Excel o el inicio del refresco. Así el fallo se ve en el
   historial.

## Versión incluida

- `ENTREGABLE\TICKETS_SAA_Actualizar_Excel__2ecf4dbd-….json`: versión viva, modificada el 21/10/2026 15:43 UTC y
  descargada el 11/12/2026.
- `ENTREGABLE\OfficeScript_ActualizarTICKETS.ts`: fuente del Office Script, copiada de
  `D:\FLUJOS OPPS\OfficeScript_ActualizarTICKETS.ts`. El script vive en el OneDrive de la cuenta propietaria.

Pruebas del 21/10/2026:

- El run `08584090144584246647328301665CU13` escribió 4746 filas, idénticas al Excel previo.
- El run `08584090094317327160333891229CU28` probó el flujo completo con el refresco.

## Archivos de FUENTE

| Archivo | Para qué |
|---|---|
| `definicion.cjs` | Genera la definición del flujo. Uso: `node definicion.cjs <salida.json> <idDelScript>` |
| `descubrir.mjs`, `buscar_modelo.mjs`, `buscar_script.mjs`, `leer_excel.mjs` | Flujos temporales de solo lectura que encuentran el workspace, el dataset, el archivo y el script |
| `probar.mjs`, `resultado_script.mjs` | Disparan el flujo y muestran el resultado de cada acción |
| `swagger_*.mjs`, `conns.mjs` | Leen la definición de los conectores (Power BI, OneDrive) y las conexiones |

## Detalles técnicos que costó descubrir

- En el conector de Excel, el `drive` se calcula como `"b!"` + base64url de los GUID de sitio, web y lista, en el
  orden de bytes de .NET.
- El archivo se pasa como `%252fTICKETS.xlsx`, con la barra codificada dos veces.
- Todas las conexiones son de la cuenta de trabajo propietaria, la misma del MCP.

## Pendiente

El flujo temporal **TEMP_Leer_TICKETS** (IN_Prod, 21/10/2026) sigue existiendo. Hay que borrarlo con permiso del
usuario.
