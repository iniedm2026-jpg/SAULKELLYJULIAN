# Recorre el ensamblaje de la escalera: ocurrencias y matrices de cada .iam (fc_ensamblaje.py) y malla de cada .ipt
# (fc_pieza.py). Variables de entorno: ESCALERA_TRABAJO (carpeta de trabajo, con orig\ = archivos de Inventor de la
# carpeta Escalera), FREECADCMD (freecadcmd.exe de FreeCAD 1.1.3) e INVENTORLOADER (carpeta del complemento).
import json, os, re, shutil, subprocess, sys, hashlib
import numpy as np

BASE = os.environ['ESCALERA_TRABAJO'].replace(os.sep, '/')
AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = BASE + '/orig'
TRAB = BASE + '/trab'
MALLAS = BASE + '/mallas'
FC = os.environ['FREECADCMD']
RAIZ = 'Ensamble de Escalera_MIR.iam'
os.makedirs(TRAB, exist_ok=True); os.makedirs(MALLAS, exist_ok=True)
ARCH = os.listdir(ORIG)
ENV = dict(os.environ)


def clave(nombre):
    return hashlib.md5(nombre.encode('utf-8')).hexdigest()[:10]


def archivo_de(ocu, evitar=()):
    base = re.sub(r':\d+$', '', ocu)
    pat = re.compile('^' + ''.join('.' if ch == '\ufffd' else re.escape(ch) for ch in base) + r'\.(iam|ipt)$', re.I)
    c = [a for a in ARCH if pat.match(a) and a not in evitar]
    c.sort(key=lambda a: a.lower().endswith('.ipt'))   # el .iam primero si hay ambos
    return c[0] if c else None


def ejecutar(script, archivo, salida, extra=None):
    k = clave(archivo)
    ext = os.path.splitext(archivo)[1]
    tmp = '%s/%s%s' % (TRAB, k, ext)
    if not os.path.exists(tmp): shutil.copy(os.path.join(ORIG, archivo), tmp)
    env = dict(ENV, INV_FILE=tmp.replace('/', '\\'), SALIDA=salida, ESTRATEGIA='2')
    if extra: env.update(extra)
    r = subprocess.run([FC, os.path.join(AQUI, script)], capture_output=True, text=True, env=env, errors='ignore', timeout=1800)
    ok = [l for l in r.stdout.splitlines() if l.startswith('OK')]
    if not ok:
        print('  FALLO', script, archivo, (r.stdout + r.stderr)[-400:].replace('\n', ' | '), flush=True)
    return bool(ok)


ensam = {}
def leer_iam(archivo):
    if archivo in ensam: return ensam[archivo]
    sal = '%s/%s.json' % (TRAB, clave(archivo))
    if not os.path.exists(sal): ejecutar('fc_ensamblaje.py', archivo, sal)
    d = json.load(open(sal, encoding='utf-8')) if os.path.exists(sal) else {'ocurrencias': []}
    ensam[archivo] = d
    return d


piezas = {}
def leer_ipt(archivo):
    if archivo in piezas: return piezas[archivo]
    sal = '%s/%s.bin' % (MALLAS, clave(archivo))
    if not os.path.exists(sal + '.json'): ejecutar('fc_pieza.py', archivo, sal)
    piezas[archivo] = json.load(open(sal + '.json', encoding='utf-8')) if os.path.exists(sal + '.json') else None
    return piezas[archivo]


instancias, avisos = [], []
def recorrer(archivo, M, ruta, anc=()):
    d = leer_iam(archivo)
    anc = anc + (archivo,)
    vistos = set()
    occ = d.get('ocurrencias', [])
    # cada ocurrencia trae su archivo (por el nombre del navegador) y su matriz del segmento AmRx (cm)
    for o in occ:
        a = archivo_de(o['name'], anc)
        if a is None: avisos.append('sin archivo: %s en %s' % (o['name'], archivo)); continue
        if a in anc: avisos.append('ciclo: %s en %s' % (o['name'], archivo)); continue
        if o.get('num') in vistos: avisos.append('repetida: %s en %s' % (o['name'], archivo)); continue
        vistos.add(o.get('num'))
        if o['m'] is None: avisos.append('sin matriz: %s en %s' % (o['name'], archivo)); continue
        m = np.array(o['m'], dtype=float)
        m[:3, 3] *= 10.0                                  # cm -> mm
        W = M @ m
        r2 = ruta + [o['name'].replace('\ufffd', '?')]
        if a.lower().endswith('.iam'):
            recorrer(a, W, r2, anc)
        else:
            p = leer_ipt(a)
            instancias.append({'ruta': r2, 'archivo': a, 'malla': clave(a), 'm': W.tolist(), 'ok': bool(p and p.get('t'))})


if __name__ == '__main__':
    recorrer(RAIZ, np.eye(4), [])
    json.dump({'instancias': instancias, 'avisos': avisos, 'ensamblajes': {k: len(v.get('ocurrencias', [])) for k, v in ensam.items()}},
          open(BASE + '/escena.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    instancias_raiz = list(instancias); instancias.clear(); avisos.clear()
    # la barra de baranda (une las palancas de los postes del pie) no está en el ensamblaje raíz
    recorrer('Barra de Baranda.iam', np.eye(4), ['Barra de Baranda:1'])
    json.dump({'instancias': instancias}, open(BASE + '/escena_barra.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('barra de baranda', len(instancias))
    print('ocurrencias', len(instancias_raiz), 'piezas', len(piezas), 'sin malla', sum(1 for i in instancias_raiz if not i['ok']), 'avisos', len(avisos))
    for a in avisos[:30]: print(' ', a)
