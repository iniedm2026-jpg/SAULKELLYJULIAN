# -*- coding: utf-8 -*-
"""classify.py - Clasificacion de ocurrencias en colecciones y tipos de pieza.

Se basa en los datos del proyecto (numero de pieza, archivo y la DESCRIPCION que el
proyectista asigno en Inventor, p.ej. 'CILINDRO HIDRAULICO', 'HORQUILLA', 'BRAZO PRINCIPAL').
El rol cinematico (fijo/movil) NO se decide aqui: lo determina kinematics_analysis a partir
de la geometria y la jerarquia.
"""
import re
import unicodedata


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode('ascii')
    return s.upper()


FASTENER_PAT = [
    # normas sin tipo explicito: tipo verificado por la geometria (tools/part_functions.py)
    (r'AS 1968', 'arandela'),
    (r'BS 3692', 'tuerca'),
    (r'CSN 02 1143', 'tornillo'),
    (r'JAM NUT|HEXNUT|HEX NUT', 'tuerca'),
    (r'HEX BOLT|HEX CAP|B18\.2\.1|BOLT|PERNO|TORNILLO(?! DOBLE)|SCREW|COUNTERSUNK|ISO 4014|ISO 4017', 'tornillo'),
    (r'WASHER|ARANDELA|F436|LOCK WASHER', 'arandela'),
    (r'\bNUT\b|TUERCA|AS 2465|ISO 4032', 'tuerca'),
    (r'COTTER|HAIRPIN|CHAVETA|90492A210', 'pasador_seguridad'),
    (r'QUICK-RELEASE|QUICK RELEASE|94748A917', 'pin_liberacion_rapida'),
    (r'STUD|ESPARRAGO', 'esparrago'),
    (r'RETAINING RING|ANILLO DE RETENCION|SNAP RING', 'anillo_retencion'),
    (r'SET SCREW|PRISIONERO', 'prisionero'),
    (r'RIVET|REMACHE', 'remache'),
]

# (patron sobre nombre/archivo/descripcion del ancestro de primer nivel, coleccion, tipo)
TOP_PAT = [
    (r'CUERPO DE CILINDRO|CILINDRO HIDR', 'CYLINDER', 'cuerpo_cilindro'),
    (r'VASTAGO|HORQUILLA', 'CYLINDER', 'vastago'),
    (r'EJE DE APOPYO DE CILINDRO|EJE DE APOYO DE CILINDRO|PASADOR DEL CILINDRO', 'CYLINDER', 'pasador_cilindro'),
    (r'BIELA  BP MOD 2|BIELA BP MOD|BIELA PRINCIPAL', 'LINKAGES', 'biela_principal'),
    (r'BIELA V2|BIELA SECUNDARI', 'LINKAGES', 'biela_secundaria'),
    (r'ESLABON', 'LINKAGES', 'eslabon'),
    (r'PASADOR Y PIN|PASADOR DE LA BIELA|PASADOR DEL ESLABON', 'LINKAGES', 'pasador_articulacion'),
    (r'EJE PRINCIPAL CENTRAL|EJE DEL BRAZO PRINCIPAL', 'ARMS', 'eje_brazo_principal'),
    (r'EJE PRINC CHAV|EJE DEL BRAZO AUXILIAR', 'ARMS', 'eje_brazo_auxiliar'),
    (r'BRAZO PRINCIPAL', 'ARMS', 'brazo_principal'),
    (r'POSTE|BRAZO AUXILIAR', 'ARMS', 'brazo_auxiliar'),
    (r'CONTRAPESO', 'ARMS', 'contrapeso'),
    (r'TUBO INOX|BARANDAL', 'HANDRAIL', 'barandal'),
    (r'ACOPLE', 'HANDRAIL', 'acople_barandal'),
    (r'TELESCOPIO', 'HANDRAIL', 'telescopio_barandal'),
    (r'ASSEMB_ QUICK RELEASE|PIN QUICK-RELEASE PARA BARANDAL', 'HANDRAIL', 'pin_barandal'),
    (r'94748A917', 'HANDRAIL', 'pin_brazo'),
    (r'TORNILLO DOBLE', 'LINKAGES', 'tornillo_doble'),
    (r'ESCALERA', 'OTHER', 'escalera_referencia'),
    (r'MITER ENSAMBLE|MITER GATE', 'FRAME', 'compuerta_miter'),
    (r'FRAME|MARCO|MITER FRAME|UNION INTERMEDIA', 'FRAME', 'marco_soporte'),
    (r'BASE DE PASAMANOS', 'FRAME', 'base_pasamanos'),
    (r'GRID|PASARELA', 'FRAME', 'pasarela'),
    (r'AISC L|ANGULO', 'FRAME', 'angulo'),
    (r'PASADOR 22|PASADOR 24|ASSEMB_PASADOR|PASADOR DE BASE|PASADOR DEL SOPORTE|PASADOR DE MARCO', 'FRAME', 'pasador_estructura'),
]

