import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
items=d['value'] if isinstance(d,dict) and 'value' in d else d
for it in items:
    print(it.get('ID'), repr(it.get('Dias_Faltantes')), it.get('Fecha_vencimiento'), it.get('Recibido_OPPS'), it.get('Created'), (it.get('Estado') or {}).get('Value') if isinstance(it.get('Estado'),dict) else it.get('Estado'), it.get('No'))
