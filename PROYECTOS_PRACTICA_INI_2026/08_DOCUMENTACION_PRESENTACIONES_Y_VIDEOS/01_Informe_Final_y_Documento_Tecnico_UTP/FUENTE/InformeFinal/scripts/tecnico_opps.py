# -*- coding: utf-8 -*-
"""Documento técnico - Capítulo 5: solución OPP-S (versión final 20261201T160949Z)."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
C = []
a = C.append

a(("h1", "5. SUBPROYECTO 3: SOLUCIÓN OPP-S"))
a(("h2", "5.1 Visión general"))
a(("p", "OPP-S gestiona la revisión colaborativa de plantas arquitectónicas entre el equipo de diseño eléctrico y electrónico (identificado en la aplicación como sección «INI») y la Unidad de Sistemas de Protección y Evaluación de Riesgo (sección «OPPS»). El equipo de diseño registra la planta con sus planos, en imágenes o PDF, y una fecha de vencimiento. OPP-S asigna un especialista, que marca sobre los planos los dispositivos de seguridad de control de acceso, alarma y video con una simbología estándar y deja un comentario por imagen. El equipo de diseño aprueba o rechaza cada imagen con su motivo. Al cerrar, el sistema genera un documento consolidado o de rechazo en HTML, lo convierte a PDF, lo adjunta al proyecto y a la trazabilidad y lo envía por correo. Cada cambio de estado queda registrado con copias de los archivos y de los comentarios."))
a(("p", "La Tabla {tab+1} resume los componentes de la versión final."))
a(("tabla", "Componentes de la versión final de OPP-S", [3000, 5640], ["Componente", "Detalle"], [
    ["Aplicación de lienzo «OPP-S»", "Versión publicada el 1 de diciembre de 2026 a las 16:09 UTC; 6 pantallas y 537 controles; formato de tableta de 1366 × 768 píxeles; compartida con 6 usuarios."],
    ["Historial de versiones", "Al menos 234 versiones, de ellas al menos 163 publicadas, entre el 29 de septiembre y el 1 de diciembre de 2026."],
    ["Flujos de Power Automate", "17 flujos: 12 invocados desde la aplicación, 3 desencadenados por SharePoint y 2 programados a diario. Todos activos al 3 de diciembre de 2026."],
    ["SharePoint", "Sitio propio con 6 listas y 2 bibliotecas de la solución, más la biblioteca de documentos con la plantilla de Excel, el logotipo y el manual."],
    ["Scripts de Office", "CrearZipHtml (empaqueta HTML en ZIP) y DxfASvg (convierte dibujos DXF de AutoCAD a SVG), ejecutados por Power Automate sobre un libro de Excel."],
    ["Conectores", "SharePoint, Office 365 Users, Excel Online (Business), Adobe PDF Services y Mail; todos estándar (la aplicación no usa conectores premium)."],
    ["Manual de usuario", "PDF de 41 páginas y 62 figuras, enlazado desde las pantallas de la aplicación."],
], "Elaboración propia con base en el paquete de la aplicación, el inventario de flujos y el manual."))

# ------------------------------------------------------------------ 5.2 ARQUITECTURA
a(("h2", "5.2 Arquitectura"))
a(("p", "La solución sigue una arquitectura de tres capas sobre servicios administrados de Microsoft 365: presentación en Power Apps, orquestación en Power Automate y datos y documentos en SharePoint, complementada con servicios de procesamiento (scripts de Office y Adobe PDF Services) y de notificación (conector Mail). La Figura {fig+1} la representa."))
a(("fig", "Arquitectura de la solución OPP-S", FIG + "fig_arq_opps.png", 6.0, "Elaboración propia."))
a(("tabla", "Capas y componentes de la solución OPP-S", [2000, 2600, 4040], ["Capa", "Componentes", "Detalle"], [
    ["Presentación", "Power Apps, aplicación de lienzo", "6 pantallas; límite de 500 filas para consultas no delegables; motor Power Fx en modo clásico (`powerfxv1 = false`); carga no bloqueante del inicio; nombres de columna como identificadores; manejo de errores de fórmula activado; carga diferida de pantallas."],
    ["Conectores de la aplicación", "SharePoint, Power Automate y Office 365 Users", "Office 365 Users se usa para buscar personas del directorio al registrar supervisores y especialistas."],
    ["Orquestación", "Power Automate, 17 flujos", "Disparador «PowerApps (V2)» en los flujos invocados desde la aplicación; disparadores de SharePoint con sondeo de un minuto; recurrencias diarias a las 6:40 y 6:50 (hora de Panamá)."],
    ["Datos y documentos", "SharePoint", "Listas de proyectos, encargados, comentarios, trazabilidad y símbolos; bibliotecas de archivos de trabajo y de documentos finales."],
    ["Procesamiento", "Excel Online y scripts de Office", "Acción «Ejecutar script» sobre el libro `/Plantillas/OPPSzip.xlsx` del sitio."],
    ["Conversión de documentos", "Adobe PDF Services", "`ExportPDFToImage` (PDF a PNG por página, en ZIP) y `CreatePDFFromStaticHtml` (ZIP con HTML a PDF tamaño A4)."],
    ["Notificación", "Conector Mail (SendEmailV3)", "Desde el 23 de noviembre de 2026 reemplaza al conector de Outlook en todos los correos de la solución."],
], "Elaboración propia."))
a(("p", "Todos los flujos usan conexiones incrustadas (*Embedded*), es decir, las del propietario del flujo. La única excepción es la creación del elemento del proyecto en OPPScreateFolderProy, que usa una conexión del invocador (*Invoker*), de modo que el proyecto queda creado por la persona que usa la aplicación y su campo «Creado por» refleja al autor real; la vista de administración de la pantalla de inicio aprovecha ese dato. Como los archivos que suben los flujos quedan con el propietario del flujo como autor, la aplicación registra en la trazabilidad quién agregó cada adjunto."))
a(("p", "La aplicación escribe directamente, sin flujos, en cuatro listas: la decisión del equipo de diseño en OPPScomentarios, las altas y modificaciones de símbolos en OPPSsimbolos, el registro «Adjunto agregado por OPPS» en la lista de trazabilidad y, mediante un control oculto, el borrado de un archivo reemplazado. El resto de las escrituras, en particular las que involucran archivos, conversiones y correos, se delegan en los flujos."))

# ------------------------------------------------------------------ 5.3 ROLES Y ESTADOS
a(("h2", "5.3 Roles, estados y transiciones"))
a(("h3", "5.3.1 Roles"))
a(("p", "El rol se obtiene de la lista OPPSencargados, cuya columna `Seccion` admite los valores OPPS, INI y Admin. Una persona puede tener varias filas, por ejemplo OPPS y Admin, por lo que `App.OnStart` consulta cada rol por separado:"))
a(("codigo", """// App.OnStart (fragmento): un mismo correo puede tener varias filas, por eso cada rol se consulta por separado.
Set(varEsAdmin, !IsBlank(LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "Admin", ID)));
Set(varEsOPPS,  !IsBlank(LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "OPPS",  ID)));
Set(varEsINI,   !IsBlank(LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "INI",   ID)));"""))
a(("tabla", "Roles de usuario de OPP-S", [2200, 2600, 3840], ["Rol", "Cómo se identifica", "Qué hace en la aplicación"], [
    ["Encargado de diseño (INI)", "Fila con sección INI; en el proyecto, columna `Encargado_INI`.", "Crea el proyecto con supervisor y, opcionalmente, especialista; aprueba o rechaza cada edición con su motivo; consolida; elimina un proyecto suyo mientras sea nuevo; consulta la trazabilidad."],
    ["Supervisor de OPP-S", "Fila con sección OPPS; en el proyecto, `Supervisor_OPPS`.", "Recibe la planta y asigna al especialista."],
    ["Especialista de OPP-S", "Fila con sección OPPS; en el proyecto, `Encargado_OPPS`.", "Edita imágenes y páginas de PDF; agrega adjuntos durante la revisión; finaliza la revisión; corrige lo rechazado y lo reenvía."],
    ["Administrador", "Fila con sección Admin.", "Consulta los proyectos de cualquier persona o de todas; elimina proyectos nuevos; sus acciones de trabajo dependen de su unidad."],
    ["Sistema", "Conexiones del propietario de los flujos.", "Trazabilidad, conversión de PDF, consolidado, cálculo de días faltantes y avisos."],
], "Elaboración propia con base en el código de la aplicación."))
a(("p", "En la pantalla de inicio, un usuario ve un proyecto cuando su correo coincide con el del encargado de diseño o del supervisor, o está contenido en el del especialista. El administrador puede elegir una persona, cuyos proyectos ve en cualquiera de esos papeles o como creador, o la opción «(Todas las personas)». El siguiente fragmento corresponde al filtro de la galería principal:"))
a(("codigo", """// scrInicio.Gallery2.Items (fragmento del filtro por persona)
If(
    varEsAdmin && !IsBlank(varPersonaAdmin.Correo),
    varPersonaAdmin.Correo = "*" ||
    Lower('Supervisor_OPPS: Email'.Value) = varPersonaAdmin.Correo ||
    Lower('Encargado_OPPS: Email'.Value) = varPersonaAdmin.Correo ||
    Lower('Encargado_INI: Email'.Value) = varPersonaAdmin.Correo ||
    Lower('Created By'.Email) = varPersonaAdmin.Correo,
    Lower('Encargado_INI: Email'.Value) = Lower(User().Email) ||
    Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) ||
    Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)
) && If(IsBlank(Combobox2.Selected.Value), Estado.Value <> "Completado", Estado.Value = Combobox2.Selected.Value)"""))
a(("h3", "5.3.2 Estados y transiciones"))
a(("p", "La columna `Estado` de OPPSproyectos es de tipo elección con seis valores: Pendiente por asignar especialista, En revisión, Pendiente aprobación, Comentarios rechazados, Pendiente de aprobación posterior a rechazo y Completado. La Tabla {tab+1} detalla cada transición, el control de la aplicación que la inicia y el flujo que escribe el estado."))
a(("tabla", "Transiciones de estado de un proyecto OPP-S", [2300, 1700, 2200, 2440], ["Transición", "Quién", "Control y flujo", "Otros efectos"], [
    ["Alta → Pendiente por asignar especialista", "Encargado de diseño", "Botón Guardar de la pantalla de creación; OPPScreateFolderProy", "Crea el proyecto y su carpeta, sube los archivos (OPPSpreCreateMultiples) y envía el correo de nueva planta."],
    ["Pendiente por asignar especialista → En revisión", "Supervisor de OPP-S", "Asignar especialista; OPPScreateSupEncargados y OPPScreateEncargado", "Registra o actualiza al especialista, escribe `Encargado_OPPS` y envía el correo de encargado asignado."],
    ["Alta → En revisión (un solo paso)", "Encargado de diseño que elige especialista al crear", "Temporizador de la pantalla de creación; OPPScreateEncargado", "Ambos correos."],
    ["En revisión → Pendiente aprobación", "Especialista (requiere al menos un SVG editado)", "Finalizar revisión; OPPSfinalizarRevisión", "Fecha de devolución, informes de edición a la trazabilidad y correo de espera de aprobación."],
    ["Pendiente aprobación → Completado", "Encargado de diseño: todo aprobado", "Consolidar documentaciones y Enviar y guardar; OPPSguardadofinal", "Decisiones en OPPScomentarios, informe opcional, HTML consolidado y, después, OPPSconsolidadoPDF."],
    ["Pendiente aprobación → Comentarios rechazados", "Encargado de diseño: al menos un rechazo con motivo", "Notificar observaciones; OPPSguardadofinal", "HTML de rechazo y, después, OPPSconsolidadoPDF con los motivos."],
    ["Comentarios rechazados → Pendiente de aprobación posterior a rechazo", "Especialista", "Corregir rechazados, Editar (guarda encima) y Reenviar; OPPSfinalizarRevisión", "Informes de corrección a la trazabilidad y correo de reenvío."],
    ["Pendiente posterior a rechazo → Completado o Comentarios rechazados", "Encargado de diseño; evalúa solo lo no aprobado", "Igual que la primera evaluación", "Igual que la primera evaluación."],
    ["Pendiente por asignar especialista → eliminado", "Encargado del proyecto o administrador; solo sin especialista ni comentarios", "Eliminar proyecto con confirmación; OPPSeliminarProyecto", "Envía a la papelera el proyecto, sus carpetas y sus archivos."],
    ["Cualquier cambio de estado", "Sistema", "OPPStrazabilidad (sondeo de un minuto)", "Crea un registro de trazabilidad con copias de los archivos."],
], "Elaboración propia con base en el código de la aplicación y las definiciones de los flujos."))
a(("p", "Las acciones que ve cada usuario en una tarjeta se calculan en una etiqueta oculta que arma un código de la forma «acción1|acción2» a partir de la unidad del usuario, el estado y la existencia de comentarios: `ASIGNAR`, `FINALIZAR|COMENTARIOS`, `COMENTARIOS|FINALIZAR`, `COMENTARIOS|` o `CONSOLIDADO|COMENTARIOS`. Los botones de la tarjeta leen ese código, lo que centraliza la regla de negocio en un solo lugar."))

# ------------------------------------------------------------------ 5.4 MODELO DE DATOS
a(("h2", "5.4 Modelo de datos"))
a(("p", "El modelo de datos se implementó con listas y bibliotecas de SharePoint {cite:MS_SPLists}, relacionadas mediante columnas de búsqueda, conforme a los principios del modelo entidad-relación {cite:Chen76,Elmasri16}. La Figura {fig+1} presenta el diagrama y las tablas siguientes describen las columnas propias de cada lista; se omiten las columnas de sistema (ID, Created, Modified, Author y Editor)."))
a(("fig", "Modelo entidad-relación de la solución OPP-S", FIG + "tec_er_opps.png", 6.3, "Elaboración propia."))
a(("tabla", "Listas y bibliotecas de la solución OPP-S", [2400, 1300, 4940], ["Lista o biblioteca", "Tipo", "Uso"], [
    ["OPPSproyectos", "Lista", "Proyecto o planta arquitectónica; lista central del proceso."],
    ["OPPSencargados", "Lista", "Directorio de participantes y su sección o rol."],
    ["OPPScomentarios", "Lista", "Comentario de cada imagen editada y decisión del equipo de diseño; sus adjuntos son los informes."],
    ["OPPSrepositorio", "Biblioteca", "Archivos de trabajo por proyecto: originales, páginas PNG de los PDF y SVG editados."],
    ["OPPSadjuntosFinales", "Biblioteca", "Imágenes finales y documentos consolidado o de rechazo en HTML y PDF."],
    ["OPP-S trazabilidad", "Lista", "Un registro por cambio de estado, con copias de los archivos como adjuntos."],
    ["OPPSsimbolos", "Lista", "Catálogo de símbolos genéricos, grupos y símbolos oficiales (desde el 24 de noviembre de 2026)."],
    ["Documents", "Biblioteca", "Plantilla de Excel de los scripts, logotipo del informe y manual de usuario."],
], "Elaboración propia."))
a(("tabla", "Columnas de la lista OPPSproyectos", [2400, 2000, 4240], ["Columna", "Tipo", "Propósito"], [
    ["No", "Texto", "Identificador legible: `<Nombre>_<Tipo de diseño>_<dd_MM_yyyy_HH_mm>` (hora de Panamá)."],
    ["Descripcion", "Texto", "Descripción breve."],
    ["Recibido_OPPS / Devuelto_OPPS", "Fecha", "Recepción (día de creación) y devolución de OPP-S al equipo de diseño."],
    ["Supervisor_OPPS, Encargado_OPPS, Encargado_INI", "Búsqueda → OPPSencargados", "Responsables; proyectan el correo de cada persona."],
    ["Seguimiento", "Texto", "«Entregado al Supervisor en OPPS.» al crear."],
    ["Estado", "Elección", "Seis valores del ciclo de vida."],
    ["Fecha_vencimiento", "Fecha", "Entre 5 y 21 días desde la creación."],
    ["Dias_Faltantes", "Texto", "Días hasta el vencimiento, actualizados por los flujos diarios."],
    ["ConceptualFinal", "Elección", "Diseño conceptual, Diseño final ACP o Diseño final contratista."],
    ["Comentarios", "Búsqueda múltiple → OPPScomentarios", "Comentarios del proyecto; la amplía el flujo de guardado de ediciones."],
    ["ComentariosAprobadosRechazados", "Elección", "Leída por la pantalla de inicio para el aviso de rechazos (ver 5.13)."],
    ["Adjuntos", "Adjuntos del elemento", "Documento final e informes de edición, corrección y revisión."],
], "Elaboración propia con base en el esquema de SharePoint."))
a(("tabla", "Columnas de las listas OPPSencargados, OPPScomentarios y OPPSsimbolos", [2400, 2000, 4240], ["Lista y columna", "Tipo", "Propósito"], [
    ["OPPSencargados.Encargado", "Persona", "La persona registrada."],
    ["OPPSencargados.Seccion", "Elección: OPPS, INI, Admin", "Rol."],
    ["OPPSencargados.Email", "Texto", "Correo en minúsculas; clave de búsqueda del rol en la aplicación y en los flujos."],
    ["OPPScomentarios.Comentario", "Varias líneas (HTML)", "Comentario de la edición."],
    ["OPPScomentarios.CreadorComentario / UnidadComentario", "Persona / Elección", "Autor y su unidad (OPPS o INI)."],
    ["OPPScomentarios.AprobadoRechazado", "Elección: Aprobar, Rechazar", "Decisión del equipo de diseño."],
    ["OPPScomentarios.ComentarioRechazado", "Varias líneas", "Motivo del rechazo."],
    ["OPPScomentarios.EstadoAnterior", "Texto", "Decisión de la ronda anterior, para evaluar solo lo no aprobado."],
    ["OPPSsimbolos.Title / Codigo", "Texto", "Nombre (texto de la leyenda) y código que guarda el editor."],
    ["OPPSsimbolos.Forma, Color, ColorLetra, Letra", "Texto", "Dibujo de un símbolo genérico: ocho formas, color `#RRGGBB` y una o dos letras."],
    ["OPPSsimbolos.Orden / Estado", "Número / Texto", "Orden en el editor; Activo, Inactivo o Reemplazado."],
    ["OPPSsimbolos.Clase / Grupo", "Texto", "Grupo u oficial; grupo al que pertenece."],
    ["OPPSsimbolos.Dibujo / Gira", "Varias líneas / Texto", "Plantilla SVG de 100 × 100 del símbolo oficial; si admite rotación."],
], "Elaboración propia con base en el esquema de SharePoint."))
a(("tabla", "Columnas de las bibliotecas y de la lista de trazabilidad", [2400, 2000, 4240], ["Biblioteca o lista y columna", "Tipo", "Propósito"], [
    ["OPPSrepositorio.ProyID", "Búsqueda → OPPSproyectos", "Proyecto del archivo; clave de filtrado delegable (`ProyID.Id`)."],
    ["OPPSrepositorio.editcreate / ImgPDF", "Texto", "`create` o `editado`; `IMG` o `PDF`."],
    ["OPPSrepositorio.NameFilter", "Texto", "Ruta normalizada de cada página PNG de un PDF."],
    ["OPPSrepositorio.ComentariosImagen", "Búsqueda → OPPScomentarios", "Comentario asociado a la edición."],
    ["OPPSrepositorio.AdjuntosPreliminar", "Elección: Creado, Pendiente", "«Pendiente» al subir un PDF; dispara su conversión a imágenes."],
    ["OPPSadjuntosFinales.ProyectoId y responsables", "Búsquedas", "Proyecto y personas del documento final."],
    ["OPP-S trazabilidad.ProyectoID", "Número", "Proyecto (relación lógica)."],
    ["OPP-S trazabilidad: copia del proyecto", "Texto y fecha", "Descripción, seguimiento, estado, tipo, responsables, fechas y días faltantes al momento del cambio."],
    ["OPP-S trazabilidad.FechaCambio / FechaCambioTexto", "Fecha y hora / Texto", "Fecha del cambio; su versión de texto `yyyy-MM-dd` permite filtrar por fecha de forma delegable."],
    ["OPP-S trazabilidad.ModificadoPor / TipoAdjuntos", "Texto", "Autor del cambio; «Originales», «SVG editados» o «Adjuntados por OPPS»."],
    ["OPP-S trazabilidad.AdjuntosJSON", "Varias líneas", "Detalle de cada adjunto: nombre, ruta, extensión, tipo, identificadores de archivo y comentario, autor, unidad y decisión."],
    ["OPP-S trazabilidad.Comentarios / ComentariosRechazados", "Varias líneas (HTML)", "Comentarios al momento del cambio, con borde de color según la decisión."],
], "Elaboración propia con base en el esquema de SharePoint y las definiciones de los flujos."))
a(("p", "Las columnas `File name with extension`, `Full Path`, `Folder path` y `Name` de las bibliotecas no se pueden filtrar en el servidor; por eso la aplicación filtra los archivos por la búsqueda `ProyID.Id`, que sí es delegable {cite:MS_Delegation}, y compara la ruta en el dispositivo. La estructura de carpetas de OPPSrepositorio es una carpeta por proyecto con los archivos originales; por cada PDF, el ZIP de páginas que devuelve Adobe y una subcarpeta con las páginas PNG (`<base>_<n>.png`); y los SVG editados junto al archivo de origen, con un nombre que el usuario elige y que nunca puede repetirse, salvo al corregir un rechazado, caso en que se guarda encima del mismo archivo y SharePoint conserva su identificador. En OPPSadjuntosFinales, cada proyecto tiene una carpeta con la subcarpeta «Adjuntos finales» y los documentos `{No}_Consolidado_{fecha}.html` o `{No}_Rechazo_{fecha}.html`, junto a su versión PDF."))

# ------------------------------------------------------------------ 5.5 APLICACIÓN
a(("h2", "5.5 Aplicación de lienzo"))
a(("p", "La Tabla {tab+1} resume las pantallas de la versión final, con su tamaño en el código fuente y los flujos que invocan."))
a(("tabla", "Pantallas de la aplicación OPP-S", [2200, 1000, 2600, 2840], ["Pantalla", "Controles", "Tipos principales", "Flujos que invoca"], [
    ["scrInicio (inicio)", "146", "Galerías, combos, visores HTML, temporizadores, formulario", "OPPSfinalizarRevisión, OPPScreateSupEncargados, OPPScreateEncargado, OPPSinformeAdjunto, OPPSguardadofinal, OPPSeliminarProyecto, OPPSpreCreateMultiples"],
    ["srcCrear (creación)", "63", "Etiquetas, combos, formulario de adjuntos, selector de fecha, temporizador", "OPPScreateFolderProy, OPPScreateSupEncargados, OPPSpreCreateMultiples, OPPScreateEncargado"],
    ["scrEditorImagenFinal_2 (editor)", "141", "Galerías, deslizadores, temporizadores, lápiz, editor de texto enriquecido", "OPPSpdf, OPPSinformeAdjunto, OPPSgetImg"],
    ["scrEditorPdf (PDF)", "31", "Visor PDF, temporizadores, botones", "OPPSgetPdf"],
    ["scrTrazabilidad", "36", "Galerías, visores HTML, combo, selector de fecha", "—"],
    ["scrSimbolos (símbolos)", "120", "Galerías, cuadros de texto, formulario de adjuntos, temporizador", "OPPSdxfASvg"],
], "Elaboración propia con base en el código fuente de la versión final."))
a(("h3", "5.5.1 Pantalla de inicio"))
a(("p", "Al hacerse visible, la pantalla reinicia su temporizador de refresco y arma la lista de personas del combo de administración. La galería principal muestra una tarjeta por proyecto, con la miniatura del primer archivo de imagen, el nombre, el tipo, la descripción, los responsables, las fechas, los días faltantes con barra de progreso, el estado, un aviso cuando falta especialista o hay rechazos, y los botones de acción. Sin estado elegido, muestra los proyectos no completados de cualquier año; el orden coloca primero los proyectos por asignar y los rechazados, luego los demás activos y al final los completados, y dentro de cada grupo los ordena por vencimiento mediante un peso numérico que suma el desfase en días desde una fecha fija."))
a(("p", "Desde la tarjeta se abren paneles para ver y editar los archivos, aprobar o rechazar las ediciones, asignar al especialista, confirmar la finalización, corregir un rechazado, eliminar un proyecto nuevo y agregar adjuntos de OPP-S. El panel de decisión exige evaluar todas las ediciones y escribir el motivo de cada rechazo antes de habilitar «Enviar y guardar»; las decisiones se escriben con `Patch` dentro de `IfError`, de modo que si fallan no se notifica nada. Un temporizador refresca los proyectos, los encargados y los comentarios cada 15 segundos mientras la pantalla está activa."))
a(("h3", "5.5.2 Pantalla de creación"))
a(("p", "La creación se realiza en dos pasos. En el primero se eligen del directorio institucional el supervisor de OPP-S y, opcionalmente, el especialista, que se registran o actualizan en OPPSencargados. En el segundo se capturan el nombre, la descripción, los responsables, la fecha de vencimiento (entre 5 y 21 días, con 21 por defecto), el tipo de diseño y de 1 a 15 archivos. El botón Guardar valida los datos, llama a OPPScreateFolderProy, que devuelve la ruta de la carpeta y el identificador del proyecto, y arranca un temporizador de cuatro segundos que sube cada archivo con OPPSpreCreateMultiples y, si se eligió especialista, lo asigna con OPPScreateEncargado."))
a(("h3", "5.5.3 Editor de marcas sobre planos"))
a(("p", "El editor es el componente más complejo de la solución, con 141 controles y unos 432 000 caracteres de fórmulas. Trabaja sobre un lienzo de tamaño fijo (1600 × 1200 píxeles para imágenes y 1224 × 1584 para páginas de PDF), en el que la imagen de fondo se ajusta sin deformarse. Los objetos se guardan en la colección `colFormas` con los campos Id, Tipo, X, Y, W, H, Color, Grosor, Opacidad, Texto, Num, Tam y Ang, en píxeles del lienzo. El recorte define el área del archivo final y el zoom, de 1 a 12 aumentos, solo cambia la vista."))
a(("p", "**Carga y recuperación.** Un temporizador localiza el archivo en la biblioteca, llama a OPPSgetImg, que devuelve el marcado SVG o el contenido en base64, y monta el lienzo en cuanto llega la respuesta. Al reabrir un SVG ya editado, el editor recupera los objetos desde la copia JSON guardada en un bloque `<metadata id='opps-formas'>`; para los archivos anteriores a ese formato, reconoce el dibujo con expresiones regulares (`MatchAll`) y, en archivos editados sobre otros editados, decodifica el nivel anterior. Lo que no se reconoce queda como imagen de fondo."))
a(("p", "**Colocación de objetos.** Las aplicaciones de lienzo no informan la posición del ratón sin componentes adicionales; por eso, sobre el lienzo se dispone una rejilla de botones de 20, 30 o 40 píxeles construida con galerías anidadas. Cada toque traduce la celda a coordenadas del lienzo según el recorte y la vista. Las formas de área (rectángulo, elipse, línea y flecha), el recorte y el zoom se definen con dos toques; el texto, el número y los símbolos, con uno. El lápiz captura tinta con el control de entrada manuscrita y, al fijarla, la convierte en un objeto de tipo trazo que se puede mover, estirar, recolorear y borrar."))
a(("p", "**Ajuste fino, mover y deshacer.** Cada objeto puede ajustarse con deslizadores de posición y tamaño, con flechas de tamaño de 5 en 5 píxeles (mínimo 2) y, en los símbolos que lo admiten, con rotación de 0 a 355 grados. Para mover un objeto aparecen dos reglas deslizantes, una por eje; una vista previa fantasma muestra la nueva posición y un temporizador de 500 milisegundos la confirma cuando la regla queda quieta. El historial `colDeshacer` registra altas, cambios, bajas y recortes, y «Deshacer» los revierte en orden inverso."))
a(("p", "**Símbolos y leyenda.** El panel de símbolos se organiza por carpetas: Control de acceso (10 símbolos estándar), Alarma (10) y Video (2); los grupos creados en la lista de símbolos con sus símbolos oficiales, y «Otros símbolos», con los genéricos activos y los ocho símbolos originales. Los símbolos estándar y oficiales se dibujan en dos pasadas, primero un halo blanco y luego la tinta negra, para que sean legibles sobre cualquier fondo. La leyenda es un objeto más, ubicable en cualquiera de las cuatro esquinas, con tres tamaños y una fila por tipo de símbolo colocado."))
a(("p", "**Guardado.** El botón de guardado compone el SVG final con el recorte como `viewBox`, el fondo, los trazos, las formas ordenadas por Id, la leyenda y, entre las marcas `<!--opps-formas-->` y `<!--/opps-formas-->`, la copia JSON de los objetos. Antes de enviar, se evita el doble clic, se verifica que el nombre no exista en la carpeta (salvo en la corrección de un rechazado, que se guarda con el mismo nombre) y se llama a OPPSpdf con el SVG, la carpeta, el proyecto, el comentario y la unidad; si se adjuntó un informe, se llama además a OPPSinformeAdjunto."))
a(("codigo", """// lblSvg_3.Text (fragmento): las formas editables van entre dos marcas para poder recuperarlas al reabrir.
"<!--opps-formas-->" &
Concat(
  Sort(colFormas, Id),
  With({tp: ThisRecord.Tipo, col: ThisRecord.Color,
        x1: Round(ThisRecord.X, 0), y1: Round(ThisRecord.Y, 0),
        x2: Round(ThisRecord.X + ThisRecord.W, 0), y2: Round(ThisRecord.Y + ThisRecord.H, 0)},
    /* un elemento SVG por objeto según su tipo: rect, ellipse, line, text, símbolo... */ ...)
) & ... & "<metadata id='opps-formas'>" & JSON({v: 2, rx: ..., ry: ..., rw: ..., rh: ..., f: colFormas}) & "</metadata>"
& "<!--/opps-formas-->\""""))
a(("h3", "5.5.4 Editor de PDF y trazabilidad"))
a(("p", "El editor de PDF localiza el documento, llama a OPPSgetPdf, que devuelve un URI de datos y el número de páginas, y lo muestra con navegación, búsqueda de texto y zoom. El botón «Editar esta página» calcula la ruta de la página PNG correspondiente, la localiza por la columna `NameFilter` y abre el editor de imágenes. La pantalla de trazabilidad muestra los registros del proyecto ordenados por fecha descendente, con filtros por estado y fecha, y para el registro elegido presenta sus datos, los informes enviados en ese paso, los adjuntos guardados con su decisión y comentario, y los comentarios en HTML."))
a(("h3", "5.5.5 Pantalla de símbolos"))
a(("p", "La pantalla de símbolos administra el catálogo sin modificar la aplicación. Un símbolo genérico se define por su nombre, una de ocho formas, un color, una o dos letras y su orden; al guardar, la pantalla genera un código nuevo cuando cambia el nombre o el dibujo, de modo que los símbolos ya colocados en planos anteriores no cambian. Un grupo agrupa símbolos oficiales. Un símbolo oficial se carga desde un archivo SVG o DXF, o se pega su código SVG; un convertidor escrito en Power Fx lleva el dibujo a una plantilla de 100 × 100, normaliza los colores en tinta y halo y rechaza los elementos no admitidos (imágenes, referencias, estilos, degradados). Si se reemplaza el dibujo de un oficial, se crea una fila nueva y la anterior queda como «Reemplazado»."))

