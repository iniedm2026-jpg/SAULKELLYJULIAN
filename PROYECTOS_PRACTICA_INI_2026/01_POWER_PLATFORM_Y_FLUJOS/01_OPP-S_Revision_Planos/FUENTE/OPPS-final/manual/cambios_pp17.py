# -*- coding: utf-8 -*-
"""PP-12 a PP-17 (30/11/2026): cambios del manual OPP-S sobre manual_antes_pp17.py.
  - Símbolos del editor: también para INI; grupos y símbolos oficiales (SVG) — B9 reescrito.
  - Editor: símbolos por carpetas, zoom hasta 1200 %, papelera en «Editadas en esta sesión».
  - OPPS agrega adjuntos en revisión (B10 nuevo) y su registro en Trazabilidad (A4).
Uso: py -I cambios_pp17.py  (lee manual_antes_pp17.py y escribe manual.py; crea los recortes sim_12 y sim_13)"""
from PIL import Image

BASE = "D:/ClaudeTemp/OPPS-final/manual"
CAP = f"{BASE}/capturas"

# Recortes: formulario de «Otros símbolos» (sim_01, paleta correcta) y lista de la pestaña «Otros símbolos» (sim_10).
_f = Image.open(f"{CAP}/sim_01_arbol.png").convert("RGB").crop((640, 170, 1900, 935))
_c = Image.new("RGB", (_f.width + 50, _f.height), (245, 245, 245))
_c.paste(_f, (50, 0))
_c.save(f"{CAP}/sim_12_form_generico.png")
Image.open(f"{CAP}/sim_10_otros.png").crop((12, 170, 640, 935)).save(f"{CAP}/sim_13_lista_otros.png")

s = open(f"{BASE}/manual_antes_pp17.py", encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)


# Alto útil de las capturas de grupos (debajo solo hay espacio vacío)
rep(""""opps_27_inicio_posterior_rechazo": 380}""",
    """"opps_27_inicio_posterior_rechazo": 380, "sim_02_grupo_estandar": 640, "sim_03_grupo_nuevo": 470,
           "sim_04_grupo_creado": 500}""")

# ---------- 1.2 Roles ----------
rep("""A(nota("La aplicación reconoce el rol automáticamente con el correo del usuario que inicia sesión, según la lista "
       "<i>OPPSencargados</i>. No es necesario elegir el rol."))""",
    """A(nota("La aplicación reconoce el rol automáticamente con el correo del usuario que inicia sesión, según la lista "
       "<i>OPPSencargados</i>. No es necesario elegir el rol."))
A("<p>Además, el personal de INI y de OPPS puede crear grupos y símbolos para el editor de imágenes desde la pantalla "
  "<b>Símbolos del editor</b> (apartado B9).</p>")""")

# ---------- A1: botón Símbolos del editor también para INI ----------
rep("""A(figura("ini_12_eliminar_confirmar",""",
    """A(f"<p>En la barra superior también está {boton('Símbolos del editor')}, que abre la pantalla para crear grupos y símbolos del "
  "editor de imágenes (apartado B9).</p>")
A(figura("ini_12_eliminar_confirmar",""")

# ---------- A4: registro «Adjunto agregado por OPPS» ----------
rep("""A(figura("ini_26_trazabilidad_detalle_abajo", "Parte inferior del detalle: adjuntos guardados, comentarios y motivo del rechazo.", ancho=85))""",
    """A(figura("ini_26_trazabilidad_detalle_abajo", "Parte inferior del detalle: adjuntos guardados, comentarios y motivo del rechazo.", ancho=85))
A(nota("Cuando OPPS agrega un archivo durante la revisión (apartado B10), el historial muestra un registro <b>Adjunto agregado por OPPS</b> "
       "con quién lo agregó y cuándo; en <i>Adjuntos guardados</i> aparecen los archivos, con <i>_Adjuntado_OPPS</i> al final del nombre."))""")

