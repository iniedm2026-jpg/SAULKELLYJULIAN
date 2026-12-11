"""Genera manual.html (manual de usuario de Gestión de Entregables) con las capturas reales. Luego se imprime a PDF con Edge."""
import html
import os

from PIL import Image

BASE = "D:/ClaudeTemp/Entregables/manual"
CAP = f"{BASE}/capturas"
IMG = f"{BASE}/img"
os.makedirs(IMG, exist_ok=True)

tam = {}
# Alto útil de algunas capturas (debajo solo hay espacio vacío).
RECORTE = {"n_inicio_participo": 860, "n_filtro_estado": 660, "n_buscar": 800, "n_buscar_versiones": 640, "e_13_inicio_observaciones": 470, "f_01_inicio_por_revisar": 470, "e_19_inicio_completados": 470,
           "e_20_inicio_todos_admin": 600, "e_22_filtro_estado": 600, "f_08_inicio_v2_por_revisar": 470,
           "e_14_comentarios_nuevos": 760}


def jpg(nombre):
    src = f"{CAP}/{nombre}.png"
    dst = f"{IMG}/{nombre}.jpg"
    im = Image.open(src).convert("RGB")
    if nombre in RECORTE:
        im = im.crop((0, 0, im.width, RECORTE[nombre]))
    tam[nombre] = im.size
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src) or os.path.getmtime(dst) < os.path.getmtime(__file__):
        im.save(dst, quality=82, optimize=True, progressive=True)
    return f"img/{nombre}.jpg"


def figura(nombre, pie, marcas=None, ancho=100):
    """Imagen con marcadores numerados; (x, y) = inicio del elemento en píxeles de la captura."""
    ruta = jpg(nombre)
    W, H = tam[nombre]
    m = ""
    for i, (x, y) in enumerate(marcas or [], 1):
        x = max(x - 0.013 * W, 0.011 * W)
        m += f'<span class="marca" style="left:{x / W * 100:.2f}%;top:{y / H * 100:.2f}%">{i}</span>'
    figura.n += 1
    return (f'<figure style="width:{ancho}%"><div class="lienzo"><img src="{ruta}" alt="">{m}</div>'
            f'<figcaption>Figura {figura.n}. {pie}</figcaption></figure>')


figura.n = 0


def leyenda(items):
    filas = "".join(f"<tr><td class='num'><span class='marca chica'>{i}</span></td><td><b>{html.escape(a)}</b></td><td>{b}</td></tr>"
                    for i, (a, b) in enumerate(items, 1))
    return f"<table class='leyenda'>{filas}</table>"


def pasos(items):
    return "<ol class='pasos'>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


def nota(texto, tipo="nota"):
    t = {"nota": "Nota", "imp": "Importante", "tip": "Consejo"}[tipo]
    return f"<div class='aviso {tipo}'><b>{t}.</b> {texto}</div>"


def boton(t):
    return f"<span class='btn'>{html.escape(t)}</span>"


def estado(t, c):
    return f"<span class='est' style='background:{c}'>{html.escape(t)}</span>"


E_EDI = estado("En edición", "#BF9000")
E_PEND = estado("Pendiente de revisión", "#0078D4")
E_REV = estado("En revisión", "#5C2D91")
E_OBS = estado("Con observaciones", "#A4262C")
E_COMP = estado("Completado", "#38761D")
E_ANU = estado("Anulado", "#808080")

secciones = []


def h(nivel, id_, titulo, salto=False):
    secciones.append((id_, titulo, nivel))
    clase = " class='salto'" if salto else ""
    return f"<h{nivel} id='{id_}'{clase}>{html.escape(titulo)}</h{nivel}>"


cuerpo = []
A = cuerpo.append

# ====================================================================================================
A(h(1, "intro", "1. Introducción", salto=True))
A(h(2, "intro-proposito", "1.1 Propósito de la aplicación"))
A("<p><b>Gestión de Entregables</b> es la aplicación que se utiliza para registrar los entregables de ingeniería (diseños, "
  "planos, especificaciones e informes), guardar cada versión de su archivo y llevar la revisión entre el ingeniero "
  "responsable, su supervisor y, cuando corresponde, la gerencia. Toda la información se guarda en SharePoint (sitio "
  "<i>ENTgestionEntregables</i>): los archivos en el repositorio, con un nombre que incluye la sigla, el nombre y la fecha "
  "y hora exactas, y cada cambio en el historial del entregable. Cada paso se notifica por correo a las personas involucradas.</p>")
A("<p>Este manual está organizado por pantalla y por rol. El botón de información "
  "<span class='btn'>i</span> que aparece arriba a la derecha de cada pantalla abre este documento directamente en el "
  "apartado de esa pantalla. Todas las imágenes son capturas reales de la aplicación, tomadas durante un ciclo completo "
  "de un entregable de ejemplo (<i>Informe técnico ejemplo manual</i>) con un ingeniero responsable y una supervisora.</p>")

A(h(2, "intro-roles", "1.2 Roles en cada entregable"))
A("<p>Los roles no son fijos por persona: se asignan en cada entregable. La misma persona puede ser responsable de un "
  "entregable y supervisora de otro.</p>")
