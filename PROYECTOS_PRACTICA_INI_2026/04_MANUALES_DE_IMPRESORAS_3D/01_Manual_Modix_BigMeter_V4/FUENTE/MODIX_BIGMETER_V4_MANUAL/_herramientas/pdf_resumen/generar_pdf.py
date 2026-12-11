# -*- coding: utf-8 -*-
"""Genera «Manual Modix BIG-Meter V4 — Guía resumida de operación y mantenimiento» (PDF, tamaño carta).

Proceso:
  1. Prepara guia_resumida.html: resuelve las imágenes por clave (data-k → archivo y código MDX-### del
     catálogo data/photos.js) y la ranura del enlace al manual web (ver URL_MANUAL_WEB).
  2. Chrome (sin interfaz) imprime el HTML con marcadores; con ellos se obtienen las páginas reales de cada
     sección y se completan los números del índice. Se repite hasta que el índice se estabiliza.
  3. PyMuPDF agrega los marcadores del documento, los metadatos y, si hay URL, el acceso al manual web.
  4. Comprueba el acceso (enlaces, sin la dirección escrita) o, sin URL, que no quede rastro.

ACCESO AL MANUAL WEB (URL_MANUAL_WEB o --url):
  - Portada: QR vectorial de 22 mm con margen blanco y el texto «Manual completo en línea», abajo a la derecha
    (banda gris del pie). Ambos son hipervínculos a la URL.
  - Demás páginas: solo el texto «Manual completo en línea», enlazado, en el pie a la derecha, alineado con
    «Página N de M» (que va al centro del pie).
  - La dirección no se escribe en ninguna parte: solo queda como destino del enlace y dentro del QR.
    Antes de dibujar, se comprueba que ningún texto o imagen invada esa zona.
  - Con URL_MANUAL_WEB vacía no se agrega nada y se verifica que el PDF no contenga referencias al manual web.
  - verificar_acceso_pdf.py decodifica el QR de la portada y prueba los enlaces de todas las páginas.

Uso:  py -I generar_pdf.py [--url https://...] [--salida archivo.pdf] [--paginas carpeta_png]
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import fitz  # PyMuPDF

URL_MANUAL_WEB = 'https://sbarria1209-droid.github.io/MODIX_BIGMETER_V4_MANUAL/Manual-Modix-BigMeter-V4.html'

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
APP = os.path.join(RAIZ, '02_Manual_Interactivo')
HTML = os.path.join(AQUI, 'guia_resumida.html')
SALIDA_DEF = os.path.join(RAIZ, '05_PDF', 'Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf')
NAVEGADORES = [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
               r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
TITULO = 'Manual Modix BIG-Meter V4 — Guía resumida de operación y mantenimiento'
TEXTO_PIE = 'Manual completo en línea'
MM = 72 / 25.4
QR_MM, QR_DER_MM, QR_INF_MM, QR_MARGEN_MM = 22, 15, 5, 2.2  # tamaño, distancia al borde derecho e inferior, margen blanco
TEXTO_PT, TEXTO_SEP_MM = 8, 4.6
FUENTE_PIE = r'C:\Windows\Fonts\seguisb.ttf'  # Segoe UI Semibold (la del pie de Chrome)
VISIBLE_PROHIBIDO = ['github', 'sbarria', 'manual-modix-bigmeter-v4.html', 'modix_bigmeter_v4_manual']
PROHIBIDO_SIN_URL = ['github', 'insertar enlace', 'manual en línea', 'manual completo en línea', 'enlace pendiente',
                     'url del manual', 'h2s', 'bambu']


def arg(nombre, defecto=None):
    if nombre in sys.argv:
        i = sys.argv.index(nombre)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else defecto
    return defecto


def catalogo():
    txt = open(os.path.join(APP, 'data', 'photos.js'), encoding='utf-8').read()
    datos = json.loads(txt[txt.index('['):txt.rindex(']') + 1])
    return {p['k']: p for p in datos}


def preparar(html, url):
    fotos = catalogo()
    faltan = []

    def fig(m):
        attrs, cuerpo = m.group(1), m.group(2)
        k = re.search(r'data-k="([^"]+)"', attrs).group(1)
        p = fotos.get(k)
        if not p:
            faltan.append(k)
            return m.group(0)
        src = '../../02_Manual_Interactivo/assets/img/fotos/' + p['f']
        img = '<img src="%s" alt="%s" width="%s" height="%s">' % (src, p['t'].replace('"', '&quot;'), p['w'], p['h'])
        cred = '<span class="cod">%s · © Modix</span>' % p['c']
        if '<figcaption>' in cuerpo:
            cuerpo = cuerpo.replace('</figcaption>', ' ' + cred + '</figcaption>', 1)
        else:
            cuerpo += '<figcaption>' + cred + '</figcaption>'
        return '<figure%s>%s%s</figure>' % (attrs, img, cuerpo)

    html = re.sub(r'<figure([^>]*data-k="[^"]+"[^>]*)>(.*?)</figure>', fig, html, flags=re.S)
    # Referencias: la dirección completa visible se convierte en hipervínculo activo
    html = re.sub(r'<td class="url">(https?://[^<\s]+)</td>',
                  lambda m: '<td class="url"><a href="%s">%s</a></td>' % (m.group(1), m.group(1)), html)
    if faltan:
        raise SystemExit('Claves de imagen sin archivo en el catálogo: %s' % ', '.join(sorted(set(faltan))))
    if url:
        html = html.replace('{{URL_MANUAL_WEB}}', url)
        html = re.sub(r'<!--URL:(INICIO|FIN)-->', '', html)
        qr = qr_svg(url)
        html = html.replace('{{QR_MANUAL_WEB}}', qr)
        html = html.replace('<body>', '<body class="con-url">', 1)
    else:
        html = re.sub(r'<!--URL:INICIO-->.*?<!--URL:FIN-->', '', html, flags=re.S)
        if '{{URL_MANUAL_WEB}}' in html or '{{QR_MANUAL_WEB}}' in html:
            raise SystemExit('Queda un marcador de URL fuera de los bloques <!--URL:INICIO--> … <!--URL:FIN-->')
    return html


def qr_matriz(url):
    """Módulos del QR (nivel M) con la misma biblioteca del manual web (assets/js/vendor/qrcode.js), vía Node."""
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};c.window.window=c.window;vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';window.qrcode=qrcode;',c);"
          "const q=c.window.qrcode(0,'M');q.addData(process.argv[2]);q.make();const n=q.getModuleCount(),m=[];"
          "for(let r=0;r<n;r++){let f='';for(let k=0;k<n;k++)f+=q.isDark(r,k)?'1':'0';m.push(f);}process.stdout.write(JSON.stringify(m));")
    r = subprocess.run(['node', '-e', js, os.path.join(APP, 'assets', 'js', 'vendor', 'qrcode.js'), url],
                       capture_output=True, text=True, check=True, encoding='utf-8')
    return json.loads(r.stdout)


def base_pie(pagina):
    """Línea base del pie de Chrome («Página N de M») para alinear el texto del acceso."""
    H = pagina.rect.height
    for b in pagina.get_text('dict')['blocks']:
        for ln in b.get('lines', []):
            for sp in ln['spans']:
                if sp['text'].startswith('Página ') and sp['origin'][1] > H - 20 * MM:
                    return sp['origin'][1]
    raise SystemExit('No se encontró el número de página en el pie')


def zona_acceso(pagina, portada):
    """Rectángulos (en puntos) del acceso: en la portada, QR con margen blanco y texto; en las demás, solo el texto
    en el pie, alineado a la derecha del área de contenido (qr y fondo = None)."""
    W, H = pagina.rect.width, pagina.rect.height
    ancho = fitz.Font(fontfile=FUENTE_PIE).text_length(TEXTO_PIE, fontsize=TEXTO_PT)
    if not portada:
        base, tx1 = base_pie(pagina), W - QR_DER_MM * MM
        return None, None, fitz.Rect(tx1 - ancho, base - TEXTO_PT * 1.0, tx1, base + TEXTO_PT * 0.3), base
    x1, y1 = W - QR_DER_MM * MM, H - QR_INF_MM * MM
    qr = fitz.Rect(x1 - QR_MM * MM, y1 - QR_MM * MM, x1, y1)
    fondo = fitz.Rect(qr.x0 - QR_MARGEN_MM * MM, qr.y0 - QR_MARGEN_MM * MM, qr.x1 + QR_MARGEN_MM * MM, qr.y1 + QR_MARGEN_MM * MM)
    tx1 = qr.x0 - TEXTO_SEP_MM * MM
    base = (qr.y0 + qr.y1) / 2 + TEXTO_PT * 0.36  # línea base: texto centrado en la altura del QR
    texto = fitz.Rect(tx1 - ancho, base - TEXTO_PT * 1.0, tx1, base + TEXTO_PT * 0.3)
    return qr, fondo, texto, base


def agregar_acceso(doc, url):
    """Portada: QR vectorial + «Manual completo en línea»; demás páginas: el texto en el pie. Todo enlaza a url."""
    mat = qr_matriz(url)
    n = len(mat)
    for i, pagina in enumerate(doc):
        qr, fondo, texto, base = zona_acceso(pagina, i == 0)
        # La zona debe estar libre: ningún texto ni imagen del contenido puede quedar debajo
        libre = fitz.Rect(texto.x0 - 1 * MM, (fondo or texto).y0 - 0.5 * MM, (fondo or texto).x1, (fondo or texto).y1)
        for b in pagina.get_text('dict')['blocks']:
            if fitz.Rect(b['bbox']).intersects(libre):
                raise SystemExit('Página %d: el contenido invade la zona del acceso al manual web (%r)' % (i + 1, b['bbox']))
        if i > 0:
            pagina.insert_text((texto.x0, base), TEXTO_PIE, fontname='SegoeSB', fontfile=FUENTE_PIE, fontsize=TEXTO_PT, color=(0xC0 / 255, 0, 0))
            pagina.insert_link({'kind': fitz.LINK_URI, 'from': texto, 'uri': url})
            continue
        sh = pagina.new_shape()
        sh.draw_rect(fondo, radius=0.12)
        sh.finish(fill=(1, 1, 1), color=None, width=0)
        lado = qr.width / n
        for r, fila in enumerate(mat):
            k = 0
            while k < n:
                if fila[k] == '1':
                    j = k
                    while j < n and fila[j] == '1':
                        j += 1
                    sh.draw_rect(fitz.Rect(qr.x0 + k * lado, qr.y0 + r * lado, qr.x0 + j * lado, qr.y0 + (r + 1) * lado))
                    k = j
                else:
                    k += 1
        sh.finish(fill=(0, 0, 0), color=None, width=0)
        sh.commit()
        pagina.insert_text((texto.x0, base), TEXTO_PIE, fontname='SegoeSB', fontfile=FUENTE_PIE, fontsize=TEXTO_PT, color=(1, 1, 1))
        for r in (fondo, texto):
            pagina.insert_link({'kind': fitz.LINK_URI, 'from': r, 'uri': url})
    return n


def qr_svg(url):
    """QR en SVG con la misma biblioteca del manual web (assets/js/vendor/qrcode.js), vía Node."""
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};c.window.window=c.window;vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';window.qrcode=qrcode;',c);"
          "const q=c.window.qrcode(0,'M');q.addData(process.argv[2]);q.make();"
          "process.stdout.write(q.createSvgTag({cellSize:4,margin:0,scalable:true}));")
    r = subprocess.run(['node', '-e', js, os.path.join(APP, 'assets', 'js', 'vendor', 'qrcode.js'), url],
                       capture_output=True, text=True, check=True)
    return r.stdout


def imprimir(html_path, pdf_path):
    nav = next(n for n in NAVEGADORES if os.path.exists(n))
    perfil = tempfile.mkdtemp(prefix='mdx_pdf_')
    cmd = [nav, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--generate-pdf-document-outline',
           '--user-data-dir=' + perfil, '--virtual-time-budget=15000', '--print-to-pdf=' + pdf_path,
           'file:///' + html_path.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True)
    if not os.path.exists(pdf_path):
        raise SystemExit('El navegador no generó el PDF')


def paginas_por_seccion(pdf_path):
    doc = fitz.open(pdf_path)
    res, titulos = {}, {}
    for nivel, titulo, pag in doc.get_toc():
        m = re.match(r'^\s*(\d+)\.\s*(.*)$', titulo)
        if m and nivel <= 2 and (m.group(1) + '.') not in res:
            res[m.group(1) + '.'] = pag
            titulos[m.group(1) + '.'] = m.group(2).strip()
    n = len(doc)
    doc.close()
    return res, titulos, n


def completar_indice(html, paginas):
    return re.sub(r'<span class="pg" data-sec="([\d.]+)">[^<]*</span>',
                  lambda m: '<span class="pg" data-sec="%s">%s</span>' % (m.group(1), paginas.get(m.group(1), '?')), html)


def main():
    url = (arg('--url') or URL_MANUAL_WEB).strip()
    salida = arg('--salida', SALIDA_DEF)
    base = preparar(open(HTML, encoding='utf-8').read(), url)
    tmp = tempfile.mkdtemp(prefix='mdx_guia_')
    html_tmp = os.path.join(AQUI, '_guia_preparada.html')  # misma carpeta: rutas relativas de imágenes
    try:
        pag, html_ok = {}, base
        for _ in range(4):
            open(html_tmp, 'w', encoding='utf-8').write(html_ok)
            pdf = os.path.join(tmp, 'guia.pdf')
            if os.path.exists(pdf):
                os.remove(pdf)
            imprimir(html_tmp, pdf)
            nuevo, titulos, n = paginas_por_seccion(pdf)
            if nuevo == pag:
                break
            pag = nuevo
            html_ok = completar_indice(base, pag)
        else:
            raise SystemExit('El índice no se estabilizó: %r' % pag)
    finally:
        if os.path.exists(html_tmp):
            os.remove(html_tmp)

    doc = fitz.open(pdf)
    modulos = agregar_acceso(doc, url) if url else 0
    orden = sorted(pag.items(), key=lambda kv: int(kv[0][:-1]))
    doc.set_toc([[1, 'Portada', 1], [1, 'Contenido', 2]] + [[1, '%s %s' % (k, titulos[k]), v] for k, v in orden])
    doc.set_metadata({
        'title': TITULO,
        'author': 'División de Ingeniería — Autoridad del Canal de Panamá',
        'subject': 'Guía resumida de consulta interna para la impresora 3D Modix BIG-Meter V4 (IDEX, Duet 2 WiFi). Versión 1.0. No aprobada oficialmente.',
        'keywords': 'Modix, BIG-Meter V4, IDEX, Duet 2 WiFi, RepRapFirmware, operación, mantenimiento, guía resumida',
        'creator': 'guia_resumida.html + generar_pdf.py',
        'producer': 'Chrome (impresión a PDF) + PyMuPDF',
    })
    # Comprobación: sin URL no puede quedar ningún rastro del manual web.
    texto = '\n'.join(p.get_text() for p in doc).lower()
    if url:
        for i, p in enumerate(doc):
            enl = [l for l in p.get_links() if l.get('kind') == fitz.LINK_URI and l.get('uri') == url]
            if len(enl) < (2 if i == 0 else 1) or p.get_text().count(TEXTO_PIE) != 1:
                raise SystemExit('Página %d sin el acceso completo al manual web' % (i + 1))
        visibles = [t for t in VISIBLE_PROHIBIDO if t in texto]
        if visibles:
            raise SystemExit('La dirección del manual web aparece escrita en el PDF: %r' % visibles)
    else:
        malos = [t for t in PROHIBIDO_SIN_URL if t in texto]
        enlaces = [l.get('uri', '') for p in doc for l in p.get_links() if l.get('kind') == fitz.LINK_URI]
        sosp = [u for u in enlaces if 'github' in u.lower()]
        if malos or sosp:
            raise SystemExit('El PDF contiene referencias al manual web: %r %r' % (malos, sosp))
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    doc.subset_fonts()
    doc.save(salida, garbage=3, deflate=True)
    carpeta = arg('--paginas')
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
        for f in os.listdir(carpeta):
            if f.endswith('.png'):
                os.remove(os.path.join(carpeta, f))
        for i, p in enumerate(doc):
            p.get_pixmap(dpi=int(arg('--dpi', '80'))).save(os.path.join(carpeta, 'p%02d.png' % (i + 1)))
    n_links = sum(len(p.get_links()) for p in doc)
    doc.close()
    print('PDF:', salida)
    print('Páginas:', n, '| enlaces:', n_links, '| acceso al manual web:',
          ('QR de %d módulos en la portada; texto enlazado en todas las páginas' % modulos) if url else '(ninguno: URL vacía)')
    print('Índice:', ', '.join('%s %s' % (k, v) for k, v in orden))


if __name__ == '__main__':
    main()
