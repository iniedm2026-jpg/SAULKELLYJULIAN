# Espera a que el usuario cierre su Edge, copia el perfil (con cookies, sin sesiones/pestaÃ±as) y abre la copia con depuraciÃ³n en la app.
$src = "$env:LOCALAPPDATA\Microsoft\Edge\User Data"
$dst = "D:\ClaudeTemp\Entregables\manual\perfil_edge"
$url = "https://make.powerapps.com/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/canvas/?action=edit&app-id=%2Fproviders%2FMicrosoft.PowerApps%2Fapps%2Fde1315a7-d3c1-4c5d-9a23-28e31de2af5c"
$fin = (Get-Date).AddMinutes(20)
while ((Get-Date) -lt $fin) {
  $n = (Get-CimInstance Win32_Process -Filter "Name='msedge.exe'" | Where-Object { $_.CommandLine -notmatch 'perfil_edge' } | Measure-Object).Count
  if ($n -eq 0) { break }
  Start-Sleep -Seconds 2
}
if ($n -ne 0) { "TIEMPO AGOTADO: Edge sigue abierto ($n procesos)"; exit 1 }
"Edge cerrado: " + (Get-Date -Format HH:mm:ss)
Start-Sleep -Seconds 2
Remove-Item -Recurse -Force "$dst\Default\Sessions", "$dst\Default\Sessions_Encrypted" -ErrorAction SilentlyContinue
Copy-Item "$src\Local State" "$dst\Local State" -Force
robocopy "$src\Default" "$dst\Default" /E /R:2 /W:1 /NFL /NDL /NJH /NP /XD "Cache" "Code Cache" "GPUCache" "CacheStorage" "ScriptCache" "DawnCache" "DawnGraphiteCache" "DawnWebGPUCache" "GrShaderCache" "ShaderCache" "Media Cache" "blob_storage" "Service Worker" "Sessions" "Sessions_Encrypted" | Select-String 'Files :'
"cookies: " + ((Get-Item "$dst\Default\Network\Cookies" -ErrorAction SilentlyContinue).Length) + " bytes"
"copia lista: " + (Get-Date -Format HH:mm:ss) + " (ya puede abrir su Edge)"
Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -ArgumentList @("--remote-debugging-port=9222", "--user-data-dir=$dst", "--profile-directory=Default", "--no-first-run", "--no-default-browser-check", "--disable-session-crashed-bubble", "--window-size=1920,1080", $url)
Start-Sleep -Seconds 25
try { ((Invoke-WebRequest -UseBasicParsing http://127.0.0.1:9222/json/list -TimeoutSec 5).Content | ConvertFrom-Json) | Where-Object { $_.type -eq 'page' } | ForEach-Object { "pestaÃ±a: " + $_.url.Substring(0, [Math]::Min(120, $_.url.Length)) } } catch { "ERR: $($_.Exception.Message)" }

