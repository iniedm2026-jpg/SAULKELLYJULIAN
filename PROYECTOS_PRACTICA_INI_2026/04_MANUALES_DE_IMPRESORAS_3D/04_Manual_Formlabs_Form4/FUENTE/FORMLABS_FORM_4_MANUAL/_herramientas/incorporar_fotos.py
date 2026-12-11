"""Incorpora al manual las fotografías tomadas por el equipo institucional.

Uso:  py -I incorporar_fotos.py [--simular]

1. Guarde cada fotografía con su código exacto (lista: 01_Documentos/03_Checklist_Fotografias.html) en
   03_Imagenes_Formlabs/<carpeta indicada>/<CÓDIGO>.jpg   (también se acepta .jpeg o .png)
   Ejemplo: 03_Imagenes_Formlabs/30_Guias_Paso_a_Paso/desembalar/G-desembalar-01.jpg
2. Ejecute este script. Para cada fotografía pendiente que encuentre:
   - crea la copia web optimizada (JPEG de 1600 px como máximo, calidad 82, sin metadatos EXIF/GPS)
     en 02_Manual_Interactivo/assets/img/<carpeta>/<CÓDIGO>.jpg;
   - en data/photos.js cambia la ficha de «pendiente» a «fotografía institucional · ACP».
3. Abra el manual y revise la fotografía en su guía.

Antes de incorporar una fotografía, compruebe que no muestra números de serie, direcciones IP, nombres de red,
contraseñas, pantallas con datos institucionales, documentos internos ni personas sin su consentimiento.
importar.js también reconoce estas fotografías si se vuelve a importar el contenido.
"""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIG = ROOT / '03_Imagenes_Formlabs'
WEB = ROOT / '02_Manual_Interactivo' / 'assets' / 'img'
PHOTOS = ROOT / '02_Manual_Interactivo' / 'data' / 'photos.js'
MAX = 1600


def main():
    simular = '--simular' in sys.argv
    txt = PHOTOS.read_text(encoding='utf-8')
    m = re.search(r'FL4\.photos = (\[.*\]);?\s*$', txt, re.S)
    if not m:
        raise SystemExit('No se reconoce el formato de data/photos.js')
    fotos = json.loads(m.group(1))
    nuevas = []
    for p in fotos:
        if not p.get('pend'):
            continue
        src = next((ORIG / p['d'] / (p['c'] + e) for e in ('.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG') if (ORIG / p['d'] / (p['c'] + e)).exists()), None)
        if not src:
            continue
        nuevas.append((p, src))
    print('Fotografías pendientes:', sum(1 for p in fotos if p.get('pend')), '· encontradas para incorporar:', len(nuevas))
    if simular or not nuevas:
        for p, src in nuevas:
            print('  ', p['c'], '←', src.relative_to(ROOT))
        return
    for p, src in nuevas:
        dst = WEB / p['d'] / (p['c'] + '.jpg')
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im)  # respeta la orientación de la cámara
            if im.mode in ('RGBA', 'LA', 'P'):
                fondo = Image.new('RGB', im.size, 'white')
                im = im.convert('RGBA')
                fondo.paste(im, mask=im.split()[-1])
                im = fondo
            im = im.convert('RGB')
            im.thumbnail((MAX, MAX), Image.LANCZOS)
            im.save(dst, 'JPEG', quality=82, optimize=True, progressive=True)  # sin EXIF (no se copia)
        p.pop('pend', None)
        p.update({'tipo': 'S', 'inst': True, 'origen': 'Autoridad del Canal de Panamá', 'f': p['c'] + '.jpg'})
        print('  incorporada', p['c'])
    PHOTOS.write_text(txt[:m.start(1)] + json.dumps(fotos, ensure_ascii=False, indent=1) + txt[m.end(1):], encoding='utf-8')
    print('data/photos.js actualizado. Pendientes restantes:', sum(1 for p in fotos if p.get('pend')))


if __name__ == '__main__':
    main()