A("<table class='tabla'><tr><th>Rol</th><th>Quién es</th><th>Qué puede hacer</th></tr>"
  "<tr><td><b>Responsable</b></td><td>El ingeniero que registra el entregable.</td><td>Carga el archivo y sus nuevas versiones, "
  "lo envía a revisión, corrige las observaciones, agrega editores, cambia de supervisor y puede anular el entregable.</td></tr>"
  "<tr><td><b>Editor</b></td><td>Persona agregada por el responsable o el supervisor.</td><td>Trabaja en el archivo junto con el "
  "responsable: carga nuevas versiones y envía el entregable a revisión.</td></tr>"
  "<tr><td><b>Supervisor</b></td><td>Persona elegida por el responsable al registrar el entregable.</td><td>Revisa el entregable: "
  "lo aprueba, lo devuelve con observaciones o lo envía a gerencia. También puede cargar una versión corregida.</td></tr>"
  "<tr><td><b>Gerente</b></td><td>Persona agregada por el supervisor con <i>Enviar a gerencia</i>.</td><td>Cuando se le envía para "
  "aprobación pasa a ser quien revisa: aprueba, devuelve con observaciones o carga una versión.</td></tr>"
  "<tr><td><b>Informado</b></td><td>Gerente al que solo se le informa.</td><td>Recibe un correo y puede consultar el entregable, "
  "sin cambiar su estado.</td></tr>"
  "<tr><td><b>Administrador</b></td><td>Personal registrado como <i>Admin</i> en la lista de encargados.</td><td>Puede comentar, agregar editores, cambiar el supervisor o anular cualquier entregable.</td></tr></table>")
A(nota("La aplicación reconoce automáticamente a cada persona por el correo con el que inicia sesión y le muestra solo las "
       "acciones que le corresponden según su rol y el estado del entregable."))

A(h(2, "intro-estados", "1.3 Estados y recorrido de un entregable"))
A("<table class='tabla'><tr><th>Estado</th><th>Significado</th><th>Quién debe actuar</th></tr>"
  f"<tr><td>{E_EDI}</td><td>Registrado y en preparación.</td><td>Responsable y editores.</td></tr>"
  f"<tr><td>{E_PEND}</td><td>Enviado a revisión; quien revisa todavía no lo abre.</td><td>Supervisor (o gerente, si se envió a gerencia).</td></tr>"
  f"<tr><td>{E_REV}</td><td>Quien revisa ya lo abrió (el cambio es automático).</td><td>Supervisor o gerente.</td></tr>"
  f"<tr><td>{E_OBS}</td><td>Devuelto con observaciones.</td><td>Responsable y editores: corrigen y lo vuelven a enviar.</td></tr>"
  f"<tr><td>{E_COMP}</td><td>Aprobado con la versión vigente. Proceso cerrado.</td><td>Nadie; solo consulta.</td></tr>"
  f"<tr><td>{E_ANU}</td><td>Cancelado por el responsable o un administrador. Proceso cerrado.</td><td>Nadie; solo consulta.</td></tr></table>")
A("<div class='flujo'><div class='paso'><div class='actor ini'>Responsable</div>Registra el entregable con la versión V1</div><div class='flecha'>➜</div>"
  f"<div class='paso'><div class='actor opps'>Supervisor</div>Lo abre: {E_REV}</div><div class='flecha'>➜</div>"
  "<div class='paso'><div class='actor opps'>Supervisor</div>Aprueba, devuelve con observaciones o lo envía a gerencia</div><div class='flecha'>➜</div>"
  f"<div class='paso'><div class='actor ini'>Responsable</div>Si hay observaciones: sube una nueva versión y lo reenvía</div><div class='flecha'>➜</div>"
  f"<div class='paso'><div class='actor opps'>Supervisor o gerente</div>Aprueba: {E_COMP}</div></div>")
A("<p>Cuando un entregable se envía a gerencia para aprobación, el estado muestra <i>(gerencia)</i>, por ejemplo "
  "<i>Pendiente de revisión (gerencia)</i>, y el gerente pasa a ser quien revisa.</p>")

A(h(2, "intro-correos", "1.4 Correos y recordatorios"))
A("<p>Los correos los envía <b>Microsoft Power Automate</b> y no se pueden responder. Se envían cuando:</p>")
A("<ul class='lista'><li>Se registra un entregable o cambia de estado (a quien debe actuar, con copia al resto del equipo). "
  "Las devoluciones con observaciones llevan <b>IMPORTANTE</b> en el asunto.</li>"
  "<li>Se carga una nueva versión del archivo.</li>"
  "<li>Se agrega a una persona como editor, gerente o informado.</li>"
  "<li>Alguien deja un comentario con la opción <i>Enviar correo ahora (prioridad alta)</i>.</li>"
  "<li>Un entregable lleva 7 días o más en el mismo estado sin cerrarse: se envía un recordatorio a quien debe actuar.</li></ul>")
A(nota("Al pie de cada correo aparece un enlace para darse de baja que agrega Microsoft. <b>No lo use</b>: si lo hace, dejará de "
       "recibir todas las notificaciones de la aplicación.", "imp"))

A(h(2, "intro-acceso", "1.5 Acceso"))
A("<p>Abra la aplicación <b>GestionEntregables</b> desde Power Apps (apps.powerapps.com) con su cuenta institucional. "
  "Si es la primera vez, Power Apps le pedirá permitir las conexiones de la aplicación; acéptelas. La aplicación abre siempre "
  "en la <b>Vista general</b>.</p>")

