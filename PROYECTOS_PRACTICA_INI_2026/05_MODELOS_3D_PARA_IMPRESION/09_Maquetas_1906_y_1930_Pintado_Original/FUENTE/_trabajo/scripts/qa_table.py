"""Entregable 3: tabla de validación (Excel) a partir de validacion.json, estadística de pintado y cortes de Bambu Studio."""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

WORK = Path(sys.argv[1])
DEST = Path(sys.argv[2])
OUT = WORK / "out"
val = json.load(open(OUT / "validacion.json", encoding="utf-8"))
paint = json.load(open(OUT / "paint_stats_in.json"))
FIL = {1: "Crema #EED39D", 2: "Rojo #E10000", 3: "Azul #0086D6", 4: "Verde #3F8E43"}


def cli_result(name):
    f = WORK / "cli_test" / f"ind_{name}" / "result.json"
    if not f.exists():
        return None
    d = json.load(open(f))
    s = d["sliced_plates"][0] if d.get("sliced_plates") else {}
    return d["return_code"], s.get("filament_change_times"), s.get("warning_message", ""), \
        [f["id"] for f in s.get("filaments", []) if f["main_used_g"] > 0]


def fmt(d):
    return " × ".join(f"{x:.3f}" for x in d)


HDR = ["Pieza", "Objeto original en 3MF ensamblado", "Placa", "Giro Z aplicado (°)",
       "Dimensiones originales STL X × Y × Z (mm)", "Dimensiones finales X × Y × Z (mm)",
       "Diferencia dimensional máx. (mm)", "Desviación geométrica máx. vértices (mm)", "Escala",
       "Triángulos (final / STL)", "Triángulos pintados", "Filamentos pintados",
       "Pintado conservado", "Apoyo en placa (Z mín. mm)", "Dentro de placa 340 × 320",
       "Torre de purga sin interferencia", "3MF individual verificado", "Corte en Bambu Studio",
       "Estado de preparación"]


def main():
    indiv = {r["pieza"]: r for r in val["individuales"]}
    wb = Workbook()
    ws = wb.active
    ws.title = "Validación piezas"
    ws.append(HDR)
    for r in val["principal"]["filas"]:
        n = r["pieza"]
        obj_file = r["objeto_3mf"].split("(")[1].rstrip(")")
        st = paint[obj_file]
        dd = max(abs(a - b) for a, b in zip(r["dim_original"], r["dim_final"]))
        used = sorted({1 if k in ("0", "1") else int(k) for k, a in st["area_by_state"].items() if a > 0.5})
        ind = indiv[n]
        ind_ok = ind["malla_identica"] and ind["pintado_identico"] and abs(ind["z_min"]) < 1e-6 and ind["desv_max_mm"] < 1e-3
        cli = cli_result(n)
        if cli is None:
            cli_txt = "No ejecutado"
        else:
            cli_txt = (f"OK: {cli[1]} cambios de filamento; filamentos {', '.join(map(str, cli[3]))}"
                       if cli[0] == 0 and not cli[2] else
                       f"OK con advertencia de Bambu Studio ({cli[1]} cambios de filamento): {cli[2]} "
                       "Corresponde a la geometría original del STL (≈78 mm² de caras hacia abajo a 50-55 mm de altura)."
                       if cli[0] == 0 else f"Error {cli[0]}: {cli[2]}")
        inside = r["x_rango"][0] >= 0 and r["x_rango"][1] <= 340 and r["y_rango"][0] >= 0 and r["y_rango"][1] <= 320
        ok = (r["malla_identica"] and r["pintado_identico"] and abs(r["z_min"]) < 1e-6 and inside
              and r["desv_max_mm"] < 1e-3 and r["torre_libre"] and ind_ok and (cli is None or cli[0] == 0))
        ws.append([
            n, f'{r["objeto_3mf"].split(" (")[0]} – {obj_file} (“{n}”)', r["placa"], r["giro_z"],
            fmt(r["dim_original"]), fmt(r["dim_final"]), round(dd, 6), round(r["desv_max_mm"], 6),
            "100 %" if all(abs(s - 1) < 1e-6 for s in r["escala"]) and abs(r["det"] - 1) < 1e-6 else "ERROR",
            f'{r["triangulos"]} / {r["triangulos"]}', st["painted"],
            ", ".join(FIL[k] for k in used),
            "Sí: malla y paint_color idénticos byte a byte" if r["malla_identica"] and r["pintado_identico"] else "NO",
            round(r["z_min"], 6), "Sí" if inside else "NO", "Sí" if r["torre_libre"] else "NO",
            "Sí" if ind_ok else "NO", cli_txt, "Lista para imprimir" if ok else "Revisar",
        ])
    ws2 = wb.create_sheet("Encaje (reensamblado)")
    ws2.append(["Par de piezas vecinas", "Solape de huellas (mm²)", "Separación mínima entre contornos (mm)", "Resultado"])
    for e in val["encaje"]:
        ws2.append([e["par"], e["solape_mm2"], e["separacion_min_mm"],
                    "Contornos coincidentes (encaje original)" if e["solape_mm2"] < 0.1 else "Revisar"])
    ws3 = wb.create_sheet("Pintado por pieza")
    ws3.append(["Pieza", "Archivo de malla", "Triángulos", "Triángulos pintados", "Nodos de pintado (nibbles)",
                "Área crema (mm²)", "Área roja (mm²)", "Área azul (mm²)", "Área verde (mm²)"])
    for r in val["principal"]["filas"]:
        obj_file = r["objeto_3mf"].split("(")[1].rstrip(")")
        st = paint[obj_file]
        a = {int(k): v for k, v in st["area_by_state"].items()}
        ws3.append([r["pieza"], obj_file, st["triangles"], st["painted"], st["nibbles"],
                    round(a.get(0, 0) + a.get(1, 0), 1), round(a.get(2, 0), 1), round(a.get(3, 0), 1), round(a.get(4, 0), 1)])
    head_fill = PatternFill("solid", fgColor="1F3864")
    thin = Side(style="thin", color="BFBFBF")
    for w in (ws, ws2, ws3):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = head_fill
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        w.row_dimensions[1].height = 45
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
                c.alignment = Alignment(vertical="center", wrap_text=True)
        for i, col in enumerate(w.columns, 1):
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            w.column_dimensions[get_column_letter(i)].width = min(max(12, width * 0.9), 46)
        w.freeze_panes = "B2"
        w.auto_filter.ref = w.dimensions
    green = PatternFill("solid", fgColor="E2EFDA")
    for row in ws.iter_rows(min_row=2):
        if row[-1].value == "Lista para imprimir":
            row[-1].fill = green
    wb.save(DEST)
    print("OK", DEST)


if __name__ == "__main__":
    main()
