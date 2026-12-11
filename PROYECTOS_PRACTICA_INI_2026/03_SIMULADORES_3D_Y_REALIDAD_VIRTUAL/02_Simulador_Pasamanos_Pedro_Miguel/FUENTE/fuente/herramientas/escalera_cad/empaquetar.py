# Empaqueta la escalera convertida (escena.json, escena_barra.json y mallas/*.bin de ESCALERA_TRABAJO) en
# fuente\recursos\escalera_cad.bin (o en la ruta que se indique)
#   cabecera 'PMES', versión, longitud del JSON, JSON (utf-8) y bloque binario alineado a 4 bytes:
#   por pieza, posiciones int16 cuantizadas en su caja (metros, marco del CAD) e índices uint16 o uint32.
import json, os, struct, sys, hashlib
import numpy as np
BASE = os.environ['ESCALERA_TRABAJO'].replace(os.sep, '/')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grupos import grupo
from cinematica import J

SALIDA = sys.argv[1] if len(sys.argv) > 1 else BASE + '/escalera_cad.bin'
esc = json.load(open(BASE + '/escena.json', encoding='utf-8'))['instancias']
barra = json.load(open(BASE + '/escena_barra.json', encoding='utf-8'))['instancias']

def malla(k):
    b = open('%s/mallas/%s.bin' % (BASE, k), 'rb').read(); nv, nt = struct.unpack('<II', b[:8])
    P = np.frombuffer(b, '<f4', nv * 3, 8).reshape(-1, 3).astype(np.float64) / 1000.0
    I = np.frombuffer(b, '<u4', nt * 3, 8 + nv * 12).astype(np.uint32)
    return P, I

def color_pieza(k):
    j = json.load(open('%s/mallas/%s.bin.json' % (BASE, k), encoding='utf-8'))
    cs = [tuple(float(x) for x in c) for a in j['acis'] for c in a.get('colores', [])]
    gris = lambda c: max(c) - min(c) < 0.06
    otros = [c for c in cs if not gris(c)]
    return [round(x, 4) for x in otros[0]] if otros else None

# barra de baranda (no está en el ensamblaje raíz): su eje local z une los ojos de las palancas delantera y trasera
B1, C1 = np.array(J['B1']), np.array(J['C1'])
d = (C1 - B1) / np.linalg.norm(C1 - B1)
mid = (B1 + C1) / 2
Mb = np.eye(4)
Mb[:3, 0] = [1, 0, 0]; Mb[:3, 1] = [0, d[1], -d[0]]; Mb[:3, 2] = [0, d[0], d[1]]
Mb[:3, 3] = [0.2325, mid[0], mid[1]] - Mb[:3, 2] * 0.979

instancias, piezas, idx_pieza = [], [], {}
def anadir(it, g, M):
    k = it['malla']
    if k not in idx_pieza:
        idx_pieza[k] = len(piezas); piezas.append({'k': k, 'archivo': it['archivo'], 'color': color_pieza(k)})
    instancias.append({'p': idx_pieza[k], 'g': g, 'm': [round(float(x), 7) for x in M[:3, :].flatten()], 'ruta': ' / '.join(it['ruta'])})

for it in esc:
    g = grupo(it['ruta'])
    if g == 'sincronizadora' and it['m'][1][3] / 1000 < 0.3: continue      # sincronizadora suelta bajo la base (sustituida por la barra)
    M = np.array(it['m'], dtype=float); M[:3, 3] /= 1000.0
    anadir(it, g, M)
for it in barra:
    M = np.array(it['m'], dtype=float); M[:3, 3] /= 1000.0
    anadir(it, 'barra', Mb @ M)

blob = bytearray()
for p in piezas:
    P, I = malla(p['k'])
    lo, hi = P.min(0), P.max(0); esc_ = np.maximum(hi - lo, 1e-6) / 65535.0
    Q = np.round((P - lo) / esc_ - 32768).clip(-32768, 32767).astype('<i2')
    p['nv'], p['nt'] = len(P), len(I) // 3
    p['q'] = [float(x) for x in lo] + [float(x) for x in esc_]
    p['oV'] = len(blob); blob += Q.tobytes()
    while len(blob) % 4: blob += b'\0'
    p['i16'] = bool(len(P) <= 65535)
    p['oI'] = len(blob); blob += (I.astype('<u2') if p['i16'] else I.astype('<u4')).tobytes()
    while len(blob) % 4: blob += b'\0'
    del p['k']

meta = {'origen': 'Ensamble de Escalera_MIR.iam (Inventor 2013) y Barra de Baranda.iam', 'unidades': 'm', 'piezas': piezas, 'instancias': instancias,
        'triangulos': int(sum(piezas[i['p']]['nt'] for i in instancias))}
js = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
cab = b'PMES' + struct.pack('<II', 1, len(js)) + js
while len(cab) % 4: cab += b' '
open(SALIDA, 'wb').write(cab + bytes(blob))
print('piezas', len(piezas), 'instancias', len(instancias), 'triangulos', meta['triangulos'], 'bytes', len(cab) + len(blob),
      'sha256', hashlib.sha256(cab + bytes(blob)).hexdigest()[:16])
