"""Genera manual.html (manual de usuario OPP-S) a partir de las capturas reales. Luego se imprime a PDF con Edge."""
import html
import os

from PIL import Image

BASE = "D:/ClaudeTemp/OPPS-final/manual"
CAP = f"{BASE}/capturas"
IMG = f"{BASE}/img"
os.makedirs(IMG, exist_ok=True)

# ---------- imágenes (JPEG livianos) ----------
tam = {}


# Alto útil de las capturas de inicio (debajo de la tarjeta solo hay espacio vacío).
RECORTE = {"ini_11_inicio_nuevo_proyecto": 400, "ini_13_inicio_pendiente_aprobacion": 400, "opps_02_inicio_asignar": 380,
           "opps_05_inicio_en_revision": 380, "opps_18_inicio_listo_finalizar": 380, "opps_21_inicio_rechazados": 380,
           "opps_27_inicio_posterior_rechazo": 380, "sim_02_grupo_estandar": 640, "sim_03_grupo_nuevo": 470,
           "sim_04_grupo_creado": 500}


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
    """Imagen con marcadores numerados y pie de figura. (x, y) = inicio del elemento en píxeles de la captura;
    el marcador se dibuja justo a su izquierda para no tapar el texto."""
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


AMAR, AZUL, TEAL, ROJO, VERDE = "#BF9000", "#2F6FBF", "#0F7B76", "#B00000", "#3E7D1E"
E_PEND = estado("Pendiente por asignar especialista", AMAR)
E_REV = estado("En revisión", AZUL)
E_APROB = estado("Pendiente aprobación", TEAL)
E_RECH = estado("Comentarios rechazados", ROJO)
E_POST = estado("Pendiente de aprobación posterior a rechazo", TEAL)
E_COMP = estado("Completado", VERDE)

secciones = []  # (id, titulo, nivel)


def h(nivel, id_, titulo, salto=False):
    secciones.append((id_, titulo, nivel))
    clase = " class='salto'" if salto else ""
    return f"<h{nivel} id='{id_}'{clase}>{html.escape(titulo)}</h{nivel}>"


# ====================================================================================================
cuerpo = []
A = cuerpo.append

# ---------- 1. Introducción ----------
A(h(1, "intro", "1. Introducción", salto=True))
A(h(2, "intro-proposito", "1.1 Propósito de la aplicación"))
A("<p>OPP-S es la aplicación que se utiliza para gestionar la revisión de plantas arquitectónicas entre la sección "
  "<b>INI</b> (quien registra la planta y aprueba el resultado) y la sección <b>OPPS</b> (quien revisa la planta, "
  "marca sobre los planos los elementos de seguridad y emite sus comentarios). Toda la información se guarda en "
  "SharePoint (sitio OPPS) y cada cambio de estado queda registrado en la trazabilidad del proyecto y se notifica "
  "por correo electrónico a las personas involucradas.</p>")
A("<p>Este manual está dividido por tipo de usuario y por pantalla. La <b>Parte A</b> describe el uso de la aplicación "
  "para el personal de <b>INI</b> y la <b>Parte B</b> para el personal de <b>OPPS</b> (supervisor y especialista). "
  "Cada pantalla tiene su propio apartado; el botón <b>Tutorial</b> de la aplicación abre este documento directamente "
  "en el apartado que corresponde a la pantalla y al rol del usuario.</p>")
A("<p>Todas las imágenes de este manual son capturas reales de la aplicación, tomadas durante un ciclo completo de "
  "revisión de un proyecto de ejemplo (<i>Planta ejemplo manual</i>) con un usuario INI y un usuario OPPS.</p>")

A(h(2, "intro-roles", "1.2 Roles de usuario"))
A("<table class='tabla'><tr><th>Rol</th><th>Quién es</th><th>Qué hace en OPP-S</th></tr>"
  "<tr><td><b>Encargado INI</b></td><td>Personal de INI responsable de la planta.</td><td>Crea el proyecto con sus documentos, "
  "aprueba o rechaza cada edición realizada por OPPS, indica el motivo de los rechazos y consolida la documentación final.</td></tr>"
  "<tr><td><b>Supervisor OPPS</b></td><td>Persona de OPPS elegida al crear el proyecto.</td><td>Recibe la planta, asigna al especialista "
  "que hará la revisión (si INI no lo eligió al crear el proyecto) y da seguimiento al proyecto.</td></tr>"
  "<tr><td><b>Especialista OPPS</b></td><td>Persona de OPPS elegida por INI al crear el proyecto (opcional) o asignada después por el supervisor.</td><td>Edita las imágenes y páginas PDF "
  "(símbolos, formas, textos), escribe el comentario de cada edición, finaliza la revisión y corrige lo rechazado.</td></tr>"
  "<tr><td><b>Administrador</b></td><td>Personal con sección <i>Admin</i> en la lista de encargados.</td><td>Además de su rol, puede "
  "ver los proyectos de cualquier persona con el selector <i>Ver proyectos de... (Admin)</i> de la pantalla de inicio.</td></tr></table>")
A(nota("La aplicación reconoce el rol automáticamente con el correo del usuario que inicia sesión, según la lista "
       "<i>OPPSencargados</i>. No es necesario elegir el rol."))
A("<p>Además, el personal de INI y de OPPS puede crear grupos y símbolos para el editor de imágenes desde la pantalla "
  "<b>Símbolos del editor</b> (apartado B9).</p>")

A(h(2, "intro-flujo", "1.3 Flujo del proceso y estados"))
A("<p>Un proyecto avanza por los siguientes estados. El color del estado es el mismo que se muestra en la tarjeta del "
  "proyecto en la pantalla de inicio.</p>")
A(f"""<div class='flujo'>
<div class='paso'><div class='actor ini'>INI</div>Crea el proyecto con sus documentos<div class='res'>{E_PEND}</div></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>OPPS · Supervisor</div>Asigna al especialista<div class='res'>{E_REV}</div></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>OPPS · Especialista</div>Edita imágenes / PDF y finaliza la revisión<div class='res'>{E_APROB}</div></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor ini'>INI</div>Aprueba todo y consolida<div class='res'>{E_COMP}</div></div>
</div>
<div class='flujo rechazo'>
<div class='paso'><div class='actor ini'>INI</div>Rechaza una o más ediciones (con motivo)<div class='res'>{E_RECH}</div></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor opps'>OPPS · Especialista</div>Corrige lo rechazado y reenvía<div class='res'>{E_POST}</div></div>
<div class='flecha'>➜</div>
<div class='paso'><div class='actor ini'>INI</div>Evalúa solo lo corregido: aprueba (consolida) o vuelve a rechazar</div>
</div>""")
A("<table class='tabla'><tr><th>Estado</th><th>Significado</th><th>Quién debe actuar</th></tr>"
  f"<tr><td>{E_PEND}</td><td>Proyecto recién creado, sin especialista.</td><td>Supervisor OPPS</td></tr>"
  f"<tr><td>{E_REV}</td><td>El especialista está revisando y editando los documentos.</td><td>Especialista OPPS</td></tr>"
  f"<tr><td>{E_APROB}</td><td>OPPS terminó; INI debe evaluar cada edición.</td><td>Encargado INI</td></tr>"
  f"<tr><td>{E_RECH}</td><td>INI rechazó al menos una edición.</td><td>Especialista OPPS</td></tr>"
  f"<tr><td>{E_POST}</td><td>OPPS reenvió lo corregido; INI evalúa de nuevo.</td><td>Encargado INI</td></tr>"
  f"<tr><td>{E_COMP}</td><td>Todo aprobado; la documentación final quedó consolidada.</td><td>Nadie (solo consulta)</td></tr></table>")
