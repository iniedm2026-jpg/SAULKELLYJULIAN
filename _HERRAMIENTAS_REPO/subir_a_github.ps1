# Sube (o actualiza) esta carpeta en el repositorio privado de GitHub.
#  1. Revisa archivos grandes y posibles secretos y actualiza .gitignore (lo de más de 100 MB queda solo en la copia local).
#  2. Confirma y sube proyecto por proyecto (lotes pequeños: GitHub rechaza envíos de más de 2 GB).
# La primera vez, Git abre una ventana para iniciar sesión en GitHub: entre con la cuenta dueña del repositorio.
param([string]$Mensaje = "Actualización $(Get-Date -Format 'yyyy-MM-dd HH:mm')",
      [string]$Remoto = 'https://github.com/iniedm2026-jpg/SAULKELLYJULIAN_INTERNO.git',   # privado; el público es SAULKELLYJULIAN
      [string]$Pie = '')    # línea opcional al pie de cada commit (por ejemplo, coautoría)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz

Write-Host '1/3 Revisando archivos grandes y posibles secretos…' -ForegroundColor Cyan
py -I (Join-Path $PSScriptRoot 'revisar_repo.py') --aplicar
if ($LASTEXITCODE) { throw 'Falló la revisión.' }

$ErrorActionPreference = 'Continue'   # git escribe su progreso en stderr
if (-not (Test-Path (Join-Path $raiz '.git'))) {
  git init -b main | Out-Null
  git remote add origin $Remoto
}
if ((git remote get-url origin) -match '/SAULKELLYJULIAN(\.git)?$') {   # nunca subir la copia completa al repositorio público
  Write-Host 'El remoto apunta al repositorio PÚBLICO SAULKELLYJULIAN. La copia interna va a SAULKELLYJULIAN_INTERNO.' -ForegroundColor Red; exit 1
}
git config core.longpaths true
git config core.autocrlf false
git config core.quotepath false
git config http.postBuffer 524288000
git config http.sslBackend schannel   # certificados de Windows (la red corporativa inspecciona el tráfico TLS)
function Subir { for ($i = 1; $i -le 4; $i++) { git push -u origin main 2>&1 | Out-Host; if ($LASTEXITCODE -eq 0) { return $true }; Write-Host "  reintento $i…" -ForegroundColor Yellow; Start-Sleep -Seconds (15 * $i) }; return $false }

Write-Host '2/3 Preparando lotes…' -ForegroundColor Cyan
$lotes = @('.gitignore', '.gitattributes', 'README.md', 'REPLICAR_CON_CLAUDE.md', '_HERRAMIENTAS_REPO')
$madre = Join-Path $raiz 'PROYECTOS_PRACTICA_INI_2026'
foreach ($cat in Get-ChildItem $madre -Directory | Sort-Object Name) {
  foreach ($a in Get-ChildItem $cat.FullName -File) { $lotes += "PROYECTOS_PRACTICA_INI_2026/$($cat.Name)/$($a.Name)" }
  foreach ($p in Get-ChildItem $cat.FullName -Directory | Sort-Object Name) { $lotes += "PROYECTOS_PRACTICA_INI_2026/$($cat.Name)/$($p.Name)" }
}

Write-Host '3/3 Confirmando y subiendo por lotes…' -ForegroundColor Cyan
$hecho = 0
foreach ($l in $lotes) {
  if (-not (Test-Path (Join-Path $raiz $l))) { continue }
  git add -A -- "$l"
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) { continue }          # sin cambios en este lote
  if ($Pie) { git commit -q -m "$Mensaje · $l" -m $Pie } else { git commit -q -m "$Mensaje · $l" }
  if (-not (Subir)) { Write-Host "No se pudo subir el lote $l. Revise la conexión o el inicio de sesión y vuelva a ejecutar: continúa donde quedó." -ForegroundColor Red; exit 1 }
  $hecho++
  Write-Host "  subido: $l" -ForegroundColor Green
}
git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { if ($Pie) { git commit -q -m "$Mensaje · resto" -m $Pie } else { git commit -q -m "$Mensaje · resto" }; $null = Subir; $hecho++ }
if (-not (Subir)) { Write-Host 'Quedaron cambios sin subir: vuelva a ejecutar.' -ForegroundColor Red; exit 1 }
Write-Host "Listo: $hecho lotes subidos. Repositorio: $Remoto" -ForegroundColor Green
