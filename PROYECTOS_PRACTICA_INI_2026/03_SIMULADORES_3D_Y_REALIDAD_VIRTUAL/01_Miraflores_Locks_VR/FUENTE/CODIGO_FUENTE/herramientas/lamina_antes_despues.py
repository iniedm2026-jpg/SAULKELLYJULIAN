# Une cada captura "antes" y "después" tomada con la MISMA cámara en una lámina lado a lado con un rótulo.
# No modifica las imágenes (solo las escala a la mitad para la lámina).
# Uso: python herramientas/lamina_antes_despues.py Capturas_V4/antes_despues [V3 V4]   (archivos antes_V3_<vista>.jpg / despues_V4_<vista>.jpg)
import sys, os
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; VA = sys.argv[2] if len(sys.argv) > 2 else 'V3'; VD = sys.argv[3] if len(sys.argv) > 3 else 'V4' 
names = {
  'general': 'Vista general desde el sureste (entorno real)',
  'cvm_110435': 'Centro de Visitantes desde el muro este (como la foto 20261006_110435)',
  'aerea_2023': 'CVM, IMAX y caseta (como la aérea oficial del 2023-05-30)',
  'imax_2025': 'Teatro IMAX (como la foto ACP del 2025-04-24)',
  'mirador_2024': 'Mirador de anillos y caseta (como la foto ACP del 2024-02-25)',
  'vertedero': 'Vertedero de Miraflores (al este de la entrada norte)',
  'sur': 'Cámaras inferiores y cauce al Pacífico',
  'norte': 'Lago Miraflores y canal de acceso de Cocolí',
  'caseta_noreste': 'Caseta de control desde el noreste (fotos 110421/110422)',
  'vertedero_poza': 'Vertedero desde la poza de disipación (aguas abajo)',
  'puentes_poza': 'Puentes de servicio sobre la salida de la poza (OSM 85686958 y 1280703669)',
  'viaducto': 'Viaducto del antiguo Puente Giratorio de Miraflores desde el sureste',
  'viaducto_oeste': 'Viaducto del antiguo puente giratorio desde el muro este de las esclusas inferiores',
  'compuerta_cerca': 'Compuertas centrales de la vía Este desde el muro lateral',
  'compuerta_inferior': 'Compuertas inferiores desde el muro central',
  'locomotora_cerca': 'Locomotora estacionada (vía de retorno)',
  'caseta_cerca': 'Caseta de control (1913) desde el noreste',
  'cvm_cerca': 'Centro de Visitantes desde el muro este',
  'edificios_sur': 'Edificios de techo rojo al sur del Centro de Visitantes',
  'cocoli_aerea': 'Esclusas de Cocolí desde el aire',
  'cocoli_cerca': 'Cocolí: cámara superior, compuertas rodantes y tinas',
  'caseta_foto2026': 'Caseta de control como la foto de dominio público del 16-01-2026',
  'locomotora_foto2025': 'Mula como la foto de dominio público de la unidad 119 (08-04-2025)',
  'corozal_721': 'Corozal Oeste: Edificio 721 (ACP) y su entorno',
  'corozal_aerea': 'Corozal Oeste desde el aire',
}
try: font = ImageFont.truetype('arial.ttf', 24); small = ImageFont.truetype('arial.ttf', 20)
except Exception: font = small = ImageFont.load_default()
for key, title in names.items():
    a, b = os.path.join(d, f'antes_{VA}_{key}.jpg'), os.path.join(d, f'despues_{VD}_{key}.jpg')
    if not (os.path.exists(a) and os.path.exists(b)): continue
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    w = 960; A = A.resize((w, int(A.height * w / A.width))); B = B.resize((w, int(B.height * w / B.width)))
    H = 50; M = Image.new('RGB', (2 * w + 10, A.height + H), (24, 26, 30)); dr = ImageDraw.Draw(M)
    M.paste(A, (0, H)); M.paste(B, (w + 10, H))
    dr.text((12, 13), title, fill=(232, 177, 15), font=font)
    dr.text((w - 160, 15), f'ANTES · {VA}', fill=(240, 240, 240), font=small); dr.text((2 * w + 10 - 170, 15), f'DESPUÉS · {VD}', fill=(240, 240, 240), font=small)
    M.save(os.path.join(d, f'LAMINA_{key}.jpg'), quality=88)
    print('lámina', key)
