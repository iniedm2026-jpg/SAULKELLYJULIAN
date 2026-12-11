# -*- coding: utf-8 -*-
"""
Identificación y clasificación de planos de la División de Ingeniería (INI)
Biblioteca SMPE-Raster  (https://pancanal.sharepoint.com/sites/Ingenieria/ini/smpe/SMPERaster)

- Lee el Excel original en SOLO LECTURA (no lo modifica).
- No accede a SharePoint ni a servicios externos: todo se procesa localmente.
- Genera:
    PLANOS_DIVISION_DE_INGENIERIA_INI.xlsx   (inventario INI confirmado + dashboard)
    CONTROL_REVISION_INI.xlsx                (pendientes, descartados, discrepancias, errores, progreso)
    progreso.json                            (estado persistente del proceso)
- Reanudación / verificación visual: si en la carpeta de salida ya existe CONTROL_REVISION_INI.xlsx,
  se leen las columnas Resultado_Visual / Numero_Leido_Cajetin / Evidencia_Visual de la hoja
  "Pendientes" y se aplican (los documentos ya revisados no se vuelven a pedir).

Uso:
    py -I clasificar_planos_ini.py "<Excel original>" "<carpeta de salida>"
"""
import sys, os, re, json, math, time, zipfile, hashlib, unicodedata, datetime, shutil, numbers
import pandas as pd
from lxml import etree
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

SITE = "https://pancanal.sharepoint.com"
LIB_PATH = "sites/Ingenieria/ini/smpe/SMPERaster"
LIB_URL = f"{SITE}/{LIB_PATH}"
OUT_INI = "PLANOS_DIVISION_DE_INGENIERIA_INI.xlsx"
OUT_CTRL = "CONTROL_REVISION_INI.xlsx"
OUT_PROG = "progreso.json"

EST_INI = "INI confirmado"
EST_NO = "No pertenece a INI"
EST_PEND = "Pendiente de verificación"
EST_ERR = "Error de acceso"

DASHES = "‐‑‒–—―−﹘﹣－"


def log(msg):
    print(f"[{datetime.datetime.now():%H:%M:%S}] {msg}", flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def is_empty(x):
    if x is None:
        return True
    if isinstance(x, float) and math.isnan(x):
        return True
    return str(x).strip() == ""


def sval(x):
    return "" if is_empty(x) else str(x)


def fold(x):
    """Texto para comparar: sin acentos, minúsculas, guiones y espacios normalizados."""
    s = sval(x)
    for d in DASHES:
        s = s.replace(d, "-")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().lower()


def norm_num(x):
    """Número de plano normalizado (guion tipográfico -> '-', espacios alrededor del guion)."""
    s = sval(x)
    for d in DASHES:
        s = s.replace(d, "-")
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"\s*-\s*", "-", s)


def natural_key(s):
    return [(0, int(t), "") if t.isdigit() else (1, 0, t.lower()) for t in re.findall(r"\d+|\D+", sval(s))]


# --------------------------------------------------------------------------------------
# ETAPA 1: lectura del Excel original (solo lectura) con hipervínculos reales
# --------------------------------------------------------------------------------------
def parse_excel(src):
    NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    z = zipfile.ZipFile(src)  # modo lectura
    wb_xml = z.read("xl/workbook.xml").decode("utf-8")
    sheet_names = re.findall(r'<sheet [^>]*name="([^"]+)"', wb_xml)

    sst = []
    with z.open("xl/sharedStrings.xml") as f:
        for _, el in etree.iterparse(f, tag=NS + "si"):
            sst.append("".join(el.itertext()))
            el.clear()
            while el.getprevious() is not None:
                del el.getparent()[0]
    rels = {}
    with z.open("xl/worksheets/_rels/sheet1.xml.rels") as f:
        for _, el in etree.iterparse(f):
            if el.tag.endswith("Relationship"):
                rels[el.get("Id")] = el.get("Target")

    def cidx(ref):
        m = re.match(r"([A-Z]+)(\d+)", ref)
        c = 0
        for ch in m.group(1):
            c = c * 26 + ord(ch) - 64
        return c - 1, int(m.group(2))

    def numstr(v):
        """Conserva el tipo numérico original de la celda (entero o decimal)."""
        try:
            x = float(v)
            return int(x) if x.is_integer() and "E" not in v.upper() else x
        except Exception:
            return v

    rows, links, header, ncols = {}, {}, None, 14
    with z.open("xl/worksheets/sheet1.xml") as f:
        for _, el in etree.iterparse(f, events=("end",)):
            if el.tag == NS + "row":
                r = int(el.get("r"))
                vals = [None] * ncols
                for c in el.iter(NS + "c"):
                    ci, _ = cidx(c.get("r"))
                    if ci >= ncols:
                        continue
                    t, v = c.get("t"), c.find(NS + "v")
                    if t == "s":
                        vals[ci] = sst[int(v.text)]
                    elif t == "inlineStr":
                        vals[ci] = "".join(c.find(NS + "is").itertext())
                    elif v is not None:
                        vals[ci] = numstr(v.text)
                if r == 1:
                    header = vals
                else:
                    rows[r] = vals
                el.clear()
                while el.getprevious() is not None:
                    del el.getparent()[0]
            elif el.tag == NS + "hyperlink":
                ci, r = cidx(el.get("ref"))
                rid = el.get(RNS + "id")
                links[(r, ci)] = rels.get(rid) if rid else el.get("location")

    header_fixed = []
    for i, h in enumerate(header):
        h = h or f"Col{i+1}"
        if "�" in h:
            h = h.replace("�", "ó")  # 'Ubicaci?n' -> 'Ubicación' (nombre interno: Ubicaci_x00f3_n)
        header_fixed.append(h)
    df = pd.DataFrame.from_dict(rows, orient="index", columns=header_fixed)
    df.index.name = "Fila_Original"
    df = df.reset_index()
    df["Hipervinculo_Excel"] = [links.get((r, 0)) for r in df["Fila_Original"]]
    meta = {"hojas": sheet_names, "columnas": header_fixed, "filas_datos": len(df),
            "hipervinculos_en_Name": sum(1 for (r, c) in links if c == 0),
            "hipervinculos_otras_columnas": sum(1 for (r, c) in links if c != 0)}
    return df, meta


