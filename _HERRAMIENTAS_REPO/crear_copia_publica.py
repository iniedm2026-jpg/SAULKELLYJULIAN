"""Crea o actualiza la copia pública depurada del repositorio en D:\\SAULKELLYJULIAN_PUBLICO.

Copia los archivos versionados de D:\\SAULKELLYJULIAN y:
  - deja fuera los volcados de datos internos (listas de SharePoint, Power BI, catálogos de planos, registros reales);
  - en texto, Office (docx/pptx/xlsx), Power Apps (msapp), ZIP y PDF reemplaza correos @pancanal.com, servidores
    *.pancanal.com, sitios de SharePoint de la ACP, IP privadas, identificadores del tenant y del entorno, y secretos
    (tokens, firmas sig= de flujos, claves);
  - escribe COPIA_PUBLICA.md con la lista de lo retirado y adapta el README principal.
Al final vuelve a revisar la copia y avisa si queda algún indicio.

Uso:  py -I _HERRAMIENTAS_REPO\\crear_copia_publica.py [destino]
"""
import collections
import io
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
ORIGEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = sys.argv[1] if len(sys.argv) > 1 else r"D:\SAULKELLYJULIAN_PUBLICO"
MAX_TEXTO = 150 * 1024 * 1024

# ---------- qué se deja fuera ----------
PLANOS = "Catálogo de planos de la biblioteca SMPE de la ACP."
EXCLUIR = [
    (r"/DATOS/sharepoint_[^/]+/", "Exportación de listas de SharePoint de producción (personal, comentarios y proyectos)."),
    (r"\.pbix$", "Informe de Power BI con su modelo de datos interno."),
    (r"/04_Flujos_Varios/01_LM_VMO/DATOS/[^/]+\.csv$", "Lista de proyectos internos exportada de SharePoint."),
    (r"/05_Clasificacion_Planos_INI/(DATOS|ENTREGABLE)/[^/]+\.xlsx$", PLANOS),
    (r"/04_Planos_en_Excel/ENTREGABLE/[^/]+\.xlsx$", PLANOS),
    (r"/01_Revision_Planos_Vision_Artificial/FUENTE/Planos/Planos\.zip$", "Planos de ingeniería de la ACP."),
    (r"/04_SafePilot_Log_Visualizer/DATOS/logs_ejemplo/[^/]+\.log$", "Registro real de un tránsito tomado de la unidad portátil del práctico."),
    (r"/02_Presentacion_Practica_INI_2026/DATOS/capturas/inipy_0[67][^/]*\.png$",
     "Captura con datos personales o direcciones internas; la versión tapada está en 06_DASHBOARDS_POWER_BI/04_Pagina_y_Calendario_INI_PY."),
    (r"/02_Presentacion_Practica_INI_2026/DOCUMENTACION/vista_previa_diapositivas/s1[56]\.png$",
     "Vista previa de una diapositiva con datos personales (cumpleaños y retratos del personal)."),
    (r"^(SUBIR_A_GITHUB|PUBLICAR_COPIA_PUBLICA)\.bat$|^_HERRAMIENTAS_REPO/(subir_a_github\.ps1|publicar_copia_publica\.ps1|crear_copia_publica\.py)$",
     "Herramienta de la copia interna (no aplica aquí)."),
]
# Imágenes dentro de documentos de Office que se pixelan (datos personales): ruta del documento → entradas del ZIP.
PIXELAR = {
    r"/02_Presentacion_Practica_INI_2026/ENTREGABLE/[^/]+\.pptx$":
        {"ppt/media/image27.jpg"} | {f"ppt/media/image{n}.jpg" for n in range(28, 36)},   # cumpleaños y retratos
}
DATOS_EXT = {".json", ".csv", ".tsv", ".txt", ".xlsx", ".xlsm"}
MIN_CORREOS_DATOS = 3          # un archivo de datos con 3 o más correos distintos del personal se deja fuera

