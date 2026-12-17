# -*- coding: utf-8 -*-
"""Datos generales del manual (identidad, partes, guía rápida, avisos y control de versiones).
Edite este archivo y vuelva a ejecutar compilar.py y generar_pdf.py."""

CONFIG = {
    'titulo': 'Manual Formlabs Form 3+',
    'titulo_portada': 'FORMLABS FORM 3+',
    'subtitulo': 'Manual de Operación, Mantenimiento Preventivo, Correctivo, Diagnóstico y Posprocesado',
    'institucion': 'Autoridad del Canal de Panamá',
    'division': 'División de Ingeniería',
    'laboratorio': 'Laboratorio de impresión 3D',
    'autor': 'Kelly Reyes',
    'version': '1.0',
    'fecha': '2026-12-14',
    'idioma': 'Español',
    'equipo': 'Formlabs Form 3+ (impresora de estereolitografía de baja fuerza, LFS)',
    # Imagen de portada: id de una imagen registrada en fuente/datos/fotos_*.json
    'portada': 'eq-form3plus-hero',
    # URL donde se publicará el manual. Mientras esté vacía, el QR se muestra como espacio reservado.
    'url_publicacion': '',
    'guiaRapida': [
        {'t': 'Use el equipo de protección', 'd': 'Guantes de nitrilo y gafas de seguridad para manipular resina, piezas sin curar y solventes. Trabaje en un área ventilada.', 'ref': '#cap-4', 'refT': 'Capítulo 4'},
        {'t': 'Inspeccione el tanque', 'd': 'Película sin rayas, perforaciones ni restos curados; resina sin partículas. Ante dudas, no imprima.', 'ref': '#cap-8', 'refT': 'Capítulo 8'},
        {'t': 'Prepare el cartucho', 'd': 'Agite bien el cartucho antes de cada impresión, retire la cubierta naranja de la válvula (nunca la válvula de goma), insértelo y abra la tapa de ventilación.', 'ref': '#cap-7', 'refT': 'Capítulo 7'},
        {'t': 'Instale una plataforma limpia y seca', 'd': 'Sin resina curada ni restos de solvente en la superficie de impresión.', 'ref': '#cap-10', 'refT': 'Capítulo 10'},
        {'t': 'Prepare el trabajo en PreForm', 'd': 'Material y versión correctos, orientación, soportes y revisión de errores antes de enviar.', 'ref': '#cap-16', 'refT': 'Capítulo 16'},
        {'t': 'Inicie y supervise la impresión', 'd': 'Confirme en la pantalla táctil el material y el tanque; supervise las primeras capas.', 'ref': '#cap-19', 'refT': 'Capítulo 19'},
        {'t': 'Retire las piezas con seguridad', 'd': 'Con guantes, sobre una superficie protegida; evite que gotee resina en la impresora.', 'ref': '#cap-20', 'refT': 'Capítulo 20'},
        {'t': 'Lave y cure según el material', 'd': 'Tiempos y temperaturas solo de la tabla oficial del material y del equipo que usa. Deje secar por completo antes de curar.', 'ref': '#cap-21', 'refT': 'Capítulos 21 y 22'},
        {'t': 'Registre el trabajo y el mantenimiento', 'd': 'Anote incidencias, cambios de tanque, cartucho o solvente en el registro del laboratorio.', 'ref': '#cap-38', 'refT': 'Capítulo 38'},
    ],
    'detengase': 'Detenga el trabajo, no manipule el interior y avise al responsable del laboratorio si observa humo, olor a quemado, chispas, '
                 'resina derramada sobre la electrónica o fuera del tanque, cables o conectores dañados, la cubierta dañada o un mensaje de error '
                 'que no puede resolver con el capítulo 31. No desactive sensores, interbloqueos ni protecciones del láser.',
    'comoUsar': (
        '<ul>'
        '<li><b>Buscar:</b> pulse <kbd>Ctrl</kbd> + <kbd>K</kbd> o la barra superior y escriba un síntoma, un mensaje de la pantalla o un componente.</li>'
        '<li><b>Capítulos:</b> el menú lateral agrupa los 41 capítulos en 9 partes. Cada capítulo tiene índice, procedimientos con casillas por paso y listas de verificación.</li>'
        '<li><b>Herramientas:</b> mapa de componentes, simulador LFS, selector de resinas, asistente de lavado y curado, diagnóstico, códigos de error, defectos, calendario y registro de mantenimiento, inventario, accesorios y calculadora de costos.</li>'
        '<li><b>Marcas de procedencia:</b> <span class="tag oficial">Oficial</span> indica información de Formlabs; <span class="tag acp">Recomendación del laboratorio</span> indica prácticas internas; <span class="tag verificar">Pendiente de confirmar</span> indica datos que deben confirmarse en el equipo o con el fabricante.</li>'
        '<li><b>Niveles de intervención:</b> <span class="tag nivel-op">Operador</span>, <span class="tag nivel-tec">Técnico capacitado</span> y <span class="tag nivel-srv">Servicio especializado</span>.</li>'
        '<li><b>Datos locales:</b> casillas, registros, inventarios y estimaciones se guardan solo en este navegador y no se sincronizan entre computadoras. Exporte respaldos (CSV o JSON) con regularidad.</li>'
        '<li><b>PDF:</b> la misma información está en <i>01_Manual_PDF</i> para imprimir o consultar sin navegador.</li>'
        '</ul>'),
    'avisos': (
        '<p>Este manual es una herramienta interna de capacitación y consulta del laboratorio. Complementa, y no sustituye, la documentación oficial de Formlabs, '
        'las fichas de datos de seguridad (SDS) de cada producto y las normas de seguridad de la institución. Ante cualquier diferencia, prevalece la documentación oficial vigente.</p>'
        '<p>El manual no se conecta con la impresora, no controla el equipo, no lee sensores y no envía comandos. Los registros que usted guarda son manuales.</p>'
        '<p>Formlabs, Form 3+, PreForm, Form Wash, Form Cure, Dashboard y los nombres de sus materiales son marcas de Formlabs. Las imágenes oficiales se reproducen con crédito '
        '«© Formlabs» para capacitación interna; confirme los permisos antes de cualquier distribución externa. Los vídeos se enlazan desde sus canales originales.</p>'
        '<p>Precios y disponibilidad: solo se muestran los publicados por fuentes verificables, con fecha de consulta. Cambian con el tiempo; confirme con el proveedor antes de comprar.</p>'
        '<p>Residuos: gestione resina, piezas sin curar, solventes usados y materiales contaminados según la SDS y las disposiciones ambientales de la institución. No vierta resina ni solventes al desagüe.</p>'),
    'versiones': [
        {'v': '1.0', 'f': '2026-12-14', 'd': 'Primera edición completa: 41 capítulos, manual interactivo HTML y PDF. Fuentes consultadas del 2026-12-03 al 2026-12-14.', 'r': 'Kelly Reyes'},
    ],
}

PARTES = [
    {'id': 'I', 'titulo': 'Fundamentos, seguridad y puesta en marcha', 'caps': [1, 2, 3, 4, 5, 6]},
    {'id': 'II', 'titulo': 'Sistema de resina', 'caps': [7, 8, 9, 10, 11]},
    {'id': 'III', 'titulo': 'Materiales', 'caps': [12, 13, 14]},
    {'id': 'IV', 'titulo': 'Software PreForm', 'caps': [15, 16, 17, 18]},
    {'id': 'V', 'titulo': 'Operación y posprocesado', 'caps': [19, 20, 21, 22, 23]},
    {'id': 'VI', 'titulo': 'Calibración y mantenimiento', 'caps': [24, 25, 26, 27]},
    {'id': 'VII', 'titulo': 'Diagnóstico y conectividad', 'caps': [28, 29, 30, 31, 32]},
    {'id': 'VIII', 'titulo': 'Accesorios, gestión y registros', 'caps': [33, 34, 35, 36, 37, 38]},
    {'id': 'IX', 'titulo': 'Referencias', 'caps': [39, 40, 41]},
]