A(nota(f"Si el encargado INI elige al especialista al crear el proyecto, el proyecto pasa directamente a {E_REV} y el supervisor "
       "no tiene que asignarlo."))

A(h(2, "intro-acceso", "1.4 Acceso, botón Tutorial y notificaciones"))
A("<p>La aplicación se abre desde Power Apps con la cuenta institucional. En la esquina superior derecha de las pantallas de "
  f"Inicio, Creación de proyecto y Editor de imágenes está el botón {boton('ⓘ Tutorial')}, que abre este manual en la sección "
  "correspondiente.</p>")
A("<p><b>Correos.</b> Cada paso del proceso envía un correo a las personas involucradas (encargado INI, supervisor y "
  "especialista OPPS). Cuando en un paso se adjunta un informe, el informe viaja como archivo adjunto del correo.</p>")
A("<p><b>Días faltantes y recordatorios.</b> Todos los días, de forma automática, se actualizan los días que faltan para la fecha "
  "de vencimiento de cada proyecto activo. Cuando faltan 5 días o menos (o el proyecto ya venció), se envía un recordatorio con "
  "prioridad alta a quien tiene la acción pendiente. Los proyectos completados no generan recordatorios.</p>")

# ====================================================================================================
# PARTE A — INI
A("<div class='portadilla salto'><div class='etq ini'>PARTE A</div><h1 id='parte-a'>Usuario INI</h1>"
  "<p>Pantalla de inicio · Creación de proyectos · Aprobación y rechazo de comentarios · Consolidación · Trazabilidad</p></div>")
secciones.append(("parte-a", "PARTE A — Usuario INI", 0))

# A1 Inicio
A(h(1, "ini-inicio", "A1. Pantalla de inicio (INI)", salto=True))
A("<p>Es la primera pantalla que se ve al abrir la aplicación. Muestra una tarjeta por cada proyecto en el que el usuario "
  "participa (como encargado INI, supervisor o especialista OPPS). Por defecto se muestran todos los proyectos que "
  "<b>no</b> están completados, ordenados así: primero los nuevos y los que tienen comentarios rechazados, luego el resto "
  "según la fecha de vencimiento más próxima.</p>")
A(figura("ini_11_inicio_nuevo_proyecto", "Pantalla de inicio del encargado INI con un proyecto nuevo.",
         [(23, 131), (988, 131), (1283, 131), (1452, 131), (1660, 131), (1840, 131), (46, 329), (228, 211), (226, 338), (692, 206), (1096, 206), (1420, 240), (1420, 279)]))
A(leyenda([
    ("Resumen", "Saludo y contadores: plantas asignadas (no completadas), próximas a vencer (en los próximos 7 días) y vencidas."),
    ("Actualizar biblioteca OPP-S", "Vuelve a leer los datos de SharePoint. Úselo si otra persona acaba de hacer un cambio."),
    ("Crear nuevo proyecto", "Abre la pantalla de creación (apartado A2). Solo lo ve el personal INI."),
    ("Filtro de estado", "Muestra solo los proyectos del estado elegido. Para ver los completados elija <i>Completado</i>."),
    ("Filtro de año", "Año de creación del proyecto (para los completados, si no se elige, se usa el año actual)."),
    ("Tutorial", "Abre este manual en la sección de la pantalla de inicio."),
    ("Ver en SharePoint", "Abre el registro del proyecto en la lista de SharePoint."),
    ("Datos del proyecto", "Nombre del proyecto (nombre + tipo + fecha y hora de creación), tipo de diseño y descripción."),
    ("Aviso", "Mensaje de atención: sin especialista asignado, cantidad de comentarios realizados o comentarios rechazados."),
    ("Responsables", "Supervisor OPPS, especialista OPPS y encargado INI."),
    ("Fechas", "Recibido por OPPS, devuelto a INI, vencimiento, creación y días faltantes con su barra de avance."),
    ("Estado", "Estado actual con su color (ver 1.3)."),
    ("Acciones", "Botones disponibles según el estado y el rol (ver tabla siguiente)."),
]))
A("<p><b>Acciones disponibles para INI en la tarjeta:</b></p>")
A("<table class='tabla'><tr><th>Botón</th><th>Cuándo aparece</th><th>Qué hace</th></tr>"
  f"<tr><td>{boton('Eliminar proyecto')}</td><td>{E_PEND} sin especialista ni comentarios.</td><td>Pide confirmación y envía el proyecto y su carpeta a la papelera de reciclaje de SharePoint.</td></tr>"
  f"<tr><td>{boton('Aprobar / rechazar')}</td><td>{E_APROB} o {E_POST}.</td><td>Abre el panel de evaluación de comentarios (apartado A3).</td></tr>"
  f"<tr><td>{boton('Ver comentarios')}</td><td>Cuando el proyecto tiene comentarios.</td><td>Muestra las ediciones de OPPS con su comentario, informes y resultado (solo lectura).</td></tr>"
  f"<tr><td>{boton('Ver consolidado')}</td><td>{E_COMP}.</td><td>Abre el documento consolidado final (PDF).</td></tr>"
  f"<tr><td>{boton('Ver adjuntos')}</td><td>Siempre.</td><td>Muestra los archivos del proyecto (imágenes y PDF) y permite abrirlos con {boton('Ver')}.</td></tr>"
  f"<tr><td>{boton('Ver trazabilidad')}</td><td>Siempre.</td><td>Abre el historial de cambios de estado (apartado A4).</td></tr></table>")
A(f"<p>En la barra superior también está {boton('Símbolos del editor')}, que abre la pantalla para crear grupos y símbolos del "
  "editor de imágenes (apartado B9).</p>")
A(figura("ini_12_eliminar_confirmar", "Confirmación antes de eliminar un proyecto nuevo. Pulse <b>Cancelar</b> si no desea eliminarlo.", ancho=80))
A(figura("ini_03_adjuntos", "Ventana <b>Archivos Adjuntos</b>: el filtro superior permite ver solo imágenes o solo PDF; <b>Ver</b> abre el archivo. "
         "El botón <b>Editar</b> solo está disponible para OPPS.", ancho=85))
