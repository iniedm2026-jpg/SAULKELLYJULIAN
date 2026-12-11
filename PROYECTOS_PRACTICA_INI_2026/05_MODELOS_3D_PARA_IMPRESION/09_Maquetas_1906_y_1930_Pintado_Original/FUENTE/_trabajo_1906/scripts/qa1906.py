"""Entregable D (1906): informe de verificación en Excel."""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

WORK = Path(sys.argv[1])
DEST = Path(sys.argv[2])
OUT = WORK / "out"
val = json.load(open(OUT / "validacion.json", encoding="utf-8"))
paint = json.load(open(OUT / "paint_stats_in.json"))
match = {m["stl_match"]: m for m in json.load(open(OUT / "match.json"))}
notes = json.load(open(OUT / "notes1906.json"))
FIL = {1: "Crema #EED39D", 2: "Rojo #E10000", 3: "Azul #0086D6", 4: "Verde #276943", 5: "Azul oscuro #004188", 6: "Cian #04D5EC"}


def cli(name):
    f = WORK / "cli_test" / f"ind_{name}" / "result.json"
    if not f.exists():
        return None
    d = json.load(open(f))
    s = d["sliced_plates"][0] if d.get("sliced_plates") else {}
    return dict(code=d["return_code"], err=d.get("error_string", ""), changes=s.get("filament_change_times"),
                warn=s.get("warning_message", ""), fils=[x["id"] for x in s.get("filaments", []) if x["main_used_g"] > 0])


def fmt(d):
    return " × ".join(f"{x:.3f}" for x in d)


HDR = ["Pieza", "Objeto(s) de origen en el 3MF ensamblado", "Placa", "Giro Z (°)",
       "Dimensiones originales STL X × Y × Z (mm)", "Dimensiones finales X × Y × Z (mm)",
       "Triángulos STL original", "Triángulos en 3MF ensamblado", "Triángulos finales",
       "Triángulos faltantes / sobrantes vs STL", "Desviación máx. vértices (mm)", "Escala",
       "Triángulos pintados", "Filamentos usados en el pintado", "Conservación del pintado",
       "Apoyo (Z mín. mm)", "Dentro de placa H2S 340 × 320", "Torre de purga sin interferencia",
       "Corte en Bambu Studio", "Estado de impresión", "Observaciones"]


