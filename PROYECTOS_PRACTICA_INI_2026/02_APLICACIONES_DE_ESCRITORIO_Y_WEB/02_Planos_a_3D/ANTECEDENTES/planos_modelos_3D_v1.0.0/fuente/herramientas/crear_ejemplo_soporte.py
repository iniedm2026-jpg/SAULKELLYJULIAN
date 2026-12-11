# Ejemplo didáctico de «Planos y modelos 3D»: plano PDF ficticio de un soporte (planta y alzado frontal a escala 1:5,
# cotas, globos con línea guía, lista de partes y cajetín) y el proyecto .p3d con sus piezas trazadas sobre ese plano.
# El plano NO es un plano de la ACP: lo dice el propio cajetín.
# Uso (desde fuente\):  python -I herramientas\crear_ejemplo_soporte.py ejemplos
# Requisitos: Python 3 con PyMuPDF (fitz).
import json, math, os, sys, zipfile
import fitz

salida = sys.argv[1] if len(sys.argv) > 1 else 'ejemplos'
os.makedirs(salida, exist_ok=True)

W, H = 1190.55, 841.89                     # A3 horizontal, en puntos
ESC = 5                                    # escala 1:5
S = (72 / 25.4) / ESC                      # puntos de papel por mm real
PX, PZ = 330.0, 235.0                      # centro de la planta en la hoja
AX, AY = 330.0, 655.0                      # origen del alzado (eje de la columna, cara inferior de la placa)
NEGRO, GRIS, AZUL = (0, 0, 0), (0.72, 0.72, 0.72), (0.1, 0.1, 0.1)

doc = fitz.open()
pg = doc.new_page(width=W, height=H)

def P(x, z):   # planta: mm reales → hoja
    return fitz.Point(PX + x * S, PZ + z * S)
def A(x, y):   # alzado: mm reales → hoja
    return fitz.Point(AX + x * S, AY - y * S)
def linea(a, b, w=1.1, color=NEGRO, dashes=None):
    pg.draw_line(a, b, color=color, width=w, dashes=dashes)
def rect(a, b, w=1.4, color=NEGRO, dashes=None):
    pg.draw_rect(fitz.Rect(a, b).normalize(), color=color, width=w, dashes=dashes)
def circulo(c, r, w=1.2, color=NEGRO, dashes=None):
    pg.draw_circle(c, r, color=color, width=w, dashes=dashes)
def texto(p, t, tam=9, color=NEGRO, fuente='helv'):
    pg.insert_text(p, t, fontsize=tam, fontname=fuente, color=color)
def texto_centrado(c, t, tam=9, fuente='helv'):
    ancho = fitz.get_text_length(t, fontname=fuente, fontsize=tam)
    pg.insert_text(fitz.Point(c.x - ancho / 2, c.y + tam * 0.35), t, fontsize=tam, fontname=fuente)
def flecha(p, q):
    # punta de flecha en q, viniendo de p
    ang = math.atan2(q.y - p.y, q.x - p.x); L, a = 7, 0.32
    pts = [q, fitz.Point(q.x - L * math.cos(ang - a), q.y - L * math.sin(ang - a)), fitz.Point(q.x - L * math.cos(ang + a), q.y - L * math.sin(ang + a))]
    pg.draw_polyline(pts + [q], color=NEGRO, fill=NEGRO, width=0.5, closePath=True)
def cota(a, b, desplaz, txt, vertical=False):
    # cota entre a y b, desplazada perpendicularmente
    if vertical:
        x = a.x + desplaz; a2, b2 = fitz.Point(x, a.y), fitz.Point(x, b.y)
        linea(a, fitz.Point(x + (4 if desplaz > 0 else -4), a.y), 0.5); linea(b, fitz.Point(x + (4 if desplaz > 0 else -4), b.y), 0.5)
    else:
        y = a.y + desplaz; a2, b2 = fitz.Point(a.x, y), fitz.Point(b.x, y)
        linea(a, fitz.Point(a.x, y + (4 if desplaz > 0 else -4)), 0.5); linea(b, fitz.Point(b.x, y + (4 if desplaz > 0 else -4)), 0.5)
    linea(a2, b2, 0.6); flecha(b2, a2); flecha(a2, b2)
    m = fitz.Point((a2.x + b2.x) / 2, (a2.y + b2.y) / 2)
    if vertical:
        pg.insert_text(fitz.Point(m.x - 4, m.y + fitz.get_text_length(txt, 'helv', 9) / 2), txt, fontsize=9, fontname='helv', rotate=90)
    else:
        texto_centrado(fitz.Point(m.x, m.y - 6), txt, 9)