A(figura("ini_24_inicio_completado", "Proyectos completados (filtro <i>Completado</i>): disponen de <b>Ver consolidado</b>, <b>Ver comentarios</b>, "
         "<b>Ver adjuntos</b> y <b>Ver trazabilidad</b>.", ancho=85))

# A2 Crear
A(h(1, "ini-crear", "A2. Crear un nuevo proyecto (INI)", salto=True))
A(f"<p>Desde la pantalla de inicio pulse {boton('Crear nuevo proyecto')}. El registro se hace en dos pasos: primero se "
  "elige al supervisor de OPPS (y, si ya se sabe, al especialista) y luego se completan los datos de la planta con sus documentos.</p>")
A(h(2, "ini-crear-sup", "Paso 1. Supervisor y especialista encargados"))
A(pasos([
    "En la ventana <b>1. Supervisor y especialista encargados</b>, escriba en el primer buscador parte del usuario o del nombre del "
    "supervisor de OPPS (directorio de Office 365) y elíjalo de la lista. La sección queda en <b>OPPS</b>.",
    "Si ya sabe quién hará la revisión, elija también al <b>Especialista de OPPS (opcional)</b> en el segundo buscador. Si lo deja vacío, "
    "el supervisor lo asignará después (apartado B2).",
    f"Verifique los correos que se muestran debajo y pulse {boton('Crear encargado')}. Si las personas aún no están registradas como "
    "encargadas, la aplicación las agrega; luego se muestra el formulario.",
]))
A("<div class='dos'>" + figura("ini_05b_crear_sup_esp", "Ventana para elegir al supervisor y, si se desea, al especialista.") +
  figura("ini_06b_crear_sup_esp_elegido", "Supervisor y especialista elegidos, listos para continuar.") + "</div>")
A(h(2, "ini-crear-form", "Paso 2. Datos de la planta y documentos"))
A(figura("ini_08_crear_formulario_lleno", "Formulario de creación completo, con la vista previa de los documentos.",
         [(26, 134), (1468, 134), (1596, 134), (1834, 134), (26, 253), (26, 346), (26, 485), (26, 578), (26, 671), (26, 764), (484, 764), (966, 206), (966, 726)]))
A(leyenda([
    ("Volver", "Regresa a la pantalla de inicio sin guardar."),
    ("Limpiar", "Vacía el formulario."),
    ("Crear planta", "Valida los datos y crea el proyecto."),
    ("Tutorial", "Abre este apartado del manual."),
    ("Nombre", "Nombre de la planta arquitectónica (obligatorio)."),
    ("Descripción", "Descripción breve (obligatoria)."),
    ("Tipo de diseño", "Diseño conceptual, Diseño final ACP o Diseño final contratista (obligatorio)."),
    ("Supervisor OPPS", "Se completa con el supervisor elegido en el paso 1; puede cambiarse. Si eligió especialista, a su lado aparece "
                        "<i>Especialista por parte de OPPS (opcional)</i>, que también puede cambiarse o quitarse con la X."),
    ("Encargado INI", "Se completa con el usuario actual; puede cambiarse."),
    ("Fecha de vencimiento", "Entre 5 y 21 días a partir de hoy (máximo 3 semanas). Debajo se indica el rango permitido."),
    ("Días faltantes", "Se calculan solos al elegir la fecha."),
    ("Vista previa", "Muestra las imágenes adjuntas y un ícono para los PDF."),
    ("Archivos adjuntos", "Pulse <i>Adjunte un documento</i> para agregar imágenes (PNG, JPG, SVG) y/o PDF. Es obligatorio al menos uno."),
]))
A(pasos([
    "Complete todos los campos y adjunte los documentos de la planta.",
    f"Pulse {boton('Crear planta')}. Mientras se guarda aparece el mensaje <i>Guardando su registro…</i>, que indica a quién se notificará.",
    f"Al terminar, la ventana <b>1.1 Registrar un nuevo registro</b> permite {boton('Crear nuevo')} (otro proyecto) o "
    f"{boton('Volver a la vista general')}.",
    f"El proyecto aparece en la pantalla de inicio con el estado {E_PEND} y el supervisor OPPS recibe un correo. Si eligió especialista, "
    f"al terminar de subir los documentos el proyecto queda asignado: pasa a {E_REV} y el supervisor, el especialista y el encargado INI "
    "reciben el correo de asignación.",
]))
A("<div class='dos'>" + figura("ini_09_crear_guardando", "Guardando el registro.") + figura("ini_10_crear_listo", "Proyecto creado.") + "</div>")
A(nota("Si falta un campo obligatorio o la fecha está fuera del rango de 5 a 21 días, la aplicación muestra un mensaje en la parte "
       "superior y no crea el proyecto.", "imp"))

# A3 Aprobar / rechazar
A(h(1, "ini-aprobar", "A3. Aprobar o rechazar los comentarios de OPPS (INI)", salto=True))
A(f"<p>Cuando OPPS finaliza su revisión, el proyecto pasa a {E_APROB} y el encargado INI recibe un correo. En la tarjeta del "
  f"proyecto aparece {boton('Aprobar / rechazar')}.</p>")
A(figura("ini_13_inicio_pendiente_aprobacion", "Proyecto pendiente de aprobación en la pantalla de inicio de INI.", ancho=85))
A(figura("ini_15_aprobar_rechazar_elegido", "Panel <b>Comentarios Adjuntos</b>: una edición aprobada y otra rechazada.",
         [(546, 305), (446, 500), (446, 650), (446, 711), (690, 708), (1110, 203), (1430, 203)]))
A(leyenda([
    ("Edición de OPPS", "Miniatura y nombre del archivo editado (SVG). Haga clic en la miniatura para abrirlo."),
    ("Comentario e informes", "Comentario escrito por el especialista y enlaces a los informes adjuntos."),
    ("Resultado", "Pendiente de evaluación, Aprobado o Rechazado, según lo elegido."),
    ("Aprobar / Rechazar", "Selector para evaluar esta edición."),
    ("Ver", "Abre el archivo editado."),
    ("Notificar observaciones / Consolidar documentaciones", "Si hay al menos un rechazo dice <i>Notificar observaciones</i>; si todo está aprobado dice <i>Consolidar documentaciones</i>."),
    ("Cerrar", "Cierra el panel sin guardar."),
]))
A(h(2, "ini-rechazo", "Rechazar con motivo"))
A(pasos([
    "Elija <b>Aprobar</b> o <b>Rechazar</b> en cada edición (todas deben tener una opción).",
    f"Pulse {boton('Notificar observaciones')}. Se abre la ventana del mismo nombre.",
    "Para cada imagen rechazada escriba el <b>motivo del rechazo</b> y pulse " + boton("Guardar motivo") +
    " (o <i>Guardar y siguiente</i> si hay varias). El contador de la derecha indica cuántos motivos faltan.",
    "Si lo desea, adjunte un <b>Informe de revisión (opcional)</b>; se guardará con los comentarios y se enviará por correo.",
    f"Cuando todos los motivos estén completos, pulse {boton('Enviar y guardar')}. El proyecto pasa a {E_RECH} y OPPS recibe un correo con el detalle.",
]))
A(figura("ini_17_motivo_escrito", "Ventana <b>Notificar observaciones</b> con el motivo escrito.",
         [(465, 449), (550, 570), (768, 600), (455, 719), (1208, 719)]))
