// DesktopServe.java - prueba en el PC del mismo AssetServer que corre dentro del visor, sirviendo los
// archivos DIRECTAMENTE desde el .apk generado (assets/site/...). Permite ejecutar las pruebas E2E
// (escritorio y realidad virtual emulada) contra el contenido real del paquete.
// Uso: java -cp <clases> DesktopServe <ruta.apk>
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

import local.pasamanos.simulador.AssetServer;

public class DesktopServe {
    public static void main(String[] args) throws Exception {
        final ZipFile apk = new ZipFile(args[0]);
        AssetServer s = new AssetServer(new AssetServer.Source() {
            public InputStream open(String path) throws IOException {
                ZipEntry e = apk.getEntry("assets/site/" + path);
                if (e == null) throw new IOException("no existe " + path);
                return apk.getInputStream(e);
            }

            public long length(String path) {
                ZipEntry e = apk.getEntry("assets/site/" + path);
                return e != null && e.getMethod() == ZipEntry.STORED ? e.getSize() : -1;
            }
        });
        if (!s.start()) {
            System.out.println("puerto " + AssetServer.PORT + " ocupado");
            System.exit(1);
        }
        System.out.println("Sirviendo " + args[0] + " en http://localhost:" + AssetServer.PORT + "/");
        Thread.sleep(Long.MAX_VALUE);
    }
}
