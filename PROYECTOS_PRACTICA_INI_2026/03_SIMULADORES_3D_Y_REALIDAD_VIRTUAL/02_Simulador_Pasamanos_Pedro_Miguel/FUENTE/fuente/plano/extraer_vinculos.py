# Vínculos entre el catálogo de piezas del modelo y el plano PDF 5184-0002-M-(0001-0014).
# Lee el texto vectorial del PDF (no usa imágenes ni posiciones escritas a mano) y localiza, para cada código del
# catálogo, sus apariciones verificables:
#   - llamada: número dentro de un globo, con la línea guía que lo une a la pieza (se sigue hasta su extremo);
#   - titulo:  rótulo de una vista de detalle que empieza por «CÓDIGO.» (p. ej. «24D. ESPACIADOR DEL CILINDRO»);
#   - lista:   fila de la lista de partes de la hoja.
# Las coordenadas se guardan normalizadas (0..1 respecto al ancho y alto de la página, origen arriba a la izquierda),
# así el visor las sitúa igual con cualquier zoom o tamaño de ventana.
# Uso:  python -I extraer_vinculos.py <plano.pdf> <catalogo_piezas.json> <salida.json>
import json, math, re, sys
import fitz

pdf_path, cat_path, out_path = sys.argv[1:4]
doc = fitz.open(pdf_path)
cat = json.load(open(cat_path, encoding='utf-8'))
CODIGO = re.compile(r'^\d{1,2}[A-Z]?$')

# ---------------------------------------------------------------- hojas: número de plano de cada página
hojas = {}
for i, p in enumerate(doc):
    for w in p.get_text('words'):
        m = re.fullmatch(r'5184-0002-(M-\d{4})', w[4])
        if m and w[1] > p.rect.height * 0.9:
            hojas[m.group(1)] = i
pagina_de = lambda hoja: hojas.get(hoja)


def circulos(p):
    out = []
    for dr in p.get_drawings():
        it = dr['items']
        if it and all(x[0] == 'c' for x in it) and len(it) >= 4:
            r = dr['rect']
            if abs(r.width - r.height) < 0.15 * max(r.width, r.height) and 8 < r.width < 60:
                out.append(r)
    return out


def segmentos(p):
    seg = []
    for dr in p.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if math.hypot(b.x - a.x, b.y - a.y) > 0.3:
                    seg.append(((a.x, a.y), (b.x, b.y)))
    return seg


def seguir_guia(segs, cx, cy, r):
    """Sigue la línea guía que sale del globo (centro cx, cy y radio r) hasta su extremo."""
    def cerca(p, q, tol=0.8):
        return abs(p[0] - q[0]) < tol and abs(p[1] - q[1]) < tol
    inicio = None
    for s in segs:
        for a, b in (s, s[::-1]):
            da = math.hypot(a[0] - cx, a[1] - cy)
            db = math.hypot(b[0] - cx, b[1] - cy)
            if abs(da - r) < 2.5 and db > da + 3:
                if inicio is None or math.hypot(b[0] - a[0], b[1] - a[1]) > math.hypot(inicio[1][0] - inicio[0][0], inicio[1][1] - inicio[0][1]):
                    inicio = (a, b)
    if not inicio:
        return None
    camino = [inicio[0], inicio[1]]
    usados = {inicio}
    for _ in range(40):
        fin = camino[-1]
        sig = None
        for s in segs:
            if s in usados or s[::-1] in usados:
                continue
            for a, b in (s, s[::-1]):
                if cerca(a, fin) and math.hypot(b[0] - a[0], b[1] - a[1]) > 1.0:
                    # no volver hacia el globo
                    if math.hypot(b[0] - cx, b[1] - cy) > math.hypot(a[0] - cx, a[1] - cy) - 0.5:
                        sig = (a, b)
                        break
            if sig:
                break
        if not sig:
            break
        usados.add(sig)
        camino.append(sig[1])
    return camino