globos = {}
def globo(num, centro, destino, hoja='planta'):
    r = 10.5
    circulo(centro, r, 1.0)
    texto_centrado(centro, num, 10, 'hebo')
    # línea guía con un quiebro horizontal
    ang = math.atan2(destino.y - centro.y, destino.x - centro.x)
    inicio = fitz.Point(centro.x + r * math.cos(ang), centro.y + r * math.sin(ang))
    linea(inicio, destino, 0.7)
    flecha(inicio, destino)
    globos.setdefault(num, []).append({'globo': [centro.x, centro.y, r], 'guia': [[inicio.x, inicio.y], [destino.x, destino.y]], 'destino': [destino.x, destino.y], 'vista': hoja})

# ---------------------------------------------------------------- marco y cajetín
pg.draw_rect(fitz.Rect(18, 18, W - 18, H - 18), color=NEGRO, width=1.6)
cx0, cy0 = W - 18 - 400, H - 18 - 112
pg.draw_rect(fitz.Rect(cx0, cy0, W - 18, H - 18), color=NEGRO, width=1.2)
for y in (cy0 + 30, cy0 + 62, cy0 + 86):
    linea(fitz.Point(cx0, y), fitz.Point(W - 18, y), 0.6)
linea(fitz.Point(cx0 + 230, cy0 + 62), fitz.Point(cx0 + 230, H - 18), 0.6)
texto(fitz.Point(cx0 + 10, cy0 + 20), 'PLANO DE EJEMPLO · NO ES UN PLANO DE LA ACP', 11, fuente='hebo')
texto(fitz.Point(cx0 + 10, cy0 + 44), 'SOPORTE DE EJEMPLO CON COLUMNA Y CARTELAS', 11, fuente='hebo')
texto(fitz.Point(cx0 + 10, cy0 + 57), 'Planos y modelos 3D · ejemplo didáctico (medidas en mm)', 8)
texto(fitz.Point(cx0 + 10, cy0 + 78), 'ESCALA 1:5', 9)
texto(fitz.Point(cx0 + 240, cy0 + 78), 'HOJA 1 DE 1', 9)
texto(fitz.Point(cx0 + 10, cy0 + 102), 'PLANO N.º', 8)
texto(fitz.Point(cx0 + 240, cy0 + 104), 'EJ-0001-M-0001', 12, fuente='hebo')

# ---------------------------------------------------------------- PLANTA (vista superior)
hid = '[3 2] 0'
rect(P(-200, -125), P(200, 125), 1.5)                          # 1 placa base
for x in (-160, 160):
    for z in (-85, 85):
        circulo(P(x, z), 11 * S, 1.0)                          # agujeros de la placa
        circulo(P(x, z), 10 * S, 0.8)                          # perno
for sx in (-1, 1):                                             # 3 cartelas (lo que asoma fuera de la brida)
    rect(P(sx * 100, -6), P(sx * 180, 6), 1.2)
rect(P(-100, -100), P(100, 100), 1.5)                          # 4 brida superior
for x in (-70, 70):
    for z in (-70, 70):
        circulo(P(x, z), 9 * S, 1.0)                           # agujeros de la brida
circulo(P(0, 0), 57.15 * S, 0.8, GRIS, hid)                    # 2 columna (oculta bajo la brida)
circulo(P(0, 0), 51.0 * S, 0.8, GRIS, hid)
linea(P(-215, 0), P(215, 0), 0.5, GRIS, '[10 3 2 3] 0')          # ejes
linea(P(0, -140), P(0, 140), 0.5, GRIS, '[10 3 2 3] 0')
cota(P(-200, 125), P(200, 125), 26, '400')
cota(P(200, -125), P(200, 125), 26, '250', vertical=True)
cota(P(-100, -100), P(100, -100), -22, '200')
texto_centrado(fitz.Point(PX, PZ + 125 * S + 58), 'PLANTA', 12, 'hebo')
texto_centrado(fitz.Point(PX, PZ + 125 * S + 72), 'ESCALA 1:5', 9)
globo('1', fitz.Point(PX - 175, PZ - 95), P(-185, -110), 'planta')
globo('4', fitz.Point(PX + 150, PZ - 95), P(90, -90), 'planta')