# ------------------------------------------------------------------ 5.6 FLUJOS
a(("h2", "5.6 Flujos de Power Automate"))
a(("p", "La Tabla {tab+1} presenta el inventario de los diecisiete flujos. Todos los correos usan la acción SendEmailV3 del conector Mail {cite:MS_MailConn}, con una política de reintento fija de diez intentos cada minuto, un asunto que empieza con «[ESI]» y un botón para abrir la aplicación."))
a(("tabla", "Flujos de la solución OPP-S", [2600, 2400, 1600, 2040], ["Flujo", "Disparador", "Invocado por", "Última modificación"], [
    ["OPPScreateFolderProy", "PowerApps (V2)", "Creación", "23/11/2026"],
    ["OPPSpreCreateMultiples", "PowerApps (V2)", "Creación e inicio", "29/09/2026"],
    ["OPPScreateMultiples", "Archivo creado o modificado en OPPSrepositorio", "Automático", "01/10/2026"],
    ["OPPScreateSupEncargados", "PowerApps (V2)", "Creación e inicio", "27/10/2026"],
    ["OPPScreateEncargado", "PowerApps (V2)", "Inicio y creación", "23/11/2026"],
    ["OPPSgetImg", "PowerApps (V2)", "Editor", "25/09/2026"],
    ["OPPSgetPdf", "PowerApps (V2)", "Editor de PDF", "25/09/2026"],
    ["OPPSpdf", "PowerApps (V2)", "Editor", "25/09/2026"],
    ["OPPSinformeAdjunto", "PowerApps (V2)", "Editor e inicio", "19/11/2026"],
    ["OPPSfinalizarRevisión", "PowerApps (V2)", "Inicio", "23/11/2026"],
    ["OPPSguardadofinal", "PowerApps (V2)", "Inicio", "28/10/2026"],
    ["OPPSconsolidadoPDF", "Archivo creado en OPPSadjuntosFinales", "Automático", "23/11/2026"],
    ["OPPStrazabilidad", "Elemento creado o modificado en OPPSproyectos", "Automático", "08/10/2026"],
    ["OPPSeliminarProyecto", "PowerApps (V2)", "Inicio", "19/11/2026"],
    ["OPPSdiasFaltantesDiario", "Recurrencia diaria, 6:40", "Automático", "23/11/2026"],
    ["OPPSdiasfaltantes", "Recurrencia diaria, 6:50", "Automático", "23/11/2026"],
    ["OPPSdxfASvg", "PowerApps (V2)", "Símbolos", "01/12/2026"],
], "Elaboración propia con base en el inventario de flujos del entorno de producción."))
flujos = [
    ("OPPScreateFolderProy", "Recibe los datos del proyecto; crea el elemento en OPPSproyectos con la conexión del invocador, con el identificador legible, la fecha de recepción, el estado inicial, el vencimiento, los días, los responsables y el tipo; crea la carpeta en OPPSrepositorio y le asigna el proyecto; responde a la aplicación con la ruta y el identificador; escribe el seguimiento y envía el correo de nueva planta. El 27 de octubre se eliminaron tres acciones finales redundantes que hacían fallar todas sus ejecuciones."),
    ("OPPSpreCreateMultiples", "La aplicación lo invoca una vez por archivo. Crea el archivo en la carpeta del proyecto y le asigna `editcreate = create`, `ImgPDF` según la extensión y, si es PDF, `AdjuntosPreliminar = Pendiente`; después asigna el proyecto a los archivos de la carpeta."),
    ("OPPScreateMultiples", "Se dispara con un PDF «Pendiente»; obtiene su contenido, lo convierte a imágenes PNG con Adobe PDF Services, guarda el ZIP resultante, lo extrae en una subcarpeta, asigna `NameFilter` a cada página y marca el archivo como «Creado»."),
    ("OPPScreateSupEncargados", "Registra o actualiza a la persona de OPP-S y a la del equipo de diseño en OPPSencargados; nunca rebaja a quien ya pertenece a OPP-S ni toca las filas de administrador; responde con los identificadores."),
    ("OPPScreateEncargado", "Asigna el especialista al proyecto, cambia el estado a «En revisión» y envía el correo de encargado asignado a supervisor, especialista y equipo de diseño."),
    ("OPPSgetImg y OPPSgetPdf", "Devuelven a la aplicación el contenido de un archivo: el marcado SVG o la imagen en base64, y el PDF como URI de datos con su número de páginas, que se calcula contando las apariciones de `/Type /Page` en el documento."),
    ("OPPSpdf", "Guarda el SVG editado en la carpeta (si existe un archivo con el mismo nombre, lo reemplaza conservando su identificador), crea el comentario en OPPScomentarios, asigna al archivo el proyecto, el tipo y el comentario, y agrega el comentario al proyecto."),
    ("OPPSinformeAdjunto", "Adjunta el informe al proyecto y, según el tipo, a cada comentario evaluado (revisión) o al comentario de la edición (edición o corrección); en este último caso espera, hasta 20 minutos, a que OPPSpdf cree el comentario."),
    ("OPPSfinalizarRevisión", "Toma los comentarios de la ronda, cambia el estado a «Pendiente aprobación» o, si venía de un rechazo, a «Pendiente de aprobación posterior a rechazo», registra la fecha de devolución, recopila los informes, envía el correo de espera de aprobación (con una versión de respaldo) y adjunta los informes al registro de trazabilidad del nuevo estado."),
    ("OPPSguardadofinal", "Recibe en JSON las imágenes evaluadas; si todo se aprobó, cambia el estado a «Completado», copia las imágenes a «Adjuntos finales» y arma el HTML consolidado con una tarjeta por imagen; si hubo rechazos, cambia el estado a «Comentarios rechazados» y arma el HTML de rechazo con los motivos. No envía correos: los envía el flujo siguiente."),
    ("OPPSconsolidadoPDF", "Se dispara con el HTML nuevo; lo empaqueta en ZIP con el script CrearZipHtml, lo convierte a PDF A4 con Adobe, lo guarda junto al HTML, reemplaza el adjunto del proyecto, recopila los motivos y los informes de revisión, envía el correo final con el documento adjunto y actualiza la trazabilidad. Si la conversión falla, el documento final es el HTML."),
    ("OPPStrazabilidad", "Con cada modificación de un proyecto revisa si cambió el estado; si es así, crea el registro de trazabilidad con la copia de los datos, los comentarios en HTML y una copia de cada archivo relevante (los originales en la etapa inicial y los SVG en las demás), descritos en `AdjuntosJSON`."),
    ("OPPSeliminarProyecto", "Comprueba que el proyecto siga siendo nuevo y envía a la papelera de reciclaje sus carpetas, sus archivos y el elemento del proyecto; responde a la aplicación con el resultado."),
    ("OPPSdiasFaltantesDiario y OPPSdiasfaltantes", "Calculan a diario los días faltantes de los proyectos no completados y solo escriben cuando el valor cambia (operación idempotente, que nunca toca el estado). El primero envía avisos semanales, de última semana y de atraso; el segundo, un aviso urgente diario cuando faltan cinco días o menos o el proyecto está vencido. El destinatario principal es el responsable de la siguiente acción según el estado, con copia a los demás."),
    ("OPPSdxfASvg", "Recibe un archivo DXF; si su tamaño lo permite, ejecuta el script DxfASvg con reintento exponencial y devuelve el SVG, un mensaje y la lista de elementos omitidos."),
]
for nombre, texto in flujos:
    a(("h5", nombre))
    a(("p", texto))

