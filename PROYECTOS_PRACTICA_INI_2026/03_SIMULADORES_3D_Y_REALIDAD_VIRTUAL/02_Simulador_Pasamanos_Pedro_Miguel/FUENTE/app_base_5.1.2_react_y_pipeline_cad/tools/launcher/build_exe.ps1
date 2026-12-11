# build_exe.ps1 - compila PasamanosSimulador.exe (un solo archivo) con el csc.exe de .NET Framework incluido en Windows.
# Embebe todo 06_web\dist como recursos "site/<ruta>".
param([string]$Out = '')
$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent (Split-Path -Parent $Here)
if (-not $Out) { $Out = Join-Path $Root '09_delivery\PasamanosSimulador.exe' }
$dist = Join-Path $Root '06_web\dist'
if (-not (Test-Path (Join-Path $dist 'index.html'))) { throw 'Falta 06_web\dist (ejecuta npm run build)' }
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) { $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe' }
if (-not (Test-Path $csc)) { throw 'No se encontro csc.exe de .NET Framework 4.x' }
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { & py -3.12 (Join-Path $Here 'make_icon.py') | Out-Null }
$rsp = New-Object System.Collections.Generic.List[string]
$rsp.Add('/nologo'); $rsp.Add('/optimize+'); $rsp.Add('/target:winexe'); $rsp.Add('/platform:anycpu')
$rsp.Add("/out:`"$Out`"")
$rsp.Add('/r:System.Windows.Forms.dll'); $rsp.Add('/r:System.Drawing.dll')
$ico = Join-Path $Here 'app.ico'
if (Test-Path $ico) { $rsp.Add("/win32icon:`"$ico`"") }
Get-ChildItem $dist -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring($dist.Length + 1).Replace('\', '/')
  $rsp.Add("/resource:`"$($_.FullName)`",site/$rel")
}
$rsp.Add("`"$(Join-Path $Here 'PasamanosSimulador.cs')`"")
$rspFile = Join-Path $env:TEMP 'pasamanos_csc.rsp'
Set-Content -Path $rspFile -Value $rsp -Encoding ASCII
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
& $csc "@$rspFile"
if ($LASTEXITCODE -ne 0) { throw "csc fallo ($LASTEXITCODE)" }
$mb = [math]::Round((Get-Item $Out).Length / 1MB, 1)
Write-Host "OK: $Out ($mb MB)"
