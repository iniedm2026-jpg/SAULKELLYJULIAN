# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Lamina un 3MF con el CLI de Bambu Studio SOLO para validacion (el G-code no es entregable).
param([string]$In, [string]$OutDir)
Remove-Item -Recurse -Force $OutDir -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $OutDir | Out-Null
$t0 = Get-Date
$p = Start-Process -FilePath "C:\Program Files\Bambu Studio\bambu-studio.exe" -ArgumentList "--slice 1 --outputdir `"$OutDir`" `"$In`"" -PassThru -Wait -NoNewWindow
"exit=" + $p.ExitCode + " secs=" + [int]((Get-Date) - $t0).TotalSeconds