def enrich(df):
    name_txt = df["Name"].map(sval)
    df["Archivo"] = name_txt.str.split("\n").str[-1].str.strip()
    url_txt = name_txt.str.split("\n").str[0].str.strip()
    df["URL"] = df["Hipervinculo_Excel"].where(df["Hipervinculo_Excel"].notna(),
                                               url_txt.where(url_txt.str.startswith("http"), None))
    df["Origen_URL"] = df["Hipervinculo_Excel"].notna().map(
        {True: "Hipervínculo del Excel", False: "URL contenida en el texto de Name (Excel superó el límite de 65,530 hipervínculos)"})
    p = df["Path"].map(sval).str.strip("/")
    rel = p.str.replace(LIB_PATH, "", regex=False).str.strip("/")
    df["Carpeta_Rel"] = rel.where(rel != "", "(raíz)")
    df["Carpeta_Top"] = df["Carpeta_Rel"].str.split("/").str[0]
    df["Anio_Carpeta"] = pd.to_numeric(df["Carpeta_Top"], errors="coerce")
    return df


# --------------------------------------------------------------------------------------
# ETAPA 2/5: clasificación por metadatos
# --------------------------------------------------------------------------------------
RX_2077 = re.compile(r"^2077-")
RX_DIV_ING = re.compile(r"\bdivi?si?on de ingenieria\b")
RX_ENG_DIV = re.compile(r"engineering div")
RX_OWN_OFF = re.compile(r"engineering division offices?|room 343,? engineering division")
RX_OTHER_DIV_OFF = re.compile(r"(special|municipal) engineering division offices?")
RX_721 = re.compile(r"(?<![\d.])721(?:-?a)?(?!\d)")
RX_BLDG721 = re.compile(r"(building|bldg|edificio)s?\.?\s*(no\.?\s*)?721")
RX_INI_TOKEN = re.compile(r"(?<![a-z0-9])ini(?![a-z0-9])")
RX_UNITS = re.compile(r"\b(ipig|ipie|iaig|ipip)\b")


def classify(it):
    out = []
    for r in it.itertuples(index=False):
        num = norm_num(r.Doc_Number)
        t, st = fold(r.Title), fold(r.SubTitle)
        dz, loc, bld, ub = fold(r.Designer), fold(r.Location), fold(r.Building_No), fold(r.Ubicación)
        dn = fold(r.Doc_Number)
        ts = t + " | " + st
        yr = r.Anio_Carpeta
        res = dict(Estado=None, Regla="", Serie_Documental="", Metodo_Verificacion="", Evidencia="", Motivo="",
                   Numero_Verificado="", Indicio="")
        if RX_2077.match(num):
            res.update(Estado=EST_INI, Regla="R1", Serie_Documental="2077-", Numero_Verificado=num,
                       Metodo_Verificacion="Prefijo confirmado 2077- (metadato Doc_Number; cajetín no revisado)")
            ev = f"Doc_Number '{sval(r.Doc_Number)}' inicia con el prefijo 2077-"
            if RX_DIV_ING.search(ts):
                ev += f"; Title menciona la División de Ingeniería: '{sval(r.Title)}'"
                res["Metodo_Verificacion"] = "Prefijo confirmado 2077- + metadatos (Title con 'División de Ingeniería'); cajetín no revisado"
            res["Evidencia"] = ev
        elif RX_DIV_ING.search(ts):
            res.update(Estado=EST_INI, Regla="R2", Serie_Documental=num.split(" ")[0] or "(sin número)",
                       Numero_Verificado=num, Metodo_Verificacion="Metadatos (Title/SubTitle con mención explícita a la División de Ingeniería); cajetín no revisado",
                       Evidencia=f"Title: '{sval(r.Title)}'; SubTitle: '{sval(r.SubTitle)}'; Edificio {sval(r.Building_No)}, {sval(r.Location)}")
        elif RX_ENG_DIV.search(ts) and RX_OWN_OFF.search(ts) and not RX_OTHER_DIV_OFF.search(ts):
            res.update(Estado=EST_PEND, Regla="P1", Indicio="Asunto: oficinas de la 'Engineering Division'",
                       Motivo="El asunto del plano son oficinas o mobiliario de la 'Engineering Division' de la organización anterior "
                              "a la ACP (p. ej., Administration Building 101, Balboa Heights, Room 343). Requiere decisión: ¿se considera INI?")
        elif RX_721.search(" | ".join([bld, t, st])) and "corozal" in " | ".join([t, st, loc, ub, fold(r.Carpeta_Rel)]):
            historic = (not math.isnan(yr) and yr < 1997) or "panama pacific general depot" in t
            if historic:
                if RX_BLDG721.search(ts):
                    mot = "Uso histórico del Edificio 721 distinto de INI (plano anterior a 1997 sin mención a la División de Ingeniería)"
                else:
                    mot = "Coincidencia numérica '721' no referida al Edificio 721"
                res.update(Estado=EST_NO, Regla="D2", Indicio="Edificio 721 / Corozal", Motivo=mot)
            else:
                units = sorted(set(RX_UNITS.findall(ts)))
                extra = []
                if units:
                    extra.append("menciona la(s) unidad(es) " + ", ".join(u.upper() for u in units) + " (confirmar si pertenecen a INI)")
                if "boveda de planos" in ts:
                    extra.append("menciona la Bóveda de Planos")
                if "geotecn" in ts or "laboratorio de suelos" in ts:
                    extra.append("menciona Geotecnia / Laboratorio de Suelos")
                res.update(Estado=EST_PEND, Regla="P2", Indicio="Edificio 721 (sede de INI), Corozal Oeste",
                           Motivo="Solo existe el indicio del Edificio 721; no hay mención explícita a la División de Ingeniería"
                                  + ("; " + "; ".join(extra) if extra else "") + ". Requiere revisión del cajetín.")
        elif RX_ENG_DIV.search(" | ".join([t, st, dz])):
            txt = " | ".join([t, st, dz])
            if "special engineering division" in txt:
                mot = "'Special Engineering Division': dependencia distinta de INI (organismo autor en el membrete)"
            elif "municipal engineering div" in txt:
                mot = "'Municipal Engineering Division': dependencia distinta de INI"
            else:
                mot = ("'Engineering Division' aparece como organismo autor en el membrete histórico (Panama Canal / Canal Zone); "
                       "el asunto del plano corresponde a otro proyecto. La autoría no confirma pertenencia.")
            res.update(Estado=EST_NO, Regla="D1", Indicio="Mención 'Engineering Division'", Motivo=mot)
        elif RX_INI_TOKEN.search(" | ".join([dn, t, st, loc, bld, dz, ub])):
            res.update(Estado=EST_NO, Regla="D3", Indicio="Texto 'ini'",
                       Motivo="Falso positivo: 'ini' solo aparece dentro de una ruta de SharePoint incrustada en el metadato")
        else:
            res.update(Estado=EST_NO, Regla="D0", Motivo="Sin indicios de INI en metadatos")
        out.append(res)
    return pd.DataFrame(out, index=it.index)


