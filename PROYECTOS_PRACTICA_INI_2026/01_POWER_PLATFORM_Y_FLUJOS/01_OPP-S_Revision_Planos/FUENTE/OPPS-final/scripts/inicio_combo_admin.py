# -*- coding: utf-8 -*-
"""27/10 (tarde): scrInicio completa, a partir de la versión que hoy tiene la app.

- OnVisible: lista del combo de Admin con todos los encargados de OPPSencargados (sin el pegado repetido
  que quedó en la app). Cada fila trae Etiqueta lista para mostrar, porque el combo moderno no admite
  funciones en ItemDisplayText.
- cmbPersonaAdminInicio.ItemDisplayText = ThisItem.Etiqueta.
- btnActualizarInicio_2.Visible = varEsINI ("Crear nuevo proyecto" solo para INI).
Todo lo demás de la pantalla queda igual.
"""
import os
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

VERSION = sys.argv[1] if len(sys.argv) > 1 else "20261027T180226Z"
SRC = f"D:/ClaudeTemp/OPPS-final/app_actual/{VERSION}/Src"
SALIDA = "D:/ClaudeTemp/OPPS-final/borradores_v2/scrInicio.pa.yaml"
SUELTAS = "D:/ClaudeTemp/OPPS-final/borradores_v2/admin_combo"

ON_VISIBLE = '''If(lblEstadoInicio_1.Visible=true,Set(timerSCRInicio,true));
Set(timerSCRInicio,false);
Set(timerSCRInicio,true);
// Lista del combo de Admin (cmbPersonaAdminInicio): todos los encargados de OPPSencargados.
// Quien es Admin se verifica en App.OnStart (varEsAdmin); el combo solo se ve si lo es.
// La lista se arma siempre: el OnStart no bloquea la app y puede terminar después.
// Una persona con varias filas (OPPS y Admin) aparece una sola vez, con sus secciones.
// Etiqueta es el texto del combo (ItemDisplayText no admite funciones).
ClearCollect(
    colEncargadosAdmin,
    AddColumns(OPPSencargados, CorreoMin, Lower(Email))
);
ClearCollect(
    colPersonasAdmin,
    {Correo: "", Nombre: "(Mis proyectos)", Secciones: "", Etiqueta: "(Mis proyectos)"},
    {Correo: "*", Nombre: "(Todas las personas)", Secciones: "", Etiqueta: "(Todas las personas)"}
);
Collect(
    colPersonasAdmin,
    Sort(
        ForAll(
            Filter(
                Distinct(colEncargadosAdmin, CorreoMin),
                !IsBlank(Value)
            ) As c,
            With(
                {
                    nombre: Coalesce(
                        LookUp(
                            colEncargadosAdmin,
                            CorreoMin = c.Value,
                            Encargado.DisplayName
                        ),
                        c.Value
                    ),
                    secciones: Concat(
                        Filter(
                            colEncargadosAdmin,
                            CorreoMin = c.Value
                        ),
                        Seccion.Value,
                        ", "
                    )
                },
                {
                    Correo: c.Value,
                    Nombre: nombre,
                    Secciones: secciones,
                    Etiqueta: nombre & " (" & secciones & ")"
                }
            )
        ),
        Nombre,
        SortOrder.Ascending
    )
);
// Si la persona elegida ya no está en la lista, se vuelve a "(Mis proyectos)".
If(
    !IsBlank(varPersonaAdmin.Correo) &&
    IsBlank(LookUp(colPersonasAdmin, Correo = varPersonaAdmin.Correo, Correo)),
    Set(varPersonaAdmin, Blank())
)'''
ITEM_DISPLAY = "ThisItem.Etiqueta"
VISIBLE_BOTON = '''// Solo integrantes de INI (Seccion INI en OPPSencargados).
varEsINI'''


def bloque(formula, sangria):
    lineas = ("=" + formula).split("\n")
    return "|-\n" + "\n".join(" " * sangria + l if l else "" for l in lineas)


def construir():
    t = open(f"{SRC}/scrInicio.pa.yaml", encoding="utf-8").read()
    # OnVisible completo: desde su clave hasta "Children:" de la pantalla.
    m = re.search(r"(?ms)^      OnVisible: .*?(?=^    Children:)", t)
    if not m or t.count("      OnVisible: ") != 1:
        raise SystemExit("No se encontró un único OnVisible de scrInicio")
    t = t[:m.start()] + "      OnVisible: " + bloque(ON_VISIBLE, 8) + "\n" + t[m.end():]
    cambios = []
    combo = re.search(r"(?ms)^ +- cmbPersonaAdminInicio:.*?^ +ItemDisplayText: [^\n]*\n", t).group(0)
    vieja = re.search(r"(?m)^ +ItemDisplayText: [^\n]*\n", combo).group(0)
    cambios.append((combo, combo.replace(vieja, vieja.split("ItemDisplayText:")[0] + f"ItemDisplayText: ={ITEM_DISPLAY}\n")))
    boton = re.search(r"(?ms)^ +- btnActualizarInicio_2:.*?^ +Width: [^\n]*\n", t).group(0)
    vis = re.search(r"(?ms)^( +)Visible: (?:\|-\n(?:\1  [^\n]*\n)+|[^\n]*\n)", boton)
    if not vis:
        raise SystemExit("btnActualizarInicio_2 sin Visible")
    sang = len(vis.group(1))
    cambios.append((boton, boton.replace(vis.group(0), " " * sang + "Visible: " + bloque(VISIBLE_BOTON, sang + 2) + "\n")))
    return u.reemplazar(t, cambios, "scrInicio")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    texto = construir()
    doc, ctr, prob = u.validar(texto, "scrInicio")
    prob += u.validar_esquema(doc)
    otros = set()
    for f in os.listdir(SRC):
        if f.endswith(".pa.yaml") and f != "scrInicio.pa.yaml" and not f.startswith("_"):
            d = u.cargar(open(f"{SRC}/{f}", encoding="utf-8").read())
            if "Screens" in d:
                otros |= {n for n, _, _ in u.controles(d)}
    prob += [f"Nombre repetido en otra pantalla: {n}" for n, _, _ in ctr if n in otros]
    print(f"scrInicio: {len(ctr)} controles, {len(prob)} problemas")
    for p in prob:
        print("  -", p)
    if prob:
        raise SystemExit(1)
    open(SALIDA, "w", encoding="utf-8", newline="\n").write(texto)
    os.makedirs(SUELTAS, exist_ok=True)
    for nombre, f in (("OnVisible.txt", ON_VISIBLE), ("ItemDisplayText.txt", ITEM_DISPLAY), ("Visible.txt", None)):
        if f is not None:
            open(f"{SUELTAS}/{nombre}", "w", encoding="utf-8", newline="\n").write(f + "\n")
    print("Escrito:", SALIDA)