# ---------------------------------------------------------------- ALZADO FRONTAL
rect(A(-200, 0), A(200, 20), 1.5)                              # 1 placa base
rect(A(-57.15, 20), A(57.15, 320), 1.5)                        # 2 columna
linea(A(-51, 20), A(-51, 320), 0.8, GRIS, hid); linea(A(51, 20), A(51, 320), 0.8, GRIS, hid)
for sx in (-1, 1):                                             # 3 cartelas
    pg.draw_polyline([A(sx * 57.15, 20), A(sx * 180, 20), A(sx * 57.15, 170), A(sx * 57.15, 20)], color=NEGRO, width=1.4, closePath=True)
rect(A(-100, 320), A(100, 335), 1.5)                           # 4 brida superior
for x in (-160, 160):                                          # 5 pernos de anclaje (lo visible)
    rect(A(x - 10, -80), A(x + 10, 0), 1.3)
    rect(A(x - 10, 20), A(x + 10, 40), 1.3)
    rect(A(x - 16, 20), A(x + 16, 33), 1.2)                    # tuerca
    linea(A(x, -90), A(x, 50), 0.5, GRIS, '[10 3 2 3] 0')
linea(A(0, -15), A(0, 350), 0.5, GRIS, '[10 3 2 3] 0')
cota(A(-200, 0), A(-200, 335), -34, '335', vertical=True)
cota(A(57.15, 20), A(57.15, 320), 175, '300', vertical=True)
cota(A(57.15, 20), A(180, 20), 30, '122,85')
texto_centrado(fitz.Point(AX, AY + 80 * S + 40), 'ALZADO FRONTAL', 12, 'hebo')
texto_centrado(fitz.Point(AX, AY + 80 * S + 54), 'ESCALA 1:5', 9)
globo('1', fitz.Point(AX - 175, AY + 30), A(-185, 10), 'alzado')
globo('2', fitz.Point(AX - 120, AY - 230), A(-57.15, 260), 'alzado')
globo('3', fitz.Point(AX + 150, AY - 120), A(100, 70), 'alzado')
globo('4', fitz.Point(AX + 100, AY - 222), A(70, 330), 'alzado')
globo('5', fitz.Point(AX + 160, AY + 48), A(170, -50), 'alzado')

# ---------------------------------------------------------------- lista de partes
LX, LY = 640.0, 120.0
cols = [LX, LX + 40, LX + 100, LX + 250, LX + 520]
filas = [('1', '1', 'PLACA BASE', 'Placa de acero A36, 400 x 250 x 20, 4 agujeros Ø22'),
         ('2', '1', 'COLUMNA', 'Tubo de 4" cédula 40 (Ø114,3 x 6,02), L = 300'),
         ('3', '2', 'CARTELA', 'Placa de acero A36, e = 12'),
         ('4', '1', 'BRIDA SUPERIOR', 'Placa de acero A36, 200 x 200 x 15, 4 agujeros Ø18'),
         ('5', '4', 'PERNO DE ANCLAJE', 'Ø20 (3/4"), L = 120, ASTM F1554, con tuerca')]
alto = 22
pg.draw_rect(fitz.Rect(cols[0], LY, cols[-1], LY + alto * (len(filas) + 1)), color=NEGRO, width=1.1)
for i in range(1, len(filas) + 1):
    linea(fitz.Point(cols[0], LY + alto * i), fitz.Point(cols[-1], LY + alto * i), 0.6)
for x in cols[1:-1]:
    linea(fitz.Point(x, LY), fitz.Point(x, LY + alto * (len(filas) + 1)), 0.6)
for x, t in zip(cols, ['ITEM', 'CANTIDAD', 'COMPONENTE', 'DESCRIPCIÓN']):
    texto(fitz.Point(x + 5, LY + 15), t, 8.5, fuente='hebo')
filas_rect = {}
for i, f in enumerate(filas):
    y = LY + alto * (i + 1)
    for x, t in zip(cols, f):
        texto(fitz.Point(x + 5, y + 15), t, 8.5)
    filas_rect[f[0]] = [cols[0], y, cols[-1], y + alto]
texto(fitz.Point(LX, LY - 10), 'LISTA DE PARTES', 11, fuente='hebo')
texto(fitz.Point(LX, LY + alto * 7 + 6), 'NOTAS', 10, fuente='hebo')
notas = ['1. Medidas en milímetros salvo indicación.', '2. Soldadura de filete de 6 mm en todo el contorno de cartelas y columna.',
         '3. Las líneas grises discontinuas son aristas ocultas y ejes.', '4. Plano ficticio para aprender a usar la herramienta.']
