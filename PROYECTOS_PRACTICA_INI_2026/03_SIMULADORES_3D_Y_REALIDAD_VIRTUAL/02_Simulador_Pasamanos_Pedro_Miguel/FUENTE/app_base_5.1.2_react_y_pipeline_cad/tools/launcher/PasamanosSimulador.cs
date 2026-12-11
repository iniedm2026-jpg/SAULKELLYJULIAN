// Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
// PasamanosSimulador.cs - lanzador autonomo del simulador (un solo .exe, sin dependencias externas).
// - Todo el sitio web (HTML, JS, CSS, GLB, datos, guia) va embebido como recursos del ensamblado.
// - Servidor HTTP minimo SOLO en 127.0.0.1 (no accesible desde la red), puerto libre elegido por el sistema.
// - Abre Microsoft Edge en modo aplicacion (o Chrome, o el navegador predeterminado).
// - Opcional (apagado por defecto): "Visor Quest por Wi-Fi". Publica el sitio en la red local por HTTPS
//   (certificado autofirmado generado en este equipo) con un PIN de acceso, para abrirlo desde el navegador
//   del Meta Quest (WebXR exige contexto seguro). Solo se activa a peticion del usuario y tras un aviso.
// Requisitos: Windows 10/11 (.NET Framework 4.8 y Edge vienen con el sistema). Compilado con csc.exe del sistema.
// Uso:  PasamanosSimulador.exe [--port N] [--no-browser] [--no-ui] [--quest] [--quest-port N] [--quest-bind IP] [--pin NNNNNN]
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Security;
using System.Net.Sockets;
using System.Reflection;
using System.Security.Authentication;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace PasamanosSimulador
{
    static class Program
    {
        static readonly Dictionary<string, byte[]> Files = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);
        static TcpListener listener;
        static int port;
        public static string Url { get { return "http://127.0.0.1:" + port + "/"; } }
        public static QuestServer Quest;
        public static Action ExitRequested;

        [STAThread]
        static int Main(string[] args)
        {
            int wanted = 0, questPort = 8443;
            bool noBrowser = false, noUi = false, quest = false;
            string questBind = null, pin = null;
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--port" && i + 1 < args.Length) wanted = int.Parse(args[++i]);
                else if (args[i] == "--no-browser") noBrowser = true;
                else if (args[i] == "--no-ui") noUi = true;
                else if (args[i] == "--quest") quest = true;
                else if (args[i] == "--quest-port" && i + 1 < args.Length) questPort = int.Parse(args[++i]);
                else if (args[i] == "--quest-bind" && i + 1 < args.Length) questBind = args[++i];
                else if (args[i] == "--pin" && i + 1 < args.Length) pin = args[++i];
            }
            LoadResources();
            // puerto preferente fijo (47850): el origen web es estable entre ejecuciones y las preferencias guardadas
            // en el navegador (calidad, VR, sonido...) se conservan. Si esta ocupado, cualquier puerto libre.
            int[] tries = wanted != 0 ? new int[] { wanted } : new int[] { 47850, 0 };
            Exception last = null;
            foreach (int pt in tries)
            {
                try
                {
                    listener = new TcpListener(IPAddress.Loopback, pt);
                    listener.Start();
                    last = null;
                    break;
                }
                catch (Exception ex) { last = ex; listener = null; }
            }
            if (listener == null)
            {
                MessageBox.Show("No se pudo iniciar el servidor local: " + (last != null ? last.Message : "?"), "Simulador Pasamanos", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
            port = ((IPEndPoint)listener.LocalEndpoint).Port;
            Thread t = new Thread(AcceptLoop);
            t.IsBackground = true;
            t.Start();
            Console.WriteLine("Simulador en " + Url);
            if (quest)
            {
                // arranque explicito por linea de comandos (el usuario lo pide con --quest)
                string err;
                Quest = QuestServer.Start(questPort, questBind, pin, out err);
                if (Quest == null) Console.WriteLine("Modo Quest no iniciado: " + err);
                else
                {
                    Console.WriteLine("Modo Quest: " + string.Join("  ", Quest.Urls.ToArray()));
                    try { File.WriteAllText(Path.Combine(AppDataDir(), "quest_url.txt"), string.Join("\r\n", Quest.Urls.ToArray())); } catch { }
                }
            }
            if (noUi)
            {
                if (!noBrowser) OpenApp(Url);
                Thread.Sleep(Timeout.Infinite);
                return 0;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            LauncherForm f = new LauncherForm();
            ExitRequested = delegate { try { f.BeginInvoke((MethodInvoker)delegate { f.Close(); }); } catch { } };
            if (!noBrowser) f.Shown += delegate { OpenApp(Url); };
            Application.Run(f);
            try { listener.Stop(); } catch { }
            if (Quest != null) Quest.Stop();
            return 0;
        }

        public static string AppDataDir()
        {
            string d = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PasamanosSimulador");
            Directory.CreateDirectory(d);
            return d;
        }

        static void LoadResources()
        {
            Assembly asm = Assembly.GetExecutingAssembly();
            foreach (string name in asm.GetManifestResourceNames())
            {
                if (!name.StartsWith("site/")) continue;
                using (Stream s = asm.GetManifestResourceStream(name))
                using (MemoryStream ms = new MemoryStream())
                {
                    s.CopyTo(ms);
                    Files["/" + name.Substring(5)] = ms.ToArray();
                }
            }
        }

        static void AcceptLoop()
        {
            while (true)
            {
                TcpClient c;
                try { c = listener.AcceptTcpClient(); }
                catch { return; }
                ThreadPool.QueueUserWorkItem(Handle, c);
            }
        }

        static string ContentType(string path)
        {
            string ext = Path.GetExtension(path).ToLowerInvariant();
            switch (ext)
            {
                case ".html": return "text/html; charset=utf-8";
                case ".js": return "application/javascript; charset=utf-8";
                case ".css": return "text/css; charset=utf-8";
                case ".json": return "application/json; charset=utf-8";
                case ".glb": return "model/gltf-binary";
                case ".png": return "image/png";
                case ".svg": return "image/svg+xml";
                case ".ico": return "image/x-icon";
                case ".md": return "text/markdown; charset=utf-8";
                default: return "application/octet-stream";
            }
        }

        static void Handle(object state)
        {
            TcpClient c = (TcpClient)state;
            try
            {
                c.NoDelay = true;
                NetworkStream ns = c.GetStream();
                ns.ReadTimeout = 15000;
                Serve(ns, null, null);
            }
            catch { }
            finally
            {
                try { c.Close(); } catch { }
            }
        }

        // atiende una peticion HTTP/1.1 sobre 'ns'. Si 'auth' no es null, exige el PIN (?k= o cookie).
        public static void Serve(Stream ns, QuestServer auth, string remote)
        {
            {
                // leer cabeceras
                MemoryStream head = new MemoryStream();
                int b, last4 = 0;
                while ((b = ns.ReadByte()) != -1)
                {
                    head.WriteByte((byte)b);
                    last4 = (last4 << 8) | b;
                    if (last4 == 0x0D0A0D0A || head.Length > 16384) break;
                }
                string req = Encoding.ASCII.GetString(head.ToArray());
                string[] lines = req.Split(new[] { "\r\n" }, StringSplitOptions.None);
                string[] first = lines[0].Split(' ');
                if (first.Length < 2) return;
                string method = first[0];
                string path = first[1];
                string query = "";
                int q = path.IndexOf('?');
                if (q >= 0) { query = path.Substring(q + 1); path = path.Substring(0, q); }
                path = Uri.UnescapeDataString(path);
                if (path == "/") path = "/index.html";
                string extra = "";
                if (auth != null)
                {
                    string cookie = "";
                    foreach (string l in lines)
                        if (l.StartsWith("Cookie:", StringComparison.OrdinalIgnoreCase)) cookie = l.Substring(7);
                    int r = auth.Check(remote, query, cookie);
                    if (r < 0)
                    {
                        byte[] deny = Encoding.UTF8.GetBytes(r == -2
                            ? "Acceso bloqueado: demasiados intentos con PIN incorrecto desde este equipo."
                            : "Acceso restringido. Abre la direccion completa que muestra el lanzador (incluye ?k=PIN).");
                        string dh = "HTTP/1.1 403 Forbidden\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: " + deny.Length + "\r\nConnection: close\r\n\r\n";
                        byte[] dhb = Encoding.ASCII.GetBytes(dh);
                        ns.Write(dhb, 0, dhb.Length);
                        ns.Write(deny, 0, deny.Length);
                        ns.Flush();
                        return;
                    }
                    if (r == 1) extra = "Set-Cookie: pasamanos_k=" + auth.Pin + "; Path=/; Secure; HttpOnly; SameSite=Strict\r\n";
                    extra += "Referrer-Policy: no-referrer\r\n";
                }
                byte[] body;
                string status = "200 OK";
                string ctype;
                // SALIR desde el menu principal del simulador (solo servidor local, nunca desde la red)
                if (path == "/__salir" && method == "POST" && auth == null)
                {
                    byte[] ok = Encoding.ASCII.GetBytes("HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n");
                    ns.Write(ok, 0, ok.Length);
                    ns.Flush();
                    if (ExitRequested != null) ExitRequested();
                    return;
                }
                if (Files.TryGetValue(path, out body)) ctype = ContentType(path);
                else
                {
                    status = "404 Not Found";
                    body = Encoding.UTF8.GetBytes("No encontrado: " + path);
                    ctype = "text/plain; charset=utf-8";
                }
                string hdr = "HTTP/1.1 " + status + "\r\nContent-Type: " + ctype + "\r\nContent-Length: " + body.Length +
                             "\r\nCache-Control: no-cache\r\nX-Content-Type-Options: nosniff\r\n" + extra + "Connection: close\r\n\r\n";
                byte[] hb = Encoding.ASCII.GetBytes(hdr);
                ns.Write(hb, 0, hb.Length);
                if (method != "HEAD") ns.Write(body, 0, body.Length);
                ns.Flush();
            }
        }

        static string FindBrowser(out bool isChromium)
        {
            isChromium = true;
            string pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            string pf86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);
            string la = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string[] cands = {
                Path.Combine(pf86, @"Microsoft\Edge\Application\msedge.exe"),
                Path.Combine(pf, @"Microsoft\Edge\Application\msedge.exe"),
                Path.Combine(pf, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(pf86, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(la, @"Google\Chrome\Application\chrome.exe"),
            };
            foreach (string p in cands) if (File.Exists(p)) return p;
            isChromium = false;
            return null;
        }

        public static void OpenApp(string url)
        {
            try
            {
                bool chromium;
                string exe = FindBrowser(out chromium);
                if (exe != null)
                {
                    string profile = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PasamanosSimulador", "navegador");
                    Directory.CreateDirectory(profile);
                    string a = "--app=\"" + url + "\" --user-data-dir=\"" + profile + "\" --no-first-run --no-default-browser-check --start-maximized";
                    Process.Start(new ProcessStartInfo(exe, a) { UseShellExecute = false });
                    return;
                }
                Process.Start(url);
            }
            catch (Exception ex)
            {
                MessageBox.Show("No se pudo abrir el navegador. Abre manualmente: " + url + "\n\n" + ex.Message, "Simulador Pasamanos");
            }
        }

        public static void OpenInBrowser(string url)
        {
            try { Process.Start(url); } catch { OpenApp(url); }
        }
    }

    class LauncherForm : Form
    {
        public LauncherForm()
        {
            Text = "Simulador Pasamanos";
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(440, 262);
            BackColor = Color.FromArgb(24, 34, 46);
            ForeColor = Color.FromArgb(230, 237, 243);
            Font = new Font("Segoe UI", 9.5f);
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            Label title = new Label { Text = "Simulador del pasamanos", Font = new Font("Segoe UI", 14f, FontStyle.Bold), AutoSize = true, Location = new Point(18, 14) };
            Label sub = new Label { Text = "PasamanoMoves Assem BP V5 · modelo original de Inventor", ForeColor = Color.FromArgb(159, 176, 193), AutoSize = true, Location = new Point(20, 46) };
            Label url = new Label { Text = "En ejecución (solo este equipo): " + Program.Url, AutoSize = true, Location = new Point(20, 76) };
            Button open = MakeButton("Abrir simulador", 20, 110, Color.FromArgb(23, 97, 58));
            open.Click += delegate { Program.OpenApp(Program.Url); };
            Button guide = MakeButton("Guía de uso", 160, 110, Color.FromArgb(36, 52, 70));
            guide.Click += delegate { Program.OpenInBrowser(Program.Url + "guia.html"); };
            Button copy = MakeButton("Copiar dirección", 300, 110, Color.FromArgb(36, 52, 70));
            copy.Click += delegate { try { Clipboard.SetText(Program.Url); } catch { } };
            Button quest = MakeButton("Visor Quest por Wi-Fi...", 20, 154, Color.FromArgb(59, 42, 92));
            quest.Size = new Size(262, 34);
            quest.Click += delegate { QuestForm.ShowFor(this); };
            Button exit = MakeButton("Salir", 300, 154, Color.FromArgb(122, 31, 28));
            exit.Click += delegate { Close(); };
            Label note = new Label { Text = "VR con Quest Link / Air Link: abre el simulador y pulsa el botón VR.\nCierra esta ventana para terminar. Uso interno ACP.", ForeColor = Color.FromArgb(159, 176, 193), AutoSize = true, Location = new Point(20, 204) };
            Controls.AddRange(new Control[] { title, sub, url, open, guide, copy, quest, exit, note });
        }

        public static Button MakeButton(string text, int x, int y, Color bg)
        {
            Button b = new Button { Text = text, Location = new Point(x, y), Size = new Size(122, 34), FlatStyle = FlatStyle.Flat, BackColor = bg, ForeColor = Color.White };
            b.FlatAppearance.BorderColor = Color.FromArgb(90, 120, 150);
            return b;
        }
    }

    // ------------------------------------------------------------------ modo "Visor Quest por Wi-Fi"
    public class QuestServer
    {
        public string Pin;
        public int Port;
        public List<string> Urls = new List<string>();
        TcpListener l;
        X509Certificate2 cert;
        readonly Dictionary<string, int> fails = new Dictionary<string, int>();

        public static List<string> LanAddresses()
        {
            List<string> r = new List<string>();
            try
            {
                foreach (NetworkInterface ni in NetworkInterface.GetAllNetworkInterfaces())
                {
                    if (ni.OperationalStatus != OperationalStatus.Up) continue;
                    if (ni.NetworkInterfaceType == NetworkInterfaceType.Loopback || ni.NetworkInterfaceType == NetworkInterfaceType.Tunnel) continue;
                    IPInterfaceProperties p = ni.GetIPProperties();
                    bool gw = p.GatewayAddresses.Count > 0;
                    foreach (UnicastIPAddressInformation a in p.UnicastAddresses)
                    {
                        if (a.Address.AddressFamily != AddressFamily.InterNetwork) continue;
                        string ip = a.Address.ToString();
                        if (ip.StartsWith("169.254.")) continue;
                        if (gw) r.Insert(0, ip); else r.Add(ip);
                    }
                }
            }
            catch { }
            return r;
        }

        public static QuestServer Start(int port, string bind, string pin, out string error)
        {
            error = null;
            QuestServer q = new QuestServer();
            try
            {
                List<string> ips = LanAddresses();
                if (bind != null) { ips.Remove(bind); ips.Insert(0, bind); }
                if (ips.Count == 0) { error = "no hay ninguna red local activa"; return null; }
                q.cert = LoadOrCreateCert(ips);
                q.Pin = pin ?? RandomPin();
                IPAddress addr = bind != null ? IPAddress.Parse(bind) : IPAddress.Any;
                try { q.l = new TcpListener(addr, port); q.l.Start(); }
                catch { q.l = new TcpListener(addr, 0); q.l.Start(); }
                q.Port = ((IPEndPoint)q.l.LocalEndpoint).Port;
                List<string> shown = bind != null ? new List<string> { bind } : ips;
                foreach (string ip in shown) q.Urls.Add("https://" + ip + ":" + q.Port + "/?k=" + q.Pin);
                Thread t = new Thread(q.Loop);
                t.IsBackground = true;
                t.Start();
                return q;
            }
            catch (Exception ex)
            {
                error = ex.Message;
                return null;
            }
        }

        public void Stop()
        {
            try { l.Stop(); } catch { }
        }

        static string RandomPin()
        {
            byte[] b = new byte[4];
            using (RNGCryptoServiceProvider rng = new RNGCryptoServiceProvider()) rng.GetBytes(b);
            return (BitConverter.ToUInt32(b, 0) % 900000 + 100000).ToString();
        }

        // certificado autofirmado propio de este equipo (se reutiliza para que el visor recuerde la excepcion)
        static X509Certificate2 LoadOrCreateCert(List<string> ips)
        {
            string dir = Program.AppDataDir();
            string pfx = Path.Combine(dir, "quest_cert.pfx");
            string ipsFile = Path.Combine(dir, "quest_cert_ips.txt");
            string pwdFile = Path.Combine(dir, "quest_cert.key");
            try
            {
                if (File.Exists(pfx) && File.Exists(ipsFile) && File.Exists(pwdFile))
                {
                    List<string> have = new List<string>(File.ReadAllText(ipsFile).Split(','));
                    bool ok = true;
                    foreach (string ip in ips) if (!have.Contains(ip)) ok = false;
                    X509Certificate2 c = new X509Certificate2(pfx, File.ReadAllText(pwdFile), X509KeyStorageFlags.UserKeySet);
                    if (ok && c.NotAfter > DateTime.Now.AddDays(7) && c.HasPrivateKey) return c;
                }
            }
            catch { }
            using (RSACryptoServiceProvider rsa = new RSACryptoServiceProvider(2048))
            {
                CertificateRequest req = new CertificateRequest("CN=Simulador Pasamanos (equipo local)", rsa, HashAlgorithmName.SHA256, RSASignaturePadding.Pkcs1);
                SubjectAlternativeNameBuilder san = new SubjectAlternativeNameBuilder();
                san.AddDnsName("localhost");
                foreach (string ip in ips) san.AddIpAddress(IPAddress.Parse(ip));
                req.CertificateExtensions.Add(san.Build());
                req.CertificateExtensions.Add(new X509BasicConstraintsExtension(false, false, 0, false));
                req.CertificateExtensions.Add(new X509KeyUsageExtension(X509KeyUsageFlags.DigitalSignature | X509KeyUsageFlags.KeyEncipherment, false));
                req.CertificateExtensions.Add(new X509EnhancedKeyUsageExtension(new OidCollection { new Oid("1.3.6.1.5.5.7.3.1") }, false));
                using (X509Certificate2 tmp = req.CreateSelfSigned(DateTimeOffset.Now.AddDays(-1), DateTimeOffset.Now.AddYears(1)))
                {
                    byte[] rnd = new byte[18];
                    using (RNGCryptoServiceProvider rng = new RNGCryptoServiceProvider()) rng.GetBytes(rnd);
                    string pwd = Convert.ToBase64String(rnd);
                    byte[] data = tmp.Export(X509ContentType.Pfx, pwd);
                    try
                    {
                        File.WriteAllBytes(pfx, data);
                        File.WriteAllText(pwdFile, pwd);
                        File.WriteAllText(ipsFile, string.Join(",", ips.ToArray()));
                    }
                    catch { }
                    return new X509Certificate2(data, pwd, X509KeyStorageFlags.UserKeySet);
                }
            }
        }

        // 1 = PIN correcto en la URL (se entrega cookie), 0 = cookie valida, -1 = sin acceso, -2 = bloqueado
        public int Check(string remote, string query, string cookie)
        {
            lock (fails)
            {
                int n;
                if (remote != null && fails.TryGetValue(remote, out n) && n >= 10) return -2;
                if (cookie != null && cookie.Contains("pasamanos_k=" + Pin)) return 0;
                foreach (string kv in query.Split('&'))
                    if (kv == "k=" + Pin) return 1;
                if (query.Contains("k=") && remote != null)
                {
                    fails.TryGetValue(remote, out n);
                    fails[remote] = n + 1;
                }
                return -1;
            }
        }

        void Loop()
        {
            while (true)
            {
                TcpClient c;
                try { c = l.AcceptTcpClient(); }
                catch { return; }
                ThreadPool.QueueUserWorkItem(HandleTls, c);
            }
        }

        void HandleTls(object state)
        {
            TcpClient c = (TcpClient)state;
            try
            {
                c.NoDelay = true;
                string remote = ((IPEndPoint)c.Client.RemoteEndPoint).Address.ToString();
                NetworkStream ns = c.GetStream();
                ns.ReadTimeout = 15000;
                using (SslStream ssl = new SslStream(ns, false))
                {
                    ssl.AuthenticateAsServer(cert, false, SslProtocols.Tls12, false);
                    Program.Serve(ssl, this, remote);
                }
            }
            catch { }
            finally
            {
                try { c.Close(); } catch { }
            }
        }
    }

    class QuestForm : Form
    {
        static QuestForm open;

        public static void ShowFor(IWin32Window owner)
        {
            if (Program.Quest == null)
            {
                DialogResult r = MessageBox.Show(owner,
                    "Este modo publica el simulador en la RED LOCAL (Wi-Fi) mediante HTTPS para abrirlo desde el navegador del visor Meta Quest.\n\n" +
                    "- El contenido es de uso interno ACP: actívalo solo en una red de confianza de la ACP y deténlo al terminar.\n" +
                    "- El acceso exige un PIN que verás en la siguiente ventana.\n" +
                    "- El certificado es local y autofirmado: el visor mostrará un aviso de conexión no privada.\n" +
                    "- Si Windows pregunta por el Firewall, permite solo redes privadas. Si tu equipo no lo permite, consulta con TI; no intentes saltarte la política.\n\n" +
                    "Si usas Quest Link o Air Link (visor conectado al PC) NO necesitas este modo.\n\n¿Activar el modo Visor Quest por Wi-Fi?",
                    "Visor Quest por Wi-Fi", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2);
                if (r != DialogResult.Yes) return;
                string err;
                Program.Quest = QuestServer.Start(8443, null, null, out err);
                if (Program.Quest == null)
                {
                    MessageBox.Show(owner, "No se pudo activar el modo Quest: " + err, "Visor Quest por Wi-Fi", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }
            }
            if (open == null || open.IsDisposed) open = new QuestForm();
            open.Show(owner);
            open.Activate();
        }

        QuestForm()
        {
            Text = "Visor Quest por Wi-Fi";
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            MinimizeBox = false;
            StartPosition = FormStartPosition.CenterParent;
            ClientSize = new Size(580, 376);
            BackColor = Color.FromArgb(24, 34, 46);
            ForeColor = Color.FromArgb(230, 237, 243);
            Font = new Font("Segoe UI", 9.5f);
            QuestServer q = Program.Quest;
            Label t1 = new Label { Text = "Escribe esta dirección en el Navegador del Quest:", AutoSize = true, Location = new Point(18, 16) };
            TextBox u = new TextBox { Text = q.Urls[0], ReadOnly = true, Font = new Font("Consolas", 15f, FontStyle.Bold), Location = new Point(18, 42), Width = 544, BackColor = Color.FromArgb(16, 27, 39), ForeColor = Color.FromArgb(255, 204, 51), BorderStyle = BorderStyle.FixedSingle };
            string others = q.Urls.Count > 1 ? "     Otras redes de este PC: " + string.Join("  ", q.Urls.GetRange(1, Math.Min(2, q.Urls.Count - 1)).ToArray()) : "";
            Label pin = new Label { Text = "PIN de acceso: " + q.Pin + others, AutoSize = true, Location = new Point(18, 84), ForeColor = Color.FromArgb(159, 176, 193) };
            Label steps = new Label
            {
                Text = "1. El Quest y este PC deben estar en la misma red Wi-Fi.\n" +
                       "2. En el Quest abre el Navegador y escribe la dirección (con https:// y ?k=PIN).\n" +
                       "3. Aviso \"La conexión no es privada\": pulsa Avanzado y luego Continuar\n" +
                       "    (es el certificado local de este equipo).\n" +
                       "4. Espera a que cargue la máquina y pulsa el botón VR.\n" +
                       "5. Botón X: menú · stick izquierdo: caminar · stick derecho: girar · gatillo: seleccionar.\n\n" +
                       "Rendimiento: en el visor autónomo usa CALIDAD BAJA o MEDIA. Con Quest Link / Air Link\n" +
                       "el PC hace el trabajo gráfico (recomendado para el modelo completo).",
                AutoSize = true,
                Location = new Point(18, 112)
            };
            Button copy = LauncherForm.MakeButton("Copiar dirección", 18, 322, Color.FromArgb(36, 52, 70));
            copy.Size = new Size(170, 36);
            copy.Click += delegate { try { Clipboard.SetText(q.Urls[0]); } catch { } };
            Button hide = LauncherForm.MakeButton("Ocultar", 205, 322, Color.FromArgb(36, 52, 70));
            hide.Size = new Size(170, 36);
            hide.Click += delegate { Hide(); };
            Button stop = LauncherForm.MakeButton("Detener modo Wi-Fi", 392, 322, Color.FromArgb(122, 31, 28));
            stop.Size = new Size(170, 36);
            stop.Click += delegate
            {
                if (Program.Quest != null) Program.Quest.Stop();
                Program.Quest = null;
                Close();
            };
            Controls.AddRange(new Control[] { t1, u, pin, steps, copy, hide, stop });
        }
    }
}