# ------------------------------------------------------------------ 5.7 SCRIPTS
a(("h2", "5.7 Scripts de Office y convertidores"))
a(("h3", "5.7.1 CrearZipHtml"))
a(("p", "El servicio de Adobe que convierte HTML estático a PDF exige un archivo ZIP que contenga un `index.html` {cite:MS_Adobe}, y los scripts de Office no disponen de bibliotecas de compresión {cite:MS_OfficeScripts}. CrearZipHtml resuelve esta restricción escribiendo directamente la estructura binaria de un ZIP de una sola entrada sin compresión: decodifica el HTML desde base64, calcula su suma de verificación CRC-32 con el polinomio `0xEDB88320`, escribe el encabezado local, los datos, el directorio central y el registro de fin de directorio, y devuelve el resultado en base64."))
a(("codigo", """// CrearZipHtml.ts (fragmento): encabezado local de un ZIP "almacenado" (sin compresión)
function main(workbook: ExcelScript.Workbook, htmlBase64: string): string {
  const datos: Uint8Array = base64ABytes(htmlBase64);
  const nombre: Uint8Array = textoABytes("index.html");
  const crc: number = calcularCrc32(datos);
  const tam: number = datos.length;
  const local: number[] = [];
  escribir32(local, 0x04034b50);   // firma del encabezado local
  escribir16(local, 20);           // versión necesaria
  escribir16(local, 0);            // banderas
  escribir16(local, 0);            // método: almacenado
  escribir16(local, 0); escribir16(local, 0x21);   // hora y fecha (01/01/1980)
  escribir32(local, crc); escribir32(local, tam); escribir32(local, tam);
  ..."""))
