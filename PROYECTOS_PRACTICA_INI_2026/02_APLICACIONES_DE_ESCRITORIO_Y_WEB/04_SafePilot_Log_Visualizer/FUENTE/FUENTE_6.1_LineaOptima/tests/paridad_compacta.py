"""Mismo log, mismas opciones: comparar todos los campos antes y después."""
import sys,json,math,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from processing.parser import parse_log_file,ParseOptions
path=sys.argv[1]
started=time.perf_counter()
a=parse_log_file(path,ParseOptions())
b=parse_log_file(path,ParseOptions(),compact=True)
counts={}
for kind in ('navigation','ais','events'):
    aa,bb=getattr(a,kind),getattr(b,kind)
    assert len(aa)==len(bb),(kind,len(aa),len(bb))
    counts[kind]=len(aa)
    for i,(x,y) in enumerate(zip(aa,bb)):
        assert tuple(x)==tuple(y),(kind,i,'keys')
        for key in x:
            left,right=x[key],y[key]
            ok=left==right or (isinstance(left,float) and isinstance(right,float) and math.isnan(left) and math.isnan(right))
            assert ok,(kind,i,key,left,right)
assert a.counts==b.counts
for field in a.metadata:
    if field!='Processed_At_Local':assert a.metadata[field]==b.metadata[field],field
assert set(a.vessels)==set(b.vessels)
for key in a.vessels:
    for field in a.vessels[key]:
        if field!='Processed_At_Local':assert a.vessels[key][field]==b.vessels[key][field],(key,field)
report={'log':path,'counts':counts,'all_fields_equal':True,'vessels_equal':True,'seconds':round(time.perf_counter()-started,3)}
Path(__file__).resolve().parents[2].joinpath('paridad_compacta.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
