# -*- coding: utf-8 -*-
import re, subprocess, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
src = open("D:/ClaudeTemp/OPPS-final/pp13/prueba/eval/catalogo.py", encoding="utf-8").read()
exec(src[src.index("def sin_coment"):src.index("est = sin_coment")])
F = {(c, p): v for c, p, v in u.formulas(u.cargar(open("D:/ClaudeTemp/OPPS-final/pp16/borradores/scrInicio.pa.yaml", encoding="utf-8").read()))}
f = re.sub(r"Refresh\(\s*\w+\s*\)", "true", sin_coment(F[("tmrAdjOPPS", "OnTimerEnd")][1:]))
R = "{ID:%d,'Full Path':\"%s\",ProyID:{Id:7,Value:\"7\"}}"
C = "OPPSrepositorio/P7"
casos = [("todavía no aparece", [R % (1, C), R % (2, C + "/plano.pdf")], 0),
         ("ya aparecen", [R % (1, C), R % (2, C + "/plano_Adjuntado_OPPS.pdf"), R % (3, C + "/foto_Adjuntado_OPPS.jpg")], 0),
         ("sexta vuelta sin aparecer", [R % (1, C)], 5)]
L = []
for n, repo, v in casos:
    L += ["@OPPSrepositorio=Table(" + ",".join(repo) + ")", "@varIDproySeleccionado=7", '@varAdjOPPSRuta="' + C + '"',
          "@colAdjOPPSExist=Filter(OPPSrepositorio, false)", "@varAdjOPPSVueltas=%d" % v, "@varTmrAdjOPPS=true",
          '@colAdjOPPS=Table({Original:"plano.pdf",Contenido:"",Ext:"pdf",Nuevo:"plano_Adjuntado_OPPS.pdf"},{Original:"foto.jpg",Contenido:"",Ext:"jpg",Nuevo:"foto_Adjuntado_OPPS.jpg"})',
          f + '; "' + n + ' => vuelta " & varAdjOPPSVueltas & ", sigue=" & varTmrAdjOPPS']
open("timer.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
r = subprocess.run(["dotnet", "mut/bin/Release/net8.0/PfxMut16.dll", "timer.txt"], capture_output=True, text=True, encoding="utf-8")
print(r.stdout[:2000])
