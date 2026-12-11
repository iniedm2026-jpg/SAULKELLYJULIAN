# -*- coding: utf-8 -*-
"""
part_functions.py - Funcion de cada pieza del pasamanos -> 03_metadata/functions.json

Cada entrada combina:
  - QUE ES / PARA QUE SIRVE: reglas sobre el numero de pieza, la descripcion del proyectista y el subensamblaje;
  - QUE HACE EN EL MOVIMIENTO: dato medido (cuerpo cinematico y limites de constraints.json / kinematics.json).
Es una INTERPRETACION tecnica a partir del modelo (no un documento oficial); se indica en cada entrada.
Para tornilleria de normas sin tipo explicito (BS 3692, CSN 02 1143, AS 1968) el tipo se decide por la geometria.
"""
import json
import os
import re
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
META = os.path.join(ROOT, '03_metadata')
EXPORT = os.path.join(ROOT, '02_cad_export')


def norm(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode('ascii').upper()


# (patron sobre NUMERO DE PIEZA normalizado, funcion). {ctx} = subensamblaje en palabras.
RULES = [
    # ---------------------------------------------------------------- cilindro hidraulico
    (r'HYDRAULIC CYLINDERS.*2HD', 'Vástago del cilindro hidráulico Parker Serie 2HD (Ø interior 2,50 in, carrera de catálogo 7,000 in). '
     'Al salir de la camisa empuja la manivela de la biela principal y hace girar el eje 1: es el actuador que eleva o baja el pasamanos.'),
    (r'^CILINDRO PASAMANOS', 'Camisa (cuerpo) del cilindro hidráulico, con tapas y tirantes. Contiene el pistón y el aceite a presión; '
     'pivota sobre su pasador de apoyo para seguir el giro de la biela.'),
    (r'^CUERPO DE CILINDRO', 'Subensamblaje del cuerpo del cilindro: camisa + rótula del extremo de la tapa. Es la parte que reacciona contra la base central.'),
    (r'^VASTAGO CILINDRO', 'Subensamblaje del vástago: vástago Parker + horquilla. Es la parte que sale del cilindro y empuja la biela principal.'),
    (r'SA BEARING 3-4', 'Rótula esférica (GEZ12ES) en la tapa del cilindro: permite el giro sobre el pasador de apoyo y absorbe pequeñas desalineaciones.'),
    (r'SA BEARING 2 X 3', 'Rótula esférica (GEZ200ES) del apoyo de un eje en el marco: permite el giro del eje y absorbe desalineaciones del montaje.'),
    (r'CLEVIS BP', 'Horquilla del extremo del vástago: une el vástago con la manivela de la biela principal a través del pasador de 1 in.'),
    (r'FEMALE ROD CLEVIS', 'Horquilla hembra del vástago (catálogo Parker).'),
    (r'EJE DE APOPYO DE CILINDRO|EJE DE APOYO DE CILINDRO', 'Pasador fijo de apoyo del cilindro en la base central: es el punto de giro de la camisa.'),
    (r'^17750 PASADOR 1 IN', 'Pasador de la articulación vástago–biela principal: transmite el empuje del cilindro a la manivela.'),
    (r'^17750 PASADOR Y PIN$', 'Conjunto pasador + chaveta de la articulación entre la horquilla del vástago y la biela principal.'),
    (r'92375A550', 'Chaveta tipo horquilla (R) que impide que el pasador del vástago se salga de la biela.'),
    (r'SOPORTE DE CILINDRO|SPORTE DE CILINDRO|BASE DE SOPORTE DE CILINDRO|PLANCHA SOPORTE DE CILINDRO', 'Soporte de la base del cilindro: ancla el pasador de apoyo del cilindro a la estructura y recibe su reacción.'),
    (r'TEST RING SOPORTE CILINDRO', 'Anillo del soporte del cilindro (separa y centra el apoyo del pasador).'),
    # ---------------------------------------------------------------- bielas y eslabon
    (r'BIELA  BP MOD 2|BIELA BP MOD', 'Juego de biela principal: manivela doble abrazada al eje cuadrado 1. Recibe el empuje del cilindro (brazo de 15,2 cm) '
     'y mueve el eslabón central (brazo de 16,1 cm).'),
    (r'BIELA V2', 'Juego de biela secundaria abrazado al eje cuadrado 2: el eslabón central la hace girar en sentido contrario al eje 1 (brazo de 19,1 cm).'),
    (r'BRAZO PRINCIPAL CENTRAL BP TEST1', 'Placa de manivela de la biela secundaria: lleva el pasador del eslabón central a 19,1 cm del eje 2.'),
    (r'BRAZO PRINCIPAL CENTRAL', 'Placa de manivela de la biela principal (sujeta al eje 1): junto con la otra placa aloja los pasadores del vástago y del eslabón.'),
    (r'^17750 CHUMACERA 3', 'Media abrazadera partida (llamada "chumacera" en el modelo): con su pareja y los tornillos aprieta la biela contra el eje cuadrado '
     'para que giren como una sola pieza.'),
    (r'ASSEM ESLABON TUBULAR', 'Mitad del eslabón central modular (≈3,21 m entre pasadores en total): transmite el giro de la biela principal a la secundaria.'),
    (r'^17750 ESLABON TUBULAR', 'Tubo del eslabón central: trabaja a tracción/compresión entre las dos bielas.'),
    (r'HORQUILLA DE ESLABON', 'Horquilla del extremo del eslabón: abraza la manivela y aloja el pasador de 3 in.'),
    (r'CAMISA TUBO CENTRAL ROSCA', 'Manguito/tuerca de ajuste con rosca derecha del eslabón: con el tornillo doble fija la longitud del eslabón.'),
    (r'TORNILLO DOBLE', 'Tornillo de doble rosca (tensor) que une las dos mitades del eslabón central y permite ajustar su longitud.'),
    (r'^17750 PASADOR 3 IN', 'Pasador de articulación entre el eslabón central y una manivela.'),
    (r'^17750 PASADOR Y PIN 2', 'Conjunto pasador de 3 in + chaveta de un extremo del eslabón central.'),
    # ---------------------------------------------------------------- ejes
    (r'EJE PRINCIPAL CENTRAL', 'Eje cuadrado de 4 in que cruza la pasarela: une el brazo principal izquierdo, el derecho y la biela para que giren juntos.'),
    (r'EJE PRINC CHAV', 'Conjunto eje de brazo auxiliar con chavetas: une los postes izquierdo y derecho de ese punto.'),
    (r'^17750 EJE PRINCIPAL$', 'Eje redondo con chaveteros del brazo auxiliar: gira en los cojinetes del marco y arrastra los dos postes.'),
    (r'CHAVETA BP', 'Chaveta que transmite el par entre el eje y el cubo del poste (impide el giro relativo).'),
    # ---------------------------------------------------------------- brazos principales
    (r'^17750 BRAZO PRINCIPAL 1(_MIR1)?$', 'Brazo principal del pasamanos, montado en el eje cuadrado. Al girar eleva o baja el tramo de barandal; '
     'su cabeza se articula con el acople mediante un pin de liberación rápida.'),
    (r'^17750 BRAZO PRINCIPAL1', 'Cuerpo del brazo principal (placa perfilada, ≈1,32 m entre el eje y el pin de cabeza).'),
    (r'^17750 BASE CHUMACERA 2', 'Base de chumacera superior del brazo: parte del cubo que abraza el eje cuadrado.'),
    (r'^17750 BASE CHUMACERA 3', 'Base de chumacera del brazo: parte del cubo que abraza el eje cuadrado.'),
    (r'^17750 BASE CHUMACERA', 'Base del brazo: cubo que recibe el eje cuadrado y une el cuerpo del brazo al eje.'),
    (r'^17750 REFUERZO 1', 'Cartela de refuerzo del brazo principal: rigidiza la unión entre el cuerpo y la base.'),
    (r'ANILLO ESPACIADOR', 'Anillo separador: centra el brazo en su alojamiento y evita el roce lateral con las piezas vecinas.'),
    (r'SOPORTE PADEYE', 'Orejeta (padeye) con agujero: punto de enganche/izaje del brazo.'),
    # ---------------------------------------------------------------- brazos auxiliares (postes)
    (r'^POSTE$|POSTE SIN REFUERZO', 'Brazo auxiliar (poste) del paralelogramo: sostiene el tramo de barandal junto al brazo principal y gira sobre su eje sin fuerza '
     'motriz propia; en el lado izquierdo lleva contrapeso.'),
    (r'ASSEMB POSTE 8A|POSTE 8A|POSTE REFUERZO 8A', 'Bloque cuñero del poste: cubo con chavetero que acopla el poste a su eje.'),
    (r'POSTE 8B', 'Tubo del brazo auxiliar (poste).'),
    (r'POSTE 8C', 'Rigidizador del poste.'),
    (r'POSTE 8D', 'Platina del poste (placa de unión).'),
    (r'POSTE 8E', 'Bloque del poste (pieza de unión atornillada).'),
    (r'BUJE BRAZO AUXILIAR', 'Buje del cubo del brazo auxiliar (superficie de apoyo/giro).'),
    # ---------------------------------------------------------------- contrapesos
    (r'MODULO DE CONTRAPESO', 'Contrapeso modular colgante: equilibra el peso del barandal para reducir la fuerza del cilindro; cuelga del pasador de 4 in.'),
    (r'HORQUILLA DE CONTRAPESO', 'Horquilla que cuelga del pasador de 4 in y sostiene las placas de contrapeso.'),
    (r'^CONTRAPESO$', 'Placa de contrapeso apilable del módulo colgante.'),
    (r'PASADOR 4 IN', 'Pasador de 4 in del que cuelga el módulo de contrapeso (articulación pendular).'),
    (r'90146A246|BENT-PULL CLEVIS', 'Pasador de horquilla curvado (tipo grillete) que retiene las placas de contrapeso en la horquilla.'),
    (r'SOPORTE DE CONTRAPESO|SOPORTE CONTRAPESO', 'Soporte en la palanca del poste del que cuelga el módulo de contrapeso.'),
    (r'CONTRAPESO REDONDO', 'Contrapeso cilíndrico atornillado a la palanca del brazo principal: equilibra el peso del barandal.'),
    (r'CONTRAPESO PEQUE', 'Disco de contrapeso cilíndrico.'),
    (r'PASADOR 6 IN CON ROSCA', 'Pasador roscado de 6 in que sujeta los discos del contrapeso cilíndrico a la palanca.'),
    # ---------------------------------------------------------------- barandal
    (r'TUBO INOX 4X2X20', 'Barandal largo (tubo rectangular de acero inoxidable 4×2 in) del tramo A: es el pasamanos donde se apoya la mano; sube y baja sin inclinarse.'),
    (r'TUBO INOX  MITER UP 4X2 BP TEST', 'Barandal corto del extremo del tramo A, unido al barandal largo por su acople.'),
    (r'TUBO INOX  MITER UP 4X2 BP 2', 'Barandal corto con doble acople del tramo B.'),
    (r'^17750 ACOPLE', 'Acople del barandal: une el tubo del barandal con la cabeza del brazo; el pin de liberación rápida hace de eje de giro brazo–barandal.'),
    (r'TELESCOPIO', 'Barra telescópica de UHMW-PE que une los tramos A y B: va fija al tramo B (dos pines) y desliza por su ranura de 7/8 in en el tramo A '
     'para absorber el cambio de distancia (y de altura) entre tramos.'),
    (r'ASSEMB_ QUICK RELEASE|QUICK RELEASE BP', 'Juego de pines de bloqueo de liberación rápida del acople: fija el tubo del barandal a su acople (y el telescopio al tramo B).'),
    (r'92384A138', 'Pin de bloqueo de liberación rápida (acero inoxidable): sujeta el tubo del barandal en su acople; se retira sin herramientas.'),
    (r'94748A917', 'Pin de liberación rápida con pulsador: articula el acople del barandal con la cabeza del brazo (eje de giro brazo–barandal).'),
    # ---------------------------------------------------------------- estructura del pasamanos
    (r'FRAME TUBO 6 X 4 BP7', 'Marco de soporte corto (tubos 6×4 in): estructura fija que soporta la pasarela y aloja los apoyos de los ejes.'),
    (r'FRAME TUBO 6 X 4 BP8', 'Marco de soporte largo (tubos 6×4 in): estructura fija que soporta la pasarela, los ejes y la base del cilindro.'),
    (r'UNION INTERMEDIA', 'Marco de soporte central: une los marcos de la pasarela en la zona del mecanismo.'),
    (r'^17750 MITER FRAME', 'Marco de soporte externo (lado del extremo Miter de la compuerta).'),
    (r'TUBO CONECTOR', 'Tubo conector transversal del marco: une y arriostra ambos lados de la estructura.'),
    (r'TUBO MITER|TUBO 6X2X20|TUBO 6X4X', 'Tubo estructural del marco de soporte.'),
    (r'TUBO CONECTAR PLACA', 'Tubo que conecta la placa de la pasarela con el marco.'),
    (r'TUBO ANTICORRSION|TUBO ANTICORROSION', 'Tubo de protección anticorrosión del marco (según su nombre en el modelo).'),
    (r'^17750 UHMW', 'Placa de UHMW-PE (polietileno de alta densidad) del marco: superficie de apoyo/deslizamiento y protección entre piezas.'),
    (r'BALINERA', 'Conjunto de rodamiento (balinera) del marco: aloja y soporta un eje de brazo para que gire.'),
    (r'COJINETE AUTOLUBRICADO', 'Cojinete autolubricado de 1¾ in: buje donde gira el eje sin necesidad de engrase frecuente.'),
    (r'RETENEDORA', 'Retenedora del cojinete: lo sujeta axialmente dentro de su alojamiento.'),
    (r'SOPORTE CUADRADO', 'Soporte cuadrado que fija la balinera al marco.'),
    (r'BASE DE PASAMANOS CENTRAL', 'Base central del pasamanos: estructura fija que recibe el soporte del cilindro y los apoyos centrales.'),
    (r'^BASE DE PASAMANOS BP$|BASE DE PASAMANOS LATERAL', 'Base lateral del pasamanos: soporte fijo anclado a la compuerta.'),
    (r'BASE DE PASAMANOS BP1', 'Soporte de pasamanos: pieza fija de apoyo del mecanismo sobre la compuerta.'),
    (r'^17750 BASE CENTRAL', 'Base central inferior del pasamanos.'),
    (r'PLANCHA', 'Plancha (placa) de la base de soporte: reparte la carga sobre la compuerta.'),
    (r'SOPORTE DE PASAMANOS', 'Soporte del pasamanos (pieza de la base fija).'),
    (r'RIGIDIZADOR DE BASE', 'Rigidizador de la base central.'),
    (r'GRID ESQUINA', 'Rejilla (grating) de la pasarela externa, en la esquina.'),
    (r'GRID CENTRO', 'Rejilla (grating) de la pasarela central: superficie por donde camina el operador sobre el mecanismo.'),
    (r'GRID', 'Rejilla (grating) de la pasarela: superficie por donde camina el operador.'),
    (r'PASARELA REMOVIBLE', 'Tramo de pasarela removible (placa de acero de 1/4 in plegada con refuerzos).'),
    (r'PL 1-4', 'Placa de 1/4 in de la pasarela removible (cuerpo o refuerzo).'),
    (r'PASADOR 22 IN|PASADOR 24 IN|ASSEMB_PASADOR|PASADOR DE SOPORTE|LOCK PASADOR', 'Pasador estructural desmontable que fija el marco o la base a la compuerta.'),
    (r'AISC L 2 X 2', 'Ángulo estructural L 2×2×3/8 in del marco de soporte.'),
    (r'ESCALERA', 'Escalera modular de acceso a la pasarela (incluida en el modelo como referencia).'),
    # ---------------------------------------------------------------- compuerta Miter
    (r'MITER ENSAMBLE', 'Compuerta de esclusa tipo Miter (una hoja): estructura sobre la que se monta la pasarela y el pasamanos.'),
    (r'^MITER GATE', 'Cuerpo estructural de la hoja de la compuerta Miter.'),
    (r'SKIN PLATE|EXTRA SKIN', 'Plancha de revestimiento de la compuerta: la cara que retiene el agua.'),
    (r'Z SECTION', 'Perfil Z de la estructura de la compuerta.'),
    (r'QUOIN END', 'Pieza del extremo de giro (quoin) de la hoja, que apoya contra el muro de la esclusa.'),
    (r'MITER END|MITER REACTION', 'Pieza del extremo de encuentro (miter): donde se apoyan las dos hojas al cerrar la esclusa.'),
    (r'UPPER JAW', 'Mordaza superior de la compuerta (zona del pivote superior).'),
    (r'UPPER PINTLE', 'Pieza del pivote superior de la hoja.'),
    (r'WOODEN FENDER CLAMP', 'Pletina de sujeción de la defensa de madera.'),
    (r'WOODEN FENDER', 'Defensa de madera: protege la compuerta de golpes de las embarcaciones.'),
    (r'TAPA MANHOLE|TAPA 18X18', 'Tapa del registro de acceso de la compuerta.'),
    (r'MANHOLE', 'Registro de acceso (18×18 in) al interior de la compuerta.'),
    (r'MANSHAFT', 'Pozo de acceso extendido al interior de la compuerta.'),
    (r'SOUNDING PIPE', 'Extensión del tubo de sondeo (medición de nivel en compartimientos de la compuerta).'),
    (r'OMEGA RUBBER|RUBBER SEAL', 'Sello de caucho de la compuerta.'),
    (r'^ROD EYE', 'Ojo de conexión (rod eye) de la compuerta: herraje de unión con su mecanismo de operación.'),
    (r'^OCURRENCIA 25:223', 'Pieza del herraje "Rod Eye" de la compuerta (su nombre original no se recuperó: archivo en formato antiguo).'),
    (r'^P[1-7]$|BEND PL|L RELLENO|PL RELLENO|REFUERZO 4|PICK UP PLATE|L 6X6', 'Placa o refuerzo estructural de la compuerta Miter.'),
    (r'SELLO ENSAMBLE', 'Conjunto de sello.'),
]

FASTENER_RULES = [
    (r'HEX BOLT|HEX CAP', 'tornillo'),
    (r'COUNTERSUNK|CAP SCREW|SOCKET', 'tornillo_avellanado'),
    (r'JAM NUT', 'contratuerca'),
    (r'NUT|AS 2465', 'tuerca'),
    (r'WASHER|F436', 'arandela'),
    (r'COTTER|HAIRPIN|90492A210', 'chaveta'),
]
FASTENER_TXT = {
    'tornillo': 'Tornillo hexagonal ({std}): une con apriete las piezas de {ctx}.',
    'tornillo_avellanado': 'Tornillo de cabeza avellanada con hexágono interior ({std}): fija placas de {ctx} quedando al ras.',
    'tuerca': 'Tuerca ({std}): asegura el tornillo o pasador roscado en {ctx}.',
    'contratuerca': 'Contratuerca ({std}): bloquea la tuerca para que no se afloje por vibración en {ctx}.',
    'arandela': 'Arandela ({std}): reparte la carga del apriete y protege la superficie en {ctx}.',
    'chaveta': 'Chaveta tipo horquilla (R): impide que el pasador se salga en {ctx}.',
}


def ctx_label(top):
    t = norm(top)
    table = [('BRAZO PRINCIPAL', 'el brazo principal'), ('POSTE', 'el brazo auxiliar (poste)'), ('BIELA', 'la biela'),
             ('ESLABON', 'el eslabón central'), ('CONTRAPESO', 'el contrapeso'), ('FRAME TUBO', 'el marco de soporte'),
             ('MITER FRAME', 'el marco de soporte externo'), ('UNION INTERMEDIA', 'el marco central'),
             ('BASE DE PASAMANOS', 'la base del pasamanos'), ('PASADOR', 'el pasador'), ('MITER ENSAMBLE', 'la compuerta Miter'),
             ('CILINDRO', 'el cilindro'), ('QUICK RELEASE', 'el acople del barandal')]
    for k, v in table:
        if k in t:
            return v
    return 'su subensamblaje'


def geom_kind(mesh_ids, meshes):
    """Tipo de tornilleria por geometria (extensiones locales)."""
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for mid in mesh_ids:
        m = meshes.get(mid)
        if not m:
            continue
        for i in range(3):
            lo[i] = min(lo[i], m['bboxMin'][i])
            hi[i] = max(hi[i], m['bboxMax'][i])
    e = sorted(hi[i] - lo[i] for i in range(3))
    if e[2] <= 0:
        return 'pieza'
    if e[2] / max(e[1], 1e-6) > 1.6:
        return 'tornillo'
    if e[0] / max(e[1], 1e-6) < 0.3:
        return 'arandela'
    return 'tuerca'


def main():
    comps = json.load(open(os.path.join(META, 'components.json'), encoding='utf-8'))['components']
    cons = json.load(open(os.path.join(META, 'constraints.json'), encoding='utf-8'))
    tree = json.load(open(os.path.join(META, 'assembly_tree.json'), encoding='utf-8'))
    meshes = {m['id']: m for m in json.load(open(os.path.join(EXPORT, 'meshes.json')))}
    draws = {}

    def walk(ns):
        for n in ns:
            if n.get('draws'):
                draws[n['key']] = [d['mesh'] for d in n['draws']]
            walk(n['children'])
    walk(tree['components'])
    lim = {j['id']: j for j in cons['derived_joints']}
    rod = lim.get('J_ROD', {}).get('limits_pin_to_pin_cm', [0, 0])

    def rng(j):
        v = lim.get(j, {}).get('limits_deg')
        return ('entre %+.1f° y %+.1f° respecto a la posición del modelo' % (v[0], v[1])) if v else ''
    side = {'L': 'lado izquierdo (visto desde la plataforma de acceso)', 'R': 'lado derecho (visto desde la plataforma de acceso)'}
    motion = {
        'FIXED': 'Fija: forma parte de la estructura y no se mueve.',
        'SHAFT1': 'Gira con el eje principal 1 (lado del cilindro) %s.' % rng('J1'),
        'SHAFT2': 'Gira con el eje principal 2, en sentido contrario al eje 1, %s.' % rng('J2'),
        'OA1': 'Gira con su eje de brazo auxiliar (paralelogramo) siguiendo al barandal, %s.' % rng('J_OA1'),
        'OA2': 'Gira con su eje de brazo auxiliar (paralelogramo) siguiendo al barandal, %s.' % rng('J_OA2'),
        'OA3': 'Gira con su eje de brazo auxiliar (paralelogramo) siguiendo al barandal, %s.' % rng('J_OA3'),
        'LINK': 'Se mueve en el plano: sus extremos siguen a las manivelas de los ejes 1 y 2 (transmite el giro invirtiendo el sentido).',
        'CYL_BODY': 'Pivota sobre el pasador de apoyo %s.' % rng('J_A'),
        'CYL_ROD': 'Sale y entra de la camisa (%.1f–%.1f cm pasador a pasador) y gira con ella.' % (rod[0], rod[1]),
    }
    kin = json.load(open(os.path.join(META, 'kinematics.json'), encoding='utf-8'))
    contact_note = {}
    for which, txt in (('lower', 'En la posición RETRAÍDA el barandal apoya sobre esta pieza: es el tope inferior (contacto detectado con la geometría).'),
                       ('upper', 'En la posición EXTENDIDA el contrapeso/palanca del brazo llega a esta pieza: es el tope superior (contacto detectado con la geometría).')):
        lim_ = (kin.get('limits_bvh') or {}).get(which) or {}
        for pr in lim_.get('pairs', []):
            nm = (pr.get('b') or {}).get('object')
            if nm:
                contact_note[nm] = txt
    out = {}
    stats = {'rule': 0, 'fastener': 0, 'geometry': 0, 'generic': 0}
    for c in comps:
        pn = c.get('partNumber') or re.sub(r':\d+$', '', c.get('inventorName') or '')
        n = norm(pn)
        top = c.get('topAssembly') or ''
        ctx = ctx_label(top if norm(top) != n else (c.get('parent') or ''))
        func = None
        basis = 'regla por número de pieza y descripción'
        for pat, txt in RULES:
            if re.search(pat, n):
                func = txt.replace('{ctx}', ctx)
                stats['rule'] += 1
                break
        if func is None:
            kind = None
            for pat, k in FASTENER_RULES:
                if re.search(pat, n):
                    kind = k
                    break
            std = pn.replace('_', '/').strip()
            if kind is None and re.search(r'AS 1968|BS 3692|CSN 02 1143|ISO \d|DIN \d', n):
                kind = geom_kind(draws.get(c['inventorKey'], []), meshes)
                basis = 'norma de tornillería + tipo deducido por la geometría'
                stats['geometry'] += 1
            if kind in FASTENER_TXT:
                func = FASTENER_TXT[kind].format(std=std, ctx=ctx)
                stats['fastener'] += 1
            elif c.get('description') and norm(c['description']) != n:
                func = '%s (descripción del proyectista).' % c['description'].strip().capitalize()
                stats['generic'] += 1
            else:
                func = 'Pieza de %s.' % ctx
                stats['generic'] += 1
        if c.get('object') in contact_note:
            func += ' ' + contact_note[c['object']]
        func = re.sub(r'\bde el\b', 'del', func)
        func = re.sub(r'\ba el\b', 'al', func)
        body = c.get('kinematicBody') or 'FIXED'
        if body.startswith('SEG_'):
            seg, sd = body.split('_')[1], body.split('_')[2]
            mv = 'Se traslada con el tramo %s del barandal, %s: sube o baja sin inclinarse.' % (seg, side[sd])
        elif body.startswith('CW_'):
            mv = 'Cuelga de su pasador y se mantiene vertical mientras la palanca del brazo gira (péndulo).'
        else:
            mv = motion.get(body, '')
        out[c['inventorKey']] = {'function': func, 'motion': mv, 'basis': basis,
                                 'note': 'Interpretación técnica a partir del modelo de Inventor; validar con el responsable del diseño.'}
    with open(os.path.join(META, 'functions.json'), 'w', encoding='utf-8') as fh:
        json.dump({'count': len(out), 'stats': stats, 'functions': out}, fh, indent=1, ensure_ascii=False)
    print('functions.json: %d piezas %s' % (len(out), stats))


if __name__ == '__main__':
    main()