a(("h3", "5.7.2 DxfASvg"))
a(("p", "DxfASvg, de 680 líneas de TypeScript, convierte un símbolo exportado de AutoCAD en formato DXF de texto {cite:Autodesk_DXF} en un SVG negro sobre blanco de cien unidades. El algoritmo detecta si recibió el DXF como texto o en base64 (el conector puede entregarlo ya decodificado), lee el archivo por pares de código y valor, oculta las capas apagadas o inmovilizadas, carga los bloques y agrupa las entidades. Convierte a figuras, con matrices de transformación bidimensionales, las líneas, las polilíneas con arcos definidos por su abombamiento (*bulge*), los círculos, los arcos, las elipses, las curvas *spline* (evaluadas con el algoritmo de De Boor), los sólidos, los sombreados sólidos, los textos, los atributos, las máscaras y las inserciones de bloques anidados, escalados, girados o en espejo. Después une los tramos que se tocan dentro de una tolerancia, escala el dibujo al 92 % del cuadro con margen e inversión del eje Y, y escribe el SVG en dos capas: relleno blanco de las figuras cerradas y trazos negros. Rechaza los DXF binarios y los resultados de más de 18 000 caracteres."))
a(("codigo", """// DxfASvg.ts (fragmento): polilínea con "bulge" (arco entre vértices).
const ang = 4 * Math.atan(b);                          // ángulo incluido del arco
const dx = q.x - p.x, dy = q.y - p.y, cuerda = Math.sqrt(dx * dx + dy * dy);
const r = cuerda / (2 * Math.sin(Math.abs(ang) / 2)); // radio
const mx = (p.x + q.x) / 2, my = (p.y + q.y) / 2;
const h = r * Math.cos(Math.abs(ang) / 2) * (b > 0 ? 1 : -1);
const cx = mx - dy / cuerda * h, cy = my + dx / cuerda * h;   // centro
const a1 = Math.atan2(p.y - cy, p.x - cx);
const pasos = Math.max(4, Math.ceil(Math.abs(ang) / (Math.PI * 2) * 48));
for (let k = 1; k <= pasos; k++) {
    const a = a1 + ang * k / pasos;
    out.push({ x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) });
}"""))
a(("p", "El script se verificó con compilación estricta de TypeScript, con una ejecución local en Node.js, con el convertidor real de la aplicación y con dibujos generados en AutoCAD; la prueba final convirtió un símbolo de luz estroboscópica dibujado en AutoCAD y lo registró como símbolo oficial."))
a(("h3", "5.7.3 Convertidor de SVG a plantilla del editor"))
a(("p", "El convertidor, escrito en Power Fx dentro de la pantalla de símbolos, elimina los comentarios del SVG, lo separa en etiquetas y textos con `MatchAll`, calcula la profundidad y los atributos de cada elemento, lleva el `viewBox` a un cuadro de 100 × 100 centrado componiendo las transformaciones, sustituye los colores oscuros por la tinta y los claros por el blanco, y escribe los números con formato fijo de dos decimales, porque con el formato «0.##» Power Apps genera valores como «25.», que algunos navegadores interpretan mal. Para no superar el límite de anidamiento de fórmulas, el trabajo se realiza por pasos con colecciones intermedias."))