# ====================================================================================================
A(h(1, "inicio", "2. Vista general (pantalla de inicio)", salto=True))
A("<p>Muestra los entregables que le corresponden, con su estado, el último movimiento y las personas que participan. "
  "Desde aquí se registra un entregable nuevo y se abre el detalle de cualquiera de ellos.</p>")
A(figura("n_inicio_participo", "Vista general del ingeniero responsable (vista <i>En los que participo</i>).",
         [(31, 145), (1381, 145), (1524, 145), (1623, 145), (1838, 145), (22, 218), (23, 287), (596, 287), (1735, 287),
          (51, 370), (684, 362), (1258, 362), (1605, 367), (1605, 434), (1605, 476)]))
A(leyenda([
    ("Saludo", "Su nombre y cuántos entregables tiene pendientes (en los que le toca actuar). Si alguien le dejó comentarios "
     "que aún no ha leído, a la derecha aparece el botón <i>Comentarios nuevos (n)</i> (apartado 2.3)."),
    ("Actualizar", "Vuelve a leer los datos de SharePoint. Úselo si otra persona acaba de hacer un cambio."),
    ("Búsqueda", "Abre la pantalla de búsqueda de todos los entregables (apartado 2.2)."),
    ("Nuevo entregable", "Abre el formulario para registrar un entregable (apartado 3)."),
    ("Información", "Abre este manual en el apartado de la pantalla."),
    ("Vistas", "Cambian la lista de entregables (apartado 2.1)."),
    ("Buscar", "Filtra por nombre, código, descripción, proyecto o persona."),
    ("Categoría, Estado y Sección", "Filtros adicionales. Se pueden combinar."),
    ("Limpiar filtros", "Quita la búsqueda y los filtros."),
    ("Entregable", "Sigla de la categoría, código, versión vigente, nombre, categoría, proyecto y descripción."),
    ("Movimiento", "Quién lo envió, quién lo recibió (debe actuar), el motivo o último comentario y desde cuándo está en ese estado."),
    ("Participantes", "Responsable, supervisor, editores y gerente, con su sección."),
    ("Estado y turno", "El estado con su color y, si le toca a usted, qué debe hacer (<i>Le toca: revisar</i> o <i>Le toca: editar o enviar</i>)."),
    ("Abrir", "Abre el detalle del entregable (apartado 4)."),
    ("Archivo vigente", "Abre el archivo de la versión vigente en SharePoint."),
]))

A(h(2, "inicio-vistas", "2.1 Vistas"))
A("<table class='tabla'><tr><th>Vista</th><th>Qué muestra</th></tr>"
  "<tr><td><b>Mis pendientes</b></td><td>Los entregables en los que le toca actuar a usted (vista por defecto).</td></tr>"
  "<tr><td><b>Por revisar o aprobar</b></td><td>Los entregables pendientes de revisión o en revisión en los que usted es quien revisa.</td></tr>"
  "<tr><td><b>En los que participo</b></td><td>Todos los entregables donde usted es responsable, supervisor, gerente, editor o informado.</td></tr>"
  "<tr><td><b>Completados</b></td><td>Los entregables completados en los que participó.</td></tr></table>")
A("<p>Las vistas muestran solo los entregables en los que usted participa. Para consultar los de todas las personas use "
  f"{boton('Búsqueda')} (apartado 2.2).</p>")
A(figura("f_01_inicio_por_revisar", "Vista <i>Por revisar o aprobar</i> de la supervisora: el entregable le llegó para revisar.", ancho=92))
A(figura("n_filtro_estado_rec", "Filtro por estado en la vista <i>En los que participo</i>.", ancho=70))

A(h(2, "inicio-buscar", "2.2 Búsqueda de entregables"))
A("<p>Se abre con el botón " + boton('Búsqueda') + " de la vista general. Muestra <b>todos</b> los entregables registrados, de "
  "todas las personas, del más reciente al más antiguo. Es solo de consulta: desde aquí se abren los archivos y la carpeta "
  "de cada entregable en SharePoint; para actuar sobre un entregable use la vista general.</p>")
A(figura("n_buscar", "Búsqueda de entregables.",
         [(1623, 145), (1838, 145), (23, 219), (411, 219), (1575, 219), (1271, 327), (1271, 373)], ancho=80))
A(leyenda([
    ("Vista General", "Vuelve a la pantalla de inicio."),
    ("Información", "Abre este manual en el apartado de la vista general."),
    ("Buscar", "Filtra por nombre, código, descripción, proyecto, responsable, supervisor o editores."),
    ("Categoría, Estado y Sección", "Filtros adicionales. Se pueden combinar."),
    ("Limpiar filtros", "Quita la búsqueda y los filtros."),
    ("Versiones", "Lista las versiones del entregable, de la más nueva a la más antigua; la vigente se marca <i>(vigente)</i>. "
     "Al elegir una se abre su archivo."),
    ("Ver en SharePoint (biblioteca)", "Abre la carpeta del entregable en la biblioteca de SharePoint, con todas sus versiones."),
]))
A(figura("n_buscar_versiones_rec", "Lista de versiones de un entregable: al elegir una se abre su archivo.", ancho=72))

