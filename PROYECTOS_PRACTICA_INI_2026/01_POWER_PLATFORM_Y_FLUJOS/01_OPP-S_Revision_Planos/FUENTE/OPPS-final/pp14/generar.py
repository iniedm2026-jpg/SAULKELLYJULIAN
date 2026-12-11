# -*- coding: utf-8 -*-
"""PP-14 (26/11/2026) sobre la publicada 20261126T194400Z (PP-13). Solo cambia scrEditorImagenFinal_2.OnVisible:
«Otros símbolos» muestra siempre los 8 de siempre, aunque la lista OPPSsimbolos no los tenga (vacía, sin esas filas,
filas inactivas o editadas). Si la lista los tiene activos, salen de la lista como antes (sin repetirse)."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T194400Z/Src/scrEditorImagenFinal_2.pa.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp14/borradores/scrEditorImagenFinal_2.pa.yaml"
NL = chr(10)

t = open(PUB, encoding="utf-8").read()
t = NL.join(l for l in t.split(NL) if not l.startswith("#")).lstrip(NL)


def rep(t, a, b, n=1):
    c = t.count(a)
    if c != n:
        raise SystemExit(f"se esperaban {n} y hay {c}: {a[:100]}")
    return t.replace(a, b)


VIEJOS = [("lector", "Lector de acceso (Prox.)"), ("contacto", "Contacto magnético"), ("camara", "Cámara fija"),
          ("camaraI", "Cámara PTZ"), ("teclado", "Teclado de alarma"), ("sirena", "Sirena de Puerta de Emergencia"),
          ("presencia", "Sensor de presencia"), ("biometrico", "Lector biométrico")]
filas = ("," + NL + "                        ").join(
    '{ c: "%s", n: "%s", o: %d }' % (c, n, i - len(VIEJOS)) for i, (c, n) in enumerate(VIEJOS))

t = rep(t, """        ClearCollect(colSimLista, OPPSsimbolos);
        ClearCollect(
            colSimFilas,""", """        ClearCollect(colSimLista, OPPSsimbolos);
        // colSimOtros: "Otros símbolos" = los activos de la lista y, siempre, los 8 de siempre (los que no estén activos
        // en la lista van primero, con su nombre de antes; su miniatura y su color salen del Switch de abajo).
        ClearCollect(colSimOtros, Filter(colSimLista, Estado <> "Inactivo"));
        Collect(
            colSimOtros,
            ForAll(
                Filter(
                    Table(
                        """ + filas + """
                    ),
                    IsEmpty(Filter(colSimLista, Estado <> "Inactivo" && Codigo = c))
                ),
                { Codigo: c, Title: n, Orden: o }
            )
        );
        ClearCollect(
            colSimFilas,""")
t = rep(t, """                    lst: SortByColumns(
                        Filter(colSimLista, Estado <> "Inactivo"),""", """                    lst: SortByColumns(
                        colSimOtros,""")

_, ctr, prob = u.validar(t, "scrEditorImagenFinal_2")
errs = u.validar_esquema(u.cargar(t))
print(f"scrEditorImagenFinal_2: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
open(OUT, "w", encoding="utf-8", newline="").write(t)
print("bytes", len(t.encode("utf-8")), "chars", len(t))