def discrepancies(ini):
    """Discrepancias y observaciones dentro del conjunto INI confirmado."""
    rows, obs = [], {i: [] for i in ini.index}

    def add(i, tipo, detalle, sev="Discrepancia"):
        r = ini.loc[i]
        rows.append({"Tipo": tipo, "Severidad": sev, "Archivo": r.Archivo, "URL": r.URL, "Doc_Number": sval(r.Doc_Number),
                     "Title": sval(r.Title), "SubTitle": sval(r.SubTitle), "Rev_No": sval(r.Rev_No),
                     "Sheet_No": sval(r.Sheet_No), "Building_No": sval(r.Building_No), "Location": sval(r.Location),
                     "Carpeta": r.Carpeta_Rel, "Fila_Original": int(r.Fila_Original), "Detalle": detalle})
        obs[i].append(tipo if sev != "Informativo" else None)

    for i, r in ini.iterrows():
        b = sval(r.Building_No).strip()
        if b and fold(b) not in ("721", "721-a", "721 y 721a"):
            add(i, "Building_No atípico", f"Building_No = '{b}' en un plano del Edificio 721 (posible error de captura)")
        loc = fold(r.Location)
        if loc and not loc.startswith("corozal"):
            add(i, "Location atípica", f"Location = '{sval(r.Location)}' pero el título indica '{sval(r.Title)}'")
        sh = sval(r.Sheet_No)
        if sh and "reemplaz" in fold(sh):
            add(i, "Marcado como 'Reemplazado'", f"Sheet_No = '{sh}': versión reemplazada por una revisión posterior", sev="Informativo")
            obs[i][-1] = "Versión reemplazada (Sheet_No = 'Reemplazado')"
        elif sh and re.search(r"[a-zA-Z]{3,}", sh):
            add(i, "Sheet_No con texto", f"Sheet_No = '{sh}' (no es un número de hoja)")
        if not math.isnan(r.Anio_Carpeta) and r.Anio_Carpeta < 2001:
            add(i, "Plano histórico incluido por el criterio 2077-",
                f"Carpeta {r.Carpeta_Rel}; anterior a los planos 'Relocalización División de Ingeniería' (2001–2003). "
                f"Diseñador: '{sval(r.Designer)}'. Incluido únicamente por el prefijo 2077-.", sev="Observación de criterio")
            obs[i][-1] = "Plano histórico (anterior a 2001) incluido por el criterio 2077-"
        base = re.sub(r"\.(tiff?|TIFF?)$", "", r.Archivo)
        if not fold(base).replace(" ", "").startswith(fold(r.Numero_Verificado).replace(" ", "")):
            add(i, "Nombre de archivo distinto del número de plano",
                f"Archivo '{r.Archivo}' corresponde al plano '{r.Numero_Verificado}' según Doc_Number", sev="Informativo")
        if re.search(r"reemplaz", r.Archivo, re.I):
            obs[i].append("Nombre de archivo indica reemplazo ('" + r.Archivo + "')")

    key = (ini.Numero_Verificado.map(fold) + "|" + ini.Rev_No.map(fold) + "|" + ini.Sheet_No.map(fold) + "|" + ini.SubTitle.map(fold))
    for k, g in ini.groupby(key):
        if len(g) > 1:
            for i in g.index:
                others = ", ".join(f"{ini.loc[j].Archivo} (carpeta {ini.loc[j].Carpeta_Rel})" for j in g.index if j != i)
                add(i, "Posible duplicado", f"Mismo número, revisión, hoja y subtítulo que: {others}. Se conservan ambos (son documentos distintos en SharePoint).")
    ts = ini.Title.map(fold) + "|" + ini.SubTitle.map(fold)
    for k, g in ini.groupby(ts):
        if len(k) > 40 and g.Numero_Verificado.nunique() > 1:
            nums = g.Numero_Verificado.value_counts()
            minority = nums[nums == nums.min()].index if nums.max() > nums.min() else []
            for i in g.index:
                if g.loc[i].Numero_Verificado in minority:
                    add(i, "SubTitle coincide con otro número de plano",
                        f"El título y subtítulo de '{ini.loc[i].Numero_Verificado}' coinciden con los de "
                        f"{', '.join(n for n in nums.index if n != ini.loc[i].Numero_Verificado)}; verificar el número en el cajetín.")
    obs_txt = {i: "; ".join(x for x in v if x) for i, v in obs.items()}
    return pd.DataFrame(rows), obs_txt


# --------------------------------------------------------------------------------------
# Verificación visual (reanudación): lee resultados anotados en el control anterior
# --------------------------------------------------------------------------------------
def load_visual_results(path):
    res = {}
    if not os.path.exists(path):
        return res
    wb = load_workbook(path, read_only=True)
    if "Pendientes" not in wb.sheetnames:
        return res
    ws = wb["Pendientes"]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    ix = {h: k for k, h in enumerate(hdr)}
    need = ["URL_Documento", "Resultado_Visual", "Numero_Leido_Cajetin", "Evidencia_Visual", "Revisado_por", "Fecha_Revision"]
    if not all(n in ix for n in need):
        return res
    for row in it:
        url = row[ix["URL_Documento"]]
        if url and not is_empty(row[ix["Resultado_Visual"]]):
            res[url] = {n: row[ix[n]] for n in need[1:]}
    wb.close()
    return res


# --------------------------------------------------------------------------------------
# Estilos
# --------------------------------------------------------------------------------------
AZUL = "003A70"
AZUL_CLARO = "DCE6F1"
F_HDR = Font(bold=True, color="FFFFFF", size=11)
FILL_HDR = PatternFill("solid", fgColor=AZUL)
F_LINK = Font(color="0563C1", underline="single")
FILL_OK = PatternFill("solid", fgColor="C6EFCE")
F_OK = Font(bold=True, color="006100")
FILL_PEND = PatternFill("solid", fgColor="FFEB9C")
F_PEND = Font(bold=True, color="9C5700")
FILL_NO = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="B7C9E2")


DATE_COLS = ("Doc_Date", "Rev_Date")


def cellv(v):
    """Valor para la celda: vacío -> None; números (incl. numpy) -> int/float nativos; resto sin cambios."""
    if is_empty(v):
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, numbers.Integral):
        return int(v)
    if isinstance(v, numbers.Real):
        return int(v) if float(v).is_integer() else float(v)
    return v