# ---------- Portadilla de la parte B ----------
rep("""Corrección de rechazados · Trazabilidad · Símbolos del editor</p></div>")""",
    """Corrección de rechazados · Trazabilidad · Símbolos del editor · Agregar adjunto</p></div>")""")

# ---------- B1 ----------
rep("""{boton('Finalizar revisión')} {boton('Ver comentarios')} {boton('Editar adjuntos')}</td><td>B3 a B6</td></tr>""",
    """{boton('Finalizar revisión')} {boton('Ver comentarios')} {boton('Editar adjuntos')}</td><td>B3 a B6, B10</td></tr>""")
rep("""{boton('Reenviar a aprobación')} {boton('Editar adjuntos')}</td><td>B7</td></tr>""",
    """{boton('Reenviar a aprobación')} {boton('Editar adjuntos')}</td><td>B7, B10</td></tr>""")
rep("""los usuarios de OPPS (y Admin) tienen además {boton('Símbolos del editor')}, que abre la pantalla para crear y editar los símbolos del "
  "editor de imágenes (apartado B9).</p>")""",
    """los usuarios de OPPS (igual que los de INI) tienen además {boton('Símbolos del editor')}, que abre la pantalla para crear grupos y "
  "símbolos del editor de imágenes (apartado B9).</p>")""")

# ---------- B3 ----------
rep("""    f"{boton('Editar')} abre la imagen en el <b>Editor de imágenes</b> (apartado B4) o el PDF en el <b>Visor de PDF</b> (apartado B5).",
]))
A("<div class='dos'>" + figura("opps_06_editar_adjuntos", "Adjuntos del proyecto en modo edición.") +""",
    """    f"{boton('Editar')} abre la imagen en el <b>Editor de imágenes</b> (apartado B4) o el PDF en el <b>Visor de PDF</b> (apartado B5).",
    f"{boton('Agregar adjunto')} agrega al proyecto un archivo PDF, JPG o PNG nuevo para revisarlo (apartado B10).",
]))
A("<div class='dos'>" + figura("adj_01_editar_adjuntos", "Adjuntos del proyecto en modo edición, con <b>Agregar adjunto</b>.") +""")

# ---------- B4: leyenda principal ----------
rep("""    ("Editadas en esta sesión", "Imágenes ya guardadas en esta sesión y listas para enviar. La X las quita de la lista."),""",
    """    ("Editadas en esta sesión", "Imágenes ya guardadas en esta sesión y listas para enviar. La papelera borra el registro para seguir "
                                "editando (ver <i>Guardar y enviar la edición</i>)."),""")
rep("""    ("Zoom y desplazamiento", "− / + / 100 % y flechas para mover la vista. Solo cambia lo que se ve; la imagen no se modifica."),""",
    """    ("Zoom y desplazamiento", "− / + / 100 % y flechas para mover la vista; el zoom llega hasta 1200 %. Solo cambia lo que se ve; "
                              "la imagen no se modifica."),""")
rep("""    ("Símbolos", "Lista de símbolos de seguridad para colocar sobre la imagen."),
]))""",
    """    ("Símbolos", "Símbolos de seguridad para colocar sobre la imagen, ordenados en carpetas (ver <i>Símbolos y leyenda</i>)."),
]))""")

