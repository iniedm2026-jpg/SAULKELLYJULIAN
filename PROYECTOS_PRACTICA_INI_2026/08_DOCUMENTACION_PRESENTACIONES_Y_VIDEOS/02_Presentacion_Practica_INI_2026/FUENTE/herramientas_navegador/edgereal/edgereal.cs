// edgereal.exe: maneja la ventana REAL de Edge del usuario (no las copias con depuración) con capturas de pantalla,
// teclado y ratón. Solo navega y captura; no escribe contraseñas ni elige cuentas.
// Uso (varios pasos en una llamada, se ejecutan en orden):
//   edgereal ventanas                  lista las ventanas de Edge real (hwnd, título, rectángulo)
//   edgereal frente                    trae al frente y maximiza la ventana real de Edge (la primera o la de hwnd=N)
//   edgereal "nueva:https://..."       Ctrl+T, escribe la URL y Enter
//   edgereal "ir:https://..."          Ctrl+L en la pestaña actual, escribe la URL y Enter
//   edgereal espera:3000
//   edgereal captura:ruta.png          captura la ventana completa (con barra de Edge)
//   edgereal pagina:ruta.png           captura solo la página (sin pestañas ni barra de direcciones)
//   edgereal clic:x,y                  clic en coordenadas de la PÁGINA (píxeles de la captura "pagina")
//   edgereal dobleclic:x,y | derecho:x,y | rueda:-3 (negativo = bajar) | mover:x,y
//   edgereal texto:hola                escribe texto (Unicode)
//   edgereal tecla:Enter | tecla:Ctrl+W | tecla:F5 | tecla:Esc | tecla:Tab | tecla:Shift+Tab | tecla:Ctrl+Shift+Tab ...
//   edgereal titulo                    imprime el título de la ventana (incluye el de la pestaña activa)
//   edgereal despierto:minutos         impide que el equipo se suspenda o apague la pantalla durante N minutos
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Imaging;
using System.Linq;
using System.Management;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Automation;

