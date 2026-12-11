import zipfile, json, sys, os
MSAPP = r'D:\ClaudeTemp\OPPS-final\app_actual\20261201T160949Z\OPP-S__20261201T160949Z.msapp'
SAL = os.path.join(os.path.dirname(__file__), 'esquema_listas.txt')
z = zipfile.ZipFile(MSAPP)
ds = json.loads(z.read('References/DataSources.json').decode('utf-8-sig'))['DataSources']
SIS = {'ID', 'Created', 'Modified', 'Author', 'Editor', 'ComplianceAssetId', 'OData__ColorTag', 'OData__DisplayName',
       'OData__ExtendedDescription', 'OData__ip_UnifiedCompliancePolicyUIAction', 'OData__ip_UnifiedCompliancePolicyProperties'}
out = []
for d in ds:
    if d.get('Type') != 'ConnectedDataSourceInfo':
        if d.get('Type') == 'ServiceInfo':
            out.append(f"SERVICIO {d['Name']} kind={d.get('ServiceKind')} api={d.get('ApiId')}")
        continue
    m = d['DataEntityMetadataJson']
    for k, v in m.items():
        meta = json.loads(v)
        out.append('=' * 90)
        out.append(f"FUENTE {d['Name']} | titulo SP: {meta.get('title')} | tabla {d['TableName']} | permiso {meta.get('x-ms-permission')}")
        it = meta['schema']['items']
        req = it.get('required', [])
        out.append(f"  requeridas: {req}")
        nofilt = meta.get('x-ms-capabilities', {}).get('filterRestrictions', {}).get('nonFilterableProperties', [])
        for n, p in it['properties'].items():
            if n.startswith('{') or n in SIS or n.endswith('#Id') or n.endswith('#Claims') or '@odata' in n:
                continue
            t = p.get('type', '')
            fmt = p.get('format', '')
            extra = []
            if t == 'object' or t == 'array':
                sub = p.get('items', p)
                props = list((sub.get('properties') or {}).keys())
                extra.append('sub=' + ','.join(props[:8]))
            if p.get('enum'):
                extra.append('enum=' + str(p['enum']))
            for kk in ('x-ms-dynamic-values', 'x-ms-dynamic-tree', 'x-ms-sp'):
                if kk in p:
                    extra.append(kk + '=' + json.dumps(p[kk], ensure_ascii=False)[:250])
            if 'items' in p and isinstance(p['items'], dict):
                ip = p['items']
                for kk in ('x-ms-dynamic-values',):
                    if kk in ip:
                        extra.append('items.' + kk + '=' + json.dumps(ip[kk], ensure_ascii=False)[:250])
            if 'maxLength' in p:
                extra.append(f"maxLen={p['maxLength']}")
            if p.get('x-ms-permission') == 'read-only':
                extra.append('solo-lectura')
            if n in nofilt:
                extra.append('NO filtrable')
            desc = p.get('description', '')
            out.append(f"  - {n} | '{p.get('title')}' | {t}{'/'+fmt if fmt else ''} | {'OBLIG' if n in req else ''} | {'; '.join(extra)} | {desc}")
open(SAL, 'w', encoding='utf-8').write('\n'.join(out))
print('ok')