def write_table(ws, df, name, widths, link_cols=None, style="TableStyleMedium2", wrap_cols=()):
    """Escribe un DataFrame como tabla de Excel con encabezado azul, franjas y filtros."""
    link_cols = link_cols or {}
    cols = list(df.columns)
    ws.append(cols)
    for rec in df.itertuples(index=False):
        ws.append([cellv(v) for v in rec])
    n = len(df)
    # Fechas: el Excel original guarda números de serie sin formato; se conserva el valor y se muestra como fecha.
    for c in DATE_COLS:
        if c in cols:
            j = cols.index(c) + 1
            for i in range(n):
                cell = ws.cell(row=i + 2, column=j)
                if isinstance(cell.value, (int, float)) and 1 <= cell.value <= 2958465:
                    cell.number_format = "dd/mm/yyyy"
    for j, c in enumerate(cols, start=1):
        cell = ws.cell(row=1, column=j)
        cell.font, cell.fill = F_HDR, FILL_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(j)].width = widths.get(c, 14)
    ws.row_dimensions[1].height = 32
    for c, url_col in link_cols.items():
        j = cols.index(c) + 1
        uj = cols.index(url_col) + 1 if isinstance(url_col, str) and url_col in cols else None
        for i in range(n):
            cell = ws.cell(row=i + 2, column=j)
            url = ws.cell(row=i + 2, column=uj).value if uj else url_col[i]
            if url:
                cell.hyperlink = url
                cell.font = F_LINK
    for c in wrap_cols:
        j = cols.index(c) + 1
        for i in range(n):
            ws.cell(row=i + 2, column=j).alignment = Alignment(wrap_text=True, vertical="top")
    if n:
        ref = f"A1:{get_column_letter(len(cols))}{n + 1}"
        tab = Table(displayName=name, ref=ref)
        tab.tableStyleInfo = TableStyleInfo(name=style, showRowStripes=True, showColumnStripes=False)
        ws.add_table(tab)
    else:
        ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}1"
    ws.freeze_panes = "B2"
    return n


