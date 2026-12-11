# -*- coding: utf-8 -*-
"""Empaqueta la entrega del manual Modix BIG-Meter V4 en la carpeta ENTREGA (junto a la carpeta del proyecto).

Genera:
  MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip   proyecto completo (carpeta MODIX_BIGMETER_V4_MANUAL/)
  MODIX_BIGMETER_V4_WEB_GitHubPages.zip            solo el manual web (contenido de 02_Manual_Interactivo en la raíz)
  Manual-Modix-BigMeter-V4.html                    copia suelta del HTML (necesita sus carpetas: ver LEEME_ENTREGA.txt)
  Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf      copia suelta del PDF
  Capturas_de_pantalla/                            capturas reales de escritorio, tableta y celular

Excluye archivos temporales (_herramientas/salida, __pycache__) y comprueba que no entre nada sensible.
Uso:  py -I empaquetar.py [--destino carpeta]
"""
import os
import re
import shutil
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..'))
NOMBRE = os.path.basename(RAIZ)
APP = os.path.join(RAIZ, '02_Manual_Interactivo')
DESTINO = sys.argv[sys.argv.index('--destino') + 1] if '--destino' in sys.argv else os.path.join(os.path.dirname(RAIZ), 'ENTREGA')

EXCLUIR_DIR = {'__pycache__', 'salida', '_perfil_edge', 'node_modules', '.git'}
EXCLUIR_ARCH = re.compile(r'(\.pyc$|^_guia_preparada\.html$|^Thumbs\.db$|^desktop\.ini$|\.tmp$|\.log$)', re.I)
PROHIBIDO_NOMBRE = re.compile(r'(_perfil_edge|clave|password|contrase|cookies|login data|\.env$|credencial)', re.I)
PROHIBIDO_TEXTO = [re.compile(p, re.I) for p in (r'\b(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b',
                                                    r'FABLAB', r'AppData', r'pancanal\.com', r'jlmunoz')]
TEXTO_EXT = ('.html', '.js', '.mjs', '.css', '.md', '.txt', '.csv', '.json', '.py', '.svg')


def archivos(base):
    for d, subdirs, nombres in os.walk(base):
        subdirs[:] = sorted(s for s in subdirs if s not in EXCLUIR_DIR)
        for n in sorted(nombres):
            if not EXCLUIR_ARCH.search(n):
                yield os.path.join(d, n)


def revisar(ruta, rel):
    if PROHIBIDO_NOMBRE.search(rel.replace('\\', '/')):
        raise SystemExit('Nombre de archivo no permitido en la entrega: ' + rel)
    if ruta.lower().endswith(TEXTO_EXT):
        txt = open(ruta, encoding='utf-8', errors='ignore').read()
        for p in PROHIBIDO_TEXTO:
            m = p.search(txt)
            if m and not rel.endswith('empaquetar.py'):
                raise SystemExit('Texto sensible «%s» en %s' % (m.group(0), rel))


def comprimir(zip_path, base, prefijo):
    n = 0
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for ruta in archivos(base):
            rel = os.path.relpath(ruta, base)
            revisar(ruta, rel)
            z.write(ruta, (prefijo + '/' if prefijo else '') + rel.replace('\\', '/'))
            n += 1
    return n


