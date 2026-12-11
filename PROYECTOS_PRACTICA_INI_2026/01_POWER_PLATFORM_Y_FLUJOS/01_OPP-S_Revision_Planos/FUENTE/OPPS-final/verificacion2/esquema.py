import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
def find(a, out):
    for n,x in (a or {}).items():
        if x.get('type')=='ParseJson': out[n]=x['inputs']['schema']
        find(x.get('actions'), out)
        if x.get('else'): find(x['else'].get('actions'), out)
    return out
sch=find(d['definition']['actions'], {})
payload={"IDProyecto":145,"EmailINI":"1","EmailSUPOPPS":"6","EmailEncargado":"6","Imagenes":[{"Nombre":"a.svg","Estado":"Aprobar","Comentario":"x","ComentarioRechazado":"","RutaAbsoluta":"/a/b.svg"},{"Nombre":"b.svg","Estado":"Aprobar","Comentario":None,"ComentarioRechazado":"","RutaAbsoluta":"/a/c.svg"}]}
try:
    import jsonschema
    for n,s in sch.items():
        jsonschema.Draft4Validator.check_schema(s)
        errs=list(jsonschema.Draft4Validator(s).iter_errors(payload))
        print(n, 'esquema válido; errores con Comentario null:', [e.message for e in errs])
except ImportError:
    print('jsonschema no disponible'); print(json.dumps(sch, indent=1)[:800])
