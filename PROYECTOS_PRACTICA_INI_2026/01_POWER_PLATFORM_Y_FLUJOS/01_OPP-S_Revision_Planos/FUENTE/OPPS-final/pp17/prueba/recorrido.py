# -*- coding: utf-8 -*-
"""Recorrido con las fórmulas REALES de la pantalla Símbolos PP-17 (y al final el catálogo REAL del editor PP-17), con
el intérprete de Power Fx. Patch(Defaults) se cambia por Collect (el intérprete no tiene Defaults); Reset y Select, por
true; los cuadros de texto son registros {Text}."""
import os, re, subprocess, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

_conv = open("conv.py", encoding="utf-8").read()
exec(_conv.split("if __name__")[0])
SIM = "D:/ClaudeTemp/OPPS-final/pp17/borradores/scrSimbolos.pa.yaml"
_cat = open("catalogo.py", encoding="utf-8").read()
exec(_cat[_cat.index("ED = "):_cat.index("rot = ")])          # bloque e items del editor
exec(_cat[_cat.index("def fila("):_cat.index("NUEVOS = [")])    # fila() y CSV8
F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(SIM, encoding="utf-8").read()))}


def pfx(c, p):
    f = sin_coment(F[(c, p)][1:])
    f = re.sub(r"Patch\(\s*OPPSsimbolos,\s*Defaults\(OPPSsimbolos\),\s*\{([^{}]*)\}\s*\)",
               r'Last(Collect(OPPSsimbolos, {ID: Max(OPPSsimbolos, ID) + 1, Codigo: "", \1}))', f)
    f = re.sub(r"Patch\(\s*OPPSsimbolos,\s*If\(gblGrpEdId = 0, Defaults\(OPPSsimbolos\), LookUp\(OPPSsimbolos, ID = gblGrpEdId\)\),\s*\{([^{}]*)\}\s*\)",
               r"If(gblGrpEdId = 0, Last(Collect(OPPSsimbolos, {ID: Max(OPPSsimbolos, ID) + 1, \1})), Patch(OPPSsimbolos, LookUp(OPPSsimbolos, ID = gblGrpEdId), {\1}))", f)
    f = re.sub(r"\b(Reset|ResetForm)\(\s*\w+\s*\)", "true", f)
    f = re.sub(r"\bSelect\(\s*btnOfiConvertir\s*\)", "true", f)
    f = re.sub(r"NotificationType\.(\w+)", r'"\1"', f)
    assert "Defaults(" not in f, f[:200]
    return f


ov = F[("scrSimbolos", "OnVisible")]
est = sin_coment(arg_de(ov, ov.index("ClearCollect(\n    colSimEstS,")))
arbol = sin_coment(ov[ov.index("ClearCollect(\n    colSimGruposS,"):])
svg = {n: literal(open("D:/ClaudeTemp/OPPS-final/pp17/svg_prueba/" + n, encoding="utf-8").read()) for n in
       ("detector_humo.svg", "estacion_manual_incendio.svg", "sirena_incendio.svg")}
tipo_lista = "Table(" + fila(0, "x") + ")"
VER = ('Concat(SortByColumns(Filter(colSimArbol, T <> "E"), "Ord", SortOrder.Ascending), If(T = "G", "[" & Nom & If(Activo, "", " inactivo") & "]", '
       '"   " & T & ":" & Nom & If(Activo, "", " (inactivo)")), " ## ") & " ## (estándar en el árbol: " & CountRows(Filter(colSimArbol, T = "E")) & ")"')
FILAS = 'Concat(Filter(OPPSsimbolos, Clase in ["Grupo", "Oficial"]), ID & ":" & Clase & ":" & Title & ":" & Grupo & ":" & Codigo & ":" & Estado & ":" & Gira, " ## ")'
L = ["@OPPSsimbolos=Table(" + ",".join(CSV8) + ")", f"@colSimLista=Filter({tipo_lista}, false)",
     f"@colSimEstS={est}", '@colSimGruposS=Filter(Table({Clave:"",Nom:"",Std:false,Id:0,Ord:0,OrdenL:0,Activo:false}), false)',
     '@colSimArbol=Filter(Table({T:"",Clave:"",Nom:"",Std:false,Id:0,Activo:false,OrdenL:0,Ord:0,Dib:""}), false)',
     *declaraciones(CONV)]
