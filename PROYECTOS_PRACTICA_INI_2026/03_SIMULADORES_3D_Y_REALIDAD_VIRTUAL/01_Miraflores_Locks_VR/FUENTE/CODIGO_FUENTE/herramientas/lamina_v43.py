# V4.3 · Láminas «antes (V4.2) / después (V4.3)» con la MISMA cámara para cada hallazgo del paquete V4.3.
# No retoca las capturas: sólo las escala y las une con un rótulo.
# Uso: python herramientas/lamina_v43.py <carpeta_antes> <carpeta_despues> <carpeta_salida>
import sys, os
from PIL import Image, ImageDraw, ImageFont

A, D, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
TIT = {
  'c02_calles_suelo': 'Captura 02 · calles al sur del Centro de Visitantes, al nivel del suelo',
  'c03_puertas_caseta': 'Captura 03 · caseta de control: puertas en arco de la fachada este',
  'c04_escalera_norte': 'Captura 04 · caseta: escalera exterior del extremo norte (lado oeste)',
  'c04_escalera_sur': 'Captura 04 · caseta: escalera exterior del extremo sur (lado oeste)',
  'c05_mecanismo_compuerta': 'Captura 05 · mecanismo de la hoja M1 (vía Este) visto desde el agua',
  'c06_actuador_desde_arriba': 'Fotos 06/08 · actuador y soporte sobre la cubierta de la hoja',
  'c07_rampita': 'Fotos 07/08 · rampita amarilla y placas del coronamiento',
  'c09_mirador_anillos': 'Captura 09 · mirador de anillos del Centro de Visitantes',
  'c09_mirador_sur': 'Captura 09 · mirador de anillos desde el sur (escalera)',
  'c10_arboles_lejos_del_centro': 'Captura 10 · árboles a 1,4 km del centro (la «roca sobre el árbol»)',
  'general_menu': 'Vista general (misma cámara que el menú)',
}
try: font = ImageFont.truetype('arial.ttf', 26); small = ImageFont.truetype('arial.ttf', 20)
except Exception: font = small = ImageFont.load_default()
for f in sorted(os.listdir(D)):
    k = os.path.splitext(f)[0]
    pa = os.path.join(A, f)
    if not os.path.exists(pa): continue
    a, d = Image.open(pa).convert('RGB'), Image.open(os.path.join(D, f)).convert('RGB')
    w, h = 960, int(960 * a.height / a.width)
    S = Image.new('RGB', (2 * w + 30, h + 90), (18, 24, 30)); dr = ImageDraw.Draw(S)
    S.paste(a.resize((w, h), Image.LANCZOS), (10, 80)); S.paste(d.resize((w, h), Image.LANCZOS), (w + 20, 80))
    dr.text((12, 10), TIT.get(k, k), fill=(240, 240, 240), font=font)
    dr.text((12, 48), 'ANTES · V4.2', fill=(230, 160, 90), font=small); dr.text((w + 22, 48), 'DESPUÉS · V4.3 (misma cámara)', fill=(120, 220, 140), font=small)
    S.save(os.path.join(OUT, 'LAMINA_' + k + '.jpg'), quality=88)
    print('lámina', k)
