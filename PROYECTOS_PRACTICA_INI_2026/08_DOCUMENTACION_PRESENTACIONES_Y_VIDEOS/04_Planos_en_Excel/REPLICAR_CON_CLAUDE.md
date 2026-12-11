# Replicar o continuar con Claude: planos en Excel (lista SMPE)

## Contexto mínimo
El usuario necesitaba ver en Excel la lista de planos SMPE de SharePoint (sitio Ingeniería / INI / SMPE) y agregarle
una columna «Código de edificio para planos» con 2077 en cada registro. El libro tiene 256,010 filas en una tabla
conectada a SharePoint mediante una `queryTable`.

## Requisitos del equipo
- Windows 10 con **Excel de escritorio** (COM). El usuario no tenía Excel de escritorio para verlo; usa Excel para la Web.
- PowerShell 5.1.
- Opcional, para validar el XML: Node.js con `jszip`. En la sesión original estaba en `node_modules` dentro del scratchpad.
- **Sesiones:**
  - Excel no tiene una cuenta corporativa iniciada, así que no puede actualizar la consulta `.iqy`.
  - La copia de Edge con depuración (puerto 9222) **no sirve para SharePoint**: pide contraseña por ADFS.
  - Nunca elegir cuentas ni escribir contraseñas.
- C: casi lleno: trabajar sobre copias en el scratchpad o en `D:\ClaudeTemp`.

## Pasos exactos
1. Guarde una copia del original antes de tocarlo, por ejemplo `query (5)Saul_ - ORIGINAL.xlsx`.
2. Guarde este script como `excel_add.ps1` en **UTF-8 con BOM**. Si no, PowerShell 5.1 lee mal la «ó»; por eso el nombre
   se arma con `[char]0x00F3`:

```powershell
param([string]$In, [string]$Out, [string]$Log)
$ErrorActionPreference = 'Stop'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$xl.ScreenUpdating = $false
$o = @()
try {
    $wb = $xl.Workbooks.Open($In, 0, $false)
    $xl.Calculation = -4135   # manual
    $ws = $wb.Worksheets.Item(1)
    $lo = $ws.ListObjects.Item(1)
    $col = $lo.ListColumns.Add()
    $col.Name = 'C' + [char]0x00F3 + 'digo de edificio para planos'
    $body = $col.DataBodyRange
    $body.NumberFormat = '@'
    $body.Value2 = '2077'
    $ws.Columns.Item(15).ColumnWidth = 30.7
    $o += "Tabla " + $lo.Range.Address($false, $false) + " | columnas " + $lo.ListColumns.Count + " | 2077 en O: " + $xl.WorksheetFunction.CountIf($body, "2077")
    $wb.SaveAs($Out, 51)
    $o += "GUARDADO"
    $wb.Close($false)
} catch {
    $o += "ERROR: " + $_.Exception.Message
} finally {
    $o | Out-File -FilePath $Log -Encoding utf8
    $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
```

3. Ejecútelo en un proceso aparte, oculto y con tiempo límite. Si Excel abre un diálogo invisible (reparar o iniciar
   sesión), así no se cuelga la sesión:

```powershell
$sp = "D:\ClaudeTemp\PlanosExcel"
$p = Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$sp\excel_add.ps1`" -In `"$sp\query (5)Saul_ - ORIGINAL.xlsx`" -Out `"$sp\query (5)Saul_ - EXCEL.xlsx`" -Log `"$sp\excel_add.log`"" -WindowStyle Hidden -PassThru
if (-not $p.WaitForExit(400000)) { "TIEMPO AGOTADO"; $p.Kill() } else { Get-Content "$sp\excel_add.log" -Encoding utf8 }
```

4. Valide el resultado abriéndolo en Excel invisible, en solo lectura, con otro script. Debe dar:
   - `ListColumns.Count = 15`;
   - `Range("O1").Text` = el encabezado;
   - `CountIf(O2:O256011,"2077") = 256010`;
   - `CountBlank = 0`.

   Después compare las columnas A–N del XML original y del nuevo: número de celdas por columna, una huella del
   contenido y la cantidad de `<hyperlink>`.
5. Reemplace el archivo del usuario solo cuando la validación esté bien, y avísele dónde quedó el respaldo.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta. Es la lista de planos SMPE exportada a Excel (256,010 filas,
tabla conectada a SharePoint) a la que se le agregó la columna O «Código de edificio para planos» = 2077.
Trabaja sobre una copia en D:\ClaudeTemp\PlanosExcel y guarda un respaldo del original antes de cambiar nada.
Lo que necesito ahora es: <p. ej., agregar otra columna, o poner el código según Building_No en vez de 2077 fijo>.
Usa Excel por COM en un proceso oculto con tiempo límite; no abras Excel visible ni inicies sesión por mí.
Valida que las columnas originales no cambien (celda por celda y los hipervínculos) y dime la ruta exacta al terminar.
```

## Decisiones de diseño y lecciones aprendidas
- **No editar el XML a mano.** Primero se intentó con JSZip, agregando las celdas a la hoja, la tabla, la `queryTable` y
  `sharedStrings`. Excel no abría el resultado. Se probaron variantes por partes y la vía segura fue **Excel por COM**
  (`ListColumns.Add`), que declara la columna en la tabla y en la consulta de forma coherente.
- **Codificación.** PowerShell 5.1 lee un `.ps1` sin BOM como ANSI, y el acento de «Código» quedaba mal. Hay que armar el
  texto con `[char]0x00F3` o guardar el script con BOM.
- **Excel invisible.** Puede quedarse esperando un diálogo oculto de inicio de sesión (`BasicEmbeddedBrowser`). Hay que
  ejecutarlo siempre en un proceso con `WaitForExit(timeout)` y cerrar solo los procesos EXCEL nuevos.
- **El `.iqy`** no tiene datos: es un enlace a `owssvr.dll`. Sin sesión de Office no sirve. La alternativa sin escritorio
  es que el usuario use «Exportar → Exportar a CSV» en la lista y luego convertir el CSV.
- **El 2077 va como texto**, con `NumberFormat '@'`, para que coincida con `Building_No`.

## Cómo verificar que quedó bien
- Excel abre el libro sin pedir reparación.
- La tabla `Table_query__5` va de A1 a O256011 y la columna O tiene 2077 en todas las filas de datos.
- Las columnas A–N son idénticas al original y los 65,530 hipervínculos se mantienen.
- La conexión `query (5)` sigue en Datos → Consultas y conexiones.
