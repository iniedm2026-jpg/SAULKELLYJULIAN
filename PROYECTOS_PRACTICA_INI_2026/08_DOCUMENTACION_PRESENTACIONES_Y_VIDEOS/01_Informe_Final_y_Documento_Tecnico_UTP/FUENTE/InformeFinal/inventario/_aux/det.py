import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
defn=d.get('definition') or d.get('properties',{}).get('definition')
names=set(sys.argv[2].split(',')) if len(sys.argv)>2 and sys.argv[2] else None
lim=int(sys.argv[3]) if len(sys.argv)>3 else 2500
def clean(o):
    if isinstance(o,dict):
        return {k:clean(v) for k,v in o.items() if k not in('host','authentication','metadata')}
    if isinstance(o,list): return [clean(x) for x in o]
    return o
def walk(acts,path):
    for k,v in acts.items():
        if names is None or k in names or any(n.endswith('*') and k.startswith(n[:-1]) for n in names):
            inp=clean(v.get('inputs'))
            extra={x:v[x] for x in ('expression','foreach','limit','runtimeConfiguration','description') if x in v}
            rp=(v.get('inputs') or {}).get('retryPolicy') if isinstance(v.get('inputs'),dict) else None
            print(f"### {path}/{k} [{v.get('type')}]")
            if extra: print('  extra:',json.dumps(extra,ensure_ascii=False)[:lim])
            print('  inputs:',json.dumps(inp,ensure_ascii=False)[:lim])
        if v.get('actions'): walk(v['actions'],path+'/'+k)
        if v.get('else',{}).get('actions'): walk(v['else']['actions'],path+'/'+k+'/ELSE')
        for cn,c in (v.get('cases') or {}).items(): walk(c.get('actions',{}),path+'/'+k+'/'+cn)
        if v.get('default',{}).get('actions'): walk(v['default']['actions'],path+'/'+k+'/DEFAULT')
walk(defn['actions'],'')
