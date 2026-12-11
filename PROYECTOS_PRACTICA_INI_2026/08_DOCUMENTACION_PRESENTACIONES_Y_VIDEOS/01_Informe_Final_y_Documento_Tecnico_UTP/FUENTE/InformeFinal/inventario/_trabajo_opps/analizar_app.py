import yaml, os, re, glob, json, collections, sys
SRC = r'D:\ClaudeTemp\OPPS-final\app_actual\20261201T160949Z\Src'
OUT = os.path.dirname(__file__)
PROPS_CLAVE = ['OnVisible', 'OnHidden', 'OnSelect', 'OnChange', 'Items', 'OnTimerStart', 'OnTimerEnd', 'Duration', 'Repeat', 'AutoStart',
               'Start', 'OnSuccess', 'OnFailure', 'DataSource', 'Default', 'DefaultMode', 'Visible', 'DisplayMode', 'Image', 'HtmlText',
               'Text', 'OnAddFile', 'MaxAttachments', 'Document', 'Item', 'Media', 'Value', 'Min', 'Max']

def recorrer(nodos, nivel, pantalla, filas):
    for n in nodos or []:
        for nombre, c in n.items():
            tipo = c.get('Control', '?')
            var = c.get('Variant', '')
            props = c.get('Properties', {}) or {}
            filas.append((pantalla, nivel, nombre, tipo, var, props))
            recorrer(c.get('Children'), nivel + 1, pantalla, filas)

def corto(s, n):
    s = str(s)
    s2 = re.sub(r'\s+', ' ', s)
    return s2 if len(s2) <= n else s2[:n] + f' …[+{len(s2)-n}]'

todo = []
pantallas = {}
for f in sorted(glob.glob(os.path.join(SRC, '*.pa.yaml'))):
    d = yaml.load(open(f, encoding="utf-8"), Loader=yaml.BaseLoader)
    if 'Screens' not in d:
        continue
    for sn, sc in d['Screens'].items():
        filas = [(sn, 0, sn, 'Screen', '', sc.get('Properties', {}) or {})]
        recorrer(sc.get('Children'), 1, sn, filas)
        pantallas[sn] = filas
        todo += filas

# resumen por pantalla
res = []
for sn, filas in pantallas.items():
    tipos = collections.Counter(re.sub(r'@.*', '', t) for _, _, _, t, _, _ in filas)
    res.append(f'== {sn}: {len(filas)} controles (incluida la pantalla). Tipos: {dict(tipos.most_common())}')
open(os.path.join(OUT, 'app_resumen.txt'), 'w', encoding='utf-8').write('\n'.join(res))

# detalle por pantalla
for sn, filas in pantallas.items():
    lineas = []
    for _, niv, nom, tipo, var, props in filas:
        lineas.append('  ' * niv + f'- {nom} [{tipo}{"/"+var if var else ""}]')
        for p in PROPS_CLAVE:
            if p in props:
                v = props[p]
                lim = 1800 if p in ('OnSelect', 'OnVisible', 'OnTimerEnd', 'OnTimerStart', 'Items', 'OnSuccess', 'OnChange') else 220
                lineas.append('  ' * niv + f'    {p}: {corto(v, lim)}')
    open(os.path.join(OUT, f'app_{sn}.txt'), 'w', encoding='utf-8').write('\n'.join(lineas))

# índices globales
texto_total = {}
for sn, filas in pantallas.items():
    t = []
    for _, _, nom, _, _, props in filas:
        for p, v in props.items():
            t.append(str(v))
    texto_total[sn] = '\n'.join(t)
app = yaml.load(open(os.path.join(SRC, 'App.pa.yaml'), encoding="utf-8"), Loader=yaml.BaseLoader)
texto_total['App'] = '\n'.join(str(v) for v in app['App']['Properties'].values())

idx = []
for sn, t in texto_total.items():
    sets = sorted(set(re.findall(r'\bSet\(\s*([A-Za-z_][\w]*)', t)))
    cols = sorted(set(re.findall(r'\b(?:ClearCollect|Collect)\(\s*([A-Za-z_][\w]*)', t)))
    runs = collections.Counter(re.findall(r'\b(OPPS\w+|\'OPPS[^\']+\')\.Run\(', t))
    navs = sorted(set(re.findall(r'\bNavigate\(\s*([A-Za-z_][\w]*)', t)))
    patch = collections.Counter(re.findall(r'\bPatch\(\s*(\'[^\']+\'|[A-Za-z_][\w]*)', t))
    rem = collections.Counter(re.findall(r'\b(?:Remove|RemoveIf)\(\s*(\'[^\']+\'|[A-Za-z_][\w]*)', t))
    subm = sorted(set(re.findall(r'\bSubmitForm\(\s*([A-Za-z_][\w]*)', t)))
    refr = sorted(set(re.findall(r'\bRefresh\(\s*(\'[^\']+\'|[A-Za-z_][\w]*)', t)))
    launch = len(re.findall(r'\bLaunch\(', t))
    notify = len(re.findall(r'\bNotify\(', t))
    iferr = len(re.findall(r'\bIfError\(', t))
    o365 = len(re.findall(r'Office365Users\.', t))
    idx.append(f'### {sn}\n  Set vars ({len(sets)}): {", ".join(sets)}\n  Colecciones ({len(cols)}): {", ".join(cols)}\n  Flujos .Run: {dict(runs)}\n  Navigate: {navs}\n  Patch: {dict(patch)}\n  Remove/RemoveIf: {dict(rem)}\n  SubmitForm: {subm}\n  Refresh: {refr}\n  Launch: {launch}  Notify: {notify}  IfError: {iferr}  Office365Users: {o365}\n  Tamaño fórmulas: {len(t)} car.')
open(os.path.join(OUT, 'app_indices.txt'), 'w', encoding='utf-8').write('\n'.join(idx))
print('ok', {k: len(v) for k, v in pantallas.items()})
