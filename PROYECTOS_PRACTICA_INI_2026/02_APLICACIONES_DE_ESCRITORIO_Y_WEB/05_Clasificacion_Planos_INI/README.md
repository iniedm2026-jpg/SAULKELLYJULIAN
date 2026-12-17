# Clasificación de planos electrónicos de la División de Ingeniería (INI)

## Qué es

Proceso que identifica, dentro de la bóveda de planos electrónicos de la ACP (biblioteca **SMPE-Raster** del sitio de Ingeniería en SharePoint), los planos que pertenecen a la **División de Ingeniería (INI)**. Parte de una exportación de la biblioteca a Excel (`query (5)Saul_`, 256 010 filas) y genera:

- **`PLANOS_DIVISION_DE_INGENIERIA_INI.xlsx`**: hoja «Planos INI» con los 249 planos confirmados, sus metadatos originales y enlaces clicables, y un tablero «Resumen INI» con indicadores y gráficos calculados por fórmulas.
- **`CONTROL_REVISION_INI.xlsx`**: pendientes (54), descartados con indicio (22 982), discrepancias, errores de acceso, avance por carpeta y criterios aplicados.
- **`progreso.json`**: contadores y estado, para retomar el proceso.

Todo se procesa localmente con un script de Python. No modifica el Excel original ni SharePoint, y no envía planos a servicios externos.

![Vista previa](DOCUMENTACION/vista_previa_resumen_INI.png)

*Vista previa: hoja «Resumen INI» del libro de clasificación, con los indicadores y gráficos de los planos de la división.*

## Autores y fechas

- Practicante: probablemente **Saúl Barría**: el archivo de entrada se llama `query (5)Saul_`. No se pudo confirmar.
- 30/11 y 01/12/2026: exportación de la biblioteca (`.iqy`) a Excel y columna «Código de edificio para planos» (sesión de Claude Code `C--Users-FABLAB-Music-planos`).
- 02/12/2026: clasificación (sesión `D--query`).

## Versión incluida

- Resultado del **02/12/2026, 10:28**. Script `clasificar_planos_ini.py` del 02/12/2026, 10:24.
- Ruta original: `D:\query\` (`resultados\` y el Excel de entrada).
- Huella SHA-256 del Excel analizado: `8BB0D743…F10188B` (en `progreso.json`).

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\PLANOS_DIVISION_DE_INGENIERIA_INI.xlsx` | Inventario INI: 249 planos, tablero y datos de control. |
| `ENTREGABLE\CONTROL_REVISION_INI.xlsx` | Control de la revisión: Resumen, Pendientes, Descartados, Discrepancias, Errores_Acceso, Progreso_Carpetas y Criterios. |
| `ENTREGABLE\progreso.json` | Estado persistente y contadores. |
| `FUENTE\clasificar_planos_ini.py` | Script que genera todo lo anterior y aplica la verificación visual que se anote en «Pendientes». |
| `DATOS\query (5)Saul_ 1.xlsx` | Excel de entrada: exportación de SMPE-Raster con 14 columnas y 65 530 hipervínculos. |
| `DATOS\query (5).iqy` | Consulta web de Excel que exporta la vista de la biblioteca. Solo contiene la URL de la lista; no tiene credenciales. |

## Cómo abrir o usar

- Abrir los `.xlsx` en Excel (de escritorio o web). Los enlaces de la columna `Name` abren cada plano en SharePoint, con la sesión institucional.
- Para regenerar o continuar:
  1. Anotar en `CONTROL_REVISION_INI.xlsx`, hoja «Pendientes», las columnas `Resultado_Visual`, `Numero_Leido_Cajetin` y `Evidencia_Visual`.
  2. Ejecutar:
     ```powershell
     py -I FUENTE\clasificar_planos_ini.py "DATOS\query (5)Saul_ 1.xlsx" <carpeta_de_salida>
     ```
  3. Si en la carpeta de salida ya existe el control, el script aplica lo anotado, guarda un respaldo y no vuelve a pedir lo ya revisado.

## Manual

No tiene manual. Los criterios están en la hoja «Criterios» del control.

## Tecnologías y librerías

- Python 3.12: pandas, lxml y openpyxl. Los gráficos y la validación de datos son de openpyxl.
- Excel con fórmulas para el tablero.
- Origen de los datos: consulta `.iqy` sobre `owssvr.dll` de SharePoint.

## Archivos no incluidos

| Ruta original | Motivo |
|---|---|
| `D:\query\resultados\_trabajo\excel_8BB0D74389D20AF0.pkl` (52 MB) | Caché del Excel ya leído. Se regenera solo. |
| `C:\Users\FABLAB\Downloads\query (5)Saul_.xlsx` | Otra copia del Excel, con la columna «Código de edificio para planos» = 2077 agregada el 01/12. Es un paso intermedio. |

No se encontraron secretos. La consulta `.iqy` no lleva credenciales: usa la sesión del usuario.

## Archivos solo en la copia local (>100 MB)

Ninguno.

## Estado y pendientes

- **Hecho:** clasificación por metadatos del 100 % de los documentos (255 852 ítems en 158 carpetas). Resultado: 249 INI confirmados (244 de la serie `2077-` del Edificio 721/721-A de Corozal y 5 `SK-19-263` «Relocalización División de Ingeniería»).
- **No hecho:**
  - la verificación visual de los cajetines en SharePoint (etapas 3 y 4), porque la sesión no tenía acceso al navegador ni a m365;
  - OCR, porque Tesseract no está instalado.
  - Las 6 imágenes de referencia de la bóveda no estaban en la carpeta.
- **Decisiones pendientes del usuario:**
  1. Si las oficinas de la antigua «Engineering Division» (28 planos: Edificio 101 de Balboa Heights, series `4282-` y `SK-1-`) cuentan como INI.
  2. Si IPIG, IPIE e IAIG son unidades de INI.
  3. Si se mantienen en el inventario los 21 planos `2077-` anteriores a 2001, entre ellos 8 de 1939 del Ejército de EE. UU.
- **Observaciones:**
  - hay 11 pares posiblemente duplicados entre las carpetas 2002 y 2003, y se conservaron ambos;
  - 4 discrepancias de metadatos;
  - 47 documentos marcados como reemplazados.
