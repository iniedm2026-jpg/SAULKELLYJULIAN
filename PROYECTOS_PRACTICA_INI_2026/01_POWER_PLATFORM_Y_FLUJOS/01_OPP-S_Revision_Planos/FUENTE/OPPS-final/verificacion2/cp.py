import json,sys,unicodedata
d=json.load(open(sys.argv[1],encoding='utf-8'))
def walk(a):
    for n,x in (a or {}).items():
        p=(x.get('inputs') or {}).get('parameters') if isinstance(x.get('inputs'),dict) else None
        if p and 'item/Estado/Value' in p:
            v=p['item/Estado/Value']; print(n, repr(v), [hex(ord(c)) for c in v if ord(c)>127], unicodedata.is_normalized('NFC', v))
        walk(x.get('actions'))
        if x.get('else'): walk(x['else'].get('actions'))
walk(d['definition']['actions'])
s=json.load(open(sys.argv[2],encoding='utf-8'))
for f in s['value']:
    if f.get('InternalName')=='Estado':
        for c in f['Choices']:
            print('choice', repr(c), [hex(ord(ch)) for ch in c if ord(ch)>127])
