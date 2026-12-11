# construir_apk.ps1 - genera la app para Meta Quest (APK 5.8.4) con el simulador de esta entrega.
#   aapt2 (recursos + manifiesto + assets) -> javac -> d8 (dex) -> zipalign -> apksigner.
# La app es la misma de la 5.1.2 (servidor local en 127.0.0.1:8765 que abre el Navegador del visor); cambia el
# contenido: assets/site/index.html es el PASAMANOS_PEDRO_MIGUEL.html de esta entrega, que lleva dentro el plano, las
# fotos y los videos de referencia. Se guarda sin comprimir para que el servidor lo entregue en flujo.
#
# Uso (desde fuente\):
#   powershell -ExecutionPolicy Bypass -File android\construir_apk.ps1 -Herramientas <carpeta> -KeyDir <carpeta>
#   -Herramientas  carpeta con jdk-17* y sdk\ (build-tools, platforms, platform-tools) de la 5.1.2
#                  (por defecto la variable PASAMANOS_ANDROID_TOOLS).
#   -KeyDir        carpeta con pasamanos_quest.jks y pasamanos_quest.pass (por defecto PASAMANOS_KEYSTORE_DIR).
#                  Debe ser la clave del proyecto: con otra clave el visor no actualiza la app instalada.
#   -Out           APK de salida (por defecto ..\PASAMANOS_PEDRO_MIGUEL.apk).
param([string]$Herramientas = '', [string]$KeyDir = '', [string]$Out = '', [string]$Trabajo = '')
$ErrorActionPreference = 'Continue'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Fuente = Split-Path -Parent $Here
$Entrega = Split-Path -Parent $Fuente
if (-not $Herramientas) { $Herramientas = $env:PASAMANOS_ANDROID_TOOLS }
if (-not $KeyDir) { $KeyDir = $env:PASAMANOS_KEYSTORE_DIR }
if (-not $Out) { $Out = Join-Path $Entrega 'PASAMANOS_PEDRO_MIGUEL.apk' }
if (-not $Trabajo) { $Trabajo = Join-Path $env:TEMP 'pasamanos_apk_5.8.4' }
if (-not $Herramientas -or -not (Test-Path $Herramientas)) { throw 'Indica -Herramientas (carpeta con jdk-17* y sdk\ de la 5.1.2)' }
if (-not $KeyDir -or -not (Test-Path (Join-Path $KeyDir 'pasamanos_quest.jks'))) { throw 'Indica -KeyDir (carpeta con pasamanos_quest.jks y pasamanos_quest.pass)' }

$jdk = Get-ChildItem $Herramientas -Directory -Filter 'jdk-17*' | Select-Object -First 1
$bt = Get-ChildItem (Join-Path $Herramientas 'sdk\build-tools') -Directory | Select-Object -First 1
$androidJar = Get-ChildItem (Join-Path $Herramientas 'sdk\platforms') -Recurse -Filter 'android.jar' | Select-Object -First 1
if (-not $jdk -or -not $bt -or -not $androidJar) { throw 'Faltan jdk-17*, sdk\build-tools o android.jar en ' + $Herramientas }
$env:JAVA_HOME = $jdk.FullName
$env:Path = (Join-Path $jdk.FullName 'bin') + ';' + $env:Path
$javac = Join-Path $jdk.FullName 'bin\javac.exe'
$aapt2 = Join-Path $bt.FullName 'aapt2.exe'
$aapt = Join-Path $bt.FullName 'aapt.exe'
$d8 = Join-Path $bt.FullName 'd8.bat'
$zipalign = Join-Path $bt.FullName 'zipalign.exe'
$apksigner = Join-Path $bt.FullName 'apksigner.bat'

$html = Join-Path $Entrega 'PASAMANOS_PEDRO_MIGUEL.html'
if (-not (Test-Path $html)) { throw 'Falta ' + $html + ' (ejecuta herramientas\construir.mjs)' }

function Step($name, $exe, $argList) {
  Write-Host "> $name"
  & $exe @argList
  if ($LASTEXITCODE -ne 0) { throw "$name fallo ($LASTEXITCODE)" }
}

