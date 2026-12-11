# -*- coding: utf-8 -*-
"""Documento técnico - Capítulo 4 (reservado), 7 (seguridad), 8 (mantenimiento), glosario y referencias."""
C4 = []
a = C4.append
a(("h1", "4. SUBPROYECTO 2: GESTIÓN DE ENTREGABLES"))
a(("p", "*Espacio reservado.* En este capítulo se incorporará la documentación técnica del subproyecto 2, aplicación para la gestión de entregables del equipo, con la misma estructura de los capítulos 3, 5 y 6: visión general, arquitectura, modelo de datos, aplicación, flujos, validaciones, pruebas, métricas y limitaciones."))

C7 = []
a = C7.append
a(("h1", "7. SEGURIDAD, PRIVACIDAD Y CONTINUIDAD OPERATIVA"))
a(("h2", "7.1 Control de acceso"))
a(("p", "Las aplicaciones de Power Apps se comparten con usuarios individuales de la institución y heredan su autenticación del inquilino de Microsoft 365. Dentro de cada aplicación, los roles se aplican en la interfaz a partir de listas de SharePoint: Supervisores-marcaciones en la solución de marcaciones y OPPSencargados en OPP-S. Esta estrategia simplifica la administración, porque el responsable funcional agrega o retira personas en una lista sin modificar la aplicación, pero tiene una implicación que debe tenerse presente: el control de la interfaz no sustituye los permisos de SharePoint, por lo que el acceso a los sitios y a las listas debe restringirse a las personas que participan en cada proceso."))
a(("h2", "7.2 Identidad de los flujos y credenciales"))
a(("p", "Los flujos usan las conexiones de su propietario, de modo que leen y escriben con su identidad; la excepción es la creación de proyectos de OPP-S, que usa la conexión del usuario para registrar al autor real. Las llamadas a Microsoft Graph de la solución de marcaciones utilizan un registro de aplicación con permisos de lectura sobre los turnos y las marcaciones, cuyas credenciales están definidas en cada acción HTTP. Se recomienda trasladar las conexiones a una cuenta de servicio administrada por el área de tecnología, guardar las credenciales en un almacén de secretos y empaquetar las soluciones para administrar su ciclo de vida entre entornos de desarrollo, pruebas y producción {cite:MS_ALM,MS_Environments}."))
a(("h2", "7.3 Privacidad de los datos"))
a(("p", "La solución de marcaciones trata datos personales de asistencia, por lo que sus reportes se almacenan en una biblioteca de acceso restringido, se filtran por las secciones asignadas a cada usuario y no se modifican los registros de origen. La solución OPP-S trata información de seguridad física de las instalaciones (ubicación de cámaras, controles de acceso y alarmas), por lo que sus planos indicados, sus documentos consolidados y sus correos deben tratarse como información de uso interno. La aplicación de revisión de planos procesa los documentos localmente en la computadora del revisor, sin enviarlos a servicios externos, y guarda sus resultados en carpetas que el propio usuario elige."))
a(("h2", "7.4 Prevención de pérdida de datos y límites de la plataforma"))
a(("p", "Las aplicaciones cumplen las directivas de prevención de pérdida de datos del entorno. Los flujos deben operar dentro de los límites de la plataforma {cite:MS_Limits}, en particular los del conector de correo, de 100 envíos por día y 5 cada 5 minutos por conexión, y los de las consultas no delegables de Power Apps, de 500 filas en la configuración actual {cite:MS_Delegation}. El crecimiento de las listas y de las bibliotecas debe acompañarse de índices en las columnas de filtrado y de la revisión de las consultas no delegables."))
a(("h2", "7.5 Respaldo y recuperación"))
a(("p", "Antes de cada cambio se respaldaron las definiciones de los flujos, el código de las pantallas, los scripts de Office y, en el caso de OPP-S, el contenido de SharePoint. La plataforma conserva el historial de versiones publicadas de las aplicaciones, que permite restaurar una versión anterior, y los scripts de Office pueden restaurarse reemplazando su contenido con la copia respaldada, sin modificar los flujos. La aplicación de revisión de planos conserva un archivo comprimido por versión relevante. Se recomienda formalizar estos respaldos en un repositorio institucional con control de versiones."))

