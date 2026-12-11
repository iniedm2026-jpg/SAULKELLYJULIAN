import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8'))
defn=d.get('definition') or d.get('properties',{}).get('definition')
root=sys.argv[2] if len(sys.argv)>2 else None
def texts(o,out):
    if isinstance(o,dict):
        t=o.get('type')
        if t=='TextBlock': out.append('TXT: '+str(o.get('text')))
        elif t and t.startswith('Input.'):
            out.append(f"INPUT {t} id={o.get('id')} label={o.get('label') or o.get('placeholder')} choices={[c.get('title')+'='+str(c.get('value')) for c in o.get('choices',[])]} min={o.get('min')} max={o.get('max')} req={o.get('isRequired')}")
        elif t and t.startswith('Action.'):
            out.append(f"ACTION {t} title={o.get('title')} data={json.dumps(o.get('data'),ensure_ascii=False)}")
        elif t=='FactSet':
            out.append('FACTS: '+'; '.join(f"{f.get('title')} {f.get('value')}" for f in o.get('facts',[])))
        for k,v in o.items():
            if k not in('choices',): texts(v,out)
    elif isinstance(o,list):
        for x in o: texts(x,out)
def walk(acts,path,on):
    for k,v in acts.items():
        on2 = on or (root is None) or k==root
        t=v.get('type')
        if on2 and t in('OpenApiConnectionWebhook','OpenApiConnection') and v['inputs']['host'].get('operationId') in('PostCardAndWaitForResponse','PostMessageToConversation','PostCardToConversation','SendEmailV2','SendEmail'):
            p=v['inputs']['parameters']
            print(f"### {path}/{k} op={v['inputs']['host']['operationId']} limit={v.get('limit')} runAfter={v.get('runAfter')}")
            for kk,vv in p.items():
                if kk in('body/messageBody','body/body/messageBody','body/body/updateMessage','body/updateMessage','body/recipient','body/body/recipient','poster','location','body/recipient/to','body/messageTitle','body/Subject','body/Body','body/To','emailMessage/To','emailMessage/Subject'):
                    print('  ',kk,'=',re.sub(r'\s+',' ',str(vv))[:900])
            card=p.get('body/body/messageBody') if isinstance(p.get('body/body/messageBody'),(dict,list)) else None
            raw=p.get('body/body/messageBody') or p.get('body/messageBody') or p.get('body/cardContent')
            if isinstance(raw,str):
                try: card=json.loads(raw)
                except Exception: card=None
            elif isinstance(raw,dict): card=raw
            if card:
                out=[]; texts(card,out)
                for x in out: print('    ',re.sub(r'\s+',' ',x)[:700])
        if v.get('actions'): walk(v['actions'],path+'/'+k,on2)
        if v.get('else',{}).get('actions'): walk(v['else']['actions'],path+'/'+k+'/ELSE',on2)
        for cn,c in (v.get('cases') or {}).items(): walk(c.get('actions',{}),path+'/'+k+'/'+cn,on2)
walk(defn['actions'],'',False)
