# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
param([string]$In, [string]$OutDir, [string]$Name)
New-Item -ItemType Directory -Force $OutDir | Out-Null
$p = Start-Process -FilePath "C:\Program Files\Bambu Studio\bambu-studio.exe" -ArgumentList "--outputdir `"$OutDir`" --export-3mf `"$Name`" `"$In`"" -PassThru -Wait -NoNewWindow
"exit=" + $p.ExitCode
