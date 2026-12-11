// AssetServer.java - servidor HTTP minimo que entrega el simulador web empaquetado dentro de la app.
// Escucha SOLO en 127.0.0.1 (no es accesible desde la red). El navegador del visor trata http://localhost
// como contexto seguro, requisito de WebXR, por lo que la realidad virtual funciona sin Internet ni PC.
// Codigo Java puro (sin clases de Android) para poder probarlo tambien en el PC (DesktopServe).
//  - Peticiones parciales (Range): los videos de referencia se reproducen y se adelantan por partes, sin cargar
//    el archivo completo en memoria.
//  - Los archivos guardados sin comprimir en el paquete (videos, fotos, modelo) se leen en flujo; los demas se
//    leen una vez y los menores de 24 MB se conservan en memoria.
package local.pasamanos.simulador;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class AssetServer {
    public static final int PORT = 8765;
    private static final int CACHE_MAX = 24 * 1024 * 1024;

    /** Origen de los archivos del sitio (assets de la app en Android, el propio .apk en el PC). */
    public interface Source {
        InputStream open(String path) throws IOException;

        /** Tamano en bytes si se conoce sin leer el archivo (guardado sin comprimir); -1 si no. */
        default long length(String path) {
            return -1;
        }
    }

    private final Source source;
    private final Map<String, byte[]> cache = new ConcurrentHashMap<>();
    private ServerSocket server;
    private ExecutorService pool;
    private volatile boolean running;

    public AssetServer(Source source) {
        this.source = source;
    }

    public boolean isRunning() {
        return running;
    }

    /** Arranca el servidor; devuelve false si el puerto ya esta ocupado (p. ej., otra instancia activa). */
    public synchronized boolean start() {
        if (running) return true;
        try {
            server = new ServerSocket(PORT, 64, InetAddress.getByName("127.0.0.1"));
        } catch (IOException e) {
            return false;
        }
        running = true;
        pool = Executors.newFixedThreadPool(8);
        Thread t = new Thread(new Runnable() {
            public void run() {
                acceptLoop();
            }
        }, "pasamanos-http");
        t.setDaemon(true);
        t.start();
        return true;
    }

    public synchronized void stop() {
        running = false;
        try {
            if (server != null) server.close();
        } catch (IOException ignored) {
        }
        if (pool != null) pool.shutdownNow();
    }

    private void acceptLoop() {
        while (running) {
            final Socket s;
            try {
                s = server.accept();
            } catch (IOException e) {
                return;
            }
            pool.execute(new Runnable() {
                public void run() {
                    handle(s);
                }
            });
        }
    }

    static String contentType(String path) {
        String p = path.toLowerCase(Locale.ROOT);
        if (p.endsWith(".html")) return "text/html; charset=utf-8";
        if (p.endsWith(".js") || p.endsWith(".mjs")) return "application/javascript; charset=utf-8";
        if (p.endsWith(".css")) return "text/css; charset=utf-8";
        if (p.endsWith(".json")) return "application/json; charset=utf-8";
        if (p.endsWith(".glb")) return "model/gltf-binary";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg") || p.endsWith(".jpeg")) return "image/jpeg";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".svg")) return "image/svg+xml";
        if (p.endsWith(".ico")) return "image/x-icon";
        if (p.endsWith(".mp4") || p.endsWith(".m4v")) return "video/mp4";
        if (p.endsWith(".webm")) return "video/webm";
        if (p.endsWith(".wasm")) return "application/wasm";
        if (p.endsWith(".md")) return "text/markdown; charset=utf-8";
        if (p.endsWith(".txt")) return "text/plain; charset=utf-8";
        return "application/octet-stream";
    }

    private byte[] load(String path) {
        byte[] b = cache.get(path);
        if (b != null) return b;
        try (InputStream in = source.open(path)) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
            b = bo.toByteArray();
            if (b.length <= CACHE_MAX) cache.put(path, b);
            return b;
        } catch (IOException e) {
            return null;
        }
    }

    /** Intervalo de la cabecera Range (uno solo): null si no hay; {-1,-1} si no se puede satisfacer. */
    static long[] range(String req, long total) {
        String low = req.toLowerCase(Locale.ROOT);
        int i = low.indexOf("\r\nrange:");
        if (i < 0 || total <= 0) return null;
        int e = low.indexOf("\r\n", i + 2);
        String v = low.substring(i + 8, e < 0 ? low.length() : e).trim();
        if (!v.startsWith("bytes=") || v.indexOf(',') >= 0) return null;
        v = v.substring(6).trim();
        int dash = v.indexOf('-');
        if (dash < 0) return null;
        try {
            long start, end;
            if (dash == 0) { // ultimos N bytes
                long n = Long.parseLong(v.substring(1).trim());
                start = Math.max(0, total - n);
                end = total - 1;
            } else {
                start = Long.parseLong(v.substring(0, dash).trim());
                String b = v.substring(dash + 1).trim();
                end = b.isEmpty() ? total - 1 : Math.min(total - 1, Long.parseLong(b));
            }
            if (start > end || start >= total) return new long[] { -1, -1 };
            return new long[] { start, end };
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private static void skipFully(InputStream in, long n) throws IOException {
        byte[] tmp = null;
        while (n > 0) {
            long k = in.skip(n);
            if (k <= 0) { // algunos flujos no saltan: se lee y se descarta
                if (tmp == null) tmp = new byte[65536];
                int r = in.read(tmp, 0, (int) Math.min(tmp.length, n));
                if (r < 0) throw new IOException("fin de archivo");
                k = r;
            }
            n -= k;
        }
    }

    private void handle(Socket s) {
        try {
            s.setSoTimeout(15000);
            s.setTcpNoDelay(true);
            InputStream in = s.getInputStream();
            ByteArrayOutputStream head = new ByteArrayOutputStream();
            int b, last4 = 0;
            while ((b = in.read()) != -1) {
                head.write(b);
                last4 = (last4 << 8) | b;
                if (last4 == 0x0D0A0D0A || head.size() > 16384) break;
            }
            String req = new String(head.toByteArray(), StandardCharsets.ISO_8859_1);
            String[] first = req.split("\r\n", 2)[0].split(" ");
            if (first.length < 2) return;
            String method = first[0];
            String path = first[1];
            int q = path.indexOf('?');
            if (q >= 0) path = path.substring(0, q);
            path = URLDecoder.decode(path, "UTF-8");
            if (path.equals("/")) path = "/index.html";
            if (path.contains("..")) path = "/__invalido__";
            String rel = path.substring(1);
            String ctype = contentType(path);
            OutputStream out = s.getOutputStream();
            boolean body = !method.equals("HEAD");
            long size = cache.containsKey(rel) ? -1 : source.length(rel);
            if (size >= 0) {
                // archivo sin comprimir en el paquete: lectura en flujo, con intervalos
                long[] r = range(req, size);
                if (r != null && r[0] < 0) {
                    reply(out, "416 Range Not Satisfiable", "text/plain", 0, "Content-Range: bytes */" + size + "\r\n");
                    out.flush();
                    return;
                }
                long start = r == null ? 0 : r[0];
                long end = r == null ? size - 1 : r[1];
                long n = Math.max(0, end - start + 1);
                reply(out, r == null ? "200 OK" : "206 Partial Content", ctype, n, r == null ? "" : "Content-Range: bytes " + start + "-" + end + "/" + size + "\r\n");
                if (body && n > 0) {
                    try (InputStream src = source.open(rel)) {
                        skipFully(src, start);
                        byte[] buf = new byte[65536];
                        long left = n;
                        while (left > 0) {
                            int k = src.read(buf, 0, (int) Math.min(buf.length, left));
                            if (k < 0) break;
                            out.write(buf, 0, k);
                            left -= k;
                        }
                    }
                }
                out.flush();
                return;
            }
            byte[] data = load(rel);
            if (data == null) {
                byte[] msg = ("No encontrado: " + path).getBytes(StandardCharsets.UTF_8);
                reply(out, "404 Not Found", "text/plain; charset=utf-8", msg.length, "");
                if (body) out.write(msg);
                out.flush();
                return;
            }
            long[] r = range(req, data.length);
            if (r != null && r[0] < 0) {
                reply(out, "416 Range Not Satisfiable", "text/plain", 0, "Content-Range: bytes */" + data.length + "\r\n");
                out.flush();
                return;
            }
            int start = r == null ? 0 : (int) r[0];
            int n = r == null ? data.length : (int) (r[1] - r[0] + 1);
            reply(out, r == null ? "200 OK" : "206 Partial Content", ctype, n, r == null ? "" : "Content-Range: bytes " + r[0] + "-" + r[1] + "/" + data.length + "\r\n");
            if (body) out.write(data, start, n);
            out.flush();
        } catch (IOException ignored) {
        } finally {
            try {
                s.close();
            } catch (IOException ignored) {
            }
        }
    }

    private static void reply(OutputStream out, String status, String ctype, long length, String extra) throws IOException {
        String hdr = "HTTP/1.1 " + status + "\r\nContent-Type: " + ctype + "\r\nContent-Length: " + length
                + "\r\nAccept-Ranges: bytes\r\n" + extra + "Cache-Control: no-cache\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n";
        out.write(hdr.getBytes(StandardCharsets.ISO_8859_1));
    }
}
