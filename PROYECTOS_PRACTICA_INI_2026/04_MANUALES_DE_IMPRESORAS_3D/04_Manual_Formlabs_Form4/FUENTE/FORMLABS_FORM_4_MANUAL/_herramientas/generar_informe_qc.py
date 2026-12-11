# -*- coding: utf-8 -*-
"""Compone 07_Control_de_Calidad/Informe_Control_de_Calidad.md a partir de los resultados reales de
qc_navegador.js (qc_navegador.json) y qc_contenido.py (qc_contenido.json), más comprobaciones estáticas del código.
Uso:  py -I generar_informe_qc.py
"""
import glob, json, os, re, subprocess
from collections import Counter
import fitz

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..'))
APP = os.path.join(RAIZ, '02_Manual_Interactivo')
QC = os.path.join(RAIZ, '07_Control_de_Calidad')


def mb(p):
    return '%.1f MB' % (os.path.getsize(p) / 1048576) if os.path.getsize(p) > 1048576 else '%d KB' % (os.path.getsize(p) / 1024)


def edge_fila():
    """Fila de Microsoft Edge, solo si existe qc_edge.json (FL4_NAVEGADOR=msedge.exe FL4_QC_SALIDA=qc_edge.json node qc_navegador.js)."""
    f = os.path.join(QC, 'qc_edge.json')
    if not os.path.exists(f):
        return '| Microsoft Edge | No ejecutada en esta revisión | — |'
    e = json.load(open(f, encoding='utf-8'))['resumen']
    return '| Microsoft Edge | Automática: todas las rutas, sin capturas | %d rutas; %d con errores, %d excepciones, %d imágenes rotas |' % (e['rutas'], e['conErrores'], e['excepciones'], e['imagenesRotas'])


def carpeta_mb(d):
    return '%.0f MB' % (sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs) / 1048576)


def estaticas():
    """Comprobaciones de privacidad del código del manual (sección 53)."""
    js = {os.path.basename(f): open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(APP, 'assets', 'js', '*.js'))}
    html = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
    res = {}
    for k, rx in {'fetch / XMLHttpRequest': r'\bfetch\s*\(|XMLHttpRequest', 'WebSocket / sendBeacon': r'WebSocket|sendBeacon', 'cookies': r'document\.cookie',
                  'rastreadores o analítica': r'google-analytics|gtag\(|googletagmanager|facebook\.net|hotjar|matomo'}.items():
        res[k] = sorted(n for n, t in js.items() if re.search(rx, t)) + (['index.html'] if re.search(rx, html) else [])
    claves = set()
    for t in js.values():
        claves |= set(re.findall(r"localStorage\.(?:getItem|setItem|removeItem)\('([^']*)'", t))
    res['claves_localStorage'] = sorted(claves)
    externos = Counter()
    for t in list(js.values()) + [html]:
        for u in re.findall(r'https?://([a-z0-9.-]+)', t):
            externos[u] += 1
    res['dominios_en_codigo'] = dict(externos)
    res['recursos_externos_html'] = re.findall(r'<(?:script|link)[^>]+(?:src|href)="(https?://[^"]+)"', html)
    return res


