# -*- coding: utf-8 -*-
"""Verifica el acceso al manual web en la guía resumida:
  - portada: el QR se decodifica (OpenCV) y es exactamente URL_MANUAL_WEB; QR y texto enlazan a esa URL;
  - demás páginas: sin QR; el texto «Manual completo en línea» del pie enlaza a la URL, en la misma posición;
  - la dirección no aparece escrita en el texto visible del PDF.
Uso:  py -I verificar_acceso_pdf.py [archivo.pdf]
"""
import os
import sys

import cv2
import fitz
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_pdf as g  # noqa: E402

pdf = sys.argv[1] if len(sys.argv) > 1 else g.SALIDA_DEF
url = g.URL_MANUAL_WEB
doc = fitz.open(pdf)
det = cv2.QRCodeDetector()
fallos, posiciones, qr_portada = [], set(), ''


def qr_en(p, zona):
    pix = p.get_pixmap(dpi=300, clip=zona)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
    return det.detectAndDecode(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY if pix.n == 3 else cv2.COLOR_RGBA2GRAY))[0]


for i, p in enumerate(doc):
    W, H = p.rect.width, p.rect.height
    qr, fondo, texto, base = g.zona_acceso(p, i == 0)
    esquina = fitz.Rect(W * 0.55, H - 45 * g.MM, W, H)
    valor = qr_en(p, esquina)
    if i == 0:
        qr_portada = valor
        if valor != url:
            fallos.append('portada: QR decodificado %r' % valor)
    else:
        posiciones.add(tuple(round(v, 1) for v in texto))
        if valor:
            fallos.append('p%d: tiene QR' % (i + 1))
    enl = [l for l in p.get_links() if l.get('kind') == fitz.LINK_URI]
    rt = p.search_for(g.TEXTO_PIE)
    en_txt = len(rt) == 1 and any(l['uri'] == url and fitz.Rect(l['from']).intersects(rt[0]) for l in enl)
    en_qr = i > 0 or any(l['uri'] == url and fitz.Rect(l['from']).contains(qr) for l in enl)
    otros = [l['uri'] for l in enl if 'github' in l['uri'].lower() and l['uri'] != url]
    if not (en_qr and en_txt) or otros:
        fallos.append('p%d: enlace QR=%s texto=%s otros=%r' % (i + 1, en_qr, en_txt, otros))
    malos = [t for t in g.VISIBLE_PROHIBIDO if t in p.get_text().lower()]
    if malos:
        fallos.append('p%d: dirección escrita %r' % (i + 1, malos))
print('PDF:', pdf)
print('Páginas: %d | QR de portada = URL: %s | páginas interiores sin QR y con el texto enlazado en la misma posición: %s'
      % (len(doc), qr_portada == url, len(posiciones) == 1 and not any('tiene QR' in f for f in fallos)))
print('URL esperada:', url)
if fallos:
    print('FALLOS:\n  ' + '\n  '.join(fallos))
    sys.exit(1)
print('Correcto: QR solo en la portada; «Manual completo en línea» enlaza a la URL en todas las páginas; la dirección no aparece escrita.')
