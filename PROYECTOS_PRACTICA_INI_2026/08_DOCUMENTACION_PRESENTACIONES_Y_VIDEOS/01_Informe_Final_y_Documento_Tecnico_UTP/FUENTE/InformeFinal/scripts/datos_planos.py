# -*- coding: utf-8 -*-
"""Datos del subproyecto 4 (RevisionPlanos 2.7.4) que usa el capítulo V del informe."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"

IND_FILAS = [
    ["4", "Versiones publicadas con instalador", "15 (de la 1.0.0 a la 2.7.4)", "12/10–03/12/2026"],
    ["4", "Puntos de la lista de verificación", "103: 71 automáticos, 27 asistidos y 5 de guarda", "03/12/2026"],
    ["4", "Campos del cajetín leídos igual a la verdad (18 PDF reales)", "193 de 201 (96 %); 40 de 40 en el control", "11/11/2026"],
    ["4", "Cotas leídas igual a la verdad (18 PDF reales)", "812 de 816 (99.5 %); 138 de 138 en el control", "11/11/2026"],
    ["4", "Cotas inventadas (leídas de más)", "0 de 815 (619 en la versión 2.3.1)", "11/11/2026"],
    ["4", "Globos detectados por la red en hojas de validación", "101 de 102, con 1 detección falsa", "30/10/2026"],
    ["4", "Cotas comparadas con lo dibujado en 30 planos nativos", "319 coinciden y 3 no coinciden", "Noviembre de 2026"],
    ["4", "Hallazgos en 29 archivos del usuario tras enfocar la vista en errores", "De 866 a 718", "03/12/2026"],
    ["4", "Tiempo de análisis", "10 s por plano en promedio; unos 5 min por un juego de 30 planos", "23/11/2026"],
]

RES_PARRAFOS = [
    ("p", "**Subproyecto 4.** La aplicación de revisión de planos se entregó con su instalador y su manual de usuario en la versión 2.7.4. Su capacidad de lectura se midió contra una verdad transcrita a mano. La Figura {fig+1} compara la proporción de datos leídos correctamente en 18 planos reales en PDF antes y después de la reorganización de la lectura por partes de la versión 2.4.0: el cajetín pasó del 40 % al 96 % y las cotas, del 47 % al 99.5 %, sin ninguna cota inventada."),
    ("fig", "Lectura de los planos frente a la verdad transcrita a mano", FIG + "fig_lectura_planos.png", 5.6, "Elaboración propia con base en los registros de pruebas de la aplicación."),
]

MEJORA_PARRAFOS = [
    ("p", "En la revisión técnica de planos, la aplicación realiza en segundos las comprobaciones repetitivas de forma (cajetín, fechas, revisiones, títulos, formato de cotas, correspondencia entre globos y lista de partes, ortografía, coherencia del juego) y presenta cada hallazgo marcado sobre la hoja, con su evidencia y su corrección propuesta. El revisor deja de recorrer visualmente cada hoja en busca de errores de forma y concentra su atención en validar los hallazgos y en los aspectos que requieren juicio de ingeniería. Además, la comparación automática de cada cota escrita con la geometría dibujada detecta un tipo de error que difícilmente se encuentra a simple vista."),
]

IMPACTO_PARRAFOS = [
    ("p", "En el subproyecto 4, el análisis de un plano toma en promedio 10 segundos, con un máximo de 26, y el de un juego de treinta planos, unos 5 minutos, mientras que la revisión visual de los mismos aspectos de forma requiere recorrer cada hoja y cada cota. La medición del ahorro real requiere registrar el tiempo de revisión con y sin la herramienta en una muestra de planos, actividad que se incluye en las recomendaciones junto con la validación de los hallazgos por un revisor de mayor experiencia."),
]

PRUEBAS_FILAS = [
    ["02/11/2026", "4", "Al unir textos del mismo renglón, el cajetín de los PDF perdía número, fecha, nombres y hoja.", "Lectura del texto tal como está escrito en el PDF (versión 2.3.1)."],
    ["11/11/2026", "4", "Con la verdad transcrita a mano, el cajetín se leía al 40 % y las cotas al 47 %, con 619 cotas inventadas.", "Lectura por partes (versión 2.4.0): 96 %, 99.5 % y 0 cotas inventadas."],
    ["12/11/2026", "4", "La lista general de la primera versión producía hallazgos falsos en planos ACP sin cierta etiqueta.", "Lista general desactivada; se conserva la de Diseño de Máquinas (versión 2.6.1)."],
    ["24/11/2026", "4", "Las marcas de los hallazgos tapaban la tinta del plano en las zonas pequeñas.", "Recuadros finos y números de tamaño fijo: la tinta tapada bajó 99 % a ×2 y 100 % a ×4."],
    ["03/12/2026", "4", "La lista de hallazgos mezclaba errores con prácticas que el plano modelo sí sigue.", "Plano modelo de referencia y vista centrada en los errores: de 866 a 718 hallazgos en 29 archivos."],
]

VALIDACION_PARRAFOS = [
    ("p", "En el subproyecto 4, la validación se apoyó en conjuntos independientes. El detector de símbolos encontró 101 de 102 globos, 12 de 13 marcos de tolerancia geométrica y 9 de 9 símbolos de dato en hojas que no se usaron para entrenarlo, con una precisión agregada de 0.976 y una sensibilidad de 0.984; su punto débil son los símbolos de soldadura, con una sensibilidad de 0.451 en símbolos sintéticos. La lectura de los PDF frente al dibujo nativo coincidió en 90 de 90 campos del cajetín y en 261 de 262 cotas en diez planos, y los escaneos simulados a 200 ppp leyeron correctamente 48 de 48 campos del cajetín y 132 de 184 cotas (72 %), lo que confirma que las cotas de los escaneos son el principal margen de mejora."),
]

COMPARACION_FILAS = [
    ["Revisión de forma de los planos", "Visual, hoja por hoja, sin lista común aplicada de forma sistemática.", "Lista de 103 puntos aplicada en segundos, con hallazgos marcados sobre la hoja."],
    ["Coherencia de un juego de planos", "Comparación manual entre planos.", "Cruces automáticos de lista de planos, materiales, referencias, revisiones y ortografía."],
    ["Registro de las observaciones", "Notas en documentos o sobre el plano.", "Reportes PDF y Excel con evidencia, corrección propuesta y validación del revisor."],
]

UX_PARRAFOS = [
    ("p", "En la aplicación de revisión de planos, la retroalimentación de los usuarios guió los cambios de las últimas versiones: la interfaz se simplificó a tres pantallas, las marcas se hicieron más finas para no tapar el plano, se agregó la información general en español e inglés y, a pedido del usuario, la vista se centró en los errores y se tomó un plano real como modelo de referencia. La validación formal de los criterios por un revisor de mayor experiencia, que permitirá medir la precisión de cada regla, es el primer paso del plan de continuidad de la aplicación."),
]

CONCLUSION = ("La aplicación de revisión de planos demostró que la visión artificial y el análisis automatizado de documentos pueden apoyar la revisión técnica: lee los planos en sus formatos reales con una exactitud medida del 96 % en el cajetín y del 99.5 % en las cotas de los PDF, aplica una lista de 103 puntos y entrega hallazgos trazables, sin sustituir el juicio del revisor ni emitir dictámenes de conformidad.")

RECOMENDACIONES = [
    "En la aplicación de revisión de planos, completar la validación de los hallazgos por un revisor de mayor experiencia para medir la precisión de cada regla, ampliar la verdad transcrita a más formatos de cajetín, mejorar la lectura de cotas en escaneos y la detección de soldaduras, y firmar el instalador con el certificado institucional.",
]

ANEXO = [
    ("h2", "Anexo E. Módulos de la aplicación de revisión de planos"),
    ("tabla", "Módulos principales de la aplicación de revisión de planos", [2300, 6340], ["Módulo o grupo", "Responsabilidad"], [
        ["Interfaz (`ui`)", "Ventana principal, pantallas de análisis, hallazgos y configuración, visor de la hoja con marcas y trabajo en segundo plano."],
        ["Motor (`motor.py`)", "Orquesta el análisis de un plano, de un juego y el reanálisis; guarda el modelo, las hojas anotadas y los hallazgos."],
        ["Carga (`documento.py`, `inventor.py`, `dxf.py`, `imagenes.py`)", "Abre cada formato y lo convierte en hojas con texto, trazos e imagen."],
        ["OCR y lectura de escaneos (`ocr.py`, `orientacion.py`, `relectura.py`, `contraste.py`)", "OCR de Windows en mosaicos, corrección del giro, segunda lectura por celdas y recortes, y contraste de cada dato del PDF con lo impreso."],
        ["Estructura de la hoja (`zonas.py`, `tablas.py`, `notas.py`, `vistas.py`, `acotado.py`, `globos.py`, `marco.py`, `unidades.py`)", "Tablas, notas, tolerancias, vistas con escala, cotas, globos, zonas del marco y unidades."],
        ["Datos del plano (`cajetin.py`, `revisiones.py`, `cotas.py`, `fechas.py`)", "Campos del cajetín, tabla de revisiones, interpretación de cotas y tolerancias, y fechas."],
        ["Símbolos (`simbolos.py`, `detector.py`)", "Símbolos vectoriales y de Inventor, y detector con la red neuronal en formato ONNX."],
        ["Verificación (`lista_dm.py`, `reglas_dm.py`, `referencia.py`, `ingenieria.py`, `verificacion.py`, `partes.py`, `juego.py`, `comparar.py`, `ortografia.py`)", "Lista de 103 puntos y sus reglas, plano modelo, reglas de ingeniería, estado de cada dato, inventario de partes, cruces del juego, comparación de revisiones y ortografía."],
        ["Persistencia (`datos.py`, `modelos.py`, `modelo_plano.py`, `rutas.py`)", "Base SQLite, clases de datos, modelo JSON del plano y configuración."],
        ["Salida (`reporte.py`, `marcas.py`)", "Reportes PDF, Excel y Markdown y disposición de las marcas sobre la hoja."],
    ], "Elaboración propia con base en el código fuente de la versión 2.7.4."),
]