A(h(2, "inicio-comentarios", "2.3 Comentarios nuevos"))
A("<p>Cuando alguien le deja un comentario <i>en la aplicación</i>, al entrar aparece el botón "
  f"{boton('Comentarios nuevos (n)')}. Al pulsarlo se abre la lista de comentarios que todavía no ha leído.</p>")
A(pasos([f"Pulse {boton('Ver entregable')} para abrir el entregable del comentario.",
         f"Pulse {boton('Marcar como leído')} para quitarlo de la lista, o {boton('Marcar todos como leídos')}.",
         "Los comentarios siguen disponibles en la pestaña <b>Comentarios</b> del detalle de cada entregable."]))
A(figura("e_14_comentarios_nuevos", "Ventana <i>Comentarios nuevos para usted</i>.", ancho=55))

# ====================================================================================================
A(h(1, "crear", "3. Registrar un entregable (Nuevo entregable)", salto=True))
A("<p>Desde la Vista general pulse " + boton("Nuevo entregable") + ". Quien registra el entregable queda como su "
  "<b>ingeniero responsable</b>.</p>")
A(figura("e_02_crear_vacio", "Formulario de registro.",
         [(24, 133), (1276, 134), (1394, 134), (1592, 134), (1846, 133), (34, 210), (34, 654), (34, 864), (1171, 210),
          (1171, 800), (1171, 836), (1171, 870)]))
A(leyenda([
    ("Volver", "Regresa a la Vista general sin guardar."),
    ("Limpiar", "Vacía el formulario."),
    ("Guardar en edición", f"Registra el entregable en estado {E_EDI}, sin enviarlo a revisión."),
    ("Guardar y enviar a revisión", f"Registra el entregable y lo envía al supervisor ({E_PEND})."),
    ("Información", "Abre este manual en este apartado."),
    ("1. Datos del entregable", "Nombre, categoría, descripción, proyecto o referencia y su sección. Los campos con * son obligatorios."),
    ("2. Supervisor", "Quien revisará el entregable y la sección del supervisor."),
    ("3. Editores (opcional)", "Personas que trabajarán en el archivo con usted. Se pueden agregar después."),
    ("5. Archivo (versión V1)", "El archivo del entregable. Se admite un solo archivo por versión (PDF, DWG, DOCX, XLSX u otro)."),
    ("Se guardará como", "Nombre final del archivo en el repositorio: sigla, nombre, versión, fecha y hora."),
    ("Carpeta del entregable", "Carpeta del repositorio donde se guardarán todas sus versiones."),
    ("Recorrido", "Resumen del proceso de revisión."),
]))
A(h(2, "crear-pasos", "3.1 Pasos"))
A(pasos([
    "Escriba el <b>nombre</b> del entregable y elija la <b>categoría</b>: Diseño conceptual (DC), Diseño de plano final (DPF), "
    "Especificación (E), Plano final y especificaciones (PFE) o Informe técnico (IT). La sigla forma parte del código y del nombre del archivo.",
    "Opcionalmente escriba la <b>descripción</b> y el <b>proyecto o referencia</b> (número de contrato, proyecto o solicitud). Confirme <b>Mi sección</b>.",
    "En <b>Supervisor</b> escriba el nombre o el correo de la persona y elíjala en la lista del directorio. Confirme la <b>sección del supervisor</b>.",
    f"Si otras personas trabajarán en el archivo, en <b>3. Editores</b> elija cada persona y su sección y pulse {boton('Agregar')}.",
    "En <b>4. Mensaje para el supervisor</b> puede escribir una nota; se incluye en el correo y queda como motivo del envío.",
    "En <b>5. Archivo</b> pulse <i>Adjuntar archivo</i> y elija el archivo. Revise el nombre con que se guardará.",
    f"Pulse {boton('Guardar y enviar a revisión')} (o {boton('Guardar en edición')} si todavía no está listo).",
]))
A("<div class='dos'>" + figura("e_03_crear_lleno", "Formulario completo con el archivo adjunto.") +
  figura("e_03_crear_lleno_abajo", "Parte inferior: editores y mensaje para el supervisor.") + "</div>")
A(pasos([
    "Mientras se registra aparece el aviso <i>Registrando el entregable y guardando la versión V1 en el repositorio</i>. Espere sin cerrar la aplicación.",
    f"Al terminar se muestra <b>Entregable registrado</b> con el código y la ruta del archivo. Pulse {boton('Ver entregable')} para abrir su detalle, "
    f"{boton('Registrar otro')} o {boton('Volver al inicio')}.",
]))
A("<div class='dos'>" + figura("e_04_crear_guardando", "Registro en curso.") +
  figura("e_05_creado", "Entregable registrado.") + "</div>")
A(nota("El código del entregable tiene la forma <b>SIGLA-aaaammdd-hhmmss</b> (por ejemplo IT-20261123-120453) y no cambia. "
       "Los archivos se guardan como <b>SIGLA_nombre_dd_mm_aaaa_hh_mm_ss</b>; las versiones anteriores se conservan."))

# ====================================================================================================
A(h(1, "detalle", "4. Detalle del entregable", salto=True))
A("<p>Se abre con " + boton("Abrir") + " desde la Vista general. A la izquierda están las acciones que le corresponden y la "
  "información del entregable; a la derecha, los comentarios, las versiones, el equipo y el historial.</p>")
