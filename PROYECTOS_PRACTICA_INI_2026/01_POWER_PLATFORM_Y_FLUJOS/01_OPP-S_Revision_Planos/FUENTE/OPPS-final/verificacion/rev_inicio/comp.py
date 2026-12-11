import sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
o = u.cargar(open("D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrInicio.pa.yaml", encoding="utf-8").read())
n = u.cargar(open("D:/ClaudeTemp/OPPS-final/borradores/scrInicio.pa.yaml", encoding="utf-8").read())
fo = {(c,p): v for c,p,v in u.formulas(o)}
fn = {(c,p): v for c,p,v in u.formulas(n)}
for k in sorted(set(fo)|set(fn)):
    if fo.get(k) != fn.get(k):
        print("DIF", k, "orig" if k in fo else "-", "nuevo" if k in fn else "-")
co = [(a,b,"/".join(r)) for a,b,r in u.controles(o)]
cn = [(a,b,"/".join(r)) for a,b,r in u.controles(n)]
print("controles nuevos:", set(cn)-set(co))
print("controles quitados:", set(co)-set(cn))
# variant/control type changes
