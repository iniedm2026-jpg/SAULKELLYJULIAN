package com.mirafloreslocks.vr;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.Service;
import android.content.Intent;
import android.os.IBinder;
import android.util.Log;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

// Servidor HTTP mínimo, solo en 127.0.0.1 (no es accesible desde la red). Sirve los archivos de assets/web.
// Origen fijo (http://127.0.0.1:18730) para que el juego conserve sus ajustes guardados entre sesiones.
public class Servidor extends Service {
    static final int PUERTO = 18730;
    static final String TAG = "MirafloresVR";
    static String url() { return "http://127.0.0.1:" + PUERTO + "/"; }
    private ServerSocket ss;

    @Override
    public void onCreate() {
        super.onCreate();
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("servidor", "Juego local", NotificationManager.IMPORTANCE_LOW));
        Notification n = new Notification.Builder(this, "servidor").setContentTitle("Miraflores Locks VR")
                .setContentText("El juego se sirve en este visor").setSmallIcon(android.R.drawable.ic_media_play).build();
        startForeground(1, n);
        new Thread(new Runnable() { public void run() { servir(); } }, "servidor-http").start();
    }

    @Override public int onStartCommand(Intent i, int f, int id) { return START_STICKY; }
    @Override public IBinder onBind(Intent i) { return null; }
    @Override public void onDestroy() { try { if (ss != null) ss.close(); } catch (Exception e) { } super.onDestroy(); }

    private void servir() {
        try {
            ss = new ServerSocket(PUERTO, 32, InetAddress.getByName("127.0.0.1"));
            Log.i(TAG, "servidor en " + url());
            while (true) { final Socket c = ss.accept(); new Thread(new Runnable() { public void run() { atender(c); } }).start(); }
        } catch (Exception e) { Log.w(TAG, "servidor detenido: " + e); }
    }

    private void atender(Socket c) {
        try (Socket s = c) {
            s.setSoTimeout(15000);
            BufferedReader in = new BufferedReader(new InputStreamReader(s.getInputStream(), StandardCharsets.ISO_8859_1));
            String linea = in.readLine(); if (linea == null) return;
            String h; while ((h = in.readLine()) != null && !h.isEmpty()) { /* las cabeceras no se usan */ }
            String[] p = linea.split(" ");
            String metodo = p[0], ruta = p.length > 1 ? p[1] : "/";
            int q = ruta.indexOf('?'); if (q >= 0) ruta = ruta.substring(0, q);
            OutputStream out = s.getOutputStream();
            if (ruta.equals("/salud")) { responder(out, 200, "text/plain", "ok".getBytes(StandardCharsets.UTF_8), metodo); return; }
            if (ruta.equals("/") || ruta.isEmpty()) ruta = "/index.html";
            if (ruta.contains("..")) { responder(out, 404, "text/plain", "no".getBytes(StandardCharsets.UTF_8), metodo); return; }
            try (InputStream a = getAssets().open("web" + ruta)) {
                long largo = a.available();
                String cab = "HTTP/1.1 200 OK\r\nContent-Type: " + tipo(ruta) + "\r\nCache-Control: no-cache\r\nConnection: close\r\n"
                        + (largo > 0 ? "Content-Length: " + largo + "\r\n" : "") + "\r\n";
                out.write(cab.getBytes(StandardCharsets.ISO_8859_1));
                if (!metodo.equals("HEAD")) { byte[] buf = new byte[256 * 1024]; int n; while ((n = a.read(buf)) > 0) out.write(buf, 0, n); }
                out.flush();
            } catch (java.io.FileNotFoundException e) {
                responder(out, 404, "text/plain", "no encontrado".getBytes(StandardCharsets.UTF_8), metodo);
            }
        } catch (Exception e) { Log.w(TAG, "petición: " + e); }
    }

    private static void responder(OutputStream out, int codigo, String tipo, byte[] cuerpo, String metodo) throws java.io.IOException {
        String cab = "HTTP/1.1 " + codigo + (codigo == 200 ? " OK" : " Not Found") + "\r\nContent-Type: " + tipo + "; charset=utf-8\r\nContent-Length: " + cuerpo.length + "\r\nConnection: close\r\n\r\n";
        out.write(cab.getBytes(StandardCharsets.ISO_8859_1)); if (!"HEAD".equals(metodo)) out.write(cuerpo); out.flush();
    }

    private static String tipo(String r) {
        String x = r.toLowerCase();
        if (x.endsWith(".html")) return "text/html; charset=utf-8";
        if (x.endsWith(".js")) return "text/javascript; charset=utf-8";
        if (x.endsWith(".json") || x.endsWith(".webmanifest")) return "application/json";
        if (x.endsWith(".png")) return "image/png";
        if (x.endsWith(".webp")) return "image/webp";
        if (x.endsWith(".glb")) return "model/gltf-binary";
        if (x.endsWith(".wav")) return "audio/wav";
        return "application/octet-stream";
    }
}
