# -*- coding: utf-8 -*-
"""Ejecuta con el intérprete de Power Fx las fórmulas REALES de btnSubirAdjOPPS.OnSelect y frmAgregarAdjOPPS.OnSuccess
(PP-16) con proyectos, archivos y adjuntos de ejemplo. SubmitForm pasa a Set(varEnvio, true); Refresh a true;
OPPSpreCreateMultiples.Run a Llamar (registra los argumentos); Notify registra el mensaje."""
import re
import subprocess
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

src = open("D:/ClaudeTemp/OPPS-final/pp13/prueba/eval/catalogo.py", encoding="utf-8").read()
exec(src[src.index("def sin_coment"):src.index("est = sin_coment")])
N = "D:/ClaudeTemp/OPPS-final/pp16/borradores/scrInicio.pa.yaml"
F = {(c, p): v for c, p, v in u.formulas(u.cargar(open(N, encoding="utf-8").read()))}


def prep(f):
    f = sin_coment(f[1:])
    f = re.sub(r"SubmitForm\(\s*frmAgregarAdjOPPS\s*\)", "Set(varEnvio, true)", f)
    f = re.sub(r"ResetForm\(\s*\w+\s*\)", "true", f)
    f = re.sub(r"Refresh\(\s*\w+\s*\)", "true", f)
    f = re.sub(r"NotificationType\.(\w+)", r'"\1"', f)
    f = f.replace("OPPSpreCreateMultiples.Run(", "Llamar(").replace("Self.LastSubmit", "First('OPP-S trazabilidad')")
    f = f.replace("User().Email", '"especialista@x.com"')
    # JSON() no existe en el intérprete abierto: se cambia por un texto con los mismos datos (solo para ver el contenido).
    f, n = re.subn(r'JSON\(\s*ForAll\(\s*colAdjOPPS,\s*\{\s*Adjunto: Original, Nombre: Nuevo, Tipo: "Adjuntado por OPPS"\s*\}\s*\)\s*\)',
                   '"[" & Concat(colAdjOPPS, "{Adjunto:" & Original & ",Nombre:" & Nuevo & ",Tipo:Adjuntado por OPPS}", ",") & "]"', f)
    assert n in (0, 1)
    return f


subir = prep(F[("btnSubirAdjOPPS", "OnSelect")])
exito = prep(F[("frmAgregarAdjOPPS", "OnSuccess")])
REPO = "{ID:%d,'Full Path':\"%s\",'File name with extension':\"x\",ProyID:{Id:%d,Value:\"%d\"},ImgPDF:\"\",editcreate:\"\",NameFilter:\"\"}"
PROY = ('{ID:7,No:"P7_Diseño final ACP_01_11_2026_10_00",Descripcion:"Edificio 7",Seguimiento:"s",Estado:{Value:"%s"},'
        'ConceptualFinal:{Value:"Diseño final ACP"},Supervisor_OPPS:{Id:1,Value:"sup@x.com"},Encargado_OPPS:{Id:2,Value:"esp@x.com"},'
        'Encargado_INI:{Id:3,Value:"ini@x.com"},Recibido_OPPS:Date(2026,11,2),Devuelto_OPPS:If(false,Date(2000,1,1)),Fecha_vencimiento:Date(2026,11,20),'
        'Dias_Faltantes:"5",ComentariosAprobadosRechazados:{Value:""}}')
CARP = "OPPSrepositorio/P7_Diseño final ACP_01_11_2026_10_00"
BASE = [REPO % (1, CARP, 7, 7), REPO % (2, CARP + "/plano.pdf", 7, 7), REPO % (3, CARP + "/foto_img.svg", 7, 7),
        REPO % (4, "OPPSrepositorio/Otro/plano_Adjuntado_OPPS.pdf", 9, 9)]
