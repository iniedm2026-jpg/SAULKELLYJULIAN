# Planos en Excel (lista SMPE con código de edificio)

## Qué es
Libro de Excel con la lista de planos de la biblioteca **SMPE** del sitio de SharePoint de Ingeniería (INI). Tiene
256,010 registros y es una tabla con consulta conectada a la lista de SharePoint. Por pedido del usuario se le agregó la
columna **O, «Código de edificio para planos»**, con el valor **2077** en todos los registros.

Columnas: Name, Doc_Number, Title, SubTitle, Doc_Date, Rev_No, Rev_Date, Sheet_No, Location, Building_No, Designer,
Ubicación, Item Type, Path y Código de edificio para planos.

![Vista previa](DOCUMENTACION/vista_previa_lista_SMPE.png)

*Vista previa: últimas filas de la lista SMPE con la columna nueva «Código de edificio para planos». Se ocultaron las columnas de diseñador y ruta.*

## Autores y fechas
- Exportación de la lista: el usuario la entregó ya exportada. Por el nombre del archivo, «query (5)Saul_.xlsx»,
  sería de Saúl Barria, pero no está confirmado.
- Columna nueva: Claude Code, sesión del **01/12/2026**, abierta en `C:\Users\FABLAB\Music\planos`.
- La lista parece ser el catálogo que usa la Bóveda de planos (proyecto 03), pero **no se pudo confirmar**.

## Versión incluida
`ENTREGABLE/query (5)Saul_.xlsx`, guardado el 01/12/2026 a las 08:56 (21,7 MB). Original:
`C:\Users\FABLAB\Downloads\query (5)Saul_.xlsx`. Es la versión con la columna agregada; no hubo cambios posteriores.

## Estructura de la carpeta
```text
ENTREGABLE/query (5)Saul_.xlsx   tabla Table_query__5 de 15 columnas (A–N originales + O nueva)
DATOS/query (5).iqy              consulta web de Excel que apunta a la vista de la lista SMPE en SharePoint (no trae datos)
```

## Cómo abrir o usar
- Ábralo con Excel de escritorio, o súbalo a OneDrive y ábralo en Excel para la Web.
- Las celdas de la columna O guardan 2077 **como texto**, igual que `Building_No`. Puede aparecer el triángulo verde de
  «número almacenado como texto»; es normal.
- La conexión con SharePoint se conservó. Al actualizar la consulta se necesita una sesión de la cuenta del Canal, y
  Excel podría reescribir la tabla.

## Manual
No aplica.

## Tecnologías y librerías
- Excel de escritorio por COM desde PowerShell: `ListObjects.Add` sobre la tabla, formato de texto y `SaveAs` en
  formato 51 (xlsx).
- Node.js con JSZip para revisar y comparar el XML interno del libro (validación).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\AppData\Local\Temp\claude\b93c5523…\2b5d6129…\scratchpad\` (`query (5)Saul_ - ORIGINAL.xlsx`, `- NUEVO.xlsx`, `excel_add*.ps1`, `validar*.ps1`, `xlsxtool\`) | Temporales de la sesión. El respaldo ORIGINAL ya no está en esa carpeta. Los scripts se borraron; el que se usó está reconstruido en `REPLICAR_CON_CLAUDE.md` a partir de la transcripción |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Terminado el 01/12/2026.
- Verificado con Excel invisible:
  - la tabla tiene 15 columnas;
  - O1 = «Código de edificio para planos»;
  - hay 256,010 celdas con 2077 y 0 vacías;
  - las columnas A–N son idénticas al original celda por celda, incluidos 65,530 hipervínculos.
- Primero se intentó sacar los datos del `.iqy` (30/11 y 01/12), pero no funcionó sin una sesión de Office o de
  SharePoint. Después el usuario entregó el libro ya exportado y se trabajó sobre ese archivo.
