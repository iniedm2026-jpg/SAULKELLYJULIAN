# -*- coding: utf-8 -*-
"""Ejecuta las fórmulas REALES del catálogo del editor PP-17 (OnVisible: colSimEst, colSimGrupos, símbolos oficiales,
colSimOtros, colSimFilas, colSimbolos; y galSimbolos_3.Items) con listas OPPSsimbolos de ejemplo."""
import json, os, re, subprocess, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402
exec(open("conv.py", encoding="utf-8").read().split("def literal")[0])
MUT = "D:/ClaudeTemp/OPPS-final/pp16/prueba/mut/bin/Release/net8.0/PfxMut16.dll"
ED = "D:/ClaudeTemp/OPPS-final/pp17/borradores/scrEditorImagenFinal_2.pa.yaml"
F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(ED, encoding="utf-8").read()))}
ov = F[("scrEditorImagenFinal_2", "OnVisible")]
ini = ov.index("ClearCollect(\n    colSimEst,")
fin = ov.index("ClearCollect(\n    colSimbolos,")
fin = ov.index(");", fin) + 2
bloque = sin_coment(ov[ini:fin]).replace("ClearCollect(colSimLista, OPPSsimbolos);", "")
items = sin_coment(F[("galSimbolos_3", "Items")][1:])
rot = sin_coment(F[("sldRot_3", "DisplayMode")][1:]).replace("DisplayMode.Edit", "\"E\"").replace("DisplayMode.Disabled", "\"D\"")
conv = json.load(open("conv_salida.json", encoding="utf-8"))
D = {k: v[3:] for k, v in conv.items() if v.startswith("OK|")}


def fila(i, t, cod="", forma="", color="", letra="", orden=0, estado="Activo", clase="", grupo="", dib="", gira=""):
    q = lambda s: '"' + str(s).replace('"', '""') + '"'
    return (f"{{ID:{i},Title:{q(t)},Codigo:{q(cod)},Forma:{q(forma)},Color:{q(color)},Letra:{q(letra)},ColorLetra:\"\",Orden:{orden},"
            f"Estado:{q(estado)},Clase:{q(clase)},Grupo:{q(grupo)},Dibujo:{q(dib)},Gira:{q(gira)}}}")


CSV8 = [fila(i + 1, n, c, f, col, orden=i + 1) for i, (n, c, f, col) in enumerate([
    ("Lector de acceso (Prox.)", "lector", "cuadrado", "#FFD700"), ("Contacto magnético", "contacto", "cuadrado", "#22B14C"),
    ("Cámara fija", "camara", "triangulo", "#D13438"), ("Cámara PTZ", "camaraI", "circulo", "#D13438"),
    ("Teclado de alarma", "teclado", "circulo", "#0078D4"), ("Sirena de Puerta de Emergencia", "sirena", "estrella", "#8B2FC9"),
    ("Sensor de presencia", "presencia", "anillo", "#FFFFFF"), ("Lector biométrico", "biometrico", "cuadrado", "#FF69B4")])]
NUEVOS = [
    fila(50, "Sistema de alarma contra incendio", orden=1, clase="Grupo"),
    fila(51, "Estación manual de alarma", "s|e:o51||#000000|e", orden=1, clase="Oficial", grupo="g50", dib=D["estacion_manual_incendio.svg"], gira="No"),
    fila(52, "Detector de humo", "s|e:o52||#000000|e", orden=2, clase="Oficial", grupo="g50", dib=D["detector_humo.svg"], gira="No"),
    fila(53, "Sirena de incendio", "s|e:o53||#000000|e", orden=3, clase="Oficial", grupo="g50", dib=D["sirena_incendio.svg"], gira="Sí"),
    fila(54, "Sirena exterior", "s|e:o54||#000000|e", orden=1, clase="Oficial", grupo="Alarma", dib=D["sirena_incendio.svg"], gira="Sí"),
    fila(55, "Detector viejo (inactivo)", "s|e:o55||#000000|e", orden=4, estado="Inactivo", clase="Oficial", grupo="g50", dib=D["detector_humo.svg"]),
    fila(56, "Grupo inactivo", orden=2, estado="Inactivo", clase="Grupo"),
    fila(57, "Símbolo de grupo inactivo", "s|e:o57||#000000|e", orden=1, clase="Oficial", grupo="g56", dib=D["detector_humo.svg"]),
    fila(58, "Estación (versión anterior)", "s|e:o58||#000000|e", orden=1, estado="Reemplazado", clase="Oficial", grupo="g50", dib=D["estacion_manual_incendio.svg"]),
    fila(59, "Mi genérico", "s|hexagono|H|#000000|1", "hexagono", "#00FF00", "H", orden=9),
]
LISTAS = {"solo_genericos": CSV8, "con_grupos_y_oficiales": CSV8 + NUEVOS}
tipo_lista = "Table(" + fila(0, "x") + ")"
lin = []
for nombre, filas in LISTAS.items():
    lin += [
        "@colSimLista=Table(" + ",".join(filas) + ")",
        '@colSimEst=Filter(Table({CodE:"",Cat:"",Nom:"",Dib:"",Gira:false,Ver:false}), false)',
        '@colSimGrupos=Filter(Table({c:"",n:0,k:""}), false)',
        f"@colSimOtros=Filter({tipo_lista}, false)",
        '@colSimFilas=Filter(Table({EsCat:false,Cat:"",Ord:0,Cod:"",Nom:"",Col:"",Icono:""}), false)',
        '@colSimbolos=Filter(Table({EsCat:false,Cat:"",Ord:0,Cod:"",Nom:"",Col:"",Icono:""}), false)',
        '@gblSimAbiertas="|Control de acceso|Alarma|Video|Sistema de alarma contra incendio|Grupo inactivo|Otros símbolos|"',
        '@colFormas=Table({Id:1,Tipo:"s|e:o53||#000000|e",Ang:0},{Id:2,Tipo:"s|e:o52||#000000|e",Ang:0},{Id:3,Tipo:"s|e:barrera||#000000|e",Ang:0},{Id:4,Tipo:"s|e:pulsador||#000000|e",Ang:0})',
        "@gblSel=0",
        bloque + f' "{nombre} => est=" & CountRows(colSimEst) & " ## " & Concat({items}, If(EsCat, "[" & Nom & "]", "   " & Nom & " <" & Cod & ">"), " ## ")',
    ]
    for sel in (1, 2, 3, 4):
        lin.append(f"Set(gblSel, {sel}); \"gira {sel} => \" & ({rot} = \"E\")")
open("catalogo.txt", "w", encoding="utf-8").write("\n".join(lin) + "\n")
r = subprocess.run(["dotnet", MUT, "catalogo.txt"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MAXDEPTH": "60"})
for l in r.stdout.splitlines():
    l = l.replace(" ## ", "\n      ")
    print(l[:3000])