C8 = []
a = C8.append
a(("h1", "8. GUÍA DE OPERACIÓN Y MANTENIMIENTO"))
a(("h2", "8.1 Tareas periódicas"))
a(("tabla", "Tareas periódicas de operación", [3000, 1800, 3840], ["Tarea", "Frecuencia", "Cómo se realiza"], [
    ["Revisar las ejecuciones fallidas de los flujos", "Diaria", "Historial de ejecuciones de Power Automate; configurar alertas de error para recibir un aviso inmediato."],
    ["Revisar las ejecuciones que esperan respuesta", "Semanal", "Ejecuciones en curso de los flujos de marcaciones con más de una semana; recordar al supervisor la tarjeta pendiente o cancelar la ejecución."],
    ["Verificar el volumen de correos", "Mensual", "Comparar el número de correos enviados con los límites del conector."],
    ["Depurar archivos y carpetas de prueba", "Mensual", "Enviar a la papelera los proyectos y archivos de prueba que ya no se necesiten."],
    ["Actualizar la lista de feriados", "Anual", "Revisar las fechas fijas del script de depuración de marcaciones."],
    ["Revisar usuarios y roles", "Trimestral", "Listas de usuarios y encargados; retirar a quienes ya no participan."],
], "Elaboración propia."))
a(("h2", "8.2 Procedimientos frecuentes"))
a(("h5", "Agregar una sección a la revisión automática de marcaciones"))
a(("numerada", [
    "Respaldar la definición de un flujo existente de la familia v6.",
    "Guardar una copia con el nombre de la nueva sección y ajustar la variable de sección, el caso del identificador del equipo de Teams y la hora de la recurrencia.",
    "Registrar en la lista de configuración el supervisor, la sección, la recurrencia y la próxima fecha.",
    "Agregar la sección a las listas de la aplicación y asignarla a los usuarios que deben ver sus reportes.",
    "Verificar la primera ejecución y el reporte generado.",
]))
a(("h5", "Modificar un script de Office compartido"))
a(("numerada", [
    "Descargar y respaldar el archivo .osts vigente.",
    "Modificar el código, compilarlo en modo estricto y simularlo con casos límite.",
    "Probarlo en Excel Online sobre una copia de la plantilla con datos reales, en una carpeta de pruebas.",
    "Reemplazar el contenido del archivo conservando su identificador y comparar lo publicado con lo probado.",
    "Revisar el siguiente reporte generado por los flujos.",
]))
a(("h5", "Agregar un símbolo a OPP-S"))
a(("numerada", [
    "En la pantalla de símbolos, crear un símbolo genérico (forma, color y letra) o un grupo.",
    "Para un símbolo oficial, cargar el archivo SVG o el DXF exportado desde AutoCAD, revisar la conversión y guardarlo en su grupo.",
    "Verificar el símbolo en el editor con un proyecto de prueba; los símbolos ya colocados en planos anteriores no cambian.",
]))
a(("h5", "Modificar una pantalla de Power Apps"))
a(("numerada", [
    "Descargar la versión publicada vigente de la aplicación y respaldarla.",
    "Aplicar el cambio sobre esa versión, preferentemente con un generador que reemplace fragmentos exactos.",
    "Validar el YAML, el esquema, la sintaxis y los tipos de las fórmulas.",
    "Pegar la pantalla en Power Apps Studio, revisar el comprobador de aplicaciones, probar en vista previa y publicar.",
]))
a(("h2", "8.3 Puntos de atención conocidos"))
a(("p", "Las limitaciones descritas en las secciones 3.12, 5.13 y 6.14 constituyen la lista de mejoras sugeridas para las siguientes versiones. Entre ellas destacan, por su efecto en los datos, la conservación del segundo descanso y el tratamiento de las salidas marcadas al día siguiente en la solución de marcaciones, y la comparación por igualdad del correo del especialista en el filtro de la pantalla de inicio de OPP-S."))

GLOSARIO = []
a = GLOSARIO.append
a(("h1", "GLOSARIO"))
a(("tabla", "Glosario de términos técnicos", [2400, 6240], ["Término", "Definición"], [
    ["Aplicación de lienzo", "Tipo de aplicación de Power Apps en la que el diseñador ubica libremente los controles en pantallas y define su comportamiento con fórmulas Power Fx."],
    ["Biblioteca de documentos", "Contenedor de archivos de SharePoint con columnas de metadatos y control de versiones."],
    ["Delegación", "Capacidad de Power Apps de enviar un filtro u ordenamiento al origen de datos para que lo resuelva el servidor; lo no delegable se resuelve en el dispositivo sobre un número limitado de filas."],
    ["DXF", "Formato de intercambio de dibujos de AutoCAD, en texto, organizado en secciones de pares de código y valor."],
    ["Flujo de nube", "Proceso automatizado de Power Automate compuesto por un desencadenador y acciones."],
    ["Microsoft Graph", "API REST unificada de Microsoft 365; en este proyecto, para consultar turnos y marcaciones de Teams."],
    ["OCR", "Reconocimiento óptico de caracteres: conversión de texto contenido en una imagen a texto procesable."],
    ["Office Script", "Programa en TypeScript que automatiza un libro de Excel en la web y puede ejecutarse desde Power Automate."],
    ["Power Fx", "Lenguaje de fórmulas de bajo código de Power Platform, basado en Excel."],
    ["SVG", "Formato de gráficos vectoriales basado en XML, que permite combinar imágenes, formas y texto editables."],
    ["Tarjeta adaptable", "Formato de tarjeta interactiva basado en JSON que Teams presenta en un chat y que puede recoger respuestas."],
    ["timeCard / shift", "Recursos de Microsoft Graph que representan, respectivamente, una marcación de asistencia y un turno publicado en Turnos de Teams."],
    ["Trazabilidad", "Capacidad de reconstruir el historial de un registro: quién hizo cada cambio, cuándo y con qué información."],
], "Elaboración propia."))

REF = [("h1", "REFERENCIAS BIBLIOGRÁFICAS"), ("bibliografia",)]