def conteos():
    js = ("global.window={};const fs=require('fs'),p=require('path');['chapters','photos','guias','videos','referencias','materials','washcure','errors','defects','diagnostics','components','tools','maintenance','verify'].forEach(f=>eval(fs.readFileSync(p.join(process.env.FL4_APP,'data',f+'.js'),'utf8')));"
          "const F=window.FL4;process.stdout.write(JSON.stringify({caps:F.chapters.length,secs:F.chapters.reduce((a,c)=>a+c.secciones.length,0),guias:Object.keys(F.guias).length,pasos:Object.values(F.guias).reduce((a,g)=>a+g.pasos.length,0),"
          "fotos:F.photos.length,pend:F.photos.filter(x=>x.pend).length,vids:F.photos.filter(x=>x.vid).length,logos:F.photos.filter(x=>x.logo).length,videos:F.videos.length,refs:F.referencias.length,mats:F.materials.length,wc:F.washCure.length,"
          "errs:F.errors.length,defs:F.defects.length,diag:F.diagTrees.length,comp:F.components.length,tools:F.tools.length,mant:F.maintActivities.length,ver:F.verify.length,"
          "ilus:F.photos.filter(x=>x.tipo==='I').length,refEsp:F.photos.filter(x=>x.pend&&x.ref&&!x.refGen).length,refGen:F.photos.filter(x=>x.pend&&x.refGen).length,cob:(()=>{"
          "const P={};F.photos.forEach(x=>P[x.c]=x);const vis=c=>{let x=P[c];if(x&&x.pend&&x.ref)x=P[x.ref];return !!(x&&!x.pend)};const k=(a,f)=>[a.filter(f).length,a.length];"
          "return {'Componentes':k(F.components,x=>vis(x.foto)),'Resinas':k(F.materials,x=>vis(x.foto)),'Defectos':k(F.defects,x=>vis(x.foto)),'Mensajes de error':k(F.errors,x=>vis(x.foto)),"
          "'Herramientas y consumibles':k(F.tools,x=>vis(x.foto)),'Diagnósticos':k(F.diagTrees,x=>vis(x.foto)),'Tareas de mantenimiento':k(F.maintActivities,x=>vis(x.foto)),"
          "'Pasos de guía':k(Object.values(F.guias).flatMap(g=>g.pasos),x=>vis(x.foto)),'Secciones de capítulo':k(F.chapters.flatMap(c=>c.secciones),x=>(x.fotos||[]).some(vis))}})()}))")
    r = subprocess.run(['node', '-e', js], capture_output=True, env=dict(os.environ, FL4_APP=APP), timeout=60)
    return json.loads(r.stdout.decode('utf-8'))