# ------------------------------------------------------------------ 5.8 NOTIFICACIONES
a(("h2", "5.8 Notificaciones e informes"))
a(("tabla", "Catálogo de correos de OPP-S", [2300, 3000, 3340], ["Flujo", "Asunto", "Cuándo y a quién"], [
    ["OPPScreateFolderProy", "Nueva Planta Arquitectónica Asignada para Revisión", "Al crear; equipo de diseño y supervisor."],
    ["OPPScreateEncargado", "Planta Arquitectónica - Encargado Asignado", "Al asignar especialista; supervisor, especialista y equipo de diseño."],
    ["OPPSfinalizarRevisión", "Planta Arquitectónica - Espera de aprobación", "Al finalizar o reenviar; los tres responsables, con enlaces a los informes; versión de respaldo sin informes."],
    ["OPPSconsolidadoPDF", "Planta Arquitectónica Completada / Rechazada", "Al generarse el documento final; los tres responsables, con el documento adjunto; versión de respaldo sin adjunto."],
    ["OPPSdiasFaltantesDiario", "Falta una semana / Recordatorio con atraso / Recordatorio semanal", "Diario a las 6:40, cuando corresponde; responsable de la siguiente acción, con copia a los demás."],
    ["OPPSdiasfaltantes", "URGENTE - situación de vencimiento", "Diario a las 6:50, con cinco días o menos o vencido; responsable, con copia a los demás."],
], "Elaboración propia con base en las definiciones de los flujos."))
a(("p", "El cambio al conector Mail obligó a tres adaptaciones: el conector no maneja la importancia del mensaje, por lo que los avisos de importancia alta llevan «IMPORTANTE» en el asunto; admite un solo adjunto por correo, por lo que los informes se envían como enlaces, y rechaza el valor nulo en el campo de copia, por lo que se usa una cadena vacía. Sus límites son de 100 envíos cada 24 horas y 5 cada 5 minutos por conexión {cite:MS_MailConn,MS_Limits}; el volumen medido entre el 26 de octubre y el 23 de noviembre de 2026 fue de 102 correos, con un máximo de 34 en un día."))
a(("p", "El documento consolidado incluye un encabezado con el logotipo del Canal y el título del proyecto y, por cada imagen, su nombre, la imagen y un recuadro con el estado (aprobado o rechazado) y el comentario, con un salto de página entre imágenes; el documento de rechazo agrega un recuadro final con el comentario de rechazo. Los informes opcionales de edición, corrección y revisión se guardan en el comentario correspondiente, en el proyecto y en el registro de trazabilidad del paso, con nombres que incluyen el tipo y la fecha."))

