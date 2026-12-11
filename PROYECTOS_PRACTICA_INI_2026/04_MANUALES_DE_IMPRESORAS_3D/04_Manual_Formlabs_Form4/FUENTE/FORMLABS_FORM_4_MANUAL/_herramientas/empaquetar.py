# -*- coding: utf-8 -*-
"""Empaqueta la entrega (no publica nada).

Crea, junto a la carpeta del proyecto, ENTREGA_FINAL/ con:
  FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0.zip   proyecto completo (manual, datos, imágenes, PDF, DOCX, documentos, herramientas, informe)
  FORMLABS_FORM_4_GITHUB_PAGES.zip              contenido de 02_Manual_Interactivo con index.html en la raíz (+ .nojekyll)
  Manual_Formlabs_Form_4_Guia_Resumida.pdf      copia de la guía resumida
  Capturas_Escritorio/, Capturas_Tableta/, Capturas_Movil/   capturas reales del manual
  LEEME_ENTREGA.md
Uso:  py -I empaquetar.py
"""
import os, shutil, zipfile, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..'))
NOMBRE = os.path.basename(RAIZ)  # FORMLABS_FORM_4_MANUAL
DEST = os.path.join(os.path.dirname(RAIZ), 'ENTREGA_FINAL')
EXCLUIR_DIRS = {'__pycache__', os.path.join('_herramientas', 'pdf_guia', 'img')}
EXCLUIR_ARCH = {os.path.join('_herramientas', 'pdf_guia', '_guia_indice.html')}
COMPRIMIDOS = ('.jpg', '.jpeg', '.png', '.mp4', '.pdf', '.docx', '.zip', '.webp', '.gif', '.woff', '.woff2')


def agregar(z, ruta, arc):
    tipo = zipfile.ZIP_STORED if ruta.lower().endswith(COMPRIMIDOS) else zipfile.ZIP_DEFLATED
    z.write(ruta, arc, compress_type=tipo)


def recorrer(base):
    for r, ds, fs in os.walk(base):
        rel = os.path.relpath(r, base)
        ds[:] = sorted(d for d in ds if d not in EXCLUIR_DIRS and os.path.normpath(os.path.join(rel, d)) not in EXCLUIR_DIRS)
        for f in sorted(fs):
            if f.startswith('~$') or f.endswith('.tmp'):
                continue
            rf = os.path.normpath(os.path.join(rel, f))
            if rf in EXCLUIR_ARCH:
                continue
            yield os.path.join(r, f), rf


def zip_completo(out):
    n = 0
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for ruta, rel in recorrer(RAIZ):
            agregar(z, ruta, NOMBRE + '/' + rel.replace(os.sep, '/'))
            n += 1
    return n


def zip_pages(out):
    app = os.path.join(RAIZ, '02_Manual_Interactivo')
    n = 0
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for ruta, rel in recorrer(app):
            agregar(z, ruta, rel.replace(os.sep, '/'))
            n += 1
        z.writestr('.nojekyll', '')  # GitHub Pages: servir los archivos tal cual, sin Jekyll
    return n + 1


def verificar(out, imprescindibles):
    with zipfile.ZipFile(out) as z:
        malo = z.testzip()
        nombres = set(z.namelist())
    faltan = [x for x in imprescindibles if x not in nombres]
    return malo, faltan, len(nombres)