A(leyenda([
    ("Informe de revisión (opcional)", "Archivo que acompaña a la evaluación."),
    ("Imagen rechazada", "Edición a la que corresponde el motivo (clic para verla)."),
    ("Motivo del rechazo", "Explique qué debe corregir OPPS."),
    ("Guardar motivo", "Guarda el motivo de la imagen mostrada y pasa a la siguiente."),
    ("Contador", "Imágenes rechazadas y motivos pendientes."),
]))
A(figura("ini_18_motivos_completos", "Todos los motivos completos: ya se puede pulsar <b>Enviar y guardar</b>.", ancho=80))
A(h(2, "ini-reevaluar", "Evaluar lo corregido"))
A(f"<p>Cuando OPPS corrige y reenvía, el proyecto queda en {E_POST}. Al abrir {boton('Aprobar / rechazar')} solo se evalúan las "
  "ediciones que no fueron aprobadas antes; las ya aprobadas se muestran como <i>Aprobado en revisión anterior</i> y quedan bloqueadas.</p>")
A("<div class='dos'>" + figura("ini_21_reevaluar", "Reevaluación: solo la edición corregida está pendiente.") +
  figura("ini_22_aprobar_todo", "Todo aprobado: aparece <b>Consolidar documentaciones</b>.") + "</div>")
A(h(2, "ini-consolidar", "Consolidar la documentación"))
A(pasos([
    f"Con todas las ediciones aprobadas pulse {boton('Consolidar documentaciones')}.",
    "Lea el aviso de <b>Consolidación y publicación automática de la documentación</b> y, si lo desea, adjunte un informe.",
    f"Pulse {boton('Enviar y guardar')}. La aplicación genera el documento consolidado en la biblioteca <i>OPPSadjuntosFinales</i>, "
    f"envía el correo final y el proyecto pasa a {E_COMP}.",
    f"Desde entonces la tarjeta muestra {boton('Ver consolidado')} para abrir el documento final.",
]))
A(figura("ini_23_consolidar_confirmar", "Ventana de consolidación y publicación automática.", ancho=85))

# A4 Trazabilidad
A(h(1, "ini-traza", "A4. Trazabilidad del proyecto (INI y OPPS)", salto=True))
A(f"<p>Desde la tarjeta del proyecto pulse {boton('Ver trazabilidad')}. Esta pantalla es igual para INI y OPPS y muestra cada "
  "cambio de estado con sus datos, informes, adjuntos y comentarios.</p>")
A(figura("ini_25_trazabilidad_rechazo", "Pantalla de trazabilidad con el registro <i>Comentarios rechazados</i> seleccionado.",
         [(24, 131), (172, 131), (1335, 131), (1583, 131), (1760, 131), (28, 196), (424, 199), (424, 715), (424, 812)]))
A(leyenda([
    ("Volver al inicio", "Regresa a la pantalla de inicio."),
    ("Resumen", "Proyecto, estado actual y cantidad de registros."),
    ("Filtro por estado", "Muestra solo los registros de un estado."),
    ("Filtro por fecha", "Muestra solo los registros de un día."),
    ("Limpiar filtros", "Quita los filtros."),
    ("Historial", "Cambios de estado (el más reciente arriba) con cantidad de adjuntos, comentarios y rechazados. Haga clic en uno para ver su detalle."),
    ("Detalle", "Datos del proyecto en ese momento, quién hizo el cambio y cuándo."),
    ("Informe(s) enviado(s) en este paso", "Informes adjuntados en ese paso (clic para abrir)."),
    ("Adjuntos guardados", "Ediciones (SVG) y documentos del paso, con su resultado y comentario. Clic para abrir."),
]))
A(figura("ini_26_trazabilidad_detalle_abajo", "Parte inferior del detalle: adjuntos guardados, comentarios y motivo del rechazo.", ancho=85))
A(nota("Cuando OPPS agrega un archivo durante la revisión (apartado B10), el historial muestra un registro <b>Adjunto agregado por OPPS</b> "
       "con quién lo agregó y cuándo; en <i>Adjuntos guardados</i> aparecen los archivos, con <i>_Adjuntado_OPPS</i> al final del nombre."))

# ====================================================================================================
# PARTE B — OPPS
A("<div class='portadilla salto'><div class='etq opps'>PARTE B</div><h1 id='parte-b'>Usuario OPPS</h1>"
  "<p>Pantalla de inicio · Asignación de especialista · Editor de imágenes · Visor y editor de PDF · Finalizar revisión · "
  "Corrección de rechazados · Trazabilidad · Símbolos del editor · Agregar adjunto</p></div>")
secciones.append(("parte-b", "PARTE B — Usuario OPPS", 0))

# B1 Inicio
A(h(1, "opps-inicio", "B1. Pantalla de inicio (OPPS)", salto=True))
A("<p>La pantalla de inicio de OPPS tiene los mismos elementos que la de INI (ver la descripción detallada en el apartado A1), "
  "excepto el botón <i>Crear nuevo proyecto</i>, que solo usa INI. Las acciones de la tarjeta cambian según el estado:</p>")
A("<table class='tabla'><tr><th>Estado</th><th>Botones de OPPS</th><th>Apartado</th></tr>"
  f"<tr><td>{E_PEND}</td><td>{boton('Asignar especialista')}</td><td>B2</td></tr>"
  f"<tr><td>{E_REV}</td><td>{boton('Finalizar revisión')} {boton('Ver comentarios')} {boton('Editar adjuntos')}</td><td>B3 a B6, B10</td></tr>"
  f"<tr><td>{E_APROB}</td><td>{boton('Ver comentarios')} {boton('Ver adjuntos')} (espera la evaluación de INI)</td><td>—</td></tr>"
  f"<tr><td>{E_RECH}</td><td>{boton('Corregir rechazados')} {boton('Reenviar a aprobación')} {boton('Editar adjuntos')}</td><td>B7, B10</td></tr>"
  f"<tr><td>{E_POST}</td><td>{boton('Ver comentarios')} {boton('Ver adjuntos')} (espera la evaluación de INI)</td><td>—</td></tr>"
  f"<tr><td>{E_COMP}</td><td>{boton('Ver consolidado')} {boton('Ver comentarios')}</td><td>—</td></tr></table>")
A(f"<p>En todos los estados están disponibles {boton('Ver en SharePoint')} y {boton('Ver trazabilidad')} (apartado A4). En la barra superior, "
  f"los usuarios de OPPS (igual que los de INI) tienen además {boton('Símbolos del editor')}, que abre la pantalla para crear grupos y "
  "símbolos del editor de imágenes (apartado B9).</p>")
