# Exporta cada diapositiva a PNG con PowerPoint. Uso: -Pptx ruta -Salida carpeta
param([string]$Pptx, [string]$Salida)
New-Item -ItemType Directory -Force $Salida | Out-Null
Get-ChildItem $Salida -Filter *.png | Remove-Item -Force
$pp = New-Object -ComObject PowerPoint.Application
try {
  $p = $pp.Presentations.Open($Pptx, $true, $false, $false)
  $i = 0
  foreach ($s in $p.Slides) { $i++; $s.Export((Join-Path $Salida ("s{0:D2}.png" -f $i)), "PNG", 1600, 900) }
  $p.Close(); "exportadas $i"
} finally { $pp.Quit() }