$W = $Trabajo
if (Test-Path $W) { Remove-Item $W -Recurse -Force }
New-Item -ItemType Directory -Force $W, "$W\classes", "$W\dex", "$W\assets\site","$W\res\mipmap-xxxhdpi" | Out-Null
try {
  # 1. icono (el mismo de la 5.1.2) y recursos
  Copy-Item (Join-Path $Here 'ic_launcher.png') "$W\res\mipmap-xxxhdpi\ic_launcher.png"
  Step 'aapt2 compile' $aapt2 @('compile', '--dir', "$W\res", '-o', "$W\res.zip")

  # 2. simulador como asset: el HTML autocontenido, sin comprimir
  Copy-Item $html "$W\assets\site\index.html"
  Step 'aapt2 link' $aapt2 @('link', '-o', "$W\base.apk", '-I', $androidJar.FullName, '--manifest', "$Here\app\AndroidManifest.xml",
    '-A', "$W\assets", '-0', 'html', '-0', 'mp4', '-0', 'webm', '-0', 'jpg', '-0', 'png', "$W\res.zip")

  # 3. Java -> clases -> dex
  $src = Get-ChildItem "$Here\app\src" -Recurse -Filter '*.java' | ForEach-Object { $_.FullName }
  Step 'javac' $javac (@('-encoding', 'UTF-8', '-source', '8', '-target', '8', '-Xlint:-options', '-bootclasspath', $androidJar.FullName, '-d', "$W\classes") + $src)
  $classes = Get-ChildItem "$W\classes" -Recurse -Filter '*.class' | ForEach-Object { $_.FullName }
  Step 'd8' $d8 (@('--release', '--min-api', '29', '--lib', $androidJar.FullName, '--output', "$W\dex") + $classes)

  # 4. classes.dex al paquete y rutas internas con '/' (aapt2 en Windows escribe '\' en los assets)
  Push-Location "$W\dex"
  & $aapt add "$W\base.apk" 'classes.dex' | Out-Null
  $rc = $LASTEXITCODE
  Pop-Location
  if ($rc -ne 0) { throw "aapt add classes.dex fallo ($rc)" }
  & py -3.12 (Join-Path $Here 'fix_zip.py') "$W\base.apk" "$W\fixed.apk"
  if ($LASTEXITCODE -ne 0) { throw 'fix_zip' }

  # 5. alinear y firmar con la clave del proyecto (la misma de la 5.1.2, para que se actualice encima)
  Step 'zipalign' $zipalign @('-p', '-f', '4', "$W\fixed.apk", "$W\aligned.apk")
  $ks = Join-Path $KeyDir 'pasamanos_quest.jks'
  $pass = Join-Path $KeyDir 'pasamanos_quest.pass'
  New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
  Step 'apksigner sign' $apksigner @('sign', '--ks', $ks, '--ks-key-alias', 'pasamanos', '--ks-pass', "file:$pass", '--v4-signing-enabled', 'false', '--out', $Out, "$W\aligned.apk")
  Step 'apksigner verify' $apksigner @('verify', '--print-certs', $Out)

  # 6. servidor de escritorio para probar en el PC el contenido real del paquete (pruebas\apk_e2e.mjs)
  $desk = Join-Path $Fuente 'android\desktop_classes'
  if (Test-Path $desk) { Remove-Item $desk -Recurse -Force }
  Step 'javac desktop' $javac @('-encoding', 'UTF-8', '-d', $desk, "$Here\app\src\local\pasamanos\simulador\AssetServer.java", "$Here\app\desktop\DesktopServe.java")

  # 7. adb oficial junto al instalador
  robocopy (Join-Path $Herramientas 'sdk\platform-tools') (Join-Path (Split-Path $Out) 'platform-tools') adb.exe AdbWinApi.dll AdbWinUsbApi.dll NOTICE.txt source.properties /NFL /NDL /NJH /NJS | Out-Null
  $mb = [math]::Round((Get-Item $Out).Length / 1MB, 1)
  Write-Host "OK: $Out ($mb MB)"
}
finally {
  if (Test-Path $W) { Remove-Item $W -Recurse -Force }
}