# ---------- B4: símbolos y leyenda ----------
rep("""A(figura("opps_09_editor_simbolos_leyenda", "Lista de símbolos y opciones de la leyenda (parte inferior del panel derecho).",
         [(1420, 180), (1420, 609), (1418, 643), (1418, 680), (1418, 760), (1418, 802)]))
A(leyenda([
    ("Símbolos", "Símbolos activos de la pantalla <i>Símbolos del editor</i> (apartado B9). Al inicio son: Lector de acceso (Prox.), Contacto "
                 "magnético, Cámara fija, Cámara PTZ, Teclado de alarma, Sirena de Puerta de Emergencia, Sensor de presencia y Lector biométrico. "
                 "Elija uno y toque la imagen para colocarlo."),
    ("Leyenda", "Se crea sola con los símbolos usados y se guarda dentro de la imagen."),
    ("Leyenda visible / oculta", "Muestra u oculta la leyenda."),
    ("Esquina", "Ubica la leyenda en una esquina (Sup. izq., Sup. der., Inf. izq., Inf. der.)."),
    ("Tamaño", "Tamaño de la leyenda (Peq., Med., Gr.)."),
    ("Mover / Tamaño", "Permite mover la leyenda o cambiar su tamaño con los círculos cian."),
]))""",
    """A(figura("ed_04_simbolos_colocados", "Carpetas de símbolos con un grupo abierto, tres símbolos colocados y su leyenda.",
         [(1404, 448), (1404, 592), (1404, 737), (1404, 784), (624, 251), (985, 592), (24, 417), (24, 656)]))
A(leyenda([
    ("Carpetas", "Control de acceso, Alarma y Video (símbolos oficiales estándar), los grupos creados en la pantalla <i>Símbolos del editor</i> "
                 "(apartado B9) y <i>Otros símbolos</i>. Entre paréntesis, la cantidad de símbolos. Toque la carpeta para abrirla o cerrarla."),
    ("Grupo abierto", "Cada símbolo con su dibujo y su nombre."),
    ("Símbolo elegido", "Queda resaltado. Toque la imagen para colocarlo; puede colocar varios seguidos."),
    ("Otros símbolos", "Los 8 símbolos de siempre (Lector de acceso (Prox.), Contacto magnético, Cámara fija, Cámara PTZ, Teclado de alarma, "
                       "Sirena de Puerta de Emergencia, Sensor de presencia y Lector biométrico) y los genéricos que se creen."),
    ("Símbolos colocados", "Se agrandan o achican desde 2 px con ▼ ▲ (o escribiendo el valor); los que giran se pueden rotar."),
    ("Leyenda", "Se crea sola con los símbolos usados y se guarda dentro de la imagen."),
    ("2. Ajuste fino", "Cada símbolo colocado es una forma de la lista; la leyenda es una forma más."),
    ("Eliminar", "Borra la forma elegida en <i>2. Ajuste fino</i>."),
]))
A("<p><b>Opciones de la leyenda</b> (en el panel derecho, debajo de los símbolos): <i>Leyenda visible / oculta</i>; <i>Esquina</i> "
  "(Sup. izq., Sup. der., Inf. izq., Inf. der.); <i>Tamaño</i> (Peq., Med., Gr.) y <i>Mover / Tamaño</i>, que permite mover la leyenda o "
  "cambiar su tamaño con los círculos cian.</p>")""")

# ---------- B4: papelera en «Editadas en esta sesión» ----------
rep("""A(nota("Si intenta enviar dos veces la misma edición, la aplicación muestra un aviso y pide confirmar antes de agregarla de nuevo.", "imp"))""",
    """A(nota("Si intenta enviar dos veces la misma edición, la aplicación muestra un aviso y pide confirmar antes de agregarla de nuevo.", "imp"))
A("<p><b>Seguir editando después de guardar.</b> Si ya pulsó <i>Guardar edición</i> y quiere cambiar algo antes de enviar, pulse la "
  "papelera junto al nombre en <b>Editadas en esta sesión</b>. El registro se borra, las formas siguen en la imagen, <i>Guardar edición</i> "
  "vuelve a habilitarse y aparece el mensaje <i>Registro borrado. Puedes seguir editando y volver a guardar.</i></p>")
A(figura("ed_06_editadas_papelera", "Imagen guardada en <b>Editadas en esta sesión</b>, con su papelera.",
         [(28, 216), (1030, 782), (1205, 782)], ancho=85))
A(leyenda([
    ("Papelera", "Borra el registro guardado para seguir editando."),
    ("Guardar edición (1/1)", "Deshabilitado mientras la imagen ya está guardada."),
    ("Enviar a OPPSpdf", "Envía las imágenes guardadas."),
]))""")