A(figura("opps_29_inicio_boton_simbolos", "Botón <b>Símbolos del editor</b> en la barra de la pantalla de inicio de OPPS.", [(234, 37)], ancho=60))
A(figura("opps_02_inicio_asignar", "Inicio del supervisor OPPS con un proyecto nuevo (filtro <i>Pendiente por asignar especialista</i>).",
         [(1306, 276)], ancho=90))
A(figura("opps_05_inicio_en_revision", "Proyecto <i>En revisión</i>: <b>Finalizar revisión</b> está deshabilitado hasta que exista al menos una edición guardada.",
         [(1306, 276), (1306, 316)], ancho=90))
A(nota("Los proyectos completados no se muestran por defecto: elija <i>Completado</i> en el filtro de estado (y el año si lo necesita)."))

# B2 Asignar
A(h(1, "opps-asignar", "B2. Asignar especialista (Supervisor OPPS)", salto=True))
A(pasos([
    f"En la tarjeta del proyecto {E_PEND} pulse {boton('Asignar especialista')}.",
    "En la ventana <b>Especialista encargado por parte de OPPS</b>, escriba el usuario o nombre del especialista y elíjalo de la lista.",
    f"Verifique el correo mostrado y pulse {boton('Crear encargado')}.",
    f"El proyecto pasa a {E_REV}, se registra la fecha <i>Recibido OPP-S</i> y el especialista recibe un correo.",
]))
A("<div class='dos'>" + figura("opps_03_asignar_popup", "Ventana para asignar al especialista.") +
  figura("opps_04_asignar_elegido", "Especialista elegido.") + "</div>")
A(nota(f"Si el encargado INI eligió al especialista al crear el proyecto, el proyecto ya llega {E_REV} con el especialista asignado "
       "y este paso no es necesario."))

# B3 Adjuntos
A(h(1, "opps-adjuntos", "B3. Editar adjuntos (Especialista OPPS)", salto=True))
A(f"<p>Con el proyecto {E_REV} (o {E_RECH}) pulse {boton('Editar adjuntos')}. Se abre la ventana <b>Archivos Adjuntos</b> con los "
  "documentos originales del proyecto.</p>")
A(pasos([
    "Use el filtro <i>Filtro por tipo de archivos</i> para ver solo <b>Imagen</b> o solo <b>PDF</b>.",
    f"{boton('Ver')} abre el archivo en una pestaña nueva.",
    f"{boton('Editar')} abre la imagen en el <b>Editor de imágenes</b> (apartado B4) o el PDF en el <b>Visor de PDF</b> (apartado B5).",
    f"{boton('Agregar adjunto')} agrega al proyecto un archivo PDF, JPG o PNG nuevo para revisarlo (apartado B10).",
]))
A("<div class='dos'>" + figura("adj_01_editar_adjuntos", "Adjuntos del proyecto en modo edición, con <b>Agregar adjunto</b>.") +
  figura("opps_13_adjuntos_filtro_pdf", "Filtro por tipo: solo PDF.") + "</div>")

# B4 Editor de imágenes
A(h(1, "opps-editor", "B4. Editor de imágenes (Especialista OPPS)", salto=True))
A("<p>El editor permite marcar sobre la imagen los elementos de seguridad (símbolos), dibujar formas y escribir textos. "
  "La imagen original no se modifica: el resultado se guarda como un archivo nuevo (SVG) junto con el comentario de la edición.</p>")
A(figura("opps_08_editor_anotado", "Editor de imágenes con símbolos, un rectángulo y un texto.",
         [(27, 123), (27, 335), (27, 646), (355, 125), (358, 731), (355, 779), (1420, 123), (1418, 370), (1420, 448), (1420, 699)]))
A(leyenda([
    ("Editadas en esta sesión", "Imágenes ya guardadas en esta sesión y listas para enviar. La papelera borra el registro para seguir "
                                "editando (ver <i>Guardar y enviar la edición</i>)."),
    ("2. Ajuste fino", "Lista de todas las formas de la imagen. Al elegir una se activa <i>Mover</i> y aparece la opción de eliminarla (papelera)."),
    ("Posición y tamaño", "Controles deslizantes de posición X/Y, ancho/alto, tamaño del símbolo (▼ ▲ de 5 en 5 px o escribiendo el valor y Enter) y rotación."),
    ("Lienzo", "Imagen de trabajo. Elija una herramienta o un símbolo y toque la imagen. Los círculos cian sirven para arrastrar la forma elegida."),
    ("Zoom y desplazamiento", "− / + / 100 % y flechas para mover la vista; el zoom llega hasta 1200 %. Solo cambia lo que se ve; "
                              "la imagen no se modifica."),
    ("Acciones", "<i>&lt; Pantalla de Inicio</i>, <i>Deshacer</i>, <i>Borrar todo</i>, <i>Fijar trazos</i>, <i>Guardar edición</i> y <i>Enviar a OPPSpdf</i>."),
    ("1. Herramientas de edición", "Rectángulo, Elipse, Línea, Flecha, Texto, Número, Recortar, Lápiz, Zoom (ver) y Mover."),
    ("Mensaje de ayuda", "Indica qué hacer a continuación (por ejemplo: <i>Primer punto fijado. Toca la esquina opuesta.</i>)."),
    ("Estilo", "Color, grosor de línea, opacidad y tamaño del texto y de la numeración."),
    ("Símbolos", "Símbolos de seguridad para colocar sobre la imagen, ordenados en carpetas (ver <i>Símbolos y leyenda</i>)."),
]))
A(h(2, "opps-editor-herr", "Herramientas"))
A("<table class='tabla'><tr><th>Herramienta</th><th>Cómo se usa</th></tr>"
  "<tr><td>Rectángulo / Elipse / Línea / Flecha</td><td>Toque el primer punto y luego la esquina o el punto opuesto.</td></tr>"
  "<tr><td>Texto</td><td>Escriba el texto en el cuadro que aparece arriba de las herramientas y toque la imagen donde desea colocarlo.</td></tr>"
  "<tr><td>Número</td><td>Coloca números consecutivos (1, 2, 3…) en cada toque.</td></tr>"
  "<tr><td>Recortar</td><td>Marca la zona de la imagen que se conservará.</td></tr>"
  "<tr><td>Lápiz</td><td>Dibujo libre. Al terminar pulse <i>Fijar trazos</i> para convertir el dibujo en una forma editable.</td></tr>"
  "<tr><td>Zoom (ver)</td><td>Amplía una zona para trabajar con más detalle (solo la vista).</td></tr>"
  "<tr><td>Mover</td><td>Toque una forma y luego el lugar al que desea llevarla, o arrastre los círculos cian.</td></tr></table>")
