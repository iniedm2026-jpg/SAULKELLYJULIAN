# Captura la ventana principal de un proceso (por PID) desde la pantalla, trayéndola al frente. Uso: -Pid N -Salida ruta.png
param([int]$ProcId, [string]$Salida)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class V { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
 public struct R { public int L, T, Ri, B; } }
"@
[V]::SetProcessDPIAware() | Out-Null
$p = Get-Process -Id $ProcId
$h = $p.MainWindowHandle
[V]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [V]::keybd_event(0x12,0,2,[UIntPtr]::Zero)
[V]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 800
$r = New-Object V+R; [V]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.Ri - $r.L; $hh = $r.B - $r.T
$b = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($b); $g.CopyFromScreen($r.L, $r.T, 0, 0, $b.Size); $g.Dispose()
$b.Save($Salida, [System.Drawing.Imaging.ImageFormat]::Png); $b.Dispose()
"ventana '$($p.MainWindowTitle)' $($r.L),$($r.T) ${w}x${hh} -> $Salida"
