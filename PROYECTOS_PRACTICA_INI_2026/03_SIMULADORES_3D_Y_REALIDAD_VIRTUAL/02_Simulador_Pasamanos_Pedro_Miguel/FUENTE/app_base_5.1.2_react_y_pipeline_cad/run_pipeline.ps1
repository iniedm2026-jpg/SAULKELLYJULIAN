# run_pipeline.ps1 - pipeline completo: Inventor (archivos originales) -> Blender -> GLB -> web.
# Uso:
#   powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1            # todo + servidor
#   powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1 -NoServer  # sin iniciar el servidor
#   powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1 -SkipCad -SkipBlender  # solo web
param(
  [switch]$SkipCad,
  [switch]$SkipBlender,
  [switch]$SkipTests,
  [switch]$NoServer
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Logs = Join-Path $Root '08_logs'
New-Item -ItemType Directory -Force $Logs | Out-Null
$env:NODE_OPTIONS = '--use-system-ca'   # proxy con inspeccion TLS: usar el almacen de certificados de Windows

function Log($m) {
  $line = (Get-Date -Format 'HH:mm:ss') + ' ' + $m
  Write-Host $line
  Add-Content -Path (Join-Path $Logs 'pipeline.log') -Value $line -Encoding UTF8
}
function Checkpoint($cond, $msg) {
  if (-not $cond) { Log "CHECKPOINT FALLIDO: $msg"; throw $msg }
  Log "checkpoint OK: $msg"
}
function Run($exe, $arguments, $logName, $workDir) {
  if (-not $workDir) { $workDir = $Root }
  $out = Join-Path $Logs $logName
  Log "> $exe $arguments"
  $p = Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $workDir -NoNewWindow -Wait -PassThru `
       -RedirectStandardOutput $out -RedirectStandardError ($out + '.err')
  if ($p.ExitCode -ne 0) { Log "ERROR ($($p.ExitCode)) ver $out"; throw "fallo: $exe $arguments" }
}

# ---------------------------------------------------------------- 1. dependencias
Log '=== 1. Verificando dependencias'
$py = (Get-Command py -ErrorAction SilentlyContinue)
$Python = if ($py) { 'py' } else { 'python' }
$PyArgs = if ($py) { '-3.12 ' } else { '' }
$Blender = Get-ChildItem 'C:\Program Files\Blender Foundation\Blender*\blender.exe' -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
Checkpoint ($Blender -ne $null) 'Blender encontrado'
Checkpoint ((Get-Command node -ErrorAction SilentlyContinue) -ne $null) 'Node.js encontrado'
Run $Python ($PyArgs + '-m pip install --quiet olefile numpy pywin32') 'pip.log'
Run $Python ($PyArgs + 'tools\env_report.py') 'env_report.stdout.log'
Checkpoint (Test-Path (Join-Path $Logs 'environment_report.json')) 'environment_report.json'

# ---------------------------------------------------------------- 2-3. Inventor -> datos CAD
if (-not $SkipCad) {
  Log '=== 2. Inventario y ensamblaje raiz'
  if (-not (Test-Path (Join-Path $Root '00_original\Saul'))) {
    $zip = Get-ChildItem (Split-Path $Root -Parent) -Filter *.zip | Select-Object -First 1
    Checkpoint ($zip -ne $null) 'ZIP del proyecto encontrado'
    Expand-Archive -Path $zip.FullName -DestinationPath (Join-Path $Root '00_original') -Force
  }
  Run $Python ($PyArgs + 'tools\inspect_inventor.py') 'inspect_inventor.stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '03_metadata\files_inventory.json')) 'files_inventory.json'
  Log '=== 3. Exportacion de geometria original (cache de Inventor) y arbol'
  Run $Python ($PyArgs + 'tools\export_inventor.py') 'export_inventor.stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '03_metadata\assembly_tree.json')) 'assembly_tree.json existe'
  $nMesh = (Get-ChildItem (Join-Path $Root '02_cad_export\meshes') -Filter *.bin).Count
  Checkpoint ($nMesh -gt 100) "geometria exportada existe ($nMesh mallas)"
  Log '=== 4. Cinematica (ejes, pivotes, cilindro, cuerpos rigidos)'
  Run $Python ($PyArgs + 'tools\analyze_kinematics.py') 'analyze_kinematics.stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '03_metadata\kinematics.json')) 'kinematics.json'
}

# ---------------------------------------------------------------- 4-5. Blender -> GLB
if (-not $SkipBlender) {
  Log '=== 5. Blender: reconstruccion, rig, validacion, animacion, exportacion'
  Run $Blender.FullName '--background --factory-startup --python 04_blender\build_mechanism.py' 'blender_stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '04_blender\PASAMANOS_SIMULATOR.blend')) 'archivo Blender existe'
  $glb = Join-Path $Root '05_glb\pasamanos_simulator.glb'
  Checkpoint ((Test-Path $glb) -and ((Get-Item $glb).Length -gt 0)) 'GLB existe y tamano > 0'
  Run $Python ($PyArgs + 'tools\write_constraints.py') 'write_constraints.stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '03_metadata\constraints.json')) 'constraints.json'
  Run $Python ($PyArgs + 'tools\part_functions.py') 'part_functions.stdout.log'
  Checkpoint (Test-Path (Join-Path $Root '03_metadata\functions.json')) 'functions.json (funcion de cada pieza)'
  Log '=== 5b. Optimizacion del GLB (cuantizacion + meshopt, sin eliminar piezas)'
  $tools = Join-Path $Root 'tools\node'
  if (-not (Test-Path (Join-Path $tools 'node_modules\.bin\gltf-transform.cmd'))) { Run 'npm.cmd' 'install --no-fund --no-audit' 'npm_tools.log' $tools }
  Run (Join-Path $tools 'node_modules\.bin\gltf-transform.cmd') "meshopt `"$glb`" `"$Root\05_glb\pasamanos_simulator.meshopt.glb`" --level medium" 'gltf_transform.log'
  Checkpoint (Test-Path "$Root\05_glb\pasamanos_simulator.meshopt.glb") 'GLB optimizado'
}

# ---------------------------------------------------------------- 6-8. Web
Log '=== 6. Copiando GLB y metadatos al proyecto web'
$web = Join-Path $Root '06_web'
New-Item -ItemType Directory -Force (Join-Path $web 'public\models'), (Join-Path $web 'public\data') | Out-Null
Copy-Item "$Root\05_glb\pasamanos_simulator.meshopt.glb" (Join-Path $web 'public\models\pasamanos_simulator.glb') -Force
Copy-Item "$Root\03_metadata\kinematics.json", "$Root\03_metadata\components.json", "$Root\03_metadata\functions.json" (Join-Path $web 'public\data') -Force
if (-not (Test-Path (Join-Path $web 'node_modules'))) {
  Log '=== 7. npm install'
  Run 'npm.cmd' 'install --no-fund --no-audit' 'npm_install.log' $web
}
Log '=== 7b. Guia de uso (md -> html dentro de la app)'
Run $Python ($PyArgs + '-m pip install --quiet markdown') 'pip_md.log'
Run $Python ($PyArgs + 'tools\md_to_html.py') 'md_to_html.log'
Log '=== 8. npm run build'
Run 'npm.cmd' 'run build' 'web_build.log' $web
Checkpoint (Test-Path (Join-Path $web 'dist\index.html')) 'web compila (dist/index.html)'
if (-not $SkipTests) {
  Log '=== 8b. Pruebas E2E en navegador'
  if (-not (Test-Path (Join-Path $Root 'tools\node\node_modules\puppeteer-core'))) {
    $env:PUPPETEER_SKIP_DOWNLOAD = '1'
    Run 'npm.cmd' 'install --no-fund --no-audit puppeteer-core@23' 'npm_tools.log' (Join-Path $Root 'tools\node')
  }
  if (-not (Test-Path (Join-Path $Root 'tools\node\node_modules\iwer'))) {
    # emulador de Meta Quest (solo para pruebas; no se incluye en el simulador)
    Run 'npm.cmd' 'install --no-fund --no-audit iwer@2.5.0' 'npm_tools_iwer.log' (Join-Path $Root 'tools\node')
  }
  Run 'node' '07_tests\web_e2e.mjs' 'web_e2e.log'
  $rep = Get-Content (Join-Path $Root '07_tests\web_e2e_report.json') -Raw | ConvertFrom-Json
  Log "E2E: $($rep.passed) OK, $($rep.failed) fallos, errores de pagina $($rep.pageErrors)"
  Log '=== 8b-PC. Pruebas PC v2 y del mecanismo (telescopio, colisiones)'
  Run 'node' '07_tests\pc_v2_e2e.mjs' 'pc_v2_e2e.log'
  Run 'node' '07_tests\mechanism_e2e.mjs' 'mechanism_e2e.log'
  $rp = Get-Content (Join-Path $Root '07_tests\pc_v2_report.json') -Raw | ConvertFrom-Json
  $rm = Get-Content (Join-Path $Root '07_tests\mechanism_report.json') -Raw | ConvertFrom-Json
  Log "PC v2: $($rp.passed) OK, $($rp.failed) fallos - MECANISMO: $($rm.passed) OK, $($rm.failed) fallos"
  Log '=== 8b-XR. Pruebas de realidad virtual (Meta Quest 3 emulado con IWER)'
  Run 'node' '07_tests\web_xr_e2e.mjs' 'web_xr_e2e.log'
  $rx = Get-Content (Join-Path $Root '07_tests\web_xr_e2e_report.json') -Raw | ConvertFrom-Json
  Log "E2E VR: $($rx.passed) OK, $($rx.failed) fallos, errores de pagina $($rx.pageErrors)"
}

# ---------------------------------------------------------------- 8c. entrega
Log '=== 8c. Entregables en 09_delivery'
$del = Join-Path $Root '09_delivery'
New-Item -ItemType Directory -Force $del, (Join-Path $del 'web') | Out-Null
$files = @(
  '04_blender\PASAMANOS_SIMULATOR.blend', '04_blender\PASAMANOS_MASTER.blend',
  '05_glb\pasamanos_simulator.glb', '05_glb\pasamanos_simulator.meshopt.glb',
  'README.md', 'run_pipeline.ps1',
  '03_metadata\assembly_tree.json', '03_metadata\constraints.json', '03_metadata\components.json', '03_metadata\kinematics.json', '03_metadata\functions.json',
  '07_tests\kinematics_report.json', '07_tests\collisions.json', '07_tests\web_e2e_report.json', '07_tests\web_xr_e2e_report.json', '07_tests\pc_v2_report.json', '07_tests\mechanism_report.json', '07_tests\telescope_audit.json'
)
foreach ($f in $files) {
  $src = Join-Path $Root $f
  if (Test-Path $src) { Copy-Item $src $del -Force } else { Log "aviso: no existe $f" }
}
# web: build estatico + fuentes (sin node_modules)
robocopy (Join-Path $web 'dist') (Join-Path $del 'web\dist') /E /NFL /NDL /NJH /NJS | Out-Null
robocopy $web (Join-Path $del 'web\source') /E /XD node_modules dist /NFL /NDL /NJH /NJS | Out-Null
Checkpoint (Test-Path (Join-Path $del 'pasamanos_simulator.glb')) 'entregables copiados'
Log '=== 8d. Ejecutable autonomo (PasamanosSimulador.exe)'
Run 'powershell' ('-ExecutionPolicy Bypass -File "' + (Join-Path $Root 'tools\launcher\build_exe.ps1') + '"') 'build_exe.log'
Checkpoint (Test-Path (Join-Path $del 'PasamanosSimulador.exe')) 'PasamanosSimulador.exe generado'
Copy-Item (Join-Path $Root '09_delivery\GUIA_DE_USO.md') $del -Force -ErrorAction SilentlyContinue
Log '=== 8e. App para Meta Quest (SimuladorPasamanos_Quest.apk)'
if (Test-Path (Join-Path $Root 'tools\android\sdk\build-tools')) {
  Run 'powershell' ('-ExecutionPolicy Bypass -File "' + (Join-Path $Root 'tools\android\build_apk.ps1') + '"') 'build_apk.log'
  Checkpoint (Test-Path (Join-Path $del 'Quest\SimuladorPasamanos_Quest.apk')) 'SimuladorPasamanos_Quest.apk generado'
} else { Log 'aviso: falta tools\android (JDK + Android build-tools): se omite el APK' }
Log '=== 8f. Entrega final v2 (PC_BUILD / QUEST_BUILD / PROJECT_SOURCE / DOCUMENTATION / TEST_REPORTS)'
Run 'powershell' ('-ExecutionPolicy Bypass -File "' + (Join-Path $Root 'tools\package_delivery.ps1') + '"') 'package_delivery.log'
Checkpoint (Test-Path (Join-Path $del 'ENTREGA_FINAL_v2\PC_BUILD\Simulador.exe')) 'ENTREGA_FINAL_v2 generada'

# ---------------------------------------------------------------- 9. servidor
if (-not $NoServer) {
  Log '=== 9. Servidor de desarrollo (Vite)'
  $srvLog = Join-Path $Logs 'web_server.log'
  $p = Start-Process -FilePath 'npm.cmd' -ArgumentList 'run dev -- --host 0.0.0.0 --port 5173' -WorkingDirectory $web `
       -RedirectStandardOutput $srvLog -RedirectStandardError ($srvLog + '.err') -PassThru -WindowStyle Hidden
  $url = $null
  for ($i = 0; $i -lt 60 -and -not $url; $i++) {
    Start-Sleep -Milliseconds 500
    if (Test-Path $srvLog) { $m = Select-String -Path $srvLog -Pattern 'http://[^\s]+' | Select-Object -First 1; if ($m) { $url = $m.Matches[0].Value } }
  }
  Checkpoint ($url -ne $null) "servidor inicia ($url)"
  Log "Simulador disponible en: $url  (PID $($p.Id))"
}
Log '=== Pipeline completado'
