# Copia reducida (JPEG) de las imágenes oficiales usadas en la guía resumida.
import os, sys
from PIL import Image
R = 'D:/manual BAMBULAB H2S/H2S_Manual_Fase1/BAMBULAB_H2S_MANUAL/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')
IMGS = {
  'portada': ('01_Fotografias_Generales/H2S_001_H2S_Version_Laser_Izquierda_Estandar_Derecha.jpg', 'derecha'),
  'frontal': ('01_Fotografias_Generales/H2S_002_Vista_Frontal_Componentes_Rotulados.jpg', None),
  'encendido': ('05_Encendido/H2S_027_Llave_Cable_Alimentacion_Interruptor_Pasos_1_3.jpg', None),
  'tornillos': ('04_Instalacion/H2S_024_Tornillos_Sujecion_Cama_1_4.jpg', None),
  'eje_x': ('20_Ejes_XYZ/H2S_108_Aceite_Guia_Lineal_Eje_X.jpg', None),
  'eje_z': ('20_Ejes_XYZ/H2S_110_Husillo_Varilla_Eje_Z.jpg', None),
  'hebilla': ('18_Cambio_Hotend/H2S_095_Cierre_Placa_Izquierda_Bloqueo_Anillo_Derecho.jpg', None),
  'laser': ('26_Modulo_Laser_Opcional/H2S_117_Partes_Modulo_Laser.jpg', None),
  'def_warping': ('16_Defectos_Impresion/H2S_064_Warping.jpg', None),
  'def_stringing': ('16_Defectos_Impresion/H2S_067_Stringing.jpg', None),
  'def_subextrusion': ('16_Defectos_Impresion/H2S_065_Subextrusion.jpg', None),
  'def_spaghetti': ('16_Defectos_Impresion/H2S_071_Spaghetti_Detectado_Camara.jpg', None),
}
for k, (f, crop) in IMGS.items():
    im = Image.open(R + f).convert('RGB')
    if crop == 'derecha':
        w, h = im.size
        im = im.crop((int(w * 0.5), 0, w, h))
    im.thumbnail((1100, 1100), Image.LANCZOS)
    im.save(os.path.join(OUT, k + '.jpg'), 'JPEG', quality=84, optimize=True)
    print(k, im.size)
