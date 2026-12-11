import json,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
defn=d.get('definition') or d.get('properties',{}).get('definition')
print('TRIGGERS:')
for k,v in defn['triggers'].items():
    print(' ',k,v.get('type'),v.get('kind'),json.dumps(v.get('recurrence') or v.get('inputs',{}).get('schema') or v.get('inputs'),ensure_ascii=False)[:600])
def walk(acts,dep):
    # order by runAfter topologically roughly
    for k,v in acts.items():
        t=v.get('type'); ra=v.get('runAfter',{})
        extra=''
        if t=='Foreach': extra=' foreach='+str(v.get('foreach'))[:150]
        if t in('If',): extra=' expr='+json.dumps(v.get('expression'),ensure_ascii=False)[:300]
        if t=='Switch': extra=' on='+str(v.get('expression'))[:150]
        if t=='Until': extra=' until='+str(v.get('expression'))[:200]
        op=''
        if t in('OpenApiConnection','OpenApiConnectionWebhook'):
            op=' op='+v['inputs']['host'].get('operationId','')
        ra_s=','.join(f"{a}:{'/'.join(s)}" for a,s in ra.items())
        print('  '*dep+f"- {k} [{t}{op}] after({ra_s}){extra}")
        if v.get('actions'): walk(v['actions'],dep+1)
        if v.get('else',{}).get('actions'):
            print('  '*dep+'  ELSE:'); walk(v['else']['actions'],dep+1)
        for cn,c in (v.get('cases') or {}).items():
            print('  '*dep+f'  CASE {cn} = {c.get("case")}'); walk(c.get('actions',{}),dep+1)
        if 'default' in v and v['default'].get('actions'):
            print('  '*dep+'  DEFAULT:'); walk(v['default']['actions'],dep+1)
walk(defn['actions'],0)