CASOS = [
    ("ok: pdf + JPG", "En revisión", "OPPS", BASE, ["plano.pdf", "Foto.JPG"]),
    ("ok: Comentarios rechazados, varios puntos", "Comentarios rechazados", "OPPS", BASE, ["plano.v2.final.PDF"]),
    ("ya existe (otra mayúscula)", "En revisión", "OPPS", BASE + [REPO % (5, CARP + "/Plano_Adjuntado_OPPS.PDF", 7, 7)], ["plano.pdf"]),
    ("tipo no permitido", "En revisión", "OPPS", BASE, ["plano.pdf", "datos.xlsx", "sinextension"]),
    ("sin archivos", "En revisión", "OPPS", BASE, []),
    ("estado Completado", "Completado", "OPPS", BASE, ["plano.pdf"]),
    ("usuario INI", "En revisión", "INI", BASE, ["plano.pdf"]),
    ("repetidos entre los elegidos", "En revisión", "OPPS", BASE, ["a.pdf", "A.PDF"]),
    ("sin carpeta", "En revisión", "OPPS", [REPO % (4, "OPPSrepositorio/Otro/x.pdf", 9, 9)], ["plano.pdf"]),
]
TRAZA = ("Table({ID:1,Title:\"P7\",ProyectoID:0,Descripcion:\"\",Estado:\"\",ConceptualFinal:\"\",Seguimiento:\"\",SupervisorOPPS:\"\","
         "EncargadoOPPS:\"\",EncargadoINI:\"\",RecibidoOPPS:Date(2000,1,1),DevueltoOPPS:Date(2000,1,1),FechaVencimiento:Date(2000,1,1),DiasFaltantes:\"\","
         "ComentariosAprobadosRechazados:\"\",FechaCambio:Now(),FechaCambioTexto:\"\",FechaHoraCambioTexto:\"\",ModificadoPor:\"\","
         "TipoAdjuntos:\"\",CantidadAdjuntos:0,AdjuntosJSON:\"\",Comentarios:\"\",ComentariosRechazados:\"\",CantidadComentarios:0,CantidadRechazados:0})")
lineas = []
for nombre, est, uni, repo, adj in CASOS:
    adjt = "Table(" + ",".join('{Name:"%s",Value:"blob:%s"}' % (a, a) for a in adj) + ")" if adj else 'Filter(Table({Name:"",Value:""}), false)'
    lineas += [
        "@OPPSproyectos=Table(" + PROY % est + ")",
        "@OPPSrepositorio=Table(" + ",".join(repo) + ")",
        "@varIDproySeleccionado=7", '@varUserUnidad="' + uni + '"', "@varSubiendoAdjOPPS=false", "@varEnvio=false",
        "@varAdjOPPSProy=First(OPPSproyectos)", "@colAdjOPPSExist=Filter(OPPSrepositorio, false)", '@varAdjOPPSRuta=""',
        '@colAdjOPPS=Filter(Table({Original:"",Contenido:"",Ext:"",Nuevo:""}), false)',
        "@DataCardValueAdjOPPS2={Attachments: " + adjt + "}",
        "@'OPP-S trazabilidad'=" + TRAZA,
        "@verAgregarAdjOPPS=true", "@varAdjOPPSVueltas=0", "@varTmrAdjOPPS=false",
        f'{subir}; "{nombre} => envía=" & varEnvio & " | subiendo=" & varSubiendoAdjOPPS & " | ruta=" & varAdjOPPSRuta & " | nombres=" & Concat(colAdjOPPS, Nuevo, ", ")',
    ]
    if nombre.startswith("ok"):
        lineas.append(f'{exito}; With({{r: First(\'OPP-S trazabilidad\')}}, "registro => " & r.Estado & " | " & r.Title & " | " & r.ProyectoID & " | " & r.Seguimiento & " | por " & r.ModificadoPor & " | " & r.FechaHoraCambioTexto & " | tipo " & r.TipoAdjuntos & " | n " & r.CantidadAdjuntos & " | INI " & r.EncargadoINI & " | vence " & Text(r.FechaVencimiento, "yyyy-mm-dd") & " | JSON " & r.AdjuntosJSON & " | ventana=" & verAgregarAdjOPPS & " timer=" & varTmrAdjOPPS)')
open("logica.txt", "w", encoding="utf-8").write("\n".join(lineas) + "\n")
r = subprocess.run(["dotnet", "mut/bin/Release/net8.0/PfxMut16.dll", "logica.txt"], capture_output=True, text=True, encoding="utf-8")
for l in r.stdout.splitlines() + r.stderr.splitlines():
    print(l[:700])