for i, n in enumerate(notas):
    texto(fitz.Point(LX, LY + alto * 7 + 24 + i * 14), n, 8.5)

pdf_bytes = doc.tobytes(garbage=3, deflate=True)
open(os.path.join(salida, 'plano_soporte_ejemplo.pdf'), 'wb').write(pdf_bytes)

# ---------------------------------------------------------------- proyecto
def hp(x, z): q = P(x, z); return [round(q.x, 3), round(q.y, 3)]
def ha(x, y): q = A(x, y); return [round(q.x, 3), round(q.y, 3)]
def rect_pts(f, x0, a0, x1, a1): return [f(x0, a0), f(x1, a0), f(x1, a1), f(x0, a1)]
def circ(f, x, a, r): return {'forma': 'circulo', 'centro': f(x, a), 'radio': round(r * S, 4)}
K = ESC * 25.4 / 72
vistas = [
    {'id': 'v-planta', 'planoId': 'p-soporte', 'pagina': 1, 'nombre': 'Planta', 'tipo': 'planta', 'rect': [PX - 250 * S - 30, PZ - 140 * S - 34, PX + 250 * S + 30, PZ + 140 * S + 34], 'origen': [PX, PZ],
     'mmPorUnidad': K, 'escalaFuente': 'plano', 'escalaTexto': '1:5', 'sinEscala': False, 'desfase': [0, 0, 0]},
    {'id': 'v-alzado', 'planoId': 'p-soporte', 'pagina': 1, 'nombre': 'Alzado frontal', 'tipo': 'frontal', 'rect': [AX - 250 * S - 30, AY - 360 * S - 10, AX + 250 * S + 30, AY + 100 * S], 'origen': [AX, AY],
     'mmPorUnidad': K, 'escalaFuente': 'plano', 'escalaTexto': '1:5', 'sinEscala': False, 'desfase': [0, 0, 0]},
]
def ub_globos(num):
    out = []
    for g in globos.get(num, []):
        cx, cy, r = g['globo']
        out.append({'id': 'u-g%s-%s' % (num, g['vista']), 'planoId': 'p-soporte', 'pagina': 1, 'tipo': 'llamada', 'texto': num, 'globo': [cx, cy, r], 'rect': [cx - r, cy - r, cx + r, cy + r], 'guia': g['guia'], 'destino': g['destino']})
    f = filas_rect[num]
    fila = next(x for x in filas if x[0] == num)
    out.append({'id': 'u-l%s' % num, 'planoId': 'p-soporte', 'pagina': 1, 'tipo': 'lista', 'texto': ' '.join(fila), 'rect': f})
    return out
def trazo(vista, forma, op='extruir', prof=10, desp=0, huecos=None, eje='vertical'):
    t = {'vistaId': vista, 'operacion': op, 'profundidad': prof, 'desplazamiento': desp, 'eje': eje, 'huecos': huecos or []}
    t.update(forma); return t
el = []
el.append({'id': 'e-soporte', 'padreId': None, 'tipo': 'conjunto', 'codigo': '', 'nombre': 'SOPORTE DE EJEMPLO', 'descripcion': 'Conjunto completo del plano EJ-0001-M-0001 (ficticio).', 'color': None, 'visible': True, 'ubicaciones': []})
el.append({'id': 'e-placa', 'padreId': 'e-soporte', 'tipo': 'pieza', 'codigo': '1', 'nombre': 'PLACA BASE', 'descripcion': 'Placa de acero A36, 400 x 250 x 20, 4 agujeros Ø22.', 'color': '#7f9cb0', 'visible': True,
           'trazo': trazo('v-planta', {'forma': 'poligono', 'puntos': rect_pts(hp, -200, -125, 200, 125)}, prof=20, desp=0,
                          huecos=[circ(hp, x, z, 11) for x in (-160, 160) for z in (-85, 85)]), 'ubicaciones': ub_globos('1')})
el.append({'id': 'e-columna', 'padreId': 'e-soporte', 'tipo': 'pieza', 'codigo': '2', 'nombre': 'COLUMNA', 'descripcion': 'Tubo de 4" cédula 40 (Ø114,3 x 6,02), L = 300.', 'color': '#c9a15a', 'visible': True,
           'trazo': trazo('v-planta', circ(hp, 0, 0, 57.15), prof=300, desp=20, huecos=[circ(hp, 0, 0, 51)]), 'ubicaciones': ub_globos('2')})