A(figura("e_06_detalle_responsable", "Detalle visto por el ingeniero responsable mientras espera la revisión.",
         [(24, 133), (74, 133), (1121, 133), (1360, 134), (1560, 134), (1720, 134), (1846, 133), (28, 205), (32, 286),
          (32, 466), (790, 213), (790, 257)]))
A(leyenda([
    ("Volver", "Regresa a la Vista general."),
    ("Sigla, código y nombre", "Identificación del entregable."),
    ("Estado", "Estado actual, con <i>(gerencia)</i> si lo revisa el gerente."),
    ("Archivo vigente (Vn)", "Abre el archivo de la versión vigente."),
    ("Ver en SharePoint", "Abre el registro del entregable en la lista de SharePoint."),
    ("Actualizar", "Vuelve a leer los datos."),
    ("Información", "Abre este manual en este apartado."),
    ("Aviso de turno", "Indica quién debe actuar o qué le corresponde hacer a usted."),
    ("Acciones", "Botones disponibles según su rol y el estado (tabla 4.1)."),
    ("Información del entregable", "Todos los datos: categoría, proyecto, estado, versión vigente, participantes, quién lo envió, quién debe actuar, motivo y fechas."),
    ("Pestañas", "Comentarios, Versiones, Equipo e Historial (apartado 4.2)."),
    ("Contenido", "Contenido de la pestaña elegida."),
]))
A(h(2, "detalle-acciones", "4.1 Acciones según el rol"))
A("<table class='tabla'><tr><th>Acción</th><th>Quién la ve</th><th>Qué hace</th></tr>"
  f"<tr><td>{boton('Enviar a revisión')}</td><td>Responsable y editores, en edición o con observaciones.</td><td>Envía el entregable a quien revisa (apartado 5.1).</td></tr>"
  f"<tr><td>{boton('Subir nueva versión')}</td><td>Responsable y editores en edición o con observaciones; quien revisa.</td><td>Carga un archivo nuevo; la versión anterior se conserva (apartado 5.2).</td></tr>"
  f"<tr><td>{boton('Aprobar y completar')}</td><td>Quien revisa (supervisor o gerente).</td><td>Cierra el entregable como {E_COMP} (apartado 6.1).</td></tr>"
  f"<tr><td>{boton('Devolver con observaciones')}</td><td>Quien revisa.</td><td>Lo devuelve al equipo en {E_OBS} (apartado 6.2).</td></tr>"
  f"<tr><td>{boton('Enviar a gerencia')}</td><td>Supervisor, mientras revisa.</td><td>Lo envía al gerente para aprobación o solo le informa (apartado 6.3).</td></tr>"
  f"<tr><td>{boton('Agregar comentario')}</td><td>Todos los participantes y administradores.</td><td>Deja un comentario en la aplicación o lo envía por correo (apartado 7).</td></tr>"
  f"<tr><td>{boton('Agregar editor')}</td><td>Responsable, supervisor y administradores.</td><td>Agrega una persona que trabajará en el archivo (apartado 5.3).</td></tr>"
  f"<tr><td>{boton('Cambiar supervisor')}</td><td>Responsable y administradores.</td><td>Asigna otro supervisor (apartado 5.4).</td></tr>"
  f"<tr><td>{boton('Anular entregable')}</td><td>Responsable y administradores.</td><td>Cancela el entregable (apartado 5.5).</td></tr></table>")
A(nota("Cuando el entregable está Completado o Anulado el proceso queda cerrado: solo se puede consultar y comentar."))

A(h(2, "detalle-pestanas", "4.2 Comentarios, versiones, equipo e historial"))
A("<ul class='lista'><li><b>Comentarios:</b> todos los comentarios con autor, fecha, versión, destinatarios y si se dejaron en la aplicación o se enviaron por correo.</li>"
  "<li><b>Versiones:</b> cada versión del archivo con su enlace, la fecha, quién la cargó, el estado en ese momento y el motivo. La vigente aparece marcada.</li>"
  "<li><b>Equipo:</b> las personas del entregable con su rol, sección y correo, y quién las agregó. El responsable, el supervisor o un administrador pueden "
  f"quitar editores e informados con {boton('Quitar')}.</li>"
  "<li><b>Historial:</b> cada cambio registrado (estado, versión, quién debe actuar, comentarios), con la fecha, la persona y el valor anterior y nuevo.</li></ul>")
A("<div class='dos'>" + figura("e_15b_detalle_comentarios", "Pestaña Comentarios.") +
  figura("e_07_detalle_versiones", "Pestaña Versiones: V2 vigente y V1 conservada.") + "</div>")
A("<div class='dos'>" + figura("e_08_detalle_equipo", "Pestaña Equipo.") +
  figura("f_12_detalle_historial_final", "Pestaña Historial de un entregable completado.") + "</div>")

# ====================================================================================================
A(h(1, "responsable", "5. Responsable y editores", salto=True))
A(h(2, "resp-enviar", "5.1 Enviar a revisión"))
A(pasos([
    f"Con el entregable {E_EDI} o {E_OBS}, pulse {boton('Enviar a revisión')}.",
    "Si el entregable tiene gerente, elija a quién se envía: al supervisor o al gerente.",
    "Opcionalmente escriba un mensaje para quien revisa y confirme. El entregable pasa a " + E_PEND + " y quien revisa recibe un correo.",
]))
A(h(2, "resp-version", "5.2 Subir una nueva versión y corregir observaciones"))
A(f"<p>Cuando el supervisor devuelve el entregable, queda {E_OBS}: aparece en <i>Mis pendientes</i> del responsable y de los "
  "editores con <i>Le toca: editar o enviar</i>, y el motivo se lee en la tarjeta, en el aviso del detalle y en el correo.</p>")
