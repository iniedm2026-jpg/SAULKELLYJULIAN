# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys, json, os
sys.path.insert(0,'scripts')
from validate_cli import compare_resaved
from produce import names
res={}
for n in names()+['ENSAMBLAJE']:
    orig='deliver/ENSAMBLAJE/MAQUETA_1906_ENSAMBLADA.3mf' if n=='ENSAMBLAJE' else 'deliver/3MF_POR_PIEZA/%s.3mf'%n
    rp='valid_tmp/reopen/%s_resaved.3mf'%n
    cmp=compare_resaved(n,orig,rp)
    ok=len(cmp)==(30 if n=='ENSAMBLAJE' else 1) and all(c['ok'] for c in cmp)
    res[n]=dict(ok=ok,objects=cmp)
    print(n,ok,len(cmp),'max dev %.2e'%max(c['max_vertex_dev_mm'] for c in cmp),'paint mismatches',sum(c['paint_mismatch'] for c in cmp),'painted',sum(c['painted'] for c in cmp),'same_order',all(c['same_order'] for c in cmp),flush=True)
json.dump(res,open('deliver_valid_reopen.json','w'),indent=1)