def tabla(p, palabras):
    """Columna ITEM de la lista de partes: (x0, x1, y0, y1) o None."""
    cab = [w for w in palabras if w[4] == 'COMPONENTE']
    cant = [w for w in palabras if w[4] == 'CANTIDAD']
    cab = [c for c in cab if any(abs(k[1] - c[1]) < 3 for k in cant)]
    if not cab:
        return None
    c = cab[0]
    k = [x for x in cant if abs(x[1] - c[1]) < 3][0]
    cand = [w for w in palabras if CODIGO.match(w[4]) and k[0] - 120 < w[0] < k[0] - 5 and abs(w[1] - c[1]) < 700]
    if len(cand) < 3:
        return None
    cubos = {}
    for w in cand:
        cubos.setdefault(round((w[0] + w[2]) / 2 / 6), []).append(w)
    col = max(cubos.values(), key=len)
    x0 = min(w[0] for w in col) - 4
    ys = sorted(w[1] for w in col)
    arriba = ys[0] < c[1]
    filas = [w for w in palabras if c[0] - 400 < w[0] < c[0] + 900 and ((w[1] < c[1] + 2) if arriba else (w[1] > c[1] - 2))]
    # borde derecho: antes del cajetín (bloque «AUTORIDAD DEL CANAL DE PANAMÁ»)
    caj = [w[0] for w in palabras if w[4] == 'AUTORIDAD' and w[0] > c[0]]
    limite = (min(caj) - 25) if caj else 1e9
    x1 = max(w[2] for w in filas if abs(w[1] - c[1]) < 700 and w[2] < limite)
    return {'x0': x0, 'x1': x1, 'col': (min(w[0] for w in col) - 2, max(w[2] for w in col) + 2), 'filas': sorted(col, key=lambda w: w[1]), 'cab': c}


cache = {}
def datos(pi):
    if pi in cache:
        return cache[pi]
    p = doc[pi]
    palabras = p.get_text('words')
    d = {'p': p, 'w': palabras, 'circ': circulos(p), 'seg': segmentos(p), 'tabla': tabla(p, palabras)}
    cache[pi] = d
    return d


def norm(p, x0, y0, x1, y1):
    W, H = p.rect.width, p.rect.height
    return [round(x0 / W, 5), round(y0 / H, 5), round(x1 / W, 5), round(y1 / H, 5)]


def en_tabla(t, w):
    return t and t['x0'] - 2 <= w[0] <= t['x1'] + 2 and min(f[1] for f in t['filas']) - 4 <= w[1] <= max(f[3] for f in t['filas']) + 40


def buscar(codigo, hoja):
    pi = pagina_de(hoja)
    if pi is None:
        return []
    d = datos(pi); p = d['p']; W, H = p.rect.width, p.rect.height
    out = []
    t = d['tabla']
    # 1) llamadas (globos)
    for w in d['w']:
        if w[4] != codigo or en_tabla(t, w):
            continue
        cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        circ = next((c for c in d['circ'] if c.x0 < cx < c.x1 and c.y0 < cy < c.y1), None)
        con_letra = not codigo.isdigit()
        if not circ and not con_letra:
            continue
        r = circ.width / 2 if circ else max(w[2] - w[0], w[3] - w[1]) / 2 + 4.5
        if circ:
            cx, cy = (circ.x0 + circ.x1) / 2, (circ.y0 + circ.y1) / 2
        guia = seguir_guia(d['seg'], cx, cy, r)
        if not circ and not guia:
            continue                        # texto suelto con letra sin globo ni guía: no se toma como llamada
        item = {'tipo': 'llamada', 'hoja': hoja, 'pagina': pi + 1, 'texto': codigo,
                'globo': [round(cx / W, 5), round(cy / H, 5), round(r / W, 5)],
                'rect': norm(p, cx - r, cy - r, cx + r, cy + r)}
        if guia and len(guia) >= 2:
            item['guia'] = [[round(x / W, 5), round(y / H, 5)] for x, y in guia]
            item['destino'] = item['guia'][-1]
        out.append(item)
    # 2) rótulos de vistas «CÓDIGO. NOMBRE ...»
    lineas = {}
    for w in d['w']:
        lineas.setdefault((w[5], w[6]), []).append(w)
    for ws in lineas.values():
        ws.sort(key=lambda w: w[0])
        if ws[0][4] == codigo + '.':
            x0 = min(w[0] for w in ws); y0 = min(w[1] for w in ws); x1 = max(w[2] for w in ws); y1 = max(w[3] for w in ws)
            out.append({'tipo': 'titulo', 'hoja': hoja, 'pagina': pi + 1, 'texto': ' '.join(w[4] for w in ws), 'rect': norm(p, x0 - 2, y0 - 2, x1 + 2, y1 + 2)})
    # 3) fila de la lista de partes
    if t:
        filas = t['filas']
        for i, w in enumerate(filas):
            if w[4] != codigo:
                continue
            y0 = w[1] - 1.5
            sig = [f for f in filas if f[1] > w[1] + 2]
            y1 = (sig[0][1] - 1.5) if sig else w[3] + 1.5
            if t['cab'][1] < w[1] and not sig:
                y1 = w[3] + 1.5
            txt = ' '.join(x[4] for x in sorted([x for x in d['w'] if y0 <= (x[1] + x[3]) / 2 <= y1 and t['x0'] - 2 <= x[0] <= t['x1']], key=lambda x: (round(x[1]), x[0])))
            out.append({'tipo': 'lista', 'hoja': hoja, 'pagina': pi + 1, 'texto': txt[:160], 'rect': norm(p, t['x0'] - 2, y0, t['x1'] + 2, y1)})
    return out


