param(
    [string]$Entrada = "",
    [string]$Salida = "",
    [string]$Idioma = "es-MX",
    [string]$Servidor = ""
)
# Reconocimiento de texto con el motor OCR integrado en Windows 10/11 (Windows.Media.Ocr).
# Entrada: archivo JSON con una lista de rutas de imagen. Salida: JSON con líneas y cajas en píxeles.
# Con -Servidor <carpeta> el proceso queda abierto y atiende pedidos: lee de la entrada estándar un número N por línea,
# lee <carpeta>\N.json, escribe <carpeta>\N.salida.json y responde N en la salida estándar. Termina con «FIN» o al
# cerrarse la entrada. Así PowerShell y el motor se cargan una sola vez (arrancar PowerShell tarda varios segundos).
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Foundation, ContentType = WindowsRuntime]

$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1"
    })[0]

function Esperar($operacion, [type]$tipo) {
    $tarea = $asTask.MakeGenericMethod($tipo).Invoke($null, @($operacion))
    $tarea.Wait(-1) | Out-Null
    return $tarea.Result
}

$motor = $null
try {
    $lang = New-Object Windows.Globalization.Language($Idioma)
    if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($lang)) {
        $motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
    }
} catch { }
if ($null -eq $motor) { $motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }

function Procesar([string]$archivoEntrada, [string]$archivoSalida) {
    $rutas = Get-Content -LiteralPath $archivoEntrada -Raw -Encoding UTF8 | ConvertFrom-Json
    $resultado = @()
    foreach ($ruta in $rutas) {
        $lineas = @()
        $errorTexto = ""
        $flujo = $null
        $mapa = $null
        try {
            $archivo = Esperar ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ruta)) ([Windows.Storage.StorageFile])
            $flujo = Esperar ($archivo.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
            $decodificador = Esperar ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($flujo)) ([Windows.Graphics.Imaging.BitmapDecoder])
            $mapa = Esperar ($decodificador.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
            $ocr = Esperar ($motor.RecognizeAsync($mapa)) ([Windows.Media.Ocr.OcrResult])
            foreach ($linea in $ocr.Lines) {
                $palabras = @()
                foreach ($p in $linea.Words) {
                    $r = $p.BoundingRect
                    $palabras += [ordered]@{ t = $p.Text; x = [int]$r.X; y = [int]$r.Y; w = [int]$r.Width; h = [int]$r.Height }
                }
                $lineas += [ordered]@{ texto = $linea.Text; palabras = $palabras }
            }
        } catch {
            $errorTexto = $_.Exception.Message
        } finally {
            # en un proceso que queda abierto, cada imagen se libera al terminar (un ARCH E son cientos de MB)
            if ($null -ne $mapa) { $mapa.Dispose() }
            if ($null -ne $flujo) { $flujo.Dispose() }
        }
        $resultado += [ordered]@{ ruta = $ruta; lineas = $lineas; error = $errorTexto }
    }
    $json = ConvertTo-Json -InputObject @($resultado) -Depth 6 -Compress
    [System.IO.File]::WriteAllText($archivoSalida, $json, (New-Object System.Text.UTF8Encoding($false)))
}

if ($Servidor) {
    while ($true) {
        $pedido = [Console]::In.ReadLine()
        if ($null -eq $pedido -or $pedido.Trim() -eq "FIN") { break }
        $pedido = $pedido.Trim()
        if (-not $pedido) { continue }
        try {
            Procesar (Join-Path $Servidor "$pedido.json") (Join-Path $Servidor "$pedido.salida.json")
        } catch {
            $falla = @(@{ ruta = ""; lineas = @(); error = $_.Exception.Message })
            [System.IO.File]::WriteAllText((Join-Path $Servidor "$pedido.salida.json"),
                (ConvertTo-Json -InputObject $falla -Depth 4 -Compress), (New-Object System.Text.UTF8Encoding($false)))
        }
        [System.GC]::Collect()
        [Console]::Out.WriteLine($pedido)
        [Console]::Out.Flush()
    }
} else {
    Procesar $Entrada $Salida
}
