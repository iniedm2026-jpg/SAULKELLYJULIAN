# build_apk.ps1 - genera SimuladorPasamanos_Quest.apk (app para Meta Quest) SIN Android Studio ni Gradle:
#   aapt2 (recursos + manifiesto + assets) -> javac -> d8 (dex) -> zipalign -> apksigner.
# El APK lleva dentro todo 06_web\dist (assets/site/...) y un servidor local (solo 127.0.0.1).
# Herramientas portables en tools\android (JDK 17 Temurin, build-tools 35.0.1, plataforma android-32).
# Uso: powershell -ExecutionPolicy Bypass -File tools\android\build_apk.ps1 [-Out ruta.apk]
# -KeyDir: carpeta con pasamanos_quest.jks y pasamanos_quest.pass (la clave NO forma parte de la entrega; si no se
#          indica se usa la variable PASAMANOS_KEYSTORE_DIR o, en su defecto, esta carpeta). Las actualizaciones de la
#          app en el visor deben firmarse siempre con la misma clave.
param([string]$Out = '', [string]$KeyDir = '')
$ErrorActionPreference = 'Continue'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent (Split-Path -Parent $Here)
if (-not $Out) { $Out = Join-Path $Root '09_delivery\Quest\SimuladorPasamanos_Quest.apk' }
$jdk = Get-ChildItem $Here -Directory -Filter 'jdk-17*' | Select-Object -First 1
if (-not $jdk) { throw 'Falta el JDK en tools\android (jdk-17*)' }
$bt = Get-ChildItem (Join-Path $Here 'sdk\build-tools') -Directory | Select-Object -First 1
$androidJar = Get-ChildItem (Join-Path $Here 'sdk\platforms') -Recurse -Filter 'android.jar' | Select-Object -First 1
if (-not $bt -or -not $androidJar) { throw 'Faltan build-tools o android.jar en tools\android\sdk' }
$env:JAVA_HOME = $jdk.FullName
$env:Path = (Join-Path $jdk.FullName 'bin') + ';' + $env:Path
$javac = Join-Path $jdk.FullName 'bin\javac.exe'
$keytool = Join-Path $jdk.FullName 'bin\keytool.exe'
$aapt2 = Join-Path $bt.FullName 'aapt2.exe'
$d8 = Join-Path $bt.FullName 'd8.bat'
$zipalign = Join-Path $bt.FullName 'zipalign.exe'
$apksigner = Join-Path $bt.FullName 'apksigner.bat'
$dist = Join-Path $Root '06_web\dist'
if (-not (Test-Path (Join-Path $dist 'index.html'))) { throw 'Falta 06_web\dist (ejecuta npm run build)' }

function Step($name, $exe, $argList) {
  Write-Host "> $name"
  & $exe @argList
  if ($LASTEXITCODE -ne 0) { throw "$name fallo ($LASTEXITCODE)" }
}

$W = Join-Path $Root '08_logs\apk_build'
if (Test-Path $W) { Remove-Item $W -Recurse -Force }
New-Item -ItemType Directory -Force $W, "$W\classes", "$W\dex", "$W\assets\site", "$W\res\mipmap-xxxhdpi" | Out-Null

# 1. icono y recursos
& py -3.12 (Join-Path $Here 'make_png_icon.py') "$W\res\mipmap-xxxhdpi\ic_launcher.png"
if ($LASTEXITCODE -ne 0) { throw 'icono' }
Step 'aapt2 compile' $aapt2 @('compile', '--dir', "$W\res", '-o', "$W\res.zip")

# 2. sitio web como assets (el GLB ya va comprimido con meshopt; videos y fotos ya estan comprimidos): se guardan
#    sin comprimir para que el servidor local los entregue por partes sin cargarlos enteros en memoria
robocopy $dist "$W\assets\site" /E /NFL /NDL /NJH /NJS | Out-Null
$app = Join-Path $Here 'app'
Step 'aapt2 link' $aapt2 @('link', '-o', "$W\base.apk", '-I', $androidJar.FullName, '--manifest', "$app\AndroidManifest.xml",
  '-A', "$W\assets", '-0', 'glb', '-0', 'mp4', '-0', 'webm', '-0', 'jpg', '-0', 'png', "$W\res.zip")

