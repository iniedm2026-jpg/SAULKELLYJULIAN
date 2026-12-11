"""Número de plano y espacio de las revisiones en cada formato de plano (2.7.0).

En cada hoja la aplicación debe encontrar el número del plano y el lugar donde van sus revisiones: la tabla de
revisiones (aunque esté vacía, con sus filas vacías) o la casilla REV. del cajetín. Casos, uno por formato:
- 5184-0002-M-0001 (ACP 2025, AutoCAD): tabla sobre el cajetín, vacía; número al pie;
- 5029-201 (Inventor 2009, PDF): tabla sobre el cajetín, vacía; el nombre del archivo dice «03»;
- 5806-A-I-M-3828 (2011): tabla con la revisión 0;
- A-I-M-1000-3810 (2016, hoja girada): tabla con AB y AB1;
- Cocolí (escaneo girado): sin tabla, casilla REV. «UA»; número con barras;
- Draga AAZ (formato ACP 2025, 5 hojas): tabla dentro del cajetín, vacía, cuyo encabezado comparte fila con «HOJA» y
  «TAMAÑO:»: la hoja («n DE 5») y el tamaño («A3») son del cajetín, no columnas de la tabla.

  py -3.12 pruebas\\probar_revisiones.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from rvp import documento, reglas_dm  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

REALES = RAIZ / "pruebas" / "reales"
# archivo: (número, estado del espacio, revisión vigente, {hoja: (hoja «n de N», tamaño)})
CASOS = {
    REALES / "5184-0002-M-0001.pdf": ("5184-0002-M-0001", "tabla vacía", "", {}),
    RAIZ / "Planos" / "PDF" / "5029-201 - GENERAL ASSEMBLY - 03.pdf": ("5029-201", "tabla vacía", "", {}),
    REALES / "5806-A-I-M-3828-55_0.pdf": ("5806-A-I-M-3828", "con revisiones", "0", {}),
    REALES / "A-I-M-1000-3810_AB1.pdf": ("A-I-M-1000-3810", "con revisiones", "AB1", {}),
    REALES / "Plano de ubicacion de equipos en Cocoli.pdf": ("G83/CICFRD-E1121", "solo casilla", "UA", {}),
    RAIZ / "pruebas" / "revisiones" / "Draga AAZ 1225-0017-M-0001 REV4.pdf": (
        "1225-0017-M-0001", "tabla vacía", "", {n: (f"{n} DE 5", "A3") for n in range(1, 6)}),
}

fallas = []


def comprobar(condicion, texto):
    print(("  ok   " if condicion else "  FALLA ") + texto)
    if not condicion:
        fallas.append(texto)


def main():
    config = dict(CONFIG_PREDETERMINADA, ocr_contraste=False)
    for ruta, (numero, estado, vigente, hojas) in CASOS.items():
        if not ruta.exists():
            print(f"{ruta.name}: (no está: se omite)")
            continue
        print(ruta.name)
        with tempfile.TemporaryDirectory(prefix="rvp_rev_") as carpeta:
            doc = documento.cargar(ruta, Path(carpeta), config, lambda t: None)
            ctx = reglas_dm.ContextoDM(doc, {}, config)
            for hoja in doc.hojas:
                reglas_dm.preparar_hoja(ctx, hoja)
                datos = hoja.datos_rotulo
                e = hoja.espacio_revisiones
                pre = f"hoja {hoja.numero}: " if len(doc.hojas) > 1 else ""
                leido = (datos.get("numero_plano") or {}).get("valor", "")
                comprobar(leido == numero and (datos["numero_plano"].get("caja")), f"{pre}número {leido!r} con su ubicación")
                comprobar(e.get("encontrado") and e.get("caja"), f"{pre}espacio de revisiones ubicado ({e.get('estado')})")
                comprobar(e.get("estado") == estado, f"{pre}estado {e.get('estado')!r} (se espera {estado!r})")
                comprobar(e.get("vigente", "") == vigente, f"{pre}revisión vigente {e.get('vigente')!r} (se espera {vigente!r})")
                if estado == "tabla vacía":
                    # la caja cubre las filas vacías, no solo el renglón del encabezado
                    tabla = next(t for t in hoja.tablas if t["tipo"] == "revisiones")
                    alto_enc = tabla["encabezado_caja"][3] - tabla["encabezado_caja"][1]
                    alto = e["caja_tabla"][3] - e["caja_tabla"][1]
                    comprobar(alto > 2.5 * alto_enc, f"{pre}la tabla vacía se ubica con sus filas ({alto / alto_enc:.1f} veces el encabezado)")
                if hoja.numero in hojas:
                    n_de, tamano = hojas[hoja.numero]
                    comprobar((datos.get("hoja") or {}).get("valor") == n_de, f"{pre}hoja {(datos.get('hoja') or {}).get('valor')!r}")
                    comprobar((datos.get("tamano") or {}).get("valor") == tamano, f"{pre}tamaño {(datos.get('tamano') or {}).get('valor')!r}")
                    tabla = next(t for t in hoja.tablas if t["tipo"] == "revisiones")
                    comprobar(not {"hoja", "tamano"} & set(tabla["claves"]), f"{pre}columnas de la tabla: {tabla['columnas']}")
    print()
    print("TODO PASA" if not fallas else f"{len(fallas)} FALLA(S)")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