for v, val in [("gblSimModo", '""'), ("gblSimTab", '""'), ("gblSimArbolAbiertas", '"|"'), ("gblGrpClave", '""'), ("gblGrpNomEd", '""'),
               ("gblGrpMsg", '""'), ("gblOfiNomEd", '""'), ("gblOfiGrupo", '""'), ("gblOfiDib", '""'), ("gblOfiDibAnt", '""'), ("gblOfiSvgTexto", '""'),
               ("gblOfiSvgConvertido", '""'), ("gblOfiMsg", '""'), ("gblOfiGuardando", "false"), ("gblGrpGuardando", "false"), ("gblGrpEstandar", "false"),
               ("gblGrpActivoEd", "true"), ("gblGrpMsgError", "false"), ("gblOfiGira", "false"), ("gblOfiActivoEd", "true"), ("gblOfiMsgError", "false"),
               ("gblGrpEdId", "0"), ("gblGrpOrdenEd", "0"), ("gblOfiEdId", "0"), ("gblOfiOrdenEd", "0"),
               ("txtGrpNombre", '{Text:""}'), ("txtGrpOrden", '{Text:""}'), ("txtOfiNombre", '{Text:""}'), ("txtOfiOrden", '{Text:""}'), ("txtOfiSvg", '{Text:""}')]:
    L.append(f"@{v}={val}")
