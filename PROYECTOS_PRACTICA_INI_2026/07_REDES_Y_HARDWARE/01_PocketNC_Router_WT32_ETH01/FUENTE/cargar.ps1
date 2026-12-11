# Carga el firmware PocketNC_Router en el WT32-ETH01 usando un ESP32 DevKit como puente USB-serial.
# Uso:  powershell -ExecutionPolicy Bypass -File D:\router\cargar.ps1  [-Port COM5] [-Baud 115200]
param(
  [string]$Port = "",
  [int]$Baud = 460800
)

$esptool = "D:\router\.toolchain\data\packages\esp32\tools\esptool_py\5.3.1\esptool.exe"
$bin     = "D:\router\build\PocketNC_Router.ino.merged.bin"

if (-not (Test-Path $bin)) { Write-Host "No existe $bin. Compila primero." -ForegroundColor Red; exit 1 }

if (-not $Port) {
  $ports = Get-PnpDevice -Class Ports -PresentOnly -ErrorAction SilentlyContinue |
           Where-Object { $_.FriendlyName -match '\((COM\d+)\)' } |
           ForEach-Object { [regex]::Match($_.FriendlyName, 'COM\d+').Value }
  if (-not $ports) { Write-Host "No veo ningún puerto COM. ¿Está conectado el ESP32 por USB?" -ForegroundColor Red; exit 1 }
  if (@($ports).Count -gt 1) { Write-Host "Hay varios puertos: $($ports -join ', '). Usa -Port COMx" -ForegroundColor Yellow; exit 1 }
  $Port = @($ports)[0]
}

Write-Host "Cargando en $Port a $Baud baudios..." -ForegroundColor Cyan
# --before no-reset: el WT32 ya debe estar en modo carga (IO0 a GND al encenderlo)
& $esptool --chip esp32 --port $Port --baud $Baud --before no-reset --after no-reset write-flash -z 0x0 $bin
if ($LASTEXITCODE -ne 0) {
  Write-Host "`nFalló. Revisa: cables en TXD0/RXD0 del WT32 (NO en TXD/RXD), TX0->TXD0 y RX0->RXD0, IO0 a GND ANTES de dar corriente, EN del DevKit a GND. Prueba con -Baud 115200." -ForegroundColor Red
  exit 1
}
Write-Host "`nListo. Quita el cable de IO0 a GND y desconecta/conecta la alimentación del WT32." -ForegroundColor Green
