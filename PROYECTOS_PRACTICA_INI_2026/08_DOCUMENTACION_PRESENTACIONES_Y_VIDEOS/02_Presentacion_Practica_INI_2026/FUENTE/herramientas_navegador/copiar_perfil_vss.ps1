# Copia el perfil de Edge del usuario FABLAB (con cookies y almacenamiento local) desde una instantánea VSS,
# para poder leer los archivos que Edge tiene bloqueados mientras está abierto. Requiere administrador.
# No modifica el perfil original: solo lee de la instantánea y escribe en D:\ClaudeTemp\EdgeSesion\perfil.
param([string]$Destino = 'D:\ClaudeTemp\EdgeSesion\perfil')
$ErrorActionPreference = 'Stop'
$base = 'D:\ClaudeTemp\EdgeSesion'
Start-Transcript -Path "$base\copia.log" -Force | Out-Null
$rel = 'Users\FABLAB\AppData\Local\Microsoft\Edge\User Data'
$dst = $Destino
if (Test-Path "$dst\Default") { throw "El destino ya existe, no se sobrescribe: $dst" }
$link = "$base\sombra"
$sombra = $null
try {
  $r = (Get-WmiObject -List Win32_ShadowCopy).Create('C:\', 'ClientAccessible')
  if ($r.ReturnValue -ne 0) { throw "No se pudo crear la instantánea VSS (código $($r.ReturnValue))" }
  $sombra = Get-WmiObject Win32_ShadowCopy | Where-Object { $_.ID -eq $r.ShadowID }
  "instantánea: $($sombra.DeviceObject)"
  if (Test-Path $link) { cmd /c rmdir "$link" | Out-Null }
  cmd /c mklink /d "$link" "$($sombra.DeviceObject)\" | Out-Null
  $src = "$link\$rel"
  if (-not (Test-Path "$src\Default\Network\Cookies")) { throw "No se encontró el perfil en la instantánea: $src" }
  New-Item -ItemType Directory -Force $dst | Out-Null
  Copy-Item "$src\Local State" "$dst\Local State" -Force
  robocopy "$src\Default" "$dst\Default" /E /B /R:1 /W:1 /NFL /NDL /NJH /NP `
    /XD "Cache" "Code Cache" "GPUCache" "CacheStorage" "ScriptCache" "DawnCache" "DawnGraphiteCache" "DawnWebGPUCache" `
        "GrShaderCache" "ShaderCache" "Media Cache" "blob_storage" "Service Worker" "Sessions" "Sessions_Encrypted" `
    /XF "LOCK" "lockfile" | Select-String 'Files :|Dirs :'
  "cookies: " + (Get-Item "$dst\Default\Network\Cookies").Length + " bytes, " + (Get-Item "$dst\Default\Network\Cookies").LastWriteTime
  "OK"
} catch {
  "ERROR: $($_.Exception.Message)"
} finally {
  if (Test-Path $link) { cmd /c rmdir "$link" | Out-Null }
  if ($sombra) { $sombra.Delete(); "instantánea eliminada" }
  Stop-Transcript | Out-Null
}
