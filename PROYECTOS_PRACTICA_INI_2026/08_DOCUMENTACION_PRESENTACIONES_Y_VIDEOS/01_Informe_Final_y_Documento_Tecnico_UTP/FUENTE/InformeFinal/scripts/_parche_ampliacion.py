# -*- coding: utf-8 -*-
"""Inserta cronograma, tablas de datos, símbolos, lista de verificación, detector y cumplimiento de objetivos."""
import os
os.chdir("D:/ClaudeTemp/InformeFinal/scripts")


def parche(archivo, ancla, nuevo, antes=True):
    s = open(archivo, encoding="utf-8").read()
    if nuevo.strip() in s:
        print("ya aplicado:", archivo, ancla[:40])
        return
    assert s.count(ancla) == 1, (archivo, ancla[:60], s.count(ancla))
    s = s.replace(ancla, (nuevo + ancla) if antes else (ancla + nuevo))
    open(archivo, "w", encoding="utf-8").write(s)
    print("ok:", archivo, ancla[:40])


# (a) cronograma ejecutado en 4.1
parche("informe_p2_marc.py", 'a(("h2", "4.2 Fases de cada proyecto"))',
'''a(("p", "La Figura {fig+1} muestra el cronograma ejecutado. Los subproyectos 1 y 3 se desarrollaron durante el primer bloque y el inicio del segundo, y el subproyecto 4, durante el segundo bloque. Después del cierre formal de la práctica, el 30 de octubre de 2026, las tres soluciones continuaron en operación y recibieron mejoras de consolidación hasta principios de diciembre."))
a(("fig", "Cronograma ejecutado de los subproyectos documentados", FIG + "fig_cronograma_ejecutado.png", 6.0, "Elaboración propia con base en el registro de versiones de las soluciones."))
''')

# (b) estructuras de datos de marcaciones
parche("informe_p2_marc.py", 'a(("h4", "Versión funcional y pruebas con usuarios"))',
'''a(("p", "El diseño de la solución se apoyó en las estructuras de datos de la Tabla {tab+1}. La configuración de cada sección determina el período que procesa su flujo: con recurrencia semanal, por ejemplo, el flujo procesa cada lunes los siete días anteriores y programa la siguiente fecha una semana después."))
a(("tabla", "Estructuras de datos de la solución de marcaciones", [2500, 3700, 2440], ["Estructura", "Contenido", "Uso"], [
    ["Configuración por sección (lista)", "Supervisor, sección, recurrencia (diaria, semanal, bisemanal o quincenal) y próxima fecha; campos equivalentes para los reportes de horas.", "Los flujos la leen para decidir si procesan un período y la actualizan."],
    ["Usuarios y roles (lista)", "Persona, secciones asignadas (incluido el rol de administrador) y correo.", "La aplicación filtra los reportes por las secciones del usuario."],
    ["Biblioteca de reportes", "Un libro por sección y período en carpetas por año, semana y sección, con estado, fechas, sección, tipo y enlace.", "Repositorio central de los reportes de marcaciones y de horas."],
    ["Tabla del reporte (Excel)", "29 columnas: fecha, colaborador, entrada, salida, turno, descansos, horas calculadas con fórmulas, notas, día libre, identificador y marcas de control.", "Una fila por marcación; el identificador es la clave de todas las correcciones."],
    ["Respuestas de Microsoft Graph", "Marcaciones con entrada, salida, descansos y notas; turnos con inicio y fin.", "Origen de los datos de cada período."],
], "Elaboración propia."))
''')

# (c) simbología de OPP-S
parche("informe_p2_opps.py", 'a(("p", "La solución se automatiza con diecisiete flujos de Power Automate',
'''a(("p", "La simbología del editor se organiza en carpetas, como resume la Tabla {tab+1}. Los símbolos estándar se dibujan en blanco y negro con un halo que los hace legibles sobre cualquier plano; OPP-S puede crear además símbolos genéricos (forma, color y letra), grupos y símbolos oficiales importados desde archivos SVG o desde AutoCAD, sin modificar la aplicación. Al cambiar el dibujo de un símbolo se genera un código nuevo, de modo que los planos ya indicados conservan su aspecto."))
a(("tabla", "Simbología de dispositivos de seguridad del editor OPP-S", [2200, 6440], ["Carpeta", "Símbolos"], [
    ["Control de acceso (10)", "Lector de tarjeta, lector biométrico, cerradura electrónica, pulsador, luz estroboscópica, torniquete, cámara con intercomunicador, barrera vehicular, detector de lazo vehicular y dispositivo de salida."],
    ["Alarma (10)", "Sensor de contacto de ventana, sensor de vibración o impacto, detector de rotura de vidrio, sensor de contacto de puerta, sirena o bocina, dispositivo de tecnología dual, contacto de superficie, teclado de alarma, botón de pánico y detector infrarrojo."],
    ["Video (2)", "Cámara CCTV y cámara PTZ."],
    ["Grupos de la lista", "Grupos creados por OPP-S con sus símbolos oficiales en SVG, cargados desde archivo o desde AutoCAD."],
    ["Otros símbolos", "Símbolos genéricos activos y los ocho símbolos originales de la primera versión, que se conservan para los planos ya indicados."],
], "Elaboración propia con base en el código de la aplicación."))
''')

