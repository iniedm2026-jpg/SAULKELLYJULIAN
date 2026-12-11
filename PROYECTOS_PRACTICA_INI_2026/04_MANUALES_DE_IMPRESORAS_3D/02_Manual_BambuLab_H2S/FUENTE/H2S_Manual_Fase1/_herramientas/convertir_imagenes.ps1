# Convierte y redimensiona las imágenes descargadas (lo invoca descargar_imagenes.js).
# Entrada: archivo JSON con [{ code, in, out, fmt: 'jpg'|'png', max, frame }].
# JPG y PNG se leen con System.Drawing. WebP y GIF (también animados) se decodifican con
# el componente de imágenes de Windows (WIC); de las animaciones se toma el fotograma
# indicado en «frame» o, si no se indica, el del medio.
param([Parameter(Mandatory = $true)][string]$Trabajos)
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName PresentationCore
$jobs = Get-Content -Raw -Encoding UTF8 $Trabajos | ConvertFrom-Json
$jpg = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), ([long]88)

function Convert-WicToPng([string]$in, $frame) {
  $fs = [System.IO.File]::OpenRead($in)
  try {
    $dec = [System.Windows.Media.Imaging.BitmapDecoder]::Create($fs, [System.Windows.Media.Imaging.BitmapCreateOptions]::IgnoreColorProfile, [System.Windows.Media.Imaging.BitmapCacheOption]::OnLoad)
    $n = $dec.Frames.Count
    $i = if ($null -ne $frame -and "$frame" -ne '') { [int]$frame } else { [int][Math]::Floor($n / 2) }
    if ($i -ge $n) { $i = $n - 1 }; if ($i -lt 0) { $i = 0 }
    $conv = New-Object System.Windows.Media.Imaging.FormatConvertedBitmap($dec.Frames[$i], [System.Windows.Media.PixelFormats]::Bgra32, $null, 0)
    $enc = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
    $enc.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create((New-Object System.Windows.Media.Imaging.WriteableBitmap($conv))))
    $tmp = $in + '.wic.png'
    $o = [System.IO.File]::Create($tmp); $enc.Save($o); $o.Close()
    return $tmp
  } finally { $fs.Close() }
}

# GIF animado: GDI+ compone cada fotograma sobre los anteriores (WIC entrega fotogramas parciales).
function Convert-GifToPng([string]$in, $frame) {
  $img = [System.Drawing.Image]::FromFile($in)
  try {
    $fd = New-Object System.Drawing.Imaging.FrameDimension $img.FrameDimensionsList[0]
    $n = $img.GetFrameCount($fd)
    $i = if ($null -ne $frame -and "$frame" -ne '') { [int]$frame } else { [int][Math]::Floor($n / 2) }
    if ($i -ge $n) { $i = $n - 1 }; if ($i -lt 0) { $i = 0 }
    $null = $img.SelectActiveFrame($fd, $i)
    $bmp = New-Object System.Drawing.Bitmap $img.Width, $img.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::White); $g.DrawImage($img, 0, 0, $img.Width, $img.Height); $g.Dispose()
    $tmp = $in + '.gdi.png'; $bmp.Save($tmp, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    return $tmp
  } finally { $img.Dispose() }
}

foreach ($j in $jobs) {
  try {
    $src = $j.in
    if ($src -match '\.gif$') { $src = Convert-GifToPng $src $j.frame }
    elseif ($src -match '\.webp$') { $src = Convert-WicToPng $src $j.frame }
    $img = [System.Drawing.Image]::FromFile($src)
    $s = [Math]::Min(1.0, [double]$j.max / [Math]::Max($img.Width, $img.Height))
    $w = [int][Math]::Round($img.Width * $s); $h = [int][Math]::Round($img.Height * $s)
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    if ($j.fmt -eq 'jpg') { $g.Clear([System.Drawing.Color]::White) }
    $g.DrawImage($img, 0, 0, $w, $h)
    $g.Dispose(); $img.Dispose()
    New-Item -ItemType Directory -Force -Path (Split-Path $j.out) | Out-Null
    if ($j.fmt -eq 'jpg') { $bmp.Save($j.out, $jpg, $ep) } else { $bmp.Save($j.out, [System.Drawing.Imaging.ImageFormat]::Png) }
    $bmp.Dispose()
    Write-Output ("OK " + $j.code + " " + $w + "x" + $h)
  } catch {
    Write-Output ("ERROR " + $j.code + " " + $_.Exception.Message)
  }
}