# ---------- qué se reemplaza ----------
GUID = rb"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
# Las búsquedas empiezan solo al inicio de cada palabra (lookbehind) para no volverse lentas en base64 largos.
CORREO = re.compile(rb"(?<![A-Za-z0-9._%+'-])[A-Za-z0-9._%+'-]+@(?:[A-Za-z0-9-]+\.)*pancanal\.com\b", re.I)
SHAREPOINT = re.compile(rb"pancanal(?:-my|-admin)?\.sharepoint\.com", re.I)
SERVIDOR = re.compile(rb"(?<![A-Za-z0-9.-])(?!www\.)(?:[A-Za-z0-9-]+\.)+pancanal\.com\b", re.I)   # www.pancanal.com es público
PANCANAL = re.compile(rb"pancanal", re.I)
IP = re.compile(rb"(?<![\d.])(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?![\d.])")
TENANT_CTX = re.compile(rb"(tenant[_ -]?id[\"'\s:=]{1,6}|tid[\"'\s:=]{1,6}|login\.microsoftonline\.com/)(" + GUID + rb")", re.I)
ENTORNO = re.compile(rb"Default-" + GUID)
SECRETOS = [
    re.compile(rb"((?:refresh_token|access_token|id_token|client_secret|clientSecret|password|contrase\xc3\xb1a)[\"']?\s*[:=]\s*[\"'])((?!\[secreto)[^\"'\s]{8,})([\"'])", re.I),
    re.compile(rb"([?&](?:amp;)?sig=)([A-Za-z0-9%_\-]{20,})()"),
    re.compile(rb"(AccountKey=)([A-Za-z0-9+/=]{20,})()"),
    re.compile(rb"()((?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,})()"),
    re.compile(rb"()(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})()"),
]
INDICIOS = {"correo": CORREO, "sharepoint": SHAREPOINT, "servidor": SERVIDOR, "ip": IP, "entorno": ENTORNO}

TEXTO_EXT = {".md", ".txt", ".json", ".csv", ".tsv", ".mjs", ".cjs", ".js", ".ts", ".tsx", ".jsx", ".py", ".ps1", ".psm1",
             ".bat", ".cmd", ".cs", ".csproj", ".sln", ".html", ".htm", ".xml", ".yaml", ".yml", ".ini", ".cfg", ".conf",
             ".sh", ".svg", ".log", ".ino", ".h", ".hpp", ".c", ".cpp", ".toml", ".rs", ".sql", ".kql", ".pq", ".m", ".tmdl",
             ".dax", ".css", ".vbs", ".reg", ".properties", ".gcode", ".g", ".ipynb", ".gitignore", ".gitattributes",
             ".rels", ".tex", ".bib", ".r", ".java", ".kt", ".gradle", ".mtl", ".obj", ".gltf", ".lua", ".go", ".styxml", ".rtf"}
ZIP_EXT = {".docx", ".pptx", ".xlsx", ".xlsm", ".msapp", ".zip", ".3mf", ".odt", ".vsdx"}
BINARIO_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".tif", ".tiff", ".mp4", ".mov", ".avi", ".mkv",
               ".webm", ".mp3", ".wav", ".ogg", ".m4a", ".dll", ".exe", ".so", ".pyd", ".glb", ".stl", ".apk", ".npz", ".npy",
               ".onnx", ".blend", ".blend1", ".assets", ".ress", ".resource", ".dat", ".mbtiles", ".ttf", ".otf", ".woff",
               ".woff2", ".bin", ".pak", ".idsig", ".fbx", ".hdr", ".exr", ".pt", ".pth", ".pkl", ".db", ".sqlite"}


def L(ruta):
    """Ruta con el prefijo \\\\?\\ de Windows, para admitir rutas de más de 260 caracteres."""
    ruta = os.path.abspath(ruta)
    return ruta if ruta.startswith("\\\\?\\") else "\\\\?\\" + ruta


def abrir_pdf(ruta):
    import fitz
    with open(ruta, "rb") as f:
        return fitz.open(stream=f.read(), filetype="pdf")


def es_texto(ruta, ext):
    if ext in TEXTO_EXT:
        return True
    if ext in BINARIO_EXT or ext in ZIP_EXT or ext == ".pdf":
        return False
    with open(ruta, "rb") as f:
        return b"\0" not in f.read(65536)


SIN_IP = {".svg", ".gltf", ".obj", ".stl"}   # coordenadas como «10.5.12.3» no son IP