el.append({'id': 'e-cartelas', 'padreId': 'e-soporte', 'tipo': 'conjunto', 'codigo': '3', 'nombre': 'CARTELA', 'descripcion': 'Placa de acero A36, e = 12. Dos unidades.', 'color': None, 'visible': True, 'ubicaciones': ub_globos('3')})
for lado, sx in (('derecha', 1), ('izquierda', -1)):
    el.append({'id': 'e-cartela-' + lado, 'padreId': 'e-cartelas', 'tipo': 'pieza', 'codigo': '', 'nombre': 'Cartela ' + lado, 'descripcion': '', 'color': '#6fa38a', 'visible': True,
               'trazo': trazo('v-alzado', {'forma': 'poligono', 'puntos': [ha(sx * 57.15, 20), ha(sx * 180, 20), ha(sx * 57.15, 170)]}, prof=12, desp=-6), 'ubicaciones': []})
el.append({'id': 'e-brida', 'padreId': 'e-soporte', 'tipo': 'pieza', 'codigo': '4', 'nombre': 'BRIDA SUPERIOR', 'descripcion': 'Placa de acero A36, 200 x 200 x 15, 4 agujeros Ø18.', 'color': '#b97a6a', 'visible': True,
           'trazo': trazo('v-planta', {'forma': 'poligono', 'puntos': rect_pts(hp, -100, -100, 100, 100)}, prof=15, desp=320,
                          huecos=[circ(hp, x, z, 9) for x in (-70, 70) for z in (-70, 70)]), 'ubicaciones': ub_globos('4')})
el.append({'id': 'e-pernos', 'padreId': 'e-soporte', 'tipo': 'conjunto', 'codigo': '5', 'nombre': 'PERNO DE ANCLAJE', 'descripcion': 'Ø20 (3/4"), L = 120, ASTM F1554, con tuerca. Cuatro unidades.', 'color': None, 'visible': True, 'ubicaciones': ub_globos('5')})
n = 0
for x in (160, -160):
    for z in (85, -85):
        n += 1
        el.append({'id': 'e-perno-%d' % n, 'padreId': 'e-pernos', 'tipo': 'pieza', 'codigo': '', 'nombre': 'Perno %d (X %+d, Z %+d)' % (n, x, z), 'descripcion': 'Pieza de revolución: rectángulo del alzado girado sobre su eje vertical.', 'color': '#8c84b8', 'visible': True,
                   'trazo': trazo('v-alzado', {'forma': 'poligono', 'puntos': rect_pts(ha, x - 10, -80, x + 10, 40)}, op='revolucion', desp=z), 'ubicaciones': []})
proyecto = {
    'formato': 'planos-modelos-3d', 'version': 1, 'nombre': 'Ejemplo · soporte modelado desde su plano', 'unidades': 'mm',
    'descripcion': 'Plano ficticio EJ-0001-M-0001 con planta y alzado a escala 1:5. Las piezas se trazaron sobre el plano y se extruyeron o revolucionaron.',
    'creado': '2026-10-26T00:00:00.000Z', 'modificado': '2026-10-26T00:00:00.000Z',
    'planos': [{'id': 'p-soporte', 'nombre': 'EJ-0001 · soporte (plano de ejemplo)', 'archivo': 'a-soporte', 'tipo': 'pdf', 'mime': 'application/pdf', 'paginas': [{'ancho': W, 'alto': H, 'hoja': 'M-0001'}]}],
    'vistas': vistas, 'modelos': [], 'elementos': el,
    'camara': {'pos': [720, 560, 860], 'obj': [0, 120, 0]}, 'ajustes': {},
    'archivos': [{'id': 'a-soporte', 'nombre': 'plano_soporte_ejemplo.pdf', 'mime': 'application/pdf', 'ruta': 'archivos/a-soporte__plano_soporte_ejemplo.pdf', 'bytes': len(pdf_bytes)}],
}
ruta = os.path.join(salida, 'ejemplo_soporte.p3d')
with zipfile.ZipFile(ruta, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('proyecto.json', json.dumps(proyecto, ensure_ascii=False))
    z.writestr(zipfile.ZipInfo('archivos/a-soporte__plano_soporte_ejemplo.pdf'), pdf_bytes)
    z.writestr('LEEME.txt', 'Proyecto de ejemplo de «Planos y modelos 3D» (plano ficticio, no es un plano de la ACP).\r\n')
print('Plano:', len(pdf_bytes), 'bytes · proyecto:', os.path.getsize(ruta), 'bytes ·', len(el), 'elementos')
