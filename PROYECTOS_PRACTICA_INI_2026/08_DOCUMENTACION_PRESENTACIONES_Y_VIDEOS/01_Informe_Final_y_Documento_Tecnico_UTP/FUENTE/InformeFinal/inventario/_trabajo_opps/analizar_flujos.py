import json, os, re, sys, glob, html

CARPETA = os.path.join(os.path.dirname(__file__), 'flujos')
SALIDA = os.path.join(os.path.dirname(__file__), 'flujos_detalle.txt')

def corto(v, n=400):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = s.replace('\r', ' ').replace('\n', ' ')
    s = re.sub(r'\s+', ' ', s)
    return s if len(s) <= n else s[:n] + f'...[+{len(s)-n}]'

def texto_html(s):
    s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()

def orden(acciones):
    hechos=[]; pend=dict(acciones)
    while pend:
        prog=False
        for n,a in list(pend.items()):
            deps=[k for k in a.get('runAfter',{}) if k in acciones]
            if all(x in hechos for x in deps):
                hechos.append(n); pend.pop(n); prog=True
        if not prog:
            hechos+=list(pend); break
    return hechos

def recorrer(acciones, nivel, out, rama=''):
    for nombre in orden(acciones):
        a=acciones[nombre]
        t = a.get('type')
        ins = a.get('inputs', {}) if isinstance(a.get('inputs'), dict) else {}
        host = ins.get('host', {}) if isinstance(ins, dict) else {}
        op = host.get('operationId', '')
        con = host.get('connectionName', '') or host.get('apiId', '')
        ra = a.get('runAfter', {})
        ra_s = ''
        for k, v in ra.items():
            if v != ['Succeeded']:
                ra_s += f' runAfter[{k}:{",".join(v)}]'
        pad = '  ' * nivel
        out.append(f'{pad}- {rama}{nombre} [{t}{":"+op if op else ""}{" @"+con if con else ""}]{ra_s}')
        pol = ins.get('retryPolicy') if isinstance(ins, dict) else None
        if pol:
            out.append(f'{pad}    retryPolicy: {corto(pol)}')
        if a.get('limit'):
            out.append(f'{pad}    limit: {corto(a.get("limit"))}')
        if a.get('runtimeConfiguration'):
            out.append(f'{pad}    runtimeConfiguration: {corto(a.get("runtimeConfiguration"))}')
        if t == 'If' or t == 'Until' or t == 'Query' or t=='Switch':
            if 'expression' in a:
                out.append(f'{pad}    expr: {corto(a["expression"], 500)}')
        if t == 'Query' or t == 'Select':
            out.append(f'{pad}    inputs: {corto(ins, 500)}')
        if t in ('Compose', 'InitializeVariable', 'SetVariable', 'AppendToStringVariable', 'AppendToArrayVariable'):
            out.append(f'{pad}    inputs: {corto(a.get("inputs"), 600)}')
        if t == 'Wait':
            out.append(f'{pad}    wait: {corto(ins)}')
        if t == 'Response':
            out.append(f'{pad}    response: {corto(ins.get("body"), 500)} schema={corto(list((ins.get("schema") or {}).get("properties",{}).keys()))}')
        if t == 'Terminate':
            out.append(f'{pad}    terminate: {corto(ins)}')
        if t == 'OpenApiConnection':
            p = dict(ins.get('parameters', {}))
            if op in ('SendEmailV2', 'SendEmailV3', 'SendEmail'):
                body = p.get('emailMessage/Body') or p.get('request/text') or ''
                for k in list(p.keys()):
                    if 'Body' in k or k == 'request/text':
                        p.pop(k)
                out.append(f'{pad}    correo: {corto(p, 900)}')
                out.append(f'{pad}    cuerpo(texto): {corto(texto_html(body), 1500)}')
            else:
                for k in list(p.keys()):
                    if k in ('body', 'parameters/body', 'item/body') and isinstance(p[k], str) and len(p[k]) > 600:
                        p[k] = p[k][:600] + '...'
                out.append(f'{pad}    params: {corto(p, 900)}')
        if t == 'Http':
            out.append(f'{pad}    http: {corto(ins, 600)}')
        if 'actions' in a:
            recorrer(a['actions'], nivel + 1, out)
        if 'else' in a and a['else'] and 'actions' in a['else']:
            out.append(f'{pad}  [else]')
            recorrer(a['else']['actions'], nivel + 1, out)
        if t == 'Switch':
            for c, cv in a.get('cases', {}).items():
                out.append(f'{pad}  [case {c}: {corto(cv.get("case"))}]')
                recorrer(cv.get('actions', {}), nivel + 1, out)
            if a.get('default'):
                out.append(f'{pad}  [default]')
                recorrer(a['default'].get('actions', {}), nivel + 1, out)

out = []
for f in sorted(glob.glob(os.path.join(CARPETA, '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    df = d['definition']
    out.append('=' * 100)
    out.append(f"FLUJO {d['displayName']} | estado {d['state']} | modificado {d['lastModifiedTime']} | archivo {os.path.basename(f)}")
    for tn, tr in df['triggers'].items():
        out.append(f"TRIGGER {tn}: type={tr.get('type')} kind={tr.get('kind','')}")
        if tr.get('recurrence'):
            out.append(f"  recurrence: {corto(tr['recurrence'])}")
        ins = tr.get('inputs', {})
        if 'schema' in ins:
            props = ins['schema'].get('properties', {})
            out.append('  entradas: ' + '; '.join(f"{k}({v.get('title','')}:{v.get('type','')}{'/'+v.get('format','') if v.get('format') else ''}{'/'+v.get('x-ms-content-hint','') if v.get('x-ms-content-hint') else ''})" for k, v in props.items()) + f" | requeridas={ins['schema'].get('required')}")
        if 'host' in ins:
            out.append(f"  op: {ins['host'].get('operationId')} params={corto(ins.get('parameters'), 600)}")
        if tr.get('conditions'):
            out.append(f"  conditions: {corto(tr['conditions'])}")
        if tr.get('splitOn'):
            out.append(f"  splitOn: {tr['splitOn']}")
        if tr.get('runtimeConfiguration'):
            out.append(f"  runtimeConfiguration: {corto(tr['runtimeConfiguration'])}")
    out.append('CONEXIONES: ' + '; '.join(f"{k}->{v.get('apiName')}({v.get('source')})" for k, v in d.get('connectionReferences', {}).items()))
    recorrer(df['actions'], 0, out)

open(SALIDA, 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(out))