# ------------------------------------------------------------------ 5.9 SEGURIDAD Y VALIDACIONES
a(("h2", "5.9 Seguridad, validaciones y manejo de errores"))
a(("p", "La aplicación se comparte con usuarios individuales y aplica los roles en la interfaz, mediante la visibilidad y el modo de los controles; los permisos de datos dependen de los permisos del sitio de SharePoint, en el que los usuarios necesitan permiso de edición sobre las listas que la aplicación escribe directamente. Los flujos escriben con la identidad de su propietario. La solución cumple las directivas de prevención de pérdida de datos del entorno, porque utiliza solo conectores estándar."))
a(("tabla", "Validaciones principales de OPP-S", [2400, 6240], ["Momento", "Validaciones"], [
    ["Creación", "Campos obligatorios; de 1 a 15 archivos; vencimiento entre 5 y 21 días; registro de personas solo con una persona elegida."],
    ["Finalizar revisión", "Al menos un SVG editado en el proyecto."],
    ["Decisión del equipo de diseño", "Todas las ediciones evaluadas; motivo obligatorio en cada rechazo; evaluación solo de lo no aprobado antes."],
    ["Editor", "Nombre obligatorio, sin «/» y no repetido en la carpeta (salvo corrección de rechazado); una edición por envío; bloqueo del doble clic; guardado deshabilitado con un movimiento sin confirmar; tamaño de símbolo de 2 píxeles al lado mayor del lienzo."],
    ["Eliminar proyecto", "Solo proyectos nuevos; el flujo vuelve a comprobarlo."],
    ["Adjuntos de OPP-S", "Extensiones PDF, JPG, JPEG o PNG; unidad y estado permitidos; sin nombres repetidos; el registro de trazabilidad va primero y, si falla, no se sube ningún archivo."],
    ["Símbolos", "Nombre obligatorio y único entre los activos; color `#RRGGBB`; letra sin «|»; grupos con nombre único; DXF de hasta unos 4 MB y SVG de hasta 18 000 caracteres; conversión sin errores antes de guardar."],
], "Elaboración propia con base en el código de la aplicación."))
a(("p", "En la aplicación, las operaciones críticas se envuelven en `IfError` y los resultados se comunican con notificaciones; los formularios de adjuntos tienen manejadores de éxito y de falla. En los flujos se usan reintentos en todos los correos, correos de respaldo cuando falla el principal, respaldo a HTML si falla la conversión a PDF, bucles de espera con límites de iteraciones y de tiempo, ramas que continúan ante fallas controladas, terminaciones explícitas con código de error y respuestas de error explícitas a la aplicación {cite:MS_ErrHandling}."))

