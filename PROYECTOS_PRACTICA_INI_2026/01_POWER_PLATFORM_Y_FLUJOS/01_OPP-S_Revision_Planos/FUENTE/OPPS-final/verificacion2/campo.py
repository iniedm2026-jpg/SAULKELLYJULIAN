import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
items=d['value'] if isinstance(d,dict) and 'value' in d else d
for f in items:
    if f.get('InternalName') in sys.argv[2:]:
        print(f.get('InternalName'), f.get('TypeAsString'), f.get('Choices'))
        print(f.get('SchemaXml')[:600])
