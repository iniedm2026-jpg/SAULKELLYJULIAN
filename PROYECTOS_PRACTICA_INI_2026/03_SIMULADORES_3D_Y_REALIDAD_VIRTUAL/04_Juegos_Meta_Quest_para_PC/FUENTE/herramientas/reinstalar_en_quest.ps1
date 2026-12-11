# Reinstala en un Meta Quest (conectado por USB, con modo desarrollador activo)
# los APK guardados en la carpeta APK y, si existen, sus datos de la carpeta DATOS_APP.
$ErrorActionPreference = 'Continue'
$base = Split-Path -Parent $PSScriptRoot
$adb = Join-Path $PSScriptRoot 'adb\adb.exe'

& $adb start-server | Out-Null
$disp = & $adb devices | Select-String '\tdevice$'
if (-not $disp) {
  Write-Host ''
  Write-Host 'No se detecta ningún visor autorizado.'
  Write-Host '1) Conecte el Quest por USB.  2) Dentro del visor acepte "Permitir depuración USB".'
  Write-Host '3) Vuelva a ejecutar este archivo.'
  Read-Host 'Pulse Enter para salir'; exit 1
}
Write-Host "Visor detectado: $($disp[0].Line.Split("`t")[0])"
Write-Host ''

$apks = Get-ChildItem (Join-Path $base 'APK') -Filter *.apk | Sort-Object Name
$i = 0
foreach ($a in $apks) { $i++; Write-Host ("  {0}) {1}  ({2:N0} MB)" -f $i, $a.BaseName, ($a.Length / 1MB)) }
Write-Host ''
$sel = Read-Host 'Números a instalar separados por coma (Enter = todos)'
if ($sel.Trim()) { $apks = $sel.Split(',') | ForEach-Object { $apks[[int]$_.Trim() - 1] } }

foreach ($a in $apks) {
  $pkg = $a.BaseName
  Write-Host ''
  Write-Host "== Instalando $pkg ..."
  & $adb install -r -g $a.FullName
  $datos = Join-Path $base "DATOS_APP\$pkg"
  if ((Test-Path $datos) -and (Get-ChildItem $datos -Recurse -File | Select-Object -First 1)) {
    Write-Host "   Restaurando datos de $pkg ..."
    & $adb push $datos '/sdcard/Android/data/' | Select-Object -Last 1
  }
}
Write-Host ''
Write-Host 'Listo. En el visor, los juegos aparecen en Biblioteca > Orígenes desconocidos.'
Read-Host 'Pulse Enter para salir'
