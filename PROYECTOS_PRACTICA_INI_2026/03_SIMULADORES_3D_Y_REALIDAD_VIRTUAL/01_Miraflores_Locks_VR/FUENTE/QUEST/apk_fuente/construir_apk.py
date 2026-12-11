"""Construye y firma el APK «Miraflores Locks VR» para Meta Quest (sin Gradle).

  py -I construir_apk.py [ruta_del_juego.html]

Usa el SDK de Android y el JDK que vienen con Unity (no instala nada). El APK incluye el juego en assets/web/index.html
y un servidor local (127.0.0.1:18730) que lo sirve dentro del visor; el lanzador lo abre en Quest Browser.
La firma (firma/miraflores_vr.jks) se crea la primera vez y se reutiliza: hace falta la MISMA firma para actualizar el
juego instalado sin borrar sus datos. No la borre.
"""
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent                                    # carpeta de la entrega (CODIGO_FUENTE, JUEGO, QUEST)
JUEGO = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "CODIGO_FUENTE/MIRAFLORES_LOCKS.html"
VERSION_NOMBRE = "1.8.0"
PAQUETE = "com.mirafloreslocks.vr"


def buscar_sdk():
    for v in ("6000.3.7f1", "6000.3.2f1", "2022.3.10f1", "2021.3.6f1"):
        base = Path(f"C:/Program Files/Unity/Hub/Editor/{v}/Editor/Data/PlaybackEngines/AndroidPlayer")
        if (base / "SDK/build-tools").exists() and (base / "OpenJDK/bin/javac.exe").exists():
            bt = sorted((base / "SDK/build-tools").iterdir())[-1]
            plat = sorted(p for p in (base / "SDK/platforms").iterdir() if (p / "android.jar").exists())
            elegido = next((p for p in plat if p.name == "android-34"), plat[-1])
            return base / "OpenJDK", bt, elegido / "android.jar"
    sys.exit("No se encontró el SDK de Android (instalación de Unity con módulo Android).")


JDK, BT, ANDROID_JAR = buscar_sdk()
ENV = dict(os.environ, JAVA_HOME=str(JDK), PATH=str(JDK / "bin") + os.pathsep + os.environ.get("PATH", ""))


def run(*args):
    r = subprocess.run([str(a) for a in args], env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        sys.exit(f"Falló: {args[0]}")
    return r.stdout


def iconos(res):
    logo_src = RAIZ / "CODIGO_FUENTE/src/assets/logo_canal_de_panama.png"
    for carpeta, tam in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
        s = 4 * tam
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, s - 1, s - 1), radius=s // 5, fill=(11, 37, 64, 255))
        d.rounded_rectangle((s * 0.06, s * 0.06, s * 0.94, s * 0.94), radius=s // 6, outline=(141, 187, 232, 255), width=max(2, s // 60))
        try:
            lg = Image.open(logo_src).convert("RGBA")
            lg.thumbnail((int(s * 0.62), int(s * 0.34)))
            im.alpha_composite(lg, ((s - lg.width) // 2, int(s * 0.16)))
        except Exception:
            pass
        try:
            f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(s * 0.27))
        except Exception:
            f = ImageFont.load_default()
        d.text((s / 2, s * 0.72), "VR", font=f, fill=(240, 160, 75, 255), anchor="mm")
        out = res / f"mipmap-{carpeta}"; out.mkdir(parents=True, exist_ok=True)
        im.resize((tam, tam), Image.LANCZOS).save(out / "ic_launcher.png")


def main():
    if not JUEGO.exists():
        sys.exit(f"No existe el juego compilado: {JUEGO}")
    obra = AQUI / "obra"
    if obra.exists():
        shutil.rmtree(obra)
    (obra / "clases").mkdir(parents=True); (obra / "dex").mkdir(); (obra / "assets/web").mkdir(parents=True)
    res = obra / "res"; iconos(res)
    shutil.copyfile(JUEGO, obra / "assets/web/index.html")
    # versión: el código sube en cada compilación (las actualizaciones lo necesitan)
    vf = AQUI / "version.json"
    ver = json.loads(vf.read_text(encoding="utf-8")) if vf.exists() else {"codigo": 0}
    ver["codigo"] += 1; ver["nombre"] = VERSION_NOMBRE
    # Java -> clases -> dex
    fuentes = [str(p) for p in (AQUI / "src").rglob("*.java")]
    run(JDK / "bin/javac.exe", "-source", "8", "-target", "8", "-bootclasspath", ANDROID_JAR, "-classpath", ANDROID_JAR,
        "-encoding", "UTF-8", "-nowarn", "-Xlint:-options", "-d", obra / "clases", *fuentes)
    clases = [str(p) for p in (obra / "clases").rglob("*.class")]
    run(BT / "d8.bat", "--release", "--min-api", "29", "--lib", ANDROID_JAR, "--output", obra / "dex", *clases)
    # recursos, manifiesto y assets
    run(BT / "aapt2.exe", "compile", "--dir", res, "-o", obra / "res.zip")
    base = obra / "base.apk"
    run(BT / "aapt2.exe", "link", "-o", base, "-I", ANDROID_JAR, "--manifest", AQUI / "AndroidManifest.xml",
        "--min-sdk-version", "29", "--target-sdk-version", "32", "--version-code", str(ver["codigo"]),
        "--version-name", VERSION_NOMBRE, "-A", obra / "assets", "-0", "html", obra / "res.zip")
    with zipfile.ZipFile(base, "a", zipfile.ZIP_DEFLATED) as z:
        z.write(obra / "dex/classes.dex", "classes.dex")
    alineado = obra / "alineado.apk"
    run(BT / "zipalign.exe", "-p", "-f", "4", base, alineado)
    # firma (se crea una vez y se conserva)
    firma = AQUI / "firma"; firma.mkdir(exist_ok=True)
    ks, clave_f = firma / "miraflores_vr.jks", firma / "clave.txt"
    if not ks.exists():
        import secrets
        clave = secrets.token_urlsafe(18)
        run(JDK / "bin/keytool.exe", "-genkeypair", "-keystore", ks, "-alias", "miraflores", "-keyalg", "RSA", "-keysize", "2048",
            "-validity", "10000", "-storepass", clave, "-keypass", clave, "-dname", "CN=Miraflores Locks VR, O=Practica INI, C=PA")
        clave_f.write_text(clave, encoding="utf-8")
    clave = clave_f.read_text(encoding="utf-8").strip()
    salida = AQUI.parent / "MirafloresLocksVR.apk"              # QUEST/MirafloresLocksVR.apk
    run(BT / "apksigner.bat", "sign", "--ks", ks, "--ks-key-alias", "miraflores", "--ks-pass", f"pass:{clave}",
        "--key-pass", f"pass:{clave}", "--out", salida, alineado)
    print(run(BT / "apksigner.bat", "verify", "--print-certs", salida).splitlines()[0])
    vf.write_text(json.dumps(ver, ensure_ascii=False), encoding="utf-8")
    print(f"APK listo: {salida} · {salida.stat().st_size / 1e6:.1f} MB · versión {VERSION_NOMBRE} ({ver['codigo']}) · paquete {PAQUETE}")


main()