A(figura("e_15_detalle_observaciones", "Detalle con observaciones: el responsable debe corregir y reenviar.", ancho=92))
A(pasos([
    f"Pulse {boton('Subir nueva versión')}.",
    "En <b>Archivo de la nueva versión</b> pulse <i>Adjuntar archivo</i> y elija el archivo corregido (uno solo).",
    f"Si ya está listo para revisión, active {boton('Después de subirla, enviar a revisión')}; así se carga la versión y se envía en un solo paso.",
    f"Escriba el <b>motivo de la nueva versión</b> (obligatorio) y pulse {boton('Subir versión')}.",
    "Espere el aviso de guardado. La versión pasa a ser la vigente (V2, V3…) y la anterior se conserva en la pestaña Versiones.",
]))
A("<div class='dos'>" + figura("e_16_popup_nueva_version", "Subir nueva versión: archivo adjunto.") +
  figura("e_16b_popup_nueva_version_abajo", "Envío a revisión activado y motivo.") + "</div>")
A(figura("e_18_detalle_v2_enviado", "Versión V2 cargada y enviada a revisión.", ancho=92))

A(h(2, "resp-editor", "5.3 Agregar un editor"))
A(pasos([f"Pulse {boton('Agregar editor')}.", "Elija a la persona en el directorio y su sección.",
         f"Pulse {boton('Agregar editor')}. La persona recibe un correo y ya puede cargar versiones y enviar el entregable a revisión."]))
A(h(2, "resp-supervisor", "5.4 Cambiar el supervisor"))
A(pasos([f"Pulse {boton('Cambiar supervisor')}.", "Elija al nuevo supervisor y su sección, y confirme. El nuevo supervisor recibe un correo."]))
A("<div class='dos'>" + figura("e_10_popup_editor", "Agregar editor.") + figura("e_11_popup_supervisor", "Cambiar supervisor.") + "</div>")
A(h(2, "resp-anular", "5.5 Anular un entregable"))
A(pasos([f"Pulse {boton('Anular entregable')}.", "Escriba el motivo de la anulación (obligatorio).",
         f"Pulse {boton('Anular')}. El entregable queda {E_ANU}: sin acciones pendientes, con su historial y versiones conservados."]))
A(figura("e_12_popup_anular", "Anular entregable.", ancho=85))
A(nota("La anulación no se puede deshacer desde la aplicación.", "imp"))

# ====================================================================================================
A(h(1, "revisor", "6. Supervisor y gerente (revisión)", salto=True))
A(f"<p>El entregable llega a la vista <i>Por revisar o aprobar</i> con <i>Le toca: revisar</i>. Al abrir su detalle pasa "
  f"automáticamente de {E_PEND} a {E_REV} y se muestran las acciones de revisión.</p>")
A(figura("f_02_detalle_revisor", "Detalle visto por la supervisora.", [(26, 300), (26, 344), (26, 388), (26, 432), (26, 476), (26, 520)]))
A(leyenda([
    ("Aprobar y completar", "Aprueba la versión vigente y cierra el entregable."),
    ("Devolver con observaciones", "Lo devuelve al responsable y a los editores."),
    ("Enviar a gerencia", "Lo envía al gerente para aprobación o solo le informa. No aparece cuando ya lo revisa el gerente."),
    ("Subir nueva versión", "Quien revisa también puede cargar una versión corregida."),
    ("Agregar comentario", "Comentario en la aplicación o por correo (apartado 7)."),
    ("Agregar editor", "Agrega una persona que trabajará en el archivo."),
]))
A(h(2, "rev-aprobar", "6.1 Aprobar y completar"))
A(pasos([f"Revise el archivo con {boton('Archivo vigente')}.", f"Pulse {boton('Aprobar y completar')}.",
         f"Opcionalmente escriba un comentario de aprobación y pulse {boton('Aprobar')}. El entregable queda {E_COMP} y todos los participantes reciben un correo."]))
A("<div class='dos'>" + figura("f_10_popup_aprobar", "Aprobar y completar.") +
  figura("f_11_detalle_completado", "Entregable completado.") + "</div>")
A(h(2, "rev-devolver", "6.2 Devolver con observaciones"))
A(pasos([f"Pulse {boton('Devolver con observaciones')}.", "Escriba las observaciones (obligatorio): qué se debe corregir.",
         f"Pulse {boton('Devolver con observaciones')}. El entregable queda {E_OBS}; el responsable y los editores reciben un correo con las observaciones."]))
A("<div class='dos'>" + figura("f_06b_popup_devolver_abajo", "Devolver con observaciones.") +
  figura("f_07_detalle_con_observaciones", "Entregable devuelto: ahora debe actuar el responsable.") + "</div>")
