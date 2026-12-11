# Compila la aplicacion y genera el instalador (salida\RevisionPlanos_Setup_<version>.exe)
# Uso: powershell -ExecutionPolicy Bypass -File build.ps1 [-SinRegresion]
param([switch]$SinRegresion)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = "py"
$pyArgs = @("-3.12")
$iscc = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "No se encontro Inno Setup 6 (ISCC.exe)." }

Write-Host "1/7 Icono y planos de ejemplo"
& $python @pyArgs assets\crear_icono.py
& $python @pyArgs pruebas\generar_muestras.py

Write-Host "2/7 Prueba del motor (muestras sinteticas, lista general) y lectura de fechas"
& $python @pyArgs pruebas\probar_motor.py | Out-Null
if ($LASTEXITCODE -ne 0) { throw "La prueba del motor fallo." }
& $python @pyArgs pruebas\probar_fechas.py | Select-Object -Last 1
if ($LASTEXITCODE -ne 0) { throw "La lectura de fechas fallo." }

Write-Host "3/7 Prueba del lector .idw (31 planos contra la referencia)"
if (Test-Path "pruebas\probar_idw.py") {
    & $python @pyArgs -I pruebas\probar_idw.py | Select-Object -Last 3
    if ($LASTEXITCODE -ne 0) { Write-Warning "El lector .idw no paso la prueba (o faltan los JSON de referencia)." }
}

Write-Host "4/7 Regresion completa (pruebas\regresion.py): fechas, cotas, juego 5029, Anexos 32-34, PDF reales frente a su verdad, motor, comparacion de revisiones, PDF y escaneos frente al .idw, interfaz y detector de simbolos"
if (-not $SinRegresion) {
    # regresion.py corre cada prueba en su propio proceso con TEMP en entrenamiento\tmp y termina con 1 si alguna falla
    & $python @pyArgs pruebas\regresion.py | Select-String -Pattern "^(PASA|FALLA|TODO|FALLAN)"
    if ($LASTEXITCODE -ne 0) { throw "La regresion fallo (detalle: py -3.12 pruebas\regresion.py)." }
}

Write-Host "5/7 Manual de usuario"
$env:QT_QPA_PLATFORM = "offscreen"
$env:QT_QPA_FONTDIR = "$env:WINDIR\Fonts"
& $python @pyArgs docs\generar_manual.py
Remove-Item Env:\QT_QPA_PLATFORM, Env:\QT_QPA_FONTDIR

Write-Host "6/7 Ejecutable (PyInstaller)"
& $python @pyArgs -m PyInstaller RevisionPlanos.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) { throw "PyInstaller fallo." }

Write-Host "7/7 Instalador (Inno Setup)"
& $iscc instalador\RevisionPlanos.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup fallo." }
Get-ChildItem salida\*.exe | Format-Table Name, @{n = "MB"; e = { [math]::Round($_.Length / 1MB, 1) } }