# ---------------------------------------------------------------- coherencia de nombres
import unicodedata
def ascii_mayus(t):
    return unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().upper()
def nombre_coincide(nombre, texto):
    """Las palabras del nombre del catálogo aparecen en el texto del plano (o, en un rótulo abreviado, todas las
    palabras del rótulo pertenecen al nombre del catálogo)."""
    tok = lambda t: [x for x in re.findall(r'[A-Z0-9]+', ascii_mayus(t)) if len(x) >= 3]
    nom = tok(nombre)
    if not nom:
        return True
    txt = set(tok(texto))
    if sum(1 for t in nom if t in txt) >= max(1, math.ceil(len(nom) * 0.6)):
        return True
    rot = [t for t in tok(re.sub(r'^\S+\s+', '', texto)) if t not in ('VISTA', 'FRONTAL', 'LATERAL', 'SUPERIOR', 'INFERIOR', 'ESCALA', 'SIN', 'DETALLE', 'SECCION')]
    return bool(rot) and all(t in nom for t in rot)
descartes = []

# ---------------------------------------------------------------- recorrido del catálogo
def hoja_de(n, padre):
    h = n.get('hoja') or ''
    m = re.match(r'M-\d{4}', h)
    if m:
        return m.group(0)
    if padre:
        return hoja_de(padre, None)
    return None

vinculos = {}
resumen = []
def visitar(n, padre, abuelo):
    code = (n.get('code') or '').strip()
    if code and re.match(r'^\d', code):
        codigos = [c.strip() for c in re.split(r'[–-]', code) if c.strip()]
        if len(codigos) == 2 and re.match(r'^\d+[A-Z]$', codigos[0]) and re.match(r'^[A-Z]$|^\d+[A-Z]$', codigos[1]):
            pass
        sitios = []
        if not padre:
            # conjunto principal: llamada y fila en el arreglo general M-0002 y vista en su hoja de detalle
            for c in codigos:
                sitios += buscar(c, 'M-0002')
            h = hoja_de(n, None)
            if h and h != 'M-0002':
                for c in codigos:
                    sitios += [s for s in buscar(c, h) if s['tipo'] != 'lista']
        else:
            h = hoja_de(padre, abuelo)
            for c in codigos:
                sitios += buscar(c, h) if h else []
        # títulos y filas deben nombrar la misma pieza (el plano tiene rótulos que no coinciden con su lista de partes)
        filtrados = []
        for st in sitios:
            if st['tipo'] in ('titulo', 'lista') and not nombre_coincide(n['name'], st['texto']):
                descartes.append((code, n['name'], st['tipo'], st['hoja'], st['texto'][:70]))
                continue
            filtrados.append(st)
        sitios = filtrados
        # orden: llamada con guía, título, llamada sin guía, lista
        peso = {'llamada': 0, 'titulo': 1, 'lista': 2}
        sitios.sort(key=lambda s: (peso[s['tipo']] + (0.5 if s['tipo'] == 'llamada' and 'destino' not in s else 0), s['pagina'] != (2 if not padre else s['pagina'])))
        vinculos[n['id']] = {'codigo': code, 'nombre': n['name'], 'hoja': h if padre else 'M-0002', 'sitios': sitios}
        resumen.append((n['id'], code, n['name'], len(sitios), ','.join(sorted(set(s['tipo'] for s in sitios)))))
    for hh in n.get('hijos', []):
        visitar(hh, n, padre)

for n in cat['nodos']:
    visitar(n, None, None)

paginas = [{'pagina': i + 1, 'ancho': doc[i].rect.width, 'alto': doc[i].rect.height, 'hoja': next((k for k, v in hojas.items() if v == i), None)} for i in range(doc.page_count)]
salida = {'plano': '5184-0002-M-(0001-0014)', 'paginas': paginas, 'vinculos': vinculos,
          'nota': 'Coordenadas normalizadas (0..1) respecto a la página, origen arriba a la izquierda. Extraídas del texto vectorial del PDF.'}
json.dump(salida, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
sin = [r for r in resumen if r[3] == 0]
print(f'Hojas: {hojas}')
print('Descartados por nombre distinto:')
for x in descartes: print('   ', x)
print(f'Códigos: {len(resumen)} · con ubicación: {len(resumen) - len(sin)} · sin ubicación: {len(sin)}')
for r in resumen:
    print('  %-10s %-6s %-45s %2d  %s' % r)
