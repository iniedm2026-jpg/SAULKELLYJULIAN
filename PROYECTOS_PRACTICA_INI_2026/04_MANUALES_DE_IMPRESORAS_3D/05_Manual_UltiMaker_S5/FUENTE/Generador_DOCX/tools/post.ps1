param([string]$In, [string]$Out, [string]$Pdf)
$ErrorActionPreference = 'Stop'
$M = [System.Reflection.Missing]::Value
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null
try {
  $doc = $word.Documents.Open($In, $false, $false)
  'opened'
  $doc.Content.LanguageID = 3082
  foreach ($sec in $doc.Sections) {
    foreach ($h in $sec.Headers) { $h.Range.LanguageID = 3082 }
    foreach ($f in $sec.Footers) { $f.Range.LanguageID = 3082 }
  }
  'lang ok'

  $t = $doc.Tables.Item(1)
  $titles = @('Institución', 'Departamento', 'Elaborado por', 'Fecha', 'Versión')
  for ($i = 1; $i -le 5; $i++) {
    $cr = $t.Cell($i, 2).Range
    $ph = $cr.Text.Substring(0, $cr.Text.Length - 2)
    $r = $doc.Range($cr.Start, $cr.End - 1)
    $r.Text = ''
    $st = $t.Cell($i, 2).Range.Start
    $r = $doc.Range($st, $st)
    if ($i -eq 4) {
      $cc = $doc.ContentControls.Add(6, $r)
      $cc.DateDisplayFormat = "d 'de' MMMM 'de' yyyy"
      $cc.DateDisplayLocale = 3082
    } else {
      $cc = $doc.ContentControls.Add(1, $r)
    }
    $cc.Title = $titles[$i - 1]
    $cc.Tag = 'portada_' + $i
    $null = [System.__ComObject].InvokeMember('SetPlaceholderText', [Reflection.BindingFlags]::InvokeMethod, $null, $cc, @($ph), $null, $null, @('Text'))
  }
  'cc ok'

  foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  'toc ok'
  $null = $doc.Fields.Update()
  foreach ($sec in $doc.Sections) {
    foreach ($h in $sec.Headers) { $null = $h.Range.Fields.Update() }
    foreach ($f in $sec.Footers) { $null = $f.Range.Fields.Update() }
  }
  foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  'fields ok'
  $doc.BuiltInDocumentProperties.Item('Title').Value = 'Manual de uso, mantenimiento y solución de problemas de la UltiMaker S5'
  $doc.SaveAs2($Out, 16)
  'saved'
  $pages = $doc.ComputeStatistics(2)
  "pages=$pages inline=$($doc.InlineShapes.Count) links=$($doc.Hyperlinks.Count) tables=$($doc.Tables.Count) cc=$($doc.ContentControls.Count) toc_paras=$($doc.TablesOfContents.Item(1).Range.Paragraphs.Count)"
  $doc.ExportAsFixedFormat($Pdf, 17)
  'pdf ok'
} catch {
  "ERROR: $($_.Exception.Message) at $($_.InvocationInfo.ScriptLineNumber): $($_.InvocationInfo.Line.Trim())"
} finally {
  if ($doc -ne $null) { try { $doc.Close(0) } catch {} }
  if ($word.Documents.Count -eq 0) { $word.Quit() }
  $null = [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