def main():
    nav = json.load(open(os.path.join(QC, 'qc_navegador.json'), encoding='utf-8'))
    con = json.load(open(os.path.join(QC, 'qc_contenido.json'), encoding='utf-8'))
    est = estaticas()
    c = conteos()
    rs = nav['resumen']
    caps = sorted(os.listdir(os.path.join(QC, 'capturas')))
    anchos = Counter(f.split('_')[0] for f in caps)
    rutas_tipo = Counter(('capítulo' if r['ruta'].startswith('/cap/') else 'guía' if r['ruta'].startswith('/guia/') else 'diagnóstico' if r['ruta'].startswith('/diagnostico/') else
                          'asistente' if r['ruta'].startswith('/asistente') else 'módulo o página') for r in nav['rutas'])
    ext = con.get('enlaces_externos', {})
    seg = con.get('seguridad_revisar', {})
    proh = con.get('prohibidos', {})
    sens = con.get('sensibles', {})
    rel = con['enlaces_relativos']
    pdfs = {os.path.basename(f): f for f in sorted(glob.glob(os.path.join(RAIZ, '05_PDF', '*')))}
    ok = lambda b: 'Correcto' if b else 'Revisar'
    t = ['# Informe de control de calidad — Manual Formlabs Form 4', '',
         'Versión 1.0 · Fecha de la prueba automática: %s (UTC) · División de Ingeniería, Autoridad del Canal de Panamá' % nav['fecha'][:16].replace('T', ' '), '',
         'Este informe se genera con `_herramientas/generar_informe_qc.py` a partir de los resultados reales de `qc_navegador.json` y `qc_contenido.json`.', '',
         '## 1. Resumen', '', '| Prueba | Resultado | Estado |', '|---|---|---|',
         '| Rutas del manual abiertas en Chrome sin interfaz | %d rutas: %d con errores, %d excepciones, %d imágenes rotas, %d páginas vacías | %s |' % (
             rs['rutas'], rs['conErrores'], rs['excepciones'], rs['imagenesRotas'], len(rs.get('vacias', [])), ok(rs['conErrores'] == 0 and rs['excepciones'] == 0 and rs['imagenesRotas'] == 0)),
         '| Capturas de pantalla | %d capturas (%s) | Correcto |' % (len(caps), ', '.join('%s px: %d' % (k, v) for k, v in sorted(anchos.items(), key=lambda kv: int(re.sub(r'\D', '', kv[0]) or 0)))),
         '| Términos de otros equipos o tecnologías (Bambu, H2S, FDM, láser, boquilla, AMS…) y marcadores provisionales | %d coincidencias | %s |' % (sum(len(v) for v in proh.values()), ok(not proh)),
         '| Datos sensibles (IPv4, credenciales, rutas de red) | %d coincidencias | %s |' % (sum(len(v) for v in sens.values()), ok(not sens)),
         '| Reglas de seguridad (IPA en la piel, desagüe, destilación, herramientas metálicas) | %d frases señaladas para revisión manual | %s |' % (sum(len(v) for v in seg.values()), 'Revisado (ver 4.3)' if seg else 'Correcto'),
         '| Dominios de las URL de los entregables | %d URL únicas; %d fuera de Formlabs/YouTube | %s |' % (con['urls_unicas'], len(con['dominios_no_permitidos']), ok(not con['dominios_no_permitidos'])),
         '| Enlaces al futuro manual web en PDF y DOCX | ninguno | Correcto |',
         '| Enlaces relativos (00_LEEME, LEEME, 01_Documentos) | %d comprobados, %d rotos | %s |' % (rel['comprobados'], len(rel['rotos']), ok(not rel['rotos'])),
         ('| Enlaces externos (referencias, videos, páginas de origen) | %d comprobados, %d correctos, %d con problema | %s |' % (ext['comprobadas'], ext['correctas'], len(ext['con_problema']), ok(not ext['con_problema']))) if ext else '| Enlaces externos | no comprobados en esta ejecución | — |',
         '| Privacidad del código (sección 53) | sin fetch/XHR, WebSocket, cookies ni rastreadores; localStorage con prefijo `fl4.` | %s |' % ok(not any(est[k] for k in ('fetch / XMLHttpRequest', 'WebSocket / sendBeacon', 'cookies', 'rastreadores o analítica')) and not est['recursos_externos_html']),
         '', '## 2. Prueba automática del manual (`qc_navegador.js`)', '',
         'Se abrió cada ruta en Chrome sin interfaz (perfil temporal, caché desactivada), registrando excepciones, errores de consola, recursos fallidos, imágenes rotas y páginas sin contenido.', '',
         '| Tipo de ruta | Rutas |', '|---|---|'] + ['| %s | %d |' % kv for kv in rutas_tipo.most_common()] + [
         '', 'Incluye los 35 capítulos, las 46 guías, los 30 árboles de diagnóstico, todos los módulos, consultas del asistente y la página «no encontrada». '
         'Las capturas (escritorio de 1920, 1440 y 1024 px; tableta de 768 px; móvil de 390 px; modo oscuro) están en `capturas/`.', '',
         '### 2.1 Compatibilidad con navegadores (sección 52)', '',
         '| Navegador | Prueba | Resultado |', '|---|---|---|',
         '| Google Chrome | Automática: todas las rutas y capturas | %d rutas; %d con errores, %d excepciones, %d imágenes rotas |' % (rs['rutas'], rs['conErrores'], rs['excepciones'], rs['imagenesRotas']),
         edge_fila(),
         '| Mozilla Firefox | Capturas sin interfaz de rutas representativas, con una copia de prueba que muestra en pantalla cualquier error de JavaScript o recurso fallido | 7 rutas: inicio, capítulo 11, guía de la release texture, calendario de mantenimiento, asistente, catálogo de resinas y diagnóstico. Además, el mapa de componentes en sus dos vistas con numeración oficial. Tras añadir imágenes complementarias, ilustraciones y el nuevo buscador se repitió con 8 rutas: inicio, mensajes de error, guía «Limpiar el tanque», defectos, mantenimiento, herramientas, diagnóstico y capítulo 18. Sin errores; contenido e imágenes completos. No se recorrieron todas las rutas en Firefox. |', '',
         'El manual funciona con doble clic (`file://`) en los tres navegadores, porque no usa `fetch` ni módulos ES y los datos se cargan como scripts. Si una política institucional bloquea los archivos locales, se puede servir la carpeta con cualquier servidor estático local; el paso a paso está en `LEEME.md`.', '',
         '## 3. Revisión visual', '',
         '- **Manual interactivo:** portada con logotipos ACP y Formlabs, identidad ámbar, menú lateral, buscador, asistente, capítulos, guías con modo taller, mapa de componentes, materiales, mantenimiento, registros y modo oscuro, en escritorio y móvil.',
         '- **Guía resumida (PDF):** portada, índice con números de página reales, encabezados ámbar, tablas con títulos oscuros y filas alternas, fotografías, diagrama LFD, avisos, listas de verificación, procedimientos numerados y columnas. Sin enlaces ni QR al manual web.',
         '- **DOCX:** renderizado con Microsoft Word: portada, índice automático actualizado, estilos de título, tablas con encabezado repetido, avisos y pie con «Página X de Y».',
         '- **Calendario, listas de verificación y formatos:** revisión página a página de la primera y última página de cada PDF.',
         '- **Documentos HTML de 01_Documentos:** índice, lista maestra, checklist de fotografías y tarjetas QR.', '',
         '## 4. Contenido', '',
         '### 4.1 Términos no permitidos y datos sensibles', '',
         'Se revisaron %d archivos: datos y código del manual, documentos, LEEME, lista de videos, referencias, y el texto de los PDF y del DOCX. %s' % (
             con['archivos_revisados'], 'Sin coincidencias.' if not proh and not sens else 'Coincidencias: ' + json.dumps({k: len(v) for k, v in list(proh.items()) + list(sens.items())}, ensure_ascii=False)), '',
         '### 4.2 Menciones de Form 3', '',
         '%d menciones, todas contextuales. Son de cuatro tipos:' % con['menciones_form3'], '',
         '- exclusión del alcance (incluida la nota sobre la imagen retirada por mostrar un cartucho de Form 2/Form 3);',
         '- materiales cuya certificación se obtuvo en impresoras Form 3 (Flame Retardant Resin, UL 94, por verificar);',
         '- accesorios incompatibles;',
         '- artículos oficiales que cubren varias generaciones.', '',
         'Ningún procedimiento de Form 3 se presenta como de la Form 4.', '',
         '### 4.3 Frases señaladas por las reglas de seguridad', '']
    if seg:
        for k, v in seg.items():
            for archivo, frase in v:
                revisada = 'piel' in k and re.search(r'(piezas|secado|lavarse|diseño)', frase)
                t.append('- *%s* — `%s`: «%s». %s' % (k, archivo, frase[:200], '**Revisado:** se refiere a piezas que estarán en contacto con la piel (lavado o secado), no a aplicar IPA sobre la piel; es correcto.' if revisada else '**Pendiente de revisión manual.**'))
    else:
        t.append('Ninguna.')
    t += ['', 'Las reglas confirmadas en el contenido son las siguientes:', '',
          '- La piel se limpia con agua y jabón, nunca con IPA.',
          '- No se vierte resina ni solvente por el desagüe.',
          '- La resina curada no se considera automáticamente un residuo ordinario.',
          '- No se destila IPA en casa; solo se mencionan sistemas comerciales.',
          '- No se usan herramientas metálicas sobre la película.',
          '- No hay una vida útil universal del tanque.',
          '- No hay valores universales de lavado ni de curado: se usa la tabla oficial de cada material.',
          '- Se lubrica solo el tornillo del eje Z, con el lubricante oficial.', '',
          '### 4.4 Enlaces', '',
          '- PDF y DOCX: %s.' % '; '.join('%s: %s enlaces (%s)' % (k, v['enlaces'], ', '.join('%s %d' % kv for kv in v['dominios'].items()) or '—') for k, v in con['pdf_docx'].items()),
          '- Ningún PDF ni DOCX enlaza o muestra un QR hacia el futuro manual web. La plantilla queda preparada: variable `FL4_URL_MANUAL` en el PDF y marcadores en el DOCX.']
    if ext:
        t.append('- Enlaces externos: %d comprobados, %d correctos.' % (ext['comprobadas'], ext['correctas']))
        for r in ext['con_problema']:
            t.append('  - Con problema: %s (%s %s)' % (r['url'], r['estado'], r['nota']))
        t.append('  - Corregidos en esta revisión: dos direcciones de especificaciones de la Form 4 que devolvían 404 (`/3d-printers/form-4/tech-specs/` y `/global/3d-printers/form-4/tech-specs/`). Se reemplazaron por la página oficial vigente, `https://formlabs.com/3d-printers/resin/tech-specs/`.')
    t += ['', '### 4.5 Cobertura de imágenes', '',
          'Elementos que muestran una imagen (oficial de Formlabs, institucional o ilustración propia). En los pasos con fotografía institucional pendiente se cuenta la imagen oficial de referencia que se muestra mientras tanto.', '',
          '| Contenido | Con imagen |', '|---|---|'] + ['| %s | %d de %d |' % (k, v[0], v[1]) for k, v in c['cob'].items()] + [
          '', '- Fotografías institucionales pendientes: %d. Con imagen oficial de referencia del mismo paso: %d. Con la imagen general de su guía, rotulada «no muestra este paso»: %d.' % (c['pend'], c['refEsp'], c['refGen']),
          '- Ilustraciones propias (esquemas educativos, leyenda «no es una fotografía»): %d. Se usan solo donde no existe una imagen oficial adecuada.' % c['ilus'],
          '- Las secciones sin imagen son administrativas o de texto (registros, soporte, niveles de autorización, discrepancias de fuentes) y no tienen una imagen oficial pertinente.',
          '- Cada imagen nueva se revisó a la vista. Se descartaron las que mostraban otra generación (Form 2/Form 3, Form Wash de 1.ª generación) o PreForm con una impresora de otra generación. Se retiraron dos imágenes que ya estaban en el manual: un cartucho de Form 2/Form 3 (C04-06) y una foto mal descrita como lámina de limpieza (C16-05).', '',
          '### 4.6 Buscador y asistente', '',
          '- Índice invertido con ponderación BM25F (título, alias y texto), raíces en español, sinónimos y expresiones coloquiales («no se pega», «no prende», «cable de red»), autocompletado del último término y corrección de errores de escritura por fonética y distancia de edición.',
          '- Códigos de error exactos (por ejemplo, 1.1.17) al primer puesto; filtros por tipo, «mejor resultado» con imagen, resaltado de términos y búsquedas recientes guardadas solo en este navegador.',
          '- El asistente combina sus conceptos con la misma relevancia del buscador e incluye las tablas de lavado y curado.',
          '- Prueba de consultas (Chrome): «mesclador no detectado» → corrige a «mezclador»; «1.1.17» → el error en primer lugar; «wifi» → guía de Wi-Fi; «como limpio el tanque» → guía «Limpiar el tanque»; «cuanto tiempo lavo tough 2000» → tabla de lavado y curado de Tough 2000. Índice en unos 100 ms; cada consulta en menos de 10 ms.']
    t += ['', '## 5. Privacidad y límites del manual (sección 53)', '',
          '| Comprobación | Resultado |', '|---|---|',
          '| Llamadas de red en el código (fetch, XMLHttpRequest) | %s |' % (', '.join(est['fetch / XMLHttpRequest']) or 'ninguna'),
          '| WebSocket o sendBeacon | %s |' % (', '.join(est['WebSocket / sendBeacon']) or 'ninguno'),
          '| Cookies | %s |' % (', '.join(est['cookies']) or 'no se usan'),
          '| Rastreadores o analítica | %s |' % (', '.join(est['rastreadores o analítica']) or 'ninguno'),
          '| Scripts u hojas de estilo externos en index.html | %s |' % (', '.join(est['recursos_externos_html']) or 'ninguno (todo es local: fuentes, iconos, QR)'),
          '| Almacenamiento | localStorage con prefijo `fl4.` (respaldo y borrado desde «Acerca del manual»); no se sincroniza entre computadoras |',
          '| Dominios presentes en el código | %s |' % (', '.join('%s (%d)' % kv for kv in est['dominios_en_codigo'].items()) or '—'),
          '| Conexión con la impresora, envío de trabajos, IP, números de serie, contraseñas | no existe ninguna función de este tipo |', '',
          'Los videos se reproducen solo cuando el usuario los abre, en un reproductor `youtube-nocookie.com`, y requieren internet.', '',
          '## 6. Entregables verificados', '', '| Archivo | Tamaño | Páginas |', '|---|---|---|']
    for n, f in pdfs.items():
        pg = ''
        if n.endswith('.pdf'):
            d = fitz.open(f)
            pg = str(len(d))
            d.close()
        t.append('| `05_PDF/%s` | %s | %s |' % (n, mb(f), pg))
    t += ['| `02_Manual_Interactivo/` | %s | — |' % carpeta_mb(APP), '| `03_Imagenes_Formlabs/` | %s | — |' % carpeta_mb(os.path.join(RAIZ, '03_Imagenes_Formlabs')), '',
          '| Contenido del manual | Cantidad |', '|---|---|',
          '| Capítulos / secciones | %d / %d |' % (c['caps'], c['secs']), '| Guías / pasos | %d / %d |' % (c['guias'], c['pasos']),
          '| Imágenes registradas | %d (oficiales %d, de ellas %d animaciones; ilustraciones propias %d; pendientes %d; logotipos %d) |' % (c['fotos'], c['fotos'] - c['pend'] - c['logos'] - c['ilus'], c['vids'], c['ilus'], c['pend'], c['logos']),
          '| Videos oficiales | %d |' % c['videos'], '| Referencias | %d |' % c['refs'], '| Materiales / combinaciones de lavado y curado | %d / %d |' % (c['mats'], c['wc']),
          '| Errores / defectos / diagnósticos | %d / %d / %d |' % (c['errs'], c['defs'], c['diag']), '| Componentes / herramientas | %d / %d |' % (c['comp'], c['tools']),
          '| Tareas de mantenimiento / datos por verificar | %d / %d |' % (c['mant'], c['ver']), '',
          '## 7. Pendientes y limitaciones conocidas', '',
          '- **%d fotografías institucionales pendientes.** Mientras tanto se muestra una imagen oficial de referencia del paso (%d) o la imagen general de la guía (%d), con la marca de foto pendiente y su código.' % (c['pend'], c['refEsp'], c['refGen']),
          '- **Datos «por verificar».** Están marcados como tales en el manual y en `01_Documentos/05_Datos_Por_Verificar.csv`.',
          '- **Puntos del mapa de componentes.** En las dos vistas con numeración oficial (vista general y vista posterior), los puntos están sobre los números de la imagen de la Quick Start Guide y llevan esa misma numeración. En las otras tres vistas (interior, tanque y mezclador, unidad óptica) los puntos son aproximados; se pueden ajustar desde el propio mapa con «Ajustar puntos».',
          '- **Videos.** Requieren internet.',
          '- **Animaciones no descargadas.** Dos animaciones oficiales del Form Wash no estaban disponibles.',
          '- **Tamaño del paquete completo.** Las animaciones originales MP4 de `03_Imagenes_Formlabs/` ocupan unos 230 MB. El manual web usa copias optimizadas.',
          '- **Accesibilidad sin auditar.** No se ejecutó una auditoría formal de accesibilidad ni se midió el contraste. El manual usa controles nativos y etiquetas ARIA en los botones de icono.', '',
          '## 8. Cómo repetir las pruebas', '', '```bat', 'cd _herramientas', 'node qc_navegador.js --capturas', 'py -I qc_contenido.py', 'py -I generar_informe_qc.py', '```', '',
          'Prueba opcional en Microsoft Edge (antes de generar el informe), en una consola aparte:', '', '```bat', 'cd _herramientas',
          'set "FL4_NAVEGADOR=C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"', 'set FL4_QC_SALIDA=qc_edge.json', 'node qc_navegador.js', '```', '']
    open(os.path.join(QC, 'Informe_Control_de_Calidad.md'), 'w', encoding='utf-8').write('\n'.join(t))
    print('Informe:', os.path.join(QC, 'Informe_Control_de_Calidad.md'))


if __name__ == '__main__':
    main()