def limpiar(datos, cuenta, ext=""):
    """Devuelve los bytes con los reemplazos aplicados; suma lo reemplazado en `cuenta`."""
    def sub(patron, reemplazo, d, clave):
        nuevo, n = patron.subn(reemplazo, d)
        if n:
            cuenta[clave] += n
        return nuevo
    for p in SECRETOS:
        datos = sub(p, rb"\1[secreto-retirado]\3", datos, "secreto")
    datos = sub(TENANT_CTX, rb"\1[tenant-ACP]", datos, "tenant")
    datos = sub(ENTORNO, b"Default-[entorno-ACP]", datos, "entorno")
    if PANCANAL.search(datos):
        datos = sub(CORREO, b"[correo-ACP]", datos, "correo")
        datos = sub(SHAREPOINT, b"[sharepoint-ACP]", datos, "sharepoint")
        datos = sub(SERVIDOR, b"[servidor-ACP]", datos, "servidor")
    if ext not in SIN_IP:
        datos = sub(IP, b"[IP-interna]", datos, "ip")
    return datos


def correos_distintos(datos):
    return len({m.lower() for m in CORREO.findall(datos)})


def pixelar(datos, nombre):
    from PIL import Image, ImageDraw
    im = Image.open(io.BytesIO(datos)).convert("RGB")
    w, h = im.size
    im = im.resize((max(1, w // 24), max(1, h // 24)), Image.BILINEAR).resize((w, h), Image.NEAREST)
    d = ImageDraw.Draw(im)
    d.rectangle((0, h // 2 - 12, w, h // 2 + 12), fill=(0, 59, 102))
    d.text((8, h // 2 - 6), "Imagen retirada: datos personales", fill=(255, 255, 255))
    salida = io.BytesIO()
    im.save(salida, "JPEG" if nombre.lower().endswith((".jpg", ".jpeg")) else "PNG", quality=80)
    return salida.getvalue()


def limpiar_zip(origen, destino, cuenta, tapar=frozenset()):
    """Reescribe un ZIP (docx, xlsx, msapp…) con las entradas de texto depuradas. Devuelve True si cambió algo."""
    cambios = {}
    with zipfile.ZipFile(origen) as z:
        for info in z.infolist():
            if info.filename in tapar:
                cambios[info.filename] = pixelar(z.read(info), info.filename)
                cuenta["imagen"] += 1
                continue
            if info.is_dir() or info.file_size > 20 * 1024 * 1024:
                continue
            ext = os.path.splitext(info.filename)[1].lower()
            if ext in BINARIO_EXT or ext == ".pdf":
                continue
            d = z.read(info)
            if b"\0" in d[:65536]:
                continue
            c = collections.Counter()
            n = limpiar(d, c, ext)
            if c:
                cambios[info.filename] = n
                cuenta.update(c)
        if not cambios:
            return False
        tmp = destino + ".tmp"
        with zipfile.ZipFile(tmp, "w") as salida:
            for info in z.infolist():
                datos = cambios.get(info.filename)
                salida.writestr(info, datos if datos is not None else z.read(info), compress_type=info.compress_type)
    os.replace(tmp, destino)
    return True


def limpiar_pdf(origen, destino, cuenta, pendientes, rel):
    import fitz
    patrones = [CORREO, SHAREPOINT, SERVIDOR, IP]
    with abrir_pdf(origen) as doc:
        hubo = False
        for pagina in doc:
            texto = pagina.get_text().encode("utf-8", "ignore")
            hallados = set()
            for p in patrones:
                hallados.update(m.group(0) for m in p.finditer(texto))
            hallados.update(m.group(2) for p in SECRETOS for m in p.finditer(texto))
            for h in sorted(hallados, key=len, reverse=True):
                cadena = h.decode("utf-8", "ignore")
                rects = pagina.search_for(cadena)
                if not rects:
                    pendientes.append(f"{rel} (pág. {pagina.number + 1})")
                    continue
                for r in rects:
                    pagina.add_redact_annot(r, fill=(0, 0, 0))
                cuenta["pdf"] += len(rects)
                hubo = True
            if hallados:
                pagina.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
        if hubo:
            datos = doc.tobytes(garbage=3, deflate=True)
            with open(destino, "wb") as f:
                f.write(datos)
        return hubo


def motivo_exclusion(rel):
    for patron, motivo in EXCLUIR:
        if re.search(patron, "/" + rel if not patron.startswith("^") else rel):
            return motivo
    return None


def main():
    archivos = subprocess.run(["git", "-C", ORIGEN, "-c", "core.quotepath=false", "ls-files", "-z"],
                              capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    archivos = [a for a in archivos if a]
    os.makedirs(DESTINO, exist_ok=True)
    retirados, pendientes, copiados = [], [], set()
    total = collections.Counter()
    modificados = 0
    for i, rel in enumerate(archivos, 1):
        src = L(os.path.join(ORIGEN, rel))
        if not os.path.isfile(src):
            continue
        motivo = motivo_exclusion(rel)
        ext = os.path.splitext(rel)[1].lower()
        if motivo is None and ext in DATOS_EXT and os.path.getsize(src) < MAX_TEXTO:
            if ext in (".xlsx", ".xlsm"):
                try:
                    with zipfile.ZipFile(src) as z:
                        texto = b"".join(z.read(n) for n in z.namelist() if n.endswith(".xml"))
                except zipfile.BadZipFile:
                    texto = b""
            else:
                texto = open(src, "rb").read()
            if correos_distintos(texto) >= MIN_CORREOS_DATOS:
                motivo = "Datos con correos del personal de la ACP."
        if motivo:
            retirados.append((rel, motivo))
            continue
        dst = L(os.path.join(DESTINO, rel))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        copiados.add(os.path.normcase(dst))
        cuenta = collections.Counter()
        tam = os.path.getsize(src)
        try:
            if ext == ".pdf":
                cambio = limpiar_pdf(src, dst, cuenta, pendientes, rel)
            elif ext in ZIP_EXT:
                tapar = set()
                for patron, entradas in PIXELAR.items():
                    if re.search(patron, "/" + rel):
                        tapar |= entradas
                cambio = limpiar_zip(src, dst, cuenta, frozenset(tapar))
            elif tam < MAX_TEXTO and es_texto(src, ext):
                datos = open(src, "rb").read()
                nuevo = limpiar(datos, cuenta, ext)
                cambio = nuevo != datos
                if cambio:
                    with open(dst, "wb") as f:
                        f.write(nuevo)
            else:
                cambio = False
        except (zipfile.BadZipFile, RuntimeError, ValueError) as e:
            print(f"  aviso: {rel}: {e}", flush=True)
            cambio = False
        if cambio:
            modificados += 1
            total.update(cuenta)
        else:
            if not (os.path.exists(dst) and os.path.getsize(dst) == tam and os.path.getmtime(dst) >= os.path.getmtime(src)):
                shutil.copy2(src, dst)
        if i % 500 == 0:
            print(f"  {i}/{len(archivos)} archivos…", flush=True)

    # quitar de la copia lo que ya no corresponde (sin tocar .git)
    for carpeta, dirs, nombres in os.walk(L(DESTINO), topdown=True):
        if os.path.normcase(carpeta) == os.path.normcase(L(DESTINO)):
            dirs[:] = [d for d in dirs if d != ".git"]
        for n in nombres:
            p = os.path.normcase(os.path.join(carpeta, n))
            if p not in copiados and n not in ("COPIA_PUBLICA.md",):
                os.remove(os.path.join(carpeta, n))

    adaptar_readme()
    escribir_resumen(retirados, total, modificados, pendientes)
    restos = revisar()
    print(json.dumps(dict(archivos=len(archivos), retirados=len(retirados), modificados=modificados,
                          reemplazos=dict(total), pdf_sin_ubicar=len(pendientes), indicios_restantes=len(restos)),
                     ensure_ascii=False))
    for r in restos[:40]:
        print("  queda:", r)
    return 1 if restos else 0


def adaptar_readme():
    ruta = os.path.join(DESTINO, "README.md")
    t = open(ruta, encoding="utf-8").read()
    t = t.replace("Repositorio privado. El material es de uso interno de la ACP.",
                  "Esta es la **copia pública** del repositorio. Se retiraron los datos internos de la ACP; "
                  "el detalle está en [COPIA_PUBLICA.md](COPIA_PUBLICA.md).")
    t = t.replace("## Qué no está en GitHub\n",
                  "## Qué no está en GitHub\n\n- **Datos internos de la ACP:** correos del personal, direcciones de "
                  "servidores y de SharePoint, IP internas, identificadores del tenant y volcados de datos de producción. "
                  "Se reemplazaron por marcadores como `[correo-ACP]` o se dejaron fuera; ver [COPIA_PUBLICA.md](COPIA_PUBLICA.md).\n", 1)
    t = re.sub(r"\n## Mantener el repositorio\n.*?(?=\n## |\nEsta es la \*\*copia pública)", "\n", t, flags=re.S)
    open(ruta, "w", encoding="utf-8", newline="").write(t)


def escribir_resumen(retirados, total, modificados, pendientes):
    etiquetas = dict(correo="correos @pancanal.com", sharepoint="direcciones de SharePoint de la ACP",
                     servidor="servidores *.pancanal.com", ip="IP internas", tenant="identificadores del tenant",
                     entorno="identificadores de entorno de Power Platform", secreto="tokens, firmas o claves",
                     pdf="textos tapados en PDF", imagen="imágenes pixeladas en la presentación (cumpleaños y retratos del personal)")
    lineas = ["# Copia pública", "",
              "Este repositorio es la copia pública de los proyectos de la práctica INI 2026. Contiene todos los proyectos,",
              "pero sin los datos internos de la Autoridad del Canal de Panamá. La copia completa es privada.", "",
              "El catálogo con enlaces a cada proyecto está en "
              "[Catalogo_Proyectos_Practica_INI_2026.pdf](Catalogo_Proyectos_Practica_INI_2026.pdf) y en línea en "
              "<https://iniedm2026-jpg.github.io/SAULKELLYJULIAN/>.", "",
              "## Qué se cambió", "",
              f"- Se revisaron los archivos de texto, Word, PowerPoint, Excel, Power Apps (`.msapp`), ZIP y PDF. "
              f"Se modificaron {modificados} archivos:", ""]
    for k, n in total.most_common():
        lineas.append(f"  - {etiquetas.get(k, k)}: {n} reemplazos.")
    lineas += ["",
               "- Los marcadores son `[correo-ACP]`, `[sharepoint-ACP]`, `[servidor-ACP]`, `[IP-interna]`, `[tenant-ACP]`,",
               "  `[entorno-ACP]` y `[secreto-retirado]`. En los PDF el texto se tapó con un recuadro negro.",
               "- Por eso, los guiones que se conectaban a SharePoint, Power Automate o a la red de la ACP no funcionan tal cual:",
               "  hay que poner de nuevo las direcciones reales.",
               "- Las imágenes y los videos (capturas de pantalla incluidas) no se modificaron.", "",
               f"## Archivos que se dejaron fuera ({len(retirados)})", "",
               "| Archivo | Motivo |", "|---|---|"]
    for rel, motivo in sorted(retirados):
        lineas.append(f"| `{rel}` | {motivo} |")
    if pendientes:
        lineas += ["", "## Revisar a mano", "",
                   "En estas páginas de PDF se detectó un dato interno que no se pudo ubicar para taparlo:", ""]
        lineas += [f"- `{p}`" for p in sorted(set(pendientes))]
    open(os.path.join(DESTINO, "COPIA_PUBLICA.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lineas) + "\n")


def revisar():
    """Busca en la copia cualquier indicio que haya quedado."""
    restos = []
    for carpeta, dirs, nombres in os.walk(L(DESTINO)):
        dirs[:] = [d for d in dirs if d != ".git"]
        for n in nombres:
            ruta = os.path.join(carpeta, n)
            rel = os.path.relpath(ruta, L(DESTINO))
            ext = os.path.splitext(n)[1].lower()
            try:
                if ext == ".pdf":
                    with abrir_pdf(ruta) as d:
                        datos = "\n".join(p.get_text() for p in d).encode("utf-8", "ignore")
                elif ext in ZIP_EXT:
                    with zipfile.ZipFile(ruta) as z:
                        datos = b"\n".join(z.read(i) for i in z.infolist()
                                           if not i.is_dir() and i.file_size < 20 * 1024 * 1024
                                           and os.path.splitext(i.filename)[1].lower() not in BINARIO_EXT)
                elif os.path.getsize(ruta) < MAX_TEXTO and es_texto(ruta, ext):
                    datos = open(ruta, "rb").read()
                else:
                    continue
            except Exception:
                continue
            hay_acp = bool(PANCANAL.search(datos))
            for clave, p in INDICIOS.items():
                if clave == "ip" and ext in SIN_IP:
                    continue
                if clave in ("correo", "sharepoint", "servidor") and not hay_acp:
                    continue
                if p.search(datos):
                    restos.append(f"{rel}: {clave}")
            for p in SECRETOS:
                if p.search(datos):
                    restos.append(f"{rel}: secreto")
    return restos


if __name__ == "__main__":
    sys.exit(main())
