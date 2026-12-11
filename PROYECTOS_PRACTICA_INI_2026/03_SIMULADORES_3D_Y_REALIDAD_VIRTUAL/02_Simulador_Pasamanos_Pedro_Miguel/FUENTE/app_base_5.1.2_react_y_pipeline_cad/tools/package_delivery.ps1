# package_delivery.ps1 - ENTREGA FINAL v2 (NuevoPrompt): 09_delivery\ENTREGA_FINAL_v2\
#   PC_BUILD\        Simulador.exe (Windows, sin dependencias) + guia
#   QUEST_BUILD\     Simulador.apk (Meta Quest 3) + instalador USB + adb oficial + LEEME
#   PROJECT_SOURCE\  codigo fuente versionado (git archive de la rama upgrade/simulator-v2) + como reconstruir
#   DOCUMENTATION\   guia de uso, playbook, README, reporte final, informe del telescopio (con evidencias)
#   TEST_REPORTS\    informes JSON de todas las pruebas + capturas de evidencia
$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$del = Join-Path $Root '09_delivery'
$F = Join-Path $del 'ENTREGA_FINAL_v2'
if (Test-Path $F) { Remove-Item $F -Recurse -Force }
$pc = Join-Path $F 'PC_BUILD'; $qb = Join-Path $F 'QUEST_BUILD'; $src = Join-Path $F 'PROJECT_SOURCE'; $doc = Join-Path $F 'DOCUMENTATION'; $tr = Join-Path $F 'TEST_REPORTS'
New-Item -ItemType Directory -Force $pc, $qb, $src, $doc, $tr, (Join-Path $tr 'screens') | Out-Null

# PC
Copy-Item (Join-Path $del 'PasamanosSimulador.exe') (Join-Path $pc 'Simulador.exe') -Force
Copy-Item (Join-Path $del 'GUIA_DE_USO.md') $pc -Force -ErrorAction SilentlyContinue
# QUEST
$q = Join-Path $del 'Quest'
Copy-Item (Join-Path $q 'SimuladorPasamanos_Quest.apk') (Join-Path $qb 'Simulador.apk') -Force
Copy-Item (Join-Path $q 'INSTALAR_EN_QUEST.bat'), (Join-Path $q 'LEEME_QUEST.txt') $qb -Force
robocopy (Join-Path $q 'platform-tools') (Join-Path $qb 'platform-tools') /E /NFL /NDL /NJH /NJS | Out-Null
# FUENTE (solo lo versionado: sin binarios, sin originales de Inventor, sin claves de firma)
Push-Location $Root
& git archive --format=zip -o (Join-Path $src 'simulador_pasamanos_fuente.zip') HEAD
$rev = (& git rev-parse --short HEAD) -join ''
$br = (& git rev-parse --abbrev-ref HEAD) -join ''
Pop-Location
Set-Content -Encoding UTF8 (Join-Path $src 'COMO_RECONSTRUIR.txt') @"
Codigo fuente del simulador (rama $br, commit $rev).
Reconstruccion completa (Windows): powershell -ExecutionPolicy Bypass -File .\run_pipeline.ps1
  -SkipCad      no vuelve a leer los archivos de Inventor
  -SkipBlender  no regenera la escena de Blender ni el GLB
  -SkipTests    omite las pruebas automaticas
  -NoServer     no deja el servidor de desarrollo abierto
Requisitos: Python 3.12, Blender 5, Node.js; para el APK, tools\android (JDK 17 + Android build-tools, ver PLAYBOOK 10.2).
No incluidos: originales de Inventor (00_original), binarios generados y la clave de firma del APK
(tools\android\pasamanos_quest.jks + .pass: custodiarla; sin ella no se puede actualizar la app instalada).
"@
# DOCUMENTACION
foreach ($d in @('GUIA_DE_USO.md', 'PLAYBOOK_CAD_a_Simulador_3D.md', 'REPORTE_FINAL_v2.md', 'INFORME_TELESCOPIO.md')) {
  $p = Join-Path $del $d
  if (Test-Path $p) { Copy-Item $p $doc -Force }
}
Copy-Item (Join-Path $Root 'README.md') $doc -Force
$guiaHtml = Join-Path $Root '06_web\public\guia.html'
if (Test-Path $guiaHtml) { Copy-Item $guiaHtml (Join-Path $doc 'GUIA_DE_USO.html') -Force }
New-Item -ItemType Directory -Force (Join-Path $doc 'evidencias_telescopio') | Out-Null
foreach ($s in @('tele_antes_000.png', 'tele_antes_050.png', 'tele_antes_100.png', 'tele_despues_000.png', 'tele_despues_050.png', 'tele_despues_100.png')) {
  $p = Join-Path $Root ('07_tests\screens\' + $s)
  if (Test-Path $p) { Copy-Item $p (Join-Path $doc 'evidencias_telescopio') -Force }
}
# PRUEBAS
foreach ($r in @('mechanism_report.json', 'telescope_audit.json', 'kinematics_report.json', 'collisions.json', 'web_e2e_report.json', 'pc_v2_report.json', 'web_xr_e2e_report.json', 'web_xr_e2e_https_report.json', 'pc_v2_exe_report.json', 'web_xr_e2e_exe_report.json', 'pc_v2_apk_report.json', 'web_xr_e2e_apk_report.json')) {
  $p = Join-Path $Root ('07_tests\' + $r)
  if (Test-Path $p) { Copy-Item $p $tr -Force }
}
Get-ChildItem (Join-Path $Root '07_tests\screens') -Filter '*.png' | Where-Object { $_.Name -match '^(v2_|xr2_|tele_|batch_|0[1-9]_|1[0-2]_)' } | ForEach-Object { Copy-Item $_.FullName (Join-Path $tr 'screens') -Force }
$mb = [math]::Round(((Get-ChildItem $F -Recurse -File | Measure-Object Length -Sum).Sum) / 1MB, 1)
Write-Host "OK: $F ($mb MB)"
