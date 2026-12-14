# Actualiza la copia pública (github.com/iniedm2026-jpg/SAULKELLYJULIAN) a partir de esta copia interna.
#  1. crear_copia_publica.py arma D:\SAULKELLYJULIAN_PUBLICO sin datos internos y revisa que no quede ninguno.
#  2. Confirma y sube proyecto por proyecto (GitHub rechaza envíos de más de 2 GB).
# Si la revisión encuentra algún dato interno, no sube nada.
param([string]$Destino = 'D:\SAULKELLYJULIAN_PUBLICO',
      [string]$Remoto = 'https://iniedm2026-jpg@github.com/iniedm2026-jpg/SAULKELLYJULIAN.git',
      [string]$Mensaje = "Copia pública $(Get-Date -Format 'yyyy-MM-dd HH:mm')",
      [string]$Pie = '')
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
if ((Resolve-Path $raiz).Path -eq [IO.Path]::GetFullPath($Destino)) { throw 'El destino no puede ser la copia interna.' }

Write-Host '1/2 Armando la copia pública y revisándola…' -ForegroundColor Cyan
py -3 -I -X utf8 (Join-Path $PSScriptRoot 'crear_copia_publica.py') $Destino
if ($LASTEXITCODE) { Write-Host 'Quedaron datos internos en la copia (ver arriba). No se subió nada.' -ForegroundColor Red; exit 1 }

$ErrorActionPreference = 'Continue'   # git escribe su progreso en stderr
Set-Location $Destino
if (-not (Test-Path (Join-Path $Destino '.git'))) { git init -b main | Out-Null; git remote add origin $Remoto }
git config core.longpaths true
git config core.autocrlf false
git config core.quotepath false
git config http.postBuffer 524288000
git config http.sslBackend schannel
function Subir { for ($i = 1; $i -le 4; $i++) { git push -u origin main 2>&1 | Out-Host; if ($LASTEXITCODE -eq 0) { return $true }; Write-Host "  reintento $i…" -ForegroundColor Yellow; Start-Sleep -Seconds (15 * $i) }; return $false }

Write-Host '2/2 Confirmando y subiendo por lotes…' -ForegroundColor Cyan
$lotes = @('.gitignore', '.gitattributes', 'README.md', 'COPIA_PUBLICA.md', 'REPLICAR_CON_CLAUDE.md', '_HERRAMIENTAS_REPO')
$madre = Join-Path $Destino 'PROYECTOS_PRACTICA_INI_2026'
foreach ($cat in Get-ChildItem $madre -Directory | Sort-Object Name) {
  foreach ($a in Get-ChildItem $cat.FullName -File) { $lotes += "PROYECTOS_PRACTICA_INI_2026/$($cat.Name)/$($a.Name)" }
  foreach ($p in Get-ChildItem $cat.FullName -Directory | Sort-Object Name) { $lotes += "PROYECTOS_PRACTICA_INI_2026/$($cat.Name)/$($p.Name)" }
}
$hecho = 0
foreach ($l in $lotes) {
  git add -A -- "$l" 2>$null
  git diff --cached --quiet
  if ($LASTEXITCODE -eq 0) { continue }
  if ($Pie) { git commit -q -m "$Mensaje · $l" -m $Pie } else { git commit -q -m "$Mensaje · $l" }
  if (-not (Subir)) { Write-Host "No se pudo subir el lote $l. Vuelva a ejecutar: continúa donde quedó." -ForegroundColor Red; exit 1 }
  $hecho++
  Write-Host "  subido: $l" -ForegroundColor Green
}
git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { if ($Pie) { git commit -q -m "$Mensaje · resto" -m $Pie } else { git commit -q -m "$Mensaje · resto" }; $hecho++ }
if (-not (Subir)) { Write-Host 'Quedaron cambios sin subir: vuelva a ejecutar.' -ForegroundColor Red; exit 1 }
Write-Host "Listo: $hecho lotes subidos. Copia pública: https://github.com/iniedm2026-jpg/SAULKELLYJULIAN" -ForegroundColor Green

# Sitio web (rama gh-pages): catálogo y trabajos para ver en el navegador
$web = $Destino + '_WEB'
if (-not (Test-Path (Join-Path $web '.git'))) { git fetch -q origin gh-pages; git worktree add $web gh-pages }
py -3 -I -X utf8 (Join-Path $PSScriptRoot 'catalogo\preparar_sitio.py') $Destino $web
if ($LASTEXITCODE) { Write-Host 'No se pudo armar el sitio.' -ForegroundColor Red; exit 1 }
Set-Location $web
git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
  if ($Pie) { git commit -q -m "Sitio $(Get-Date -Format 'yyyy-MM-dd HH:mm')" -m $Pie } else { git commit -q -m "Sitio $(Get-Date -Format 'yyyy-MM-dd HH:mm')" }
  git push origin gh-pages 2>&1 | Out-Host
}
Write-Host 'Sitio: https://iniedm2026-jpg.github.io/SAULKELLYJULIAN/' -ForegroundColor Green