# (d) composición de la lista de verificación
p = open("informe_p2_planos.py", encoding="utf-8").read()
p = p.replace("La lista de verificación de Diseño de Máquinas tiene 103 puntos agrupados en quince secciones:",
              "La lista de verificación de Diseño de Máquinas tiene 103 puntos agrupados en quince secciones (Tabla {tab+1}):")
open("informe_p2_planos.py", "w", encoding="utf-8").write(p)
parche("informe_p2_planos.py", 'a(("p", "La aplicación se organiza en tres pantallas.',
'''a(("tabla", "Composición de la lista de verificación de Diseño de Máquinas", [3240, 1350, 1350, 1350, 1350], ["Sección", "Puntos", "Automático", "Asistido", "Guarda"], [
    ["A. Identificación", "5", "2", "3", "0"],
    ["B. Hoja y cajetín", "11", "10", "1", "0"],
    ["C. Vistas y cortes", "9", "4", "5", "0"],
    ["D. Escalas", "6", "3", "2", "1"],
    ["E. Cotas y unidades", "17", "11", "5", "1"],
    ["F. Tolerancias", "8", "7", "0", "1"],
    ["G. Soldadura", "5", "2", "2", "1"],
    ["H. Lista de partes", "8", "6", "2", "0"],
    ["I. Notas", "7", "6", "1", "0"],
    ["J. Pintura", "3", "2", "0", "1"],
    ["K. Hidráulica", "7", "2", "5", "0"],
    ["L. Revisiones", "3", "3", "0", "0"],
    ["N. Calidad del texto", "5", "5", "0", "0"],
    ["M. Juego de planos", "8", "8", "0", "0"],
    ["Revisión con inteligencia artificial (inactiva)", "1", "0", "1", "0"],
    ["**Total**", "**103**", "**71**", "**27**", "**5**"],
], "Elaboración propia con base en la definición de la lista de verificación."))
a(("p", "La lista tiene dos perfiles: el de la Guía ACP 2025, para planos nuevos, con 101 puntos activos, y el de planos históricos, con 95, que no exige prácticas que no regían cuando se dibujaron los planos antiguos. Desde la versión 2.7.4, cada hoja se compara además con diecisiete elementos de un plano real tomado como modelo, y las prácticas que ese modelo sigue dejan de reportarse como hallazgos."))
''')

# (d2) desempeño del detector
parche("informe_p2_planos.py", 'a(("p", "Las pruebas se organizaron en una batería de regresión',
'''a(("p", "La Tabla {tab+1} resume el desempeño del detector de símbolos en las seis hojas reales de validación, que no se usaron para entrenarlo, y en recortes con símbolos sintéticos."))
a(("tabla", "Desempeño del detector de símbolos", [3400, 1300, 1300, 1300, 1340], ["Conjunto y clase", "Verdad", "Aciertos", "Falsas", "Sensibilidad"], [
    ["Hojas reales · globo", "102", "101", "1", "0.99"],
    ["Hojas reales · marco GD&T", "13", "12", "1", "0.92"],
    ["Hojas reales · símbolo de dato", "9", "9", "1", "1.00"],
    ["Sintéticos · globo, marco y dato", "670", "602", "33", "0.90"],
    ["Sintéticos · soldadura", "162", "73", "3", "0.45"],
    ["Sintéticos · proyección", "241", "235", "1", "0.98"],
], "Elaboración propia con base en el informe de validación del modelo."))
''')

# (e) cumplimiento de los objetivos específicos
parche("informe_p3.py", 'a(("h2", "Aspectos y cursos de la carrera aplicados"))',
'''a(("h2", "Cumplimiento de los objetivos específicos"))
a(("p", "La Tabla {tab+1} resume la evidencia del cumplimiento de cada objetivo específico planteado en el anteproyecto."))
a(("tabla", "Cumplimiento de los objetivos específicos", [700, 3000, 4940], ["N.º", "Objetivo", "Evidencia de cumplimiento"], [
    ["1", "Analizar los procesos actuales.", "Diagnóstico de cuatro procesos (secciones 1.7 y 3.1), actividades manuales identificadas y mapeo del estado actual de tres de ellos (sección 3.3)."],
    ["2", "Levantar y documentar requerimientos y modelar procesos as-is y to-be.", "Requerimientos funcionales y no funcionales de los tres subproyectos documentados y diagramas de los procesos actual y propuesto (sección 4.2)."],
    ["3", "Diseñar soluciones con trazabilidad, consistencia y centralización.", "Arquitecturas y modelos de datos de las tres soluciones, repositorios centrales, trazabilidad por cambio de estado y registro de validaciones (sección 4.2 y documento técnico)."],
    ["4", "Desarrollar aplicaciones y prototipos con Power Platform y Python.", "Dos aplicaciones de lienzo, treinta y tres flujos principales, trece scripts de Office y una aplicación de escritorio en Python con su instalador."],
    ["5", "Implementar validación automática y control de calidad.", "Reglas de validación de marcaciones, aprobación por imagen y documento consolidado en OPP-S, y lista de 103 puntos con certeza por dato en la revisión de planos."],
    ["6", "Evaluar el desempeño con usuarios reales.", "Operación continua con datos reales, proyectos piloto, validación cruzada de tres semanas de marcaciones y medición de la lectura contra verdad transcrita (Capítulo V)."],
    ["7", "Documentar resultados y funcionalidades.", "Este informe, el documento técnico complementario y los manuales de usuario de OPP-S (41 páginas) y de la aplicación de revisión de planos (9 páginas)."],
], "Elaboración propia."))
''')
