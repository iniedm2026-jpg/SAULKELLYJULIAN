// MainActivity.java - pantalla de inicio de la app en el visor Meta Quest: arranca el servidor local
// (ServerService) y abre el simulador en el Navegador del visor (http://localhost:8765/).
package local.pasamanos.simulador;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    static final String URL = "http://localhost:" + AssetServer.PORT + "/";
    static final String QUEST_BROWSER = "com.oculus.browser";
    private TextView status;
    private final Handler ui = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.rgb(16, 27, 39));
        root.setPadding(56, 48, 56, 48);
        root.setGravity(Gravity.CENTER_HORIZONTAL);

        TextView title = text("Simulador del pasamanos", 30, Color.WHITE, true);
        TextView sub = text("PasamanoMoves Assem BP V5 · modelo original de Inventor", 16, Color.rgb(159, 176, 193), false);
        status = text("Iniciando servidor local…", 18, Color.rgb(57, 217, 138), true);
        Button open = button("ABRIR SIMULADOR", Color.rgb(23, 97, 58));
        open.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                ensureServer();
                ui.postDelayed(new Runnable() {
                    public void run() {
                        openBrowser();
                    }
                }, 300);
            }
        });
        Button stop = button("DETENER SERVIDOR", Color.rgb(122, 31, 28));
        stop.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                stopService(new Intent(MainActivity.this, ServerService.class));
                ui.postDelayed(new Runnable() {
                    public void run() {
                        refresh();
                    }
                }, 300);
            }
        });
        TextView help = text(
                "1. Pulsa ABRIR SIMULADOR: se abre en el Navegador del visor.\n"
                        + "2. Espera a que cargue la máquina y pulsa el botón 🥽 VR (arriba a la derecha).\n"
                        + "3. Mandos: X menú · stick izquierdo caminar · stick derecho girar · gatillo seleccionar · A saltar · B agacharse · Y modo.\n"
                        + "4. Si va lento, elige CALIDAD BAJA antes de entrar en VR.\n\n"
                        + "Todo funciona dentro del visor, sin Internet ni PC. El servidor solo es accesible desde este visor.\n"
                        + "Dirección: " + URL,
                16, Color.rgb(215, 226, 236), false);
        TextView foot = text("Uso interno ACP · PROPUESTA sujeta a validación ·", 12, Color.rgb(127, 147, 168), false);

        root.addView(title);
        root.addView(sub);
        root.addView(space());
        root.addView(status);
        root.addView(space());
        root.addView(open, new LinearLayout.LayoutParams(620, 110));
        root.addView(space());
        root.addView(stop, new LinearLayout.LayoutParams(620, 90));
        root.addView(space());
        root.addView(help);
        root.addView(space());
        root.addView(foot);
        setContentView(root);

        ensureServer();
        if (saved == null) {
            // primera apertura: ir directo al simulador
            ui.postDelayed(new Runnable() {
                public void run() {
                    openBrowser();
                }
            }, 700);
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        ui.postDelayed(new Runnable() {
            public void run() {
                refresh();
            }
        }, 400);
    }

    private void ensureServer() {
        startForegroundService(new Intent(this, ServerService.class));
    }

    private void refresh() {
        status.setText(ServerService.running() ? "Servidor local activo · " + URL : "Servidor detenido");
    }

    private void openBrowser() {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(URL));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        i.setPackage(QUEST_BROWSER);
        try {
            startActivity(i);
        } catch (ActivityNotFoundException e) {
            // otro navegador compatible con WebXR, si el del visor no esta disponible
            i.setPackage(null);
            try {
                startActivity(i);
            } catch (ActivityNotFoundException e2) {
                status.setText("No se encontró un navegador. Abre manualmente: " + URL);
            }
        }
    }

    private TextView text(String s, int sp, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER_HORIZONTAL);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private Button button(String s, int color) {
        Button b = new Button(this);
        b.setText(s);
        b.setTextSize(20);
        b.setTextColor(Color.WHITE);
        b.setBackgroundColor(color);
        b.setAllCaps(false);
        return b;
    }

    private View space() {
        View v = new View(this);
        v.setLayoutParams(new LinearLayout.LayoutParams(1, 28));
        return v;
    }
}