LEEME = """MANUAL INTERACTIVO MODIX BIG-METER V4 · VERSIÓN 1.0 · ENTREGA

1. MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip
   Paquete completo. Descomprímalo y abra MODIX_BIGMETER_V4_MANUAL/00_LEEME.html (portada con enlaces a todo).
   Contiene el manual web, el PDF, el documento editable, los imprimibles, documentos complementarios,
   imágenes, QR de videos, referencias, herramientas de mantenimiento, LEEME.md e informe de control de calidad.

2. Manual-Modix-BigMeter-V4.html
   IMPORTANTE: este HTML NO funciona solo. Necesita las carpetas assets/ y data/ que lo acompañan.
   Para usarlo, descomprima MODIX_BIGMETER_V4_WEB_GitHubPages.zip (o el paquete completo) y abra el HTML
   desde esa carpeta. Si se abre suelto, muestra el aviso «Faltan los archivos del manual».

3. MODIX_BIGMETER_V4_WEB_GitHubPages.zip
   Carpeta web lista para GitHub Pages (index.html en la raíz, rutas relativas, archivo .nojekyll).
   Para actualizar el sitio ya publicado, reemplace con este contenido los archivos del mismo repositorio,
   sin cambiar el nombre de Manual-Modix-BigMeter-V4.html ni las carpetas, y conserve .nojekyll.
   Las imágenes del área de clientes de Modix requieren su autorización para un sitio público (ver LEEME.md).

4. Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf
   Guía resumida. El QR de la portada y el texto «Manual completo en línea» del pie de cada página
   abren el manual web publicado (la dirección no aparece escrita).

5. Capturas_de_pantalla/
   Capturas reales del manual en navegador a 1440, 1024, 768 y 390 px de ancho (incluye la página de descargas).
"""


def sincronizar_documentos_web():
    """Copia en 02_Manual_Interactivo/documentos los imprimibles y las tarjetas QR que enlaza el manual web,
    para que funcionen también cuando solo se publica la carpeta web (GitHub Pages)."""
    doc = os.path.join(APP, 'documentos')
    os.makedirs(doc, exist_ok=True)
    for f in ('Calendario_Mantenimiento.pdf', 'Checklist_Operacion.pdf', 'Formato_Bitacora.pdf'):
        shutil.copy2(os.path.join(RAIZ, '05_PDF', f), doc)
    qr = open(os.path.join(RAIZ, '04_Videos_y_QR', 'Tarjetas_QR_Videos.html'), encoding='utf-8').read()
    open(os.path.join(doc, 'Tarjetas_QR_Videos.html'), 'w', encoding='utf-8').write(qr.replace('../02_Manual_Interactivo/assets/', '../assets/'))


def main():
    sincronizar_documentos_web()
    os.makedirs(DESTINO, exist_ok=True)
    pdf = os.path.join(RAIZ, '05_PDF', 'Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf')
    docx = os.path.join(RAIZ, '05_PDF', 'Manual_Modix_BIG_Meter_V4_Editable.docx')
    for f in (pdf, docx, os.path.join(APP, 'Manual-Modix-BigMeter-V4.html'), os.path.join(APP, '.nojekyll')):
        if not os.path.exists(f):
            raise SystemExit('Falta: ' + f)
    z1 = os.path.join(DESTINO, 'MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip')
    z2 = os.path.join(DESTINO, 'MODIX_BIGMETER_V4_WEB_GitHubPages.zip')
    n1 = comprimir(z1, RAIZ, NOMBRE)
    n2 = comprimir(z2, APP, '')
    shutil.copy2(os.path.join(APP, 'Manual-Modix-BigMeter-V4.html'), DESTINO)
    shutil.copy2(pdf, DESTINO)
    cap_src = os.path.join(RAIZ, '07_Control_de_Calidad', 'capturas')
    cap_dst = os.path.join(DESTINO, 'Capturas_de_pantalla')
    if os.path.isdir(cap_dst):
        shutil.rmtree(cap_dst)
    shutil.copytree(cap_src, cap_dst)
    open(os.path.join(DESTINO, 'LEEME_ENTREGA.txt'), 'w', encoding='utf-8').write(LEEME)
    print('Destino:', DESTINO)
    for f in sorted(os.listdir(DESTINO)):
        r = os.path.join(DESTINO, f)
        if os.path.isfile(r):
            print('  %-50s %8.1f MB' % (f, os.path.getsize(r) / 1048576))
    print('  Capturas_de_pantalla/: %d imágenes' % len(os.listdir(cap_dst)))
    print('Archivos: paquete completo %d | web %d' % (n1, n2))


if __name__ == '__main__':
    main()
