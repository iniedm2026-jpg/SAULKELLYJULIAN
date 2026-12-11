# Servidor web local mínimo para abrir los simuladores HTML en el navegador de la PC.
# Uso: powershell -ExecutionPolicy Bypass -File servidor_local.ps1 -Carpeta <ruta del sitio> [-Puerto 8130] [-SinNavegador]
param(
  [Parameter(Mandatory = $true)][string]$Carpeta,
  [int]$Puerto = 8130,
  [switch]$SinNavegador
)
$ErrorActionPreference = 'Stop'
$raiz = (Resolve-Path -LiteralPath $Carpeta).Path.TrimEnd('\')

$tipos = @{
  '.html' = 'text/html; charset=utf-8'; '.htm' = 'text/html; charset=utf-8'
  '.js' = 'text/javascript; charset=utf-8'; '.mjs' = 'text/javascript; charset=utf-8'
  '.css' = 'text/css; charset=utf-8'; '.json' = 'application/json; charset=utf-8'
  '.glb' = 'model/gltf-binary'; '.gltf' = 'model/gltf+json'; '.bin' = 'application/octet-stream'
  '.wasm' = 'application/wasm'; '.ktx2' = 'image/ktx2'; '.hdr' = 'application/octet-stream'
  '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.jpeg' = 'image/jpeg'; '.webp' = 'image/webp'
  '.avif' = 'image/avif'; '.gif' = 'image/gif'; '.svg' = 'image/svg+xml'; '.ico' = 'image/x-icon'
  '.mp4' = 'video/mp4'; '.webm' = 'video/webm'; '.mp3' = 'audio/mpeg'; '.ogg' = 'audio/ogg'; '.wav' = 'audio/wav'
}
# Tope por respuesta parcial (videos): evita que una descarga de video bloquee al resto.
$TROZO = 4MB

$oyente = $null
for ($p = $Puerto; $p -lt $Puerto + 50; $p++) {
  $intento = New-Object System.Net.HttpListener
  $intento.Prefixes.Add("http://localhost:$p/")
  try { $intento.Start(); $oyente = $intento; $Puerto = $p; break } catch { $intento.Close() }
}
if (-not $oyente) { Write-Host 'ERROR: no hay un puerto libre entre 8130 y 8180.'; Read-Host 'Pulse Enter para salir'; exit 1 }

$url = "http://localhost:$Puerto/"
$Host.UI.RawUI.WindowTitle = "Simulador - $url"
Write-Host ''
Write-Host "  Simulador disponible en: $url"
Write-Host "  Carpeta: $raiz"
Write-Host ''
Write-Host '  NO cierre esta ventana mientras usa el simulador.'
Write-Host '  Para terminar, cierre esta ventana.'
Write-Host ''
if (-not $SinNavegador) { Start-Process $url }

while ($oyente.IsListening) {
  $ctx = $oyente.GetContext()
  $req = $ctx.Request; $res = $ctx.Response
  try {
    $rel = [Uri]::UnescapeDataString($req.Url.AbsolutePath).TrimStart('/')
    if ($rel -eq '' -or $rel.EndsWith('/')) { $rel += 'index.html' }
    $ruta = [IO.Path]::GetFullPath((Join-Path $raiz ($rel -replace '/', '\')))
    if (-not $ruta.StartsWith($raiz + '\', [StringComparison]::OrdinalIgnoreCase) -or -not [IO.File]::Exists($ruta)) {
      $res.StatusCode = 404; $res.Close(); continue
    }
    $ext = [IO.Path]::GetExtension($ruta).ToLowerInvariant()
    $res.ContentType = if ($tipos.ContainsKey($ext)) { $tipos[$ext] } else { 'application/octet-stream' }
    $res.AddHeader('Accept-Ranges', 'bytes')
    $res.AddHeader('Cache-Control', 'no-cache')
    $fs = [IO.File]::OpenRead($ruta)
    try {
      $total = $fs.Length; $ini = 0L; $fin = $total - 1
      $rango = $req.Headers['Range']
      if ($rango -and $rango -match '^bytes=(\d*)-(\d*)$') {
        if ($Matches[1] -ne '') { $ini = [int64]$Matches[1]; if ($Matches[2] -ne '') { $fin = [Math]::Min([int64]$Matches[2], $total - 1) } }
        elseif ($Matches[2] -ne '') { $ini = [Math]::Max(0, $total - [int64]$Matches[2]) }
        if ($ini -ge $total) { $res.StatusCode = 416; $res.AddHeader('Content-Range', "bytes */$total"); $res.Close(); continue }
        $fin = [Math]::Min($fin, $ini + $TROZO - 1)
        $res.StatusCode = 206
        $res.AddHeader('Content-Range', "bytes $ini-$fin/$total")
      }
      $largo = $fin - $ini + 1
      $res.ContentLength64 = $largo
      if ($req.HttpMethod -ne 'HEAD') {
        $fs.Position = $ini
        $buf = New-Object byte[] 1MB
        $queda = $largo
        while ($queda -gt 0) {
          $n = $fs.Read($buf, 0, [int][Math]::Min($buf.Length, $queda))
          if ($n -le 0) { break }
          $res.OutputStream.Write($buf, 0, $n); $queda -= $n
        }
      }
    } finally { $fs.Dispose() }
    $res.Close()
  } catch {
    try { $res.Abort() } catch { }
  }
}