# ------------------------------------------------------------------ 5.10 CONSTRUCCIÓN
a(("h2", "5.10 Proceso de construcción y herramientas de verificación"))
a(("p", "Como la aplicación no está empaquetada en una solución, cada cambio de pantalla se entregó como código YAML completo para pegar en Power Apps Studio, generado a partir de la versión publicada vigente por programas que aplican reemplazos exactos y verifican que cada fragmento modificado exista una sola vez. Así se garantizó que los ajustes manuales hechos en Studio entre una entrega y otra no se perdieran. Antes de cada entrega se ejecutaron las verificaciones de la Tabla {tab+1}."))
a(("tabla", "Herramientas de verificación utilizadas en OPP-S", [2800, 5840], ["Herramienta", "Qué verifica"], [
    ["Validador de YAML y de esquema", "Que el código de la pantalla sea YAML válido y cumpla el esquema de Power Apps; además, se usó el lector oficial del formato, el mismo que emplea la CLI de Power Platform, para reproducir los errores que Studio muestra al pegar."],
    ["Verificador de sintaxis Power Fx", "Que cada fórmula sea sintácticamente válida, con las bibliotecas oficiales del lenguaje."],
    ["Verificador de tipos Power Fx", "Que los nombres y los tipos de las fórmulas sean coherentes con el modelo de datos, mediante el intérprete oficial y un modelo de las listas y de los flujos."],
    ["Ejecución de fórmulas reales", "La ejecución, con el intérprete, de las fórmulas de carga, de composición del SVG y de los botones de guardado sobre casos de prueba."],
    ["Corpus de 67 SVG reales", "La recuperación de objetos y la generación del SVG, con comparación al píxel mediante un navegador sin ventana."],
    ["Pruebas de los scripts", "Compilación estricta de TypeScript y ejecución local de los scripts con datos de prueba."],
    ["Flujos temporales", "Pruebas aisladas de lógica de flujos con datos reales, sin afectar la producción."],
], "Elaboración propia."))