A(h(2, "rev-gerencia", "6.3 Enviar a gerencia"))
A(pasos([f"Pulse {boton('Enviar a gerencia')}.", "Elija al gerente en el directorio y su sección. Opcionalmente escriba un mensaje.",
         f"Elija una opción: {boton('Enviar para aprobación')}: el gerente pasa a ser quien revisa (el estado muestra <i>(gerencia)</i>) y puede aprobar, "
         f"devolver o cargar versiones. {boton('Solo informar al gerente')}: el gerente queda como <i>Informado</i>, recibe un correo y puede consultar "
         "el entregable, pero el estado no cambia y la revisión sigue con el supervisor."]))
A(figura("f_05_popup_gerencia", "Enviar a gerencia.", ancho=85))
A(h(2, "rev-gerente", "6.4 Revisión del gerente"))
A("<p>El gerente recibe el entregable en <i>Por revisar o aprobar</i> y trabaja igual que el supervisor: <b>Aprobar y completar</b>, "
  "<b>Devolver con observaciones</b> o <b>Subir nueva versión</b>. Si lo devuelve, al corregirlo el responsable puede elegir enviarlo "
  "de nuevo al supervisor o directamente al gerente.</p>")

# ====================================================================================================
A(h(1, "comentarios", "7. Comentarios", salto=True))
A(pasos([
    f"En el detalle pulse {boton('Agregar comentario')}.",
    f"Elija cómo llega: {boton('Dejar en la aplicación')} (la persona lo verá en <i>Comentarios nuevos</i> al entrar) o "
    f"{boton('Enviar correo ahora (prioridad alta)')} (se envía de inmediato por correo).",
    "En <b>Para</b> toque a cada persona para incluirla o quitarla. Por defecto se incluye a todo el equipo del entregable, excepto usted.",
    f"Escriba el comentario y pulse {boton('Guardar comentario')}.",
]))
A("<div class='dos'>" + figura("f_03_popup_comentario", "Agregar comentario: forma de envío y destinatarios.") +
  figura("f_03b_popup_comentario_texto", "Texto del comentario.") + "</div>")
A(nota("Los comentarios no cambian el estado del entregable. Para pedir correcciones formales use <b>Devolver con observaciones</b>."))

# ====================================================================================================
A(h(1, "faq", "8. Preguntas frecuentes", salto=True))
A("<table class='tabla'><tr><th>Pregunta</th><th>Respuesta</th></tr>"
  "<tr><td>No veo un entregable en <i>Mis pendientes</i>.</td><td>Solo aparecen los entregables en los que le toca actuar. Revise <i>En los que participo</i> "
  "y use <b>Limpiar filtros</b>.</td></tr>"
  "<tr><td>No aparece un botón de acción.</td><td>Las acciones dependen de su rol en ese entregable y de su estado (tabla 4.1). Si el proceso está cerrado, "
  "solo se puede consultar y comentar.</td></tr>"
  "<tr><td>Otra persona hizo un cambio y no lo veo.</td><td>Pulse <b>Actualizar</b>.</td></tr>"
  "<tr><td>¿Puedo adjuntar varios archivos?</td><td>No: cada versión tiene un solo archivo. Si necesita entregar varios, comprímalos en uno.</td></tr>"
  "<tr><td>¿Se pierden las versiones anteriores?</td><td>No. Todas quedan en la carpeta del entregable y en la pestaña Versiones.</td></tr>"
  "<tr><td>¿Puedo responder a los correos?</td><td>No. Los envía Microsoft Power Automate; use <b>Agregar comentario</b> en la aplicación.</td></tr>"
  "<tr><td>Me equivoqué de supervisor.</td><td>El responsable o un administrador puede usar <b>Cambiar supervisor</b> mientras el proceso esté abierto.</td></tr></table>")

# ====================================================================================================
indice = "<div class='indice salto'><h1 id='indice'>Contenido</h1><ul>"
for id_, t, n in secciones:
    indice += f"<li class='n{n}'><a href='#{id_}'>{html.escape(t)}</a></li>"
indice += "</ul></div>"

