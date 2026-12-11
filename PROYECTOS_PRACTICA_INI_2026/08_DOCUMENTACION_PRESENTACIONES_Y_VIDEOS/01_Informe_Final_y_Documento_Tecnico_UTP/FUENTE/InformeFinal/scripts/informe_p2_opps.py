# -*- coding: utf-8 -*-
"""Informe final - Cap. IV: 4.2.2 (reservado) y 4.2.3 OPP-S."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
C = []
a = C.append

# ------------------------------------------------------------------ 4.2.2 RESERVADO
a(("h3", "4.2.2 Subproyecto 2: gestión de entregables del equipo"))
a(("p", "*Espacio reservado.* En esta sección se incorporará la documentación del subproyecto 2, aplicación para la gestión de entregables del equipo, con las mismas cinco fases que los demás subproyectos: reuniones con usuarios para identificar necesidades y requerimientos, elaboración de flujos de trabajo (as-is/to-be), documentación de requerimientos funcionales, desarrollo de prototipo funcional y versión funcional con pruebas con usuarios."))

# ------------------------------------------------------------------ 4.2.3 OPP-S
a(("h3", "4.2.3 Subproyecto 3: indicación de dispositivos de seguridad en proyectos (OPP-S)"))
a(("p", "El subproyecto 3 construyó una solución colaborativa entre el equipo de diseño de INIE-EE y la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) para que esta última indique de manera estructurada la cantidad y la ubicación de los dispositivos de seguridad sobre los planos arquitectónicos de los proyectos. La versión final se publicó el 1 de diciembre de 2026 e integra una aplicación de lienzo de seis pantallas, diecisiete flujos de Power Automate, un sitio de SharePoint con listas y bibliotecas propias, dos scripts de Office y los conectores de conversión de documentos y de correo."))
a(("h4", "Reuniones con usuarios para identificar necesidades y requerimientos"))
a(("p", "El levantamiento de necesidades se realizó con el equipo de diseño y con OPP-S, mediante reuniones de trabajo y la revisión de ejemplos de planos indicados de forma manual. Se identificaron las siguientes necesidades iniciales: registrar cada solicitud con sus planos y su fecha de vencimiento; asignar un especialista de OPP-S; indicar los dispositivos sobre los planos con una simbología común; revisar y aprobar o rechazar cada indicación con su motivo; notificar a los responsables en cada etapa; conservar el historial completo del proceso, y obtener al final un documento consolidado."))
a(("p", "Durante las pruebas con proyectos piloto y en la etapa de consolidación posterior surgieron necesidades adicionales que se incorporaron en iteraciones sucesivas: distinguir tres tipos de diseño (conceptual, final de la ACP y final de contratista); eliminar un proyecto creado por error mientras no haya trabajo de OPP-S; adjuntar informes de soporte a cada edición y a cada revisión; elegir el especialista desde la creación; recibir avisos diarios cuando una planta se acerque a su vencimiento; administrar el catálogo de símbolos sin modificar la aplicación; usar símbolos oficiales de seguridad, incluidos los dibujados en AutoCAD, y permitir que OPP-S agregue documentos de referencia durante la revisión."))
a(("h4", "Elaboración de flujos de trabajo (as-is/to-be)"))
a(("p", "El proceso actual se presentó en la Figura 3. En el proceso propuesto, cada planta arquitectónica recorre los estados de la Figura {fig+1}. El equipo de diseño crea el proyecto con sus planos; el supervisor de OPP-S asigna un especialista (o el equipo de diseño lo elige al crear); el especialista indica los dispositivos y finaliza su revisión; el equipo de diseño aprueba o rechaza cada imagen con su motivo, y los rechazos regresan a OPP-S para su corrección y reenvío. Cada cambio de estado genera un registro de trazabilidad y una notificación."))
a(("fig", "Ciclo de estados de una planta arquitectónica en la solución OPP-S", FIG + "fig06_estados_opps.png", 6.0, "Elaboración propia."))
a(("p", "La Tabla {tab+1} relaciona cada estado con el responsable de la siguiente acción y con la notificación que se emite."))
a(("tabla", "Estados del proceso OPP-S, responsables y notificaciones", [2500, 3070, 3070], ["Estado", "Responsable de la siguiente acción", "Notificación por correo"], [
    ["Pendiente por asignar especialista", "Supervisor de OPP-S: asignar especialista.", "«Nueva Planta Arquitectónica Asignada para Revisión», al equipo de diseño y al supervisor."],
    ["En revisión", "Especialista de OPP-S: indicar dispositivos y finalizar la revisión.", "«Encargado Asignado», al supervisor, al especialista y al equipo de diseño."],
    ["Pendiente aprobación", "Equipo de diseño: aprobar o rechazar cada imagen.", "«Espera de aprobación», con enlaces a los informes de edición."],
    ["Comentarios rechazados", "Especialista de OPP-S: corregir las imágenes rechazadas y reenviar.", "«Planta Arquitectónica Rechazada», con los motivos y el documento de rechazo."],
    ["Pendiente de aprobación posterior a rechazo", "Equipo de diseño: evaluar solo lo que no se aprobó antes.", "«Espera de aprobación» (texto de reenvío)."],
    ["Completado", "Proceso concluido; consolidado disponible.", "«Planta Arquitectónica Completada», con el documento consolidado en PDF."],
], "Elaboración propia con base en la definición de los flujos."))
a(("h4", "Documentación de requerimientos funcionales"))
a(("p", "La Tabla {tab+1} presenta los requerimientos funcionales de la versión final. Los requerimientos RF-O01 a RF-O13 provienen del levantamiento inicial; los requerimientos RF-O14 a RF-O22 se incorporaron durante las iteraciones posteriores. La Tabla {tab+2} presenta los requerimientos no funcionales."))
a(("tabla", "Requerimientos funcionales del subproyecto 3", [1100, 7540], ["Código", "Requerimiento"], [
    ["RF-O01", "Registrar una solicitud de revisión con nombre, descripción, tipo de diseño, fecha de vencimiento (entre 5 y 21 días), supervisor de OPP-S, encargado de diseño y archivos (de 1 a 15 imágenes o PDF)."],
    ["RF-O02", "Crear automáticamente la carpeta del proyecto en el repositorio y asociar los archivos cargados al proyecto."],
    ["RF-O03", "Convertir cada plano en PDF en imágenes, una por página, para su edición."],
    ["RF-O04", "Asignar un especialista de OPP-S y notificar a los involucrados."],
    ["RF-O05", "Editar las imágenes con herramientas de dibujo, una cuadrícula de precisión, zoom de vista y la simbología de dispositivos de seguridad con su leyenda."],
    ["RF-O06", "Visualizar los planos en PDF por página y seleccionar una página para editarla."],
    ["RF-O07", "Registrar un comentario por imagen editada y finalizar la revisión para su aprobación."],
    ["RF-O08", "Aprobar o rechazar cada imagen con el motivo del rechazo, y corregir las imágenes rechazadas guardándolas sobre el mismo archivo."],
    ["RF-O09", "Generar el documento consolidado (aprobación) o el documento de rechazo, convertirlo a PDF y adjuntarlo al proyecto."],
    ["RF-O10", "Registrar la trazabilidad de cada cambio de estado con sus adjuntos y comentarios, y consultarla por estado y fecha."],
    ["RF-O11", "Notificar por correo electrónico cada etapa del proceso."],
    ["RF-O12", "Mostrar a cada usuario sus proyectos y las acciones que le corresponden según su rol y el estado, con indicadores de plantas asignadas, próximas a vencer y vencidas."],
    ["RF-O13", "Registrar a las personas como integrantes de OPP-S o del equipo de diseño, sin modificar el rol de quien ya pertenece a OPP-S o es administrador."],
    ["RF-O14", "Clasificar el proyecto en tres tipos de diseño: conceptual, final de la ACP y final de contratista."],
    ["RF-O15", "Eliminar un proyecto mientras siga siendo nuevo (sin especialista ni comentarios), previa confirmación."],
    ["RF-O16", "Adjuntar un informe opcional a cada edición y a cada revisión, y mostrarlo en los correos, en el proyecto y en la trazabilidad."],
    ["RF-O17", "Elegir opcionalmente el especialista de OPP-S al crear el proyecto."],
    ["RF-O18", "Actualizar diariamente los días faltantes y enviar avisos semanales, de última semana, de atraso y urgentes según el estado y el vencimiento."],
    ["RF-O19", "Administrar el catálogo de símbolos genéricos y de grupos desde la aplicación, sin alterar los símbolos ya colocados."],
    ["RF-O20", "Ofrecer 22 símbolos estándar de seguridad en tres categorías (control de acceso, alarma y video) y símbolos oficiales en formato SVG."],
    ["RF-O21", "Importar símbolos oficiales desde dibujos de AutoCAD en formato DXF."],
    ["RF-O22", "Permitir que OPP-S agregue documentos PDF o imágenes al proyecto durante la revisión, con registro en la trazabilidad."],
], "Elaboración propia."))
a(("tabla", "Requerimientos no funcionales del subproyecto 3", [1100, 7540], ["Código", "Requerimiento"], [
    ["RNF-O01", "Seguridad: las acciones disponibles dependen del rol del usuario (OPP-S, equipo de diseño o administrador) y del estado del proyecto."],
    ["RNF-O02", "Centralización: los planos, las ediciones, los comentarios, los informes y los documentos finales se almacenan en un sitio de SharePoint dedicado."],
    ["RNF-O03", "Trazabilidad: cada cambio de estado queda registrado con fecha, responsable, copias de los archivos y comentarios."],
    ["RNF-O04", "Estandarización: los documentos finales se emiten en PDF y los dispositivos se representan con una simbología común."],
    ["RNF-O05", "Continuidad: si la conversión a PDF no está disponible, se conserva el documento consolidado en HTML y el proceso continúa; los correos tienen una versión de respaldo."],
    ["RNF-O06", "Integridad de las ediciones: ningún archivo editado se guarda con un nombre existente, salvo la corrección de un rechazado, y los objetos dibujados se recuperan al reabrir un archivo."],
    ["RNF-O07", "Plataforma: la solución utiliza conectores estándar del entorno Microsoft 365 de la institución y cumple las directivas de prevención de pérdida de datos."],
    ["RNF-O08", "Capacidad del correo: los envíos se mantienen dentro de los límites del conector de correo, de 100 envíos cada 24 horas y 5 cada 5 minutos por conexión."],
], "Elaboración propia."))
a(("h4", "Desarrollo de prototipo funcional"))
a(("p", "El desarrollo siguió ciclos cortos de construcción, prueba y ajuste. Entre el 29 de septiembre y el 1 de diciembre de 2026 la plataforma registró al menos 234 versiones de la aplicación, de las cuales al menos 163 se publicaron. La Tabla {tab+1} resume los hitos del desarrollo."))
a(("tabla", "Hitos del desarrollo de la solución OPP-S", [1900, 6740], ["Fecha", "Hito"], [
    ["Agosto de 2026", "Primeros flujos de obtención de imágenes y PDF y de guardado de las imágenes editadas; sitio de SharePoint con las listas de proyectos y encargados y la biblioteca de archivos."],
    ["Septiembre de 2026", "Flujos de registro de integrantes, creación del proyecto y su carpeta, carga múltiple con conversión de PDF a imagen, cálculo de días faltantes, asignación de especialista, finalización de la revisión y guardado final. El 29 de septiembre se crea la aplicación OPP-S actual, con cinco pantallas."],
    ["7 a 9 de octubre de 2026", "Flujo de trazabilidad por cambio de estado y flujo de generación del consolidado en PDF; corrección del registro de integrantes."],
    ["26 a 28 de octubre de 2026", "Entrega final del bloque: aviso diario de vencimientos, corrección de cinco fallas de producción, editor en una sola pantalla con mover, deshacer y leyenda como objeto, recuperación de los objetos al reabrir un archivo y corrección de rechazados sobre el mismo archivo."],
    ["18 y 19 de noviembre de 2026", "Tipos de diseño, eliminación de proyectos nuevos, filtro por defecto, informes adjuntos en ediciones y revisiones, y corrección de dos fallas detectadas en una prueba real."],
    ["20 al 24 de noviembre de 2026", "Avisos urgentes diarios, manual de usuario, correos por el conector Mail, especialista opcional al crear y catálogo de símbolos administrable con su pantalla."],
    ["26 de noviembre de 2026", "Veintidós símbolos estándar en blanco y negro organizados en carpetas, zoom hasta 1200 % y ajustes de presentación."],
    ["30 de noviembre de 2026", "Adjuntos de OPP-S durante la revisión; grupos y símbolos oficiales en SVG."],
    ["1 de diciembre de 2026", "Importación de símbolos desde AutoCAD (DXF) y publicación de la versión final de la aplicación."],
], "Elaboración propia con base en el registro de versiones de Power Platform."))
a(("p", "Dos decisiones técnicas marcaron el desarrollo del editor. La primera fue representar cada imagen editada como un archivo vectorial SVG {cite:W3C_SVG} que contiene el plano de fondo, los objetos dibujados y, además, una copia de esos objetos en formato JSON dentro de un bloque de metadatos; así, al reabrir el archivo, el editor recupera cada objeto como editable. La segunda fue sustituir el arrastre con el ratón, que las aplicaciones de lienzo no ofrecen sin componentes adicionales, por una cuadrícula de precisión y reglas deslizantes para mover y redimensionar los objetos. Ambas decisiones se validaron con un corpus de 67 archivos reales del historial: los 67 se recuperaron y 51 resultaron idénticos al píxel."))
a(("h4", "Versión funcional y pruebas con usuarios"))
a(("p", "La Figura {fig+1} presenta la arquitectura de la versión final."))
a(("fig", "Arquitectura de la solución OPP-S (versión final)", FIG + "fig_arq_opps.png", 6.0, "Elaboración propia."))
a(("p", "La aplicación OPP-S se compone de seis pantallas:"))
a(("bullets", [
    "**Inicio:** muestra los proyectos del usuario según su rol, con filtros por estado y año, un filtro por defecto que prioriza los proyectos nuevos y los rechazados, indicadores de plantas asignadas, próximas a vencer y vencidas, y las acciones de cada proyecto: asignar especialista, finalizar o reenviar la revisión, aprobar o rechazar, ver comentarios, ver el consolidado, ver adjuntos, agregar adjuntos, ver la trazabilidad, ver en SharePoint y eliminar un proyecto nuevo. Los administradores pueden consultar los proyectos de cualquier persona.",
    "**Creación de proyecto:** registra la solicitud con sus datos, el supervisor de OPP-S, el especialista opcional, el encargado de diseño, el tipo de diseño, el vencimiento y los planos, y permite registrar nuevos integrantes desde el directorio institucional {cite:MS_Users}.",
    "**Editor de imágenes:** lienzo con cuadrícula de precisión de 20, 30 o 40 píxeles; herramientas de rectángulo, elipse, línea, flecha, texto, número, recorte, lápiz, zoom de vista y mover; paleta de ocho colores; ajuste fino de posición, tamaño y rotación; deshacer con historial; simbología por carpetas y leyenda configurable.",
    "**Editor de PDF:** visualización del plano por página, con navegación, búsqueda y ampliación, y selección de la página que se desea editar.",
    "**Trazabilidad:** historial de los cambios de estado del proyecto, con filtros por estado y fecha, y consulta de los adjuntos, los informes y los comentarios de cada registro.",
    "**Símbolos del editor:** administración de símbolos genéricos (forma, color y letra), de grupos y de símbolos oficiales importados desde archivos SVG o DXF.",
]))
a(("p", "La simbología del editor se organiza en carpetas, como resume la Tabla {tab+1}. Los símbolos estándar se dibujan en blanco y negro con un halo que los hace legibles sobre cualquier plano; OPP-S puede crear además símbolos genéricos (forma, color y letra), grupos y símbolos oficiales importados desde archivos SVG o desde AutoCAD, sin modificar la aplicación. Al cambiar el dibujo de un símbolo se genera un código nuevo, de modo que los planos ya indicados conservan su aspecto."))
a(("tabla", "Simbología de dispositivos de seguridad del editor OPP-S", [2200, 6440], ["Carpeta", "Símbolos"], [
    ["Control de acceso (10)", "Lector de tarjeta, lector biométrico, cerradura electrónica, pulsador, luz estroboscópica, torniquete, cámara con intercomunicador, barrera vehicular, detector de lazo vehicular y dispositivo de salida."],
    ["Alarma (10)", "Sensor de contacto de ventana, sensor de vibración o impacto, detector de rotura de vidrio, sensor de contacto de puerta, sirena o bocina, dispositivo de tecnología dual, contacto de superficie, teclado de alarma, botón de pánico y detector infrarrojo."],
    ["Video (2)", "Cámara CCTV y cámara PTZ."],
    ["Grupos de la lista", "Grupos creados por OPP-S con sus símbolos oficiales en SVG, cargados desde archivo o desde AutoCAD."],
    ["Otros símbolos", "Símbolos genéricos activos y los ocho símbolos originales de la primera versión, que se conservan para los planos ya indicados."],
], "Elaboración propia con base en el código de la aplicación."))
a(("p", "La solución se automatiza con diecisiete flujos de Power Automate, descritos en el Anexo B: doce se invocan desde la aplicación y cinco son automáticos, tres por eventos de SharePoint y dos programados a diario. El documento consolidado se genera en dos pasos: un flujo arma el documento en HTML y otro lo empaqueta en un archivo ZIP mediante un script de Office, lo convierte a PDF con Adobe PDF Services {cite:MS_Adobe}, lo adjunta al proyecto y a la trazabilidad y lo envía por correo. La importación de símbolos desde AutoCAD utiliza un segundo script de Office que interpreta el formato DXF {cite:Autodesk_DXF} y lo convierte en un SVG normalizado de cien unidades."))
a(("p", "Las pruebas se realizaron con proyectos piloto en los que participaron integrantes de OPP-S y del equipo de diseño, recorriendo el ciclo completo de estados, incluidos los casos de rechazo y de corrección. Además, cada iteración se verificó antes de publicarse con comprobaciones automáticas de sintaxis y de tipos de las fórmulas Power Fx {cite:MS_PowerFx}, con la ejecución de las fórmulas reales de guardado sobre casos de prueba y con ciclos completos en proyectos de prueba, como el que se utilizó para elaborar las capturas del manual de usuario. El manual, de 41 páginas y 62 figuras, se publicó en el sitio de la solución y se enlaza desde las pantallas de la aplicación."))