gg, og, oc = pfx("btnGrpGuardar", "OnSelect"), pfx("btnOfiGuardar", "OnSelect"), pfx("btnOfiConvertir", "OnSelect")
L.append(f'ClearCollect(colSimLista, OPPSsimbolos); {arbol}; "1 arbol inicial => " & {VER}')
L.append(f'Set(gblGrpEdId, 0); Set(txtGrpNombre, {{Text: "Sistema de alarma contra incendio"}}); Set(txtGrpOrden, {{Text: "1"}}); Set(gblGrpActivoEd, true); {gg}; "2 grupo nuevo => " & gblGrpMsg & " | clave " & gblGrpClave')
L.append(f'Set(gblGrpEdId, 0); Set(txtGrpNombre, {{Text: " alarma "}}); {gg}; "3 grupo con nombre estándar => " & gblGrpMsg')
L.append(f'Set(gblGrpEdId, 0); Set(txtGrpNombre, {{Text: "Sistema de alarma contra INCENDIO"}}); {gg}; "3b grupo repetido => " & gblGrpMsg & " | clave " & gblGrpClave')
L.append(f'Set(gblGrpEdId, 0); Set(gblGrpClave, "g9"); Set(txtGrpNombre, {{Text: "Sistema de alarma contra incendio"}}); Set(gblGrpEdId, 9); "(vuelve al grupo 9)"')
L.append(f'Set(gblOfiEdId, 0); Set(gblOfiGrupo, gblGrpClave); Set(txtOfiNombre, {{Text: "Detector de humo"}}); Set(txtOfiOrden, {{Text: "1"}}); Set(gblOfiDib, ""); Set(gblOfiDibAnt, ""); Set(txtOfiSvg, {{Text: {svg["detector_humo.svg"]}}}); {oc}; "4 convertir => " & gblOfiMsg & " | dib " & Len(gblOfiDib)')
L.append(f'{og}; "5 crear => " & gblOfiMsg & " | id " & gblOfiEdId & " ## " & {FILAS}')
L.append(f'Set(gblOfiEdId, 0); Set(txtOfiNombre, {{Text: "Estación manual de alarma"}}); Set(txtOfiOrden, {{Text: "2"}}); Set(gblOfiDib, ""); Set(gblOfiDibAnt, ""); Set(txtOfiSvg, {{Text: {svg["estacion_manual_incendio.svg"]}}}); {og}; "6 guardar sin convertir => " & gblOfiMsg')
L.append(f'{oc}; {og}; "7 convertir y crear => " & gblOfiMsg & " | id " & gblOfiEdId')
L.append(f'Set(gblOfiEdId, 0); Set(txtOfiNombre, {{Text: "detector DE HUMO"}}); Set(txtOfiSvg, {{Text: {svg["detector_humo.svg"]}}}); {oc}; {og}; "8 nombre repetido => " & gblOfiMsg')
L.append(f'Set(gblOfiEdId, 0); Set(gblOfiGrupo, "Alarma"); Set(gblOfiGira, true); Set(txtOfiNombre, {{Text: "Sirena de incendio"}}); Set(txtOfiOrden, {{Text: "1"}}); Set(txtOfiSvg, {{Text: {svg["sirena_incendio.svg"]}}}); {oc}; {og}; "9 en Alarma, gira => " & gblOfiMsg & " | id " & gblOfiEdId')
L.append(f'With({{o: LookUp(OPPSsimbolos, Title = "Detector de humo")}}, Set(gblOfiEdId, o.ID); Set(gblOfiGrupo, o.Grupo); Set(gblOfiGira, false); Set(gblOfiDib, o.Dibujo); Set(gblOfiDibAnt, o.Dibujo)); Set(txtOfiNombre, {{Text: "Detector de humo fotoeléctrico"}}); Set(txtOfiSvg, {{Text: ""}}); Set(gblOfiSvgConvertido, ""); {og}; "10 renombrar (mismo dibujo) => " & gblOfiMsg & " | id " & gblOfiEdId & " ## " & {FILAS}')
L.append(f'Set(txtOfiSvg, {{Text: {svg["sirena_incendio.svg"]}}}); {oc}; {og}; "11 dibujo nuevo => " & gblOfiMsg & " | id " & gblOfiEdId & " ## " & {FILAS}')
L.append(f'"12 arbol final => " & {VER}')
L += ['@colSimEst=Filter(Table({CodE:"",Cat:"",Nom:"",Dib:"",Gira:false,Ver:false}), false)', '@colSimGrupos=Filter(Table({c:"",n:0,k:""}), false)',
      f"@colSimOtros=Filter({tipo_lista}, false)", '@colSimFilas=Filter(Table({EsCat:false,Cat:"",Ord:0,Cod:"",Nom:"",Col:"",Icono:""}), false)',
      '@colSimbolos=Filter(Table({EsCat:false,Cat:"",Ord:0,Cod:"",Nom:"",Col:"",Icono:""}), false)',
      '@gblSimAbiertas="|Alarma|Sistema de alarma contra incendio|Otros símbolos|"']
L.append(f'ClearCollect(colSimLista, OPPSsimbolos); {bloque} "13 panel del editor => " & Concat({items}, If(EsCat, "[" & Nom & "]", "   " & Nom & " <" & Cod & ">"), " ## ")')
open("recorrido.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
r = subprocess.run(["dotnet", MUT, "recorrido.txt"], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MAXDEPTH": "60"})
omitir = ("Lector de tarjeta", "Lector biométrico <s|e", "Cerradura", "Pulsador", "Luz estrob", "Torniquete", "Cámara con", "Barrera",
          "Detector de lazo", "Dispositivo de salida", "Sensor de contacto", "Sensor de vibr", "Detector de rotura", "Sirena / bocina",
          "Dispositivo de tecn", "Contacto de superficie", "Teclado de alarma <s", "Botón de pánico", "Detector infrarrojo")
for l in r.stdout.splitlines():
    for parte in l.replace(" ## ", "\n      ").split("\n"):
        if not any(o in parte for o in omitir):
            print(parte[:400])