# ------------------------------------------------------------------ 5.11 PRUEBAS
a(("h2", "5.11 Pruebas y problemas resueltos"))
a(("tabla", "Pruebas y problemas resueltos en OPP-S", [1500, 3600, 3540], ["Fecha", "Hallazgo o prueba", "Resolución o resultado"], [
    ["15/09–06/10/2026", "Fallas recurrentes en la creación de carpetas, la carga múltiple y el guardado final.", "Ajustes iterativos; la tasa semanal de fallas bajó de 19,4 % a 6,3 %."],
    ["08/10/2026", "El historial debía conservar los documentos y comentarios de cada etapa.", "Reconstrucción del flujo de trazabilidad: un registro por cambio de estado."],
    ["26–27/10/2026", "Creación de carpeta con falla en todas las ejecuciones; guardado final con comentario nulo; estado inexistente; riesgo de quitar el rol de administrador; contadores en cero; orden por texto.", "Corregidos y publicados el 27 de octubre."],
    ["28/10/2026", "Al reabrir un SVG se perdían los símbolos; luego, imagen en blanco porque la descarga tardó 6 segundos.", "Copia JSON en metadatos, recuperación por niveles y montaje al llegar la descarga: 67 de 67 archivos recuperados, 51 idénticos al píxel."],
    ["28/10/2026", "Corregir un rechazado creaba un archivo nuevo.", "Guardado sobre el mismo archivo; 10 casos probados con los botones reales."],
    ["19/11/2026", "Prueba real de un ciclo completo en cuatro minutos: un informe se perdía y el consolidado tomaba informes antiguos.", "Corrección de la selección de comentarios e informes por ventana de tiempo."],
    ["23/11/2026", "El conector Mail rechazaba la copia nula.", "Cadena vacía en cinco flujos; reenvío correcto."],
    ["24/11/2026", "Errores al pegar pantallas grandes en Studio.", "Variante obligatoria en contenedores y editor compactado."],
    ["26/11/2026", "Studio modificaba la posición y el ancho de controles en plantillas de galería.", "Anchos calculados por fórmula y márgenes internos."],
    ["30/11/2026", "Los números «25.» desplazaban dibujos de símbolos oficiales.", "Formato fijo de dos decimales."],
    ["01/12/2026", "Error al pegar por saltos de línea de Windows; el conector entregaba el DXF ya decodificado.", "YAML con saltos de línea LF; el script acepta texto y base64; seis conversiones correctas."],
], "Elaboración propia con base en el historial de desarrollo."))

# ------------------------------------------------------------------ 5.12 MÉTRICAS
a(("h2", "5.12 Métricas de operación"))
a(("p", "El historial de ejecuciones disponible al 3 de diciembre de 2026 abarca del 27 de octubre al 3 de diciembre. En ese período se registraron 625 ejecuciones, todas correctas. La Tabla {tab+1} las detalla por flujo, con la mediana y el máximo de su duración."))
a(("tabla", "Ejecuciones de los flujos de OPP-S (27/10–03/12/2026)", [3240, 1350, 1350, 1350, 1350], ["Flujo", "Ejecuciones", "Correctas", "Mediana (s)", "Máximo (s)"], [
    ["OPPStrazabilidad", "193", "193", "2,2", "313,8"],
    ["OPPSgetImg", "49", "49", "1,1", "5,8"],
    ["OPPScreateSupEncargados", "44", "44", "4,7", "29,4"],
    ["OPPSgetPdf", "35", "35", "1,4", "12,6"],
    ["OPPSguardadofinal", "35", "35", "12,5", "94,7"],
    ["OPPSpdf", "33", "33", "2,4", "7,6"],
    ["OPPSdiasFaltantesDiario", "32", "32", "3,3", "25,1"],
    ["OPPSpreCreateMultiples", "31", "31", "4,5", "22,6"],
    ["OPPScreateFolderProy", "28", "28", "3,8", "8,2"],
    ["OPPScreateEncargado", "27", "27", "1,9", "7,3"],
    ["OPPSfinalizarRevisión", "25", "25", "69,8", "147,2"],
    ["OPPSinformeAdjunto", "25", "25", "14,6", "24,9"],
    ["OPPSconsolidadoPDF", "24", "24", "124,5", "256,6"],
    ["OPPScreateMultiples", "24", "24", "120,2", "396,6"],
    ["OPPSdiasfaltantes", "13", "13", "1,2", "1,6"],
    ["OPPSdxfASvg", "6", "6", "8,0", "11,9"],
    ["OPPSeliminarProyecto", "1", "1", "3,8", "3,8"],
    ["**Total**", "**625**", "**625**", "—", "—"],
], "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "En el período anterior, del 15 de septiembre al 20 de octubre de 2026, con trece flujos, se habían registrado 793 ejecuciones, de las cuales 698 fueron correctas (88,0 %). Las duraciones más largas corresponden a los flujos que esperan deliberadamente: la finalización de la revisión espera un minuto antes de recopilar los informes, el consolidado espera treinta segundos y depende de la conversión a PDF, y la conversión de PDF a imágenes espera un minuto antes de actualizar los archivos."))

# ------------------------------------------------------------------ 5.13 LIMITACIONES
a(("h2", "5.13 Limitaciones conocidas y mejoras sugeridas"))
a(("bullets", [
    "**Filtro por contención del especialista:** la galería de inicio usa el operador `in` sobre el correo del especialista; un correo contenido en otro podría mostrar proyectos ajenos. Se sugiere compararlo por igualdad.",
    "**Delegación:** varias consultas no se delegan (`in`, `Lower`, `EndsWith` y la ruta de los archivos); pasadas 500 filas, los elementos nuevos podrían quedar fuera de algunas vistas. Se sugiere ampliar el uso de columnas delegables y de índices.",
    "**Días faltantes en texto:** la columna es de texto, por lo que su ordenamiento es alfabético; la aplicación ordena con un peso numérico calculado.",
    "**Recorrido amplio en la conversión de PDF:** el flujo de conversión actualiza todos los archivos de la biblioteca al final; con el crecimiento del repositorio conviene limitarlo a la carpeta del proyecto.",
    "**Elementos sin uso:** la columna `ComentariosAprobadosRechazados` se lee pero ningún componente la escribe; la rama de segunda imagen del flujo de guardado es inalcanzable con una edición por envío; las listas OPPSdocumentosfinales y OPPStrazabilidad están vacías.",
    "**Mensajes:** el selector de fecha de la creación menciona un plazo de 5 a 28 días, mientras que la validación aplica 5 a 21; la pantalla de símbolos no tiene enlace a su sección del manual.",
    "**Dependencia de credenciales personales:** los flujos usan conexiones del propietario; se recomienda migrarlos a una cuenta de servicio y empaquetar la solución para administrar su ciclo de vida {cite:MS_ALM}.",
    "**Límites del conector de correo:** si el volumen crece, conviene repartir los flujos en una segunda conexión.",
]))
