import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
items=d['value'] if isinstance(d,dict) and 'value' in d else d
print(len(items))
print(sorted(items[0].keys())[:80])
for it in items:
    fr = it.get('FileRef') or it.get('{FullPath}') or it.get('FileLeafRef')
    print(it.get('ID'), it.get('FSObjType'), it.get('ProyIDId'), it.get('editcreate'), it.get('ImgPDF'), it.get('AdjuntosPreliminar'), it.get('Created'), fr)
