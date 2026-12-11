param([string]$Docx, [string]$Pdf, [string]$Estilo = "IEEE")
# Abre el documento en Word, fija el estilo bibliográfico, actualiza todos los campos (citas, bibliografía,
# leyendas, índices) y exporta a PDF. Informa páginas totales y páginas del cuerpo (marcadores InicioCuerpo/FinCuerpo).
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false, $false)
    try { $doc.Bibliography.BibliographyStyle = $Estilo } catch { "No se pudo fijar el estilo: $_" }
    for ($i = 0; $i -lt 3; $i++) {
        $doc.Fields.Update() | Out-Null
        foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
        foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
        $doc.Repaginate()
    }
    # Ancho de la columna de números de la bibliografía (evita que [10] se parta en dos líneas)
    foreach ($f in $doc.Fields) {
        if ($f.Type -eq 97) {
            try { foreach ($tb in $f.Result.Tables) { $tb.Columns.Item(1).Width = 40; $tb.Columns.Item(2).Width = 392 } } catch { "Bibliografía: $_" }
            # El estilo IEEE de Word deja «Available:» en inglés aun con idioma español; se traduce el resultado.
            try {
                $r = $f.Result
                $r.Find.ClearFormatting(); $r.Find.Replacement.ClearFormatting()
                $null = $r.Find.Execute("Available:", $true, $false, $false, $false, $false, $true, 0, $false, "Disponible:", 2)
            } catch { "Traducción: $_" }
        }
    }
    $doc.Repaginate()
    $total = $doc.ComputeStatistics(2)
    $msg = "Páginas totales: $total"
    if ($doc.Bookmarks.Exists("InicioCuerpo") -and $doc.Bookmarks.Exists("FinCuerpo")) {
        $p1 = $doc.Bookmarks.Item("InicioCuerpo").Range.Information(3)
        $p2 = $doc.Bookmarks.Item("FinCuerpo").Range.Information(3)
        $msg += " | Cuerpo: páginas físicas $p1 a $p2 = $($p2 - $p1 + 1)"
    }
    $msg
    "Palabras: $($doc.ComputeStatistics(0))"
    $doc.Save()
    if ($Pdf) { $doc.ExportAsFixedFormat($Pdf, 17, $false, 0, 0, 0, 0, 0, $true, $true, 1) }
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
