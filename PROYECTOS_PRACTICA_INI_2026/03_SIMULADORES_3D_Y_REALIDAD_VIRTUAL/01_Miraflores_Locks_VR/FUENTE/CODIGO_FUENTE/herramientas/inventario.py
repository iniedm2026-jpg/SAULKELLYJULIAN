# V4.2 · Inventario de estructuras exteriores (fuente única → Documentacion/inventario_v4_2.json y INVENTARIO_V4_2.md).
# Estados: VERIFICADO · PARCIALMENTE VERIFICADO · PENDIENTE DE VERIFICAR · CORREGIDO · SIN CAMBIOS (ver el encargo V4.2 §15).
# Posiciones en el marco del juego (m): x hacia el este del eje de Miraflores, z hacia el Pacífico (rumbo 135,9°).
# Uso: python herramientas/inventario.py
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = {  # referencias (con fecha de captura o de publicación)
 'SAT25': 'Esri World Imagery, WorldView-2, captura 2025-06-30 (z18/z19; Cocolí y Corozal: mosaico vigente, capturas 2025-05-09/06-30)',
 'OSM': 'OpenStreetMap, extractos API 0.6 del 2026-11-20 (Miraflores) y 2026-11-23 (Corozal Oeste), ODbL',
 'ACPDIS': 'ACP, "Diseño de las esclusas" https://pancanal.com/en/design-of-the-locks/ (sin fecha)',
 'USACE65': 'USACE/WES TR 2-667 (1965), Spillway Modifications, Miraflores Dam',
 'PDCH': 'Foto de dominio público (Flickr mustadmarine 55091587152), 16-01-2026: caseta y compuertas',
 'PDMULA': 'Foto de dominio público (Flickr secdef 54439205462), 08-04-2025: mula 119 en Miraflores',
 'ACPLOCO': 'ACP, reemplazo de locomotoras (Mitsubishi, 1999-2004) https://pancanal.com/reemplazo-de-locomotoras/',
 'ACPCVM': 'ACP 31-12-2025 (modernización del CVM hasta fines de 2026) y hub.com.pa 09-10-2026 (6 miradores proyectados)',
 'ACPCOC': 'ACP: cámaras 427×55×18,3 m (descubre-el-canal-ampliado); compuertas rodantes 57,6 m, nichos 1 (22,28 m) / 3 (31,9 m) / 4 (33,04 m), 2015',
 'ACPTUG': 'ACP: "las nuevas esclusas funcionarán sin locomotoras" (remolcadores)',
 'WAZE721': 'Waze: "ACP | Edificio 721, 721 Calle Veranera, Corozal Oeste, Ancón" (8.981600, −79.575997), consulta 2026-11-23',
 'ACP2018': 'ACP 26-11-2018: desmantelamiento del puente giratorio de Miraflores (1942)',
}
I = [
 # id, zona, nombre, posición, dimensiones, estado actual, referencias, confianza, correcciones / pendiente, validación
 ('MF-01', 'Miraflores', 'Cámaras (vías Este y Oeste)', 'x ±25,9; z −321,5…335,5', '33,5 × 304,8 m útiles (110 × 1000 pies)', 'Modelado (V3)', ['ACPDIS', 'SAT25'], 'alta', 'Ninguna', 'VERIFICADO'),
 ('MF-02', 'Miraflores', 'Compuertas a inglete (7 pares por vía)', 'z −350,5 / −321,5 / −197 / −12,5 / 12,5 / 335,5 / 361', 'hoja 64 × 7 pies; altura 47–82 pies', 'Modelado con pasarela y barandas amarillas de riostras inclinadas', ['ACPDIS', 'PDCH', 'SAT25'], 'media', 'Estructura de las caras (vigas/nervios) no verificada: no se agregó', 'PARCIALMENTE VERIFICADO'),
 ('MF-03', 'Miraflores', 'Cadenas de defensa', '—', '—', 'No modeladas', ['ACPDIS'], 'alta', 'Retiradas entre 1976 y 1980: correcto que no existan', 'VERIFICADO'),
 ('MF-04', 'Miraflores', 'Muros laterales, central y guía', 'x ±58,7; muro guía z −880…830', 'corona lateral ~16 m [EST]', 'Modelado (V3)', ['SAT25', 'OSM'], 'media', 'Alturas estimadas', 'SIN CAMBIOS'),
 ('MF-05', 'Miraflores', 'Caseta de control (1913)', 'x 0; z 0…34', '11 × 34 m; 2 plantas [EST]', 'Techo a cuatro aguas con linternón, arcos, zócalo azul, escalera azul', ['PDCH', 'SAT25'], 'media', 'V4.2: pendiente del techo (~16° → ~22°) y techo del linternón según la foto de 2026. Extremo de la escalera exterior por confirmar', 'CORREGIDO'),
 ('MF-06', 'Miraflores', 'Locomotoras de remolque (mulas)', 'vías de remolque y retorno', 'modelo 15,2 m [EST]; 55 t', 'Cabina central, capós, plataformas', ['PDMULA', 'ACPLOCO'], 'media', 'V4.2: acero inoxidable, banda gris azulada, topes circulares, barandas tubulares, visera y placa frontal. Medidas 10,6 × 3,19 × 3,88 m vistas solo en un resumen de búsqueda: largo por confirmar', 'CORREGIDO'),
 ('MF-07', 'Miraflores', 'Vías de remolque y de retorno', 'retorno x ±80 (OSM)', 'trocha 1,524 m [no verificado]', 'Modelado', ['OSM', 'SAT25'], 'media', 'Ninguna', 'VERIFICADO'),
 ('MF-08', 'Miraflores', 'Centro de Visitantes', 'x 30…94; z −120…42', 'según huella (V3)', 'Modelado (V3, estado 2023-2025)', ['ACPCVM', 'SAT25'], 'baja', 'Obras hasta fines de 2026 (6 miradores proyectados); sin fotos de 2026 de lo nuevo: no se modificó', 'PENDIENTE DE VERIFICAR'),
 ('MF-09', 'Miraflores', 'Teatro IMAX y explanadas', 'x 110…143; z 13…69', 'tambor r 17,5 m [EST]', 'Modelado (V3)', ['SAT25'], 'media', 'Alturas estimadas', 'SIN CAMBIOS'),
 ('MF-10', 'Miraflores', 'Vertedero (8 vanos, izaje vertical)', 'eje (104,5; −468,6)–(234,9; −519)', '140 m; cresta 38,67 pies', 'Modelado (V4)', ['USACE65', 'OSM', 'SAT25'], 'media', 'Alturas de compuertas y casetas estimadas', 'SIN CAMBIOS'),
 ('MF-11', 'Miraflores', 'Viaducto del antiguo puente giratorio', 'eje OSM 839514981 (x 89…538; z 358…551)', '520 m × 9,6 m', 'Modelado (V4), sin tramo giratorio', ['OSM', 'ACP2018', 'SAT25'], 'media', 'Rasante y luces estimadas', 'PARCIALMENTE VERIFICADO'),
 ('MF-12', 'Miraflores', 'Edificios de techo rojo y auxiliares', 'huellas OSM', 'alturas por tipo [EST]', 'Huella OSM + color de cubierta del satélite', ['OSM', 'SAT25'], 'media', 'Fachadas y alturas genéricas', 'PARCIALMENTE VERIFICADO'),
 ('MF-13', 'Miraflores', 'Cauce al Pacífico (z 500…2430)', 'orillas digitalizadas cada 100 m', 'ancho 270…320 m', 'Antes: el "mar" inundaba tierra firme al este y no llegaba a la orilla oeste', ['SAT25', 'OSM'], 'media', 'V4.2: orillas digitalizadas (±15 m); prolongación lejana hacia el suroeste', 'CORREGIDO'),
 ('MF-14', 'Miraflores', 'Terreno', 'todo el sitio', 'DEM 40 m (SRTM/AWS)', 'Relieve + plataformas', ['SAT25'], 'media', 'El DEM es de superficie y anterior a obras recientes', 'PARCIALMENTE VERIFICADO'),
 ('CO-01', 'Cocolí', 'Cámaras (3 escalones)', 'eje desde (−878; 790) hasta (−1035; 2290), −6° respecto de +z', '427 × 55 × 18,3 m', 'Antes: sin cámaras (tierra con árboles)', ['ACPCOC', 'OSM', 'SAT25'], 'alta (planta) / baja (cotas)', 'V4.2: cámaras, muros escalonados y agua por nivel. Cotas de muros y niveles estimados', 'CORREGIDO'),
 ('CO-02', 'Cocolí', 'Compuertas rodantes (8, 2 por cabeza)', 'cabezas t −679/−205/267/734 (marco de Cocolí)', '57,6 × 8–10 m; altura 22,3–33 m', 'Nuevas: cerradas, cubierta verde (satélite)', ['ACPCOC', 'SAT25', 'OSM'], 'media', 'Altura por cabeza simplificada a la cota del muro; carros y rieles no modelados', 'PARCIALMENTE VERIFICADO'),
 ('CO-03', 'Cocolí', 'Nichos de las compuertas', 'al este de cada cabeza, hasta el edificio de maquinaria', '~72 × 13 m [SAT]', 'Nuevos', ['SAT25', 'ACPCOC'], 'media', 'Lado del nicho confirmado solo por la imagen', 'PARCIALMENTE VERIFICADO'),
 ('CO-04', 'Cocolí', 'Tinas de reutilización (9)', '3 grupos al este, n 82…339 m del eje', '~84 × 428 m cada una [SAT]', 'Antes: 4 de 9 (OSM)', ['ACPCOC', 'OSM', 'SAT25'], 'media', 'V4.2: las 9 con bordes y muros divisorios; niveles estimados', 'CORREGIDO'),
 ('CO-05', 'Cocolí', 'Edificios de maquinaria (techo azul)', 'huellas OSM', 'según OSM', 'Modelos genéricos con cubierta azul', ['OSM', 'SAT25'], 'media', 'Fachadas genéricas', 'PARCIALMENTE VERIFICADO'),
 ('CO-06', 'Cocolí', 'Paso de servicio sobre las compuertas de la cabeza superior', 'OSM bridge=yes 1286110502/03', '56–59 m', 'Calle a la cota del coronamiento sobre la compuerta', ['OSM'], 'baja', 'No confirmado por fuente oficial', 'PARCIALMENTE VERIFICADO'),
 ('CO-07', 'Cocolí', 'Torre de control', '—', '—', 'No modelada', ['ACPCOC'], 'baja', 'Existe (foto ACP 2018) pero no se identificó su posición', 'PENDIENTE DE VERIFICAR'),
 ('CO-08', 'Cocolí', 'Locomotoras', '—', '—', 'No hay (asisten remolcadores)', ['ACPTUG'], 'alta', 'Ninguna', 'VERIFICADO'),
 ('CZ-01', 'Corozal Oeste', 'Edificio 721 (ACP, División de Ingeniería)', 'esquina (62; 2368), giro −24,8°', 'bloque 58 × 27,5 m + conector + anexo; 2 plantas [EST]', 'Antes: inexistente (zona inundada por error)', ['WAZE721', 'OSM', 'SAT25'], 'media', 'V4.2: huella OSM 450670209, cubiertas del satélite, dos plantas; "INI" = División de Ingeniería es una deducción', 'CORREGIDO'),
 ('CZ-02', 'Corozal Oeste', 'Edificios y calles del entorno', 'z 2050…2500', 'huellas OSM', 'Antes: ausentes', ['OSM', 'SAT25'], 'media', 'Modelos genéricos por altura estimada', 'PARCIALMENTE VERIFICADO'),
 ('RS-01', 'Resto', 'Ciudad del Saber y zonas lejanas', '—', '—', 'Conservado', ['OSM'], '—', 'Sin expansión (prioridad del encargo)', 'SIN CAMBIOS'),
]
keys = ['id', 'zona', 'nombre', 'posicion', 'dimensiones', 'estado_actual', 'referencias', 'confianza', 'correcciones_o_pendiente', 'validacion']
items = [dict(zip(keys, row)) for row in I]
for it in items: it['referencias'] = [R[k] for k in it['referencias']]
os.makedirs(os.path.join(ROOT, 'Documentacion'), exist_ok=True)
json.dump({'fecha': '2026-11-23', 'items': items}, open(os.path.join(ROOT, 'Documentacion', 'inventario_v4_2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# Inventario de estructuras exteriores · MIRAFLORES LOCKS 4.2 (2026-11-23)', '',
      'Generado por `herramientas/inventario.py` (también en `inventario_v4_2.json`).',
      'Posiciones en el marco del juego (m): x hacia el este del eje de Miraflores y z hacia el Pacífico.',
      'Una estructura no se declara **VERIFICADA** si solo hay una foto lejana.', '',
      '| Id | Zona | Estructura | Posición | Dimensiones | Estado actual | Referencias (fecha) | Confianza | Correcciones / pendiente | Validación |', '|' + '---|' * 10]
for it in items:
    md.append('| ' + ' | '.join([it['id'], it['zona'], it['nombre'], it['posicion'], it['dimensiones'], it['estado_actual'], '<br>'.join(it['referencias']), it['confianza'], it['correcciones_o_pendiente'], '**' + it['validacion'] + '**']) + ' |')
from collections import Counter
c = Counter(it['validacion'] for it in items)
md += ['', 'Resumen: ' + ' · '.join(f'{k}: {v}' for k, v in sorted(c.items()))]
open(os.path.join(ROOT, 'Documentacion', 'INVENTARIO_V4_2.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(len(items), 'estructuras ·', dict(c))
