package com.mirafloreslocks.vr;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.util.Log;
import java.net.HttpURLConnection;
import java.net.URL;

// Abre el juego: arranca el servidor local (servicio en primer plano) y, cuando responde, lo abre en Quest Browser.
public class Lanzador extends Activity {
    static final String TAG = "MirafloresVR";

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        Intent s = new Intent(this, Servidor.class);
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(s); else startService(s);
        new Thread(new Runnable() { public void run() {
            final boolean listo = esperarServidor();
            runOnUiThread(new Runnable() { public void run() {
                if (!listo) Log.w(TAG, "el servidor local no respondió a tiempo");
                abrir(); finish();
            } });
        } }).start();
    }

    boolean esperarServidor() {
        Exception ultimo = null;
        for (int i = 0; i < 60; i++) {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(Servidor.url() + "salud").openConnection();
                c.setConnectTimeout(300); c.setReadTimeout(300);
                if (c.getResponseCode() == 200) { c.disconnect(); Log.i(TAG, "servidor local listo"); return true; }
            } catch (Exception e) { ultimo = e; /* todavía no */ }
            try { Thread.sleep(100); } catch (InterruptedException e) { return false; }
        }
        if (ultimo != null) Log.w(TAG, "comprobación del servidor: " + ultimo);
        return false;
    }

    void abrir() {
        String url = Servidor.url();
        // 1) navegador del sistema de Quest (enlace profundo documentado por Meta)
        try {
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setClassName("com.oculus.vrshell", "com.oculus.vrshell.MainActivity");
            i.setData(Uri.parse("systemux://browser"));
            i.putExtra("uri", url);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(i); Log.i(TAG, "abierto con vrshell: " + url); return;
        } catch (Exception e) { Log.w(TAG, "vrshell no disponible: " + e); }
        // 2) Quest Browser directamente
        try {
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            i.setPackage("com.oculus.browser"); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(i); Log.i(TAG, "abierto con com.oculus.browser: " + url); return;
        } catch (Exception e) { Log.w(TAG, "com.oculus.browser no disponible: " + e); }
        // 3) cualquier navegador
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url)); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        startActivity(i);
    }
}