A(h(2, "opps-editor-sim", "Símbolos y leyenda"))
A(figura("ed_04_simbolos_colocados", "Carpetas de símbolos con un grupo abierto, tres símbolos colocados y su leyenda.",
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
  "cambiar su tamaño con los círculos cian.</p>")
A(nota("Debajo de la leyenda están los botones de <b>precisión</b> (20, 30 y 40 px), que definen el tamaño de la cuadrícula de toque: "
       "un valor menor permite ubicar los elementos con más exactitud. <i>Ver cuadrícula</i> dibuja esa cuadrícula sobre la imagen.", "tip"))
A(h(2, "opps-editor-guardar", "Guardar y enviar la edición"))
A(pasos([
    f"Cuando termine, pulse {boton('Guardar edición (0/1)')}. La imagen pasa a <b>Editadas en esta sesión</b> y el botón cambia a (1/1).",
    f"Pulse {boton('Enviar a OPPSpdf')}. Se abre la ventana <b>Confirmar la creación de una imagen</b>.",
    "Revise el destino y el nombre del archivo (sin extensión, sin puntos ni barras). Debajo se muestra el nombre final con el que se guardará.",
    "Escriba el <b>Comentario de edición</b> (lo que INI verá junto a la imagen) y, si corresponde, adjunte un <b>Informe (opcional)</b>.",
    f"Pulse {boton('Enviar')}. La aplicación guarda la edición en el repositorio y vuelve a la pantalla de inicio; la tarjeta indica la cantidad de comentarios realizados.",
]))
A(figura("opps_11_confirmar_envio_lleno", "Confirmación del envío con comentario e informe.",
         [(588, 180), (583, 253), (588, 293), (588, 330), (588, 628), (583, 682)]))
A(leyenda([
    ("Destino", "Carpeta del proyecto en el repositorio y nombre del archivo."),
    ("Nombre del archivo", "Puede cambiarlo (sin extensión)."),
    ("Se enviará como", "Nombre final del archivo SVG."),
    ("Comentario de edición", "Texto con formato que acompaña a la edición."),
    ("Informe (opcional)", "Archivo de informe de esta edición."),
    ("Cancelar / Enviar", "Cancelar vuelve al editor; Enviar guarda y notifica."),
]))
A(nota("Si intenta enviar dos veces la misma edición, la aplicación muestra un aviso y pide confirmar antes de agregarla de nuevo.", "imp"))
A("<p><b>Seguir editando después de guardar.</b> Si ya pulsó <i>Guardar edición</i> y quiere cambiar algo antes de enviar, pulse la "
  "papelera junto al nombre en <b>Editadas en esta sesión</b>. El registro se borra, las formas siguen en la imagen, <i>Guardar edición</i> "
  "vuelve a habilitarse y aparece el mensaje <i>Registro borrado. Puedes seguir editando y volver a guardar.</i></p>")
A(figura("ed_06_editadas_papelera", "Imagen guardada en <b>Editadas en esta sesión</b>, con su papelera.",
         [(28, 216), (1030, 782), (1205, 782)], ancho=85))
A(leyenda([
    ("Papelera", "Borra el registro guardado para seguir editando."),
    ("Guardar edición (1/1)", "Deshabilitado mientras la imagen ya está guardada."),
    ("Enviar a OPPSpdf", "Envía las imágenes guardadas."),
]))

# B5 PDF
A(h(1, "opps-pdf", "B5. Visor y editor de PDF (Especialista OPPS)", salto=True))
A(f"<p>Al pulsar {boton('Editar')} sobre un PDF se abre el <b>Visor de PDF</b>. Allí se busca la página que se desea marcar y se "
  "envía al editor de imágenes.</p>")
A(figura("opps_14_editor_pdf", "Visor de PDF.",
         [(24, 129), (278, 129), (760, 129), (1405, 129), (1606, 129), (346, 180), (24, 779), (150, 779)]))
A(leyenda([
    ("< pág Anterior", "Página anterior."),
    ("Búsqueda mediante texto", "Escriba un texto y use ▲ ▼ para ir a la coincidencia anterior o siguiente."),
    ("Página", "Escriba el número de página y presione Enter. A la derecha se muestra el total de páginas."),
    ("Zoom", "Acercar o alejar."),
    ("Siguiente pág >", "Página siguiente."),
    ("Visor", "Página actual del documento."),
    ("< Pantalla de Inicio", "Regresa a la pantalla de inicio."),
    ("Editar esta página (n)", "Convierte la página actual en imagen y la abre en el editor de imágenes (apartado B4)."),
]))
A(pasos([
    "Ubique la página y pulse <b>Editar esta página</b>. Espere a que la página se cargue en el editor.",
    "Marque la página con las herramientas y símbolos (apartado B4) y pulse <b>Guardar edición</b> y luego <b>Enviar a OPPSpdf</b>.",
    f"En la confirmación de un PDF aparece además {boton('Editar otra pág y enviar')}, que envía la página actual y regresa al visor para editar otra página del mismo documento. "
    f"{boton('Enviar')} envía y termina.",
]))
A("<div class='dos'>" + figura("opps_16_editor_pagina_pdf", "Página del PDF abierta en el editor.") +
  figura("opps_17_confirmar_envio_pdf", "Confirmación de una página PDF con <b>Editar otra pág y enviar</b>.", [(984, 682)]) + "</div>")

# B6 Finalizar
A(h(1, "opps-finalizar", "B6. Finalizar la revisión (Especialista OPPS)", salto=True))
A(pasos([
    f"Revise sus ediciones con {boton('Ver comentarios')}: muestra cada imagen editada con su comentario e informes.",
    f"Cuando todas las ediciones estén enviadas, pulse {boton('Finalizar revisión')} en la tarjeta del proyecto.",
    f"El proyecto pasa a {E_APROB}, se registra la fecha <i>Devuelto a INI</i> y se notifica por correo a todos los involucrados.",
]))
A(figura("opps_18_inicio_listo_finalizar", "Proyecto con dos comentarios realizados, listo para finalizar.", [(1306, 276)], ancho=90))
A(figura("opps_19_ver_comentarios", "<b>Ver comentarios</b> desde OPPS: cada edición queda <i>Pendiente de evaluación</i> hasta que INI la evalúe.", ancho=85))
A(nota("<b>Finalizar revisión</b> está deshabilitado mientras el proyecto no tenga al menos una edición (archivo SVG) guardada.", "imp"))

# B7 Corregir
A(h(1, "opps-corregir", "B7. Corregir comentarios rechazados y reenviar (Especialista OPPS)", salto=True))
A(f"<p>Si INI rechaza alguna edición, el proyecto pasa a {E_RECH} y OPPS recibe un correo con el motivo. La tarjeta muestra "
  f"{boton('Corregir rechazados')} y {boton('Reenviar a aprobación')}.</p>")
A(figura("opps_21_inicio_rechazados", "Proyecto con comentarios rechazados.", [(1306, 276), (1514, 276)], ancho=90))
A(pasos([
    f"Pulse {boton('Corregir rechazados')}. El panel muestra cada edición con su resultado; en las rechazadas se lee el <b>comentario de rechazo</b>.",
    f"En la edición rechazada pulse {boton('Modificar')}. Aparece la ventana <b>Reemplazo del adjunto seleccionado</b>; lea la advertencia y pulse {boton('Editar')}.",
    "El editor se abre con los elementos de la edición anterior ya cargados (puede moverlos, cambiarlos o eliminarlos desde <i>2. Ajuste fino</i>). Haga la corrección.",
    f"Pulse {boton('Guardar edición')}, luego {boton('Enviar a OPPSpdf')}, escriba el comentario de la corrección y pulse {boton('Enviar')}.",
    f"De vuelta en el inicio pulse {boton('Reenviar a aprobación')}. El proyecto pasa a {E_POST} e INI recibe un correo.",
]))
A("<div class='dos'>" + figura("opps_22_corregir_rechazados", "Panel con el motivo del rechazo y <b>Modificar</b>.") +
  figura("opps_23_reemplazo_popup", "Advertencia antes de editar el adjunto rechazado.") + "</div>")
A("<div class='dos'>" + figura("opps_24_correccion_editor", "Corrección en el editor: se agregó el teclado de alarma.") +
  figura("opps_27_inicio_posterior_rechazo", "Reenviado: pendiente de aprobación posterior a rechazo.") + "</div>")
A(nota("La edición rechazada se reemplaza por la nueva; esta acción no se puede revertir. Las ediciones aprobadas no necesitan cambios.", "imp"))

A(h(1, "opps-traza", "B8. Trazabilidad (OPPS)", salto=True))
A("<p>La pantalla de trazabilidad es la misma para OPPS e INI. Consulte el apartado <b>A4. Trazabilidad del proyecto</b>.</p>")
A(figura("opps_28_inicio_completados", "Vista de OPPS con el filtro <i>Completado</i>.", ancho=85))

# B9 Símbolos del editor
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

A(h(2, "opps-simbolos-oficial", "Crear un símbolo oficial (desde AutoCAD o SVG)"))
A(pasos([
    f"Pulse {boton('Nuevo símbolo oficial (SVG)')}, o {boton('Agregar símbolo oficial a este grupo')} desde un grupo.",
    "Escriba el <b>Nombre (leyenda)</b>: es el texto del panel del editor y de la leyenda de la imagen.",
    "Elija el <b>Grupo</b>.",
    "En <b>Archivo .dxf o .svg</b> pulse <i>Elegir el archivo .dxf o .svg</i> y busque el archivo: el <b>.dxf</b> exportado de AutoCAD "
    "(ver <i>Desde AutoCAD</i> más abajo) o un <b>.svg</b>. El código SVG aparece en el cuadro de abajo; con un .svg, a la derecha se ve "
    "además el archivo tal como viene. También puede pegar el código SVG en ese cuadro (ábralo con el Bloc de notas, copie todo y péguelo).",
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
A(h(2, "opps-simbolos-autocad", "Desde AutoCAD (.dxf)"))
A("<p>Los símbolos dibujados en AutoCAD se cargan directamente, sin programas adicionales. En AutoCAD se guarda solo el símbolo como "
  "<b>DXF</b> y OP-PS lo convierte en el dibujo del símbolo.</p>")
A(pasos([
    "En AutoCAD dibuje o abra el símbolo y use <b>Guardar como</b> (<i>Save As</i>). En <i>Tipo de archivo</i> (<i>Files of type</i>) elija "
    "<b>AutoCAD 2018 DXF (*.dxf)</b>.",
    "En ese mismo cuadro abra <b>Herramientas › Opciones</b> (<i>Tools › Options…</i>), pestaña <b>Opciones DXF</b> (<i>DXF Options</i>): deje "
    "<b>ASCII</b> y marque <b>Seleccionar objetos</b> (<i>Select objects</i>). Pulse Aceptar.",
    "Escriba el nombre (por ejemplo, <i>Luz estroboscopica.dxf</i>) y pulse <i>Guardar</i>. AutoCAD pide seleccionar objetos: seleccione "
    "solo el símbolo (sin rótulos, cotas ni marcos) y pulse Enter.",
    f"En OP-PS, en <i>Símbolos del editor</i>, pulse {boton('Nuevo símbolo oficial (SVG)')} (o <i>Agregar símbolo oficial a este grupo</i>), "
    "escriba el nombre y elija el grupo.",
    "En <b>Archivo .dxf o .svg</b> elija el <b>.dxf</b>. Aparece <i>Convirtiendo el dibujo de AutoCAD…</i>; en unos segundos (hasta un minuto) "
    "el código se llena solo y se muestra la vista previa.",
    f"Revise la vista previa, complete <i>¿Gira?</i> y el orden, y pulse {boton('Crear símbolo oficial')}. El símbolo aparece en la carpeta "
    "de su grupo la próxima vez que se abre el editor.",
]))
A("<p><b>Paso a paso en AutoCAD</b> (la interfaz de las capturas está en inglés; entre paréntesis, el nombre en inglés):</p>")
A(figura("cad_01_simbolo", "1. El símbolo dibujado en AutoCAD, en negro (ejemplo: luz estroboscópica, un cuadrado con un rayo con sombreado sólido).", ancho=72))
A("<div class='dos'>" + figura("cad_02a_tipo_dxf", "2. <b>Guardar como</b> (<i>Save As</i>): en <i>Tipo de archivo</i> (<i>Files of type</i>) elija <b>AutoCAD 2018 DXF (*.dxf)</b>.") +
  figura("cad_02_guardar_como", "Elija la carpeta y escriba el nombre del archivo.", [(208, 453), (208, 485)]) + "</div>")
A("<div class='dos'>" + figura("cad_02b_menu_tools", "3. <b>Herramientas › Opciones</b> (<i>Tools › Options…</i>).", [(612, 145)]) +
  figura("cad_03_opciones_dxf", "Pestaña <b>Opciones DXF</b> (<i>DXF Options</i>): <b>ASCII</b> y <b>Seleccionar objetos</b> (<i>Select objects</i>). Aceptar.",
         [(49, 105), (175, 111)]) + "</div>")
A(figura("cad_04b_linea", "4. Pulse <b>Guardar</b> (<i>Save</i>): AutoCAD pide <b>Seleccionar objetos</b> (<i>Select objects</i>) en la línea de comandos.",
         [(116, 341)], ancho=80))
A("<div class='dos'>" + figura("cad_05a_ventana", "5. Encierre el símbolo con una ventana de selección (dos clics, de izquierda a derecha).") +
  figura("cad_05_seleccionado", "El símbolo queda seleccionado (<i>3 found</i>). Pulse <b>Enter</b>: el DXF se guarda.", [(340, 877)]) + "</div>")
A("<p><b>En OP-PS</b> (pasos 4 a 6 de la lista anterior):</p>")
A(figura("dxf_02_resultado_arriba", "Símbolo oficial nuevo con el .dxf de AutoCAD: el código SVG se generó solo.",
         [(617, 333), (808, 417), (622, 496), (612, 652)]))
A(leyenda([
    ("Nombre (leyenda)", "Texto del panel del editor y de la leyenda."),
    ("Grupo", "Carpeta del editor donde aparecerá."),
    ("Archivo .dxf o .svg", "El archivo exportado de AutoCAD. La X lo quita para elegir otro."),
    ("Código SVG", "Lo llena OP-PS al convertir el .dxf; no hace falta tocarlo."),
]))
A(figura("dxf_03_vista_previa", "Vista previa del símbolo convertido desde AutoCAD, listo para crear.",
         [(612, 532), (865, 631), (617, 731), (612, 790)], ancho=90))
A(leyenda([
    ("Panel del editor", "Cómo se verá su fila en el panel de símbolos."),
    ("Sobre un plano", "El símbolo de 2 a 64 px sobre líneas de un plano."),
    ("Mensaje", "Confirma la conversión (o explica qué corregir) e indica lo que no se incluyó del dibujo."),
    ("Crear símbolo oficial", "Guarda el símbolo en la lista."),
]))
A("<table class='tabla' style='break-inside:avoid'><tr><th>Del dibujo de AutoCAD</th><th>Cómo queda en el símbolo</th></tr>"
  "<tr><td>Líneas, polilíneas (también con arcos), círculos, arcos, elipses y splines</td><td>Trazos negros con el grosor del editor. "
  "Las figuras cerradas (también las formadas por líneas que se tocan) quedan con el interior blanco, como los símbolos estándar.</td></tr>"
  "<tr><td>Sombreados sólidos y sólidos 2D</td><td>Relleno negro.</td></tr>"
  "<tr><td>Textos y textos de líneas múltiples</td><td>Letras negras (Arial, negrita), con su altura, giro y alineación.</td></tr>"
  "<tr><td>Bloques</td><td>Se dibujan con su posición, escala, giro y simetría, aunque estén anidados; también sus atributos visibles.</td></tr>"
  "<tr><td>Cotas, directrices, puntos, coberturas, sombreados de trama y objetos en capas apagadas o inmovilizadas</td><td>No se incluyen; "
  "el mensaje verde indica qué se dejó fuera.</td></tr></table>")
A(nota("Si aparece un mensaje en rojo: un DXF <i>binario</i> o de versión antigua (R12) se vuelve a guardar como <b>AutoCAD 2018 DXF</b> (ASCII); "
       "un dibujo <i>demasiado complejo</i> se simplifica en AutoCAD (menos curvas o textos, sin tramas); y un archivo de más de 4 MB indica que "
       "no se usó <i>Seleccionar objetos</i>.", "imp"))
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

# ====================================================================================================
indice = "<div class='indice salto'><h1 id='indice'>Contenido</h1><ul>"
for id_, t, n in secciones:
    if id_ == "indice":
        continue
    indice += f"<li class='n{n}'><a href='#{id_}'>{html.escape(t)}</a></li>"
indice += "</ul></div>"

portada = """<div class='portada'><img class='logo' src='img/logo_canal.png' alt='Canal de Panamá'><div class='bloque'><div class='titulo-p'>Manual de usuario para la revisión de plantas arquitectónicas OPP-S</div><div class='barra'></div><div class='version'>Versión 1.0</div></div><div class='pie'>Trabajo en equipo por la División INI<br>Noviembre de 2026</div></div>"""

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm;
  @bottom-left { content: "Manual de usuario OPP-S"; font: 8.5pt 'Segoe UI', Arial; color: #6b7785; }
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
.marca.chica { width: 18px; height: 18px; font-size: 9.5px; line-height: 18px; }
.marca.chica { position: static; transform: none; display: inline-block; }
table.leyenda { width: 100%; border-collapse: collapse; margin: 4px 0 10px; font-size: 9.4pt; break-inside: auto; }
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
.aviso { border-left: 4px solid #2F6FBF; background: #EEF4FB; padding: 7px 10px; margin: 10px 0; font-size: 9.6pt; break-inside: avoid; }
.aviso.imp { border-color: #B00000; background: #FCEDED; } .aviso.tip { border-color: #3E7D1E; background: #EEF6EA; }
.dos { display: flex; gap: 10px; } .dos figure { flex: 1; margin: 8px 0; }
.dos2 { display: flex; gap: 10px; align-items: flex-start; } .dos2 figure { margin: 8px 0; } .dos2 figure:first-child { flex: 0 0 32.5%; }
.dos2 figure:last-child { flex: 1; }
.flujo { display: flex; align-items: stretch; gap: 4px; margin: 10px 0 6px; break-inside: avoid; }
.flujo .paso { flex: 1; border: 1px solid #c9d3de; border-radius: 6px; padding: 6px; font-size: 8.8pt; text-align: center; background: #fafcfe; }
.flujo .flecha { align-self: center; color: #003e6b; font-size: 14pt; }
.flujo.rechazo .paso { background: #fff7f7; }
.actor { font-weight: 700; font-size: 8pt; color: #fff; border-radius: 3px; margin-bottom: 4px; padding: 1px 0; }
.actor.ini { background: #7a4a00; } .actor.opps { background: #003e6b; }
.res { margin-top: 5px; }
.portada { height: 255mm; display: flex; flex-direction: column; justify-content: center; padding: 0 10mm; position: relative; }
.portada .franja { position: absolute; top: 0; left: 0; right: 0; height: 18mm; background: #003e6b; }
.portada .titulo { font-size: 20pt; color: #4b5a6a; }
.portada .app { font-size: 54pt; font-weight: 800; color: #003e6b; line-height: 1.1; }
.portada .sub { font-size: 14pt; color: #1f2a37; margin: 6px 0 30px; }
.portada table.datos td { padding: 4px 14px 4px 0; font-size: 11pt; } .portada table.datos td:first-child { color: #6b7785; }
.indice ul { list-style: none; padding: 0; } .indice li { margin: 3px 0; } .indice li.n0 { margin-top: 12px; font-weight: 700; color: #003e6b; }
.indice li.n2 { padding-left: 18px; font-size: 9.6pt; } .indice a { color: #1f2a37; text-decoration: none; }
.portadilla { height: 240mm; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.portadilla h1 { border: none; font-size: 34pt; margin: 8px 0; }
.portadilla .etq { display: inline-block; margin: 0 auto; color: #fff; padding: 4px 16px; border-radius: 4px; font-weight: 700; letter-spacing: 2px; }
.etq.ini { background: #7a4a00; } .etq.opps { background: #003e6b; }
.portadilla p { text-align: center; color: #4b5a6a; font-size: 11.5pt; }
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

doc = (f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Manual de usuario OPP-S</title><style>{CSS}</style></head>"
       f"<body>{portada}{indice}{''.join(cuerpo)}</body></html>")
open(f"{BASE}/manual.html", "w", encoding="utf-8").write(doc)
print("ok", figura.n, "figuras;", len(secciones), "secciones")
