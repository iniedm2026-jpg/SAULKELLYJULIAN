# Espera a que el usuario cierre su Edge, copia el perfil (con cookies, sin sesiones/pestañas) y abre la copia con depuración en la app.
$src = "$env:LOCALAPPDATA\Microsoft\Edge\User Data"
$dst = "D:\ClaudeTemp\Entregables\manual\perfil_edge"
$url = "https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/3d28b61a-4e7b-4830-a461-8f3e474c3913?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef"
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
Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -ArgumentList @("--remote-debugging-port=9222", "--user-data-dir=$dst", "--profile-directory=Default", "--no-first-run", "--no-default-browser-check", "--disable-session-crashed-bubble", "--window-size=1600,1000", $url)
Start-Sleep -Seconds 25
try { ((Invoke-WebRequest -UseBasicParsing http://127.0.0.1:9222/json/list -TimeoutSec 5).Content | ConvertFrom-Json) | Where-Object { $_.type -eq 'page' } | ForEach-Object { "pestaña: " + $_.url.Substring(0, [Math]::Min(120, $_.url.Length)) } } catch { "ERR: $($_.Exception.Message)" }