# --------------------------------------------------------------------------------------
def main(src, out_dir):
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    work = os.path.join(out_dir, "_trabajo")
    os.makedirs(work, exist_ok=True)
    prog_path = os.path.join(out_dir, OUT_PROG)
    prog = json.load(open(prog_path, encoding="utf-8")) if os.path.exists(prog_path) else {}

    src_hash = sha256(src)
    cache = os.path.join(work, f"excel_{src_hash[:16]}.pkl")
    if os.path.exists(cache) and prog.get("excel_sha256") == src_hash:
        log("Etapa 1: reutilizando lectura previa del Excel (mismo SHA256)")
        df = pd.read_pickle(cache)
        meta = prog["excel_meta"]
    else:
        log("Etapa 1: leyendo Excel original (solo lectura)…")
        df, meta = parse_excel(src)
        df.to_pickle(cache)
    df = enrich(df)
    prog.update(excel=os.path.abspath(src), excel_sha256=src_hash, excel_meta=meta,
                etapa1="completada", etapa1_fecha=datetime.datetime.now().isoformat(timespec="seconds"))
    json.dump(prog, open(prog_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    log(f"  filas={len(df)}  columnas={meta['columnas']}")

    folders = df[df["Item Type"] == "Folder"].copy()
    folders["Carpeta_Rel_Propia"] = folders.apply(
        lambda r: r.Archivo if r.Carpeta_Rel == "(raíz)" else f"{r.Carpeta_Rel}/{r.Archivo}", axis=1)
    folder_url = dict(zip(folders.Carpeta_Rel_Propia, folders.URL))
    folder_url["(raíz)"] = LIB_URL
    items = df[df["Item Type"] == "Item"].copy()
    missing_url = items.URL.isna().sum()
    log(f"  carpetas={len(folders)}  documentos={len(items)}  documentos sin URL={missing_url}")

    log("Etapa 2/5: clasificando por metadatos…")
    cls = classify(items)
    items = items.join(cls)

    # Resultados de verificación visual previos (reanudación)
    ctrl_path = os.path.join(out_dir, OUT_CTRL)
    visual = load_visual_results(ctrl_path)
    n_vis_applied = 0
    items["Resultado_Visual"] = ""
    items["Numero_Leido_Cajetin"] = ""
    items["Evidencia_Visual"] = ""
    items["Revisado_por"] = ""
    items["Fecha_Revision"] = ""
    if visual:
        backup = os.path.join(work, f"CONTROL_REVISION_INI_respaldo_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
        shutil.copy2(ctrl_path, backup)
        log(f"  {len(visual)} resultados de verificación visual encontrados (respaldo: {backup})")
        for i in items.index[items.Estado == EST_PEND]:
            v = visual.get(items.at[i, "URL"])
            if not v:
                continue
            for k in ("Resultado_Visual", "Numero_Leido_Cajetin", "Evidencia_Visual", "Revisado_por", "Fecha_Revision"):
                items.at[i, k] = sval(v[k])
            dec = sval(v["Resultado_Visual"]).strip()
            ev = sval(v["Evidencia_Visual"]).strip()
            if dec == EST_INI and ev:
                num = norm_num(v["Numero_Leido_Cajetin"]) or norm_num(items.at[i, "Doc_Number"])
                items.at[i, "Estado"] = EST_INI
                items.at[i, "Regla"] = "V1"
                items.at[i, "Numero_Verificado"] = num
                items.at[i, "Serie_Documental"] = "2077-" if RX_2077.match(num) else (num.split(" ")[0] or "(sin número)")
                items.at[i, "Metodo_Verificacion"] = "Cajetín (revisión visual)"
                items.at[i, "Evidencia"] = ev + (f" (revisado por {sval(v['Revisado_por'])})" if sval(v["Revisado_por"]) else "")
                n_vis_applied += 1
            elif dec == EST_NO and ev:
                items.at[i, "Estado"] = EST_NO
                items.at[i, "Regla"] = "V2"
                items.at[i, "Motivo"] = "Revisión visual: " + ev
                n_vis_applied += 1
            elif dec == EST_ERR:
                items.at[i, "Estado"] = EST_ERR
                items.at[i, "Regla"] = "V3"
                items.at[i, "Motivo"] = "No fue posible abrir el documento: " + ev
                n_vis_applied += 1
    log(f"  resultados visuales aplicados={n_vis_applied}")

    counts = items.Estado.value_counts().to_dict()
    log(f"  {counts}")

    # ---------------- conjunto INI ----------------
    ini = items[items.Estado == EST_INI].copy()
    ini["_serie_ord"] = (ini.Serie_Documental != "2077-").astype(int)
    ini["_rev"] = pd.to_numeric(ini.Rev_No, errors="coerce").fillna(-1)
    ini["_nk"] = ini.Numero_Verificado.map(natural_key)
    ini = ini.sort_values(by=["_serie_ord", "_nk", "_rev", "Carpeta_Rel", "Archivo"],
                          key=lambda s: s.map(lambda v: tuple(v) if isinstance(v, list) else v))
    disc, obs = discrepancies(ini)
    ini["Observaciones"] = ini.index.map(lambda i: obs.get(i, ""))
    ini["Division"] = "División de Ingeniería (INI)"
    ini["Carpeta_Origen"] = ini.Carpeta_Rel
    ini["URL_Documento"] = ini.URL
    orig_cols = [c for c in meta["columnas"]]
    out_cols = (["Name"] + [c for c in orig_cols if c != "Name"] +
                ["Carpeta_Origen", "Division", "Numero_Verificado", "Serie_Documental", "Metodo_Verificacion",
                 "Evidencia", "Observaciones", "Estado", "Fila_Original", "URL_Documento"])
    ini_out = ini.copy()
    ini_out["Name"] = ini_out.Archivo
    ini_out = ini_out[out_cols].reset_index(drop=True)
    folder_links = [folder_url.get(c) for c in ini_out.Carpeta_Origen]

    # ---------------- control ----------------
    pend = items[items.Estado == EST_PEND].copy()
    errs = items[items.Estado == EST_ERR].copy()
    desc_ind = items[(items.Estado == EST_NO) & (items.Regla != "D0")].copy()
    sin_ind = items[(items.Estado == EST_NO) & (items.Regla == "D0")]

    per_folder = (items.groupby("Carpeta_Rel")
                  .agg(Documentos=("Archivo", "size"),
                       INI=("Estado", lambda s: (s == EST_INI).sum()),
                       Pendientes=("Estado", lambda s: (s == EST_PEND).sum()),
                       Errores=("Estado", lambda s: (s == EST_ERR).sum()),
                       Desc_ind=("Regla", lambda s: s.isin(["D1", "D2", "D3", "V2"]).sum()),
                       Sin_ind=("Regla", lambda s: (s == "D0").sum()),
                       Res_vis=("Regla", lambda s: s.isin(["V1", "V2"]).sum()))
                  .reset_index())
    all_folders = sorted(set(folders.Carpeta_Rel_Propia) | set(per_folder.Carpeta_Rel), key=natural_key)
    per_folder = per_folder.set_index("Carpeta_Rel").reindex(all_folders).fillna(0).astype(int).reset_index()
    per_folder = per_folder.rename(columns={"index": "Carpeta_Rel"})

    n_folders_found = len(folders)
    stats = {
        "Registros totales del Excel (filas de datos)": len(df),
        "Carpetas encontradas (filas tipo Folder)": n_folders_found,
        "Carpetas procesadas (metadatos)": n_folders_found,
        "Planos/documentos encontrados (filas tipo Item)": len(items),
        "Planos revisados por metadatos": len(items),
        "Planos revisados visualmente (cajetín)": int((items.Resultado_Visual.map(sval) != "").sum()),
        "Planos confirmados como INI": len(ini),
        "   de la serie 2077-": int((ini.Serie_Documental == "2077-").sum()),
        "   de otras series INI": int((ini.Serie_Documental != "2077-").sum()),
        "Planos descartados (No pertenece a INI)": int((items.Estado == EST_NO).sum()),
        "   descartados con algún indicio (detallados)": len(desc_ind),
        "   descartados sin indicios en metadatos (conteo por carpeta)": len(sin_ind),
        "Documentos pendientes de verificación": len(pend),
        "Errores de acceso": len(errs),
        "Documentos sin URL": int(missing_url),
    }
    prog.update(etapa2_5="completada", fecha=datetime.datetime.now().isoformat(timespec="seconds"),
                contadores={k.strip(): int(v) for k, v in stats.items()},
                etapa3_4_sharepoint_en_vivo="no ejecutada en esta corrida (sin acceso automatizado a SharePoint)",
                pendientes_urls=pend.URL.tolist())
    json.dump(prog, open(prog_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # ======================= Excel principal =======================
    log("Generando " + OUT_INI)
    wb = Workbook()
    ws = wb.active
    ws.title = "Planos INI"
    widths = {"Name": 17, "Doc_Number": 13, "Title": 52, "SubTitle": 52, "Doc_Date": 12, "Rev_No": 8, "Rev_Date": 12,
              "Sheet_No": 11, "Location": 15, "Building_No": 12, "Designer": 24, "Ubicación": 12, "Item Type": 9,
              "Path": 42, "Carpeta_Origen": 14, "Division": 27, "Numero_Verificado": 17, "Serie_Documental": 16,
              "Metodo_Verificacion": 40, "Evidencia": 70, "Observaciones": 50, "Estado": 16, "Fila_Original": 12,
              "URL_Documento": 70}
    n = write_table(ws, ini_out, "TablaINI", widths,
                    link_cols={"Name": "URL_Documento", "Carpeta_Origen": folder_links})
    cols = list(ini_out.columns)
    L = {c: get_column_letter(cols.index(c) + 1) for c in cols}
    je = cols.index("Estado") + 1
    for i in range(n):
        c = ws.cell(row=i + 2, column=je)
        c.fill, c.font, c.alignment = FILL_OK, F_OK, Alignment(horizontal="center")

    # ---- Datos_Control (soporte del dashboard) ----
    wd = wb.create_sheet("Datos_Control")
    dc = pd.DataFrame({
        "Carpeta": per_folder.Carpeta_Rel,
        "Enlace_Carpeta": per_folder.Carpeta_Rel.map(lambda c: "Abrir carpeta" if folder_url.get(c) else ""),
        "Documentos": per_folder.Documentos,
        "Revisados_Metadatos": per_folder.Documentos,
        "INI_Confirmados": [None] * len(per_folder),
        "Pendientes": per_folder.Pendientes,
        "Resueltos_Por_Revision_Visual": per_folder.Res_vis,
        "Descartados_Con_Indicio": per_folder.Desc_ind,
        "Sin_Indicios_INI": per_folder.Sin_ind,
        "Errores_Acceso": per_folder.Errores,
        "Estado_Carpeta": ["Procesada (metadatos)"] * len(per_folder),
    })
    write_table(wd, dc, "TablaControl", {"Carpeta": 44, "Enlace_Carpeta": 15, "Estado_Carpeta": 22},
                link_cols={"Enlace_Carpeta": [folder_url.get(c) for c in per_folder.Carpeta_Rel]},
                style="TableStyleLight9")
    for i in range(len(dc)):
        wd.cell(row=i + 2, column=5).value = f"=COUNTIF('Planos INI'!${L['Carpeta_Origen']}:${L['Carpeta_Origen']},A{i + 2})"

    # ---- Resumen INI (dashboard) ----
    wr = wb.create_sheet("Resumen INI", 1)
    wr.sheet_view.showGridLines = False
    for j in range(1, 17):
        wr.column_dimensions[get_column_letter(j)].width = 15
    wr.merge_cells("A1:P1")
    wr["A1"] = "Planos electrónicos de la División de Ingeniería (INI) — Resumen"
    wr["A1"].font = Font(bold=True, size=18, color="FFFFFF")
    wr["A1"].fill = FILL_HDR
    wr["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    wr.row_dimensions[1].height = 36
    wr.merge_cells("A2:P2")
    wr["A2"] = (f"Fuente: {os.path.basename(src)} · Biblioteca SMPE-Raster · Generado: {datetime.date.today():%d/%m/%Y} · "
                "Clasificación por metadatos; los valores se calculan con fórmulas sobre las hojas 'Planos INI' y 'Datos_Control'.")
    wr["A2"].font = Font(italic=True, color="595959", size=9)

    estado_rng = f"'Planos INI'!${L['Estado']}:${L['Estado']}"
    serie_rng = f"'Planos INI'!${L['Serie_Documental']}:${L['Serie_Documental']}"
    kpis = [
        ("Documentos revisados (metadatos)", "=SUM(Datos_Control!$D:$D)", "#,##0",
         f'="de "&TEXT(SUM(Datos_Control!$C:$C),"#,##0")&" documentos"'),
        ("Planos INI confirmados", f'=COUNTIF({estado_rng},"INI confirmado")', "#,##0", "inventario principal"),
        ("Serie 2077-", f'=COUNTIF({serie_rng},"2077-")', "#,##0", "prefijo confirmado"),
        ("Otras series INI", f'=COUNTIF({estado_rng},"INI confirmado")-COUNTIF({serie_rng},"2077-")', "#,##0", "evidencia explícita"),
        ("Carpetas procesadas", '=COUNTIF(Datos_Control!$K:$K,"Procesada*")', "#,##0",
         '="de "&(COUNTA(Datos_Control!$A:$A)-1)&" (carpetas + raíz)"'),
        ("Pendientes de verificación", "=SUM(Datos_Control!$F:$F)", "#,##0", "ver archivo de control"),
        ("Avance revisión metadatos", "=SUM(Datos_Control!$D:$D)/SUM(Datos_Control!$C:$C)", "0.0%", "documentos revisados"),
        ("Avance verificación visual",
         "=IF(SUM(Datos_Control!$F:$F)+SUM(Datos_Control!$G:$G)+SUM(Datos_Control!$J:$J)=0,1,"
         "SUM(Datos_Control!$G:$G)/(SUM(Datos_Control!$F:$F)+SUM(Datos_Control!$G:$G)+SUM(Datos_Control!$J:$J)))",
         "0.0%", "pendientes resueltos"),
    ]
    box = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    col = 1
    for title, formula, fmt, note in kpis:
        a, b = get_column_letter(col), get_column_letter(col + 1)
        wr.merge_cells(f"{a}4:{b}4"); wr.merge_cells(f"{a}5:{b}5"); wr.merge_cells(f"{a}6:{b}6")
        wr[f"{a}4"] = title
        wr[f"{a}4"].font = Font(bold=True, color="FFFFFF", size=10)
        wr[f"{a}4"].fill = FILL_HDR
        wr[f"{a}4"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        wr[f"{a}5"] = formula
        wr[f"{a}5"].number_format = fmt
        is_ok = title.startswith("Planos INI")
        wr[f"{a}5"].font = Font(bold=True, size=22, color="006100" if is_ok else AZUL)
        wr[f"{a}5"].fill = FILL_OK if is_ok else PatternFill("solid", fgColor=AZUL_CLARO)
        wr[f"{a}5"].alignment = Alignment(horizontal="center", vertical="center")
        wr[f"{a}6"] = note
        wr[f"{a}6"].font = Font(italic=True, size=9, color="595959")
        wr[f"{a}6"].alignment = Alignment(horizontal="center")
        for rr in (4, 5, 6):
            for cc in (col, col + 1):
                wr.cell(row=rr, column=cc).border = box
        col += 2
    wr.row_dimensions[4].height = 30
    wr.row_dimensions[5].height = 42

    def dist_block(r0, c0, title, src_col, values, chart_title, anchor):
        """Tabla de distribución (fórmulas COUNTIF) + gráfico de barras."""
        ca, cb = get_column_letter(c0), get_column_letter(c0 + 1)
        wr.merge_cells(f"{ca}{r0}:{cb}{r0}")
        wr[f"{ca}{r0}"] = title
        wr[f"{ca}{r0}"].font = Font(bold=True, color="FFFFFF")
        wr[f"{ca}{r0}"].fill = FILL_HDR
        wr[f"{ca}{r0 + 1}"], wr[f"{cb}{r0 + 1}"] = "Categoría", "Planos"
        for x in (ca, cb):
            wr[f"{x}{r0 + 1}"].font = Font(bold=True, color=AZUL)
            wr[f"{x}{r0 + 1}"].fill = PatternFill("solid", fgColor=AZUL_CLARO)
        rng = f"'Planos INI'!${L[src_col]}:${L[src_col]}"
        r = r0 + 2
        first = r
        for lab in values:
            if lab == "(sin dato)":
                continue
            wr[f"{ca}{r}"] = lab
            wr[f"{cb}{r}"] = f'=COUNTIF({rng},{ca}{r})'
            r += 1
        if "(sin dato)" in values:
            wr[f"{ca}{r}"] = "(sin dato)"
            wr[f"{cb}{r}"] = f'=COUNTIF({estado_rng},"INI confirmado")-SUM({cb}{first}:{cb}{r - 1})'
            r += 1
        last = r - 1
        for rr in range(first, last + 1):
            wr[f"{ca}{rr}"].alignment = Alignment(horizontal="left")
            wr[f"{ca}{rr}"].number_format = "@"
            if (rr - first) % 2:
                wr[f"{ca}{rr}"].fill = wr[f"{cb}{rr}"].fill = PatternFill("solid", fgColor="F3F7FB")
        wr[f"{ca}{r}"], wr[f"{cb}{r}"] = "Total", f"=SUM({cb}{first}:{cb}{last})"
        wr[f"{ca}{r}"].font = wr[f"{cb}{r}"].font = Font(bold=True)
        ch = BarChart()
        ch.type = "bar"
        ch.style = 2
        ch.title = chart_title
        ch.legend = None
        ch.y_axis.title = None
        ch.x_axis.title = None
        ch.add_data(Reference(wr, min_col=c0 + 1, min_row=first, max_row=last), titles_from_data=False)
        ch.set_categories(Reference(wr, min_col=c0, min_row=first, max_row=last))
        ch.series[0].graphicalProperties.solidFill = AZUL
        ch.height = max(5.0, 0.55 * (last - first + 1) + 2.5)
        ch.width = 15
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        wr.add_chart(ch, anchor)
        return r

    def cats(series, order_numeric=False):
        s = ini_out[series].map(sval).str.strip()
        groups = {}
        for v in s:
            k = v.casefold()
            groups.setdefault(k, []).append(v)
        labs = []
        for k, vs in groups.items():
            labs.append("(sin dato)" if k == "" else pd.Series(vs).value_counts().index[0])
        cnt = {lab: (s.str.casefold() == ("" if lab == "(sin dato)" else lab.casefold())).sum() for lab in labs}
        if order_numeric:
            return sorted(labs, key=natural_key)
        return sorted(labs, key=lambda x: (-cnt[x], x))

    r1 = dist_block(9, 1, "Distribución por edificio", "Building_No", cats("Building_No"), "Planos INI por edificio", "D9")
    r2 = dist_block(9, 10, "Distribución por ubicación", "Location", cats("Location"), "Planos INI por ubicación", "M9")
    r3 = max(r1, r2, 22) + 3
    r4 = dist_block(r3, 1, "Distribución por serie documental", "Serie_Documental", cats("Serie_Documental"),
                    "Planos INI por serie documental", f"D{r3}")
    r5 = dist_block(r3, 10, "Distribución por año (carpeta)", "Carpeta_Origen", cats("Carpeta_Origen", True),
                    "Planos INI por carpeta / año", f"M{r3}")
    note_r = max(r4, r5, r3 + 18) + 3
    notes = [
        "Notas",
        "• Solo se incluyen planos con estado 'INI confirmado'. Pendientes, descartados y errores están en CONTROL_REVISION_INI.xlsx.",
        "• Serie 2077-: criterio confirmado por el solicitante (Doc_Number inicia con 2077-).",
        "• Otras series INI: requieren mención explícita a la División de Ingeniería en los metadatos o en el cajetín.",
        "• La verificación del cajetín (imagen) no se ejecutó en esta corrida; ver archivo de control.",
    ]
    for k, t in enumerate(notes):
        wr.cell(row=note_r + k, column=1, value=t).font = Font(bold=(k == 0), size=10 if k else 11,
                                                               color=AZUL if k == 0 else "404040")

    wb.calculation.fullCalcOnLoad = True
    wb.active = 0
    wb.save(os.path.join(out_dir, OUT_INI))

    # ======================= Archivo de control =======================
    log("Generando " + OUT_CTRL)
    wc = Workbook()
    w0 = wc.active
    w0.title = "Resumen"
    w0.sheet_view.showGridLines = False
    w0.column_dimensions["A"].width = 62
    w0.column_dimensions["B"].width = 18
    w0["A1"] = "Control de revisión — Planos División de Ingeniería (INI)"
    w0["A1"].font = Font(bold=True, size=15, color=AZUL)
    w0["A2"] = f"Excel origen: {os.path.abspath(src)}  ·  SHA256: {src_hash}"
    w0["A3"] = f"Generado: {datetime.datetime.now():%d/%m/%Y %H:%M}  ·  Biblioteca: {LIB_URL}"
    for c in ("A2", "A3"):
        w0[c].font = Font(size=9, color="595959")
    w0["A5"], w0["B5"] = "Indicador", "Valor"
    for c in ("A5", "B5"):
        w0[c].font, w0[c].fill = F_HDR, FILL_HDR
    r = 6
    for k, v in stats.items():
        w0.cell(row=r, column=1, value=k)
        w0.cell(row=r, column=2, value=int(v)).number_format = "#,##0"
        if not k.startswith("   "):
            w0.cell(row=r, column=1).font = Font(bold=True)
        r += 1
    r += 1
    w0.cell(row=r, column=1, value="Etapas").font = Font(bold=True, size=12, color=AZUL); r += 1
    etapas = [
        ("1. Análisis del Excel (hojas, columnas, hipervínculos)", "Completada"),
        ("2. Búsqueda por metadatos (2077- y palabras clave INI, todas las carpetas)", "Completada"),
        ("3. Exploración en vivo de carpetas de SharePoint", "No ejecutada: sin acceso automatizado a SharePoint en esta sesión"),
        ("4. Verificación visual del cajetín / OCR", f"No ejecutada: pendiente para {len(pend)} documentos (hoja Pendientes)"),
        ("5. Clasificación", "Completada (por metadatos)"),
        ("6. Validación (duplicados, enlaces, discrepancias)", "Completada (enlaces validados contra el Excel; no probados en vivo)"),
    ]
    for a, b in etapas:
        w0.cell(row=r, column=1, value=a)
        w0.cell(row=r, column=2, value=b).alignment = Alignment(wrap_text=False)
        r += 1

    pcols = ["Archivo", "Doc_Number", "Title", "SubTitle", "Doc_Date", "Rev_No", "Sheet_No", "Location", "Building_No",
             "Designer", "Carpeta_Rel", "Indicio", "Motivo", "Resultado_Visual", "Numero_Leido_Cajetin", "Evidencia_Visual",
             "Revisado_por", "Fecha_Revision", "Fila_Original", "URL"]
    pdf = pend.sort_values(["Regla", "Carpeta_Rel", "Archivo"], key=lambda s: s.map(lambda v: tuple(natural_key(v))))[pcols]
    pdf = pdf.rename(columns={"Carpeta_Rel": "Carpeta", "URL": "URL_Documento"})
    w1 = wc.create_sheet("Pendientes")
    n1 = write_table(w1, pdf, "TablaPendientes",
                     {"Archivo": 18, "Title": 48, "SubTitle": 44, "Designer": 20, "Carpeta": 12, "Indicio": 30, "Motivo": 70,
                      "Resultado_Visual": 24, "Numero_Leido_Cajetin": 18, "Evidencia_Visual": 45, "Revisado_por": 16,
                      "Fecha_Revision": 14, "URL_Documento": 70}, link_cols={"Archivo": "URL_Documento"}, style="TableStyleMedium2")
    if n1:
        dv = DataValidation(type="list", formula1=f'"{EST_INI},{EST_NO},{EST_PEND},{EST_ERR}"', allow_blank=True)
        w1.add_data_validation(dv)
        jv = pcols.index("Resultado_Visual") + 1
        dv.add(f"{get_column_letter(jv)}2:{get_column_letter(jv)}{n1 + 1}")
        for i in range(n1):
            for c in ("Resultado_Visual", "Numero_Leido_Cajetin", "Evidencia_Visual", "Revisado_por", "Fecha_Revision"):
                w1.cell(row=i + 2, column=pcols.index(c) + 1).fill = FILL_PEND

    dcols = ["Archivo", "Doc_Number", "Title", "SubTitle", "Doc_Date", "Designer", "Building_No", "Location", "Carpeta_Rel",
             "Regla", "Indicio", "Motivo", "Fila_Original", "URL"]
    ddf = desc_ind.sort_values(["Regla", "Fila_Original"])[dcols].rename(columns={"Carpeta_Rel": "Carpeta", "URL": "URL_Documento"})
    w2 = wc.create_sheet("Descartados")
    write_table(w2, ddf, "TablaDescartados",
                {"Archivo": 18, "Title": 55, "SubTitle": 55, "Designer": 20, "Carpeta": 12, "Indicio": 28, "Motivo": 80,
                 "URL_Documento": 70}, link_cols={"Archivo": "URL_Documento"}, style="TableStyleLight9")

    w3 = wc.create_sheet("Discrepancias")
    if len(disc):
        sev_ord = {"Discrepancia": 0, "Observación de criterio": 1, "Informativo": 2}
        disc = disc.assign(_o=disc.Severidad.map(sev_ord)).sort_values(["_o", "Tipo", "Doc_Number"],
                                                                       key=lambda s: s.map(lambda v: tuple(natural_key(v)) if isinstance(v, str) else v)).drop(columns="_o")
        disc = disc[["Tipo", "Severidad", "Archivo", "Doc_Number", "Title", "SubTitle", "Rev_No", "Sheet_No", "Building_No",
                     "Location", "Carpeta", "Detalle", "Fila_Original", "URL"]].rename(columns={"URL": "URL_Documento"})
    write_table(w3, disc, "TablaDiscrepancias",
                {"Tipo": 34, "Severidad": 18, "Archivo": 18, "Title": 45, "SubTitle": 45, "Detalle": 90, "URL_Documento": 70},
                link_cols={"Archivo": "URL_Documento"} if len(disc) else None, style="TableStyleMedium2")

    w4 = wc.create_sheet("Errores_Acceso")
    edf = errs[["Archivo", "Doc_Number", "Title", "Carpeta_Rel", "Motivo", "Revisado_por", "Fecha_Revision", "Fila_Original", "URL"]] \
        .rename(columns={"Carpeta_Rel": "Carpeta", "URL": "URL_Documento"})
    write_table(w4, edf, "TablaErrores", {"Title": 50, "Motivo": 70, "URL_Documento": 70},
                link_cols={"Archivo": "URL_Documento"} if len(edf) else None)
    if not len(edf):
        w4["A3"] = ("Sin errores de acceso registrados. En esta corrida no se realizaron accesos en vivo a SharePoint "
                    "(no había sesión automatizada disponible); los errores se registrarán aquí al anotarse en la hoja Pendientes.")
        w4["A3"].font = Font(italic=True, color="595959")

    w5 = wc.create_sheet("Progreso_Carpetas")
    pf = pd.DataFrame({
        "Carpeta": per_folder.Carpeta_Rel,
        "Abrir": ["Abrir carpeta" if folder_url.get(c) else "" for c in per_folder.Carpeta_Rel],
        "Documentos": per_folder.Documentos, "Revisados_Metadatos": per_folder.Documentos,
        "INI_Confirmados": per_folder.INI, "Pendientes": per_folder.Pendientes,
        "Descartados_Con_Indicio": per_folder.Desc_ind, "Sin_Indicios_INI": per_folder.Sin_ind,
        "Errores_Acceso": per_folder.Errores, "Estado": "Procesada (metadatos)"})
    write_table(w5, pf, "TablaProgreso", {"Carpeta": 44, "Abrir": 14, "Estado": 22},
                link_cols={"Abrir": [folder_url.get(c) for c in per_folder.Carpeta_Rel]}, style="TableStyleLight9")

    w6 = wc.create_sheet("Criterios")
    w6.column_dimensions["A"].width = 10
    w6.column_dimensions["B"].width = 26
    w6.column_dimensions["C"].width = 120
    crit = [
        ("Regla", "Estado", "Descripción"),
        ("R1", EST_INI, "Doc_Number normalizado (guiones tipográficos y espacios) coincide con ^2077- (criterio confirmado por el solicitante)."),
        ("R2", EST_INI, "Title o SubTitle mencionan explícitamente 'División de Ingeniería' (con o sin acentos; tolera 'Divisón')."),
        ("V1", EST_INI, "Revisión visual del cajetín anotada en la hoja Pendientes con evidencia (se aplica al volver a ejecutar el script)."),
        ("P1", EST_PEND, "El asunto del plano son las oficinas de la 'Engineering Division' de la organización anterior a la ACP (Edif. 101, Balboa Heights, Room 343)."),
        ("P2", EST_PEND, "Edificio 721 / 721-A en Corozal (sede de INI), plano de 1997 en adelante, sin mención explícita a la División de Ingeniería."),
        ("D1", EST_NO, "'Engineering Division' solo como organismo autor en el membrete histórico, o 'Special'/'Municipal Engineering Division'."),
        ("D2", EST_NO, "Edificio 721 en planos anteriores a 1997 (uso histórico: U.S. Army, Junior College, dispensario) o coincidencia numérica '721'."),
        ("D3", EST_NO, "Falso positivo: 'ini' solo dentro de una ruta de SharePoint incrustada en el metadato."),
        ("D0", EST_NO, "Sin ningún indicio de INI en los metadatos (Doc_Number, Title, SubTitle, Location, Building_No, Designer, Ubicación)."),
        ("—", "—", "No se clasifica como INI solo por: estar en el sitio de Ingeniería, logotipo ACP, autoría del Departamento/Engineering Division, edificio 721, Corozal Oeste o la palabra Ingeniería."),
    ]
    for k, row in enumerate(crit, start=1):
        for j, v in enumerate(row, start=1):
            c = w6.cell(row=k, column=j, value=v)
            if k == 1:
                c.font, c.fill = F_HDR, FILL_HDR
            c.alignment = Alignment(wrap_text=True, vertical="top")
    wc.save(ctrl_path)

    prog.update(salida_ini=os.path.join(out_dir, OUT_INI), salida_control=ctrl_path,
                duracion_s=round(time.time() - t0, 1))
    json.dump(prog, open(prog_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    log(f"Listo en {time.time() - t0:.1f}s")
    for k, v in stats.items():
        log(f"  {k}: {v:,}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