portada = """<div class='portada'><img class='logo' src='img/logo_canal.png' alt='Canal de Panamá'><div class='bloque'><div class='titulo-p'>Manual de usuario para la gestión de entregables de ingeniería</div><div class='barra'></div><div class='version'>Versión 1.1</div></div><div class='pie'>Trabajo en equipo por la División INI<br>Diciembre de 2026</div></div>"""

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm;
  @bottom-left { content: "Manual de usuario - Gestión de Entregables"; font: 8.5pt 'Segoe UI', Arial; color: #6b7785; }
  @bottom-right { content: "Página " counter(page) " de " counter(pages); font: 8.5pt 'Segoe UI', Arial; color: #6b7785; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.2pt; color: #1f2a37; line-height: 1.45; margin: 0; }
h1 { font-size: 17pt; color: #003e6b; border-bottom: 2.5px solid #003e6b; padding-bottom: 4px; margin: 0 0 10px; }
h2 { font-size: 12.5pt; color: #003e6b; margin: 16px 0 6px; break-after: avoid; }
.salto { break-before: page; }
p { margin: 6px 0; text-align: justify; }
figure { margin: 10px auto 12px; break-inside: avoid; }
.lienzo { position: relative; border: 1px solid #c9d3de; }
.lienzo img { display: block; width: 100%; }
figcaption { font-size: 8.8pt; color: #4b5a6a; margin-top: 4px; text-align: center; }
.marca { position: absolute; transform: translate(-50%, -50%); width: 17px; height: 17px; border-radius: 50%; background: #1A7F45;
  color: #fff; font: bold 9.5px/17px 'Segoe UI', Arial; text-align: center; border: 1.5px solid #fff; box-shadow: 0 0 0 1px #1A7F45; }
.marca.chica { position: static; transform: none; display: inline-block; width: 18px; height: 18px; font-size: 9.5px; line-height: 18px; }
table.leyenda { width: 100%; border-collapse: collapse; margin: 4px 0 10px; font-size: 9.4pt; }
table.leyenda td { padding: 3px 6px; border-bottom: 1px solid #e3e8ee; vertical-align: top; }
table.leyenda td.num { width: 30px; text-align: center; }
table.leyenda tr { break-inside: avoid; }
table.leyenda td:nth-child(2) { width: 30%; }
table.tabla { width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 9.4pt; }
table.tabla th { background: #003e6b; color: #fff; text-align: left; padding: 5px 7px; }
table.tabla td { border: 1px solid #d5dde6; padding: 5px 7px; vertical-align: top; }
table.tabla tr { break-inside: avoid; }
.btn { display: inline-block; border: 1px solid #003e6b; color: #003e6b; border-radius: 4px; padding: 0 6px; font-size: 8.8pt; font-weight: 600; white-space: nowrap; margin: 1px 0; }
.est { display: inline-block; color: #fff; border-radius: 3px; padding: 0 6px; font-size: 8.6pt; font-weight: 600; white-space: nowrap; }
ol.pasos { margin: 6px 0 10px; padding-left: 22px; } ol.pasos li { margin: 3px 0; }
ul.lista { margin: 6px 0 10px; padding-left: 20px; } ul.lista li { margin: 3px 0; }
.aviso { border-left: 4px solid #2F6FBF; background: #EEF4FB; padding: 7px 10px; margin: 10px 0; font-size: 9.6pt; break-inside: avoid; }
.aviso.imp { border-color: #B00000; background: #FCEDED; } .aviso.tip { border-color: #3E7D1E; background: #EEF6EA; }
.dos { display: flex; gap: 10px; } .dos figure { flex: 1; margin: 8px 0; }
.flujo { display: flex; align-items: stretch; gap: 4px; margin: 10px 0 6px; break-inside: avoid; }
.flujo .paso { flex: 1; border: 1px solid #c9d3de; border-radius: 6px; padding: 6px; font-size: 8.6pt; text-align: center; background: #fafcfe; }
.flujo .flecha { align-self: center; color: #003e6b; font-size: 14pt; }
.actor { font-weight: 700; font-size: 8pt; color: #fff; border-radius: 3px; margin-bottom: 4px; padding: 1px 0; }
.actor.ini { background: #7a4a00; } .actor.opps { background: #003e6b; }
.portada { height: 255mm; display: flex; flex-direction: column; justify-content: center; padding: 0 10mm; position: relative; }
.portada .franja { position: absolute; top: 0; left: 0; right: 0; height: 18mm; background: #003e6b; }
.portada .titulo { font-size: 20pt; color: #4b5a6a; }
.portada .app { font-size: 46pt; font-weight: 800; color: #003e6b; line-height: 1.1; }
.portada .sub { font-size: 14pt; color: #1f2a37; margin: 6px 0 30px; }
.portada table.datos td { padding: 4px 14px 4px 0; font-size: 11pt; } .portada table.datos td:first-child { color: #6b7785; }
.indice ul { list-style: none; padding: 0; } .indice li { margin: 3px 0; } .indice li.n1 { margin-top: 10px; font-weight: 700; color: #003e6b; }
.indice li.n2 { padding-left: 18px; font-size: 9.6pt; } .indice a { color: #1f2a37; text-decoration: none; }
a { color: #0f5fa8; }

@font-face { font-family: 'League Spartan'; src: url('LeagueSpartan.ttf') format('truetype'); font-weight: 100 900; }
@page :first { margin: 0; }
.portada { position: relative; display: block; height: 296mm; width: 210mm; padding: 0; overflow: hidden; }
.portada .logo { position: absolute; top: 26mm; left: 50%; transform: translateX(-50%); width: 53mm; }
.portada .bloque { position: absolute; top: 112mm; left: 16mm; right: 16mm; text-align: center; }
.portada .titulo-p { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 800; font-size: 30pt; line-height: 1.15;
  color: #24344A; text-transform: uppercase; text-wrap: balance; letter-spacing: -0.6px; }
.portada .barra { width: 67mm; height: 0.95mm; background: #000; margin: 2.5mm auto 0; }
.portada .version { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 400; font-size: 15pt; color: #24344A;
  letter-spacing: 0.62em; padding-left: 0.62em; text-transform: uppercase; margin-top: 23mm; }
.portada .pie { position: absolute; bottom: 10mm; left: 0; right: 0; text-align: center; font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif;
  font-weight: 400; font-size: 8.6pt; line-height: 1.65; color: #24344A; letter-spacing: 0.48em; padding-left: 0.48em; text-transform: uppercase; }
"""

doc = (f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Manual de usuario - Gestión de Entregables</title><style>{CSS}</style></head>"
       f"<body>{portada}{indice}{''.join(cuerpo)}</body></html>")
open(f"{BASE}/manual.html", "w", encoding="utf-8").write(doc)
print("ok", figura.n, "figuras;", len(secciones), "secciones")
