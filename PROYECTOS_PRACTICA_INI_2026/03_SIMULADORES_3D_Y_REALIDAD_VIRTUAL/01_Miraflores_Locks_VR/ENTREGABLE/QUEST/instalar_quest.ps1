# Instala o actualiza «Miraflores Locks VR» en el visor Meta Quest conectado por USB y lo abre.
#   instalar_quest.ps1              instala el APK que ya está en esta carpeta
#   instalar_quest.ps1 -Reconstruir compila el juego y el APK (firma conservada) y luego instala
# Nunca desinstala ni borra datos: si la firma no coincide con la versión instalada, se detiene y avisa.
param([switch]$Reconstruir)
$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$raiz = Split-Path -Parent $aqui
$apk = Join-Path $aqui 'MirafloresLocksVR.apk'
$paquete = 'com.mirafloreslocks.vr'

function Buscar-Adb {
  $c = Get-Command adb -ErrorAction SilentlyContinue; if ($c) { return $c.Source }
  $op = @("$env:LOCALAPPDATA\Programs\SideQuest\resources\app.asar.unpacked\build\platform-tools\adb.exe",
          "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe")
  $op += Get-ChildItem 'C:\Program Files\Unity\Hub\Editor\*\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe' -ErrorAction SilentlyContinue | ForEach-Object FullName
  foreach ($p in $op) { if ($p -and (Test-Path $p)) { return $p } }
  throw 'No se encontró adb.exe (instale SideQuest o Android Platform Tools).'
}

if ($Reconstruir) {
  Write-Host '1/2 Compilando el juego…' -ForegroundColor Cyan
  Push-Location (Join-Path $raiz 'CODIGO_FUENTE'); node herramientas/construir.mjs; if ($LASTEXITCODE) { throw 'Falló la compilación del juego.' }; Pop-Location
  Copy-Item (Join-Path $raiz 'CODIGO_FUENTE\MIRAFLORES_LOCKS.html') (Join-Path $raiz 'JUEGO\MIRAFLORES_LOCKS.html') -Force
  Write-Host '2/2 Construyendo y firmando el APK…' -ForegroundColor Cyan
  py -I (Join-Path $aqui 'apk_fuente\construir_apk.py'); if ($LASTEXITCODE) { throw 'Falló la construcción del APK.' }
}
if (-not (Test-Path $apk)) { throw "No existe $apk. Ejecute con -Reconstruir." }

$adb = Buscar-Adb
$lista = & $adb devices | Select-Object -Skip 1 | Where-Object { $_ -match '\S' }
if (-not $lista) { Write-Host 'No hay ningún visor conectado. Conecte el Quest por USB, enciéndalo y vuelva a intentarlo.' -ForegroundColor Yellow; exit 1 }
if ($lista -match 'unauthorized') { Write-Host 'El visor no ha autorizado esta PC: póngase el Quest y acepte «Permitir depuración USB» (marque «Permitir siempre»). Luego vuelva a ejecutar.' -ForegroundColor Yellow; exit 1 }
$serie = ($lista | Where-Object { $_ -match '\tdevice' } | Select-Object -First 1) -replace '\s.*$', ''
$modelo = (& $adb -s $serie shell getprop ro.product.model).Trim()
Write-Host "Visor: $modelo ($serie)" -ForegroundColor Green

Write-Host 'Instalando o actualizando (conserva los datos)…' -ForegroundColor Cyan
$ErrorActionPreference = 'Continue'   # adb escribe su progreso en stderr; en PowerShell 5.1 eso no debe detener el script
$r = (& $adb -s $serie install -r $apk 2>&1 | ForEach-Object { "$_" }) -join "`n"
$ErrorActionPreference = 'Stop'
Write-Host $r.Trim()
if ($r -notmatch 'Success') {
  if ($r -match 'UPDATE_INCOMPATIBLE|signatures do not match') { Write-Host 'Ya hay una versión instalada con OTRA firma. No se desinstaló nada. Para continuar habría que desinstalarla a mano (se pierden sus datos).' -ForegroundColor Yellow }
  exit 1
}
Write-Host 'Abriendo el juego en el visor…' -ForegroundColor Cyan
& $adb -s $serie shell am start -n "$paquete/.Lanzador" | Out-Null
Start-Sleep -Seconds 6
& $adb -s $serie logcat -d -s MirafloresVR | Select-Object -Last 8
Write-Host 'Listo. En el visor: espere la carga y elija «Realidad virtual» en el menú.' -ForegroundColor Green
