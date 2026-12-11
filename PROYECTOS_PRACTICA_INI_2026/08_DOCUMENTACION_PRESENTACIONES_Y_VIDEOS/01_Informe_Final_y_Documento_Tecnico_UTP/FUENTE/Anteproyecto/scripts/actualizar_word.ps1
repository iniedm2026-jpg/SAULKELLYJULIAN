param([string]$Docx, [string]$Pdf)
# Actualiza solo los campos de índice del informe nuevo (índice general, de tablas y de figuras).
# No toca citas, bibliografía ni el índice del anteproyecto.
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false, $false)
    for ($i = 0; $i -lt 2; $i++) {
        $n = 0
        foreach ($f in $doc.Fields) {
            $codigo = $f.Code.Text
            if ($codigo.Contains('TOC') -and ($codigo.Contains('InformeAvance') -or $codigo.Contains('"Tabla"') -or $codigo.Contains('"Figura"'))) {
                $f.Update() | Out-Null
                $n++
            }
        }
        $doc.Repaginate()
    }
    "Campos de índice actualizados: $n | Páginas: $($doc.ComputeStatistics(2))"
    $doc.Save()
    if ($Pdf) { $doc.ExportAsFixedFormat($Pdf, 17) }
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
