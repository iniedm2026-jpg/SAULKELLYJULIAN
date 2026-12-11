// ServerService.java - servicio en primer plano que mantiene vivo el servidor local mientras el
// navegador del visor muestra el simulador (incluida la sesion de realidad virtual).
package local.pasamanos.simulador;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.res.AssetManager;
import android.os.IBinder;

import java.io.IOException;
import java.io.InputStream;

public class ServerService extends Service {
    static final String CHANNEL = "pasamanos_servidor";
    static AssetServer server;

    public static boolean running() {
        return server != null && server.isRunning();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        nm.createNotificationChannel(new NotificationChannel(CHANNEL, "Servidor del simulador", NotificationManager.IMPORTANCE_LOW));
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
        Notification n = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(android.R.drawable.ic_media_play)
                .setContentTitle("Simulador Pasamanos activo")
                .setContentText("Servidor local en este visor (solo localhost, sin red)")
                .setContentIntent(open)
                .setOngoing(true)
                .build();
        startForeground(1, n);
        if (server == null) {
            final AssetManager am = getAssets();
            server = new AssetServer(new AssetServer.Source() {
                public InputStream open(String path) throws IOException {
                    return am.open("site/" + path, AssetManager.ACCESS_STREAMING);
                }

                // tamano conocido solo para los archivos guardados sin comprimir (videos, fotos, modelo)
                public long length(String path) {
                    try (android.content.res.AssetFileDescriptor fd = am.openFd("site/" + path)) {
                        return fd.getLength();
                    } catch (IOException e) {
                        return -1;
                    }
                }
            });
        }
        server.start();
        return START_STICKY;
    }

    @Override
    public void onDestroy() {
        if (server != null) server.stop();
        server = null;
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
