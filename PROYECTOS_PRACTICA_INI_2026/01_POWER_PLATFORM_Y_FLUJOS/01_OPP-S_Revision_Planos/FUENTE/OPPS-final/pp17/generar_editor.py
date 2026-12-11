# -*- coding: utf-8 -*-
"""PP-17 (30/11/2026), editor, sobre la publicada 20261130T191559Z. Última vez que se pega el editor: desde ahora los
grupos y los símbolos oficiales se crean en la pantalla Símbolos (lista OPPSsimbolos, columnas Clase, Grupo, Dibujo y
Gira). Solo cambia el armado del catálogo (OnVisible) y qué símbolos se pueden girar (sldRot_3); el dibujo, la edición,
el guardado y la leyenda no cambian:
- colSimGrupos: los 3 grupos estándar, los creados en Símbolos (Clase "Grupo", activos, por Orden) y "Otros símbolos".
- Los símbolos oficiales de la lista (Clase "Oficial") se suman a colSimEst con su plantilla (Dibujo): se dibujan igual
  que los 22 estándar (los 4 lugares que dibujan buscan la plantilla en colSimEst). Los inactivos o reemplazados se
  siguen dibujando donde ya se colocaron, pero no salen en el panel.
- «Otros símbolos» deja fuera las filas de grupos y de símbolos oficiales.
- sldRot_3: además de los de siempre, giran los oficiales marcados con Gira = "Sí"."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/pp17/pub_editor.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp17/borradores/scrEditorImagenFinal_2.pa.yaml"
NL = chr(10)
t = open(PUB, encoding="utf-8").read()


def rep(t, a, b, n=1):
    c = t.count(a)
    if c != n:
        raise SystemExit(f"se esperaban {n} y hay {c}: {a[:120]}")
    return t.replace(a, b)


# 1) Grupos y símbolos oficiales de la lista.
t = rep(t, """        ClearCollect(colSimLista, OPPSsimbolos);
""", """        ClearCollect(colSimLista, OPPSsimbolos);
        // Grupos del panel: los 3 estándar, los creados en la pantalla Símbolos (Clase "Grupo", activos, por Orden) y
        // "Otros símbolos" al final. k: clave del grupo en la columna Grupo de los símbolos oficiales.
        ClearCollect(
            colSimGrupos,
            Table({ c: "Control de acceso", n: 1, k: "Control de acceso" }, { c: "Alarma", n: 2, k: "Alarma" }, { c: "Video", n: 3, k: "Video" }),
            With(
                { zg: SortByColumns(Filter(colSimLista, Clase = "Grupo" && Estado <> "Inactivo"), "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending) },
                ForAll(Sequence(CountRows(zg)) As i, { c: Index(zg, i.Value).Title, n: 3 + i.Value, k: "g" & Index(zg, i.Value).ID })
            ),
            { c: "Otros símbolos", n: 9999, k: "-" }
        );
        // Símbolos oficiales creados en la pantalla Símbolos: se suman a los estándar con su plantilla. Van todos (también
        // los inactivos y los reemplazados, para que se sigan dibujando donde ya se colocaron); en el panel solo salen los
        // activos de grupos activos (Ver y Cat).
        Collect(
            colSimEst,
            ForAll(
                SortByColumns(Filter(colSimLista, Clase = "Oficial" && !IsBlank(Codigo) && !IsBlank(Dibujo)), "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending) As o,
                { CodE: o.Codigo, Cat: LookUp(colSimGrupos, k = o.Grupo, c), Nom: o.Title, Dib: o.Dibujo, Gira: o.Gira = "Sí", Ver: !(o.Estado in ["Inactivo", "Reemplazado"]) }
            )
        );
""")
# 2) «Otros símbolos»: sin las filas de grupos ni de símbolos oficiales.
t = rep(t, """ClearCollect(colSimOtros, Filter(colSimLista, Estado <> "Inactivo"));""",
        """ClearCollect(colSimOtros, Filter(colSimLista, Estado <> "Inactivo" && !(Clase in ["Grupo", "Oficial"])));""")
# 3) Filas del panel de los estándar y oficiales: solo los que se ven, ordenados por grupo.
t = rep(t, """            ForAll(
                Sequence(CountRows(colSimEst)) As i,
                With(
                    { se: Index(colSimEst, i.Value) },
                    {
                        EsCat: false,
                        Cat: se.Cat,
                        Ord: Switch(se.Cat, "Control de acceso", 1, "Alarma", 2, 3) * 1000 + i.Value,""",
        """            With(
                { zl: Filter(colSimEst, Coalesce(Ver, true) && !IsBlank(Cat)) },
            ForAll(
                Sequence(CountRows(zl)) As i,
                With(
                    { se: Index(zl, i.Value) },
                    {
                        EsCat: false,
                        Cat: se.Cat,
                        Ord: LookUp(colSimGrupos, c = se.Cat, n) * 1000 + i.Value,""")
t = rep(t, """                        ))))
                    }
                )
            ),
            With(
                {
                    lst: SortByColumns(""", """                        ))))
                    }
                )
            )),
            With(
                {
                    lst: SortByColumns(""")
t = rep(t, "                                Ord: 4 * 1000 + i.Value,", "                                Ord: 9999 * 1000 + i.Value,")
# 4) Carpetas: las de colSimGrupos que tienen símbolos.
t = rep(t, """Filter(Table({ c: "Control de acceso", n: 1 }, { c: "Alarma", n: 2 }, { c: "Video", n: 3 }, { c: "Otros símbolos", n: 4 }), !IsEmpty(Filter(colSimFilas, Cat = c))),""",
        """Filter(colSimGrupos, !IsEmpty(Filter(colSimFilas, Cat = c))),""")
# 5) Girar: también los oficiales con Gira = "Sí".
t = rep(t, """"e:cctv"]))""", """"e:cctv"] || LookUp(colSimEst, CodE = LookUp(colFormas, Id = gblSel, Tipo), Gira)))""", 2)

_, ctr, prob = u.validar(t, "scrEditorImagenFinal_2")
errs = u.validar_esquema(u.cargar(t))
print(f"scrEditorImagenFinal_2: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
open(OUT, "w", encoding="utf-8", newline="").write(t)
print("bytes", len(t.encode("utf-8")), "chars", len(t))