# 3. Java -> clases -> dex
$src = Get-ChildItem (Join-Path $app 'src') -Recurse -Filter '*.java' | ForEach-Object { $_.FullName }
Step 'javac' $javac (@('-encoding', 'UTF-8', '-source', '8', '-target', '8', '-Xlint:-options', '-bootclasspath', $androidJar.FullName, '-d', "$W\classes") + $src)
$classes = Get-ChildItem "$W\classes" -Recurse -Filter '*.class' | ForEach-Object { $_.FullName }
Step 'd8' $d8 (@('--release', '--min-api', '29', '--lib', $androidJar.FullName, '--output', "$W\dex") + $classes)

# 4. anadir classes.dex al paquete
$aapt = Join-Path $bt.FullName 'aapt.exe'
Push-Location "$W\dex"
& $aapt add "$W\base.apk" 'classes.dex' | Out-Null
$rc = $LASTEXITCODE
Pop-Location
if ($rc -ne 0) { throw "aapt add classes.dex fallo ($rc)" }
# rutas internas con '/' (aapt2 en Windows escribe '\' en los assets)
& py -3.12 (Join-Path $Here 'fix_zip.py') "$W\base.apk" "$W\fixed.apk"
if ($LASTEXITCODE -ne 0) { throw 'fix_zip' }
Move-Item "$W\fixed.apk" "$W\base.apk" -Force

# 5. alinear y firmar (clave propia del proyecto; guardala: las actualizaciones deben firmarse con la misma)
Step 'zipalign' $zipalign @('-p', '-f', '4', "$W\base.apk", "$W\aligned.apk")
if (-not $KeyDir) { $KeyDir = $env:PASAMANOS_KEYSTORE_DIR }
if (-not $KeyDir) { $KeyDir = $Here }
$ks = Join-Path $KeyDir 'pasamanos_quest.jks'
$pass = Join-Path $KeyDir 'pasamanos_quest.pass'
Write-Host "clave de firma: $ks"
if (-not (Test-Path $ks)) {
  $bytes = New-Object byte[] 24
  [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
  [IO.File]::WriteAllText($pass, [Convert]::ToBase64String($bytes).Replace('/', 'x').Replace('+', 'y'))
  Step 'keytool' $keytool @('-genkeypair', '-keystore', $ks, '-alias', 'pasamanos', '-keyalg', 'RSA', '-keysize', '3072', '-validity', '9125',
    '-storepass:file', $pass, '-keypass:file', $pass, '-dname', 'CN=Simulador Pasamanos, OU=Uso interno')
}
New-Item -ItemType Directory -Force (Split-Path $Out) | Out-Null
Step 'apksigner sign' $apksigner @('sign', '--ks', $ks, '--ks-key-alias', 'pasamanos', '--ks-pass', "file:$pass", '--v4-signing-enabled', 'false', '--out', $Out, "$W\aligned.apk")
Step 'apksigner verify' $apksigner @('verify', '--print-certs', $Out)

# 6. servidor de escritorio para las pruebas (sirve desde el propio .apk)
Step 'javac desktop' $javac @('-encoding', 'UTF-8', '-d', "$W\desktop", (Join-Path $app 'src\local\pasamanos\simulador\AssetServer.java'), (Join-Path $app 'desktop\DesktopServe.java'))
# 7. carpeta de instalacion junto al APK: instalador .bat y adb oficial (platform-tools); la entrega de la version
#    con recorrido usa el instalador y el LEEME de tools\entrega
$pkg = Split-Path $Out
$inst = Join-Path $Root 'tools\entrega\INSTALAR_EN_QUEST.bat'
if (Test-Path $inst) { Copy-Item $inst $pkg -Force }
else { Copy-Item (Join-Path $Here 'INSTALAR_EN_QUEST.bat'), (Join-Path $Here 'LEEME_QUEST.txt') $pkg -Force }
robocopy (Join-Path $Here 'sdk\platform-tools') (Join-Path $pkg 'platform-tools') adb.exe AdbWinApi.dll AdbWinUsbApi.dll NOTICE.txt source.properties /NFL /NDL /NJH /NJS | Out-Null
$mb = [math]::Round((Get-Item $Out).Length / 1MB, 1)
Write-Host "OK: $Out ($mb MB)"
