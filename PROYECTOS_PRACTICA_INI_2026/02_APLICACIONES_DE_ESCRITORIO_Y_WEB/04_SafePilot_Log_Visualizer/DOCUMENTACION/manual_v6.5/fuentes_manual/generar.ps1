# Genera manual.html con manual.py y lo imprime a PDF con Microsoft Edge (sin encabezados ni pies del navegador).
$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
& py -3 -I -X utf8 (Join-Path $aqui 'manual.py')
if ($LASTEXITCODE -ne 0) { throw 'manual.py falló' }
$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
$html = 'file:///' + ((Join-Path $aqui 'manual.html') -replace '\\', '/')
$pdf = Join-Path $aqui 'Manual_SafePilot.pdf'
if (Test-Path $pdf) { Remove-Item $pdf -Confirm:$false }
$argumentos = @('--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--run-all-compositor-stages-before-draw',
                '--virtual-time-budget=15000', "--print-to-pdf=`"$pdf`"", "`"$html`"")
Start-Process -FilePath $edge -ArgumentList $argumentos -Wait -WindowStyle Hidden
if (-not (Test-Path $pdf)) { throw 'Edge no generó el PDF' }
Write-Output "PDF: $pdf"