static class Program
{
    [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr v);
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    delegate bool EnumProc(IntPtr h, IntPtr l);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, EnumProc f, IntPtr l);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr h, uint cmd);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool BringWindowToTop(IntPtr h);
    [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr h, ref POINT p);
    [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int a, out RECT r, int size);
    [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] static extern uint SendInput(uint n, INPUT[] i, int size);
    [DllImport("kernel32.dll")] static extern uint SetThreadExecutionState(uint f);

    [StructLayout(LayoutKind.Sequential)] struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential)] struct POINT { public int X, Y; }
    [StructLayout(LayoutKind.Sequential)] struct MOUSEINPUT { public int dx, dy; public uint data, flags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] struct KEYBDINPUT { public ushort vk, scan; public uint flags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] struct UNION { [FieldOffset(0)] public MOUSEINPUT mi; [FieldOffset(0)] public KEYBDINPUT ki; }
    [StructLayout(LayoutKind.Sequential)] struct INPUT { public uint type; public UNION u; }

    static IntPtr hwnd = IntPtr.Zero;
    // "edge" (por defecto) o "firefox": navegador real cuyas ventanas se usan.
    static string nav = "edge";
    // Alto de la barra de Edge (pestañas + direcciones) en píxeles físicos; se calcula al capturar "pagina".
    static int barra = -1;

    static void Main(string[] args)
    {
        try { SetProcessDpiAwarenessContext(new IntPtr(-4)); } catch { SetProcessDPIAware(); }
        Console.OutputEncoding = Encoding.UTF8;
        foreach (var a in args)
        {
            int i = a.IndexOf(':'); string acc = i < 0 ? a : a.Substring(0, i); string arg = i < 0 ? "" : a.Substring(i + 1);
            switch (acc)
            {
                case "ventanas": foreach (var w in Ventanas()) Console.WriteLine(w.Item1 + "  " + Rect(w.Item1) + "  " + w.Item2); break;
                case "hwnd": hwnd = new IntPtr(long.Parse(arg)); break;
                case "firefox": nav = "firefox"; break;
                case "frente": Frente(); break;
                case "titulo": Console.WriteLine(Titulo(H())); break;
                case "espera": Thread.Sleep(int.Parse(arg)); break;
                case "nueva": Frente(); Teclas("Ctrl+T"); Thread.Sleep(600); Texto(arg); Thread.Sleep(200); Teclas("Enter"); Console.WriteLine("nueva pestaña: " + arg); break;
                case "ir": Frente(); Teclas("Ctrl+L"); Thread.Sleep(400); Texto(arg); Thread.Sleep(200); Teclas("Enter"); Console.WriteLine("ir: " + arg); break;
                case "captura": Frente(); Console.WriteLine("captura " + Captura(arg, false)); break;
                case "pagina": Frente(); Console.WriteLine("pagina " + Captura(arg, true)); break;
                case "clic": Frente(); Clic(arg, 0x0002, 0x0004, 1); break;
                case "dobleclic": Frente(); Clic(arg, 0x0002, 0x0004, 2); break;
                case "derecho": Frente(); Clic(arg, 0x0008, 0x0010, 1); break;
                case "mover": { Frente(); var p = APantalla(arg); SetCursorPos(p.X, p.Y); break; }
                case "rueda": Frente(); Mouse(0x0800, (uint)(int.Parse(arg) * 120)); Console.WriteLine("rueda " + arg); break;
                case "texto": Frente(); Texto(arg); Console.WriteLine("texto escrito (" + arg.Length + " caracteres)"); break;
                case "tecla": Frente(); Teclas(arg); Console.WriteLine("tecla " + arg); break;
                case "despierto":
                    {
                        int min = int.Parse(arg); var fin = DateTime.Now.AddMinutes(min);
                        Console.WriteLine("despierto hasta " + fin.ToString("HH:mm"));
                        while (DateTime.Now < fin) { SetThreadExecutionState(0x80000000 | 0x1 | 0x2); Thread.Sleep(30000); }
                        SetThreadExecutionState(0x80000000); break;
                    }
                default: Console.WriteLine("acción desconocida: " + a); Environment.Exit(2); break;
            }
        }
    }

    // PIDs de procesos msedge que pertenecen a copias con depuración (no se tocan).
    static HashSet<uint> PidsCopias()
    {
        var s = new HashSet<uint>();
        using (var q = new ManagementObjectSearcher("SELECT ProcessId, CommandLine FROM Win32_Process WHERE Name='msedge.exe' OR Name='firefox.exe'"))
            foreach (ManagementObject o in q.Get())
            {
                var cl = (o["CommandLine"] as string) ?? "";
                if (cl.IndexOf("--user-data-dir", StringComparison.OrdinalIgnoreCase) >= 0 || cl.IndexOf("--remote-debugging", StringComparison.OrdinalIgnoreCase) >= 0
                    || cl.IndexOf(" -profile ", StringComparison.OrdinalIgnoreCase) >= 0 || cl.IndexOf("-marionette", StringComparison.OrdinalIgnoreCase) >= 0)
                    s.Add((uint)o["ProcessId"]);
            }
        return s;
    }

    static List<Tuple<IntPtr, string>> Ventanas()
    {
        var copias = PidsCopias();
        string clase = nav == "firefox" ? "MozillaWindowClass" : "Chrome_WidgetWin_1";
        var edge = new HashSet<uint>(Process.GetProcessesByName(nav == "firefox" ? "firefox" : "msedge").Select(p => (uint)p.Id));
        var r = new List<Tuple<IntPtr, string>>();
        EnumWindows((h, l) =>
        {
            if (!IsWindowVisible(h) || GetWindow(h, 4) != IntPtr.Zero) return true;
            var c = new StringBuilder(256); GetClassName(h, c, 256);
            if (c.ToString() != clase) return true;
            uint pid; GetWindowThreadProcessId(h, out pid);
            if (!edge.Contains(pid) || copias.Contains(pid)) return true;
            var t = Titulo(h);
            if (t.Length == 0 || t.Contains("[InPrivate]") || t.Contains("Private Browsing") || t.Contains("Navegación privada")) return true; // nunca ventanas privadas
            r.Add(Tuple.Create(h, t)); return true;
        }, IntPtr.Zero);
        return r;
    }

    static string Titulo(IntPtr h) { var s = new StringBuilder(1024); GetWindowText(h, s, 1024); return s.ToString(); }
    static string Rect(IntPtr h) { RECT r; DwmGetWindowAttribute(h, 9, out r, Marshal.SizeOf(typeof(RECT))); return r.L + "," + r.T + " " + (r.R - r.L) + "x" + (r.B - r.T); }

    static IntPtr H()
    {
        if (hwnd != IntPtr.Zero) return hwnd;
        var v = Ventanas();
        if (v.Count == 0) { Console.WriteLine("No hay ventana de Edge real abierta."); Environment.Exit(3); }
        hwnd = v[0].Item1; return hwnd;
    }

    static void Frente()
    {
        var h = H();
        if (GetForegroundWindow() == h && !IsIconic(h)) return;
        if (IsIconic(h)) ShowWindow(h, 9);
        ShowWindow(h, 3); // maximizar
        // Truco para que Windows permita cambiar el primer plano: pulsar y soltar Alt.
        Tecla(0x12, false); Tecla(0x12, true);
        BringWindowToTop(h); SetForegroundWindow(h);
        Thread.Sleep(500);
        if (GetForegroundWindow() != h) Console.WriteLine("aviso: la ventana no quedó en primer plano");
    }

    static Rectangle Ventana()
    {
        RECT r; DwmGetWindowAttribute(H(), 9, out r, Marshal.SizeOf(typeof(RECT)));
        return new Rectangle(r.L, r.T, r.R - r.L, r.B - r.T);
    }

    static Bitmap Pantalla(Rectangle z)
    {
        var b = new Bitmap(z.Width, z.Height, PixelFormat.Format24bppRgb);
        using (var g = Graphics.FromImage(b)) g.CopyFromScreen(z.Location, Point.Empty, z.Size);
        return b;
    }

    // Detecta el alto de la barra de Edge: la página empieza debajo de la barra de direcciones.
    // Se busca la primera fila (desde arriba) a partir de la cual el color cambia respecto a la barra, usando el
    // separador de 1 px que Edge dibuja bajo la barra de herramientas. Si falla, usa 1 alto típico escalado.
    static int Barra(Bitmap b)
    {
        if (barra > 0) return barra;
        int x = b.Width / 2, mejor = -1;
        for (int y = 60; y < Math.Min(220, b.Height - 2); y++)
        {
            int dif = 0;
            for (int k = 0; k < 40; k++)
            {
                int xx = 20 + k * (b.Width - 40) / 40;
                var a = b.GetPixel(xx, y); var c = b.GetPixel(xx, y + 1);
                if (Math.Abs(a.R - c.R) + Math.Abs(a.G - c.G) + Math.Abs(a.B - c.B) > 18) dif++;
            }
            if (dif >= 34) mejor = y + 1;
        }
        barra = mejor > 0 ? mejor : (int)(84 * Escala());
        return barra;
    }

    static Rectangle Contenido()
    {
        Rectangle mejor = Rectangle.Empty;
        if (nav == "firefox") return DocumentoUIA();
        EnumChildWindows(H(), (c, l) =>
        {
            var k = new StringBuilder(256); GetClassName(c, k, 256);
            if (k.ToString() == "Chrome_RenderWidgetHostHWND" && IsWindowVisible(c))
            {
                RECT r; GetWindowRect(c, out r);
                var z = new Rectangle(r.L, r.T, r.R - r.L, r.B - r.T);
                if (z.Width * z.Height > mejor.Width * mejor.Height) mejor = z;
            }
            return true;
        }, IntPtr.Zero);
        return mejor;
    }

    // Rectángulo del documento web visible (ControlType.Document) según UI Automation.
    static Rectangle DocumentoUIA()
    {
        try
        {
            var raiz = AutomationElement.FromHandle(H());
            var docs = raiz.FindAll(TreeScope.Descendants, new PropertyCondition(AutomationElement.ControlTypeProperty, ControlType.Document));
            Rectangle mejor = Rectangle.Empty;
            foreach (AutomationElement d in docs)
            {
                var b = d.Current.BoundingRectangle;
                if (b.IsEmpty || d.Current.IsOffscreen) continue;
                var z = new Rectangle((int)b.X, (int)b.Y, (int)b.Width, (int)b.Height);
                if (z.Width * z.Height > mejor.Width * mejor.Height) mejor = z;
            }
            return mejor;
        }
        catch { return Rectangle.Empty; }
    }

    static float Escala() { using (var g = Graphics.FromHwnd(IntPtr.Zero)) return g.DpiX / 96f; }

    static string Captura(string ruta, bool soloPagina)
    {
        Thread.Sleep(300);
        var z = Ventana();
        using (var b = Pantalla(z))
        {
            if (!soloPagina) { b.Save(ruta, ImageFormat.Png); return ruta + " " + z.Width + "x" + z.Height; }
            var c = Contenido();
            Rectangle zona;
            if (c.Width > 200 && c.Height > 200) { zona = Rectangle.Intersect(new Rectangle(c.X - z.X, c.Y - z.Y, c.Width, c.Height), new Rectangle(0, 0, b.Width, b.Height)); barra = zona.Y; }
            else { int y = Barra(b); zona = new Rectangle(0, y, b.Width, b.Height - y); }
            using (var p = b.Clone(zona, b.PixelFormat)) p.Save(ruta, ImageFormat.Png);
            return ruta + " " + zona.Width + "x" + zona.Height + " (página desde y=" + zona.Y + ", x=" + zona.X + ")";
        }
    }

    // Coordenadas de la página (como en la captura "pagina") a coordenadas de pantalla.
    static Point APantalla(string xy)
    {
        var p = xy.Split(',');
        var c = Contenido();
        if (c.Width > 200 && c.Height > 200) return new Point(c.X + int.Parse(p[0]), c.Y + int.Parse(p[1]));
        var z = Ventana();
        if (barra < 0) using (var b = Pantalla(z)) Barra(b);
        return new Point(z.X + int.Parse(p[0]), z.Y + barra + int.Parse(p[1]));
    }

    static void Clic(string xy, uint abajo, uint arriba, int veces)
    {
        var p = APantalla(xy); SetCursorPos(p.X, p.Y); Thread.Sleep(120);
        for (int i = 0; i < veces; i++) { Mouse(abajo, 0); Mouse(arriba, 0); Thread.Sleep(60); }
        Console.WriteLine("clic " + xy + " -> pantalla " + p.X + "," + p.Y);
    }

    static void Mouse(uint f, uint data)
    {
        var i = new INPUT[1]; i[0].type = 0; i[0].u.mi.flags = f; i[0].u.mi.data = data;
        SendInput(1, i, Marshal.SizeOf(typeof(INPUT)));
    }

    static void Tecla(ushort vk, bool soltar)
    {
        var i = new INPUT[1]; i[0].type = 1; i[0].u.ki.vk = vk; i[0].u.ki.flags = soltar ? 2u : 0u;
        SendInput(1, i, Marshal.SizeOf(typeof(INPUT)));
    }

    static void Texto(string s)
    {
        foreach (char ch in s)
        {
            var i = new INPUT[2];
            i[0].type = 1; i[0].u.ki.scan = ch; i[0].u.ki.flags = 0x0004;
            i[1].type = 1; i[1].u.ki.scan = ch; i[1].u.ki.flags = 0x0004 | 0x0002;
            SendInput(2, i, Marshal.SizeOf(typeof(INPUT)));
            Thread.Sleep(8);
        }
    }

    static readonly Dictionary<string, ushort> VK = new Dictionary<string, ushort>(StringComparer.OrdinalIgnoreCase)
    {
        {"Ctrl",0x11},{"Shift",0x10},{"Alt",0x12},{"Enter",0x0D},{"Tab",0x09},{"Esc",0x1B},{"Space",0x20},{"Back",0x08},{"Del",0x2E},
        {"Up",0x26},{"Down",0x28},{"Left",0x25},{"Right",0x27},{"Home",0x24},{"End",0x23},{"PgUp",0x21},{"PgDn",0x22},
        {"F1",0x70},{"F2",0x71},{"F3",0x72},{"F4",0x73},{"F5",0x74},{"F6",0x75},{"F7",0x76},{"F8",0x77},{"F9",0x78},{"F10",0x79},{"F11",0x7A},{"F12",0x7B},
        {"Plus",0xBB},{"Minus",0xBD},{"0",0x30}
    };

    static void Teclas(string combo)
    {
        var partes = combo.Split('+').Select(p => p.Trim()).ToList();
        var vks = partes.Select(p => VK.ContainsKey(p) ? VK[p] : (ushort)char.ToUpperInvariant(p[0])).ToList();
        foreach (var v in vks) Tecla(v, false);
        Thread.Sleep(40);
        for (int k = vks.Count - 1; k >= 0; k--) Tecla(vks[k], true);
        Thread.Sleep(150);
    }
}