TYPE_LABEL = {
    'cuerpo_cilindro': 'Cuerpo del cilindro hidraulico', 'vastago': 'Vastago / horquilla del cilindro',
    'pasador_cilindro': 'Pasador de apoyo del cilindro', 'biela_principal': 'Biela principal',
    'biela_secundaria': 'Biela secundaria', 'eslabon': 'Eslabon central', 'pasador_articulacion': 'Pasador de articulacion',
    'eje_brazo_principal': 'Eje del brazo principal', 'eje_brazo_auxiliar': 'Eje del brazo auxiliar',
    'brazo_principal': 'Brazo principal', 'brazo_auxiliar': 'Brazo auxiliar (poste)', 'contrapeso': 'Contrapeso',
    'barandal': 'Barandal (pasamanos)', 'acople_barandal': 'Acople de barandal', 'telescopio_barandal': 'Telescopio UHMW',
    'pin_barandal': 'Pin de liberacion rapida (barandal)', 'pin_brazo': 'Pin de liberacion rapida (brazo)',
    'tornillo_doble': 'Tornillo doble', 'escalera_referencia': 'Escalera (referencia)', 'compuerta_miter': 'Compuerta Miter (estructura)',
    'marco_soporte': 'Marco de soporte', 'base_pasamanos': 'Base de pasamanos', 'pasarela': 'Pasarela (rejilla)',
    'angulo': 'Angulo estructural', 'pasador_estructura': 'Pasador estructural', 'tornillo': 'Tornillo', 'arandela': 'Arandela',
    'tuerca': 'Tuerca', 'pasador_seguridad': 'Pasador de seguridad', 'pin_liberacion_rapida': 'Pin de liberacion rapida',
    'esparrago': 'Esparrago', 'anillo_retencion': 'Anillo de retencion', 'prisionero': 'Prisionero', 'remache': 'Remache',
    'pieza': 'Pieza', 'subensamblaje': 'Subensamblaje',
}


def fastener_type(node):
    txt = norm(' '.join([node.get('partNumber') or '', node.get('file') or '', node.get('description') or '']))
    for pat, t in FASTENER_PAT:
        if re.search(pat, txt):
            return t
    return None


def classify(node, top):
    """Devuelve (coleccion, tipo) para un nodo, dado su ancestro de primer nivel."""
    ft = fastener_type(node)
    ttxt = norm(' '.join([top.get('partNumber') or '', top.get('file') or '', top.get('description') or '']))
    coll, typ = 'OTHER', 'pieza'
    for pat, c, t in TOP_PAT:
        if re.search(pat, ttxt):
            coll, typ = c, t
            break
    if ft and node is not top:
        return 'FASTENERS', ft
    if ft and coll in ('OTHER', 'FRAME'):
        return 'FASTENERS', ft
    if node is not top and node.get('type') == 'part':
        # pieza interna: tipo propio si su nombre lo indica
        ntxt = norm(' '.join([node.get('partNumber') or '', node.get('description') or '']))
        for pat, c, t in TOP_PAT:
            if re.search(pat, ntxt) and c == coll:
                return coll, t
    return coll, typ