def main():
    t0 = time.time()
    os.makedirs(DEST, exist_ok=True)
    zc = os.path.join(DEST, 'FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0.zip')
    zp = os.path.join(DEST, 'FORMLABS_FORM_4_GITHUB_PAGES.zip')
    n1 = zip_completo(zc)
    n2 = zip_pages(zp)
    imp_c = [NOMBRE + '/' + x for x in ('LEEME.md', '00_LEEME.html', '02_Manual_Interactivo/index.html', '02_Manual_Interactivo/Manual-Formlabs-Form-4.html',
                                         '05_PDF/Manual_Formlabs_Form_4_Guia_Resumida.pdf', '05_PDF/Manual_Formlabs_Form_4_Editable.docx', '05_PDF/Calendario_Mantenimiento.pdf',
                                         '05_PDF/Checklist_Operacion.pdf', '07_Control_de_Calidad/Informe_Control_de_Calidad.md', '06_Fuentes_y_Referencias/Referencias.md',
                                         '01_Documentos/07_Tarjetas_QR_Videos.html', '04_Videos_y_QR/Lista_Videos.md')]
    imp_p = ['index.html', 'Manual-Formlabs-Form-4.html', 'assets/css/app.css', 'assets/js/core.js', 'data/chapters.js', '.nojekyll']
    r1, r2 = verificar(zc, imp_c), verificar(zp, imp_p)
    shutil.copy2(os.path.join(RAIZ, '05_PDF', 'Manual_Formlabs_Form_4_Guia_Resumida.pdf'), DEST)
    caps = os.path.join(RAIZ, '07_Control_de_Calidad', 'capturas')
    grupos = {'Capturas_Escritorio': ('1920_', '1440_', '1024_'), 'Capturas_Tableta': ('768_',), 'Capturas_Movil': ('390_',)}
    ncap = {}
    for g, pref in grupos.items():
        d = os.path.join(DEST, g)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        fs = [f for f in os.listdir(caps) if f.startswith(pref) and f.endswith('.png')]
        for f in fs:
            shutil.copy2(os.path.join(caps, f), d)
        ncap[g] = len(fs)
    mb = lambda p: os.path.getsize(p) / 1048576
    leeme = ['# Entrega final — Manual Formlabs Form 4 (versión 1.0)', '',
             'División de Ingeniería · Autoridad del Canal de Panamá · Material de consulta interna. **No publicado.**', '',
             '| Archivo | Contenido |', '|---|---|',
             '| `FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0.zip` (%.0f MB, %d archivos) | Proyecto completo: manual interactivo, datos, imágenes y animaciones originales, logotipos, PDF, DOCX, documentos complementarios, QR, fuentes, herramientas e informe de pruebas |' % (mb(zc), r1[2]),
             '| `FORMLABS_FORM_4_GITHUB_PAGES.zip` (%.0f MB, %d archivos) | Solo el manual web, con `index.html` en la raíz, listo para alojamiento estático cuando se decida publicarlo |' % (mb(zp), r2[2]),
             '| `Manual_Formlabs_Form_4_Guia_Resumida.pdf` | Guía resumida de operación y mantenimiento (sin enlaces al manual web) |',
             '| `Capturas_Escritorio/` (%d), `Capturas_Tableta/` (%d), `Capturas_Movil/` (%d) | Capturas reales del manual generadas en Chrome |' % (ncap['Capturas_Escritorio'], ncap['Capturas_Tableta'], ncap['Capturas_Movil']), '',
             '## Abrir el manual', '',
             '`Manual-Formlabs-Form-4.html` (igual que `index.html`) **depende** de sus carpetas `assets/` y `data/`, así que no funciona como archivo suelto. Descomprima cualquiera de los dos ZIP y abra:', '',
             '- desde el paquete completo: `FORMLABS_FORM_4_MANUAL/00_LEEME.html`, o directamente `FORMLABS_FORM_4_MANUAL/02_Manual_Interactivo/Manual-Formlabs-Form-4.html`;',
             '- desde el ZIP de GitHub Pages: `Manual-Formlabs-Form-4.html` o `index.html`.', '',
             'Funciona con doble clic, sin internet (salvo los videos de YouTube). Las instrucciones completas están en `LEEME.md` del paquete.', '']
    open(os.path.join(DEST, 'LEEME_ENTREGA.md'), 'w', encoding='utf-8').write('\n'.join(leeme))
    print('Destino:', DEST)
    print('Completo: %.1f MB · %d archivos · integridad %s · faltan %s' % (mb(zc), r1[2], 'OK' if r1[0] is None else r1[0], r1[1]))
    print('GitHub Pages: %.1f MB · %d archivos · integridad %s · faltan %s' % (mb(zp), r2[2], 'OK' if r2[0] is None else r2[0], r2[1]))
    print('Capturas:', ncap, '· %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main()