# ---------- B9 reescrito y B10 nuevo ----------
ini = s.index("# B9 Símbolos del editor")
fin = s.index("# ====================================================================================================\nindice = ")
B9 = '''# B9 Símbolos del editor
A(h(1, "opps-simbolos", "B9. Símbolos del editor (OPPS e INI)", salto=True))
A(f"<p>En esta pantalla se crean y editan los grupos y símbolos que aparecen en el panel <b>Símbolos</b> del editor de imágenes "
  f"(apartado B4). La abren los usuarios de OPPS y de INI con {boton('Símbolos del editor')} en la barra de la pantalla de inicio. "
  "Todo se guarda en la lista <i>OPPSsimbolos</i> del sitio OPPS, sin cambiar el editor.</p>")
A(figura("sim_01_arbol", "Pantalla <b>Símbolos del editor</b> al abrirla.",
         [(24, 131), (174, 131), (1365, 131), (1513, 131), (1661, 131), (24, 203), (26, 293), (667, 198)]))
A(leyenda([
    ("Volver al inicio", "Regresa a la pantalla de inicio."),
    ("Resumen", "Cantidad de grupos, de símbolos oficiales y de otros símbolos activos."),
    ("Nuevo símbolo", "Formulario de un símbolo genérico (forma, color y letra)."),
    ("Nuevo grupo", "Formulario para crear un grupo (una carpeta del editor)."),
    ("Nuevo símbolo oficial (SVG)", "Formulario para cargar un símbolo oficial desde un archivo .svg."),
    ("Pestañas", "<i>Grupos y símbolos oficiales</i> u <i>Otros símbolos (genéricos)</i>."),
    ("Grupos y sus símbolos", "Cada grupo con su cantidad de símbolos, en el orden del editor; <i>estándar</i> indica los 3 grupos del editor. "
                              "Toque ▶ para ver sus símbolos y toque un grupo o un símbolo para editarlo."),
    ("Formulario", "Muestra lo elegido. Al abrir la pantalla está listo para un símbolo genérico nuevo."),
]))
A("<table class='tabla'><tr><th>Tipo de símbolo</th><th>Cómo se dibuja</th><th>Dónde aparece en el editor</th></tr>"
  "<tr><td><b>Oficial</b></td><td>Con el dibujo de un archivo .svg (según una norma o estándar). Queda en blanco y negro, con el grosor y "
  "el halo blanco del editor.</td><td>En la carpeta de su grupo: Control de acceso, Alarma, Video o un grupo creado.</td></tr>"
  "<tr><td><b>Genérico</b></td><td>Con la forma, el color y la letra elegidos en la pantalla.</td><td>En la carpeta <i>Otros símbolos</i>.</td></tr></table>")

A(h(2, "opps-simbolos-grupos", "Grupos"))
A("<p>Los grupos <b>Control de acceso</b>, <b>Alarma</b> y <b>Video</b> son los grupos estándar del editor: no se pueden renombrar ni "
  f"desactivar, pero sí recibir símbolos oficiales nuevos con {boton('Agregar símbolo oficial a este grupo')}, que aparecen al final del "
  "grupo en el editor. Los grupos nuevos aparecen en el editor como carpetas, después de Video.</p>")
A(pasos([
    f"Pulse {boton('Nuevo grupo')}.",
    "Escriba el <b>Nombre del grupo</b> (no puede repetir el de otro grupo) y el <b>Orden</b>, que es su posición entre los grupos nuevos.",
    f"Deje {boton('Activo')} y pulse {boton('Crear grupo')}. Un mensaje verde confirma que se guardó y el grupo aparece en la lista con (0) símbolos.",
    f"Pulse {boton('Agregar símbolo oficial a este grupo')} para cargar su primer símbolo.",
]))
A(figura("sim_03_grupo_nuevo", "Formulario de un grupo nuevo.", [(667, 306), (667, 360), (839, 360), (664, 416)], ancho=85))
A(leyenda([
    ("Nombre del grupo", "Nombre de la carpeta en el editor."),
    ("Orden", "Posición del grupo, después de Video."),
    ("Activo / Inactivo", "Un grupo inactivo y sus símbolos no aparecen en el editor; lo ya colocado se sigue viendo igual."),
    ("Crear grupo", "Guarda el grupo. Al editar un grupo creado, el botón dice <i>Guardar cambios</i>."),
]))
A(figura("sim_04_grupo_creado", "Grupo creado: <b>Guardar cambios</b> y <b>Agregar símbolo oficial a este grupo</b>.", ancho=80))
A(figura("sim_02_grupo_estandar", "Grupo estándar abierto: no se renombra; solo recibe símbolos oficiales.", ancho=80))
A(nota("Un grupo solo aparece en el editor cuando tiene al menos un símbolo activo. Los símbolos guardan el grupo por su número: "
       "cambiarle el nombre no afecta lo ya colocado."))

A(h(2, "opps-simbolos-oficial", "Crear un símbolo oficial (SVG)"))
A(pasos([
    f"Pulse {boton('Nuevo símbolo oficial (SVG)')}, o {boton('Agregar símbolo oficial a este grupo')} desde un grupo.",
    "Escriba el <b>Nombre (leyenda)</b>: es el texto del panel del editor y de la leyenda de la imagen.",
    "Elija el <b>Grupo</b>.",
    "En <b>Archivo .svg</b> pulse <i>Elegir el archivo .svg</i> y busque el archivo. A la derecha se ve el archivo tal como viene y su código "
    "aparece en el cuadro de abajo. También puede pegar el código SVG en ese cuadro (ábralo con el Bloc de notas, copie todo y péguelo).",
    f"La vista previa se actualiza sola al elegir el archivo (o con {boton('Convertir y ver vista previa')}). Si todo está bien aparece "
    "<i>Dibujo convertido. Revise la vista previa y guarde.</i>",
    f"En <b>¿Gira?</b> elija {boton('Sí')} si en el editor se debe poder girar (por ejemplo, cámaras o barreras con dirección).",
    f"Revise el <b>Orden en el grupo</b>, deje {boton('Activo')} y pulse {boton('Crear símbolo oficial')}.",
]))
A(figura("sim_05_oficial_archivo", "Símbolo oficial nuevo con el archivo .svg elegido.",
         [(667, 318), (667, 361), (665, 482), (1785, 480), (665, 600), (665, 714), (667, 768), (667, 822)]))
A(leyenda([
    ("Nombre (leyenda)", "Texto del panel del editor y de la leyenda (obligatorio). No puede repetirse entre los símbolos activos del grupo."),
    ("Grupo", "Carpeta del editor en la que aparecerá el símbolo."),
    ("Archivo .svg", "Elija el archivo. La X lo quita para elegir otro."),
    ("Archivo original", "El dibujo tal como viene en el archivo, antes de convertirlo."),
    ("Código SVG", "Código del archivo elegido, o pegado a mano. Al editar un símbolo, déjelo vacío para conservar su dibujo."),
    ("Convertir y ver vista previa", "Convierte el dibujo y actualiza la vista previa."),
    ("¿Gira?", "<i>Sí</i>: en el editor se puede girar con el control de rotación."),
    ("Orden en el grupo / Activo / Inactivo", "Posición dentro de la carpeta; un símbolo inactivo no aparece en el editor."),
]))
A(figura("sim_06_oficial_previa", "Vista previa del símbolo convertido, listo para guardar.",
         [(667, 647), (969, 700), (667, 846), (664, 906), (881, 906)], ancho=90))
A(leyenda([
    ("Panel del editor", "Cómo se verá su fila en el panel de símbolos del editor."),
    ("Sobre un plano", "El símbolo con 2, 4, 8, 16, 32 y 64 px sobre líneas de un plano, como se verá en la imagen."),
    ("Mensaje", "Confirma la conversión o explica qué corregir."),
    ("Crear símbolo oficial / Guardar cambios", "Guarda el símbolo en la lista."),
    ("Descartar cambios", "Vuelve a lo que estaba guardado (o deja el formulario vacío si el símbolo es nuevo)."),
]))
A("<p><b>Cómo debe ser el archivo .svg.</b> El dibujo debe estar en negro sobre blanco: los colores oscuros pasan a negro y los claros a "
  "blanco. Debe tener <i>viewBox</i> (o ancho y alto) y no puede llevar imágenes incrustadas, estilos CSS, degradados ni referencias "
  "<i>url(…)</i>. Expórtelo como <b>SVG simple</b> (Inkscape) o con <b>atributos de presentación</b> (Illustrator). Después de convertirlo "
  "no puede pasar de 20.000 caracteres; si el dibujo es muy complejo, simplifíquelo.</p>")
A(figura("sim_09_oficial_error", "Archivo no válido: el mensaje indica qué elementos no se admiten y cómo exportarlo.", ancho=85))

A(h(2, "opps-simbolos-editar", "Editar, desactivar o cambiar el dibujo"))
A(pasos([
    "En la lista abra el grupo con ▶ y toque el símbolo. El formulario muestra <b>Editar:</b> y el nombre del símbolo.",
    f"Cambie el nombre, el grupo, <i>¿Gira?</i>, el orden o el estado y pulse {boton('Guardar cambios')}.",
    "Para cambiar el dibujo elija otro archivo .svg y guarde: se guarda como una versión nueva del símbolo y la anterior queda en la lista "
    "como <i>Reemplazado</i>, sin aparecer en la pantalla ni en el editor.",
    f"Para quitarlo del editor sin borrarlo elija {boton('Inactivo')} y guarde; en la lista se lee <i>Inactivo (no aparece en el editor)</i>. "
    f"Para volver a usarlo elija {boton('Activo')} y guarde. Con un grupo creado ocurre lo mismo: inactivo oculta el grupo y sus símbolos.",
]))
A(figura("sim_08_arbol_editar", "Edición de un símbolo oficial que gira.",
         [(26, 605), (667, 198), (665, 600), (741, 768), (1037, 822)], ancho=85))
A(leyenda([
    ("Símbolo elegido", "Queda resaltado en la lista."),
    ("Editar", "Nombre del símbolo que se está editando."),
    ("Código SVG vacío", "Conserva el dibujo actual. Elija otro archivo solo si quiere cambiar el dibujo."),
    ("¿Gira? Sí", "En el editor se puede girar."),
    ("Inactivo", "Lo quita del editor sin borrarlo."),
]))
A(figura("sim_11_inactivos", "Grupo y símbolos inactivos: no aparecen en el editor.", [(26, 449), (1037, 560), (667, 846)], ancho=85))
A(leyenda([
    ("Grupo inactivo", "Se muestra en gris con <i>inactivo</i>; sus símbolos dicen <i>Inactivo (no aparece en el editor)</i>."),
    ("Inactivo", "Estado elegido para el símbolo."),
    ("Mensaje", "Confirma que se guardó y que no aparecerá en el editor hasta activarlo."),
]))

A(h(2, "opps-simbolos-otros", "Otros símbolos (genéricos)"))
A(f"<p>La pestaña <b>Otros símbolos (genéricos)</b> lista los símbolos de forma, color y letra, en el orden del editor; toque uno para "
  f"editarlo. Para crear uno nuevo pulse {boton('Nuevo símbolo')}.</p>")
A("<div class='dos2'>" + figura("sim_13_lista_otros", "Pestaña <b>Otros símbolos (genéricos)</b>.") +
  figura("sim_12_form_generico", "Formulario de un símbolo genérico.",
         [(40, 122), (40, 165), (40, 302), (40, 358), (40, 412), (315, 412), (40, 455), (40, 745)]) + "</div>")
A(leyenda([
    ("Nombre (leyenda)", "Texto que aparece en el panel del editor y en la leyenda de la imagen (obligatorio)."),
    ("Forma", "Cuadrado, Círculo, Triángulo, Rombo, Pentágono, Hexágono, Estrella o Anillo. Las miniaturas ya muestran el color y la letra elegidos."),
    ("Color", "Elija un color de la paleta o escríbalo como #RRGGBB y presione Enter."),
    ("Letra (opcional)", "1 o 2 caracteres al centro del símbolo, en negro o en blanco."),
    ("Orden en la lista", "Posición del símbolo en la carpeta <i>Otros símbolos</i>."),
    ("Activo / Inactivo", "Un símbolo inactivo no aparece en el editor."),
    ("Vista previa", "El símbolo en grande, a tamaño real en el plano (de 48 a 2 px), uno de 4 px con zoom y su fila en la leyenda."),
    ("Crear símbolo / Descartar cambios", "Guarda el símbolo (<i>Guardar cambios</i> al editar) o vuelve a lo guardado."),
]))
A(nota("Los símbolos genéricos se agrandan o achican en el editor desde 2 px con ▼ ▲ o escribiendo el valor. Los de forma de triángulo, "
       "rombo, pentágono, hexágono o estrella también se pueden girar.", "tip"))

A(h(2, "opps-simbolos-efecto", "Qué ocurre con lo que ya está colocado"))
A("<p>Cada símbolo colocado en una imagen guarda dentro del archivo su propio dibujo y nombre. Por eso los cambios de esta pantalla "
  "solo afectan a lo que se coloque <b>después</b>; lo ya colocado sigue como estaba.</p>")
A("<table class='tabla'><tr><th>Cambio</th><th>Lo que se coloque después</th><th>Lo ya colocado</th></tr>"
  "<tr><td>Crear un grupo</td><td>Aparece como carpeta en el editor cuando tiene al menos un símbolo activo.</td><td>—</td></tr>"
  "<tr><td>Renombrar o cambiar el orden de un grupo creado</td><td>Cambia el nombre o la posición de la carpeta.</td><td>Sin cambios.</td></tr>"
  "<tr><td>Desactivar un grupo</td><td>El grupo y sus símbolos ya no aparecen en el editor.</td><td>Se sigue viendo igual.</td></tr>"
  "<tr><td>Crear un símbolo (oficial o genérico)</td><td>Aparece en la carpeta que corresponde.</td><td>—</td></tr>"
  "<tr><td>Desactivar un símbolo</td><td>Ya no aparece en el editor.</td><td>Se sigue viendo igual en las revisiones guardadas y al volver "
  "a editarlas; se puede mover, cambiar de tamaño o borrar, pero no agregar más.</td></tr>"
  "<tr><td>Activar de nuevo</td><td>Vuelve a aparecer en el editor.</td><td>Sin cambios.</td></tr>"
  "<tr><td>Cambiar el dibujo de un símbolo oficial</td><td>Se coloca con el dibujo nuevo.</td><td>Conserva el dibujo anterior.</td></tr>"
  "<tr><td>Editar nombre, forma, color o letra de un genérico</td><td>Se coloca con lo nuevo.</td><td>Conserva lo anterior. Si en una misma "
  "imagen quedan los dos, la leyenda muestra las dos filas; para dejar solo la nueva, borre los anteriores y coloque los nuevos.</td></tr>"
  "<tr><td>Cambiar solo el orden o <i>¿Gira?</i></td><td>Cambia la posición en la carpeta o el permiso de girar.</td><td>Sin cambios.</td></tr></table>")
A(nota("El editor lee la lista al abrirse: quien ya tiene el editor abierto verá los cambios la próxima vez que lo abra. Las revisiones ya "
       "guardadas, las correcciones de rechazados (que se abren con lo que tenían) y los informes y PDF consolidados no cambian.", "imp"))

# B10 Agregar adjunto
A(h(1, "opps-agregar-adjunto", "B10. Agregar un adjunto durante la revisión (Especialista OPPS)", salto=True))
A(f"<p>Con el proyecto {E_REV} o {E_RECH}, OPPS puede agregar al proyecto un archivo PDF, JPG o PNG que no venía con la planta. El archivo "
  "pasa por el mismo proceso que los documentos que sube INI al crear el proyecto: se guarda en la carpeta del proyecto y, si es PDF, se "
  "convierte en páginas que se pueden editar. No se crea un proyecto nuevo.</p>")
A(pasos([
    f"En la tarjeta del proyecto pulse {boton('Editar adjuntos')} y, en la ventana <b>Archivos Adjuntos</b>, pulse {boton('Agregar adjunto')}.",
    "En la ventana <b>Agregar adjunto</b> pulse <i>Adjunte un documento</i> y elija uno o varios archivos PDF, JPG o PNG (hasta 15).",
    "Revise <i>Se guardará como</i>: cada archivo se guarda con <b>_Adjuntado_OPPS</b> al final del nombre, para distinguirlo de los originales.",
    f"Pulse {boton('Subir')}. La aplicación registra el adjunto en la trazabilidad y luego sube los archivos.",
    f"Durante un minuto la lista de adjuntos se actualiza sola. Los PDF tardan unos minutos en convertirse; si el archivo aún no aparece, "
    f"pulse {boton('Actualizar biblioteca OPP-S')} más tarde.",
    f"Cuando el archivo aparezca en <b>Archivos Adjuntos</b>, edítelo con {boton('Editar')} como cualquier otro (apartados B4 y B5).",
]))
A(figura("adj_02_ventana", "Ventana <b>Agregar adjunto</b> con un PDF elegido.",
         [(588, 198), (600, 345), (596, 398), (588, 592), (883, 660), (1035, 660)], ancho=90))
A(leyenda([
    ("Explicación", "Tipos de archivo permitidos y qué ocurre al subirlos."),
    ("Archivo elegido", "La X lo quita de la lista."),
    ("Adjunte un documento", "Agrega otro archivo."),
    ("Se guardará como", "Nombre final de cada archivo en la carpeta del proyecto."),
    ("Cancelar", "Cierra la ventana sin subir nada."),
    ("Subir", "Revisa los archivos, registra el adjunto en la trazabilidad y sube los archivos."),
]))
A("<p>Antes de subir, la aplicación revisa los archivos. Si algo no está bien, muestra un mensaje y no sube nada:</p>")
A("<table class='tabla'><tr><th>Mensaje</th><th>Qué hacer</th></tr>"
  "<tr><td>Agregue al menos un archivo PDF, JPG o PNG.</td><td>Elija al menos un archivo.</td></tr>"
  "<tr><td>Solo se permiten archivos PDF, JPG o PNG. Quite: …</td><td>Quite los archivos de otro tipo.</td></tr>"
  "<tr><td>Hay archivos que quedarían con el mismo nombre…</td><td>Cambie en su equipo el nombre de uno de ellos y vuelva a elegirlo.</td></tr>"
  "<tr><td>Ya existe un archivo con el nombre «…» en la carpeta del proyecto…</td><td>Cambie en su equipo el nombre del archivo y vuelva a "
  "elegirlo (la misma regla que al enviar una edición).</td></tr>"
  "<tr><td>No se pudo registrar el adjunto en Trazabilidad, así que no se subió ningún archivo.</td><td>Vuelva a intentarlo más tarde; si se "
  "repite, avise al administrador de la aplicación.</td></tr></table>")
A(nota("Cada vez que OPPS agrega archivos queda un registro <b>Adjunto agregado por OPPS</b> en la trazabilidad del proyecto, con quién los "
       "agregó, cuándo y los nombres de los archivos (apartado A4)."))

'''
s = s[:ini] + B9 + s[fin:]

# CSS: dos figuras de distinto ancho
rep(""".dos { display: flex; gap: 10px; } .dos figure { flex: 1; margin: 8px 0; }""",
    """.dos { display: flex; gap: 10px; } .dos figure { flex: 1; margin: 8px 0; }
.dos2 { display: flex; gap: 10px; align-items: flex-start; } .dos2 figure { margin: 8px 0; } .dos2 figure:first-child { flex: 0 0 32.5%; }
.dos2 figure:last-child { flex: 1; }""")

open(f"{BASE}/manual.py", "w", encoding="utf-8").write(s)
print("manual.py actualizado")