def main():
    ind = {r["pieza"]: r for r in val["individuales"]}
    wb = Workbook()
    ws = wb.active
    ws.title = "Verificación piezas"
    ws.append(HDR)
    for r in val["principal"]["filas"]:
        n = r["pieza"]
        m = match[n]
        st = paint[m["model_path"].split("/")[-1]]
        used = sorted({1 if k in ("0", "1") else int(k) for k, a in st["area_by_state"].items() if a > 0.01})
        c = cli(n)
        if c is None:
            ctxt = "No ejecutado"
        elif c["code"] == 0:
            ctxt = f'OK: {c["changes"]} cambios de filamento; filamentos {", ".join(map(str, c["fils"]))}'
            if c["warn"]:
                ctxt += f' (aviso: {c["warn"]})'
        else:
            ctxt = f'No laminable: código {c["code"]} – {c["err"]}'
        ok_geo = r["faltan"] == 0 and r["sobran"] == 0 and r["desv_max_mm"] < 1e-3 and r["tri_final"] == r["tri_stl"]
        ok_paint = r["atributos_identicos"] and ind[n]["atributos_identicos"]
        printable = r["dentro_placa"] and abs(r["z_min"]) < 1e-6 and r["torre_libre"] and (c is None or c["code"] == 0)
        obs = list(m["notes"])
        if not r["dentro_placa"]:
            ov = max(-r["x_rango"][0], r["x_rango"][1] - 340, -r["y_rango"][0], r["y_rango"][1] - 320)
            obs.append(f'La huella mínima en cualquier giro excede la placa H2S (sobresale {ov:.2f} mm por lado, centrada). '
                       "No se recorta ni escala por instrucción expresa.")
        if n + "_island" in notes:
            obs.append("La micro-isla flota sobre el relieve y queda por debajo de la resolución de boquilla 0,2 mm; "
                       "el laminador puede omitirla.")
        paint_txt = ("Idéntico: paint_color y face_property literales de " + " + ".join(m["sources"])
                     + (f'; {r["tri_restaurados"]} triángulos restaurados con el estado de la superficie inferior (crema, filamento 1)'
                        if r["tri_restaurados"] else "")) if ok_paint else "NO"
        ws.append([
            n, " + ".join(m["sources"]), r["placa"], r["giro_z"], fmt(r["dim_original"]), fmt(r["dim_final"]),
            r["tri_stl"], r["tri_origen_3mf"], r["tri_final"], f'{r["faltan"]} / {r["sobran"]}', round(r["desv_max_mm"], 6),
            "100 %" if all(abs(s - 1) < 1e-6 for s in r["escala"]) and abs(r["det"] - 1) < 1e-6 else "ERROR",
            r["tri_pintados"], ", ".join(FIL[k] for k in used), paint_txt, round(r["z_min"], 6),
            "Sí" if r["dentro_placa"] else "NO", "Sí" if r["torre_libre"] else "NO", ctxt,
            "Lista para imprimir" if (printable and ok_geo and ok_paint) else
            ("No cabe en la placa H2S" if not r["dentro_placa"] else "Revisar"), " ".join(obs)])
    ws2 = wb.create_sheet("Encaje (reensamblado)")
    ws2.append(["Par de piezas vecinas", "Solape de huellas (mm²)", "Separación mínima entre contornos (mm)", "Resultado"])
    for e in val["encaje"]:
        ws2.append([e["par"], e["solape_mm2"], e["separacion_min_mm"],
                    "Contornos coincidentes (encaje original)" if e["solape_mm2"] < 0.1 else "Revisar"])
    ws3 = wb.create_sheet("Pintado por pieza")
    ws3.append(["Pieza", "Archivo de malla final", "Triángulos", "Triángulos pintados", "Nodos de pintado"]
               + [f"Área {FIL[k]} (mm²)" for k in range(1, 7)])
    for r in val["principal"]["filas"]:
        m = match[r["pieza"]]
        st = paint[m["model_path"].split("/")[-1]]
        a = {int(k): v for k, v in st["area_by_state"].items()}
        ws3.append([r["pieza"], m["model_path"].split("/")[-1], st["triangles"], st["painted"], st["nibbles"],
                    round(a.get(0, 0) + a.get(1, 0), 1)] + [round(a.get(k, 0), 1) for k in range(2, 7)])
    ws4 = wb.create_sheet("Casos especiales")
    ws4.append(["Pieza", "Hallazgo", "Tratamiento"])
    ws4.append(["piece_c2_r1", "Geometría repartida entre object_12.model (38.330 triángulos) y object_13.model (38 triángulos). "
                "El fragmento es una isla separada de 2,24 mm de alto apoyada en la base; Bambu Studio la había desplazado.",
                "Fragmento fusionado en la misma malla con sus atributos de triángulo literales; coincide 100 % con el STL (38.368 triángulos)."])
    ws4.append(["piece_c3_r1", "Geometría repartida entre object_23.model (39.792) y object_24.model (12, de ellos 6 pintados). "
                "Isla separada de 1,64 mm de alto apoyada en la base.",
                "Fragmento fusionado con su pintado literal; coincide 100 % con el STL (39.804 triángulos)."])
    isl = notes.get("piece_c2_r4_island", {})
    ws4.append(["piece_c2_r4", "Faltaban 8 triángulos: forman una micro-isla cerrada e independiente (6 vértices, ≈0,28 mm, "
                f"0,037 mm²) que flota {isl.get('gap_mm', 0):.2f} mm sobre el relieve. La malla pintada del 3MF no tenía "
                "huecos (0 aristas abiertas); la isla no comparte aristas con ella.",
                "Restaurados desde el STL (40.936 triángulos). Estado de pintado tomado de la superficie situada debajo: "
                "sin pintar (filamento 1, crema). Incertidumbre: la isla no tenía pintado propio en el 3MF y es inferior a la "
                "resolución de impresión, por lo que el laminador puede ignorarla."])
    ws5 = wb.create_sheet("Placas")
    ws5.append(["Vista previa de las 30 placas"])
    img = XLImage(str(OUT / "VISTA_PREVIA_PIEZAS_DESARMADAS.png"))
    img.width, img.height = img.width * 0.45, img.height * 0.45
    ws5.add_image(img, "A3")
    head = PatternFill("solid", fgColor="1F3864")
    thin = Side(style="thin", color="BFBFBF")
    for w in (ws, ws2, ws3, ws4):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = head
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        w.row_dimensions[1].height = 48
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
                c.alignment = Alignment(vertical="center", wrap_text=True)
        for i, col in enumerate(w.columns, 1):
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            w.column_dimensions[get_column_letter(i)].width = min(max(12, width * 0.9), 60)
        w.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    green, red = PatternFill("solid", fgColor="E2EFDA"), PatternFill("solid", fgColor="F8CBAD")
    for row in ws.iter_rows(min_row=2):
        cell = row[HDR.index("Estado de impresión")]
        cell.fill = green if cell.value == "Lista para imprimir" else red
    wb.save(DEST)
    print("OK", DEST)


if __name__ == "__main__":
    main()
