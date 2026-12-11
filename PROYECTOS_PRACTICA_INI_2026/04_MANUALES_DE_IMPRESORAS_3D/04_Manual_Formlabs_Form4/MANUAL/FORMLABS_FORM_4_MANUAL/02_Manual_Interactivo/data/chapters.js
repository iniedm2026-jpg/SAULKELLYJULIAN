/* Capítulos del manual. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.chapters = [
 {
  "n": 1,
  "id": "introduccion",
  "icon": "book",
  "nivel": "Todos",
  "titulo": "Introducción, objetivo y alcance",
  "resumen": "Qué es la Formlabs Form 4, cómo funciona su motor de impresión Low Force Display (LFD), qué aplicaciones tiene en la División de Ingeniería y qué limitaciones presenta la impresión con resina.",
  "secciones": [
   {
    "id": "1.1",
    "t": "Objetivo y alcance de este manual",
    "p": "Este manual interno reúne, en español, la información oficial de Formlabs necesaria para operar la Form 4 de forma segura en la División de Ingeniería. No sustituye el manual del fabricante ni las hojas de datos de seguridad (SDS).",
    "items": [
     "Formlabs exige leer y comprender el manual de instrucciones y sus indicaciones de seguridad antes de usar la Form 4 [oficial]",
     "El alcance es la impresora Form 4; la Form 4B solo se menciona cuando el artículo oficial indica que aplica [oficial]",
     "No se incluyen procedimientos de Form 2, Form 3 ni Form 4L, aunque algunos artículos de Formlabs cubren varias generaciones [ACP]",
     "Cada dato lleva una etiqueta: [oficial], [SDS], [TDS], [ACP] (recomendación propuesta, no aprobada), [opcional], [verificar] y [tecnico] (solo técnico autorizado) [ACP]",
     "Los nombres de menús y mensajes de la pantalla se conservan en inglés, tal como aparecen en el equipo, con su traducción entre paréntesis la primera vez [ACP]",
     "Las recomendaciones institucionales marcadas [ACP] son propuestas: deben ser revisadas por la jefatura, Seguridad y Ambiente y Tecnología antes de adoptarse [ACP]",
     "Ante cualquier discrepancia entre este manual y la documentación vigente de Formlabs o la SDS del lote en uso, prevalece la documentación oficial [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Manuals-and-documentation/"
    ],
    "fotos": [
     "C01-01"
    ]
   },
   {
    "id": "1.2",
    "t": "¿Qué es la Formlabs Form 4?",
    "p": "La Form 4 es una impresora 3D de resina de escritorio. Formlabs la clasifica como estereolitografía enmascarada (MSLA) con un motor de impresión propio llamado Low Force Display™ (LFD).",
    "items": [
     "Tecnología: Masked Stereolithography (MSLA, estereolitografía enmascarada) [oficial]",
     "Motor de impresión: Low Force Display™ (LFD) [oficial]",
     "Componentes clave del motor: Backlight Unit (unidad de retroiluminación), Light Processing Unit 4 (LPU 4), Release Texture, tanque de resina de película flexible, sistemas de control inteligente y manejo automático de resina de alta velocidad [oficial]",
     "Volumen de impresión: 20,0 × 12,5 × 21,0 cm (5,3 litros) [oficial]",
     "Usa un cartucho de resina (Resin Cartridge V2) que dosifica automáticamente la resina en el tanque [oficial]",
     "La Form 4 no imprime materiales biocompatibles; la Form 4B sí, tras registrar una licencia de materiales biocompatibles con conexión temporal a internet [oficial]",
     "El modelo del equipo puede confirmarse en la pantalla en Settings › General › About this printer (Configuración › General › Acerca de esta impresora), campo Model [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C01-02"
    ]
   },
   {
    "id": "1.3",
    "t": "Cómo funciona: del archivo a la pieza",
    "p": "La pieza se construye capa por capa, cabeza abajo, sobre la plataforma de impresión que desciende al tanque de resina. La luz atraviesa la película del fondo del tanque y solidifica cada capa.",
    "items": [
     "El modelo se prepara en PreForm (orientación, soportes) y se envía a la impresora como archivo FORM [oficial]",
     "Antes de imprimir, la impresora llena el tanque desde el cartucho, calienta y mezcla la resina y verifica que no haya residuos [oficial]",
     "La resina se calienta automáticamente entre 25 y 45 °C según el material [oficial]",
     "La Backlight Unit (60 LED de longitud de onda uniforme, 405 nm) ilumina la LPU 4, una pantalla LCD que deja pasar la luz solo donde debe curarse cada capa [oficial]",
     "La Release Texture de la LPU evita la succión entre la película del tanque y la LPU y reduce las fuerzas de despegue entre capas [oficial]",
     "En la fase de compresión («squish phase»), la plataforma desciende al tanque para formar cada capa; la impresora detecta residuos en esta fase [oficial]",
     "El mezclador homogeneiza la resina y verifica la presencia de residuos entre capas [oficial]",
     "Al terminar, la pieza requiere lavado, secado, poscurado y retiro de soportes según el material [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C01-03",
     "C01-04"
    ]
   },
   {
    "id": "1.4",
    "t": "Ventajas anunciadas por el fabricante",
    "items": [
     "Velocidad de hasta 100 mm/h (máximo, con Fast Model Resin a 200 µm) y 45 mm/h de promedio con resinas de uso general [oficial]",
     "Resolución XY de 50 µm con antialiasing preajustado para resolución subpíxel [oficial]",
     "Fiabilidad del 99 %, medida por un laboratorio independiente según Formlabs [oficial]",
     "Manejo automático de resina: el cartucho se inserta por detrás y la impresora dosifica, calienta y mezcla la resina [oficial]",
     "Seis sensores para controlar temperatura de la resina, nivel de resina, fuerzas de impresión y estado de impresión [oficial]",
     "Soportes generados automáticamente y de retiro con poca fuerza («light-touch») [oficial]",
     "Compatibilidad con materiales Formlabs y con materiales de terceros mediante Open Material Mode [oficial]",
     "Estas cifras son valores anunciados en condiciones de prueba del fabricante; el rendimiento real depende del material, la geometría y la altura de capa [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C01-05"
    ]
   },
   {
    "id": "1.5",
    "t": "Aplicaciones en la División de Ingeniería del Canal de Panamá",
    "p": "Los ejemplos siguientes son propuestas de uso. Antes de emplear una pieza impresa en una función real, verifique la idoneidad del material con su ficha TDS y con el responsable técnico del proyecto.",
    "items": [
     "Prototipado: validación rápida de forma y encaje de carcasas, soportes y piezas de equipos antes de fabricarlas por métodos convencionales [ACP]",
     "Maquetas: modelos a escala de estructuras, compuertas o componentes para revisiones de diseño y presentaciones [ACP]",
     "Piezas de ingeniería: modelos de verificación dimensional y de interferencias para proyectos de mantenimiento [ACP]",
     "Piezas funcionales: componentes de uso no crítico impresos con resinas de ingeniería, siempre que la TDS del material respalde la aplicación [ACP]",
     "Herramientas y accesorios: plantillas, guías de montaje y fijaciones de taller de baja exigencia mecánica [ACP]",
     "Modelos de precisión: piezas con detalles finos, aprovechando la resolución XY de 50 µm [oficial]",
     "Formlabs advierte que el usuario debe verificar de forma independiente la idoneidad de la fabricación aditiva, del equipo y de los materiales para cada aplicación antes de usarlos [oficial]",
     "No utilice piezas impresas en funciones críticas de seguridad, estructurales u operativas del Canal sin evaluación y aprobación de ingeniería [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/"
    ],
    "fotos": [
     "S01-01"
    ]
   },
   {
    "id": "1.6",
    "t": "Limitaciones de la impresión con resina",
    "items": [
     "Toda pieza requiere posprocesado: lavado con solvente, secado, poscurado y retiro de soportes [oficial]",
     "La resina líquida sin curar irrita la piel y los ojos y puede provocar reacción alérgica cutánea; exige EPP y manejo químico controlado [SDS]",
     "Los solventes de lavado y la resina contaminada deben eliminarse como residuos según la normativa local [oficial]",
     "El tamaño real alcanzable puede ser algo menor que el volumen de impresión por contracción y orientación [oficial]",
     "Para retirar trabajos de más de 19,0 cm de altura debe retirarse el tanque de resina; PreForm advierte cuando se supera ese límite [oficial]",
     "Las piezas pueden deformarse (alabeo, contracción, «bat-winging») si la orientación o los soportes no son adecuados [oficial]",
     "Las superficies impresas paralelas a la plataforma pueden mostrar ligeros hoyuelos por la Release Texture de la LPU [oficial]",
     "Las propiedades mecánicas dependen del material y de seguir sus parámetros oficiales de lavado y poscurado [TDS]",
     "La disponibilidad de alturas de capa varía según el material [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Disposing-of-resin/"
    ],
    "fotos": [
     "C01-06",
     "C01-07"
    ]
   },
   {
    "id": "1.7",
    "t": "Niveles de usuario y responsabilidades",
    "p": "El manual distingue niveles de autorización. La asignación de personas a cada nivel es una propuesta institucional.",
    "items": [
     "No abra la impresora ni investigue componentes internos salvo bajo la guía de Formlabs o de un revendedor autorizado [oficial]",
     "Cada usuario debe completar la capacitación interna antes de operar el equipo sin supervisión [ACP]",
     "Las guías de reparación de Formlabs exigen desconectar el cable de alimentación y esperar cinco minutos antes de intervenir; nunca se retiran paneles con el equipo conectado [tecnico]",
     "Ante derrames extensos o resina dentro de la impresora, contacte a Formlabs Support o al revendedor autorizado y envíe fotografías [oficial]",
     "Registre en la bitácora del equipo quién realizó cada tarea y con qué nivel de autorización [ACP]"
    ],
    "tabla": {
     "cab": [
      "Nivel",
      "Puede realizar",
      "Etiqueta"
     ],
     "filas": [
      [
       "Usuario nuevo",
       "Consultar el manual, observar la operación bajo supervisión, preparar modelos en PreForm",
       "[ACP]"
      ],
      [
       "Operador capacitado",
       "Encender y apagar, insertar consumibles, imprimir, lavar y curar, limpieza y mantenimiento de usuario descritos por Formlabs",
       "[ACP]"
      ],
      [
       "Técnico autorizado",
       "Reparaciones que exigen retirar paneles: LPU, Backlight Unit, placa base, SOM, fuente de alimentación, pantalla",
       "[tecnico]"
      ],
      [
       "Personal de Seguridad y Ambiente",
       "Validar EPP, ventilación, almacenamiento de químicos, respuesta a derrames y gestión de residuos",
       "[ACP]"
      ],
      [
       "Soporte oficial Formlabs o revendedor autorizado",
       "Diagnóstico de errores persistentes, derrames dentro del equipo, garantía y repuestos",
       "[oficial]"
      ]
     ],
     "nota": "Formlabs indica que el mantenimiento de sus equipos solo debe realizarlo una persona cualificada y capacitada, y que las reparaciones no autorizadas pueden dañar el equipo y anular la garantía."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/"
    ]
   }
  ]
 },
 {
  "n": 2,
  "id": "seguridad",
  "icon": "shield",
  "nivel": "Todos",
  "titulo": "Seguridad y manejo de productos químicos",
  "resumen": "Capítulo obligatorio. Riesgos de la resina, los solventes, la radiación UV, el calor, la electricidad y las partes móviles; EPP, primeros auxilios según las SDS, respuesta a derrames e incendios, eliminación de residuos y responsabilidades por nivel.",
  "secciones": [
   {
    "id": "2.1",
    "t": "Riesgos de la resina líquida sin curar",
    "p": "La SDS de cada resina es la fuente principal de información de seguridad. Los datos siguientes provienen de las SDS en español de Grey V5, Clear V5 y Flame Retardant Resin; consulte siempre la SDS del material y versión que esté usando.",
    "items": [
     "Grey V5 y Clear V5 se clasifican como irritación cutánea cat. 2, irritación ocular cat. 2, sensibilización cutánea cat. 1 y peligro acuático crónico cat. 2; palabra de advertencia: «Advertencia» [SDS]",
     "Frases de peligro de Grey V5: H315 (irritación cutánea), H319 (irritación ocular grave), H317 (puede provocar reacción alérgica en la piel) y H411 (tóxico para la vida acuática con efectos duraderos) [SDS]",
     "Flame Retardant Resin es más peligrosa: palabra «Peligro», H318 (lesiones oculares graves), H335 (puede irritar las vías respiratorias) y H400 (muy tóxico para la vida acuática) [SDS]",
     "Sensibilización: la exposición cutánea repetida puede causar una reacción alérgica con enrojecimiento, erupción, picazón, ardor y dermatitis [SDS]",
     "Contacto con los ojos: puede provocar irritación, enrojecimiento, dolor, inflamación, picazón, ardor y lagrimeo [SDS]",
     "Nunca ingiera resina líquida ni sólida [oficial]",
     "La ropa de trabajo contaminada no debe salir del lugar de trabajo (P272) y debe lavarse antes de reutilizarse (P363) [SDS]",
     "Mantenga la resina lejos de alimentos y bebidas, y no coma, beba ni fume mientras la manipula [SDS]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La resina puede causar irritación cutánea o una reacción alérgica en la piel. Use guantes al manipular resina líquida o superficies cubiertas de resina y lave la piel con abundante agua y jabón. [oficial]"
     }
    ],
    "fuentes": [
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://media.formlabs.com/m/697878c9d1f2dbfd/original/-ES-Safety-Data-Sheet-Clear-V5-Resin.pdf",
     "https://media.formlabs.com/m/168ca409cf67409/original/-ES-Safety-Data-Sheet-Flame-Retardant-Resin.pdf",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "S02-01"
    ]
   },
   {
    "id": "2.2",
    "t": "Equipo de protección personal (EPP)",
    "items": [
     "Guantes: desechables no reactivos de nitrilo o neopreno para resina y solventes [oficial]",
     "La SDS exige guantes impermeables y resistentes a químicos, inspeccionados antes de usarlos y retirados con técnica adecuada para no tocar su exterior [SDS]",
     "Protección ocular: gafas o anteojos de seguridad aprobados por normas nacionales reconocidas [SDS]",
     "Use protección ocular también al retirar soportes: pueden desprenderse fragmentos [oficial]",
     "Ropa de protección: debe seleccionarse según la tarea y sus riesgos, y ser aprobada por un especialista antes de manipular el producto [SDS]",
     "Protección respiratoria: solo si los controles de ingeniería no mantienen las concentraciones por debajo de los límites aplicables; use un respirador aprobado [SDS]",
     "Controles de ingeniería: debe haber lavaojos de emergencia y duchas de seguridad cerca del lugar de uso [SDS]",
     "Lávese las manos después de manipular, antes de los descansos y al final de la jornada [SDS]",
     "Propuesta mínima para la ACP: guantes de nitrilo, gafas de seguridad y bata o delantal resistente a químicos en toda tarea con resina o solvente; validar con Seguridad y Ambiente [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/"
    ],
    "fotos": [
     "S02-01"
    ]
   },
   {
    "id": "2.3",
    "t": "Ventilación y exposición a vapores",
    "items": [
     "Utilice la resina solo con ventilación adecuada y evite respirar nieblas, vapores o aerosoles (P261) [SDS]",
     "Flame Retardant Resin: úsela solo al aire libre o en áreas bien ventiladas (P271) y almacénela bajo llave en lugar bien ventilado (P405, P403+P233) [SDS]",
     "Trabaje con IPA y TPM en un área bien ventilada [oficial]",
     "Elija un lugar separado de máquinas o herramientas que generen polvo o chispas, como equipos de carpintería o metalmecánica [oficial]",
     "La Form 4 tiene un puerto opcional de extracción de humos en la parte trasera; el accesorio VOC Extractor se conecta a ese puerto [opcional]",
     "Las emisiones de la ventilación deben verificarse para cumplir la legislación de protección ambiental [SDS]",
     "Solicite a Seguridad y Ambiente una evaluación de la ventilación del local antes de poner el equipo en servicio [ACP]"
    ],
    "fuentes": [
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://media.formlabs.com/m/168ca409cf67409/original/-ES-Safety-Data-Sheet-Flame-Retardant-Resin.pdf",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Printable-parts-for-Formlabs-devices/"
    ],
    "fotos": [
     "C30-01"
    ]
   },
   {
    "id": "2.4",
    "t": "Primeros auxilios (según las SDS)",
    "p": "Muestre la SDS al médico que atienda al afectado. Las medidas son las de la sección 4 de las SDS en español de Formlabs.",
    "items": [
     "Nunca use alcohol isopropílico (IPA) ni otros solventes para limpiar resina de la piel: use agua y jabón [SDS]",
     "Si se ingiere resina, llame de inmediato a un centro de toxicología o a un médico [oficial]",
     "ChemTel ofrece asistencia 24 horas para interpretar la SDS: Norteamérica +1 800 255 3924; internacional +01 813 248 0585; contrato MIS4707563 [oficial]",
     "Para Flame Retardant Resin, la SDS indica llamar de inmediato a un centro de toxicología o a un médico en caso de contacto ocular (P310) [SDS]",
     "Publique junto al equipo los números de emergencia internos de la ACP y la ubicación del lavaojos [ACP]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "No limpie la resina de la piel con IPA. La SDS indica lavar con abundante agua y jabón. [SDS]"
     }
    ],
    "tabla": {
     "cab": [
      "Exposición",
      "Medida de primeros auxilios",
      "Fuente"
     ],
     "filas": [
      [
       "Contacto con la piel (resina)",
       "Lave el área con abundante agua y jabón. Quítese la ropa contaminada y lávela antes de reutilizarla. Si surge o persiste irritación o sarpullido, busque atención médica.",
       "[SDS]"
      ],
      [
       "Salpicadura en los ojos (resina)",
       "Enjuague con abundante agua durante varios minutos. Quítese los lentes de contacto si es fácil hacerlo. Proteja el ojo no afectado. Si los síntomas persisten, busque atención médica.",
       "[SDS]"
      ],
      [
       "Salpicadura en los ojos (Resin Washing Solution)",
       "Enjuague de inmediato con abundante agua levantando los párpados, retire los lentes de contacto y continúe al menos 15 minutos. Si la irritación persiste, busque atención médica.",
       "[SDS]"
      ],
      [
       "Inhalación",
       "Lleve a la persona al aire fresco en posición cómoda para respirar. Si los síntomas respiratorios persisten, busque atención médica.",
       "[SDS]"
      ],
      [
       "Ingestión",
       "NO induzca el vómito salvo indicación médica o del centro de toxicología. Enjuague la boca con agua. No dé nada por boca a una persona inconsciente.",
       "[SDS]"
      ]
     ],
     "nota": "Para la exposición a IPA o TPM, siga la SDS del proveedor del solvente: Formlabs no fabrica esos solventes."
    },
    "fuentes": [
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://media.formlabs.com/m/2442d3f96153aefb/original/-ES-Safety-Data-Sheet-Resin-Washing-Solution.pdf",
     "https://media.formlabs.com/m/168ca409cf67409/original/-ES-Safety-Data-Sheet-Flame-Retardant-Resin.pdf",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/"
    ]
   },
   {
    "id": "2.5",
    "t": "Solventes de lavado autorizados: IPA, TPM y Resin Washing Solution",
    "items": [
     "Solo el IPA, el TPM y la Formlabs Resin Washing Solution están validados para resinas y accesorios Formlabs; no use otros solventes sin aprobación de Formlabs [oficial]",
     "IPA: líquido muy volátil e inflamable; concentración de 90 % o más para la mayoría de resinas [oficial]",
     "IPA: úselo y almacénelo lejos de fuentes de ignición, en recipientes pequeños, etiquetados y cerrados [oficial]",
     "TPM: baja volatilidad, no inflamable según el SGA; punto de inflamación de 111 °C; se retira de superficies con agua y jabón [oficial]",
     "Resin Washing Solution: no inflamable según el SGA; clasificada como irritación ocular cat. 2 (H319); punto de inflamación > 97 °C (vaso cerrado) [SDS]",
     "Formlabs no fabrica IPA ni TPM: la SDS del proveedor del solvente es la fuente principal para almacenamiento y manejo [oficial]",
     "Use la bomba de sifón para trasvasar solvente y evitar sobrellenados o derrames [oficial]",
     "Cumpla la normativa local u organizacional sobre almacenamiento, ventilación, EPP y eliminación de solventes [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Riesgo de incendio: el IPA es inflamable. Mantenga los recipientes cerrados y lejos de fuentes de ignición. [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Choosing-the-right-wash-solvent/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Tripropylene-glycol-monomethyl-ether-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://media.formlabs.com/m/2442d3f96153aefb/original/-ES-Safety-Data-Sheet-Resin-Washing-Solution.pdf",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/"
    ],
    "fotos": [
     "C02-01",
     "C02-02"
    ]
   },
   {
    "id": "2.6",
    "t": "Radiación UV, calor de curado, electricidad, partes móviles y herramientas",
    "items": [
     "Radiación UV: no mire directamente la retroiluminación UV al inspeccionar la óptica; coloque una hoja de papel sobre la LPU como indica la prueba Inspect optics [oficial]",
     "El uso de controles, ajustes o procedimientos distintos de los especificados puede causar exposición a radiación peligrosa [oficial]",
     "Form Cure: usa calor y luz de 405 nm; su tapa tiene un interbloqueo que detiene el calentamiento y apaga las luces al abrirse [oficial]",
     "Temperaturas de curado: la Form Cure (2.ª generación) tiene dos calentadores de 450 W; la plataforma giratoria metálica puede seguir caliente después del ciclo; no toque superficies calientes [oficial]",
     "No use tiempos ni temperaturas de curado genéricos: aplique la tabla oficial de cada material (capítulo 19) [oficial]",
     "Riesgo eléctrico: desconecte el cable antes de cualquier mantenimiento y espere cinco minutos; nunca retire paneles con el equipo conectado ni opere con cable o enchufe dañado [oficial]",
     "Partes móviles: el husillo y las partes móviles presentan riesgo de aplastamiento y atrapamiento; desconecte y apague antes de manipular el husillo del eje Z [oficial]",
     "Por seguridad, la impresión se pausa cuando se abre la cubierta (Error 1.1.17); no intente anular el interbloqueo [oficial]",
     "Herramientas cortantes: alicates de corte, raspadores y pinzas pueden resbalar sobre superficies con resina; oriente el filo lejos del cuerpo [oficial]",
     "Plataforma Flex: no apunte la superficie de impresión hacia la cara al flexionarla; las piezas pueden salir despedidas [opcional]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No mire directamente la retroiluminación UV durante la inspección de la óptica. [oficial]"
     },
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Superficies calientes en la Form Cure: deje enfriar completamente la plataforma giratoria antes de tocarla o limpiarla. [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Safety-with-Form-Cure/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C02-03"
    ]
   },
   {
    "id": "2.7",
    "t": "Derrames de resina y de solventes",
    "items": [
     "Derrame pequeño en el exterior: es inofensivo para el equipo y puede ocurrir en uso normal; límpielo cuanto antes con guantes de nitrilo y toallas de papel [oficial]",
     "Si hay una impresión en curso, cancélela en la pantalla; si no puede limpiar de inmediato, mantenga cerrada la cubierta naranja para que la luz ambiente no cure la resina [oficial]",
     "Antes de limpiar el equipo, ponga el interruptor en la posición 0 y desconecte el cable de alimentación [oficial]",
     "Absorba la resina sin extenderla; la resina curada en la carcasa se retira con espátula de plástico (una metálica raya la carcasa) y el resto con agua y jabón [oficial]",
     "Derrame extenso o resina dentro de la impresora: fotografíe el derrame y contacte a Formlabs Support o al revendedor autorizado [oficial]",
     "Respuesta general (SDS): evacue al personal innecesario, ventile, elimine fuentes de ignición, no camine sobre el material, contenga y recoja en un recipiente adecuado [SDS]",
     "Evite que el derrame llegue a desagües, alcantarillas o cursos de agua [SDS]",
     "Derrame de IPA: peligro inmediato de incendio y para la salud; use solo materiales desechables, absorba con toallas de papel y elimínelas como residuo peligroso [oficial]",
     "Derrame de TPM: no supone peligro inmediato de incendio, pero deja un residuo aceitoso resbaladizo que no se evapora solo; absorba y limpie con toallas húmedas [oficial]",
     "Deje secar completamente todos los componentes antes de volver a conectar la impresora [oficial]"
    ],
    "guias": [
     "derrame",
     "derrame-extenso"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/",
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Tripropylene-glycol-monomethyl-ether-TPM/"
    ],
    "fotos": [
     "C02-04",
     "C02-05"
    ]
   },
   {
    "id": "2.8",
    "t": "Incendio y daños eléctricos",
    "items": [
     "Medios de extinción apropiados para la resina y la Resin Washing Solution: agua nebulizada, dióxido de carbono, polvo químico seco o espuma resistente al alcohol [SDS]",
     "Medio inadecuado: no use chorro de agua [SDS]",
     "La descomposición térmica puede producir humos o gases irritantes o tóxicos [SDS]",
     "Los bomberos deben usar equipo de protección y equipo de respiración autónoma (SCBA); enfríe con agua pulverizada los envases expuestos al fuego si es seguro hacerlo [SDS]",
     "El IPA es el principal riesgo de incendio del área: guárdelo lejos de fuentes de ignición y en cantidades pequeñas [oficial]",
     "Como todo aparato de calefacción, la Form Cure puede provocar un incendio si queda en contacto prolongado con materiales inflamables; manténgala alejada de paredes y cortinas [oficial]",
     "No cubra la impresora con embalajes, fundas ni cubiertas durante la impresión: aislarla puede dañar el equipo [oficial]",
     "Daño eléctrico (cable o enchufe dañado, olor a quemado, humo): no toque el equipo; si es seguro, apague con el interruptor trasero o corte la alimentación en el tablero, aleje a las personas y avise a Seguridad [ACP]",
     "No vuelva a energizar un equipo con daño eléctrico; la evaluación corresponde a un técnico autorizado o a Formlabs Support [tecnico]",
     "Defina con Seguridad y Ambiente el tipo y la ubicación del extintor del área de impresión [ACP]"
    ],
    "fuentes": [
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://media.formlabs.com/m/2442d3f96153aefb/original/-ES-Safety-Data-Sheet-Resin-Washing-Solution.pdf",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Safety-with-Form-Cure/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C02-01"
    ]
   },
   {
    "id": "2.9",
    "t": "Eliminación de residuos",
    "items": [
     "No vierta resina líquida o parcialmente curada en desagües, fregaderos ni suelo, ni la deseche con la basura doméstica [oficial]",
     "No vierta IPA, TPM ni Resin Washing Solution con resina disuelta en desagües ni los deseche con la basura [oficial]",
     "La resina líquida, pura, disuelta o parcialmente curada, puede clasificarse como residuo peligroso; consulte la SDS y a las autoridades locales [oficial]",
     "Con flujo de residuos químicos: añada la resina líquida a ese flujo conforme a la normativa aplicable [oficial]",
     "Solvente usado: contrate o consulte al servicio de gestión de residuos e infórmele que contiene monómeros y oligómeros metacrilados y trazas de fotoiniciador; tenga a mano la SDS de la resina [oficial]",
     "Es responsabilidad del generador caracterizar adecuadamente los residuos según las entidades reguladoras aplicables; no descargar en aguas superficiales ni residuales [SDS]",
     "Formlabs indica que la resina totalmente curada y las piezas limpias pueden desecharse como residuo doméstico; en la ACP no las clasifique como residuo ordinario sin confirmación de Seguridad y Ambiente y de la normativa panameña aplicable [ACP]",
     "Toallas, guantes y materiales impregnados con IPA o TPM se eliminan como residuo peligroso según la normativa local [oficial]",
     "Rotule y separe los recipientes de residuos (resina, solvente usado, sólidos contaminados) y registre su entrega al gestor autorizado [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "La resina curada no es automáticamente residuo ordinario en la ACP: confirme la clasificación con Seguridad y Ambiente. [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Disposing-of-resin/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Tripropylene-glycol-monomethyl-ether-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf"
    ]
   },
   {
    "id": "2.10",
    "t": "Responsabilidades de seguridad por nivel",
    "items": [
     "Toda persona que observe un derrame, una exposición o un daño eléctrico debe detener la actividad y avisar al operador responsable [ACP]",
     "Las exposiciones y los derrames extensos se reportan según el procedimiento institucional de incidentes [ACP]",
     "Mantenga las SDS de todas las resinas y solventes en uso accesibles junto al equipo, en papel o en formato digital sin conexión [ACP]",
     "Revise anualmente que las SDS archivadas correspondan a las versiones vigentes [ACP]"
    ],
    "tabla": {
     "cab": [
      "Nivel",
      "Responsabilidades de seguridad"
     ],
     "filas": [
      [
       "Usuario nuevo",
       "Leer este capítulo y la SDS del material; no manipular resina ni solventes sin supervisión; conocer la ubicación del lavaojos, la ducha y el extintor. [ACP]"
      ],
      [
       "Operador capacitado",
       "Usar EPP; manejar resina, IPA, TPM y Resin Washing Solution; atender derrames pequeños; separar residuos; reportar incidentes. [ACP]"
      ],
      [
       "Técnico autorizado",
       "Intervenciones con paneles retirados, solo con el equipo desconectado y tras esperar cinco minutos; evaluar daños eléctricos. [tecnico]"
      ],
      [
       "Personal de Seguridad y Ambiente",
       "Aprobar EPP y ventilación; definir almacenamiento de inflamables; dirigir la respuesta a derrames extensos e incendios; gestionar residuos peligrosos. [ACP]"
      ],
      [
       "Soporte oficial Formlabs",
       "Asesoría ante derrames dentro del equipo, errores persistentes y reparaciones; ChemTel para interpretar la SDS. [oficial]"
      ]
     ],
     "nota": "Asignación propuesta; requiere aprobación institucional."
    },
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "2.10",
    "m": "senales"
   },
   {
    "sec": "2.10",
    "m": "checklist:seguridad"
   }
  ]
 },
 {
  "n": 3,
  "id": "especificaciones",
  "icon": "clipboard",
  "nivel": "Todos",
  "titulo": "Especificaciones técnicas",
  "resumen": "Ficha técnica oficial de la Form 4, separando los valores máximos anunciados de las condiciones normales de trabajo. Los datos provienen de la página oficial de especificaciones y de los artículos de soporte de Formlabs.",
  "secciones": [
   {
    "id": "3.1",
    "t": "Tecnología y motor de impresión",
    "items": [
     "La resolución XY corresponde al tamaño de píxel de la Light Processing Unit 4 [oficial]",
     "La LPU 4 contiene un panel LCD, calentadores y sensores, y se monta bajo el tanque de resina [oficial]",
     "Entre la Backlight Unit y la LPU hay un panel difusor que distribuye la luz de manera uniforme [oficial]",
     "La sustitución de la LPU, la Backlight Unit o el difusor es una reparación con paneles o componentes ópticos expuestos [tecnico]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Valor oficial"
     ],
     "filas": [
      [
       "Tecnología",
       "Masked Stereolithography (MSLA)"
      ],
      [
       "Motor de impresión",
       "Low Force Display™ (LFD)"
      ],
      [
       "Componentes clave",
       "Backlight Unit / Light Processing Unit 4 (LPU 4) / Release Texture / tanque de resina de película flexible / sistemas de control inteligente / manejo automático de resina de alta velocidad"
      ],
      [
       "Fuente de luz",
       "Backlight Unit: 60 LED de longitud de onda uniforme, matriz de lentes plano-convexas y refrigeración por aire integrada"
      ],
      [
       "Longitud de onda",
       "405 nm"
      ],
      [
       "Intensidad óptica en el plano de curado",
       "16 mW/cm²"
      ],
      [
       "Tamaño de píxel",
       "50 µm"
      ]
     ],
     "nota": "Fuente: página oficial de especificaciones técnicas de la Form 4."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-diffuser-panel/"
    ],
    "fotos": [
     "C01-04"
    ]
   },
   {
    "id": "3.2",
    "t": "Volumen, resolución y alturas de capa",
    "items": [
     "Los valores de volumen y longitud son máximos geométricos, no dimensiones garantizadas para cualquier pieza [oficial]",
     "Consulte la tabla de compatibilidad de materiales para conocer las alturas de capa disponibles para cada resina [oficial]",
     "Para piezas de más de 19,0 cm de altura, planifique el retiro del tanque al retirar la impresión [oficial]",
     "Verifique en PreForm que la pieza, con soportes, quepa en el volumen antes de enviarla [ACP]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Valor oficial",
      "Observación"
     ],
     "filas": [
      [
       "Volumen de impresión (An × Pr × Al)",
       "20,0 × 12,5 × 21,0 cm (7,9 × 4,9 × 8,3 in); 5,3 litros",
       "Máximo anunciado: el tamaño real alcanzable puede ser algo menor por contracción y orientación"
      ],
      [
       "Área de impresión",
       "250 cm² (38,8 in²)",
       "—"
      ],
      [
       "Longitud máxima de pieza",
       "27,3 cm (10,7 in)",
       "Supone un prisma rectangular sobre soportes de 12,5 cm de profundidad y 1 cm de altura"
      ],
      [
       "Resolución XY",
       "50 µm con antialiasing preajustado",
       "Resolución subpíxel"
      ],
      [
       "Altura de capa",
       "25–200 µm (0,001–0,008 in)",
       "La disponibilidad varía por material"
      ],
      [
       "Altura de trabajo que obliga a retirar el tanque",
       "Más de 19,0 cm (7,5 in)",
       "Al retirar la impresión; PreForm lo advierte"
      ]
     ],
     "nota": "Valores máximos anunciados; las notas al pie provienen de la página oficial de especificaciones."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "S03-01"
    ]
   },
   {
    "id": "3.3",
    "t": "Velocidad y precisión: valores máximos frente a condiciones normales",
    "items": [
     "El máximo de 100 mm/h corresponde a condiciones específicas de material y capa; no lo use para planificar trabajos [oficial]",
     "La velocidad real depende del material, la altura de capa y la geometría de la pieza [oficial]",
     "Use el tiempo estimado que muestra PreForm para cada trabajo como referencia de planificación [ACP]",
     "Para piezas con requisitos de ajuste, valide la precisión con piezas de prueba en el equipo institucional [verificar]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Valor máximo anunciado",
      "Condición normal / típica"
     ],
     "filas": [
      [
       "Velocidad de impresión",
       "Hasta 100 mm/h (Fast Model Resin, capa de 200 µm)",
       "45 mm/h de promedio con resinas de uso general a 100 µm; 30–40 mm/h típico con materiales funcionales"
      ],
      [
       "Tolerancia XY, rasgos de 1–30 mm",
       "±0,15 % (límite inferior ±0,02 mm)",
       "Valor típico con Grey Resin V5 y Alpha Grey a 100 µm"
      ],
      [
       "Tolerancia XY, rasgos de 31–80 mm",
       "±0,2 % (límite inferior ±0,06 mm)",
       "Ídem"
      ],
      [
       "Tolerancia XY, rasgos de 81–150 mm",
       "±0,3 % (límite inferior ±0,15 mm)",
       "Ídem"
      ],
      [
       "Exactitud superficial (modelos de restauración, Precision Model Resin)",
       "99,7 % de superficies dentro de 100 µm del CAD",
       "95 % dentro de 50 µm; 69 % dentro de 25 µm"
      ],
      [
       "Fiabilidad",
       "99 %",
       "Medida por un laboratorio independiente según Formlabs"
      ]
     ],
     "nota": "Las tolerancias se obtuvieron con piezas poscuradas 5 minutos a temperatura ambiente en tres impresoras; la velocidad promedio está ponderada por popularidad de materiales."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C14-16"
    ]
   },
   {
    "id": "3.4",
    "t": "Dimensiones, peso y espacio",
    "items": [
     "Reserve como mínimo 40,7 × 47,8 × 84,4 cm para la impresora y espacio adicional para el Finish Kit, la Form Wash o la Form Cure [oficial]",
     "El peso con embalaje (22,6 kg) hace aconsejable que dos personas manipulen la caja [ACP]",
     "La guía de inicio rápido recomienda dejar espacio para que dos personas maniobren cómodamente durante el desembalaje [oficial]",
     "Coloque el equipo sobre una superficie estable y nivelada [oficial]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Valor oficial"
     ],
     "filas": [
      [
       "Dimensiones de la impresora (An × Pr × Al)",
       "39,8 × 36,7 × 55,4 cm (15,7 × 14,5 × 21,9 in)"
      ],
      [
       "Dimensiones mínimas de acceso (An × Pr × Al)",
       "40,7 × 47,8 × 84,4 cm (16,0 × 18,8 × 33,2 in)"
      ],
      [
       "Peso de la impresora",
       "18,3 kg (40,4 lb)"
      ],
      [
       "Caja de envío de la impresora",
       "52,3 × 55 × 71,4 cm; 22,6 kg (50 lb)"
      ]
     ],
     "nota": "Las dimensiones mínimas de acceso incluyen la apertura de la cubierta."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C01-01"
    ]
   },
   {
    "id": "3.5",
    "t": "Alimentación eléctrica y consumo",
    "items": [
     "Para dimensionar un SAI (UPS), Formlabs indica usar el consumo pico (480 W) [oficial]",
     "Si se interrumpe la alimentación durante una impresión, el trabajo no puede reanudarse y la impresión falla [oficial]",
     "Formlabs recomienda un sistema de alimentación ininterrumpida para evitar fallas por problemas eléctricos [oficial]",
     "Verifique con el área eléctrica que el tomacorriente asignado cumpla los requisitos y tenga puesta a tierra [ACP]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Máximo / nominal",
      "Uso normal"
     ],
     "filas": [
      [
       "Tensión",
       "100–240 V CA",
       "—"
      ],
      [
       "Corriente",
       "4,8 A máximo",
       "—"
      ],
      [
       "Frecuencia",
       "50/60 Hz",
       "—"
      ],
      [
       "Potencia",
       "480 W (pico)",
       "150–250 W estimados"
      ],
      [
       "SAI/UPS de onda senoidal pura",
       "No requerida",
       "—"
      ]
     ],
     "nota": "Consumo normal y pico según el artículo oficial sobre selección de SAI (UPS)."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/"
    ],
    "fotos": [
     "C05-04"
    ]
   },
   {
    "id": "3.6",
    "t": "Condiciones ambientales de operación",
    "items": [
     "Temperatura ambiente de operación: 18–28 °C (64–82 °F) [oficial]",
     "Si la resina no alcanza su temperatura (Error 1.3.1), Formlabs indica asegurarse de que el ambiente esté por encima de 18 °C [oficial]",
     "Si la resina se sobrecalienta (Error 1.3.3), Formlabs indica asegurarse de que el ambiente esté por debajo de 28 °C [oficial]",
     "Humedad relativa admisible para la Form 4: no figura en la página de especificaciones ni en el artículo de preparación del espacio de trabajo descargados [verificar]",
     "Temperatura interna: la impresora calienta automáticamente la resina a 25–45 °C según el material [oficial]",
     "Ubique el equipo lejos de máquinas que generen polvo o chispas y de ventanas exteriores, para evitar que la luz solar cure la resina [oficial]",
     "Almacene cartuchos y tanques en un lugar limpio, seco y sin luz solar directa [oficial]",
     "Las SDS indican evitar el almacenamiento de resina a más de 38 °C y la exposición a luz solar directa y calor [SDS]",
     "En el clima de Panamá, mantenga el local climatizado dentro del rango de 18–28 °C y registre temperatura y humedad para correlacionarlas con fallas [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf"
    ]
   },
   {
    "id": "3.7",
    "t": "Conectividad, pantalla, alertas y cámara",
    "items": [
     "Confirme en el equipo si la versión de firmware instalada ya ofrece la interfaz en español [verificar]",
     "Con USB-C a USB-C pueden presentarse problemas de conexión; Formlabs sugiere probar un cable USB-C a USB-A [oficial]",
     "Las funciones remotas de la cámara requieren conexión a internet y registro en Dashboard [oficial]",
     "Las funciones en la nube no deben habilitarse sin autorización de seguridad informática [ACP]"
    ],
    "tabla": {
     "cab": [
      "Parámetro",
      "Valor oficial"
     ],
     "filas": [
      [
       "Wi-Fi",
       "2,4 y 5 GHz; IEEE 802.11 b/g/n/ac; WPA/WPA2"
      ],
      [
       "Ethernet",
       "1000 Mbit (10BASE-T/100BASE-TX/1000BASE-T), puerto RJ-45"
      ],
      [
       "USB",
       "USB-C 2.0"
      ],
      [
       "Pantalla",
       "Táctil interactiva de 7 in, 1280 × 800"
      ],
      [
       "Idiomas de la interfaz",
       "Inglés, alemán, francés, español, italiano, japonés y chino simplificado (los idiomas distintos del inglés llegan con versiones futuras de firmware)"
      ],
      [
       "Alertas",
       "En pantalla; SMS y correo vía Dashboard; altavoz para alertas sonoras; notificaciones de Form Mobile App"
      ],
      [
       "Cámara",
       "Integrada, 2592 × 1944 (5 MP); monitoreo remoto, historial y timelapses; puede desactivarse, cubrirse o retirarse"
      ]
     ],
     "nota": "Las alertas por SMS/correo, la app móvil y el monitoreo remoto dependen de servicios en la nube de Formlabs (capítulo 8)."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/"
    ],
    "fotos": [
     "C03-01",
     "C03-02"
    ]
   },
   {
    "id": "3.8",
    "t": "Sensores y sistemas de control",
    "p": "Formlabs anuncia seis sensores mejorados que controlan la temperatura de la resina, el nivel de resina, las fuerzas de impresión y el estado de la impresión.",
    "items": [
     "La ubicación del Z-Axis Force Sensor no se describe en las fuentes descargadas [verificar]",
     "El sensor de nivel de resina está junto a la cámara y apunta hacia la esquina trasera izquierda del tanque [oficial]",
     "La celda de carga del cartucho exige que el cartucho quede suelto en su ranura para medir correctamente [oficial]",
     "No obstruya ni toque los sensores; su limpieza se describe en el capítulo 24 [ACP]"
    ],
    "tabla": {
     "cab": [
      "Sensor (nombre oficial)",
      "Función"
     ],
     "filas": [
      [
       "Calentamiento por conducción con detección de temperatura por infrarrojos",
       "Calienta la resina y mide su temperatura con un sensor IR montado bajo la LPU"
      ],
      [
       "Ultrasonic Resin Level Sense",
       "Controla el nivel de resina en el tanque"
      ],
      [
       "Z-Axis Force Sensor",
       "Controla y minimiza las fuerzas de impresión; optimiza calidad y velocidad según geometría y material"
      ],
      [
       "Resin Cartridge Load Cell",
       "Mide el nivel exacto de resina en el cartucho"
      ],
      [
       "Printer Leveling Sensor",
       "Verifica que la impresora esté nivelada (acelerómetro interno)"
      ],
      [
       "Camera",
       "Estado de la impresión, fotos posteriores y timelapses"
      ]
     ],
     "nota": "Además, la impresora identifica tanque y cartucho mediante placas RFID y detecta la plataforma con un émbolo y un interruptor de límite (capítulo 4)."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
    ],
    "fotos": [
     "C04-10"
    ]
   },
   {
    "id": "3.9",
    "t": "Consumibles, materiales, accesorios y software",
    "items": [
     "Cartuchos de resina: 1, tipo Resin Cartridge V2 (llenado de 5 a 10 veces más rápido, 63 % menos residuo según Formlabs) [oficial]",
     "Materiales: la página de especificaciones indica 23 materiales Formlabs y materiales de terceros mediante Open Material Mode; la tienda oficial lista 32 materiales compatibles con la Form 4; confirme la lista vigente [verificar]",
     "Vida útil estimada del tanque anunciada: más de 75 000 capas; la vida real depende de las capas impresas, el desgaste físico y los daños accidentales, por lo que no es un valor garantizado [oficial]",
     "Accesorios incluidos: cable de alimentación, disco de nivelación, calzas de paralelismo y llaves hexagonales (en el portaherramientas) y cable USB [oficial]",
     "Accesorios opcionales documentados: Form 4 Flex Build Platform, Finish Kit, Form Wash, Form Cure, VOC Extractor y Resin Pumping System [opcional]",
     "Software: PreForm, Dashboard y Form Mobile App [oficial]",
     "Requisitos de PreForm: Windows 10 de 64 bits o superior (ARM no compatible) o macOS 13 o posterior; OpenGL 2.1; 4 GB de RAM (8 GB recomendados) [oficial]",
     "Archivos admitidos por PreForm: STL, OBJ, 3MF, otras mallas y formatos CAD nativos; salida en archivo FORM [oficial]",
     "Soportes: generados automáticamente, de retiro con poca fuerza [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Printable-parts-for-Formlabs-devices/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Resin-Pumping-System-pump-skirt/"
    ],
    "fotos": [
     "C03-03"
    ]
   },
   {
    "id": "3.10",
    "t": "Ficha técnica resumida (descargable)",
    "p": "Resumen para imprimir y colocar junto al equipo. Los valores son los oficiales de Formlabs; los campos [verificar] deben completarse con el equipo institucional.",
    "items": [
     "Imprima esta ficha desde el manual y archívela con la bitácora del equipo [ACP]",
     "Actualice la ficha cuando Formlabs publique cambios de especificación [ACP]",
     "No incluya en la ficha publicada el nombre de serie, la dirección IP ni datos de red del equipo [ACP]",
     "Complete la humedad relativa admisible cuando se obtenga de Formlabs Support o del manual del producto [verificar]"
    ],
    "tabla": {
     "cab": [
      "Concepto",
      "Valor"
     ],
     "filas": [
      [
       "Modelo",
       "Formlabs Form 4 (MSLA, motor LFD)"
      ],
      [
       "Volumen",
       "20,0 × 12,5 × 21,0 cm (5,3 L)"
      ],
      [
       "Píxel / resolución XY",
       "50 µm"
      ],
      [
       "Capa",
       "25–200 µm según material"
      ],
      [
       "Velocidad",
       "Hasta 100 mm/h (máx.); 45 mm/h promedio"
      ],
      [
       "Luz",
       "405 nm, 16 mW/cm², 60 LED"
      ],
      [
       "Dimensiones / peso",
       "39,8 × 36,7 × 55,4 cm / 18,3 kg"
      ],
      [
       "Espacio mínimo",
       "40,7 × 47,8 × 84,4 cm"
      ],
      [
       "Alimentación",
       "100–240 V CA, 4,8 A, 50/60 Hz, 480 W pico (150–250 W normal)"
      ],
      [
       "Ambiente",
       "18–28 °C; humedad [verificar]"
      ],
      [
       "Conectividad",
       "Wi-Fi 2,4/5 GHz, Ethernet 1000 Mbit, USB-C 2.0"
      ],
      [
       "Pantalla / cámara",
       "7 in 1280 × 800 / 5 MP"
      ],
      [
       "Nombre de serie y firmware del equipo ACP",
       "Registrar solo en la bitácora interna, no en documentos publicados [ACP]"
      ]
     ],
     "nota": "Fuente: página oficial de especificaciones de la Form 4 y artículo de selección de SAI (UPS)."
    },
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/"
    ],
    "fotos": [
     "F4-PORTADA"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "3.10",
    "m": "ficha"
   }
  ]
 },
 {
  "n": 4,
  "id": "componentes",
  "icon": "chip",
  "nivel": "Usuario nuevo",
  "titulo": "Componentes y tecnología LFD",
  "resumen": "Identificación de los componentes de la Form 4 con su nombre oficial en inglés, su ubicación y su función, y explicación del sistema óptico Low Force Display (LFD). Complementa el mapa interactivo de componentes.",
  "secciones": [
   {
    "id": "4.1",
    "t": "Vista general: componentes visibles",
    "p": "La guía de inicio rápido oficial agrupa los componentes en consumibles necesarios para imprimir, componentes de la impresora y puertos traseros.",
    "items": [
     "Necesarios para imprimir: Resin cartridge (cartucho de resina), Build platform (plataforma de impresión), Resin tank (tanque de resina) y Mixer (mezclador) [oficial]",
     "Componentes de la impresora: Printer touchscreen (pantalla táctil), Tank latches (pestillos del tanque, de color azul), Camera (cámara), Cover (cubierta naranja) y Tool caddy (portaherramientas) [oficial]",
     "Puertos traseros: Optional fume exhaust port (puerto opcional de extracción de humos), Power switch (interruptor), Power port (toma de alimentación), Rear mesh filter (filtro de malla trasero) y puertos USB y Ethernet [oficial]",
     "El cartucho se inserta en la abertura de la parte trasera superior de la impresora [oficial]",
     "El tanque se coloca plano entre los pestillos azules, en el centro de la impresora, con el pico vertedor hacia atrás [oficial]",
     "La cámara está a la izquierda de la torre del eje Z y apunta a la plataforma y al tanque [oficial]",
     "El nombre de serie figura en el panel trasero con el formato Form4-AdjectiveAnimal; no lo publique fuera de la bitácora interna [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C01-01",
     "C04-01"
    ]
   },
   {
    "id": "4.2",
    "t": "Tecnología LFD: el sistema óptico",
    "p": "La luz recorre, de abajo hacia arriba: Backlight Unit → panel difusor → LPU 4 (pantalla LCD) → Release Texture → película del tanque → resina.",
    "items": [
     "Backlight Unit: matriz de LED y lentes que producen y enfocan la luz que cura la resina; 60 LED de 405 nm con lentes plano-convexas y refrigeración por aire [oficial]",
     "Panel difusor (diffuser panel): situado entre la Backlight Unit y la LPU; distribuye la luz de manera uniforme [oficial]",
     "Light Processing Unit 4 (LPU 4): contiene un panel LCD, calentadores y sensores; enmascara la luz para formar cada capa [oficial]",
     "Release Texture: superficie texturizada de la LPU que evita la succión con la película del tanque y reduce las fuerzas de despegue [oficial]",
     "La contaminación de la Release Texture puede difuminar o debilitar la luz y causar defectos de impresión; mantenga la cubierta cerrada cuando no se use [oficial]",
     "La LPU tiene un recubrimiento antirreflectante: límpiela solo con IPA y paños no abrasivos [oficial]",
     "La prueba Settings › Tools › Inspect optics (Configuración › Herramientas › Inspeccionar óptica) permite comprobar la Backlight Unit sola y junto con la LPU [oficial]",
     "La LPU tiene una vida útil recomendada; al superarla, la impresora muestra Error 1.10.8 [oficial]"
    ],
    "guias": [
     "limpiar-release-texture"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-diffuser-panel/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C01-05",
     "C04-02"
    ]
   },
   {
    "id": "4.3",
    "t": "Tanque de resina, película y bandas de desgaste",
    "items": [
     "El tanque de resina es el recipiente principal de la resina dosificada; la luz cura la resina sobre la plataforma al atravesar la película del fondo [oficial]",
     "La película del fondo es compuesta y flexible, de dos capas; puede dañarse por almacenamiento incorrecto o por herramientas afiladas [oficial]",
     "El tanque contiene dos bandas de desgaste (wear strips) montadas sobre la película que la protegen del mezclador [oficial]",
     "El tanque tiene asas laterales (tank grips), un pico vertedor (spout), una tapa y una ranura a la izquierda que desvía los derrames fuera de la impresora [oficial]",
     "La impresora identifica el tanque mediante una placa RFID del tanque y verifica que la resina coincida con el trabajo (Error 1.6.10) [oficial]",
     "No use herramientas metálicas para inspeccionar el tanque ni para retirar resina curada: use el raspador de plástico [oficial]",
     "Sujete el tanque por sus asas y con guantes para no contaminar ni dañar la parte inferior [oficial]"
    ],
    "guias": [
     "inspeccionar-tanque",
     "instalar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C04-03",
     "C04-04"
    ]
   },
   {
    "id": "4.4",
    "t": "Mezclador",
    "items": [
     "El mezclador mejora la consistencia de la impresión mezclando la resina de forma uniforme y comprobando la presencia de residuos [oficial]",
     "Consta de dos partes: el cuerpo (mixer body), que va dentro del tanque, y el brazo (mixer arm), que lo une a la impresora [oficial]",
     "Se inserta en el soporte del mezclador (mixer mount) y se bloquea cerrando su pestillo [oficial]",
     "El mezclador se desliza sobre el borde del tanque y a lo largo de las bandas de desgaste; el borde debe estar limpio [oficial]",
     "Un mezclador sin bloquear puede causar una distribución desigual de la temperatura y anular la detección de residuos [oficial]",
     "Use un mezclador por tanque; si lo cambia a un tanque con otro material, lávelo antes con solvente limpio durante 5–10 minutos [oficial]",
     "El conjunto de accionamiento del mezclador (mixer drive assembly) es interno y su sustitución corresponde a personal técnico [tecnico]"
    ],
    "guias": [
     "instalar-mezclador",
     "limpiar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-05"
    ]
   },
   {
    "id": "4.5",
    "t": "Cartucho y sistema de suministro de resina",
    "items": [
     "El cartucho almacena la resina que se dosifica al tanque; se agita antes de insertarlo y se baja hasta que su parte superior quede a ras de la impresora [oficial]",
     "El cartucho queda suelto en su ranura para que la celda de carga (load cell) mida con precisión el nivel de resina [oficial]",
     "Válvula de mordida (bite valve): válvula de goma en la parte inferior; el brazo dosificador la aprieta para dejar pasar la resina [oficial]",
     "Tapa de ventilación (vent cap): debe abrirse antes de imprimir para que el tanque se llene correctamente, y cerrarse para almacenar el cartucho [oficial]",
     "Chip de identificación (ID chip): en la parte inferior del cartucho, junto a la válvula; protéjalo de la resina [oficial]",
     "Bajo la ranura del cartucho hay un colector de goteo (drip catcher) en la base de la torre [oficial]",
     "No retire la válvula de goma ni la pinche con objetos afilados: el flujo continuo de resina causaría daños graves no cubiertos por la garantía [oficial]",
     "Resin Pumping System: accesorio con bomba que se inserta en la ranura del cartucho [opcional]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No retire ni perfore la válvula de mordida del cartucho. Los daños por flujo continuo de resina no están cubiertos por la garantía. [oficial]"
     }
    ],
    "guias": [
     "instalar-cartucho"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Resin-Pumping-System-pump-skirt/"
    ],
    "fotos": [
     "C04-07"
    ]
   },
   {
    "id": "4.6",
    "t": "Plataforma de impresión y eje Z",
    "items": [
     "La plataforma de impresión es la superficie sobre la que se imprime cada pieza; se fija al soporte (build platform mount) con su pestillo [oficial]",
     "Un émbolo de detección (plunger) en la esquina superior derecha del soporte y un interruptor de límite en U detectan la plataforma (Error 1.6.14) [oficial]",
     "El conjunto del eje Z contiene el motor y el husillo (lead screw) que mueven el carro de la plataforma (build platform carriage) [oficial]",
     "El husillo tiene una tuerca antijuego (anti-backlash nut) que con el tiempo puede degradarse y dejar residuo negro en la grasa [oficial]",
     "Un interruptor de límite del eje Z indica la posición del motor [oficial]",
     "Formlabs publica un procedimiento oficial para limpiar y lubricar el husillo del eje Z; no lubrique otras partes [oficial]",
     "Form 4 Flex Build Platform: cuerpo y superficie de impresión unida por imanes que se flexiona para liberar las piezas [opcional]",
     "La guía lineal del carro no se describe en las fuentes descargadas [verificar]"
    ],
    "guias": [
     "instalar-plataforma",
     "limpiar-husillo-z"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C04-08",
     "C04-09"
    ]
   },
   {
    "id": "4.7",
    "t": "Sensores, identificación e interbloqueos",
    "items": [
     "Sensor de nivel de resina (LevelSense board, Ultrasonic Resin Level Sense): junto a la cámara, apuntando a la esquina trasera izquierda del tanque [oficial]",
     "Celda de carga del piso del cartucho (cartridge floor load cell): mide la resina restante en el cartucho [oficial]",
     "Sensor de temperatura de la resina: sensor IR montado bajo la LPU; los calentadores del tanque forman parte de la LPU [oficial]",
     "Z-Axis Force Sensor: controla y minimiza las fuerzas de impresión; su ubicación no está documentada en las fuentes [verificar]",
     "Acelerómetro interno (Printer Leveling Sensor): comprueba que la impresora esté nivelada; se recalibra en Settings › Tools › Calibration › Accelerometer [oficial]",
     "Placas RFID: una para el tanque y otra para el cartucho; permiten identificar material y consumible [oficial]",
     "Interbloqueo de la cubierta: dos imanes redondos en el borde inferior de la cubierta; la impresión se pausa si la cubierta se abre [oficial]",
     "Cámara: captura una foto al final de cada impresión si está habilitada [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/"
    ],
    "fotos": [
     "C04-10",
     "C04-11"
    ]
   },
   {
    "id": "4.8",
    "t": "Refrigeración, ventiladores y filtros",
    "items": [
     "La impresora tiene un ventilador de refrigeración de la LPU, un ventilador de la Backlight Unit y un ventilador de la fuente de alimentación; sus fallos generan los errores 1.1.32, 1.1.33 y 1.1.34 [oficial]",
     "Continuar usando la impresora con un ventilador averiado puede dañar la LPU, la Backlight Unit o la fuente [oficial]",
     "Filtro de malla trasero (rear mesh filter): en la parte trasera, junto al interruptor; se fija con imanes y cubre la entrada de aire de la LPU [oficial]",
     "Filtro del ventilador de la LPU (LPU fan filter): en un alojamiento junto al ventilador, detrás del panel izquierdo; evita que el polvo contamine la óptica [oficial]",
     "Rejilla del ventilador en la parte inferior de la impresora: debe estar libre de residuos o resina curada [oficial]",
     "El polvo de los ventiladores puede acumularse bajo la LPU; aleje el equipo de máquinas que generen polvo [oficial]",
     "El filtro de malla trasero lo limpia el operador con aspiradora; el filtro del ventilador de la LPU exige retirar el panel izquierdo [tecnico]"
    ],
    "guias": [
     "limpiar-filtro-malla"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C04-12",
     "C04-13"
    ]
   },
   {
    "id": "4.9",
    "t": "Electrónica, alimentación y conexiones",
    "items": [
     "Interruptor de encendido: en la parte trasera izquierda; posiciones ON y 0 [oficial]",
     "Botón de restablecimiento de fábrica: sobre el puerto USB, en la parte trasera; puede requerir un clip para pulsarlo [oficial]",
     "Fuente de alimentación: detrás del conjunto de la pantalla táctil [oficial]",
     "Placa base (motherboard): módulo electrónico principal, detrás del panel lateral derecho [oficial]",
     "System on Module (SOM): se conecta a la placa base y ejecuta el firmware; a él se conecta el cable de la antena Wi-Fi [oficial]",
     "La placa base tiene un conector rotulado Wi-Fi OFF para deshabilitar físicamente el Wi-Fi con un puente de 2 pines [tecnico]",
     "Puertos traseros: USB-C, Ethernet RJ-45 y toma de alimentación; deben mantenerse libres de resina [oficial]",
     "Todas estas piezas internas se intervienen solo con el equipo desconectado, tras esperar cinco minutos y con protección antiestática [tecnico]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-power-supply/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-motherboard-post-2024-11-15/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/",
     "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C03-02",
     "C04-14"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "4.1",
    "m": "componentes"
   },
   {
    "sec": "4.2",
    "m": "lfd"
   }
  ]
 },
 {
  "n": 5,
  "id": "instalacion",
  "icon": "box",
  "nivel": "Operador capacitado",
  "titulo": "Instalación y preparación inicial",
  "resumen": "Preparación del espacio, recepción y desembalaje, ubicación, conexión eléctrica, primer encendido, nivelación, instalación de consumibles y organización de las estaciones de lavado y curado, con una lista de verificación previa al primer encendido.",
  "secciones": [
   {
    "id": "5.1",
    "t": "Antes de recibir el equipo: espacio y suministros",
    "items": [
     "Elija un espacio de trabajo estable y nivelado, separado de máquinas que generen polvo o chispas [oficial]",
     "Reserve como mínimo 40,7 × 47,8 × 84,4 cm (An × Pr × Al) para la impresora [oficial]",
     "Reserve espacio adicional: Finish Kit 55 × 85 × 90 cm; Form Wash (1.ª o 2.ª gen.) 40 × 40 × 80 cm; Form Cure (2.ª gen.) 38,1 × 66 × 45 cm [oficial]",
     "Suministros: IPA al 90 % o más y/o TPM, toallas de papel de baja pelusa, paño de microfibra no abrasivo, guantes de nitrilo, PEC*PADs y gafas de seguridad [oficial]",
     "Prepare un lugar limpio, seco y sin luz solar directa para guardar cartuchos y tanques; los tanques y plataformas de la Form 4 se apilan en horizontal [oficial]",
     "Descargue e instale PreForm en el computador que preparará los trabajos [oficial]",
     "Coordine con Seguridad y Ambiente el almacenamiento de IPA (inflamable) antes de recibirlo [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "5.2",
    "t": "Recepción y desembalaje",
    "items": [
     "Coloque el embalaje cerca del lugar definitivo, de pie y nivelado, con espacio para que dos personas maniobren [oficial]",
     "Abra la caja y retire el cable de alimentación y la caja de accesorios que están sobre la espuma [oficial]",
     "Retire la espuma superior y, con las asas de la bolsa, levante la impresora y colóquela sobre una superficie plana y nivelada [oficial]",
     "Retire la funda de microfibra y todo el embalaje exterior antes de conectar la alimentación [oficial]",
     "Si no encuentra el cable de alimentación o el USB-C, revise todas las cajas del envío [oficial]",
     "Conserve todo el embalaje original, incluidos los insertos: es necesario para el servicio en garantía y para transportar el equipo [oficial]",
     "Inspeccione la carcasa, la cubierta y los puertos en busca de golpes y fotografíe cualquier daño antes de firmar la recepción [ACP]"
    ],
    "tabla": {
     "cab": [
      "Bulto",
      "Dimensiones",
      "Peso"
     ],
     "filas": [
      [
       "Impresora",
       "52,3 × 55 × 71,4 cm",
       "22,6 kg"
      ],
      [
       "Finish Kit",
       "48,0 × 32,0 × 28,0 cm",
       "3,4 kg"
      ],
      [
       "Cartucho de resina",
       "8,9 × 10,2 × 28,6 cm",
       "1,5 kg"
      ],
      [
       "Tanque de resina",
       "41,3 × 40,0 × 8,7 cm",
       "0,9 kg"
      ],
      [
       "Plataforma de impresión",
       "24,0 × 15,0 × 10,0 cm",
       "1 kg"
      ],
      [
       "Mezclador",
       "28,0 × 12,5 × 3,9 cm",
       "0,1 kg"
      ]
     ],
     "nota": "El tanque, la plataforma, los cartuchos y otros accesorios llegan en cajas separadas de la impresora."
    },
    "guias": [
     "desembalar"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C05-01",
     "C05-02",
     "C05-03"
    ]
   },
   {
    "id": "5.3",
    "t": "Ubicación y condiciones ambientales",
    "items": [
     "Temperatura de operación: 18–28 °C [oficial]",
     "Humedad relativa admisible: no documentada en las fuentes descargadas; confírmela con Formlabs antes de aprobar el local [verificar]",
     "Oriente la impresora de espaldas a ventanas exteriores para que la luz no cure la resina del tanque con la cubierta abierta [oficial]",
     "No cubra la impresora con fundas ni embalajes durante la impresión: aislarla puede dañarla [oficial]",
     "Deje libre la parte trasera: allí están el filtro de malla (entrada de aire de la LPU), el interruptor y los puertos [oficial]",
     "Mantenga libre la rejilla del ventilador de la parte inferior [oficial]",
     "Ubique el equipo lejos de pasillos de alto tránsito y de fuentes de vibración; mover la impresora puede requerir volver a nivelarla [ACP]",
     "Coloque la estación de trabajo cerca de un lavaojos y con ventilación evaluada por Seguridad y Ambiente [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "5.4",
    "t": "Conexión eléctrica",
    "items": [
     "Requisitos: 100–240 V CA, máximo 4,8 A, 50/60 Hz, 480 W [oficial]",
     "Conecte el cable incluido a la toma trasera de la impresora y a un tomacorriente [oficial]",
     "Formlabs recomienda un SAI (UPS); no requiere salida de onda senoidal pura y debe dimensionarse con el consumo pico de 480 W [oficial]",
     "Si el edificio sufre caídas o cortes de tensión, Formlabs sugiere conectar la impresora a un SAI (Error 1.226.5) [oficial]",
     "No use extensiones ni regletas no aprobadas por el área eléctrica [ACP]",
     "No opere el equipo con un cable o enchufe dañado [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/"
    ],
    "fotos": [
     "C05-04"
    ]
   },
   {
    "id": "5.5",
    "t": "Primer encendido y asistente de configuración",
    "items": [
     "Encienda con el interruptor trasero izquierdo; la primera vez, la pantalla muestra una serie de pasos de configuración (onboarding) [oficial]",
     "Retire la película protectora de la pantalla y siga las indicaciones [oficial]",
     "Si la impresora no inicia ni muestra el asistente, compruebe que la cubierta esté cerrada y que estén los dos imanes de interbloqueo en su borde inferior [oficial]",
     "La guía oficial pide conectar la impresora a internet para completar la configuración e instalar el firmware con todas las funciones [oficial]",
     "En la ACP, no conecte la impresora a internet ni a la red institucional sin autorización de seguridad informática; consulte el capítulo 8 [ACP]",
     "Si el asistente puede completarse sin internet y actualizar el firmware por USB desde PreForm, confírmelo en el equipo institucional [verificar]",
     "El asistente también solicita nivelar la impresora e insertar los consumibles; puede repetirse en Settings › General › Show onboarding (Mostrar configuración inicial) [oficial]",
     "Elija la configuración de privacidad de la cámara durante el asistente [oficial]"
    ],
    "guias": [
     "encender",
     "instalar-impresora"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/"
    ],
    "fotos": [
     "C01-02"
    ]
   },
   {
    "id": "5.6",
    "t": "Nivelación",
    "items": [
     "La impresora debe estar completamente nivelada para dosificar correctamente la resina y no sobrellenar el tanque [oficial]",
     "Durante la inicialización, la impresora comprueba si la superficie está nivelada; solo hay que nivelar cuando la pantalla lo pide [oficial]",
     "Para nivelar sin aviso: Settings › Tools › Level printer (Nivelar impresora) [oficial]",
     "Deslice el disco de nivelación incluido alrededor de la pata indicada: en sentido horario la eleva y en sentido antihorario la baja [oficial]",
     "La impresora está nivelada cuando el punto central de los anillos concéntricos se vuelve verde [oficial]",
     "Si pide nivelación estando físicamente nivelada, recalibre el acelerómetro con un nivel de burbuja (Settings › Tools › Calibration › Accelerometer) [oficial]",
     "Si debe nivelarse con frecuencia sin haberla movido, contacte a Formlabs Support [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
    ],
    "fotos": [
     "C05-05"
    ]
   },
   {
    "id": "5.7",
    "t": "Instalación de tanque, mezclador, plataforma y cartucho",
    "items": [
     "Tanque: retire el embalaje y la tapa, colóquelo plano entre los pestillos azules con el pico hacia atrás, presione los lados con los pulgares y cierre ambos pestillos [oficial]",
     "Mezclador: retire el embalaje, abra su pestillo, insértelo en el soporte con el cuerpo plano dentro del tanque y ciérrelo [oficial]",
     "Si las dos piezas del mezclador se separaron, ensamble primero el brazo en las muescas del cuerpo [oficial]",
     "Plataforma: levante el pestillo, alinee la plataforma con su soporte, empújela y baje el pestillo [oficial]",
     "Cartucho: agítelo, alinéelo con la abertura trasera y bájelo hasta que quede a ras; con el equipo encendido, la pantalla muestra un mensaje y suena un aviso al detectarlo [oficial]",
     "Abra la tapa de ventilación del cartucho antes de imprimir para que el tanque se llene correctamente [oficial]",
     "Use guantes: la resina puede causar irritación o reacción alérgica en la piel [oficial]"
    ],
    "guias": [
     "instalar-tanque",
     "instalar-mezclador",
     "instalar-plataforma",
     "instalar-cartucho"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
     "https://formlabs.com/global/support/Starting-a-remote-print/"
    ],
    "fotos": [
     "C05-06",
     "C05-07"
    ]
   },
   {
    "id": "5.8",
    "t": "Estaciones de lavado y curado y organización del área",
    "items": [
     "Prepare el Finish Kit o la Form Wash y la Form Cure en el espacio reservado junto a la impresora [oficial]",
     "Coloque la Form Wash y la Form Cure sobre una superficie despejada y nivelada [oficial]",
     "Mantenga la Form Cure alejada de paredes y cortinas [oficial]",
     "Use la bomba de sifón para llenar el cubo de lavado con solvente sin derramarlo [oficial]",
     "Disponga el flujo de trabajo en una sola dirección: impresora → lavado → secado → curado → retiro de soportes [ACP]",
     "Destine un área separada y rotulada para recipientes de residuos de resina, solvente usado y sólidos contaminados [ACP]",
     "Tenga a mano toallas de papel, guantes de repuesto, SDS impresas y material para derrames [ACP]"
    ],
    "guias": [
     "configurar-finish-kit"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Safety-with-Form-Cure/"
    ],
    "fotos": [
     "C17-01"
    ]
   },
   {
    "id": "5.9",
    "t": "Lista de verificación antes del primer encendido",
    "p": "Lista propuesta por la ACP a partir de los requisitos oficiales. Marque cada punto antes de energizar la impresora por primera vez.",
    "items": [
     "Superficie estable y nivelada con espacio mínimo de 40,7 × 47,8 × 84,4 cm [oficial]",
     "Temperatura del local entre 18 y 28 °C; humedad registrada [ACP]",
     "Todo el embalaje exterior y la funda de microfibra retirados; embalaje original guardado [oficial]",
     "Cubierta cerrada y los dos imanes de interbloqueo presentes [oficial]",
     "Tomacorriente que cumple 100–240 V CA, 4,8 A, 50/60 Hz; SAI disponible si se aprobó [oficial]",
     "Filtro de malla trasero colocado y parte trasera despejada [oficial]",
     "Autorización de seguridad informática para el modo de conexión elegido (USB, LAN o internet) [ACP]",
     "EPP, SDS, lavaojos y material para derrames disponibles [ACP]",
     "PreForm instalado en el computador asignado [oficial]",
     "Bitácora del equipo abierta para registrar nombre de serie, versión de firmware y fecha de instalación (uso interno) [ACP]"
    ],
    "guias": [
     "instalar-impresora"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C04-11"
    ]
   },
   {
    "id": "5.10",
    "t": "Traslado y embalaje para envío",
    "items": [
     "Retire la plataforma, el mezclador, el tanque y el cartucho antes de mover o embalar la impresora [oficial]",
     "Apague con el interruptor trasero y desconecte la alimentación [oficial]",
     "Limpie la resina de la plataforma, guarde el tanque con su tapa y el cartucho con la tapa de ventilación cerrada [oficial]",
     "Use las dos espumas inferiores, la espuma superior, la bolsa de nailon y la funda de microfibra originales [oficial]",
     "Si envía la impresora a Formlabs para servicio, no incluya la plataforma, el tanque, los cables ni otros accesorios: no se devuelven [oficial]",
     "Tras el traslado, la impresora puede pedir una nueva nivelación [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Shipping-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/"
    ],
    "fotos": [
     "C05-08"
    ]
   }
  ]
 },
 {
  "n": 6,
  "id": "encendido",
  "icon": "power",
  "nivel": "Usuario nuevo",
  "titulo": "Encendido y apagado",
  "resumen": "Procedimiento real de encendido, inicialización, apagado, reinicio y recuperación tras un corte eléctrico de la Form 4. La impresora se enciende y se apaga con un único interruptor físico situado en la parte trasera izquierda.",
  "secciones": [
   {
    "id": "6.1",
    "t": "Controles de alimentación reales de la Form 4",
    "p": "Las fuentes oficiales documentan un solo interruptor de encendido, en la parte trasera izquierda. No se documenta un botón de encendido frontal.",
    "items": [
     "Interruptor de encendido (power switch): parte trasera izquierda de la impresora, junto a la toma de alimentación y al filtro de malla trasero [oficial]",
     "Posición ON: enciende la impresora; posición 0: la apaga [oficial]",
     "Botón de restablecimiento (reset button): sobre el puerto USB trasero; solo se usa para el restablecimiento de fábrica, no para encender ni apagar [oficial]",
     "Las fuentes descargadas no describen una opción de apagado por software en la pantalla; confirme en el firmware instalado si existe [verificar]",
     "No hay otros interruptores ni botones de alimentación documentados; no intente encender el equipo desde otro punto [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/"
    ],
    "fotos": [
     "C03-02",
     "C04-14"
    ]
   },
   {
    "id": "6.2",
    "t": "Inspección visual y verificación previa",
    "items": [
     "Compruebe que la cubierta naranja esté cerrada y que los imanes de interbloqueo estén en su lugar [oficial]",
     "Verifique que no haya resina en el interruptor, la toma de alimentación ni los puertos traseros [oficial]",
     "Revise el cable de alimentación: no opere con cable o enchufe dañado [oficial]",
     "Inspeccione el tanque en busca de residuos y verifique que la plataforma esté limpia y seca antes de imprimir [oficial]",
     "Inspeccione el cartucho en busca de fugas, en especial alrededor de la falda y de la válvula de goma [oficial]",
     "Confirme que el filtro de malla trasero esté colocado y la rejilla inferior despejada [oficial]",
     "Registre en la bitácora cualquier anomalía antes de encender [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Safety-with-Form-Wash/"
    ],
    "fotos": [
     "C02-05"
    ]
   },
   {
    "id": "6.3",
    "t": "Encendido e inicialización",
    "items": [
     "Conecte el cable de alimentación a la impresora y al tomacorriente [oficial]",
     "Coloque el interruptor trasero izquierdo en la posición ON; la impresora se inicializa [oficial]",
     "Durante la inicialización, la impresora comprueba si está nivelada; si lo pide, nivélela en Settings › Tools › Level printer [oficial]",
     "La primera vez que recibe alimentación, muestra el asistente de configuración (onboarding) [oficial]",
     "Si no inicializa, compruebe la cubierta cerrada y los dos imanes de interbloqueo; si faltan, vuelva a pegarlos con adhesivo y cierre la cubierta cuando seque [oficial]",
     "Si el problema persiste con ambos imanes presentes, reinicie, actualice el firmware y vuelva a intentarlo; luego contacte a Formlabs Support [oficial]",
     "Con el cartucho insertado y el equipo encendido, la pantalla muestra un mensaje y emite un aviso sonoro al detectarlo [oficial]"
    ],
    "guias": [
     "encender"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C06-01",
     "C04-11"
    ]
   },
   {
    "id": "6.4",
    "t": "Revisión de mensajes y preparación para imprimir",
    "items": [
     "Lea los mensajes de la pantalla; los errores tienen el formato X.YY.ZZ y en la Form 4 empiezan por 1 [oficial]",
     "Inserte cartucho (con la tapa de ventilación abierta), tanque compatible, mezclador bloqueado y plataforma limpia [oficial]",
     "Confirme en pantalla que el mezclador está bloqueado y que la plataforma está limpia y bloqueada (o pulse Tank / Build Platform en la pantalla principal) [oficial]",
     "Cuando los consumibles coinciden y están confirmados, el estado cambia a Ready (Lista) [oficial]",
     "La impresora puede precalentar la resina al recibir un trabajo y muestra Preheating en la esquina superior derecha [oficial]",
     "Antes de imprimir, la impresora llena el tanque, calienta y mezcla la resina y verifica residuos [oficial]"
    ],
    "guias": [
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C06-02"
    ]
   },
   {
    "id": "6.5",
    "t": "Apagado normal",
    "p": "El procedimiento documentado por Formlabs para apagar la Form 4 es colocar el interruptor trasero en la posición 0.",
    "items": [
     "Confirme que no haya ninguna impresión en curso; si la hay, espere a que termine o cancélela en la pantalla [ACP]",
     "Retire la plataforma con la pieza y limpie la resina para que la luz ambiente no la cure sobre la placa metálica [oficial]",
     "Coloque el interruptor trasero en la posición 0 [oficial]",
     "Para periodos sin uso, cierre la tapa de ventilación del cartucho y mantenga la cubierta cerrada para proteger la Release Texture del polvo [oficial]",
     "Si se apaga la impresora durante un trabajo, la impresión no se reanuda [oficial]",
     "Registre en la bitácora la hora de apagado y el estado de los consumibles [ACP]"
    ],
    "guias": [
     "apagar"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Shipping-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C30-01"
    ]
   },
   {
    "id": "6.6",
    "t": "Reinicio y restablecimiento de fábrica",
    "items": [
     "Reinicio (power cycle): apague con el interruptor trasero, déjela apagada al menos 30 segundos y vuelva a encenderla [oficial]",
     "El reinicio es el primer paso recomendado ante fallos de software, errores o problemas eléctricos, junto con actualizar el firmware y PreForm [oficial]",
     "Restablecimiento de fábrica desde la pantalla: Settings › General › Factory reset › Reset › Reset [oficial]",
     "El restablecimiento borra trabajos, configuraciones, conexiones de red y registros de diagnóstico; descargue antes los registros [oficial]",
     "Si la pantalla no responde: apague, encienda y, cuando aparezca el logotipo de Formlabs, mantenga pulsado el botón sobre el puerto USB al menos 10 segundos hasta ver Resetting to factory defaults [oficial]",
     "Si pulsa el botón demasiado pronto, la impresora no arranca y la pantalla parpadea hasta que se reinicie [oficial]",
     "El restablecimiento de fábrica lo decide un operador capacitado tras consultar la bitácora [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C06-03"
    ]
   },
   {
    "id": "6.7",
    "t": "Recuperación tras un corte eléctrico",
    "items": [
     "Si se pierde o se interrumpe la alimentación, la impresión en curso no puede reanudarse y falla [oficial]",
     "Al reiniciarse por un corte durante la impresión, la pantalla muestra Error 1.226.5: Printer reset while printing [oficial]",
     "Retire la plataforma y la pieza fallida; inspeccione y limpie el tanque (raspador de plástico u hoja de limpieza) antes de imprimir de nuevo [oficial]",
     "Si el error se repite, pruebe otro tomacorriente u otro cable; si persiste, la fuente de alimentación puede estar defectuosa [oficial]",
     "Para evitarlo, Formlabs recomienda un SAI (UPS) dimensionado con el consumo pico de 480 W [oficial]",
     "Verifique que la temperatura del local haya vuelto a 18–28 °C antes de reanudar la producción [ACP]"
    ],
    "guias": [
     "retirar-impresion-fallida",
     "imprimir-lamina-limpieza"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "ILU-18"
    ]
   },
   {
    "id": "6.8",
    "t": "Cuándo desconectar completamente el equipo",
    "items": [
     "Antes de cualquier mantenimiento que lo exija: apague, desconecte el cable y espere cinco minutos antes de continuar [oficial]",
     "Tras un derrame de resina: interruptor en 0 y cable desconectado antes de inspeccionar y limpiar [oficial]",
     "Antes de manipular el husillo del eje Z (riesgo de aplastamiento y atrapamiento) [oficial]",
     "Antes de mover, embalar o enviar la impresora [oficial]",
     "Ante daño eléctrico, olor a quemado o humo, si es seguro hacerlo [ACP]",
     "Deje secar completamente los componentes limpiados con IPA antes de volver a conectar el equipo [oficial]",
     "Nunca vuelva a conectar la alimentación con los paneles retirados [tecnico]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "Realizar mantenimiento con la impresora conectada aumenta el riesgo de descarga eléctrica. Desconecte el cable y espere cinco minutos. [oficial]"
     }
    ],
    "guias": [
     "apagar"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Shipping-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/"
    ],
    "fotos": [
     "C06-01"
    ]
   },
   {
    "id": "6.9",
    "t": "Equipo en espera y modo High Volume Manufacturing",
    "items": [
     "Con firmware 1.15.0 o posterior se puede activar Settings › Configuration › High Volume Manufacturing mode para mantener la impresora siempre lista [oficial]",
     "En ese modo, el tanque se mantiene lleno, la resina se conserva a temperatura hasta 75 minutos y se mezcla de forma continua [oficial]",
     "Después de 75 minutos, el mezclador funciona una vez cada 10 segundos durante 4 días [oficial]",
     "Al activarlo aparece un icono de fábrica en la barra de estado y se desactiva el ajuste independiente Resin preheating [oficial]",
     "Decida con la jefatura si el equipo puede quedar energizado fuera del horario laboral; por defecto, propóngase apagarlo al final de la jornada si no hay trabajos [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "S06-01"
    ]
   }
  ]
 },
 {
  "n": 7,
  "id": "pantalla",
  "icon": "monitor",
  "nivel": "Operador capacitado",
  "titulo": "Pantalla táctil y configuración",
  "resumen": "Estructura de la interfaz de la pantalla táctil de la Form 4 con los nombres reales de menús documentados por Formlabs: inicio, cola de trabajos, configuración, conectividad, herramientas, mantenimiento, diagnóstico, actualizaciones e información del equipo.",
  "secciones": [
   {
    "id": "7.1",
    "t": "La pantalla y la barra de estado",
    "items": [
     "Pantalla táctil interactiva de 7 pulgadas, 1280 × 800; es el medio principal para controlar la impresora [oficial]",
     "La barra de estado superior muestra el nombre de serie (formato AdjectiveAnimal) o el nombre personalizado del equipo [oficial]",
     "El icono de cámara de la esquina superior derecha indica si la cámara está habilitada (blanco) o deshabilitada (gris y tachado) [oficial]",
     "Con High Volume Manufacturing mode activo aparece un pequeño icono de fábrica en la barra de estado [oficial]",
     "Durante el precalentamiento de la resina aparece Preheating en la esquina superior derecha [oficial]",
     "En una Form 4B correctamente configurada, la barra de estado es azul e indica Form 4B [oficial]",
     "Limpie la resina de la pantalla con un paño de microfibra humedecido con poca cantidad de IPA [oficial]",
     "Los nombres de menú se citan en inglés tal como aparecen; la interfaz en otros idiomas depende de la versión de firmware [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "C03-01",
     "C07-01"
    ]
   },
   {
    "id": "7.2",
    "t": "Pantalla de inicio y trabajos de impresión",
    "items": [
     "El icono de engranaje de la esquina inferior izquierda de la pantalla Home (Inicio) abre el menú Settings (Configuración) [oficial]",
     "Queue (Cola): los trabajos enviados desde PreForm se añaden automáticamente; el botón de reproducción junto al trabajo abre la pantalla Printing e inicia la impresión [oficial]",
     "History (Historial): trabajos completados; al tocar uno se ven sus datos y Add to queue (Añadir a la cola) lo agrega al final de la cola [oficial]",
     "Favorites (Favoritos): trabajos marcados con Favorite para reimprimirlos fácilmente [oficial]",
     "Los trabajos quedan almacenados en la memoria interna; si falta espacio, elimine trabajos antiguos de la Queue (errores 1.196.3 y 1.15.6) [oficial]",
     "Estado de la impresora: Ready (Lista) cuando los consumibles coinciden y están confirmados; Not Ready en caso contrario [oficial]",
     "Los botones Tank y Build Platform de la pantalla principal permiten confirmar que el tanque y la plataforma están listos [oficial]",
     "Antes de pulsar el botón de reproducción, compruebe que la plataforma esté limpia y que el material del trabajo coincida con el del tanque [ACP]"
    ],
    "guias": [
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Starting-a-print-job-on-the-printer-touchscreen/",
     "https://formlabs.com/global/support/Starting-a-remote-print/"
    ],
    "fotos": [
     "C01-02"
    ]
   },
   {
    "id": "7.3",
    "t": "Mapa del menú Settings (Configuración)",
    "p": "Rutas de menú que los artículos oficiales documentan para la generación Form 4. La disposición exacta puede variar con la versión de firmware.",
    "items": [
     "Las funciones de Connectivity, Support y Analytics pueden enviar datos fuera de la red: no las active sin autorización (capítulo 8) [ACP]",
     "Los nombres de menú se escriben en inglés en este manual para que coincidan con la pantalla [ACP]",
     "Documente en la bitácora cualquier cambio de configuración, con fecha y responsable [ACP]",
     "Si un menú no aparece, compare la versión de firmware con las notas de versión de Formlabs [oficial]"
    ],
    "tabla": {
     "cab": [
      "Ruta",
      "Función",
      "Fuente"
     ],
     "filas": [
      [
       "Settings › General › About this printer",
       "Modelo, nombre de serie, nombre visible (Display name), almacenamiento y direcciones MAC",
       "[oficial]"
      ],
      [
       "Settings › General › Show onboarding",
       "Repetir el asistente de configuración inicial",
       "[oficial]"
      ],
      [
       "Settings › General › Factory reset",
       "Restablecer valores de fábrica",
       "[oficial]"
      ],
      [
       "Settings › Connectivity",
       "Ver la dirección IP; Wi-Fi, Ethernet, Manual IP; Remote printing and monitoring",
       "[oficial]"
      ],
      [
       "Settings › Configuration",
       "Camera, Notifications and alerts, High Volume Manufacturing mode, Resin preheating",
       "[oficial]"
      ],
      [
       "Settings › Tools",
       "Level printer, Inspect optics, Align build platform, Calibration (Accelerometer, Fit Tuning), Move motors",
       "[oficial]"
      ],
      [
       "Settings › Support",
       "Send diagnostic information, Remote Assistance",
       "[oficial]"
      ],
      [
       "Settings › Analytics",
       "Share print logs, Share post-print photos",
       "[oficial]"
      ],
      [
       "Settings › Firmware Updates",
       "Versión de firmware y actualizaciones",
       "[oficial]"
      ],
      [
       "Maintenance › Print cleaning sheet",
       "Imprimir la hoja de limpieza del tanque",
       "[oficial]"
      ]
     ],
     "nota": "Un artículo sitúa Resin preheating en Settings › General y otro en Settings › Configuration; Analytics aparece como Settings › Analytics y como Settings › General › Analytics. Confirme la ruta en el firmware instalado [verificar]."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Printing-with-High-Volume-Manufacturing-mode-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Troubleshooting-a-Dashboard-connection/",
     "https://formlabs.com/global/support/viewing-the-mac-address-of-your-formlabs-device/"
    ],
    "fotos": [
     "C07-02"
    ]
   },
   {
    "id": "7.4",
    "t": "Consumibles, material y avisos configurables",
    "items": [
     "Al insertar un cartucho, la pantalla muestra un mensaje y recuerda abrir la tapa de ventilación (aviso Cartridge inserted) [oficial]",
     "Al insertar un tanque, pide confirmar que el mezclador está insertado y bloqueado (aviso Lock mixer) [oficial]",
     "Al insertar la plataforma, pide confirmar que está limpia y bloqueada (aviso Clean build platform) [oficial]",
     "Tras una falla detectada o marcada, recuerda limpiar el tanque (aviso Clean resin tank) [oficial]",
     "Con firmware 1.15.2 o posterior, estos avisos se activan o desactivan en Settings › Configuration › Notifications and alerts [oficial]",
     "Formlabs recomienda desactivarlos solo si el operador realiza esas comprobaciones de forma rutinaria sin aviso [oficial]",
     "Propuesta ACP: mantener activados todos los avisos mientras haya usuarios en formación [ACP]",
     "La impresora verifica que la resina del tanque y del cartucho coincida con el trabajo; si no, muestra errores del grupo 6 [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "S07-01"
    ]
   },
   {
    "id": "7.5",
    "t": "Herramientas y mantenimiento desde la pantalla",
    "items": [
     "Settings › Tools › Level printer: muestra el estado de nivelación y guía el ajuste con el disco de nivelación [oficial]",
     "Settings › Tools › Inspect optics: prueba de la Backlight Unit sola (Backlight only) y con la LPU (Backlight and LPU), con papel sobre la LPU [oficial]",
     "Settings › Tools › Align build platform: alineación de la plataforma tras ciertas reparaciones [oficial]",
     "Settings › Tools › Calibration › Accelerometer: recalibración del acelerómetro con nivel de burbuja [oficial]",
     "Settings › Tools › Calibration › Fit Tuning: ajustes de ajuste dimensional almacenados [oficial]",
     "Tools › Move motors: prueba de movimiento de motores usada en diagnóstico [oficial]",
     "Maintenance › Print cleaning sheet: imprime una hoja fina sobre la película para retirar residuos del tanque [oficial]"
    ],
    "guias": [
     "imprimir-lamina-limpieza",
     "fit-tuning"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C07-03"
    ]
   },
   {
    "id": "7.6",
    "t": "Diagnóstico y mensajes de error",
    "items": [
     "Los códigos tienen el formato X.YY.ZZ: X es la máquina (1 en la generación Form 4), YY el subsistema y ZZ el error concreto [oficial]",
     "Grupos principales: 1 control y motores; 3 calentador y temperatura; 4 acelerómetro; 5 retroiluminación; 6 consumibles; 7 detección de residuos; 8 mezclador; 9 dosificador; 10 LPU; 12 cámara; 13 fase de compresión; 15 estado de impresión [oficial]",
     "Pasos generales: firmware al día, actualizar PreForm y regenerar el trabajo, reiniciar con 30 segundos de espera, reinstalar o revertir el firmware [oficial]",
     "Registros de diagnóstico con internet: Settings › Support › Send diagnostic information › Upload [oficial]",
     "Registros sin internet: en PreForm, Edit Job Setup › seleccionar la impresora › Download Logs; se guardan en formato FORMLOGS cifrado [oficial]",
     "En la ACP, use el método sin internet salvo autorización expresa para subir registros [ACP]",
     "Al abrir un caso, aporte foto del código, contexto, frecuencia, resina y ajustes, registros y pasos ya intentados [oficial]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C06-02"
    ]
   },
   {
    "id": "7.7",
    "t": "Actualizaciones de firmware",
    "items": [
     "Versión actual y actualizaciones: Settings › Firmware Updates [oficial]",
     "Con conexión a internet, la impresora recibe avisos de nuevas versiones; se instalan con Install en la pantalla Firmware Update [oficial]",
     "Sin internet en la impresora: PreForm descarga el firmware y lo envía por USB, Wi-Fi o Ethernet (Edit Job Setup › Firmware Update › Update) y en la pantalla se pulsa Continue [oficial]",
     "Tras instalar, confirme el reinicio o espere 30 segundos para el reinicio automático [oficial]",
     "Puede volver a una versión anterior compatible con el modelo y con la versión de PreForm instalada [oficial]",
     "Las actualizaciones de firmware están firmadas y cifradas [oficial]",
     "Proponga a Tecnología un procedimiento de actualización por USB desde un equipo autorizado y registre cada versión instalada [ACP]"
    ],
    "guias": [
     "actualizar-firmware"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Connectivity-and-Security/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "7.8",
    "t": "Cámara, privacidad y analítica",
    "items": [
     "Activar o desactivar la cámara: Settings › Configuration › Camera (ON/OFF) [oficial]",
     "Con la cámara habilitada, la impresora guarda una foto al final de cada impresión [oficial]",
     "Settings › Analytics › Share post-print photos controla si esa foto se envía a Formlabs cuando hay internet [oficial]",
     "Settings › Analytics › Share print logs comparte registros de impresión con Formlabs [oficial]",
     "Con trabajos de PreForm 3.35, el LED de la cámara parpadea al final aunque esté deshabilitada, pero no se toma foto [oficial]",
     "Propuesta ACP: cámara y analítica desactivadas por defecto salvo autorización de seguridad informática [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C07-04",
     "C07-05"
    ]
   },
   {
    "id": "7.9",
    "t": "Información del equipo y nombre visible",
    "items": [
     "Settings › General › About this printer muestra el modelo (Model), el nombre de serie y otros datos del equipo [oficial]",
     "Con firmware 1.14.0 o posterior, Display name permite asignar un nombre de hasta 20 caracteres; aparece en la pantalla, en PreForm y en Dashboard [oficial]",
     "Cambiar el nombre visible no modifica el nombre de serie [oficial]",
     "Al guardar el nombre, la pantalla muestra Display name set successfully [oficial]",
     "Propuesta ACP: use un nombre genérico de inventario que no revele ubicación, red ni usuario [ACP]",
     "No fotografíe ni publique pantallas que muestren nombre de serie, IP, MAC o nombre de red [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/Changing-your-printer-s-display-name-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C07-06",
     "C07-07"
    ]
   },
   {
    "id": "7.10",
    "t": "Simulación educativa de la pantalla",
    "p": "El manual interactivo puede incluir una simulación de los menús anteriores con fines de capacitación. La simulación es local y no se conecta a la impresora.",
    "items": [
     "La simulación reproduce solo las rutas de menú documentadas en este capítulo [ACP]",
     "No envía comandos, no detecta impresoras y no requiere red [ACP]",
     "Las capturas reales del equipo institucional deben tomarse sin mostrar datos sensibles; quedan como fotos pendientes [verificar]",
     "Cuando una pantalla del equipo difiera de la simulación, prevalece la pantalla real y la documentación de Formlabs [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C03-01"
    ]
   }
  ]
 },
 {
  "n": 8,
  "id": "red",
  "icon": "wifi",
  "nivel": "Operador capacitado",
  "titulo": "Conexión a red, PreForm y Dashboard",
  "resumen": "Opciones de conexión de la Form 4 (USB, Ethernet y Wi-Fi en red local) frente a las funciones que dependen de servicios externos de Formlabs (Dashboard, impresión remota, notificaciones, cámara remota y analítica), con advertencias de seguridad informática para la ACP.",
  "secciones": [
   {
    "id": "8.1",
    "t": "Tres modos de conexión: sin red, red local o internet",
    "p": "Formlabs describe tres formas de conectar un computador con sus equipos. Las dos primeras no requieren salida a internet.",
    "items": [
     "Propuesta ACP: usar por defecto el modo USB o red local aislada, y habilitar el modo con internet solo con autorización escrita de seguridad informática [ACP]",
     "El tráfico externo de los equipos Formlabs se cifra mediante SSL/HTTPS [oficial]",
     "Las actualizaciones de firmware están firmadas y cifradas [oficial]",
     "No publique en este manual ni en documentos compartidos direcciones IP, contraseñas, nombres de red, credenciales ni nombres de serie [ACP]"
    ],
    "tabla": {
     "cab": [
      "Modo",
      "Qué permite",
      "Requiere internet",
      "Etiqueta"
     ],
     "filas": [
      [
       "USB, sin red de ningún tipo",
       "Enviar trabajos desde PreForm y actualizar firmware",
       "No",
       "[oficial]"
      ],
      [
       "Solo red local (LAN) por Ethernet o Wi-Fi",
       "Que varios computadores con PreForm envíen trabajos",
       "No",
       "[oficial]"
      ],
      [
       "LAN con acceso a internet",
       "Dashboard, actualizaciones de firmware desde la pantalla, impresión remota",
       "Sí",
       "[oficial]"
      ]
     ],
     "nota": "PreForm funciona en los mismos tres modos que la impresora."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Connectivity-and-Security/"
    ],
    "fotos": [
     "C08-01"
    ]
   },
   {
    "id": "8.2",
    "t": "Conexión local por USB",
    "items": [
     "El cable USB incluido está pensado para una conexión cableada y segura: conéctelo a la parte trasera de la impresora y al computador [oficial]",
     "La Form 4 tiene un puerto USB-C trasero (USB-C 2.0) [oficial]",
     "Si hay problemas con un cable USB-C a USB-C, pruebe un cable USB-C a USB-A [oficial]",
     "Si un trabajo llega dañado por la red (Error 1.240.5), Formlabs recomienda reenviarlo por una conexión más estable, como USB [oficial]",
     "Diagnóstico USB: pruebe otro cable, revise si el puerto tiene resina (limpiar con hisopo e IPA y dejar secar) y verifique que la impresora aparezca en el Administrador de dispositivos de Windows [oficial]",
     "Es la opción recomendada por la ACP cuando no exista autorización para conectar el equipo a la red [ACP]"
    ],
    "guias": [
     "conectar-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "8.3",
    "t": "Conexión por Ethernet en la red local",
    "items": [
     "Puerto RJ-45 trasero; Ethernet 10BASE-T/100BASE-TX/1000BASE-T (1000 Mbit) [oficial]",
     "Use un cable Ethernet CAT-5 blindado entre la impresora y la red local [oficial]",
     "La impresora puede configurarse con IP estática: Ethernet › Manual IP › Use manual IP (ON), e introducir IP address, Subnet mask, Default gateway y Name Server [oficial]",
     "La dirección IP de la impresora se consulta en Settings › Connectivity [oficial]",
     "Los valores de IP los asigna el área de Tecnología; regístrelos solo en la documentación interna restringida [ACP]",
     "Conectar el equipo a una LAN no basta para enviar datos a Dashboard: eso requiere salida a internet [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
     "https://formlabs.com/global/support/Adding-and-removing-printers-on-Dashboard/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "8.4",
    "t": "Wi-Fi: configuración y desactivación",
    "items": [
     "Wi-Fi integrado: IEEE 802.11 b/g/n/ac, 2,4 y 5 GHz, seguridad WPA/WPA2 [oficial]",
     "Configuración: icono de engranaje › Settings › Connectivity › Wi-Fi, activar Use Wi-Fi, elegir la red e introducir la contraseña [oficial]",
     "Para dejar una red: Settings › Connectivity › Wi-Fi, tocar la red conectada › Forget Network; habrá que volver a introducir la contraseña para reconectar [oficial]",
     "Para subir trabajos por Wi-Fi, el computador debe estar en la misma red que la impresora, salvo que se use impresión remota [oficial]",
     "El Wi-Fi puede apagarse desde la pantalla; si la política de seguridad lo exige, puede deshabilitarse físicamente con un puente en el conector Wi-Fi OFF de la placa base [oficial]",
     "La deshabilitación física exige retirar el panel derecho con el equipo desconectado [tecnico]",
     "No conecte la impresora a redes Wi-Fi institucionales ni a puntos de acceso móviles sin autorización de seguridad informática [ACP]"
    ],
    "guias": [
     "conectar-wifi"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
     "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/"
    ],
    "fotos": [
     "C08-02"
    ]
   },
   {
    "id": "8.5",
    "t": "PreForm: detección de la impresora y envío de trabajos",
    "items": [
     "PreForm se comunica con las impresoras de la red por el puerto 35 y las detecta mediante DNS multicast [oficial]",
     "Si la impresora no aparece en el Device List, añádala manualmente: Edit Job Setup › + Add Printer › escribir la IP de la pantalla › Connect [oficial]",
     "La Form 4 solo es visible en el Standard Workspace (View › Choose Workspace); seleccione también Show All en el menú Choose Printer [oficial]",
     "Print Now solo está disponible si la impresora está Ready to Print y sus consumibles coinciden con la resina del trabajo; si no, aparece Upload to Queue [oficial]",
     "En PreForm 3.29 o posterior, la ventana Print Now? pide verificar que la plataforma esté limpia y bloqueada (Confirm and Print Now) [oficial]",
     "No desconecte la impresora mientras se sube un trabajo [oficial]",
     "Si aparece Upload Failed, Formlabs indica restablecer la impresora, reiniciar PreForm y regenerar el archivo FORM [oficial]"
    ],
    "guias": [
     "conectar-preform",
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Manually-adding-a-printer-to-PreForm/",
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
     "https://formlabs.com/global/support/Sending-a-print-job-from-PreForm-to-a-printer/"
    ],
    "fotos": [
     "C08-03"
    ]
   },
   {
    "id": "8.6",
    "t": "Servicios externos: Dashboard, impresión remota y notificaciones",
    "p": "Estas funciones dependen de la nube de Formlabs (alojada en Amazon Web Services) y requieren que la impresora tenga salida a internet y una cuenta Formlabs.",
    "items": [
     "Dashboard: herramienta en línea para supervisar impresoras e impresiones a distancia, consumo de material, tanques y cartuchos, historial de trabajos y grupos de impresoras [oficial]",
     "Registro de la Form 4 en Dashboard: Settings › Connectivity › Remote printing and monitoring › Add account; se genera un código de cuatro caracteres [oficial]",
     "Impresión remota: requiere cuenta Formlabs e impresora conectada a internet; PreForm y la impresora intercambian datos a través de Dashboard [oficial]",
     "Notificaciones por SMS o correo (inicio y fin de impresión) se configuran en Dashboard; también existen notificaciones de Form Mobile App [oficial]",
     "Los trabajos remotos se almacenan en la cuenta privada de Formlabs en AWS; las transferencias usan URL firmadas, temporales y de un solo uso [oficial]",
     "Si alguien ya registró la impresora, volver a registrarla con el código añade su cuenta al grupo como miembro [oficial]",
     "No cree cuentas, no registre el equipo en Dashboard y no active Remote printing and monitoring sin autorización de seguridad informática [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Dashboard, la impresión remota, las notificaciones y la cámara remota envían datos fuera de la red institucional. No los habilite sin autorización de seguridad informática. [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Dashboard-Overview-and-Setup/",
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Adding-and-removing-printers-on-Dashboard/",
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C08-04",
     "C08-05"
    ]
   },
   {
    "id": "8.7",
    "t": "Cámara remota, analítica y asistencia remota",
    "items": [
     "La cámara permite timelapses, instantáneas de la plataforma desde Dashboard y fotos al final de cada impresión [oficial]",
     "Las instantáneas en vivo detrás de cortafuegos estrictos requieren salida hacia AWS Kinesis Video Streams (puerto 443) y servidores STUN de Google [oficial]",
     "Con la analítica activa y conexión a internet, la foto final se sube a los servidores de Formlabs [oficial]",
     "Remote Assistance (Settings › Support) da acceso a Formlabs Support para diagnóstico; actívela solo durante un caso abierto y con autorización [ACP]",
     "Si se habilita en la pantalla, la impresora envía datos de rendimiento a Formlabs [oficial]",
     "En PreForm, Help › Help Improve PreForm controla el envío de datos de uso; desactive la recolección de archivos FORM si pueden contener información protegida o sujeta a control de exportación [oficial]",
     "La cámara puede deshabilitarse, cubrirse o retirarse [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C08-06"
    ]
   },
   {
    "id": "8.8",
    "t": "Requisitos de red para el área de Tecnología",
    "p": "Información técnica oficial para que el área de Tecnología evalúe una eventual autorización. No implica que deba habilitarse.",
    "items": [
     "La impresora no puede configurarse con un servidor NTP interno del cliente [oficial]",
     "Formlabs no publica una lista cerrada de FQDN ni rangos de IP fijos [oficial]",
     "Cualquier apertura de puertos o dominios debe tramitarse y documentarse por el área de Tecnología [ACP]",
     "Evalúe ubicar la impresora en un segmento de red aislado si se autoriza la conexión en red [ACP]"
    ],
    "tabla": {
     "cab": [
      "Servicio",
      "Destino / puerto",
      "Uso"
     ],
     "filas": [
      [
       "PreForm ↔ impresora (LAN)",
       "Puerto 35; descubrimiento por mDNS",
       "Subida de trabajos y comunicación local"
      ],
      [
       "Dashboard",
       "Puerto 443 (HTTPS): api.formlabs.com, gateway.formlabs.com, *.amazonaws.com",
       "Supervisión en la nube"
      ],
      [
       "Comunicación en tiempo real",
       "devices.formlabs.com, puerto 7422 (salida)",
       "Mensajería NATS de la impresora"
      ],
      [
       "Hora",
       "NTP, UDP 123: *.formlabs.pool.ntp.org",
       "Sincronización; no admite servidor NTP interno"
      ],
      [
       "Actualizaciones de PreForm",
       "updates.formlabs.com, omaha.formlabs.com, formlabs-cdn.omaha-consulting.com (443)",
       "Comprobación y descarga de versiones"
      ],
      [
       "Telemetría de PreForm",
       "telemetry.formlabs.com; *.ingest.sentry.io",
       "Datos de uso y errores (opcional)"
      ]
     ],
     "nota": "Formlabs indica que algunas URL se asignan dinámicamente y que no dispone de rangos de IP fijos."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Connectivity-and-Security/"
    ],
    "fotos": [
     "S08-01"
    ]
   },
   {
    "id": "8.9",
    "t": "Pérdida de conectividad y diagnóstico",
    "items": [
     "Compruebe que la impresora y el computador con PreForm estén en la misma red y que PreForm y el firmware estén actualizados [oficial]",
     "Reinicie la impresora y, si procede, pruebe con otro computador [oficial]",
     "Consulte la IP en Settings › Connectivity y añada la impresora manualmente en PreForm [oficial]",
     "Haga ping a la IP de la impresora desde el computador; si ningún equipo responde, la red tiene restricciones de seguridad [oficial]",
     "Ethernet: revise el LED del puerto del conmutador, pruebe el cable en un computador y limpie el puerto si tiene resina [oficial]",
     "Error 1.225.1: error al conectar con la red Wi-Fi elegida; reinicie la impresora y el enrutador [oficial]",
     "Cortafuegos, VPN, listas de filtrado y políticas de contraseñas pueden impedir la detección: consulte al área de Tecnología [oficial]",
     "Si nada funciona, puede ser necesario reasentar o sustituir el SOM o la placa base [tecnico]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Manually-adding-a-printer-to-PreForm/"
    ],
    "fotos": [
     "G-conectar-preform-06"
    ]
   },
   {
    "id": "8.10",
    "t": "Política de seguridad informática propuesta para la ACP",
    "items": [
     "Conexión por defecto: USB desde un computador institucional autorizado [ACP]",
     "Red local: solo con aprobación de Tecnología, preferiblemente en un segmento aislado y con IP asignada por Tecnología [ACP]",
     "Internet, Dashboard, impresión remota, notificaciones, cámara remota, analítica y Remote Assistance: deshabilitados salvo autorización escrita [ACP]",
     "Cámara: desactivada en Settings › Configuration › Camera mientras no se autorice su uso [ACP]",
     "Wi-Fi: apagado desde la pantalla; evaluar con Tecnología si se requiere la deshabilitación física por hardware [ACP]",
     "Datos sensibles: no publicar IP, MAC, contraseñas, nombres de red, credenciales ni nombres de serie; no compartir fotografías con información sensible [ACP]",
     "Archivos FORM con información protegida: no participar en la recolección de archivos del programa de mejora de PreForm [oficial]",
     "Revisar esta política cuando Formlabs cambie los requisitos de conectividad publicados [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/"
    ],
    "fotos": [
     "C07-04"
    ]
   }
  ]
 },
 {
  "n": 9,
  "id": "resinas",
  "icon": "drop",
  "nivel": "Operador capacitado",
  "titulo": "Resinas y materiales",
  "resumen": "Familias de resinas compatibles con la Form 4, versiones de formulación, alturas de capa disponibles, almacenamiento, filtrado y Open Material Mode. Los datos de cada resina están en el catálogo de materiales; los tiempos de lavado y curado, en las tablas oficiales por material.",
  "secciones": [
   {
    "id": "9.1",
    "t": "Biblioteca de materiales compatible con la Form 4",
    "p": "La compatibilidad depende del material y de su versión. Use siempre la información de la tienda oficial y del artículo «Choosing the right resin» antes de comprar o cargar un cartucho.",
    "items": [
     "La tienda oficial lista 32 referencias compatibles con la Form 4 (incluye resinas, versiones y pigmentos del sistema Color); la página de especificaciones indica «23 industry-leading Formlabs materials» más materiales de terceros mediante Open Material Mode. La diferencia se debe a que la tienda cuenta versiones y pigmentos por separado [oficial]",
     "Categorías oficiales de la tienda: General Purpose (uso general), Impact Resistant (resistentes al impacto), High Stiffness y Temperature Resistant (rigidez y temperatura), Elastomeric (elastoméricas), Specialty (especiales), Casting (fundición) y Dental [oficial]",
     "La Form 4 no está habilitada para materiales de uso biocompatible: esos materiales requieren una Form 4B. Si se inserta un cartucho de resina biocompatible en una Form 4, la impresora muestra «Error 1.227.1: Resin cartridge is incompatible» [oficial]",
     "Elastic 50A Resin V1 se retiró el 17/03/2025 y su reemplazo es Flexible 50A Resin V2 (compatible con Form 4/B/L). El Castable Resin original no figura como compatible con la Form 4; para fundición la tienda lista Castable Wax, Clear Cast y True Cast [oficial]",
     "Si un material o versión no es compatible con la impresora seleccionada, PreForm no lo muestra en la lista de materiales [oficial]",
     "Formlabs avisa con al menos tres meses de antelación antes de retirar un material; durante la transición se venden ambas versiones en paralelo [oficial]",
     "Antes de adquirir una resina para un proyecto, confirme en el catálogo de este manual y en la tienda la compatibilidad con la Form 4, el tanque y la plataforma [ACP]"
    ],
    "tabla": {
     "cab": [
      "Familia (tienda)",
      "Ejemplos compatibles con la Form 4"
     ],
     "filas": [
      [
       "General Purpose",
       "Grey Resin V5, Black Resin V5, White Resin V5, Clear Resin V5, Fast Model Resin, Precision Model Resin, Color Resin y Color Base con pigmentos"
      ],
      [
       "Impact Resistant",
       "Tough 1000 Resin, Tough 1500 Resin V2, Tough 2000 Resin V2"
      ],
      [
       "High Stiffness / Temperature Resistant",
       "Rigid 4000 Resin, Rigid 10K Resin, High Temp Resin"
      ],
      [
       "Elastomeric",
       "Flexible 80A Resin (V1.1 y V2), Flexible 50A Resin, Silicone 40A Resin"
      ],
      [
       "Specialty",
       "ESD Resin, Flame Retardant Resin, Alumina 4N Resin"
      ],
      [
       "Casting",
       "Castable Wax Resin, Clear Cast Resin, True Cast Resin"
      ]
     ],
     "nota": "Fuente: materials_form4.json (tienda oficial). Durable Resin aparece sin categoría en la tienda. Consulte el catálogo de materiales para versión, propiedades, TDS y SDS."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Choosing-the-Right-Material/",
     "https://formlabs.com/global/support/What-happens-when-Formlabs-retires-a-material-formulation/",
     "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C09-01",
     "C09-02"
    ]
   },
   {
    "id": "9.2",
    "t": "Versiones de resina y ajustes de impresión",
    "p": "Formlabs reformula sus resinas periódicamente. Cada versión tiene su propio código de formulación, compatibilidad y ajustes de impresión.",
    "items": [
     "Las resinas de uso general para la generación Form 4 son la versión V5 (por ejemplo, Grey Resin V5, código FLGPGR05, disponible desde abril de 2024 con la razón «Form 4 generation»). Según el historial de versiones, V5 no se puede mezclar con versiones anteriores [oficial]",
     "Algunas versiones nuevas solo se admiten en la generación más reciente; por ejemplo, Tough 1500 Resin V2 solo es compatible con la generación Form 4, y Tough 1500 Resin V1.1 se retiró de la Form 4 el 31/12/2025 [oficial]",
     "Otros retiros programados en la Form 4/B/L: Tough 2000 Resin V1.1 y Durable Resin V2.1 (31/08/2026; reemplazos Tough 2000 Resin V2 y Tough 1000 Resin V1), Flexible 80A Resin V1.1 (31/12/2026; reemplazo Flexible 80A Resin V2) [oficial]",
     "En PreForm, en Job Setup › Choose Material, pase el cursor sobre el material para ver las versiones disponibles para la impresora seleccionada [oficial]",
     "Ajustes de impresión: «Default» (predeterminado y validado), «Beta» (no totalmente validado; puede no ser consistente) y «Legacy» (el Default anterior, útil para compatibilidad con trabajos antiguos) [oficial]",
     "Cada ajuste lleva una versión Major.Minor: un cambio mayor implica mejoras en fiabilidad, soportes o tiempo y puede requerir revalidar el flujo de trabajo; uno menor es un cambio pequeño [oficial]",
     "Registre la versión de resina y la versión del ajuste de impresión de cada trabajo crítico para poder repetir resultados [ACP]",
     "No mezcle resinas distintas (por ejemplo, Clear y Black): los ajustes de impresión se calculan para las propiedades, el color y el curado de cada resina [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-version-history/",
     "https://formlabs.com/global/support/What-happens-when-Formlabs-retires-a-material-formulation/",
     "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/",
     "https://formlabs.com/global/support/Choosing-the-Right-Material/"
    ],
    "fotos": [
     "HER-01"
    ]
   },
   {
    "id": "9.3",
    "t": "Alturas de capa disponibles en la Form 4",
    "p": "La Form 4 admite capas de 25 a 200 µm, pero la disponibilidad real depende de cada material. La tabla recoge los valores oficiales para Form 4/4B.",
    "items": [
     "Rango de la impresora: 25–200 µm; la disponibilidad por material se confirma en la tabla de compatibilidad de materiales [oficial]",
     "Formlabs ajusta habitualmente los perfiles a 100 µm y 50 µm porque cubren la mayoría de las necesidades; otras alturas solo existen cuando el material las incluye [oficial]",
     "Capas más gruesas reducen el tiempo de impresión; capas más finas mejoran el acabado y el detalle en Z [oficial]",
     "Crear alturas de capa nuevas con el Print Settings Editor es una tarea avanzada que exige reajustar casi todos los demás parámetros (véase el capítulo 14) [oficial]",
     "Para trabajos institucionales use solo alturas de capa con ajuste oficial «Default» salvo autorización técnica [ACP]"
    ],
    "tabla": {
     "cab": [
      "Material (versión)",
      "Alturas de capa en Form 4/4B (µm)",
      "Vida útil recomendada"
     ],
     "filas": [
      [
       "Grey Resin V5",
       "25, 50, 100",
       "24 meses"
      ],
      [
       "Black Resin V5",
       "25, 50, 100",
       "24 meses"
      ],
      [
       "Clear Resin V5",
       "25, 50, 100",
       "24 meses"
      ],
      [
       "White Resin V5",
       "50, 100",
       "24 meses"
      ],
      [
       "Fast Model Resin",
       "100, 160, 200",
       "24 meses"
      ],
      [
       "Precision Model Resin",
       "25, 50",
       "24 meses"
      ],
      [
       "Tough 1000 Resin",
       "50, 100",
       "24 meses"
      ],
      [
       "Tough 1500 Resin V2",
       "50, 100",
       "24 meses"
      ],
      [
       "Tough 2000 Resin V2",
       "50, 100",
       "24 meses"
      ],
      [
       "Durable Resin V2.1",
       "50, 100",
       "24 meses"
      ],
      [
       "Rigid 4000 Resin",
       "50, 100",
       "24 meses"
      ],
      [
       "Rigid 10K Resin V1.1",
       "50, 100",
       "24 meses"
      ],
      [
       "High Temp Resin",
       "50, 100",
       "24 meses"
      ],
      [
       "Flame Retardant Resin",
       "50, 100",
       "18 meses"
      ],
      [
       "ESD Resin",
       "50, 100",
       "24 meses"
      ],
      [
       "Flexible 80A Resin (V1.1 y V2)",
       "100",
       "24 meses"
      ],
      [
       "Flexible 50A Resin",
       "100",
       "24 meses"
      ],
      [
       "Silicone 40A Resin",
       "100",
       "24 meses"
      ],
      [
       "Castable Wax Resin",
       "25, 50",
       "24 meses"
      ],
      [
       "Clear Cast Resin",
       "50, 100",
       "no indicada [verificar]"
      ],
      [
       "True Cast Resin",
       "25, 50",
       "no indicada [verificar]"
      ],
      [
       "Alumina 4N Resin",
       "50",
       "3 meses a temperatura ambiente"
      ],
      [
       "Color Resin",
       "100",
       "24 meses"
      ]
     ],
     "nota": "Fuente: Choosing the right resin (Formlabs). Los valores pueden cambiar con nuevas versiones de PreForm: confirme en Job Setup."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Choosing-the-Right-Material/",
     "https://formlabs.com/global/support/Creating-a-new-layer-thickness-with-the-Print-Settings-Editor-SLA/"
    ],
    "fotos": [
     "S09-01"
    ]
   },
   {
    "id": "9.4",
    "t": "Atención especial: Grey Resin V5 y Flame Retardant Resin",
    "p": "Ambas resinas son de uso frecuente en ingeniería. No asuma que las formulaciones o los datos obtenidos en impresoras anteriores son válidos para la Form 4.",
    "items": [
     "Grey Resin V5 es la formulación de Grey para la generación Form 4 (FLGPGR05, abril de 2024); no debe mezclarse con Grey V4 ni con Grey V4.1, que corresponden a la Form 3 y anteriores [oficial]",
     "Los datos de la TDS de Grey Resin V5 se obtuvieron en una Form 4 con ajustes de 100 µm, lavado en Form Wash con IPA ≥99 % y poscurado en Form Cure; las condiciones exactas figuran en la TDS [TDS]",
     "Las especificaciones de diseño de la Form 4 (paredes mínimas, orificios, holguras) se desarrollaron con Grey Resin V5 a 50 µm en una Form 4 [oficial]",
     "Flame Retardant Resin (FLFRGR01, mayo de 2023) es compatible con Form 4/4B a 50 y 100 µm y tiene una vida útil de 18 meses [oficial]",
     "La clasificación UL 94 V-0 de la TDS de Flame Retardant se obtuvo con probetas impresas en Form 3/Form 3+ y la TDS la declara válida para Form 3, 3+, 3B, 3B+, 3L y 3BL; la TDS descargada no menciona la Form 4 [verificar]",
     "Las propiedades frente al fuego dependen de respetar las condiciones de impresión, lavado y poscurado documentadas en la TDS; cualquier cambio invalida la referencia [TDS]",
     "Agite el cartucho de Flame Retardant vigorosamente, girándolo, durante al menos dos minutos antes de imprimir; si han pasado más de dos semanas desde la última impresión, agítelo dos minutos y remueva la resina del tanque. Una mezcla insuficiente puede afectar a las propiedades ignífugas [oficial]",
     "No declare piezas de Flame Retardant impresas en la Form 4 como conformes con UL 94 o FAR 25.853 sin confirmación escrita de Formlabs o ensayo propio acreditado [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La certificación de resistencia al fuego indicada en la TDS de Flame Retardant Resin se obtuvo en impresoras Form 3. No la extrapole a la Form 4 sin verificación documental [verificar]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-version-history/",
     "https://formlabs.com/global/support/Using-Flame-Retardant-Resin/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Choosing-the-Right-Material/"
    ],
    "fotos": [
     "C09-03"
    ]
   },
   {
    "id": "9.5",
    "t": "Vida útil, número de lote y almacenamiento de la resina",
    "items": [
     "La vida útil (shelf life) es el periodo en que la resina del cartucho funciona según lo previsto; la mayoría de las resinas tiene 24 meses. Pasado ese plazo disminuye su fotorreactividad y pueden fallar las impresiones [oficial]",
     "Los cartuchos comprados a Formlabs se envían con al menos el 25 % de su vida útil restante (por ejemplo, una resina de 24 meses puede enviarse hasta seis meses antes de su vencimiento) [oficial]",
     "El número de lote indica la fecha de fabricación en formato AAAAMMDD; algunos cartuchos llevan una etiqueta con la fecha de vencimiento en formato AAAA-MM [oficial]",
     "Almacene la resina según la SDS, lejos de la luz solar directa, en un lugar seco, fresco y ventilado; para mejor rendimiento, entre 10 y 25 °C [oficial]",
     "Una congelación breve (por ejemplo, durante el transporte) no suele afectar a la vida útil: descongele y agite bien el cartucho antes de usarlo. Las temperaturas altas reducen la vida útil [oficial]",
     "Antes de imprimir, revise si la resina muestra signos de vencimiento, como viscosidad anormalmente alta o grumos [oficial]",
     "Para almacenamiento prolongado fuera del tanque use envases opacos de boca ancha de HDPE o polipropileno; otros materiales pueden tener fugas [oficial]",
     "Rotule cada envase con material, versión, lote y fecha, y aplique el principio «primero en vencer, primero en usar» [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Choosing-the-Right-Material/"
    ],
    "fotos": [
     "C09-04"
    ]
   },
   {
    "id": "9.6",
    "t": "Manejo seguro de la resina líquida",
    "items": [
     "La SDS es la fuente principal de información sobre seguridad y manejo de cada material [oficial]",
     "Use guantes químicamente resistentes de nitrilo o neopreno (no de látex) al manipular resina líquida, componentes de la impresora o piezas sin lavar [oficial]",
     "Para retirar resina de la piel, lave con abundante agua y jabón; no use alcohol, desinfectante de manos ni otros disolventes [oficial]",
     "La SDS de Grey Resin V5 indica usar guantes, ropa y protección ocular (gafas de seguridad) [SDS]",
     "Salvo que se indique lo contrario, las resinas Formlabs no están aprobadas para contacto con alimentos ni para uso médico en el cuerpo humano. No ingiera resina líquida ni sólida [oficial]",
     "No coma, beba ni fume en el área de impresión [oficial]",
     "En emergencias, consulte la SDS y busque atención médica; Formlabs indica el servicio ChemTel (+01-813-248-0585) para ayuda de 24 horas en la interpretación de la SDS [oficial]",
     "Para el detalle de primeros auxilios, EPP y derrames, consulte el capítulo 2 y el capítulo 30 [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La resina puede causar irritación o reacción alérgica en la piel. Nunca limpie la piel con IPA: use agua y jabón [SDS]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "S02-01"
    ]
   },
   {
    "id": "9.7",
    "t": "Contaminación cruzada y cambio de material",
    "items": [
     "Use un tanque distinto para cada tipo de resina; limpiar un tanque para cambiar de resina puede causar contaminación y fallos [oficial]",
     "Use un mezclador por tanque. Si traslada un mezclador a un tanque de otro material, lávelo antes con disolvente limpio (por ejemplo, en Form Wash) durante 5–10 minutos; pasar mezcladores entre resinas opacas y transparentes puede contaminar el color [oficial]",
     "No vierta resina del tanque en el cartucho: puede contaminar la resina del cartucho [oficial]",
     "Con materiales para aplicaciones biocompatibles se exigen accesorios dedicados (tanque, plataforma y equipo de acabado); no aplica a la Form 4, pero sí si la unidad convive con una Form 4B [oficial]",
     "Reprogramar un tanque para otra resina exige vaciarlo y limpiarlo por completo; mezclar tipos de resina en un tanque puede dañarlo o afectar a las impresiones (véase 11.9) [oficial]",
     "Identifique físicamente cada tanque, mezclador y envase con el material y la versión [ACP]"
    ],
    "guias": [
     "cambiar-resina"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Reprogramming-a-resin-tank-Form-4-generation/",
     "https://formlabs.com/global/support/Choosing-the-Right-Material/"
    ],
    "fotos": [
     "C04-03"
    ]
   },
   {
    "id": "9.8",
    "t": "Filtrado de resina",
    "p": "El filtrado retira contaminación y partículas pequeñas de resina parcialmente curada.",
    "items": [
     "Filtre la resina del tanque si una impresión falló total o parcialmente, si hay capas o trozos curados adheridos al fondo, si se ven partículas o al reemplazar el tanque [oficial]",
     "Material (de terceros): filtro de pintura o aceite de malla fina o de 190 micras, espátula de plástico con esquinas redondeadas, recipiente de plástico opaco, guantes de nitrilo y soporte de anillo [oficial]",
     "Procedimiento: suspenda el filtro sobre el recipiente en el soporte; retire el tanque con guantes, saque el mezclador y déjelo sobre una superficie protegida; sujete el tanque por el borde sin tocar la película; incline el tanque con el pico sobre el filtro y vierta [oficial]",
     "Arrastre la resina hacia el pico con suavidad; en los tanques Form 4 tenga extremo cuidado de no rayar, perforar ni deformar la película con la herramienta [oficial]",
     "Cuando toda la resina haya pasado, viértala de nuevo en el tanque; nunca en el cartucho [oficial]",
     "Deseche filtros, guantes y restos según la sección 13 de la SDS y la normativa local; la resina líquida o parcialmente curada puede considerarse residuo peligroso [SDS]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Filtration/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
    ],
    "fotos": [
     "C09-05"
    ]
   },
   {
    "id": "9.9",
    "t": "Open Material Mode (materiales de terceros)",
    "p": "Open Material Mode permite imprimir cualquier resina fotopolimérica de 405 nm. Es una licencia de pago único por impresora y su uso cambia el comportamiento de seguridad de la máquina.",
    "items": [
     "Requisitos en la Form 4: firmware 1.6.0 o posterior y PreForm 3.38.1 o posterior; código de activación incluido en el correo de compra [oficial]",
     "Activación: Settings › General › Advanced capabilities › Activate new capability; la impresora debe conectarse a internet durante la activación (no después) [oficial]",
     "Los trabajos se preparan con un ajuste personalizado del Print Settings Editor con el conmutador «Open Material» activado, y en Job Setup se elige «Open Material» [oficial]",
     "En este modo la impresora no dispensa resina del cartucho, no detecta el nivel de resina ni avisa de sobrellenado, desactiva la comprobación de coincidencia tanque/cartucho y no emite avisos de vida útil del tanque [oficial]",
     "Use un tanque dedicado y vierta la resina manualmente sin superar la línea de llenado máximo; vigile el nivel durante la impresión [oficial]",
     "Según la resina, la vida útil del tanque puede acortarse y el rendimiento degradarse hasta causar fallos del tanque y daños en la impresora; el usuario es responsable de vigilarlo [oficial]",
     "Criterios de aptitud: curado a 405 nm (lo más importante); Formlabs ha impreso resinas entre 100 y 30 000 cP; un módulo de 1500 MPa o más suele imprimirse con facilidad; partículas mayores que la altura de capa pueden dañar la película [oficial]",
     "La impresora calienta la resina; con resinas de terceros pueden evaporarse componentes volátiles: asegure ventilación y lea la SDS del fabricante [oficial]",
     "Uso en la ACP: solo con autorización escrita del responsable técnico y de seguridad, con la SDS del material archivada y la activación de red aprobada por seguridad informática [ACP]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Formlabs advierte que el uso del Print Settings Editor o de materiales de terceros conlleva riesgos, incluido el daño a la impresora [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-Open-Material-Mode/",
     "https://formlabs.com/global/support/Printing-with-Open-Material-Mode/",
     "https://formlabs.com/global/support/Determining-if-your-material-will-work-on-a-Formlabs-SLA-printer-with-Open-Material-Mode/",
     "https://formlabs.com/global/support/Using-the-Print-Settings-Editor/"
    ],
    "fotos": [
     "C09-06",
     "C09-07"
    ]
   },
   {
    "id": "9.10",
    "t": "Propiedades de referencia y fichas técnicas",
    "items": [
     "Para elegir material, combine la TDS de la resina con los artículos oficiales de propiedades mecánicas, térmicas, eléctricas, ópticas y de densidad [oficial]",
     "Densidad de Grey Resin V5: 1,11 g/cm³ en estado líquido y 1,21 g/cm³ poscurada [oficial]",
     "Dureza Shore D de Clear, Black, White y Grey V5: 80 D; ojo: estas probetas se imprimieron en una Form 3 [oficial]",
     "Los artículos de propiedades incluyen resistividad y rigidez dieléctrica (ASTM D257, D149), índice de refracción, conductividad térmica, CTE y temperatura de transición vítrea para resinas seleccionadas [oficial]",
     "Las propiedades varían según geometría, orientación, ajustes de impresión, temperatura y poscurado; los valores de TDS son de referencia, no garantías de diseño [TDS]",
     "Compruebe siempre en qué impresora se obtuvo cada dato; muchos artículos de propiedades usan muestras de Form 3 [verificar]",
     "Para piezas funcionales críticas, valide con ensayos propios en las condiciones reales de uso [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Density-of-selected-Formlabs-SLA-resins/",
     "https://formlabs.com/global/support/Mechanical-properties-of-selected-Formlabs-SLA-resins/",
     "https://formlabs.com/global/support/Thermal-properties-of-selected-Formlabs-SLA-resins/",
     "https://formlabs.com/global/support/Electrical-properties-of-selected-Formlabs-SLA-resins/",
     "https://formlabs.com/global/support/Optical-properties-of-selected-Formlabs-SLA-resins/"
    ],
    "fotos": [
     "S09-02"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "9.1",
    "m": "materiales"
   }
  ]
 },
 {
  "n": 10,
  "id": "cartuchos",
  "icon": "cartridge",
  "nivel": "Operador capacitado",
  "titulo": "Cartuchos de resina",
  "resumen": "Identificación, preparación, colocación, retiro, almacenamiento y eliminación de los cartuchos Resin Cartridge V2 de la Form 4, con la solución de los problemas de dispensado documentados por Formlabs.",
  "secciones": [
   {
    "id": "10.1",
    "t": "Descripción e identificación del cartucho",
    "items": [
     "La Form 4 usa un único cartucho del tipo Resin Cartridge V2 [oficial]",
     "Cada cartucho contiene y puede dispensar de forma fiable un litro de resina [oficial]",
     "Los cartuchos de la generación Form 4 no usan chip de identificación (ID chip): llevan una etiqueta RFID que no requiere mantenimiento y que la impresora lee para reconocer el material [oficial]",
     "Una celda de carga en el alojamiento (Resin Cartridge Load Cell) mide el nivel exacto de resina del cartucho; por eso el cartucho debe quedar suelto en su ranura [oficial]",
     "El rediseño de la válvula llena un tanque vacío en 2–8 minutos con la mayoría de las resinas (5–10 veces más rápido que en la Form 3); el cuerpo usa 63 % menos plástico y ocupa 30 % menos espacio [oficial]",
     "Partes que debe reconocer el operador: asa, tapa de ventilación (vent cap), válvula de mordida (bite valve) de goma en la parte inferior, cubierta naranja de la válvula y etiqueta con el número de lote [oficial]",
     "El número de lote (AAAAMMDD) identifica la fecha de fabricación; inclúyalo siempre al contactar con soporte por un problema con el cartucho [oficial]"
    ],
    "guias": [
     "instalar-cartucho"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C01-01",
     "C09-04"
    ]
   },
   {
    "id": "10.2",
    "t": "Compatibilidad, vencimiento y verificación previa",
    "items": [
     "La resina del cartucho debe coincidir con la del trabajo y con la del tanque, incluido el número de versión; si no coincide, la impresora muestra «Error 1.6.27: Cartridge mismatch» [oficial]",
     "Con Color Resin, si el color del cartucho no coincide con el del trabajo aparece «Error 1.22.2: Cartridge color mismatch» [oficial]",
     "Un cartucho de resina para uso biocompatible no funciona en una Form 4 («Error 1.227.1»); está destinado a la Form 4B [oficial]",
     "Antes de usar el cartucho, compruebe que la resina no haya superado su vida útil (24 meses en la mayoría de las resinas; la fecha de producción está en la etiqueta inferior) [oficial]",
     "Inspeccione el cartucho en busca de fugas, en especial alrededor de la falda y de la válvula de goma; no use un cartucho con fugas [oficial]",
     "Verifique que la válvula de mordida no esté dañada, floja ni ausente; si lo está, deje de usar el cartucho de inmediato [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No retire la válvula de goma del fondo del cartucho ni la pinche con objetos afilados. Sin ella, la resina fluye sin control y causa daños graves a la máquina no cubiertos por la garantía [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "G-instalar-cartucho-03"
    ]
   },
   {
    "id": "10.3",
    "t": "Preparación, agitado y colocación",
    "items": [
     "Agite el cartucho para mezclar bien la resina antes de insertarlo [oficial]",
     "Algunas resinas exigen más: Flame Retardant, al menos dos minutos girándolo; Precision Model contiene pigmentos que sedimentan y requiere agitado vigoroso antes de cada impresión; Color Resin debe agitarse semanalmente durante el almacenamiento; Castable Wax, Rigid 10K y ESD requieren agitar el cartucho y remover la resina del tanque [oficial]",
     "Alinee el cartucho con la abertura posterior de la impresora y bájelo hasta que su parte superior quede al nivel de la parte superior de la impresora; debe quedar suelto en la ranura para que la celda de carga mida bien [oficial]",
     "Con la impresora encendida, la pantalla muestra un mensaje y suena una notificación al detectar el cartucho [oficial]",
     "Presione la tapa de ventilación para abrirla antes de iniciar la impresión; con la tapa cerrada el tanque no se llena correctamente [oficial]",
     "La notificación «Cartridge inserted» recuerda abrir la tapa; Formlabs recomienda desactivarla solo si el operador abre la tapa sistemáticamente [oficial]"
    ],
    "guias": [
     "instalar-cartucho"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Using-Flame-Retardant-Resin/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Using-Color-Resin/",
     "https://formlabs.com/global/support/Using-Castable-Wax-Resin/",
     "https://formlabs.com/global/support/Using-Rigid-10k-Resin/",
     "https://formlabs.com/global/support/Using-ESD-Resin/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "G-instalar-impresora-07"
    ]
   },
   {
    "id": "10.4",
    "t": "Retiro, almacenamiento y cambio de material",
    "items": [
     "Retire el cartucho después de imprimir: no lo guarde dentro de la impresora, porque puede provocar fugas y derrames [oficial]",
     "Para retirarlo: cierre la tapa de ventilación presionándola y levante el cartucho por el asa [oficial]",
     "Retire el cartucho antes que el tanque, para que las gotas caigan en el pico del tanque y no en el colector de goteo ni en la impresora [oficial]",
     "Almacene los cartuchos en posición vertical, lejos de la luz solar directa, en un área ventilada y con la tapa de ventilación cerrada; considere volver a colocar la cubierta naranja de la válvula [oficial]",
     "Revise periódicamente la zona de almacenamiento en busca de fugas; limpie la resina derramada fuera de la impresora con agua y jabón [oficial]",
     "Para cambiar de material, retire el cartucho y el tanque y coloque el par cartucho/tanque del nuevo material; no limpie ni reutilice el mismo tanque para otra resina salvo reprogramación justificada [oficial]",
     "Asigne un estante rotulado por material y versión, con bandeja de contención [ACP]"
    ],
    "guias": [
     "cambiar-resina"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "HER-01"
    ]
   },
   {
    "id": "10.5",
    "t": "Válvula de mordida y resina que no fluye",
    "p": "Cuando la impresora debe dispensar, el brazo dispensador aprieta la válvula de mordida para que la resina fluya al tanque. La resina puede curarse sobre la válvula y bloquearla.",
    "items": [
     "Síntoma típico: la impresora permanece mucho tiempo en la fase «Filling» (llenado) sin dispensar resina [oficial]",
     "Compruebe primero que la tapa de ventilación esté abierta [oficial]",
     "Para abrir una válvula sellada: cierre la tapa, retire el cartucho, póngalo boca abajo y apriete la válvula varias veces contra la carcasa hasta que se abra [oficial]",
     "Si no se abre, presione con cuidado la abertura con la esquina redondeada de una espátula de plástico o un objeto similar; si sigue cerrada, contacte con soporte y envíe fotos del sello [oficial]",
     "«Error 1.9.23: Cartridge is dispensing slowly»: las resinas recientes de la familia Tough hacen que la válvula se hinche con el tiempo; imprima e instale el calce (shim) oficial, agite el cartucho y compruebe que el entorno esté entre 18 y 28 °C [oficial]",
     "«Error 1.9.7: Printing paused due to low resin»: compruebe que el cartucho no esté vacío, que la tapa esté abierta y que la válvula se abra al apretarla [oficial]",
     "La impresora puede dispensar lentamente o no dispensar sin mostrar error; aplique los mismos pasos aunque no haya mensaje [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Using-Tough-1500-Resin/"
    ],
    "fotos": [
     "C04-07",
     "C10-01"
    ]
   },
   {
    "id": "10.6",
    "t": "Cartucho vacío, no detectado, con fuga o con aviso de revisión",
    "items": [
     "Los lotes 20251022 y posteriores incluyen un cambio de hardware que impide que la válvula se desprenda; en esos cartuchos el dispensado puede ser lento, pero no hay riesgo de derrame [oficial]",
     "No instale el calce en cartuchos con lote anterior a 20251022: úselos con normalidad hasta el aviso 1.227.5 y luego siga el procedimiento oficial [oficial]",
     "Las reparaciones de la placa RFID o del suelo del cartucho (cartridge floor) siguen guías de reparación y quedan reservadas a personal autorizado [tecnico]",
     "Registre en la bitácora cada aviso de cartucho con su número de lote [ACP]"
    ],
    "tabla": {
     "cab": [
      "Mensaje o síntoma",
      "Significado",
      "Acción oficial"
     ],
     "filas": [
      [
       "Error 1.9.22: Cartridge is empty",
       "No queda resina en el cartucho",
       "Deseche el cartucho y continúe con uno nuevo; si no está vacío, pruebe otro cartucho, reinicie y actualice el firmware"
      ],
      [
       "Error 1.6.28: Cartridge has exceeded limit",
       "Ya se dispensó el litro completo",
       "Sustituya el cartucho y reinicie la impresión"
      ],
      [
       "Error 1.6.2: Cartridge is missing",
       "Se retiró el cartucho durante la impresión; puede continuar un tiempo con la resina del tanque",
       "Reinserte el cartucho; si persiste, reinicie, actualice el firmware y pruebe otro cartucho"
      ],
      [
       "Error 1.6.3: Printing paused because of missing cartridge",
       "La impresión se pausó por falta de cartucho",
       "Reinserte el cartucho para continuar"
      ],
      [
       "Error 1.227.5: Cartridge check recommended",
       "Cartucho de la familia Tough tras 50 ciclos de dispensado; la válvula puede hincharse",
       "Vierta resina del cartucho al tanque hasta la línea máxima; si el lote es anterior a 20251022, deje de usarlo y contacte con soporte"
      ],
      [
       "Fuga de resina",
       "Daño del cartucho o de la válvula",
       "No lo use; colóquelo en una bolsa de plástico y contacte con soporte o el distribuidor"
      ],
      [
       "Cartucho no detectado",
       "Problema de lectura RFID",
       "Contacte con soporte; reasentar el cable RFID o cambiar la placa RFID es una reparación [tecnico]"
      ]
     ],
     "nota": "Fuentes: Form 4 generation error messages; Schedule of maintenance (Form 4 generation); Resin cartridge maintenance and storage."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Using-Tough-1500-Resin/"
    ],
    "fotos": [
     "C10-02"
    ]
   },
   {
    "id": "10.7",
    "t": "Por qué no se rellenan los cartuchos",
    "items": [
     "La impresora estima la resina restante según lo que ha dispensado; cuando el cartucho ha dispensado un litro, lo considera vacío aunque se rellene [oficial]",
     "Si queda poca resina en un cartucho, no la vierta en otro cartucho nuevo: puede contaminarlo con partículas o trozos curados [oficial]",
     "Vierta el remanente en un tanque del mismo material; puede desenroscar la tapa de ventilación y sostener el cartucho boca abajo sobre el tanque para vaciarlo [oficial]",
     "No vierta resina del tanque de vuelta al cartucho [oficial]",
     "No rellene, modifique ni reutilice cartuchos fuera de las instrucciones oficiales [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No supere la línea de llenado máximo del tanque al verter manualmente: el sobrellenado puede provocar derrames [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Why-can-t-I-refill-a-resin-cartridge/",
     "https://formlabs.com/global/support/Reprogramming-a-resin-tank-Form-4-generation/",
     "https://formlabs.com/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/"
    ],
    "fotos": [
     "HER-01"
    ]
   },
   {
    "id": "10.8",
    "t": "Eliminación de cartuchos",
    "items": [
     "Deseche el cartucho cuando la resina haya vencido o cuando esté desgastado, dañado o inutilizable [oficial]",
     "Póngase guantes de nitrilo nuevos y retire el cartucho de la impresora [oficial]",
     "Si no está vacío, desenrosque la tapa y déjelo boca abajo escurriendo en un recipiente opaco dedicado; la resina escurrida se gestiona como residuo según la normativa (véase capítulo 30) [oficial]",
     "Fuera de Estados Unidos, Formlabs indica enjuagar el cartucho tres veces con disolvente limpio y añadir el disolvente usado al flujo de residuos químicos [oficial]",
     "No vierta resina líquida o parcialmente curada, ni disolvente con resina disuelta, por desagües ni con la basura doméstica [oficial]",
     "Las etiquetas RFID de los cartuchos Form 4 no están cubiertas por la directiva europea RAEE y no requieren separarse del cartucho [oficial]",
     "En la ACP, entregue cartuchos vacíos, enjuagues y disolvente usado según el procedimiento institucional de residuos y la normativa panameña aplicable [ACP]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "La resina líquida (pura, disuelta en disolvente o parcialmente curada) puede clasificarse como residuo peligroso. Consulte la SDS y a la autoridad local [SDS]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Disposing-of-resin-cartridges/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "HER-01"
    ]
   }
  ]
 },
 {
  "n": 11,
  "id": "tanque",
  "icon": "tank",
  "nivel": "Operador capacitado",
  "titulo": "Tanque de resina",
  "resumen": "El Form 4 Resin Tank contiene la resina y aporta la película flexible sobre la que cura cada capa. De su estado dependen la calidad y la seguridad de la impresión: aquí se explican su estructura, el primer uso, la inspección, los daños, la limpieza permitida, los criterios oficiales de sustitución, la reprogramación y la eliminación.",
  "secciones": [
   {
    "id": "11.1",
    "t": "Qué es el Form 4 Resin Tank y cómo está construido",
    "p": "El tanque es el depósito principal de la resina después de dispensarse desde el cartucho. La luz atraviesa la película del fondo y cura la resina sobre la plataforma.",
    "items": [
     "Película de doble capa (dual-layer flexible film): la capa superior es químicamente inerte y elástica; la inferior es resistente y duradera para reducir rayones y perforaciones. Este diseño reduce las fuerzas de despegue [oficial]",
     "Marco de acero estampado que mantiene la película con alta tensión [oficial]",
     "Dos bandas de desgaste (wear strips) montadas sobre la película a lo largo de los bordes: protegen la película del mezclador [oficial]",
     "Tapa integrada, diseño apilable, pestillos sencillos, pico vertedor y volumen sobredimensionado para proteger contra derrames accidentales [oficial]",
     "Etiqueta RFID que la impresora lee para conocer el identificador único del tanque y el tipo de resina [oficial]",
     "Líneas de llenado mínimo y máximo impresas en el tanque; al llenar a mano no supere la línea máxima [oficial]",
     "La capacidad volumétrica del tanque no figura en las fuentes consultadas [verificar]"
    ],
    "guias": [
     "inspeccionar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Disposing-of-resin-tanks/",
     "https://formlabs.com/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/",
     "https://formlabs.com/global/3d-printers/form-4/"
    ],
    "fotos": [
     "C04-03",
     "C04-04"
    ]
   },
   {
    "id": "11.2",
    "t": "Compatibilidad, identificación y programación automática",
    "items": [
     "Use el Form 4 Resin Tank, que la tienda lista como compatible con las resinas de la Form 4; los tanques de Form 3 y Form 4L no son intercambiables [oficial]",
     "Al insertar un tanque nuevo, la impresora lo programa automáticamente para la resina del cartucho insertado [oficial]",
     "«Error 1.6.10: Incorrect tank is inserted»: la resina del tanque no coincide con la del trabajo; sustituya el tanque por uno que coincida. Pulsar «Ignore» reprograma el tanque (véase 11.9) [oficial]",
     "«Error 1.6.33: Unrecognized tank inserted»: reinicie, actualice el firmware y pruebe otro tanque; si persiste, la revisión de la placa RFID es una reparación [tecnico]",
     "En Open Material Mode use un tanque dedicado; la impresora lo programa para materiales abiertos [oficial]",
     "Dashboard registra los tanques usados con cada impresora y permite nombrarlos individualmente [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-Open-Material-Mode/",
     "https://formlabs.com/global/support/Managing-Materials-with-Dashboard/"
    ],
    "fotos": [
     "R-apagar-01"
    ]
   },
   {
    "id": "11.3",
    "t": "Primer uso: instalación y cebado del tanque",
    "items": [
     "Abra la cubierta, retire todo el embalaje del tanque y quite la tapa del tanque [oficial]",
     "Con el pico del tanque hacia el fondo de la impresora (alejado de usted), coloque el tanque plano entre los pestillos azules [oficial]",
     "Presione los laterales del tanque con los pulgares y cierre las dos manijas de los pestillos [oficial]",
     "Inserte el mezclador y bloquéelo (capítulo 12); el tanque nuevo se programa automáticamente al material del cartucho [oficial]",
     "Cebado manual opcional: para reducir el tiempo del primer llenado, desenrosque la tapa del cartucho y vierta resina suficiente para cubrir la película, sin superar la línea máxima [oficial]",
     "Si el tanque se sobrellena aparece «Error 1.9.5: Tank is overfilled with resin»; retire pequeñas cantidades con una jeringa o vaso desechable y viértalas en otro recipiente [oficial]",
     "Escriba en la etiqueta del tanque el material, la versión y la fecha de primer uso [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Sobrellenar el tanque puede provocar derrames de resina [oficial]"
     }
    ],
    "guias": [
     "instalar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C05-06"
    ]
   },
   {
    "id": "11.4",
    "t": "Manejo, retiro y almacenamiento",
    "items": [
     "Use guantes; retire primero el cartucho (para que gotee en el pico del tanque) y después la plataforma [oficial]",
     "Sujete el tanque por las paredes laterales y deslícelo con suavidad hacia fuera de la impresora; no toque el fondo ni la película [oficial]",
     "Cubra el tanque con su tapa al retirarlo; mantenga los laterales y la parte inferior libres de resina, porque el fondo apoya sobre la LPU al volver a insertarlo [oficial]",
     "Inspeccione el tanque en busca de daños y desgaste entre impresiones y antes de guardarlo [oficial]",
     "Para almacenamiento prolongado, vierta la resina en un envase opaco aparte (HDPE o polipropileno de boca ancha) [oficial]",
     "Si la resina permanece varias semanas en el tanque, mézclela manualmente antes de imprimir (en resinas viscosas, con una espátula de esquinas redondeadas) [oficial]",
     "«Error 1.6.12: Tank is not locked»: presione los laterales y cierre ambos pestillos; si persiste, revise los pestillos por daños [oficial]",
     "Los trabajos de más de 19,0 cm de altura obligan a retirar el tanque para sacar la pieza; PreForm avisa de ello [oficial]",
     "Guarde los tanques tapados, horizontales, apilados solo como permite su diseño, lejos de la luz solar y rotulados [ACP]"
    ],
    "guias": [
     "retirar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Disposing-of-resin-tanks/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "G-instalar-impresora-08"
    ]
   },
   {
    "id": "11.5",
    "t": "Inspección antes de imprimir",
    "items": [
     "Antes de cada impresión, inspeccione el tanque en busca de resina curada u otros residuos [oficial]",
     "Use la espátula de plástico incluida para recorrer con cuidado la película y retirar residuos; si ve o nota resina curada, retírela o la siguiente impresión fallará [oficial]",
     "Revise las bandas de desgaste para comprobar que no haya residuos atrapados bajo la película [oficial]",
     "Compruebe que el labio del tanque, por donde se desliza el mezclador, esté limpio [oficial]",
     "Verifique que la parte inferior del tanque esté limpia antes de insertarlo [oficial]",
     "Tras un fallo detectado o marcado, la impresora recuerda limpiar el tanque («Clean resin tank»); con firmware reciente, también muestra el flujo de limpieza al insertar un tanque con residuos sin limpiar [oficial]",
     "Además, el mezclador comprueba la presencia de resina curada durante la preimpresión (Mixer Debris Sensing) [oficial]"
    ],
    "guias": [
     "inspeccionar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Firmware-Release-Notes/"
    ],
    "fotos": [
     "C11-01"
    ]
   },
   {
    "id": "11.6",
    "t": "Daños y desgaste: cómo reconocerlos",
    "p": "Cualquier rayón o residuo en la película produce defectos en las piezas, y la resina puede curarse dentro de los defectos grandes.",
    "items": [
     "Arrugas, cortes o desgaste de la película que afecte a la calidad también son criterios de reemplazo (véase 11.8) [oficial]",
     "Ante cualquier duda sobre un daño, contacte con Formlabs Support con fotos [oficial]",
     "Fotografíe cada daño y anótelo en la ficha del tanque [ACP]",
     "Durante el funcionamiento normal el mezclador no toca la película; las rayas solo aparecen cuando residuos dentro del tanque o entre la LPU y la película la levantan [oficial]",
     "Para prevenir la cavitación, imprima con regularidad en zonas distintas del tanque, por ejemplo con la herramienta Layout de PreForm [oficial]"
    ],
    "tabla": {
     "cab": [
      "Tipo",
      "Aspecto y causa",
      "Efecto",
      "Acción oficial"
     ],
     "filas": [
      [
       "Impresión fallida adherida",
       "Resina dura curada sobre la película",
       "Fallo de la siguiente impresión",
       "Retirar a mano con la espátula de plástico o con una lámina de limpieza"
      ],
      [
       "Abolladura (denting)",
       "La plataforma presiona piezas contra residuos previos",
       "No debería afectar a la calidad",
       "Si la afecta, imprimir en otra zona (Layout en PreForm) o reemplazar el tanque"
      ],
      [
       "Marcas del mezclador",
       "Rayas por residuos dentro del tanque o entre la LPU y la película",
       "Cosmético; no debería afectar",
       "Comprobar que las bandas de desgaste estén presentes y bien instaladas"
      ],
      [
       "Ranuras y perforaciones",
       "Herramientas afiladas, fuerza excesiva, fallos, residuos o tocar el fondo",
       "Desvían la luz y hay riesgo de fuga",
       "Eliminación y reemplazo inmediatos"
      ],
      [
       "Rayones en la película",
       "Limpieza con materiales distintos de paños sin pelusa",
       "Defectos en las piezas",
       "Limpiar solo con IPA limpio y PEC*PAD"
      ],
      [
       "Cavitación",
       "Puntos o copos de nieve de unos 1 mm por imprimir detalles pequeños en la misma zona",
       "Afecta al acabado superficial",
       "Mover las piezas a otra zona y alternar regiones"
      ],
      [
       "Resina entre las capas de la película",
       "Resina atrapada o curada entre las dos capas",
       "Tanque inutilizable",
       "Sustituir el tanque"
      ]
     ],
     "nota": "Fuente: Resin tank damage and wear (Form 4 and Form 4L generation) e Inspecting and cleaning resin tanks."
    },
    "guias": [
     "identificar-tanque-danado"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C11-02",
     "C11-03",
     "C11-04"
    ]
   },
   {
    "id": "11.7",
    "t": "Herramientas y limpieza permitidas",
    "items": [
     "Permitido: espátula de plástico del tanque (incluida con la impresora y en el Finish Kit), usada con su borde plano, en movimiento lateral y con fuerza mínima; no excave con las esquinas [oficial]",
     "Prohibido: herramientas metálicas para inspeccionar el tanque o retirar resina; la espátula metálica del Finish Kit es solo para la plataforma [oficial]",
     "Prohibido: toallas de papel u otros limpiadores abrasivos sobre la película [oficial]",
     "Película (cara superior o inferior): vacíe la resina en un recipiente opaco, coloque el tanque sobre una superficie limpia y plana (boca abajo para la cara inferior) y limpie con un paño sin pelusa con un poco de IPA limpio hasta que no queden vetas [oficial]",
     "Bandas de desgaste: retírelas con cuidado, límpielas con un paño no abrasivo sin pelusa con IPA, déjelas secar al aire y reinstálelas alineando los puntos centrales y encajando los extremos; el mezclador debe deslizarse libremente [oficial]",
     "Exterior: paño sin pelusa con IPA limpio; mantenga los laterales y el fondo sin resina [oficial]",
     "Espátula de plástico: límpiela tras cada uso con IPA y déjela secar, o lávela 5 minutos en Form Wash (más tiempo si el disolvente está muy usado) [oficial]",
     "No permita que entre ni cure resina entre las dos capas de la película [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No use herramientas metálicas en el tanque de la Form 4: pueden dañar la película y provocar fallos o derrames de resina [oficial]"
     }
    ],
    "guias": [
     "limpiar-tanque",
     "retirar-impresion-fallida"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "11.8",
    "t": "Vida útil, seguimiento del uso y criterios de sustitución",
    "p": "No existe una vida útil universal del tanque. Formlabs da una estimación y unos criterios de estado físico.",
    "items": [
     "Estimación oficial: más de 75 000 capas con cualquier material Formlabs (por ejemplo, unas 190 impresiones de un modelo de 39 mm a 100 µm). Formlabs aclara que la vida exacta de cada tanque depende de las capas impresas, el desgaste físico y los daños accidentales [oficial]",
     "Reemplace el tanque si observa perforaciones, cortes, arrugas o ranuras en la película [oficial]",
     "Reemplace el tanque si el desgaste de la película empieza a afectar a la calidad de impresión [oficial]",
     "Reemplace el tanque si se producen fallos inesperados solo con ese tanque [oficial]",
     "«Error 1.6.11: Tank has exceeded lifetime» indica que el tanque superó su vida recomendada; considere reemplazarlo [oficial]",
     "Formlabs recomienda reemplazar el mezclador de la Form 4 cada vez que se reemplaza el tanque [oficial]",
     "Con resinas de terceros (Open Material Mode) no hay avisos automáticos de vida útil y la vida del tanque puede acortarse [oficial]",
     "Lleve una ficha por tanque con material, fecha de primer uso, impresiones, incidentes y fotos, y revísela junto con los datos de Dashboard [ACP]"
    ],
    "guias": [
     "sustituir-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-Open-Material-Mode/"
    ],
    "fotos": [
     "G-instalar-tanque-07"
    ]
   },
   {
    "id": "11.9",
    "t": "Cambio de material y reprogramación del tanque",
    "items": [
     "Caso típico: se inició una impresión con un tanque nuevo pero con el cartucho equivocado [oficial]",
     "Antes de reprogramar, vacíe y limpie el tanque: inspecciónelo, vierta la resina en un envase opaco apto, retire el resto con una herramienta de lados blandos y limpie bandas, película y marco [oficial]",
     "Inserte el tanque limpio, envíe un trabajo con la resina deseada e inserte el cartucho correspondiente [oficial]",
     "Al iniciar, la impresora muestra «Error 1.6.10: Incorrect tank inserted»; pulse «Ignore» y confirme la reprogramación [oficial]",
     "Mezclar tipos de resina en un tanque puede dañarlo o afectar negativamente a las impresiones [oficial]",
     "Formlabs advierte que reprogramar un tanque para resinas biocompatibles corre por cuenta y riesgo del usuario [oficial]",
     "Reprograme solo con autorización del responsable del equipo y registre el cambio en la ficha del tanque [ACP]"
    ],
    "guias": [
     "cambiar-resina"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Reprogramming-a-resin-tank-Form-4-generation/"
    ],
    "fotos": [
     "C04-03"
    ]
   },
   {
    "id": "11.10",
    "t": "Eliminación del tanque",
    "items": [
     "Deseche el tanque cuando esté dañado, haya llegado al final de su vida o no sea apto para el uso [oficial]",
     "Con guantes nuevos de nitrilo, retire la plataforma, sujete el tanque por las paredes y deslícelo fuera [oficial]",
     "Transfiera la resina a un tanque nuevo u otro envase; si hay residuos, fíltrela antes. No la devuelva al cartucho original [oficial]",
     "Retire el resto de resina del tanque viejo y expóngalo al sol o a luz UV para curar el excedente [oficial]",
     "La etiqueta RFID del tanque no requiere eliminación separada según la directiva RAEE de la UE [oficial]",
     "Deseche el tanque según la normativa local; en la ACP, siga el procedimiento institucional de residuos peligrosos [ACP]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "La resina líquida o parcialmente curada puede considerarse residuo peligroso. Consulte la SDS y a las autoridades locales [SDS]"
     }
    ],
    "guias": [
     "sustituir-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Disposing-of-resin-tanks/"
    ],
    "fotos": [
     "C04-03"
    ]
   }
  ]
 },
 {
  "n": 12,
  "id": "mezclador",
  "icon": "mixer",
  "nivel": "Operador capacitado",
  "titulo": "Mezclador de resina",
  "resumen": "El mezclador (resin mixer) homogeneiza la resina del tanque y detecta residuos curados. Este capítulo cubre su función, componentes, instalación, limpieza entre materiales, inspección, errores asociados y la recomendación oficial de sustituirlo junto con el tanque.",
  "secciones": [
   {
    "id": "12.1",
    "t": "Función y ubicación",
    "items": [
     "El mezclador mejora la consistencia de impresión al mezclar uniformemente la resina y comprobar si hay residuos [oficial]",
     "Forma parte de los sistemas de control de la Form 4 como «Mixer Debris Sensing»: detecta resina curada en el tanque para identificar rápidamente fallos de impresión [oficial]",
     "Se monta en el soporte del mezclador (mixer mount) de la impresora, con el cuerpo plano dentro del tanque [oficial]",
     "Se desplaza apoyado en el labio del tanque y sobre las bandas de desgaste; en funcionamiento normal no toca la película [oficial]",
     "Es uno de los cuatro consumibles necesarios para imprimir, junto con el cartucho, el tanque y la plataforma [oficial]",
     "Durante la preimpresión el mezclador realiza un barrido de la plataforma para detectar residuos (Error 1.7.2 si los encuentra) [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/3d-printers/form-4/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-03"
    ]
   },
   {
    "id": "12.2",
    "t": "Componentes y reensamblaje",
    "items": [
     "El mezclador tiene dos piezas: el cuerpo (1), que va dentro del tanque, y el brazo (2), que lo une a la impresora [oficial]",
     "Si se separan: coloque el cuerpo sobre una superficie plana con las dos muescas redondas hacia arriba [oficial]",
     "Inserte los pernos del extremo del brazo en las muescas superiores del cuerpo; solo encajan en la orientación correcta [oficial]",
     "Gire el brazo hasta la posición vertical para fijarlo [oficial]",
     "Antes de insertarlo, confirme que el brazo está completamente asentado en el cuerpo: un brazo mal asentado es una de las causas de «Error 1.1.6» [oficial]"
    ],
    "guias": [
     "instalar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-05",
     "C12-01"
    ]
   },
   {
    "id": "12.3",
    "t": "Instalación y retiro",
    "items": [
     "Retire todo el embalaje del mezclador antes de insertarlo [oficial]",
     "Abra el pestillo del mezclador antes de insertarlo en la impresora [oficial]",
     "Inserte el mezclador en su soporte con el cuerpo plano dentro del tanque; si las piezas se separaron, reensámblelas primero [oficial]",
     "Bloquee el mezclador cerrando el pestillo [oficial]",
     "Al insertar el tanque, la impresora pregunta si el mezclador está insertado y bloqueado («Lock mixer»); confirme con «Yes» solo si lo está [oficial]",
     "Para retirarlo: con guantes, abra el pestillo, saque el mezclador y déjelo sobre una superficie protegida, con cuidado de no derramar resina [oficial]",
     "No desactive la notificación «Lock mixer» salvo que el operador bloquee siempre el mezclador; aun desactivada, debe confirmarse en la pantalla de estado [oficial]"
    ],
    "guias": [
     "instalar-mezclador",
     "retirar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "G-instalar-impresora-09"
    ]
   },
   {
    "id": "12.4",
    "t": "Un mezclador por tanque y limpieza entre materiales",
    "items": [
     "Use un mezclador por tanque [oficial]",
     "Si traslada un mezclador a un tanque con otro material, lávelo siempre antes con disolvente limpio (por ejemplo, en Form Wash) durante 5–10 minutos [oficial]",
     "Pasar mezcladores entre resinas opacas y transparentes puede contaminar el color [oficial]",
     "Limpieza completa al cambiar de resina: desbloquee y retire el mezclador, límpielo con un disolvente como IPA o TPM y déjelo secar por completo antes de reinsertarlo [oficial]",
     "Si usó un disolvente que no se evapora con facilidad, como TPM, puede ser necesario secarlo manualmente [oficial]",
     "Tiempo estimado de la tarea según el programa oficial: 0,2 horas [oficial]",
     "Guarde cada mezclador con su tanque y rotúlelo con el mismo material [ACP]"
    ],
    "guias": [
     "limpiar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "G-retirar-mezclador-05"
    ]
   },
   {
    "id": "12.5",
    "t": "Inspección, desgaste y residuos adheridos",
    "items": [
     "Revise el mezclador en busca de daños o residuos; límpielo o reemplácelo si es necesario [oficial]",
     "Compruebe que el labio del tanque esté limpio y sin residuos, porque el mezclador se desliza sobre él [oficial]",
     "Verifique que las bandas de desgaste estén presentes y bien instaladas: protegen la película del mezclador [oficial]",
     "Si el mezclador toca la zona elevada de la película por residuos bajo el tanque, deja rayas en la película; es un daño cosmético que no debería afectar a la impresión, pero indica que hay residuos que retirar [oficial]",
     "Tras insertar el mezclador, compruebe que se mueve libremente a lo largo de las bandas de desgaste [oficial]",
     "Registre visualmente el estado del cuerpo del mezclador (fisuras, deformaciones, resina curada) en cada cambio de tanque [ACP]"
    ],
    "guias": [
     "diagnosticar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
    ],
    "fotos": [
     "C12-02"
    ]
   },
   {
    "id": "12.6",
    "t": "Errores relacionados con el mezclador",
    "items": [
     "Reasentar la placa o el cable del codificador del mezclador y sustituir el conjunto motriz (mixer drive assembly) siguen guías de reparación oficiales [tecnico]",
     "No se encontró en las fuentes un error llamado «Mixer Check Failure» para la Form 4; los errores del mezclador documentados son los de la tabla [verificar]",
     "Si el error persiste con tanque y plataforma limpios, apague la impresora y mueva el mezclador a mano, despacio, para notar cambios de resistencia; si persisten también sin tanque, debe sustituirse el conjunto motriz del mezclador [oficial]",
     "Si el movimiento es suave, la causa eran residuos, daños en el mezclador o un brazo mal asentado: repita la limpieza, alinee la plataforma, pruebe con otro tanque si dispone de uno y, si el error se repite, contacte con Formlabs Support o con el distribuidor autorizado [oficial]"
    ],
    "tabla": {
     "cab": [
      "Código",
      "Significado",
      "Acciones del operador"
     ],
     "filas": [
      [
       "Error 1.1.6: Mixer detected debris",
       "El mezclador chocó con residuos al recorrer el tanque",
       "Actualizar firmware; limpiar el tanque (lámina de limpieza), revisar bajo las bandas de desgaste y filtrar; revisar plataforma (rayones profundos o rebabas) y mezclador; limpiar el labio del tanque; asentar el brazo"
      ],
      [
       "Error 1.7.2: Mixer detected debris",
       "Residuos detectados durante el barrido de la plataforma en la preimpresión",
       "Retirar resina curada de la plataforma con una espátula y reintentar; si persiste, seguir los pasos de 1.1.6"
      ],
      [
       "Error 1.1.48: Could not home mixer",
       "El mezclador no volvió a su posición de referencia",
       "Buscar obstrucciones que impidan llegar a los lados del tanque; si persiste, la revisión del cable o del conjunto motriz es técnica"
      ],
      [
       "Error 1.8.1: Mixer not detected",
       "La impresora no detecta el mezclador",
       "Comprobar que está insertado y con el pestillo cerrado; si persiste, revisión técnica de la placa del codificador"
      ]
     ],
     "nota": "Todos los subcódigos del grupo de error 8 se refieren al mezclador. Fuente: Form 4 generation error messages."
    },
    "guias": [
     "diagnosticar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "G-diagnosticar-mezclador-10"
    ]
   },
   {
    "id": "12.7",
    "t": "Problemas de movimiento y resinas viscosas",
    "items": [
     "Con resinas viscosas como Rigid 4000 o Rigid 10K, mezcle manualmente la resina del tanque con una espátula de esquinas redondeadas; es buena práctica hacerlo con cualquier resina almacenada en el tanque varias semanas [oficial]",
     "Active el precalentamiento de resina (Resin preheating) para reducir la viscosidad al inicio de la impresión; la ruta aparece como Settings › Configuration en el artículo de errores y como Settings › General en el de tiempos de impresión [verificar]",
     "Opción avanzada: en el Print Settings Editor, igualar la temperatura de inicio (Start Temperature) a la de funcionamiento reduce las falsas detecciones de residuos [oficial]",
     "Si el error persiste con tanque y plataforma limpios: apague la impresora, sujete el mezclador y muévalo despacio a mano notando cambios de resistencia; repita sin tanque [oficial]",
     "Si el movimiento es suave sin tanque, la causa estaba en el tanque, el mezclador o su asentamiento; si persiste la resistencia, se debe sustituir el conjunto motriz del mezclador [tecnico]",
     "Si el mezclador se mueve de forma inesperada al encender o con la herramienta «Move motors» sin tanque ni mezclador, Formlabs indica sustituir el conjunto motriz [tecnico]"
    ],
    "guias": [
     "diagnosticar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Using-the-Print-Settings-Editor/"
    ],
    "fotos": [
     "C04-05"
    ]
   },
   {
    "id": "12.8",
    "t": "Sustitución del mezclador y procedimientos no documentados",
    "items": [
     "Formlabs recomienda reemplazar el mezclador de la Form 4 cada vez que se reemplaza el tanque [oficial]",
     "Sustituya también el mezclador si está dañado o si no se puede limpiar [oficial]",
     "No se encontró en las fuentes un procedimiento oficial de ajuste de la base del mezclador para la Form 4; no intente ajustes no documentados [verificar]",
     "El conjunto motriz del mezclador es un repuesto de la tienda oficial y su cambio sigue la guía de reparación correspondiente [tecnico]",
     "Mantenga en existencia un mezclador de repuesto por cada tanque de repuesto [ACP]"
    ],
    "guias": [
     "sustituir-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "G-instalar-mezclador-02"
    ]
   }
  ]
 },
 {
  "n": 13,
  "id": "plataforma",
  "icon": "platform",
  "nivel": "Operador capacitado",
  "titulo": "Plataforma de impresión",
  "resumen": "Plataforma estándar y Form 4 Flex Build Platform: instalación, detección, retiro de piezas, limpieza y el procedimiento oficial de paralelismo «Align build platform». En la Form 4 la plataforma no se «nivela»: se ajusta su paralelismo con la LPU.",
  "secciones": [
   {
    "id": "13.1",
    "t": "Tipos de plataforma: estándar y Flex",
    "items": [
     "La plataforma (build platform) es la superficie sobre la que se imprime cada pieza [oficial]",
     "La tienda lista dos plataformas compatibles con las resinas de la Form 4: Form 4 Build Platform (estándar) y Form 4 Flex Build Platform [oficial]",
     "La Flex tiene dos piezas: el cuerpo y la superficie de impresión, unida mediante imanes en los canales de alineación y en la cara superior; al empujar las pestañas de liberación hacia dentro, la superficie se curva y libera las piezas [oficial]",
     "La Flex no es compatible con Durable Resin, Flexible 80A Resin ni Elastic 50A Resin: use la plataforma estándar con esas resinas [oficial]",
     "La Flex está aprobada para resinas de uso biocompatible; para cumplimiento total, no debe usarse con otras resinas (aplica a la Form 4B) [oficial]",
     "Elija la Flex para lotes de piezas pequeñas o medianas que requieran retiro rápido; la estándar para resinas incompatibles con la Flex o piezas que necesiten la espátula [ACP]"
    ],
    "tabla": {
     "cab": [
      "Aspecto",
      "Form 4 Build Platform",
      "Form 4 Flex Build Platform"
     ],
     "filas": [
      [
       "Construcción",
       "Una pieza",
       "Cuerpo y superficie flexible imantada"
      ],
      [
       "Retiro de piezas",
       "Espátula metálica o herramienta de retiro en el soporte (jig)",
       "Flexión de la superficie mediante las pestañas"
      ],
      [
       "Resinas excluidas",
       "Ninguna indicada",
       "Durable, Flexible 80A, Elastic 50A"
      ],
      [
       "Riesgo específico",
       "Herramientas afiladas sobre superficie resbaladiza",
       "Montaje incorrecto puede dañar plataforma, tanque o impresora; piezas proyectadas al flexionar"
      ]
     ],
     "nota": "Fuentes: Printing with the Form 4 Flex Build Platform; Setting up and using the Finish Kit; materials_form4.json."
    },
    "guias": [
     "instalar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/"
    ],
    "fotos": [
     "C13-01"
    ]
   },
   {
    "id": "13.2",
    "t": "Instalación, sujeción y detección",
    "items": [
     "Levante el pestillo de la plataforma, alinee la plataforma con su soporte, empújela hasta su sitio y baje el pestillo para fijarla [oficial]",
     "Al insertarla, la impresora pregunta si la plataforma está bloqueada y libre de impresiones previas o resina curada; confirme con «Yes» solo si es así [oficial]",
     "«Error 1.6.14: Could not detect build platform»: inserte y fije una plataforma; si está seguro de que hay una plataforma limpia, puede pulsar «Ignore» [oficial]",
     "Si el error persiste, abra la cubierta, retire la plataforma e inspeccione el perno pulsador (plunger pin) de la esquina superior derecha del soporte; compárelo con la foto de un perno normal y uno atascado [oficial]",
     "Con la Flex, asegúrese de que la superficie esté bien montada antes de insertarla [oficial]"
    ],
    "guias": [
     "instalar-plataforma",
     "retirar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C05-07",
     "C04-08",
     "C13-02"
    ]
   },
   {
    "id": "13.3",
    "t": "Retiro de piezas de la plataforma estándar",
    "items": [
     "Use guantes al manipular piezas y superficies con resina o disolvente [oficial]",
     "Fije el soporte (jig) del Finish Kit al borde de la mesa apretando las abrazaderas por debajo y deje espacio de trabajo alrededor [oficial]",
     "Deslice el asa de la plataforma en el soporte con la impresión hacia arriba [oficial]",
     "Retire las piezas con la herramienta de retiro o la espátula metálica; la espátula metálica nunca debe usarse en el tanque [oficial]",
     "Las piezas impresas directamente sobre la plataforma requieren especial cuidado; sepárelas por la cara menos crítica, porque las tenazas pueden astillarlas [oficial]",
     "Tras una impresión, el estado de la plataforma en pantalla cambia a «Remove parts» [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Usar herramientas afiladas sobre superficies resbaladizas, como una plataforma con resina, puede provocar movimientos bruscos. Oriente siempre la herramienta lejos del cuerpo [oficial]"
     }
    ],
    "guias": [
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-directly-on-the-build-platform-in-PreForm/",
     "https://formlabs.com/global/support/Starting-a-remote-print/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "13.4",
    "t": "Uso de la Form 4 Flex Build Platform",
    "items": [
     "Antes de imprimir: plataforma limpia y seca, superficie plana y alineada con el cuerpo; accione las pestañas más cercanas y compruebe que las dos varillas de alineación asientan en sus canales [oficial]",
     "En PreForm, oriente el lado largo de las piezas perpendicular al eje de flexión (perpendicular al frente de la plataforma) [oficial]",
     "Las piezas de 3 cm o menos pueden no liberarse: júntelas para que sus balsas se solapen o active «Overlap Rafts» en Layout [oficial]",
     "Evite las mini-balsas (mini-rafts) con la Flex: su superficie es demasiado pequeña para liberarse [oficial]",
     "Imprima directamente sobre la plataforma las piezas con caras grandes y planas para ahorrar tiempo y resina [oficial]",
     "Retiro: retire la plataforma y lave las piezas adheridas; piezas grandes, plataforma en el soporte con piezas hacia arriba empujando gradualmente las pestañas; piezas pequeñas, plataforma de lado y cubierta con toalla de papel, presionando las dos pestañas superiores; piezas grandes o frágiles, plataforma plana, sujetando la pieza y empujando una pestaña cada vez [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "No apunte la superficie de la Flex hacia la cara: las piezas o residuos proyectados pueden causar lesiones [oficial]"
     },
     {
      "nivel": "AVISO",
      "txt": "Imprimir con una Flex mal montada puede dañar la plataforma, el tanque o la impresora [oficial]"
     }
    ],
    "guias": [
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C13-03",
     "C13-04",
     "C13-05"
    ]
   },
   {
    "id": "13.5",
    "t": "Limpieza, inspección y almacenamiento",
    "items": [
     "Inspeccione la plataforma en busca de resina líquida, pegajosidad o resina curada en la superficie de impresión [oficial]",
     "Retire la resina líquida o la pegajosidad con alcohol isopropílico y toallas de papel; use una espátula para la resina curada (tiempo estimado: 0,1 h) [oficial]",
     "Revise si hay rayones profundos o rebabas: pueden provocar detecciones de residuos («Error 1.1.6»); limpie o reemplace la plataforma si es necesario [oficial]",
     "Flex: la resina bajo la superficie impide que asiente plana y puede provocar falsas detecciones de residuos («Error 1.7.2»); revise y limpie ambas caras [oficial]",
     "La plataforma entra en contacto con la LPU durante la alineación: debe estar completamente libre de resina antes de ese procedimiento [oficial]",
     "Guarde la plataforma limpia y seca, protegida del polvo y de golpes en el borde de impresión [ACP]"
    ],
    "guias": [
     "limpiar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "C13-06"
    ]
   },
   {
    "id": "13.6",
    "t": "Paralelismo: qué es y cuándo ajustarlo",
    "p": "La Form 4 exige que la plataforma y la superficie de la LPU estén paralelas. No se ajustan tornillos por esquinas ni se usa papel: la impresora baja la plataforma sobre unas galgas colocadas en la LPU.",
    "items": [
     "Las desviaciones de paralelismo pueden causar problemas de adherencia y fallos de impresión [oficial]",
     "La impresora viene precalibrada; el usuario puede calibrar cada plataforma para mejorar la precisión y el éxito de impresión [oficial]",
     "Use «Align build platform» ante sobrecompresión (capas iniciales muy finas y piezas difíciles de retirar), falta de adherencia, o tras reemplazar la LPU [oficial]",
     "Pequeñas diferencias entre plataformas pueden requerir calibraciones individuales; repita el ajuste al cambiar de plataforma si está resolviendo uno de esos problemas [oficial]",
     "Ejecutar «Align build platform» restablece el valor de compensación Z previamente fijado en Z-Axis Fine Tuning [oficial]",
     "Es una función avanzada de diagnóstico: no la aplique de forma rutinaria sin síntomas [ACP]"
    ],
    "guias": [
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "S13-01"
    ]
   },
   {
    "id": "13.7",
    "t": "Procedimiento oficial «Align build platform»",
    "items": [
     "Herramientas: cuatro galgas de alineación (alignment shims) y llave hexagonal de 4 mm, ambas en el portaherramientas (tool caddy) [oficial]",
     "Preparación: actualice el firmware; impresora en «Idle»; guantes de nitrilo; retire y limpie la plataforma por completo; tape el tanque y retírelo junto con el mezclador; retire el cartucho; cierre la cubierta [oficial]",
     "En la pantalla: Settings › Tools › Align build platform; cuando se indique, coloque las cuatro galgas en las esquinas de la LPU y pulse «Next» [oficial]",
     "Inserte una plataforma limpia; con la Flex, compruebe que la superficie esté bien montada [oficial]",
     "Afloje 1–2 vueltas los dos tornillos de alineación del lado derecho de la plataforma, hasta poder moverla a mano; no los retire [oficial]",
     "Cierre la cubierta: la impresora baja la plataforma hasta apoyarla sobre la textura de la LPU. Abra la cubierta y, presionando la plataforma para que quede plana, apriete los tornillos en dos pasadas [oficial]",
     "Cierre la cubierta: la impresora calibra el límite del eje Z. Devuelva las galgas al portaherramientas, reinserte tanque, mezclador y cartucho, e imprima modelos pequeños de prueba [oficial]",
     "Si los fallos continúan, contacte con Formlabs Support o con el distribuidor autorizado [oficial]"
    ],
    "guias": [
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "C13-07",
     "C13-08",
     "C13-09"
    ]
   },
   {
    "id": "13.8",
    "t": "Diferenciar paralelismo, adherencia, ajustes dimensionales y calibraciones",
    "items": [
     "Las piezas impresas directamente sobre la plataforma salen algo más cortas por la compresión de las primeras capas; eso no es un problema de paralelismo [oficial]",
     "Ajustar «Z-Compression Correction» en PreForm corrige la imprecisión en Z de un solo modelo, sin cambiar la impresora [oficial]",
     "Los valores de Fit Tuning de una impresora no sirven para otra: cada equipo requiere su propia prueba [oficial]",
     "Antes de alinear la plataforma por mala adherencia, descarte causas más simples: plataforma sucia, residuos en el tanque, orientación y soportes [ACP]"
    ],
    "tabla": {
     "cab": [
      "Herramienta o situación",
      "Para qué sirve",
      "Dónde se hace",
      "Quién"
     ],
     "filas": [
      [
       "Align build platform",
       "Paralelismo plataforma–LPU ante sobrecompresión, falta de adherencia o tras cambiar la LPU",
       "Settings › Tools › Align build platform",
       "Operador capacitado"
      ],
      [
       "Problemas de adherencia",
       "Primero revise limpieza de plataforma, residuos en tanque, orientación, soportes y estado de la Flex",
       "Inspección y PreForm",
       "Operador"
      ],
      [
       "Z-Axis Fine Tune",
       "Corregir errores dimensionales pequeños y constantes en Z o mitigar adherencia",
       "Settings › Tools › Calibration › Z-Axis Fine Tune",
       "Operador capacitado"
      ],
      [
       "Fit Tuning",
       "Ajustar el ajuste dimensional (expansión horizontal) por impresora y material; requiere firmware 1.10.0 o posterior",
       "Settings › Tools › Calibration › Fit Tuning",
       "Operador capacitado"
      ],
      [
       "Factores de corrección X/Y/Z y Outer Boundary Offset",
       "Escalado dimensional de un ajuste personalizado",
       "Print Settings Editor (PreForm)",
       "Usuario avanzado"
      ],
      [
       "Calibración del acelerómetro / Level printer",
       "Nivelación de la impresora (no de la plataforma)",
       "Settings › Tools › Calibration › Accelerometer; Settings › Tools › Level printer",
       "Operador capacitado"
      ],
      [
       "Sustitución de LPU, placas o motores",
       "Reparaciones con guía oficial",
       "Guías de reparación",
       "Técnico autorizado [tecnico]"
      ]
     ],
     "nota": "Fuentes: Aligning the build platform; Fine-tuning (Form 4 generation); Fit Tuning; Improving dimensional accuracy with the Print Settings Editor; Calibrating the printer accelerometer."
    },
    "guias": [
     "ajustar-paralelismo",
     "fit-tuning",
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-directly-on-the-build-platform-in-PreForm/"
    ],
    "fotos": [
     "C13-07"
    ]
   },
   {
    "id": "13.9",
    "t": "Problemas específicos de la Flex",
    "items": [
     "Falta de adherencia: con piezas rectangulares macizas, la superficie puede flexionarse o desacoplarse por tensiones internas; no imprima esas piezas directamente sobre la plataforma: añada balsas de soporte [oficial]",
     "Piezas deformadas: imprimir piezas grandes directamente cerca de los bordes cortos puede deformarlas; añada balsas y reoriente la pieza [oficial]",
     "Falsas detecciones de residuos (grupo de error 7, por ejemplo «Error 1.7.2»): revise ambas caras de la superficie y compruebe que quede plana antes de imprimir [oficial]",
     "Si hay problemas de fiabilidad con la Flex, Formlabs remite al ajuste fino del eje Z [oficial]",
     "Si la superficie flexible se deforma de forma permanente, deje de usarla y consulte con soporte la sustitución [ACP]"
    ],
    "guias": [
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C13-10"
    ]
   }
  ]
 },
 {
  "n": 14,
  "id": "preform",
  "icon": "layers",
  "nivel": "Operador capacitado",
  "titulo": "Software PreForm",
  "resumen": "Manual de PreForm para la Form 4: instalación y actualización, configuración del trabajo, apertura de modelos, orientación, soportes, vaciado y orificios, prevención de ventosas, disposición automática, revisión con Slicer y Summary, Print Settings Editor y envío del trabajo.",
  "secciones": [
   {
    "id": "14.1",
    "t": "Instalación, requisitos y actualización",
    "items": [
     "Descargue PreForm solo desde la página oficial formlabs.com/software y ejecute el instalador (Preform_setup en Windows; DMG en macOS) [oficial]",
     "Requisitos según la ficha de la Form 4: Windows 10 de 64 bits o superior (ARM no admitido), macOS 13 o posterior, OpenGL 2.1, biblioteca de tiempo de ejecución C++ de Microsoft (Windows) y 4 GB de RAM (8 GB recomendados) [oficial]",
     "PreForm comprueba actualizaciones a diario al iniciarse si hay internet; manualmente: Help › Check For Updates…; versión instalada: Help › About PreForm (Windows) o PreForm › About PreForm (Mac) [oficial]",
     "En Windows, el actualizador automático se activa o desactiva en File › Settings › Updater [oficial]",
     "Mantenga PreForm y el firmware al día y compatibles: si actualiza el firmware con trabajos en cola, puede que deba actualizar PreForm y volver a subir el trabajo [oficial]",
     "Formlabs no admite PreForm en máquinas virtuales; si se intenta, debe activarse la aceleración 3D [oficial]",
     "Al primer inicio, el sistema operativo pide permiso de acceso a la red local; sin él, PreForm no detecta impresoras en red [oficial]",
     "En los equipos de la ACP, la instalación, las actualizaciones y los permisos de red deben gestionarse con Tecnología de la Información [ACP]"
    ],
    "guias": [
     "conectar-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Install-PreForm-Software/",
     "https://formlabs.com/global/support/How-do-I-update-PreForm/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/PreForm-Software-Issues/"
    ],
    "fotos": [
     "C14-01"
    ]
   },
   {
    "id": "14.2",
    "t": "Interfaz y configuración del trabajo (Job Setup)",
    "items": [
     "Al iniciar PreForm se abre la ventana «Job Setup» (y «What's New» tras una actualización); para volver a ella, pulse «<» y luego el nombre de la impresora, o «Edit Job Setup» [oficial]",
     "En Job Setup seleccione, en orden: tipo de impresora (Form 4), material, versión del material, altura de capa (Choose Layer Thickness) y ajuste de impresión (Choose Print Setting: Default, Beta o Legacy); pulse «Apply» [oficial]",
     "Elementos de la ventana principal: barra de herramientas a la izquierda de la escena 3D (Orientation, Supports, Layout, Hollow, Hole…), volumen de impresión con la plataforma virtual, cubo de vista arriba a la derecha y panel Summary [oficial]",
     "Navegación: clic en una cara del cubo para cambiar la vista; icono Home para la vista por defecto; arrastrar con clic derecho para girar; rueda para zoom; Mayús + clic derecho para desplazar [oficial]",
     "Los manipuladores de escala, orientación y traslación se muestran u ocultan en View › Show Manipulators [oficial]",
     "Si la impresora no aparece, puede añadirse manualmente en Job Setup › «+ Add Printer» con la dirección que muestra la pantalla de la impresora (Settings › Connectivity) [oficial]",
     "El tutorial inicial puede repetirse en Help › Show Onboarding Tutorial [oficial]",
     "No registre direcciones de red en este manual; consulte la configuración de red autorizada con Tecnología de la Información [ACP]"
    ],
    "guias": [
     "preparar-modelo-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Opening-PreForm/",
     "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/",
     "https://formlabs.com/global/support/Changing-the-model-view-in-PreForm/",
     "https://formlabs.com/global/support/Moving-and-rotating-a-model-in-PreForm/",
     "https://formlabs.com/global/support/Manually-adding-a-printer-to-PreForm/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C14-02"
    ]
   },
   {
    "id": "14.3",
    "t": "Abrir modelos, proyectos y archivos FORM",
    "items": [
     "File › Open abre uno o varios modelos (Ctrl en Windows o Cmd en macOS para seleccionar varios) [oficial]",
     "Formatos admitidos: FORM (trabajos de PreForm), FPS (ajustes de impresión), STL, OBJ, 3MF, STEP/STP/STPZ, SolidWorks (SLDPRT/SLDASM), PTC Creo (PRT/ASM), JT, CATIA V5 (CATPart/CATProduct), Inventor (IPT/IAM) y Rhino (3DM) [oficial]",
     "File › Import Folder (desde 3.43) importa todos los modelos compatibles de una carpeta y los agrupa; no admite archivos FORM [oficial]",
     "Ensamblajes (desde 3.52, formatos como STEP, SLDASM, ASM o IAM): marque «Separate models» para separarlos en sus componentes [oficial]",
     "Proyectos (desde 3.62): al abrir un FORM puede abrirlo como proyecto nuevo o añadir sus builds al proyecto actual; solo se importa un FORM a la vez [oficial]",
     "Calidad de importación CAD: Preferences › Import Model Quality Settings (Chordal Tolerance 1–100 µm; Angle Tolerance 5–40°) [oficial]",
     "Si el modelo aparece demasiado pequeño o grande, cambie las unidades en Edit › Model Units (mm o in) [oficial]",
     "Si un STL/OBJ/3MF tiene caras invertidas u otras irregularidades, PreForm ofrece una reparación automática; tras repararlo, revíselo con el Slicer [oficial]",
     "Guarde el trabajo como archivo FORM para conservar orientación, soportes y ajustes [oficial]"
    ],
    "guias": [
     "preparar-modelo-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Opening-a-model-in-PreForm/",
     "https://formlabs.com/global/support/Design-Models-for-Printability/",
     "https://formlabs.com/global/support/PreForm-Software-Issues/",
     "https://formlabs.com/global/support/Supporting-a-model-PreForm/"
    ],
    "fotos": [
     "C14-03",
     "C14-04"
    ]
   },
   {
    "id": "14.4",
    "t": "Orientación de modelos",
    "p": "No existe un ángulo universal: la orientación se decide para cada modelo según superficies críticas, fuerzas, deformación y tiempo.",
    "items": [
     "Herramienta Orientation: arrastre la esfera para giro libre, un anillo para girar sobre un eje, o escriba el ángulo; Mayús al girar aplica pasos de 15° [oficial]",
     "Girar sobre X o Y elimina los soportes; girar sobre Z no los cambia [oficial]",
     "«Select Base…» permite elegir la cara que mira a la plataforma; las caras con detalle fino o críticas deben quedar alejadas de los soportes [oficial]",
     "Coloque las secciones más grandes cerca de la plataforma; minimice el área transversal XY de cada capa y los cambios bruscos de área entre capas [oficial]",
     "Oriente los modelos para que las ramas crezcan desde una base común y no se fusionen durante la impresión [oficial]",
     "Las caras grandes paralelas a la plataforma pueden mostrar hoyuelos de la textura de la LPU: inclínelas ligeramente [oficial]",
     "En geometrías simétricas que se ensanchan (como conos), inclínelas para evitar fuerzas de succión [oficial]",
     "La ficha de la Form 4 incluye orientación automática (Auto-orient); el procedimiento detallado no figura en los artículos descargados [verificar]",
     "Mueva los modelos a distintas zonas de la plataforma para prolongar la vida del tanque [oficial]"
    ],
    "guias": [
     "orientar-modelo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Moving-and-rotating-a-model-in-PreForm/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C01-07",
     "C14-05",
     "C14-06"
    ]
   },
   {
    "id": "14.5",
    "t": "Soportes: generación, edición e impresión directa",
    "items": [
     "Pulse «Supports» y luego «Auto-Generate All» (sin selección) o «Auto-Generate Selected»; más soportes aumentan la probabilidad de éxito, pero también el posprocesado [oficial]",
     "Las zonas con soporte insuficiente se resaltan en rojo; avisos de validación: «Unsupported Minima Detected» y «Models Need More Support» [oficial]",
     "Edición manual: Touchpoints Placements › Manual Placement; haga clic o arrastre sobre las zonas rojas (ajuste Brush Radius y Spacing) y pulse «Generate Geometry»; «Support All Minima» añade puntos en todos los mínimos detectados [oficial]",
     "Para eliminar puntos: «Select & Edit», clic en el punto (se vuelve rojo) y «Generate Structure»; varios puntos pueden editarse a la vez, por ejemplo con el campo «Touchpoint Size» [oficial]",
     "Tipos de balsa (Raft Type): balsa completa, mini-balsa o «None» para imprimir sobre la plataforma con soportes; también existen soportes internos [oficial]",
     "Impresión directa: PreForm fusiona los primeros 0,75 mm para asegurar una base plana y comprime las primeras capas, por lo que la altura en Z disminuye ligeramente [oficial]",
     "Controles de visibilidad de soportes (desde 3.50): opacos, transparentes con regulador u ocultos con solo los puntos de contacto [oficial]",
     "Los preajustes alternativos de soportes de PreForm 3.51–3.59 se eliminaron en la 3.60.0 [oficial]",
     "Si los soportes no se generan, la causa más probable son controladores gráficos desactualizados [oficial]"
    ],
    "guias": [
     "generar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
     "https://formlabs.com/global/support/Printing-directly-on-the-build-platform-in-PreForm/",
     "https://formlabs.com/global/support/Controlling-support-structure-visibility-in-PreForm/",
     "https://formlabs.com/global/support/PreForm-Release-Notes/",
     "https://formlabs.com/global/support/PreForm-Software-Issues/"
    ],
    "fotos": [
     "C14-07",
     "C14-08",
     "C14-09"
    ]
   },
   {
    "id": "14.6",
    "t": "Piezas huecas, orificios de drenaje y ventosas",
    "items": [
     "Desde PreForm 3.41.0 la herramienta «Hollow» vacía modelos: defina Wall Thickness (las zonas de menos del doble de ese espesor no se vacían), Feature Size y Accuracy; «Hollow All/Selected» y «Reset» [oficial]",
     "El vaciado se basa en la topología: si el modelo es una unión de varios cuerpos, PreForm vacía cada uno y el resultado puede ser inesperado [oficial]",
     "Herramienta «Hole» (desde 3.41.0): Diameter, Depth Mode (Automatic o Explicit), Depth y Padding; haga clic en el modelo y pulse «Apply Edits» [oficial]",
     "Una cavidad cerrada atrapa aire y resina y forma una ventosa (suction cup) que puede dañar el tanque, causar fallos o derrames [oficial]",
     "Active «Show Cups» (Job Info o View › Print Validation): las ventosas se resaltan en amarillo; gire el modelo con la abertura hacia abajo o inclinada 5–15° y regenere los soportes [oficial]",
     "Valores de diseño de la Form 4: orificio de drenaje mínimo 0,75 mm; orificio mínimo 0,5 mm; pared con soporte mínima 0,2 mm [oficial]",
     "Para huecos internos completamente cerrados, Formlabs recomienda rellenarlos o añadir drenajes en el software de diseño 3D [oficial]",
     "Desde PreForm 3.65.0, vaciados, orificios, etiquetas y texturas aparecen como entradas editables en la lista de modelos [oficial]",
     "Planifique la limpieza de cavidades: la resina atrapada que no se drena puede provocar defectos posteriores; véase el capítulo 17 [ACP]"
    ],
    "guias": [
     "piezas-huecas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Hollowing-models-in-PreForm/",
     "https://formlabs.com/global/support/Adding-holes-to-models-in-PreForm/",
     "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Design-Models-for-Printability/"
    ],
    "fotos": [
     "C14-10",
     "C14-11",
     "C14-12"
    ]
   },
   {
    "id": "14.7",
    "t": "Disposición automática, duplicado y escalado",
    "items": [
     "Herramienta Layout: defina Model Spacing (distancia mínima entre modelos, incluidos soportes y balsas) y pulse «Layout All» o «Layout Selected» [oficial]",
     "«Overlap Rafts» permite solapar balsas sin solapar modelos; se recomienda con piezas pequeñas en plataformas flexibles [oficial]",
     "«Lock Rotation» conserva la orientación de un modelo durante la disposición automática [oficial]",
     "Existe la función «Fill Build Platform» para crear copias con propiedades compartidas [oficial]",
     "Desde 3.62.0 se pueden mover modelos fuera del volumen de impresión para organizar el proyecto, pero no se puede enviar un trabajo con modelos fuera («Models Outside of Build Volume») [oficial]",
     "La ficha de la Form 4 incluye rotar, escalar, duplicar y reflejar; escalar un modelo para que quepa reduce la precisión dimensional: es preferible dividirlo en secciones [oficial]",
     "Volumen de impresión de la Form 4: 20,0 × 12,5 × 21,0 cm [oficial]"
    ],
    "guias": [
     "preparar-modelo-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Automatic-layout-settings-for-SLA-printing/",
     "https://formlabs.com/global/support/Moving-and-rotating-a-model-in-PreForm/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Design-Models-for-Printability/"
    ],
    "fotos": [
     "C14-13",
     "C14-14"
    ]
   },
   {
    "id": "14.8",
    "t": "Revisión: Slicer, validación, tiempo y consumo",
    "items": [
     "Slicer (desde 3.52): botones X, Y, Z bajo el deslizador para seccionar en cualquier eje; soportes en naranja y modelo en azul; puede escribir el número de capa (Z) o la posición en mm (X/Y) [oficial]",
     "Revise los avisos de validación de impresión: soportes insuficientes, ventosas (Cup Detected) y modelos fuera del volumen [oficial]",
     "Tiempo estimado: aparece como «Time Estimate» con «~»; para el tiempo calculado, más preciso, pulse «Time Estimate» y se mostrará como «Print Time» (también visible en la pantalla de la impresora tras la carga) [oficial]",
     "Ninguno de los dos tiempos incluye la preimpresión (calentamiento, llenado, comprobación de residuos y óptica); con Open Material Mode las estimaciones pueden ser inexactas [oficial]",
     "Panel Summary (SLA): Total Print Cost (resina curada, sin la usada para llenar el tanque), Model Cost y Support & Raft Cost tras introducir el coste por litro; también muestra volumen [oficial]",
     "El panel «Print Report» (Edit › Print Report) está documentado solo para impresoras SLS; para la Form 4 use el panel Summary [oficial]",
     "Antes de enviar, confirme que hay resina suficiente en cartucho y tanque para el volumen indicado [ACP]"
    ],
    "guias": [
     "preparar-modelo-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-layers-with-the-Slicer-tool-in-PreForm/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Understanding-the-Summary-panel-in-PreForm/",
     "https://formlabs.com/global/support/Using-the-Print-Report-panel-in-PreForm/",
     "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
     "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/"
    ],
    "fotos": [
     "C14-15",
     "C14-16"
    ]
   },
   {
    "id": "14.9",
    "t": "Print Settings Editor y ajustes personalizados",
    "p": "El Print Settings Editor (Edit › Print Settings Editor, desde PreForm 3.33.0) está pensado para usuarios avanzados. Formlabs recomienda empezar siempre con sus ajustes validados.",
    "items": [
     "Un ajuste personalizado siempre parte de una copia de un ajuste Formlabs: «New Print Setting», elegir el ajuste base, «Copy & Edit Selected», renombrar, editar y «Save» [oficial]",
     "Los ajustes pueden exportarse e importarse como archivos FPS, editarse con deshacer/rehacer y eliminarse [oficial]",
     "Parámetros disponibles en la Form 4: altura de capa y capas iniciales gruesas, Open Material, exposiciones en mJ/cm² (modelo, perímetro, soportes, voladizos, superficie superior y capas iniciales), temperaturas de inicio y funcionamiento, velocidades de barrido, detección de residuos, despegue (peel) y compresión (squish), viscosidad, compensación de Z-bleed y precisión dimensional [oficial]",
     "Precisión dimensional: factores de corrección X, Y, Z y Outer Boundary Offset, calculados a partir de mediciones de una pieza de prueba con micrómetro [oficial]",
     "Cualquier cambio de exposición afecta a la precisión dimensional; un cambio de altura de capa obliga a reajustar casi todo [oficial]",
     "Si surge un problema con ajustes personalizados, Formlabs Support pedirá volver a los ajustes predeterminados; no use el editor para resolver fallos [oficial]",
     "Formlabs advierte que su uso conlleva riesgos, incluido el daño a la impresora [oficial]",
     "Los ejemplos numéricos de los artículos (por ejemplo, la capa de 150 µm para ESD) son tutoriales, no valores universales [oficial]",
     "En la ACP, los ajustes personalizados requieren autorización técnica, registro del archivo FPS y validación con piezas de prueba [ACP]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Alterar perfiles oficiales puede reducir la fiabilidad, las propiedades de las piezas y la vida del tanque, e incluso dañar la impresora. No use parámetros experimentales como valores de producción [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Introduction-to-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Using-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Creating-a-new-layer-thickness-with-the-Print-Settings-Editor-SLA/",
     "https://formlabs.com/global/support/Printing-with-Open-Material-Mode/"
    ],
    "fotos": [
     "C14-17",
     "C14-18"
    ]
   },
   {
    "id": "14.10",
    "t": "Envío del trabajo e inicio en la impresora",
    "items": [
     "Revise antes de enviar: impresora correcta, material y versión, altura de capa, ajuste de impresión, soportes, Slicer, tiempo y volumen [ACP]",
     "En «Edit Job Setup» seleccione la impresora y los ajustes, pulse «Apply» y luego «Print Now» (si la impresora está lista) o «Upload to Queue» [oficial]",
     "«Print Now» solo aparece si la impresora está en «Ready to Print» y el cartucho y el tanque coinciden con la resina del trabajo; con un grupo de impresoras solo hay «Upload to Queue» [oficial]",
     "Si no confirmó en la impresora que la plataforma está lista, aparece «Print Now?»: verifique que esté limpia y bloqueada y pulse «Confirm and Print Now» [oficial]",
     "No desconecte la impresora mientras se sube el trabajo; si aparece «Upload Failed», Formlabs indica restablecer la impresora a valores de fábrica, rehacer el archivo FORM y, si persiste, reinstalar PreForm [oficial]",
     "En la impresora, los trabajos se inician desde Queue (botón de reproducción), History (Add to queue) o Favorites [oficial]",
     "Errores de trabajo: «Error 1.15.1/1.15.3» (actualice PreForm y firmware y vuelva a subir), «Error 1.15.5» (Fit Tuning cambió: vuelva a subir), «Error 1.15.6» (sin espacio: borre trabajos de la cola) [oficial]",
     "La impresión remota requiere cuenta Formlabs e impresora conectada a internet; en la ACP solo se habilita con autorización de seguridad informática [ACP]"
    ],
    "guias": [
     "preparar-modelo-preform",
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Sending-a-print-job-from-PreForm-to-a-printer/",
     "https://formlabs.com/global/support/Starting-a-print-job-on-the-printer-touchscreen/",
     "https://formlabs.com/global/support/Uploading-Confirming-a-Print/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Starting-a-remote-print/"
    ],
    "fotos": [
     "C08-03",
     "C14-19"
    ]
   }
  ]
 },
 {
  "n": 15,
  "id": "primera-impresion",
  "icon": "play",
  "nivel": "Usuario nuevo",
  "titulo": "Primera impresión paso a paso",
  "resumen": "Secuencia completa para que un usuario nuevo, bajo supervisión de un operador capacitado, realice su primera impresión en la Form 4: preparación, consumibles, PreForm, envío, supervisión, retiro, posprocesado, limpieza y registro.",
  "secciones": [
   {
    "id": "15.1",
    "t": "Antes de empezar: área de trabajo y protección personal",
    "items": [
     "Lea el manual de instrucciones de Formlabs y sus instrucciones de seguridad antes de usar la Form 4 [oficial]",
     "Temperatura de funcionamiento de la Form 4: 18–28 °C; compruebe el área antes de empezar [oficial]",
     "Póngase guantes de nitrilo o neopreno (no de látex) y gafas de seguridad, según la SDS de la resina [SDS]",
     "No coma, beba ni fume en el área de impresión; tenga a mano agua y jabón para la piel [oficial]",
     "Tenga preparados: Finish Kit (soporte, espátulas, tenazas), toallas de papel, paños sin pelusa, recipiente para residuos y la SDS del material [ACP]",
     "La primera impresión de un usuario nuevo debe hacerse con un operador capacitado presente [ACP]"
    ],
    "guias": [
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "S02-01"
    ]
   },
   {
    "id": "15.2",
    "t": "Inspección de la impresora y de los consumibles",
    "items": [
     "Encienda la impresora con el interruptor posterior; si pide nivelación, siga las indicaciones de la pantalla [oficial]",
     "Tanque: inspeccione la película con la espátula de plástico y retire cualquier resina curada o residuo [oficial]",
     "Plataforma: debe estar limpia y seca; con la Flex, superficie plana y bien alineada [oficial]",
     "Mezclador: sin daños ni residuos, con el brazo completamente asentado [oficial]",
     "Cartucho: sin fugas en la falda ni en la válvula, válvula intacta y resina dentro de su vida útil [oficial]",
     "Compruebe que el cartucho, el tanque y el trabajo correspondan al mismo material y versión [oficial]"
    ],
    "guias": [
     "inspeccionar-tanque",
     "encender"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Leveling-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C01-01"
    ]
   },
   {
    "id": "15.3",
    "t": "Colocar los consumibles",
    "items": [
     "Cartucho: agítelo, insértelo en la abertura posterior hasta que quede a ras y suelto, y abra la tapa de ventilación [oficial]",
     "Tanque: retire la tapa, colóquelo con el pico hacia el fondo entre los pestillos azules, presione los laterales y cierre los pestillos [oficial]",
     "Mezclador: con el pestillo abierto, insértelo con el cuerpo plano dentro del tanque y cierre el pestillo; confirme «Yes» en la pantalla [oficial]",
     "Plataforma: levante su pestillo, empújela hasta su soporte y baje el pestillo; confirme «Yes» si está bloqueada y limpia [oficial]",
     "Con los consumibles coincidentes y confirmados, el estado de la impresora cambia a «Ready»; si una notificación desaparece, pulse «Tank» o «Build Platform» en la pantalla principal para confirmar [oficial]"
    ],
    "guias": [
     "instalar-cartucho",
     "instalar-tanque",
     "instalar-mezclador",
     "instalar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Starting-a-remote-print/"
    ],
    "fotos": [
     "C05-06",
     "C05-07"
    ]
   },
   {
    "id": "15.4",
    "t": "Preparar el modelo en PreForm",
    "items": [
     "Abra PreForm actualizado; en Job Setup elija Form 4, el material y la versión del cartucho insertado, la altura de capa y el ajuste «Default»; pulse «Apply» [oficial]",
     "Abra el modelo con File › Open (STL, OBJ, 3MF u otro formato compatible) y compruebe las unidades [oficial]",
     "Oriente el modelo: superficies críticas lejos de los soportes, secciones grandes cerca de la plataforma y sin ventosas («Show Cups») [oficial]",
     "Genere los soportes con «Auto-Generate All» y compruebe que no queden zonas rojas sin soporte [oficial]",
     "Revise capas con el Slicer y calcule el tiempo con «Time Estimate»; consulte el volumen en el panel Summary [oficial]",
     "Para la primera impresión, use un modelo pequeño y sencillo con el ajuste oficial del material [ACP]",
     "Guarde el trabajo como archivo FORM [oficial]"
    ],
    "guias": [
     "preparar-modelo-preform",
     "orientar-modelo",
     "generar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/",
     "https://formlabs.com/global/support/Opening-a-model-in-PreForm/",
     "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
     "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/"
    ],
    "fotos": [
     "C14-02"
    ]
   },
   {
    "id": "15.5",
    "t": "Enviar, confirmar e iniciar",
    "items": [
     "Pulse «Print Now» si la impresora está lista o «Upload to Queue»; si aparece «Print Now?», confirme que la plataforma está limpia y bloqueada [oficial]",
     "No desconecte la impresora durante la carga [oficial]",
     "Si los consumibles ya estaban insertados y confirmados, la impresión empieza automáticamente; si no, inicie el trabajo en la pantalla desde Queue con el botón de reproducción [oficial]",
     "La preimpresión prepara el tanque, calienta la resina, comprueba residuos en la plataforma y revisa la óptica; su duración varía y no se incluye en el tiempo estimado [oficial]",
     "Si aparece un mensaje de discrepancia de cartucho o tanque, no lo ignore: corrija el consumible (capítulos 10 y 11) [ACP]"
    ],
    "guias": [
     "primera-impresion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Sending-a-print-job-from-PreForm-to-a-printer/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Starting-a-print-job-on-the-printer-touchscreen/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/"
    ],
    "fotos": [
     "C15-01"
    ]
   },
   {
    "id": "15.6",
    "t": "Supervisar la impresión",
    "items": [
     "Supervise en la pantalla táctil el estado del trabajo y cualquier mensaje de error (capítulo 16) [oficial]",
     "La impresora calienta la resina a 25–45 °C según el material y la mantiene durante la impresión [oficial]",
     "Si la impresora se detiene por falta de resina («Error 1.9.7»), compruebe el cartucho, la tapa de ventilación y la válvula [oficial]",
     "Una interrupción de la alimentación eléctrica hace fallar la impresión sin posibilidad de reanudarla [oficial]",
     "No abra la cubierta ni retire consumibles durante la impresión salvo que la pantalla lo indique [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/"
    ],
    "fotos": [
     "C03-01"
    ]
   },
   {
    "id": "15.7",
    "t": "Al terminar: retirar la plataforma y las piezas",
    "items": [
     "Al finalizar, la impresora pasa a «Idle» y la plataforma muestra «Remove parts» [oficial]",
     "Con guantes, retire la plataforma levantando su pestillo; si el trabajo supera 19,0 cm de altura, retire también el tanque para sacar la pieza [oficial]",
     "Plataforma estándar: colóquela en el soporte (jig) con las piezas hacia arriba y sepárelas con la herramienta de retiro o la espátula metálica, orientando la herramienta lejos del cuerpo [oficial]",
     "Flex: lave las piezas adheridas y flexione la superficie con las pestañas sin apuntarla hacia la cara [oficial]",
     "Inmediatamente después de terminar puede retirarse la pieza y la plataforma para iniciar otro trabajo [oficial]"
    ],
    "guias": [
     "retirar-piezas",
     "retirar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Uploading-Confirming-a-Print/"
    ],
    "fotos": [
     "C15-02"
    ]
   },
   {
    "id": "15.8",
    "t": "Posprocesado: lavar, secar, curar y retirar soportes",
    "items": [
     "Lave la resina líquida de las piezas, poscure cuando el material lo requiera y retire los soportes [oficial]",
     "Use los tiempos de lavado y de poscurado de las tablas oficiales para el material y la versión exactos; no aplique tiempos universales (capítulos 17 a 19) [oficial]",
     "Algunas resinas necesitan poscurado para alcanzar sus propiedades mecánicas óptimas; las piezas deben estar completamente secas antes del poscurado [oficial]",
     "Retire los soportes con las tenazas con cuidado (capítulo 20) [oficial]",
     "Inspeccione dimensiones y defectos; si hay fallos, consulte el capítulo 16 y el capítulo 22 [ACP]"
    ],
    "guias": [
     "usar-form-wash",
     "secar-piezas",
     "usar-form-cure",
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Choosing-the-Right-Material/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "15.9",
    "t": "Limpieza final y registro",
    "items": [
     "Entre impresiones mantenga limpia la Form 4, con especial atención a la resina derramada; maneje el tanque con cuidado [oficial]",
     "Limpie la plataforma (IPA y toallas para resina líquida; espátula para la curada) [oficial]",
     "Inspeccione el tanque antes de la siguiente impresión o antes de guardarlo [oficial]",
     "Si no va a imprimir de nuevo, cierre la tapa de ventilación y retire el cartucho: no lo guarde en la impresora [oficial]",
     "Registre en la bitácora: fecha, usuario, archivo, material y versión, altura de capa, ajuste, tanque usado, resultado e incidencias [ACP]",
     "Deseche guantes y toallas con resina según el procedimiento institucional de residuos [ACP]"
    ],
    "guias": [
     "limpiar-plataforma",
     "inspeccionar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
    ],
    "fotos": [
     "C13-01"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "15.1",
    "m": "checklist:antes-imprimir"
   },
   {
    "sec": "15.9",
    "m": "checklist:despues-imprimir"
   },
   {
    "sec": "15.1",
    "m": "flujo"
   }
  ]
 },
 {
  "n": 16,
  "id": "monitoreo",
  "icon": "eye",
  "nivel": "Operador capacitado",
  "titulo": "Monitoreo, retiro de piezas e impresiones fallidas",
  "resumen": "Cómo seguir una impresión en la pantalla, en Dashboard o con la cámara; qué ocurre ante falta de resina, corte de energía o pérdida de red; cómo retirar las piezas; y cómo recuperar el tanque después de un fallo con la lámina de limpieza (Print cleaning sheet) o retirando residuos a mano.",
  "secciones": [
   {
    "id": "16.1",
    "t": "Estado y progreso en la pantalla de la impresora",
    "items": [
     "Estados mostrados en la generación Form 4: «Not Ready» (faltan consumibles o confirmaciones), «Ready» (lista), «Printing» (imprimiendo) e «Idle» (en reposo, por ejemplo al terminar) [oficial]",
     "Al subir un trabajo, la impresora puede empezar a calentar la resina y muestra «Preheating» arriba a la derecha; se desactiva en Settings › General › Resin preheating [oficial]",
     "«Error 1.3.12: Heating resin to printing temperature» informa de que la resina se está calentando y no indica necesariamente un problema [oficial]",
     "El tiempo de impresión calculado se muestra en la pantalla al terminar la carga del trabajo [oficial]",
     "Sensores de la Form 4 que intervienen en el monitoreo: temperatura de resina por infrarrojos, nivel de resina en el tanque por ultrasonidos (LevelSense), fuerza en el eje Z, celda de carga del cartucho, nivelación y cámara [oficial]",
     "Las alertas llegan por la pantalla táctil y por un altavoz con avisos sonoros; por SMS o correo solo a través de Dashboard [oficial]",
     "La visualización exacta del tiempo restante y del porcentaje de progreso en pantalla no se describe en los artículos descargados; verifíquela en el equipo [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C03-01"
    ]
   },
   {
    "id": "16.2",
    "t": "Monitoreo remoto: Dashboard, Form Mobile y cámara",
    "p": "Estas funciones dependen de una cuenta Formlabs, del registro de la impresora y de conexión a internet. En la ACP requieren autorización previa de seguridad informática.",
    "items": [
     "Dashboard muestra la capa que se está imprimiendo, si queda poca resina y la hora prevista de finalización; secciones Printers, Prints y Timeline [oficial]",
     "Para usarlo hay que crear una cuenta y registrar la impresora; en la Form 4: Settings › Connectivity › Remote printing and monitoring › Add printer to account [oficial]",
     "Form Mobile App (firmware 1.17.1): supervisar impresiones, ver la cámara, controlar la impresora a distancia y ver timelapses e historial [oficial]",
     "Cámara integrada de 5 MP: timelapses, instantáneas desde Dashboard y foto automática al terminar cada impresión; está a la izquierda de la torre del eje Z y apunta a la plataforma y al tanque [oficial]",
     "Activar o desactivar la cámara: Settings › Configuration › Camera; el icono de cámara tachado indica que está desactivada [oficial]",
     "Analytics › Share post-print photos controla si las fotos se envían a Formlabs; si la impresora tiene internet y la opción está activa, se suben a sus servidores [oficial]",
     "Mantenga la cámara y el envío de fotos desactivados salvo autorización expresa; no habilite Wi-Fi, nube ni acceso remoto sin aprobación de seguridad informática [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Tracking-Print-Progress-with-Dashboard/",
     "https://formlabs.com/global/support/Starting-a-remote-print/",
     "https://formlabs.com/global/support/Firmware-Release-Notes/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C16-01",
     "C07-04"
    ]
   },
   {
    "id": "16.3",
    "t": "Pausas, falta de resina, cortes de energía y pérdida de red",
    "items": [
     "Los controles manuales de pausa, cancelación y reanudación desde la pantalla no se describen en los artículos descargados; consulte el manual del equipo antes de usarlos [verificar]",
     "Las notificaciones de la impresora se gestionan en Settings › Configuration › Notifications and alerts (firmware 1.15.2 o posterior) [oficial]",
     "Si un error interrumpe la impresión, anote el código exacto y consulte el capítulo 31 [ACP]",
     "Conecte la impresora a un SAI aprobado por la unidad de mantenimiento eléctrico [ACP]"
    ],
    "tabla": {
     "cab": [
      "Situación",
      "Comportamiento documentado",
      "Qué hacer"
     ],
     "filas": [
      [
       "Poca resina en el tanque",
       "«Error 1.9.7»: la impresora se pausa para rellenar el tanque",
       "Comprobar cartucho no vacío, tapa abierta y válvula funcional"
      ],
      [
       "Resina insuficiente para terminar",
       "«Error 1.9.6»: se pausa cuando el cartucho se vacía",
       "Sustituir el cartucho durante la impresión"
      ],
      [
       "Cartucho retirado",
       "Continúa un tiempo con la resina del tanque («Error 1.6.2») y luego se pausa («Error 1.6.3»)",
       "Reinsertar el cartucho para continuar"
      ],
      [
       "Open Material Mode",
       "«Error 1.9.24»: pausa para rellenar el tanque a mano",
       "Verter resina sin superar la línea máxima"
      ],
      [
       "Corte o interrupción de energía",
       "La impresión falla y no puede reanudarse",
       "Formlabs recomienda un SAI (UPS); la Form 4 consume 150–250 W típicos y 480 W en pico y no requiere onda sinusoidal pura"
      ],
      [
       "Pérdida de red durante la impresión",
       "No se documenta en las fuentes consultadas",
       "Verificar en el equipo [verificar]"
      ]
     ],
     "nota": "Fuentes: Form 4 generation error messages; Choosing an Uninterruptible Power Supply (UPS)."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Choosing-an-Uninterruptible-Power-Supply-UPS-for-your-Formlabs-printer/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/"
    ]
   },
   {
    "id": "16.4",
    "t": "Retiro seguro de las piezas",
    "items": [
     "Use guantes al manipular piezas y superficies con resina líquida o disolvente [oficial]",
     "Plataforma estándar: fíjela en el soporte (jig) del Finish Kit y separe las piezas con la herramienta de retiro o la espátula metálica, orientando la herramienta lejos del cuerpo [oficial]",
     "Flex: lave primero las piezas adheridas y luego flexione la superficie con las pestañas según el tamaño de las piezas; nunca apunte la superficie hacia la cara [oficial]",
     "Si el trabajo supera 19,0 cm de altura en la Form 4/4B, hay que retirar el tanque para sacar la impresión; PreForm avisa cuando el trabajo supera ese límite [oficial]",
     "Al terminar la impresión, retire la plataforma de la impresora, lave la resina líquida de la pieza y después poscure y retire los soportes según corresponda (capítulos 17 a 20) [oficial]",
     "Fije la plataforma estándar en el soporte con la pieza hacia arriba, deslizando el asa de la plataforma sobre el anclaje del soporte, que debe estar sujeto al borde de la mesa con sus abrazaderas [oficial]",
     "La espátula metálica se usa solo en la plataforma, nunca en el tanque [oficial]",
     "Antes de reinsertar la plataforma, retire toda la resina curada: los restos provocan detecciones de residuos en la siguiente preimpresión («Error 1.7.3») [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Las herramientas afiladas sobre superficies resbaladizas pueden moverse bruscamente. Oriente la herramienta lejos de usted [oficial]"
     }
    ],
    "guias": [
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "16.5",
    "t": "Identificar el tipo de fallo",
    "p": "El artículo de diagnóstico de Formlabs es genérico para impresoras SLA; agrupa los síntomas así (se omite el desplazamiento de capas en X, exclusivo de la Form 3).",
    "items": [
     "Fotografíe la plataforma y el tanque antes de limpiar: ayuda al diagnóstico y a las consultas con soporte [ACP]",
     "Si marca una impresión como fallida, la impresora recuerda limpiar el tanque («Clean resin tank») [oficial]",
     "En los fallos de «piezas ausentes» la plataforma queda casi vacía; la impresión o sus restos suelen quedar en el tanque y deben retirarse antes de imprimir de nuevo [oficial]",
     "Compare el síntoma con las fotos de «Diagnosing a print failure» y con el capítulo 22 (Defectos de impresión y calidad) para localizar la causa [ACP]"
    ],
    "tabla": {
     "cab": [
      "Grupo",
      "Defecto",
      "Descripción"
     ],
     "filas": [
      [
       "Piezas ausentes",
       "Raft silhouetting",
       "Solo quedan en la plataforma las primeras capas o la silueta de la balsa"
      ],
      [
       "Piezas ausentes",
       "Non-adherence",
       "Las piezas se despegan total o parcialmente de la plataforma"
      ],
      [
       "Piezas incompletas o dañadas",
       "Delamination",
       "Las capas curadas se separan entre sí"
      ],
      [
       "Piezas incompletas o dañadas",
       "Undeveloped features",
       "Una zona no cura y el hueco crece en capas sucesivas"
      ],
      [
       "Piezas incompletas o dañadas",
       "Cupping blowout",
       "Se rompe un orificio en el lateral de una pieza cóncava o hueca"
      ],
      [
       "Piezas incompletas o dañadas",
       "Pinholes or cuts",
       "Pequeños agujeros, túneles o cortes sin formar"
      ],
      [
       "Superficie deficiente",
       "Rashing y ragging",
       "Textura rugosa o colgajos finos de resina curada"
      ],
      [
       "Precisión dimensional",
       "Overcompression",
       "Capas iniciales muy finas, balsa plana y piezas difíciles de retirar"
      ],
      [
       "Precisión dimensional",
       "Build platform flashing (elephant's foot)",
       "Material curado extra donde la pieza toca la plataforma"
      ]
     ],
     "nota": "Fuente: Diagnosing a print failure (SLA)."
    },
    "guias": [
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Controlling-printer-notifications-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C16-02",
     "C16-03",
     "C16-04"
    ]
   },
   {
    "id": "16.6",
    "t": "Qué hacer inmediatamente después de un fallo",
    "items": [
     "Un fallo puede dejar trozos parcialmente curados flotando en el tanque o resina dura adherida a la película; si ve o nota resina curada, retírela o la siguiente impresión fallará [oficial]",
     "Retire los residuos a mano con la espátula de plástico o imprimiendo una lámina de limpieza [oficial]",
     "Revise bajo las bandas de desgaste y, de forma opcional, filtre la resina con un filtro de 190 micras [oficial]",
     "Revise la plataforma (resina curada, rayones profundos o rebabas) y el mezclador (daños o residuos) [oficial]",
     "Inspeccione la película en busca de daños; ante ranuras o perforaciones, deseche el tanque y sustitúyalo [oficial]",
     "Si el fallo vino de una pieza pegada al tanque durante la impresión, el mezclador puede haber chocado con la plataforma: revise ambos [oficial]",
     "No inicie otra impresión hasta completar la limpieza y registrar el incidente [ACP]"
    ],
    "guias": [
     "retirar-impresion-fallida",
     "imprimir-lamina-limpieza"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C11-01"
    ]
   },
   {
    "id": "16.7",
    "t": "Print cleaning sheet: qué es, cuándo usarla y cuándo no",
    "p": "La lámina de limpieza es una pieza fina que se imprime directamente sobre la película del tanque y une la resina curada y parcialmente curada en una sola pieza que se retira junto con la impresión fallida.",
    "items": [
     "Tarda aproximadamente 2–15 segundos según el material; todas las resinas Formlabs tienen una duración predefinida [oficial]",
     "Con firmware 1.15.0 o posterior puede fijarse un tiempo personalizado por resina (útil con ajustes personalizados u Open Material Mode); el máximo equivale a una exposición de 5000 mJ/cm² [oficial]",
     "Úsela tras un fallo de impresión, para residuos difíciles de encontrar y para comprobar la textura de liberación de la LPU después de limpiarla (si la lámina sale con agujeros, repita la limpieza) [oficial]",
     "También sirve para comprobar si una resina de terceros cura en la impresora (Open Material Mode) [oficial]",
     "Requisitos: ningún trabajo activo e impresora en «Idle»; sin mezclador, plataforma ni cartucho [oficial]",
     "No la use como sustituto del reemplazo cuando la película tenga ranuras o perforaciones: ese tanque debe desecharse [ACP]",
     "No la use si el tanque no tiene resina suficiente para cubrir la película ni con la cubierta abierta [ACP]",
     "Si la resina curada no sale con facilidad, puede reimprimir la lámina: el curado adicional crea una lámina más fuerte capaz de levantar residuos muy adheridos [oficial]"
    ],
    "guias": [
     "imprimir-lamina-limpieza"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Determining-if-your-material-will-work-on-a-Formlabs-SLA-printer-with-Open-Material-Mode/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C16-06"
    ]
   },
   {
    "id": "16.8",
    "t": "Procedimiento oficial de la lámina de limpieza",
    "items": [
     "Soporte recomendado: imprima los soportes de lámina (cleaning sheet holders) del archivo FORM oficial «Form 4 cleaning sheet holders V4» (66 unidades) con PreForm actualizado, en cualquier resina, y lávelos y poscúrelos [oficial]",
     "Inserte el tanque que sufrió el fallo, presione sus laterales y cierre los pestillos; retire mezclador, plataforma y cartucho si están colocados [oficial]",
     "Pulse Maintenance › Print cleaning sheet; coloque el soporte en el centro del borde derecho de la LPU con su cara plana tocando suavemente la película (alternativa: un trozo limpio de soporte con balsa en una esquina de la LPU) [oficial]",
     "Opcional: «Edit» para introducir un tiempo personalizado en segundos; con un ajuste personalizado, el tiempo por defecto es el del material Formlabs de base. Pulse «Start» [oficial]",
     "Al terminar, abra la cubierta sin retirar el tanque, levante el soporte y despegue la lámina con cuidado porque gotea resina; cuelgue el soporte en la barra de la plataforma para escurrir [oficial]",
     "Si la lámina sigue adherida o no usó soporte, apoye el borde de la espátula de plástico plano junto a una esquina (las esquinas coinciden con las de la LPU), levántela y despéguela [oficial]",
     "Al despegar la lámina pueden soltarse una o ambas bandas de desgaste: límpielas y reinstálelas [oficial]",
     "Para ahorrar resina, puede escurrir la resina no curada de la lámina a través de un filtro de vuelta al tanque [oficial]",
     "Formlabs indica que la lámina curada puede ir a la basura (exprimiendo antes la resina no curada con guantes o curándola al sol 24–48 h); en la ACP, deséchela según el procedimiento institucional de residuos [ACP]"
    ],
    "guias": [
     "imprimir-lamina-limpieza"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
    ],
    "fotos": [
     "C33-02"
    ]
   },
   {
    "id": "16.9",
    "t": "Retiro manual de resina curada y cuándo contactar con soporte",
    "items": [
     "Use la espátula de plástico del Finish Kit o una herramienta similar no metálica, con fuerza mínima y sin excavar con las esquinas [oficial]",
     "Abra la cubierta, apoye el borde plano de la espátula sobre la película, raspe lateralmente para meter el borde bajo la resina curada y gire la herramienta para levantarla [oficial]",
     "No use herramientas metálicas para inspeccionar el tanque ni retirar resina: pueden dañar la película y provocar fallos o derrames [oficial]",
     "Tras retirar el fallo principal, inspeccione la resina y el tanque en busca de fragmentos pequeños y filtre la resina si es necesario [oficial]",
     "Limpie la espátula tras cada uso (IPA o 5 minutos en Form Wash) [oficial]",
     "Contacte con Formlabs Support si duda sobre un daño del tanque, si la lámina de limpieza sigue saliendo con agujeros después de limpiar la textura de liberación, o si observa daños en la textura de la LPU que no puede retirar (envíe fotos) [oficial]",
     "No improvise herramientas (cúteres, destornilladores, espátulas metálicas) sobre la película [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Una herramienta metálica puede perforar la película del tanque y provocar fugas de resina sobre la LPU [oficial]"
     }
    ],
    "guias": [
     "retirar-impresion-fallida",
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C16-07"
    ]
   }
  ]
 },
 {
  "n": 17,
  "id": "form-wash",
  "icon": "wash",
  "nivel": "Operador capacitado",
  "titulo": "Form Wash y lavado de piezas",
  "resumen": "Cómo retirar la resina líquida de las piezas impresas en la Form 4 con la Form Wash o con el lavado manual del Finish Kit, qué solventes están validados, cuándo cambiar el solvente y cómo evitar el sobrelavado. Los tiempos por material están en la tabla oficial de lavado y curado.",
  "secciones": [
   {
    "id": "17.1",
    "t": "Equipos y opciones de lavado",
    "p": "Formlabs ofrece varias formas de lavar piezas SLA. No asuma que todas están disponibles en la institución: confirme el inventario antes de aplicar un procedimiento.",
    "items": [
     "Form Wash (1.ª generación, V1): recipiente de hasta 8,6 L de solvente; dimensiones de 26,2 × 29,3 × 34,0 cm y peso de 6,7 kg; incluye bomba de sifón; las herramientas de acabado se adquieren aparte [oficial]",
     "Form Wash (2.ª generación, V2): recipiente que admite como máximo 16,22 L, pero no debe llenarse con más de 15 L; dimensiones de 31,5 × 29,3 × 40,5 cm y peso de 8,6 kg; no incluye bomba de sifón [oficial]",
     "Los brazos de montaje de la Form Wash V2 tienen un juego exterior compatible con la plataforma de la Form 4; el juego interior corresponde a plataformas de Form 2 y Form 3 [oficial]",
     "Form Wash L: recipiente de 42 L con monitor de solvente que avisa cuando debe cambiarse; es el equipo de lavado de formato grande [oficial]",
     "Lavado manual con el Finish Kit de la Form 4: dos cubetas de enjuague con tapa, cesta de enjuague y botella de enjuague para solvente limpio [oficial]",
     "Formlabs Resin Washing Solution solo está recomendada para la Form Wash V2 y la Form Wash L; no está prevista para las cubetas del Finish Kit [oficial]",
     "Registre qué modelo de Form Wash existe en el laboratorio, su número de inventario institucional y el solvente asignado a cada recipiente [ACP]",
     "Generación de Form Wash instalada en la institución: confirmar en el equipo [verificar]"
    ],
    "tabla": {
     "cab": [
      "Característica",
      "Form Wash (1.ª gen., V1)",
      "Form Wash (2.ª gen., V2)",
      "Form Wash L"
     ],
     "filas": [
      [
       "Capacidad de solvente",
       "8,6 L (llenado entre 7,8 y 8,6 L)",
       "15 L como máximo (7, 10 o 14 L según la posición de los brazos)",
       "42 L"
      ],
      [
       "Tamaño máximo de pieza",
       "14,5 × 14,5 × 17,5 cm",
       "20,0 × 14,5 × 18,5 cm en plataforma con cesta; 20,0 × 14,5 × 19,5 cm en plataforma sin cesta; 20,0 × 14,5 × 23,0 cm en cesta",
       "33,5 × 20 × 30 cm"
      ],
      [
       "Volumen encerrado que puede desbordar el recipiente",
       "Más de 1,8 L",
       "Más de 2 L en plataforma o 3 L en cesta",
       "Más de 7,5 L"
      ],
      [
       "Bomba de sifón incluida",
       "Sí",
       "No",
       "Sí"
      ],
      [
       "Control del solvente",
       "Hidrómetro incluido (IPA)",
       "Hidrómetro incluido (IPA)",
       "Monitor de solvente integrado"
      ]
     ],
     "nota": "Datos de Receiving and setting up the Form Wash V1 y V2, Best practices for washing prints y Replacing wash solvent."
    },
    "guias": [
     "usar-form-wash",
     "configurar-finish-kit"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-Setting-Up-Form-Wash/",
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Wash-V2/",
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Replacing-IPA/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/"
    ],
    "fotos": [
     "C17-01"
    ]
   },
   {
    "id": "17.2",
    "t": "Componentes y controles de la Form Wash",
    "p": "La Form Wash limpia la resina sin curar de la superficie de las piezas sumergiéndolas y moviéndolas en solvente al mismo tiempo. Se opera con una perilla: gírela para recorrer el menú y púlsela para seleccionar.",
    "items": [
     "Elevador (V2) o soporte de plataforma (V1): sube y baja las piezas para lavarlas y luego escurrirlas automáticamente [oficial]",
     "Cesta: recipiente desmontable para lavar piezas ya separadas de la plataforma; se sujeta al elevador con un único gancho [oficial]",
     "Impulsor (impeller): se acopla con imanes en el fondo del recipiente y agita el solvente durante el ciclo [oficial]",
     "Tapa exterior: limita la evaporación del solvente; manténgala cerrada cuando no se use. Tapa interior: tapa abatible secundaria que contiene el solvente y deja pasar las piezas [oficial]",
     "Controles de la V2: «Start» (iniciar), «Time» (tiempo) con preajustes «Quick» 1 min, «Short» 5 min, «Default» 10 min, «Long» 20 min o «Custom», «Speed» (velocidad del impulsor «High» o «Low»), «Raise» y «Lower» (subir y bajar) y «# Washes» (número de lavados) [oficial]",
     "Controles de la V1: «Start», «Open» (abrir), «Sleep» (reposo) y «Time»; durante el ciclo, «Pause» detiene la agitación y saca las piezas del solvente y «End» cancela el tiempo restante [oficial]",
     "«# Washes» cuenta los lavados completados y «Reset Wash Count» lo pone a cero; úselo como registro para estimar cuándo cambiar el solvente [oficial]",
     "Los preajustes de la Form Wash V2 no son tiempos por material: el tiempo correcto se toma siempre de la tabla oficial Form Wash time settings [oficial]",
     "Fuente de alimentación de la Form Wash: 24 V, 2 A; incluye puerto USB para actualizar el firmware [oficial]"
    ],
    "guias": [
     "usar-form-wash"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-Form-Wash/",
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Wash-V2/",
     "https://formlabs.com/global/support/Receiving-and-Setting-Up-Form-Wash/"
    ],
    "fotos": [
     "C17-02",
     "C17-03"
    ]
   },
   {
    "id": "17.3",
    "t": "Instalación y llenado del recipiente",
    "p": "La Form Wash está lista cuando el recipiente tiene solvente entre las líneas de llenado mínima y máxima, el equipo está conectado y el hidrómetro está calibrado para el solvente usado.",
    "items": [
     "Opere la Form Wash en un local bien ventilado entre 18 y 28 °C, sobre una superficie limpia y nivelada con toma de corriente cercana [oficial]",
     "Espacio mínimo recomendado para la V2: 40 cm de ancho, 40 cm de fondo y 80 cm de alto; para la V1: 38,9 × 41,9 × 64 cm [oficial]",
     "Retire todo el embalaje antes de conectar la alimentación (incluidas las bridas que sujetan la cesta) y conserve el embalaje para servicio de garantía [oficial]",
     "Brazos de montaje de la V2: par superior para piezas de hasta 185 mm de alto, par central hasta 120 mm y par inferior hasta 70 mm; inserte las lengüetas en las ranuras y deslice los brazos hacia abajo para fijarlos [oficial]",
     "Llenado de la V2: 7 L para la posición inferior, 10 L para la central y 14 L para la superior; no supere 15 L [oficial]",
     "Llenado de la V1: entre la línea mínima (7,8 L) y la máxima (8,6 L) [oficial]",
     "Use la Solvent Pump (bomba de solvente, accesorio) o la bomba de sifón para trasvasar y reducir el riesgo de derrames [oficial]",
     "Antes de recibir el equipo, Formlabs recomienda adquirir 15 L de solvente para la V2 y 10 L para la V1 [oficial]",
     "Ubique la Form Wash con IPA lejos de fuentes de ignición y conforme al plan de seguridad del laboratorio [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Formlabs desaconseja llenar la Form Wash con agua: puede oxidar las piezas metálicas. El agua contenida en IPA de baja pureza también puede causar óxido con el tiempo [oficial]"
     }
    ],
    "guias": [
     "usar-form-wash"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Wash-V2/",
     "https://formlabs.com/global/support/Receiving-and-Setting-Up-Form-Wash/",
     "https://formlabs.com/global/support/Using-Form-Wash/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
    ],
    "fotos": [
     "C17-04",
     "C17-05"
    ]
   },
   {
    "id": "17.4",
    "t": "Solventes compatibles",
    "p": "Solo el alcohol isopropílico (IPA), el éter monometílico de tripropilenglicol (TPM) y Formlabs Resin Washing Solution están validados para las resinas y accesorios Formlabs. No use otros solventes sin aprobación de Formlabs.",
    "items": [
     "IPA: Formlabs lo recomienda en general con concentración de 90 % o superior; seca rápido, pero es inflamable y su punto de inflamación (12 °C según el artículo de selección de solventes) está por debajo de la temperatura ambiente típica [oficial]",
     "Las resinas biocompatibles requieren IPA de 96 % o más según el artículo de IPA; la tabla de lavado exige 99 % o más para los materiales marcados con asterisco [oficial]",
     "TPM: baja volatilidad, punto de inflamación de 111 °C, no clasificado como líquido inflamable según el SGA; deja una textura cerosa en algunas resinas y requiere enjuague con agua o IPA [oficial]",
     "Formlabs Resin Washing Solution: no inflamable (punto de inflamación de 93,5 °C), disuelve el doble de resina que el IPA antes de saturarse y evapora muy lentamente, por lo que exige un enjuague con agua [oficial]",
     "Resin Washing Solution no es compatible con: Alumina 4N, Castable Wax, PU Rigid 650 y 1000, Flame Retardant, Flexible 80A, Flexible 50A, Silicone 40A, Tough 1000, Tough 1500 V2, Tough 2000 V2 y todas las resinas biocompatibles [oficial]",
     "Excepciones de la tabla de lavado: Alumina 4N se lava solo en Ceramic Wash Solution; PU Rigid 650/1000 en PGDA (nunca en IPA); Silicone 40A en mezcla 80/20 de IPA y n-butil acetato o con la guía de sonicación en IPA [oficial]",
     "Formlabs no fabrica IPA ni TPM: la ficha de datos de seguridad (SDS) del proveedor del solvente es la fuente principal para almacenamiento y manipulación [oficial]",
     "Use guantes desechables no reactivos (nitrilo o neopreno) y trabaje en área ventilada con cualquiera de los tres solventes [oficial]",
     "Si la piel entra en contacto con resina, lávela con abundante agua y jabón; no use IPA para limpiar la piel [SDS]",
     "Solvente elegido para cada Form Wash de la institución: definir con Seguridad Ocupacional según la SDS y la normativa de almacenamiento de inflamables [ACP]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "El IPA es inflamable. Úselo y almacénelo lejos de fuentes de ignición, en recipientes pequeños, cerrados y etiquetados. Consulte siempre la SDS del proveedor [oficial]"
     }
    ],
    "tabla": {
     "cab": [
      "Solvente",
      "Equipos",
      "Punto de inflamación",
      "Reemplazo",
      "Enjuague posterior"
     ],
     "filas": [
      [
       "IPA (≥90 %)",
       "Form Wash V1, V2, Form Wash L, Finish Kit",
       "12 °C",
       "Al 10 % de resina o cuando la junta tórica del hidrómetro supera las alas altas",
       "No requerido; dejar evaporar"
      ],
      [
       "TPM",
       "Form Wash V1, V2, Form Wash L, Finish Kit",
       "111 °C",
       "Al 30–32 % de resina o gravedad específica superior a 1,0",
       "Agua o IPA limpio"
      ],
      [
       "Formlabs Resin Washing Solution",
       "Form Wash V2 y Form Wash L",
       "93,5 °C",
       "Gravedad específica superior a 0,975",
       "Remojo en agua 30–60 s (o IPA)"
      ]
     ],
     "nota": "Choosing the right wash solvent, Tripropylene glycol monomethyl ether (TPM), Formlabs Resin Washing Solution y Replacing wash solvent."
    },
    "guias": [
     "usar-form-wash"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Choosing-the-right-wash-solvent/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Tripropylene-glycol-monomethyl-ether-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/"
    ],
    "fotos": [
     "C02-01",
     "C02-02"
    ]
   },
   {
    "id": "17.5",
    "t": "Lavado en la Form Wash paso a paso",
    "p": "Flujo oficial: insertar las piezas, fijar el tiempo según la resina, retirarlas al terminar el ciclo, revisar si necesitan un segundo lavado, separarlas de la plataforma y secarlas por completo antes del poscurado.",
    "items": [
     "Antes de empezar, revise la información de seguridad de la Form Wash y consulte el tiempo vigente del material en la tabla Form Wash time settings [oficial]",
     "Seleccione «Open» (V1) o «Raise» (V2): la Form Wash saca el soporte y la cesta del recipiente [oficial]",
     "Lavado con plataforma: raspe la resina líquida sobrante de vuelta al tanque, alinee el borde superior de la plataforma con los brazos del soporte e insértela por completo [oficial]",
     "Lavado de piezas sueltas: sepárelas de la plataforma y colóquelas en la cesta; nunca lave piezas sueltas en el recipiente sin la cesta [oficial]",
     "Ajuste el tiempo con la perilla según la resina y seleccione «Start»; verifique que la tapa exterior cierre por completo [oficial]",
     "Al terminar, el soporte y la cesta suben solos y el solvente que gotea sobre la tapa interior vuelve al recipiente [oficial]",
     "Revise cavidades y canales: las piezas lavadas sobre la plataforma pueden requerir un enjuague adicional; repita el ciclo si hace falta [oficial]",
     "Separe las piezas con la herramienta de extracción, la espátula o los alicates de corte, y séquelas por completo antes de la Form Cure [oficial]",
     "Después del lavado, consulte «# Washes» para decidir si el solvente debe cambiarse [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Lavar piezas sueltas sin la cesta daña las piezas, genera ruido y puede interferir con la agitación o dañar componentes internos de la Form Wash [oficial]"
     },
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Tenga cuidado con objetos afilados y superficies resbaladizas al retirar piezas mojadas. Revise geometrías cóncavas o huecas que retengan solvente para evitar derrames [oficial]"
     }
    ],
    "guias": [
     "usar-form-wash",
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-Form-Wash/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/"
    ],
    "fotos": [
     "C17-06"
    ]
   },
   {
    "id": "17.6",
    "t": "Lavado por etapas y lavado manual con el Finish Kit",
    "p": "El lavado en varias etapas prolonga la vida del solvente y deja superficies menos pegajosas. El Finish Kit de la Form 4 permite lavar a mano con dos cubetas cuando no hay Form Wash disponible.",
    "items": [
     "Finish Kit de la Form 4: llene parcialmente las dos cubetas de enjuague con solvente; si usa TPM, llene una con TPM y la otra con agua [oficial]",
     "Use la cesta de enjuague para pasar las piezas de una cubeta a otra; la cesta puede apoyarse en el borde de la cubeta para escurrir [oficial]",
     "Primera etapa: un enjuague preliminar con poco solvente retira la mayor parte de la resina y mantiene más limpio el solvente del baño final [oficial]",
     "Si las piezas siguen pegajosas tras lavar en IPA, vuelva a lavarlas en IPA limpio de inmediato para que la resina residual no cure con la luz ambiente [oficial]",
     "Con TPM: deje escurrir bien las piezas y haga el segundo lavado con agua o IPA limpio; el IPA ayuda a eliminar la textura cerosa [oficial]",
     "Botella de enjuague: manténgala con solvente limpio para enjuagar superficies, detalles de difícil acceso y canales internos [oficial]",
     "Al circular el solvente a mano, puede ser necesario aumentar el tiempo recomendado de la tabla de lavado [oficial]",
     "Cierre las tapas de las cubetas cuando no las use para reducir la evaporación; también mida la concentración de resina con hidrómetro [oficial]",
     "Procedimiento detallado de agitación manual del artículo SLA basic finishing steps: no está entre las fuentes descargadas [verificar]"
    ],
    "guias": [
     "configurar-finish-kit"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
     "https://formlabs.com/global/support/Replacing-IPA/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "17.7",
    "t": "Saturación del solvente y cambio",
    "p": "Con el tiempo el solvente acumula resina disuelta y pierde eficacia. Formlabs indica medir la concentración con un hidrómetro adecuado al solvente y cambiarlo al alcanzar los límites oficiales.",
    "items": [
     "Calibre el hidrómetro incluido solo en IPA limpio de 90 % o más: déjelo flotar, deslice la junta tórica por el vástago hasta alinearla con las alas cortas del flotador y déjela en esa posición [oficial]",
     "Cambie el IPA cuando la concentración de resina llegue al 10 % o cuando la junta tórica del hidrómetro calibrado suba por encima de las alas altas [oficial]",
     "TPM: el hidrómetro incluido no sirve; use uno de 0,962–1,000 de gravedad específica y cambie el TPM al 30–32 % de resina o por encima de 1,000 [oficial]",
     "Resin Washing Solution: use un hidrómetro de 0,900–1,000; la solución nueva mide 0,94 y deja de ser eficaz como lavado final por encima de 0,975 [oficial]",
     "Señal visual: si queda una película fina de resina en las piezas tras lavar con TPM o con Resin Washing Solution, el solvente está saturado y debe cambiarse [oficial]",
     "El TPM disuelve unas tres veces más resina que el IPA y Resin Washing Solution unas dos veces más antes de perder eficacia [oficial]",
     "Cambio en la V2: «Raise», retire el recipiente y la tapa interior, trasvase el solvente usado a un recipiente químicamente resistente, enjuague opcionalmente con IPA o agua, rellene y reinstale [oficial]",
     "Al reinstalar el recipiente de la V2, la tapa interior debe quedar debajo de las pestañas de la base de la tapa exterior; si queda encima, el elevador se atasca [oficial]",
     "Anote en la bitácora la fecha, el solvente, la lectura del hidrómetro y el valor de «# Washes» en cada cambio [ACP]"
    ],
    "tabla": {
     "cab": [
      "Solvente",
      "Hidrómetro",
      "Valor de solvente nuevo",
      "Cambiar cuando"
     ],
     "filas": [
      [
       "IPA",
       "El incluido con la Form Wash, calibrado en IPA limpio",
       "Junta tórica alineada con las alas cortas",
       "10 % de resina o junta tórica por encima de las alas altas"
      ],
      [
       "TPM",
       "Gravedad específica 0,962–1,000 (no incluido)",
       "No indicado",
       "30–32 % de resina o gravedad específica superior a 1,000"
      ],
      [
       "Resin Washing Solution",
       "Gravedad específica 0,900–1,000 (no incluido)",
       "0,94",
       "Gravedad específica superior a 0,975"
      ]
     ],
     "nota": "Replacing wash solvent, Washing prints with TPM y Formlabs Resin Washing Solution. La Form Wash L mide la saturación con su monitor de solvente."
    },
    "guias": [
     "cambiar-solvente"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-IPA/",
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Wash-V2/",
     "https://formlabs.com/global/support/Washing-prints-with-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
    ],
    "fotos": [
     "C17-07",
     "C17-08",
     "C17-09"
    ]
   },
   {
    "id": "17.8",
    "t": "Piezas huecas, cóncavas, grandes y canales internos",
    "p": "Los huecos, concavidades, cámaras y canales internos retienen solvente, aire o resina sin curar. Inspeccione cada pieza antes de elegir el método de lavado.",
    "items": [
     "Piezas huecas: deben diseñarse con orificios de drenaje; al sacarlas, deje que el solvente drene dentro del recipiente antes de llevarlas a otra superficie [oficial]",
     "Canales estrechos (mili y microfluídica): enjuáguelos con una jeringa con IPA limpio; Formlabs recomienda IPA y no TPM para estos canales [oficial]",
     "Procedimiento oficial para canales: jeringa con IPA, lavado de 10 min en IPA limpio con las piezas en la plataforma, nueva jeringa, otros 10 min ya separadas y, al final, aire con jeringa vacía o aire comprimido [oficial]",
     "Haga pasar al menos 50 mL de IPA por canales de menos de 1 mm de diámetro; mantenga las piezas en la plataforma durante el primer lavado para limitar la exposición a la luz, que puede sellar los canales [oficial]",
     "Superficies cóncavas lavadas sobre la plataforma: pueden atrapar resina y solvente; sepárelas y lávelas en la cesta o haga un segundo ciclo tras separarlas [oficial]",
     "Piezas largas que sobresalen de la cesta pueden desplazar la tapa interior; revise el recorrido de la cesta y de la tapa [oficial]",
     "Piezas muy pequeñas pueden atravesar la cesta y bloquear el impulsor; piezas grandes pueden desbordar el recipiente [oficial]",
     "Para un baño con alta concentración de resina, añada 5 minutos al tiempo de lavado [oficial]"
    ],
    "guias": [
     "piezas-huecas",
     "usar-form-wash"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Cleaning-Internal-Cavities-and-Channels/"
    ],
    "fotos": [
     "G-usar-form-wash-10"
    ]
   },
   {
    "id": "17.9",
    "t": "No sobrelavar y errores frecuentes",
    "p": "Lavar más tiempo del indicado no mejora la pieza: algunos materiales absorben solvente, se hinchan o pierden calidad. Respete los máximos de la tabla oficial.",
    "items": [
     "Máximos oficiales: Durable Resin no más de 20 min en total; High Temp Resin no más de 6 min; Elastic 50A V1 no más de 20 min; Permanent Crown y Temporary CB no más de 3 min en IPA; Draft Resin no más del tiempo recomendado [oficial]",
     "Las paredes delgadas y los alambres finos absorben IPA, se debilitan y pueden deformarse: minimice el tiempo de inmersión [oficial]",
     "Pegajosidad tras lavar: con más de 5 % de resina en el IPA (Draft, Tough 2000 V1/V1.1) o más de 10 % (Durable) aparece pegajosidad; use solvente limpio [oficial]",
     "Transferencia de color: lavar resinas oscuras y claras en el mismo recipiente puede transferir color; mantenga recipientes separados por tipo o color [oficial]",
     "Use recipientes dedicados para Rigid 4000 y Rigid 10K (partículas de vidrio), Ceramic y Alumina 4N (partículas cerámicas), ESD, Castable y resinas biocompatibles [oficial]",
     "Error «Motors Jammed» (V2) o «MOTOR JAMMED» (V1): la tapa interior no está bien asentada; desconecte, suba el elevador a mano, vuelva a colocar el recipiente con la tapa interior a ras [oficial]",
     "Ruidos del impulsor: suelen deberse a un recipiente mal alineado; deslícelo suavemente hacia delante. Si persiste, el impulsor puede requerir reemplazo [oficial]",
     "Óxido en la placa de elevación de la V2: no llene con agua y prefiera IPA de mayor pureza; la placa oxidada se reemplaza [oficial]",
     "Junta de la tapa exterior fuera de lugar: impide cerrar la tapa; vuelva a colocarla o reemplace el conjunto de tapa si está dañado [oficial]"
    ],
    "guias": [
     "usar-form-wash",
     "cambiar-solvente"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/",
     "https://formlabs.com/global/support/troubleshooting-the-form-wash-v1/"
    ],
    "fotos": [
     "C17-10",
     "C17-11"
    ]
   },
   {
    "id": "17.10",
    "t": "Residuos, derrames y reciclaje de solvente",
    "p": "El solvente usado contiene resina sin polimerizar y fotoiniciador. Su eliminación depende de la normativa local y del procedimiento institucional de residuos peligrosos.",
    "items": [
     "Nunca vierta resina líquida o parcialmente curada, ni solvente con resina disuelta, en desagües, fregaderos, suelo ni basura doméstica [oficial]",
     "Almacene el solvente usado en un recipiente químicamente resistente, cerrado y etiquetado, designado para resina sin polimerizar y solvente [oficial]",
     "Informe al gestor de residuos que el envase contiene IPA, TPM o Resin Washing Solution con pequeñas cantidades de monómeros y oligómeros metacrilados y trazas de fotoiniciador; tenga a mano la SDS de la resina [oficial]",
     "Derrame de IPA: peligro inmediato de incendio; póngase guantes de nitrilo, cancele el lavado, desconecte el equipo, absorba con papel, limpie el resto con papel húmedo y deseche todo como residuo peligroso [oficial]",
     "Derrame de TPM o de Resin Washing Solution: no presenta riesgo inmediato de incendio, pero deja un residuo aceitoso resbaladizo que no se seca solo; absorba y limpie con papel húmedo [oficial]",
     "Si el solvente cae sobre la pantalla o la perilla, limpie e inspeccione el equipo; si hay daños, documente con fotos y contacte a Formlabs o al distribuidor autorizado [oficial]",
     "Reciclaje: Formlabs menciona sistemas comerciales de reciclaje por destilación para grandes volúmenes; no destile IPA con medios caseros [oficial]",
     "Kit de derrames para solventes inflamables, delantal, gafas y cubrecalzado en un lugar conocido y accesible [oficial]",
     "Gestor autorizado y procedimiento institucional de residuos peligrosos: definir con el área ambiental de la ACP [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No vierta solventes contaminados al desagüe ni al suelo. La SDS de Resin Washing Solution indica evitar que llegue a desagües, alcantarillas y cursos de agua [SDS]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Tripropylene-glycol-monomethyl-ether-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://formlabs.com/global/support/Cleaning-a-solvent-spill/",
     "https://formlabs.com/global/support/What-are-my-options-for-recycling-used-solvent/",
     "https://formlabs.com/global/support/Replacing-IPA/"
    ],
    "fotos": [
     "HER-05"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "17.10",
    "m": "lavado-curado"
   }
  ]
 },
 {
  "n": 18,
  "id": "secado",
  "icon": "wind",
  "nivel": "Operador capacitado",
  "titulo": "Secado de piezas",
  "resumen": "Por qué las piezas deben estar completamente secas entre el lavado y el poscurado, cómo secarlas según el solvente usado y qué riesgos implica introducir piezas húmedas en la Form Cure.",
  "secciones": [
   {
    "id": "18.1",
    "t": "Importancia del secado antes del poscurado",
    "p": "Formlabs exige que las piezas estén completamente secas antes de entrar en la Form Cure o en la Fast Cure, se hayan lavado con IPA, TPM, Resin Washing Solution o agua.",
    "items": [
     "La Form Cure no ventila el aire durante el ciclo: el solvente que se evapora de la pieza se condensa en el calentador, el ventilador y las superficies internas [oficial]",
     "La condensación puede enturbiar las superficies reflectantes del equipo [oficial]",
     "Curar piezas con solvente y resina disuelta puede curar el solvente dentro de la pieza, impedir que gane resistencia y alterar sus propiedades [oficial]",
     "Piezas húmedas con Resin Washing Solution: en la Form Cure V1 la película reflectante se empaña; en la Form Cure V2 la película interior de la puerta forma burbujas y se despega [oficial]",
     "No opere la Form Cure con resina sin curar, resina parcialmente curada o solventes sobre la plataforma giratoria [oficial]",
     "Piezas mal secadas también aparecen como pegajosas o débiles tras el poscurado [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Poscurar piezas mojadas con Resin Washing Solution daña el equipo de curado [oficial]"
     }
    ],
    "guias": [
     "secar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Washing-prints-with-TPM/",
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://formlabs.com/global/support/Cure-chamber-door-film-peeling-Form-Cure-V2-and-Form-Cure-L-V2/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "C18-01"
    ]
   },
   {
    "id": "18.2",
    "t": "Secado tras lavar con IPA",
    "p": "El IPA es volátil y se evapora de la superficie, pero requiere tiempo y ventilación.",
    "items": [
     "Deje secar las piezas lavadas en IPA al menos 30 minutos para que el solvente se evapore por completo de la superficie; asegure ventilación adecuada [oficial]",
     "Tough 1000 Resin: Formlabs recomienda secar al aire al menos 30 minutos antes de manipular o poscurar [oficial]",
     "Tough 2000 Resin V2: secar al aire al menos 10 minutos antes de manipular o poscurar [oficial]",
     "Silicone 40A Resin (guía de sonicación): secar al aire al menos 30 minutos antes del poscurado [oficial]",
     "Tough 1500 V1/V1.1 para contacto con la piel: las condiciones ambientales y el diseño (paredes gruesas o zonas donde se acumula IPA) pueden requerir más tiempo de secado [oficial]",
     "El aire forzado, como un ventilador o aire comprimido limpio, puede acelerar el secado [oficial]",
     "Seque en un área ventilada designada, lejos de fuentes de ignición, mientras el IPA se evapora [ACP]"
    ],
    "guias": [
     "secar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-Form-Wash/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
     "https://formlabs.com/global/support/Silicone-40A-IPA-Sonication-wash-guide/",
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "G-secar-piezas-03"
    ]
   },
   {
    "id": "18.3",
    "t": "Secado tras lavar con TPM",
    "p": "El TPM casi no se evapora, por lo que no basta con dejarlo secar: debe retirarse con un enjuague.",
    "items": [
     "Deje escurrir bien las piezas y luego enjuáguelas en agua o IPA hasta disolver todo el TPM restante [oficial]",
     "Para un enjuague con agua más eficaz, añada una pequeña cantidad de jabón lavavajillas: menos de 2,5 mL (una cucharadita) por cubeta de enjuague [oficial]",
     "Deje secar las piezas al aire; algunas resinas, como Clear Resin o Tough 2000 Resin, salen turbias del agua y recuperan su aspecto al secarse [oficial]",
     "La superficie puede sentirse cerosa hasta que la pieza esté completamente seca; en algunas resinas la cerosidad dura hasta una semana si no se poscuran [oficial]",
     "Las piezas lavadas en TPM se sienten iguales a las lavadas en IPA una vez poscuradas [oficial]",
     "Si la plataforma también se lavó en TPM, lávela con agua jabonosa, enjuáguela con agua limpia y séquela antes de reutilizarla [oficial]"
    ],
    "guias": [
     "secar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Washing-prints-with-TPM/",
     "https://formlabs.com/global/support/Using-Form-Wash/"
    ],
    "fotos": [
     "G-secar-piezas-03"
    ]
   },
   {
    "id": "18.4",
    "t": "Secado tras lavar con Resin Washing Solution",
    "p": "Resin Washing Solution evapora muy lentamente y debe enjuagarse con agua o IPA dentro de un plazo máximo.",
    "items": [
     "Al terminar el ciclo, pase las piezas a un recipiente con agua y déjelas en remojo 30–60 segundos; no requiere agitación [oficial]",
     "Enjuague las piezas antes de que pasen ocho horas desde el lavado: si permanecen mojadas con la solución pueden hincharse y perder exactitud y rendimiento mecánico [oficial]",
     "Secado al aire: 4–6 horas; con aire comprimido: 30–60 segundos; con ventilador: 30–120 minutos [oficial]",
     "Puede usarse IPA en lugar de agua para el enjuague y obtener un secado más rápido [oficial]",
     "El recipiente de enjuague debe permitir sumergir las piezas por completo y tener tapa; cambie el agua con regularidad y deséchela según la normativa local [oficial]",
     "Las piezas recuperan su aspecto normal al secarse [oficial]"
    ],
    "guias": [
     "secar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/"
    ],
    "fotos": [
     "C18-02"
    ]
   },
   {
    "id": "18.5",
    "t": "Secado de cavidades y canales internos",
    "p": "El solvente atrapado en huecos y canales no se evapora con facilidad y puede curarse dentro de la pieza.",
    "items": [
     "Revise superficies y espacios interiores en busca de solvente atrapado antes del poscurado [oficial]",
     "Use aire comprimido limpio para vaciar canales internos antes del secado [oficial]",
     "En canales estrechos, empuje aire con una jeringa vacía hasta que el canal se vea despejado y sin IPA, o use aire comprimido [oficial]",
     "Castable Wax: use aire comprimido para retirar por completo el solvente de canales internos y huecos; Castable y Castable Wax deben estar libres de solvente antes de curar y fundir [oficial]",
     "Piezas huecas: deje drenar el solvente por los orificios de drenaje antes de retirarlas [oficial]",
     "Flame Retardant Resin: las cavidades negativas pequeñas son difíciles de limpiar; considere aire a presión [oficial]",
     "Use gafas de seguridad al aplicar aire comprimido y dirija el chorro lejos de las personas [ACP]"
    ],
    "guias": [
     "secar-piezas",
     "piezas-huecas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-Form-Wash/",
     "https://formlabs.com/global/support/Cleaning-Internal-Cavities-and-Channels/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
     "https://formlabs.com/global/support/Washing-Prints/"
    ],
    "fotos": [
     "G-secar-piezas-03"
    ]
   },
   {
    "id": "18.6",
    "t": "Inspección, residuos y métodos de secado no permitidos",
    "p": "Antes de pasar a la Form Cure, verifique que la pieza esté seca y limpia. El secado debe hacerse sin fuentes de calor incompatibles con solventes inflamables.",
    "items": [
     "Superficie pegajosa tras secar: indica resina diluida que quedó tras evaporarse el IPA; relave en IPA limpio [oficial]",
     "Película fina de resina tras lavar con TPM o Resin Washing Solution: el solvente está saturado [oficial]",
     "Textura cerosa: es normal con TPM en varias resinas hasta el poscurado; no confundir con resina sin lavar [oficial]",
     "Aspecto turbio tras el enjuague con agua: normal en Clear Resin o Tough 2000 Resin; desaparece al secar [oficial]",
     "No use secadores de pelo, hornos domésticos, pistolas de calor ni otras fuentes de calor para secar piezas con solvente: el IPA tiene un punto de inflamación de 12 °C [ACP]",
     "Métodos de secado admitidos por Formlabs: aire ambiente con ventilación, ventilador o aire comprimido limpio [oficial]",
     "Use guantes al manipular piezas aún húmedas con solvente o resina [oficial]"
    ],
    "tabla": {
     "cab": [
      "Solvente de lavado",
      "Paso antes de secar",
      "Tiempo de secado indicado"
     ],
     "filas": [
      [
       "IPA",
       "Ninguno (dejar evaporar con ventilación)",
       "Al menos 30 min; algunos materiales indican mínimos propios en la tabla de lavado"
      ],
      [
       "TPM",
       "Escurrir y enjuagar en agua o IPA hasta disolver el TPM",
       "Secado al aire; tiempo no indicado [verificar]"
      ],
      [
       "Resin Washing Solution",
       "Remojo en agua 30–60 s (o IPA) antes de 8 h",
       "4–6 h al aire; 30–60 s con aire comprimido; 30–120 min con ventilador"
      ]
     ],
     "nota": "Using the Form Wash, Washing prints with TPM y Formlabs Resin Washing Solution. Los tiempos dependen de la geometría y del ambiente."
    },
    "guias": [
     "secar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Washing-prints-with-TPM/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://formlabs.com/global/support/Choosing-the-right-wash-solvent/",
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "G-secar-piezas-03"
    ]
   }
  ]
 },
 {
  "n": 19,
  "id": "form-cure",
  "icon": "sun",
  "nivel": "Operador capacitado",
  "titulo": "Form Cure y poscurado",
  "resumen": "Función del poscurado con luz de 405 nm y calor, diferencias entre la Form Cure de 1.ª y 2.ª generación, procedimiento de uso, materiales con condiciones especiales y diagnóstico de curado insuficiente. Los parámetros por material se consultan en la tabla oficial de lavado y curado; no existe un tiempo ni una temperatura universal.",
  "secciones": [
   {
    "id": "19.1",
    "t": "Por qué se realiza el poscurado",
    "p": "La impresión deja la resina en estado «verde»: algunas conexiones del polímero aún no han reaccionado. La luz y el calor adicionales completan la estructura.",
    "items": [
     "El poscurado con luz y calor fortalece la estructura del polímero y mejora la resistencia, la rigidez y la resistencia a la temperatura [oficial]",
     "El aumento de enlaces contrae ligeramente el material; los ajustes de impresión de cada resina ya compensan la contracción esperada en impresión y poscurado [oficial]",
     "La luz sola solo cura la superficie: el calor es necesario para alcanzar las propiedades mecánicas óptimas [oficial]",
     "Algunas resinas funcionales requieren poscurado para lograr sus propiedades óptimas; las resinas estándar no lo requieren [oficial]",
     "Formlabs define los ajustes ensayando probetas de tracción según normas ASTM y midiendo el cambio del módulo de tracción con distintos tiempos y temperaturas [oficial]",
     "Una temperatura más alta acelera el poscurado, pero puede deformar algunos materiales según la geometría; otros sistemas de curado producen propiedades distintas [oficial]",
     "Ejemplo Grey Resin V5 (Form 4, 100 µm): la resistencia a la tracción pasa de 46 MPa en verde a 54 MPa con 5 min a temperatura ambiente y a 62 MPa con 15 min a 60 °C [TDS]"
    ],
    "tabla": {
     "cab": [
      "Propiedad (Grey Resin V5)",
      "Verde",
      "Poscurado 5 min a temperatura ambiente",
      "Poscurado 15 min a 60 °C"
     ],
     "filas": [
      [
       "Resistencia a la tracción",
       "46 MPa",
       "54 MPa",
       "62 MPa"
      ],
      [
       "Módulo de tracción",
       "2200 MPa",
       "2500 MPa",
       "2675 MPa"
      ],
      [
       "Alargamiento a la rotura",
       "22 %",
       "15 %",
       "13 %"
      ],
      [
       "Resistencia a la flexión",
       "82 MPa",
       "91 MPa",
       "103 MPa"
      ],
      [
       "Módulo de flexión",
       "2000 MPa",
       "2450 MPa",
       "2750 MPa"
      ],
      [
       "Izod con entalla",
       "36 J/m",
       "34 J/m",
       "32 J/m"
      ]
     ],
     "nota": "TDS Grey Resin V5 (ENUS-Grey-Resin-V5-TDS): piezas impresas en Form 4 a 100 µm, lavadas 5 min en Form Wash con IPA ≥99 % y poscuradas en una Form Cure. Las propiedades varían con la geometría, la orientación y los ajustes."
    },
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Introduction-to-Post-Curing-Prints/",
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/What-post-processing-is-required/"
    ],
    "fotos": [
     "HER-06"
    ]
   },
   {
    "id": "19.2",
    "t": "Modelos de equipo de curado",
    "p": "Cada equipo tiene su propia tabla de tiempos y temperaturas. No mezcle parámetros de un modelo con otro.",
    "items": [
     "Form Cure (1.ª generación, V1): calentador de 100 W que lleva la cámara hasta 80 °C, matriz de 13 LED de 405 nm, tapa de doble pared y fuente de 24 V, 6 A [oficial]",
     "Form Cure (2.ª generación, V2): dos calentadores de 450 W que llevan la cámara hasta 100 °C y tres matrices con 48 LED de 405 nm en total [oficial]",
     "Form Cure V2: puerta de doble pared con ventana naranja que bloquea la luz de curado y plataforma giratoria de vidrio [oficial]",
     "Ambos modelos giran las piezas y las exponen a la luz desde todas las direcciones, incluso por debajo de la plataforma giratoria [oficial]",
     "Form Cure L y Form Cure L V2: equipos de gran formato con tablas propias de tiempos y temperaturas, no incluidas en este manual [oficial]",
     "Formlabs Fast Cure: accesorio con tabla de tiempos e intensidad LED propia (artículo Fast Cure time settings) [opcional]",
     "Modelo de Form Cure instalado en la institución: confirmar en el equipo [verificar]"
    ],
    "tabla": {
     "cab": [
      "Característica",
      "Form Cure (1.ª gen., V1)",
      "Form Cure (2.ª gen., V2)"
     ],
     "filas": [
      [
       "Calentamiento",
       "100 W, hasta 80 °C",
       "2 × 450 W, hasta 100 °C"
      ],
      [
       "LED de 405 nm",
       "13",
       "48 en tres matrices"
      ],
      [
       "Diámetro de la plataforma giratoria",
       "19,3 cm (dato del artículo de buenas prácticas para la Form Cure)",
       "19,3 cm (dato del artículo de buenas prácticas para la Form Cure)"
      ],
      [
       "Altura máxima de pieza",
       "18,5 cm",
       "18,5 cm"
      ],
      [
       "Dimensiones y peso",
       "26,2 × 26,2 × 34,0 cm; 5,6 kg",
       "33,7 × 35,6 × 40,4 cm; 12,1 kg"
      ],
      [
       "Contador de uso",
       "«Total LED Time» (mantener pulsada la perilla)",
       "«Settings › System › Statistics»"
      ]
     ],
     "nota": "El artículo de buenas prácticas indica el diámetro y la altura para «la Form Cure» sin distinguir generación [verificar]."
    },
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-Cure-Overview-and-Set-Up/",
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Using-Form-Cure/",
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/"
    ],
    "fotos": [
     "C19-01",
     "C19-02"
    ]
   },
   {
    "id": "19.3",
    "t": "Instalación y seguridad de la Form Cure",
    "p": "La Form Cure está lista cuando la plataforma giratoria está instalada y el equipo está conectado. Cada ciclo requiere un precalentamiento.",
    "items": [
     "Opere la Form Cure en un local bien ventilado entre 18 y 28 °C, sobre una superficie limpia y nivelada [oficial]",
     "Espacio mínimo para la V2: 38,1 cm de ancho, 66,0 cm de fondo y 45,0 cm de alto; para la V1: 38,9 × 41,9 × 64 cm [oficial]",
     "Retire el envoltorio plástico, abra la puerta e inserte la plataforma giratoria sobre el soporte circular de la base de la cámara [oficial]",
     "Conecte el cable y encienda la V2 con el interruptor trasero; el puerto USB sirve para actualizar el firmware [oficial]",
     "Mantenga la Form Cure alejada de paredes y cortinas: como todo aparato con calefacción, el contacto prolongado con materiales inflamables puede causar incendio [oficial]",
     "La puerta o tapa tiene un enclavamiento que pausa el calentamiento y apaga la luz de curado al abrirse [oficial]",
     "Desconecte siempre la alimentación antes de limpiar y no use el equipo con el cable o el enchufe dañados [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Superficies calientes. La plataforma giratoria metálica y las piezas pueden estar calientes durante y después del ciclo. Deje enfriar por completo antes de tocar o limpiar [oficial]"
     }
    ],
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Form-Cure-Overview-and-Set-Up/",
     "https://formlabs.com/global/support/Safety-with-Form-Cure/"
    ],
    "fotos": [
     "C19-03",
     "C19-04"
    ]
   },
   {
    "id": "19.4",
    "t": "Controles de la Form Cure",
    "p": "Ambas generaciones se operan con una perilla: gírela para recorrer el menú y púlsela para seleccionar.",
    "items": [
     "«Start» (iniciar) activa el calentador y los LED; la luz de 405 nm empieza a curar cuando el calentador alcanza la temperatura objetivo [oficial]",
     "V2: seleccione el tipo de material y la versión; el equipo muestra el tiempo y la temperatura recomendados para esa resina [oficial]",
     "V2: «Time» (tiempo, en minutos), «Temperature» (temperatura, en °C), «1 Min Cure» (curado de un minuto), «Settings» (configuración), «Edit Time» (editar el tiempo durante el ciclo), «Pause» (pausa) y «Abort» (cancelar) [oficial]",
     "V2: abrir la puerta pausa automáticamente el ciclo; «Pause» conserva el tiempo restante y «Abort» lo cancela [oficial]",
     "V1: «Material» carga el tiempo y la temperatura recomendados; ajustar «Time» o «Temperature» a mano cambia el material a «Custom» (personalizado) [oficial]",
     "V1: desde el firmware 1.2.0 hay perfiles preestablecidos para los materiales Formlabs; los perfiles nuevos llegan con las actualizaciones de firmware [oficial]",
     "Para usar un ajuste alternativo de la tabla (por ejemplo, un poscurado completo), ajuste el tiempo y la temperatura manualmente [oficial]"
    ],
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Using-Form-Cure/",
     "https://formlabs.com/global/support/Form-Cure-Time-and-Temperature-Settings/"
    ],
    "fotos": [
     "C19-05",
     "C19-06"
    ]
   },
   {
    "id": "19.5",
    "t": "Poscurado paso a paso",
    "p": "Inserte piezas lavadas y completamente secas, deje que la Form Cure precaliente con las piezas dentro y retírelas al terminar el ciclo.",
    "items": [
     "Verifique que las piezas estén completamente secas y sin solvente atrapado en superficies ni interiores [oficial]",
     "Abra la puerta (V2) o levante la tapa (V1) y distribuya las piezas sobre la plataforma giratoria, espaciadas para que la luz y el calor lleguen a todas las zonas [oficial]",
     "Consulte el tiempo y la temperatura del material y de la versión en la tabla oficial del modelo de Form Cure que va a usar [oficial]",
     "Seleccione el material y la versión (V2) o el material o los valores manuales (V1) y pulse «Start» [oficial]",
     "Durante el precalentamiento la pantalla muestra «Preheating» con la temperatura actual y la objetivo; el temporizador comienza al alcanzar la temperatura [oficial]",
     "Al terminar, los LED y el calentador se apagan solos; abra y retire las piezas con cuidado porque pueden estar calientes [oficial]",
     "Fit Tuning y verificación dimensional: deje que la pieza se enfríe a temperatura ambiente antes de medirla [oficial]",
     "Registre el material, la versión, el ajuste, el tiempo y la temperatura aplicados en la bitácora de posprocesado [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "La pieza debe estar dentro de la Form Cure mientras se calienta. Introducirla después del precalentamiento puede causar grietas [oficial]"
     }
    ],
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Using-Form-Cure/",
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C19-07"
    ]
   },
   {
    "id": "19.6",
    "t": "Selección de tiempo y temperatura por material",
    "p": "Los parámetros dependen del material, de su versión y del modelo de Form Cure. Use la tabla oficial; si un material o equipo no figura, consulte la ficha oficial del material.",
    "items": [
     "Las tablas oficiales son distintas para la Form Cure V1 y la V2; por ejemplo, Grey Resin V5 usa «Default» 1 min sin calor o «Full cure» 5 min a 60 °C en la V2, y 5 min sin calor o 15 min a 60 °C en la V1 [oficial]",
     "Para formulaciones anteriores de una resina, use el ajuste de la versión más cercana [oficial]",
     "El sobrecurado es aceptable salvo que se indique lo contrario; aumente el tiempo en piezas gruesas y voluminosas porque tardan más en calentarse [oficial]",
     "En la V1, el ajuste «Recommended» logra propiedades cercanas a las óptimas en menos tiempo y el «Full post-cure» las óptimas; use el completo en aplicaciones funcionales [oficial]",
     "Para resinas biocompatibles, siga los pasos de las instrucciones de uso o de la Manufacturing Guide del material [oficial]",
     "Formlabs actualiza periódicamente los ajustes; revise la versión vigente al usar una resina nueva o una formulación revisada [oficial]",
     "Consulte la tabla interactiva de lavado y curado de este manual (datos de wash_cure.json) para ver solo los parámetros oficiales aplicables [ACP]"
    ],
    "tabla": {
     "cab": [
      "Material",
      "Form Cure (2.ª gen.)",
      "Form Cure (1.ª gen.)"
     ],
     "filas": [
      [
       "Grey, Black, White, Clear Resin V5",
       "Default: 1 min, sin calor · Full cure: 5 min, 60 °C",
       "Default: 5 min, sin calor · Enhanced mechanical properties: 15 min, 60 °C"
      ],
      [
       "Tough 2000 Resin V2",
       "Low warp: 12 min, 40 °C · Default: 12 min, 70 °C",
       "Recommended: 60 min, 70 °C"
      ],
      [
       "Rigid 4000 Resin",
       "Default: 6 min, 80 °C",
       "Full post-cure: 15 min, 80 °C"
      ],
      [
       "Precision Model Resin",
       "Default: 1 min, sin calor",
       "Full post-cure: 5 min, 35 °C"
      ],
      [
       "Flame Retardant Resin",
       "Default: 5 min de precalentamiento / 10 min de poscurado, 100 °C",
       "Better toughness: 60 min, 70 °C · Better HDT: 120 min, 80 °C"
      ]
     ],
     "nota": "Extracto de Form Cure V2 time and temperature settings y Form Cure V1 time and temperature settings. La tabla completa por material está en wash_cure.json."
    },
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/",
     "https://formlabs.com/global/support/Form-Cure-Time-and-Temperature-Settings/"
    ],
    "fotos": [
     "C19-01"
    ]
   },
   {
    "id": "19.7",
    "t": "Colocación según tamaño y geometría",
    "p": "Formlabs recomienda adaptar el poscurado a piezas grandes, largas, gruesas, con soportes densos o con elementos delgados.",
    "items": [
     "Diámetro de la plataforma giratoria de la Form Cure: 19,3 cm; altura máxima de pieza: 18,5 cm [oficial]",
     "La mayoría de las piezas deben poscurarse antes de retirar los soportes para conservar su forma y evitar deformaciones [oficial]",
     "Soportes densos: pueden bloquear la luz; retírelos solo lo necesario para que la luz llegue a todas las superficies y déjelos siempre que sea posible para evitar deformaciones [oficial]",
     "Piezas grandes o gruesas: pueden requerir más tiempo o temperatura porque el calor tarda en penetrar; deje tiempo extra para que el equipo alcance la temperatura objetivo [oficial]",
     "Elementos delgados: pueden deformarse si están mal soportados o expuestos de forma desigual; en piezas planas tipo lámina, apoyarlas directamente en la plataforma giratoria puede dar el mejor soporte [oficial]",
     "Piezas pesadas sin soporte suficiente pueden combarse durante el poscurado; los tiempos largos y los materiales blandos son más propensos [oficial]",
     "Las piezas largas o altas pueden requerir arreglos especiales para mantenerse en pie sobre la plataforma giratoria sin soportes [oficial]"
    ],
    "guias": [
     "usar-form-cure",
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
    ],
    "fotos": [
     "S19-01"
    ]
   },
   {
    "id": "19.8",
    "t": "Materiales que requieren condiciones especiales",
    "p": "Algunos materiales exigen inmersión en agua, precalentamiento, curado térmico adicional o no requieren poscurado. Verifique siempre la fila exacta del material en la tabla oficial.",
    "items": [
     "Flexible 50A Resin: poscure las piezas secas sumergidas por completo en agua a temperatura ambiente, en un vaso de vidrio u otro recipiente transparente a UV [oficial]",
     "Flexible 80A Resin V2: dos ciclos; el ciclo 1 sumergido en agua sin calor y el ciclo 2 a 80 °C en la V2 (o 70 °C en la V1) [oficial]",
     "Silicone 40A Resin: en la Form Cure V1, poscurado sumergido en agua (45 min a 60 °C); en la V2, 10 min a 60 °C [oficial]",
     "High Temp Resin V2 y Rigid 10K Resin: disponen de opciones de poscurado térmico (por ejemplo, 180 min a 160 °C para High Temp V2); elija según la TDS y la aplicación [oficial]",
     "Flame Retardant Resin y Rigid 10K Resin en la V2 incluyen un precalentamiento previo al poscurado (5 min y 3 min, respectivamente) [oficial]",
     "Castable Wax, Castable Wax 40, Ceramic y Alumina 4N no requieren poscurado; déjelas secar por completo antes de cocer o fundir [oficial]",
     "Castable Wax 40 Resin no debe poscurarse por encima de la temperatura ambiente: el calor puede fundir la cera sólida y dejar piezas pegajosas [oficial]",
     "Color Resin V5: poscurar más de lo recomendado causa amarilleo; si hay varios ajustes, use el más corto para la mejor exactitud de color [oficial]",
     "PU Rigid 650 y 1000: la tabla remite a sus artículos de uso; no están entre las fuentes descargadas [verificar]"
    ],
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/",
     "https://formlabs.com/global/support/Form-Cure-Time-and-Temperature-Settings/",
     "https://formlabs.com/global/support/Using-Castable-Wax-40-Resin/",
     "https://formlabs.com/global/support/Using-Color-Resin/"
    ],
    "fotos": [
     "HER-06"
    ]
   },
   {
    "id": "19.9",
    "t": "Curado insuficiente o inadecuado y diagnóstico",
    "p": "Las piezas pegajosas, débiles, agrietadas, deformadas o decoloradas suelen relacionarse con el secado, el solvente, los parámetros o el estado del equipo.",
    "items": [
     "Piezas pegajosas o débiles tras el poscurado: verifique que estén completamente secas, que el TPM o la Resin Washing Solution se hayan enjuagado con agua y que el solvente no esté saturado [oficial]",
     "Si siguen pegajosas o débiles estando limpias y secas, los LED de la Form Cure V2 pueden requerir reemplazo; los módulos están clasificados para 660 horas de uso con degradación gradual posterior [oficial]",
     "Consulte las horas de uso de LED en «Settings › System › Statistics» (V2) o manteniendo pulsada la perilla hasta ver «Total LED Time» (V1) [oficial]",
     "Grietas: pueden aparecer si la pieza se introduce después del precalentamiento [oficial]",
     "Deformación: temperaturas más altas pueden deformar algunos materiales; las piezas delgadas o mal soportadas también pueden deformarse [oficial]",
     "Plataforma giratoria que no gira: revise que no haya residuos que la bloqueen y no la sobrecargue; el reemplazo del motor es una reparación [tecnico]",
     "Errores de la V2: 200/201 sensor de temperatura; 202 sobretemperatura de LED (revisar ventilador, entradas de aire y disipadores); 203 sobretemperatura de la cámara (desconectar y dejar enfriar); 204/205 temperatura por debajo del punto de consigna [oficial]",
     "Calentamiento lento o insuficiente: puede deberse al fusible o a los calentadores; su revisión y sustitución corresponde a personal autorizado [tecnico]",
     "Película de la puerta de la V2 con burbujas o desprendida: causada por curar piezas con Resin Washing Solution; solo es un problema de seguridad si partes de la ventana quedan transparentes en lugar de naranjas [oficial]"
    ],
    "guias": [
     "usar-form-cure",
     "secar-piezas",
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Using-Form-Cure/",
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Introduction-to-Post-Curing-Prints/",
     "https://formlabs.com/global/support/Cure-chamber-door-film-peeling-Form-Cure-V2-and-Form-Cure-L-V2/"
    ],
    "fotos": [
     "S19-02"
    ]
   },
   {
    "id": "19.10",
    "t": "Formlabs Fast Cure (accesorio opcional)",
    "p": "La Fast Cure es un accesorio de poscurado con pantalla táctil, perfiles preestablecidos y tabla propia de tiempos e intensidad LED. Úsela solo si la institución la adquiere.",
    "items": [
     "Contenido: unidad Fast Cure, cable de alimentación y dos bandejas para la plataforma giratoria [opcional]",
     "Coloque las piezas en la bandeja dejando espacio entre ellas, alinee los orificios de la bandeja con los salientes de la plataforma giratoria y cierre la puerta [oficial]",
     "Seleccione un perfil preestablecido en la pantalla de inicio y pulse «Start»; si el perfil lo indica, voltee las piezas a mitad del ciclo y pulse «Resume» (reanudar) [oficial]",
     "Al terminar, el estado «Cooling» (enfriamiento) aparece 10 minutos; Formlabs recomienda dejar enfriar 10 minutos entre ciclos [oficial]",
     "Puede guardar hasta nueve perfiles personalizados con tiempo, intensidad LED y volteo de piezas mediante «Create Custom Preset» [oficial]",
     "Las piezas deben estar completamente secas; no use la Fast Cure con resina sin curar o solventes sobre la plataforma o la bandeja [oficial]",
     "Los tiempos de la Fast Cure están en el artículo Fast Cure time settings; no use los tiempos de la Form Cure en la Fast Cure ni a la inversa [oficial]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La cámara de la Fast Cure puede alcanzar 160 °C tras un uso prolongado a alta intensidad LED. Use guantes con aislamiento térmico para retirar bandejas o piezas calientes [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-the-Formlabs-Fast-Cure/",
     "https://formlabs.com/global/support/Fast-Cure-time-settings/"
    ],
    "fotos": [
     "C19-08",
     "C19-09"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "19.6",
    "m": "lavado-curado"
   },
   {
    "sec": "19.10",
    "m": "checklist:lavado-curado"
   }
  ]
 },
 {
  "n": 20,
  "id": "acabado",
  "icon": "tool",
  "nivel": "Operador capacitado",
  "titulo": "Retiro de soportes y acabado final",
  "resumen": "Uso del Finish Kit de la Form 4 para separar piezas de la plataforma, momento adecuado para retirar soportes, técnicas de corte, lijado, pulido de transparentes, imprimación, pintura e inspección final, con las precauciones ante herramientas cortantes y polvo.",
  "secciones": [
   {
    "id": "20.1",
    "t": "Herramientas del Finish Kit de la Form 4",
    "p": "El Finish Kit incluye los insumos básicos para retirar la pieza de la plataforma, enjuagarla y quitar los soportes.",
    "items": [
     "Cubetas de enjuague (2) con tapa a presión, cesta de enjuague y botella de enjuague para solvente limpio [oficial]",
     "Espátula plástica para el tanque: para inspeccionar y limpiar el tanque de resina de la Form 4 [oficial]",
     "Espátula metálica: para retirar piezas de la plataforma; no la use para inspeccionar el tanque de la Form 4 [oficial]",
     "Plantilla (jig): sujeta la plataforma mientras se retiran las piezas; se fija al borde de la mesa con abrazaderas de tornillo [oficial]",
     "Alicates de corte al ras (flush cutters): para retirar soportes con cuidado [oficial]",
     "Guantes de nitrilo desechables y paños de microfibra sin pelusa para los componentes ópticos de la impresora [oficial]",
     "Herramientas de acabado adicionales de Formlabs: lijadora tipo lápiz, herramienta rotativa con puntas y discos de pulido, cuchilla de modelismo, botella pulverizadora y alfombrilla de silicona [opcional]",
     "Inventario y estado de las herramientas de corte: revisar antes de cada uso y reemplazar las dañadas [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No use la espátula metálica ni herramientas afiladas sobre la película del tanque: pueden perforarla [oficial]"
     }
    ],
    "guias": [
     "configurar-finish-kit"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Removing-Support-Marks/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "20.2",
    "t": "Retiro de piezas de la plataforma",
    "p": "Fije la plataforma en la plantilla con la pieza hacia arriba y sepárela con la herramienta adecuada, apuntando siempre lejos del cuerpo.",
    "items": [
     "Fije la plantilla al borde de la mesa apretando las abrazaderas por debajo; deje espacio de trabajo alrededor [oficial]",
     "Con la impresión hacia arriba, deslice el asa de la plataforma sobre el soporte correspondiente de la plantilla [oficial]",
     "Retire las piezas con la herramienta de extracción o la espátula metálica, haciendo palanca bajo la base generada por PreForm [oficial]",
     "Las piezas pueden lavarse aún unidas a la plataforma y separarse después, o separarse antes y lavarse en la cesta [oficial]",
     "Piezas impresas directamente sobre la plataforma: los chaflanes en los bordes de la cara apoyada facilitan su retiro [oficial]",
     "Si la plataforma se lavó con TPM o Resin Washing Solution, límpiela según el procedimiento del solvente antes de volver a usarla [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Usar herramientas afiladas sobre superficies resbaladizas, como una plataforma cubierta de resina, puede provocar movimientos bruscos. Oriente las herramientas lejos de usted al cortar o raspar [oficial]"
     }
    ],
    "guias": [
     "retirar-piezas",
     "limpiar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/",
     "https://formlabs.com/global/support/Receiving-and-Setting-Up-Form-Wash/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Washing-prints-with-TPM/"
    ],
    "fotos": [
     "C15-02"
    ]
   },
   {
    "id": "20.3",
    "t": "Cuándo retirar los soportes",
    "p": "El orden habitual es lavar, secar, poscurar y después retirar soportes, salvo indicación distinta del material o de la geometría.",
    "items": [
     "La mayoría de las piezas deben poscurarse antes de retirar los soportes para conservar su forma y evitar deformaciones [oficial]",
     "Deje los soportes siempre que sea posible durante el poscurado para evitar que los elementos se deformen [oficial]",
     "Si los soportes son tan densos que bloquean la luz, retire solo los necesarios para que la luz llegue a todas las superficies [oficial]",
     "Algunas piezas caben mejor en la plataforma giratoria sin soportes, pero las piezas largas o altas pueden requerir arreglos especiales para mantenerse en pie [oficial]",
     "El artículo de imprimación muestra el retiro de soportes con alicates o con la mano como primer paso de la preparación para pintar [oficial]",
     "Indicaciones de retiro de soportes propias de cada material (por ejemplo, soportes desprendibles de Silicone 40A): consulte el artículo del material [verificar]"
    ],
    "guias": [
     "retirar-soportes",
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Priming-Prints/"
    ],
    "fotos": [
     "S20-01"
    ]
   },
   {
    "id": "20.4",
    "t": "Técnicas de retiro de soportes",
    "p": "Cortar cerca de la superficie y trabajar de afuera hacia el centro reduce marcas, grietas y tiempo de lijado.",
    "items": [
     "Coloque los alicates de corte cerca de la superficie de la pieza para que el corte no deje hoyuelos ni protuberancias [oficial]",
     "Trabaje desde los bordes exteriores hacia el centro: corte y rompa los soportes del perímetro de la balsa para acceder a los del centro [oficial]",
     "Rompa la balsa en secciones solo si no se rompe la pieza; es útil cuando hay varios modelos en un mismo trabajo [oficial]",
     "Detalles finos: retire los soportes con una cuchilla de modelismo muy afilada, pinzas o una lima pequeña [oficial]",
     "Arranque grandes secciones de soportes solo cuando el acabado superficial y la integridad de los elementos no importen [oficial]",
     "Use cuchilla de modelismo o bisturí en piezas delicadas, en superficies con acabado importante o donde no entren los alicates [oficial]",
     "Para reducir el trabajo, oriente el modelo en PreForm para que los soportes toquen superficies planas o poco visibles [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Algunos métodos de retiro desprenden fragmentos de soportes. Use gafas de seguridad y guantes. Las herramientas de acabado tienen bordes afilados [oficial]"
     }
    ],
    "guias": [
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/",
     "https://formlabs.com/global/support/Removing-Support-Marks/"
    ],
    "fotos": [
     "C20-01",
     "C20-02",
     "C20-03"
    ]
   },
   {
    "id": "20.5",
    "t": "Eliminación de marcas de soporte y lijado",
    "p": "Al retirar los puntos de contacto pueden quedar marcas en relieve o hoyuelos. El lijado progresivo los elimina; la cantidad de acabado depende del uso de la pieza.",
    "items": [
     "Factores para decidir el acabado: si es prototipo o producto final, importancia del acabado, si formará parte de un ensamble y si tiene mínimos que requirieron soporte [oficial]",
     "Lijado en seco: comience con el grano más grueso; secuencia sugerida de 150, 220, 400, 800, 1000 y 2000 según el acabado deseado [oficial]",
     "Retire el polvo enjuagando con IPA o agua con la botella, o cepillando con un cepillo de dientes [oficial]",
     "Lijado húmedo con aceite mineral o agua: reduce el polvo y da un acabado más fino [oficial]",
     "Para una superficie más pulida, repita el lijado con granos progresivamente más finos [oficial]",
     "Use limas pequeñas y pinzas en piezas muy detalladas para no romper elementos pequeños [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Al lijar plásticos, use mascarilla para no inhalar polvo y guantes, o lávese bien las manos después. Considere el lijado húmedo para reducir el polvo [oficial]"
     }
    ],
    "guias": [
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Removing-Support-Marks/",
     "https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/"
    ],
    "fotos": [
     "C20-04",
     "C20-05",
     "C20-06"
    ]
   },
   {
    "id": "20.6",
    "t": "Pulido y acabado de piezas transparentes",
    "p": "Las piezas de Clear Resin pueden pulirse para mostrar detalles internos, alojar LED o crear ventanas.",
    "items": [
     "Paso 1: lije en húmedo, bajo agua corriente o sobre lija mojada; Formlabs recomienda empezar con grano 800 y pasar a 1200 [oficial]",
     "Paso 2: aplique limpiador acrílico sobre un bloque de corcho [oficial]",
     "Paso 3: pula la pieza con un paño de microfibra [oficial]",
     "Paso 4 (opcional): termine con un aerosol acrílico; paso 5: compruebe la transparencia de la pieza final [oficial]",
     "Acabado con aceite mineral: limpie la pieza con un paño de microfibra y unas gotas de aceite y pula para dar un brillo mate [oficial]",
     "Recubrimiento con resina: aplique una capa muy fina y cúrela con luz ambiente o en la Form Cure; si la capa es gruesa, no cura por completo [oficial]",
     "Los pulidores para plástico ayudan a lograr un acabado liso; rocíe las piezas terminadas con una laca transparente resistente a UV [oficial]",
     "La resina líquida usada para recubrir se manipula con guantes y se desecha como resina líquida [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Polishing-Clear-Resin-for-a-Transparent-Finish/",
     "https://formlabs.com/global/support/Removing-Support-Marks/"
    ],
    "fotos": [
     "C20-07",
     "C20-08"
    ]
   },
   {
    "id": "20.7",
    "t": "Imprimación y pintura",
    "p": "Antes de pintar conviene imprimar. Formlabs describe un procedimiento con aerosol, lijas, varilla de montaje y paño atrapapolvo.",
    "items": [
     "Imprimación: retire los soportes, elimine marcas con herramienta rotativa, lima o lija de grano 220 y lije la superficie con grano 220 o 320, luego con 400 o 600 [oficial]",
     "Taladre un orificio de inicio en una zona poco visible, monte la pieza en una varilla fina e insértela en un bloque de madera [oficial]",
     "Lave el polvo con cepillo de dientes y agua y pase un paño atrapapolvo con trazos largos y suaves [oficial]",
     "Agite el aerosol en movimiento circular suave durante 2 a 3 minutos, sin sacudirlo, para evitar burbujas [oficial]",
     "Imprimación: rocíe en pasadas cortas y rápidas a 6–8 pulgadas (15–20 cm) de la pieza, comenzando y terminando fuera de ella; inspeccione, corrija y aplique una capa final fina [oficial]",
     "Pintura: pula con limas de uñas («buff» y luego «polish»), retire el polvo y aplique la capa base a 6 pulgadas (unos 15 cm), girando la pieza [oficial]",
     "Deje secar 20 a 30 minutos entre capas y aplique dos o tres capas; enmascare con cinta las zonas que deben conservar la capa base [oficial]",
     "Capa superior opcional (una o dos capas ligeras) y acabado con una o dos capas finas de laca transparente [oficial]",
     "Pinte con aerosoles solo en cabina o área ventilada autorizada, con guantes y mascarilla [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Priming-Prints/",
     "https://formlabs.com/global/support/Painting-Prints/"
    ],
    "fotos": [
     "C20-09",
     "C20-10",
     "C20-11"
    ]
   },
   {
    "id": "20.8",
    "t": "Ensamblaje, pegado e inspección final",
    "p": "La orientación de impresión, la holgura de diseño y el acabado determinan el ajuste final de piezas que encajan con otras.",
    "items": [
     "La orientación afecta el ajuste final de las piezas: considérelo al preparar modelos que encajan con otras piezas [oficial]",
     "Holgura mínima recomendada entre partes de un modelo en la Form 4: 0,4 mm; con menos, las partes pueden fusionarse [oficial]",
     "Oriente las superficies complejas, estéticas o de acople lejos de los soportes en lo posible [oficial]",
     "Las capas inferiores de piezas impresas directamente sobre la plataforma suelen quedar sobredimensionadas en XY; ajuste el modelo si el encaje es crítico [oficial]",
     "Mida con micrómetro u otro instrumento de alta precisión, de forma consistente, y compare con las tolerancias del capítulo 21 [oficial]",
     "Pegado: las fuentes descargadas solo dan indicaciones de adhesivos para Silicone 40A Resin; adhesivos compatibles para otras resinas no documentados [verificar]",
     "Lista de inspección final propuesta: sin resina líquida ni pegajosidad, sin marcas de soporte en superficies funcionales, dimensiones críticas dentro de tolerancia y registro en bitácora [ACP]"
    ],
    "guias": [
     "orientar-modelo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Using-Silicone-40A-Resin/"
    ],
    "fotos": [
     "C20-12",
     "C20-13"
    ]
   },
   {
    "id": "20.9",
    "t": "Seguridad en el acabado",
    "p": "El acabado combina herramientas cortantes, polvo de lijado, solventes y posibles restos de resina sin curar.",
    "items": [
     "Use guantes al manipular piezas con resina líquida o solvente; la resina puede causar irritación o reacción alérgica en la piel [oficial]",
     "Use gafas de seguridad al retirar soportes: pueden saltar fragmentos [oficial]",
     "Use mascarilla al lijar en seco o prefiera el lijado húmedo [oficial]",
     "Oriente alicates, espátulas y cuchillas lejos del cuerpo, especialmente sobre superficies resbaladizas [oficial]",
     "Si la resina toca la piel, lave con abundante agua y jabón; no use IPA sobre la piel [SDS]",
     "Recoja los restos de soportes y el papel con resina en el contenedor de residuos definido por el procedimiento institucional; la resina curada no es automáticamente residuo ordinario [ACP]"
    ],
    "guias": [
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Safety-with-Form-Wash/",
     "https://formlabs.com/global/support/Removing-Support-Marks/",
     "https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/"
    ],
    "fotos": [
     "S02-01"
    ]
   }
  ]
 },
 {
  "n": 21,
  "id": "calibracion",
  "icon": "ruler",
  "nivel": "Operador capacitado",
  "titulo": "Calibración y precisión dimensional",
  "resumen": "Calibraciones reales disponibles en la Form 4 (Fit Tuning, Z-Axis Fine Tune, alineación de la plataforma, acelerómetro e inspección óptica), corrección dimensional con el Print Settings Editor, tolerancias de referencia y cuándo solicitar soporte. La Form 4 no tiene una rutina de nivelación manual de la plataforma: use solo los procedimientos oficiales descritos aquí.",
  "secciones": [
   {
    "id": "21.1",
    "t": "Calibraciones disponibles en la Form 4",
    "p": "Todas las calibraciones de la Form 4 se inician desde la pantalla táctil, en «Settings › Tools» (Configuración › Herramientas), salvo la corrección dimensional del Print Settings Editor, que se hace en PreForm.",
    "items": [
     "Fit Tuning (ajuste de encaje): compensa la expansión horizontal para afinar el ajuste dimensional; por impresora, material y grosor de capa; requiere firmware 1.10.0 o posterior [oficial]",
     "Z-Axis Fine Tune (ajuste fino del eje Z): corrige errores dimensionales pequeños y consistentes en Z (sobrecompresión) o problemas de adherencia [oficial]",
     "Align build platform (alinear la plataforma): asegura el paralelismo entre la plataforma y el LPU; se usa ante sobrecompresión, falta de adherencia o tras reemplazar el LPU [oficial]",
     "Accelerometer (acelerómetro): se recalibra cuando la impresora indica falsamente que no está nivelada [oficial]",
     "Inspect optics (inspeccionar la óptica): prueba la unidad de retroiluminación y el LPU cuando hay defectos de impresión [oficial]",
     "Print Settings Editor (PreForm): factores de corrección X, Y, Z y Outer Boundary Offset en ajustes personalizados; solo para usuarios avanzados [oficial]",
     "La Form 4 no tiene procedimientos de nivelación manual de la plataforma; no aplique rutinas de Form 2, Form 3 ni de impresoras LFS [ACP]"
    ],
    "tabla": {
     "cab": [
      "Procedimiento",
      "Cuándo",
      "Herramientas",
      "Ruta en pantalla"
     ],
     "filas": [
      [
       "Fit Tuning",
       "Aplicaciones que requieren alta exactitud de encaje",
       "Bloque de prueba impreso y bola de rodamiento de 6 mm G100 o más fina",
       "Settings › Tools › Calibration › Fit Tuning"
      ],
      [
       "Z-Axis Fine Tune",
       "Sobrecompresión o falta de adherencia consistentes",
       "Modelos pequeños de prueba",
       "Settings › Tools › Calibration › Z-Axis Fine Tune"
      ],
      [
       "Align build platform",
       "Sobrecompresión, falta de adherencia o tras reemplazar el LPU",
       "4 calzas de alineación y llave hexagonal de 4 mm (caja de herramientas)",
       "Settings › Tools › Align build platform"
      ],
      [
       "Accelerometer",
       "Error 1.4.1 o aviso de nivelación con la impresora nivelada",
       "Nivel de burbuja y disco de nivelación",
       "Settings › Tools › Calibration › Accelerometer"
      ],
      [
       "Inspect optics",
       "Defectos de impresión que sugieren fallas ópticas",
       "Hoja de papel sobre el LPU",
       "Settings › Tools › Inspect optics"
      ]
     ],
     "nota": "Artículos oficiales de Form 4 generation. Verifique las rutas en la versión de firmware instalada [verificar]."
    },
    "guias": [
     "fit-tuning",
     "ajustar-paralelismo",
     "actualizar-firmware"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/"
    ],
    "fotos": [
     "G-fit-tuning-09"
    ]
   },
   {
    "id": "21.2",
    "t": "Verificaciones iniciales antes de calibrar",
    "p": "Muchas desviaciones se deben a causas que no requieren calibración: firmware desactualizado, residuos en el tanque, plataforma sucia o lavado y curado distintos.",
    "items": [
     "Actualice el firmware de la impresora y PreForm a la versión vigente antes de cualquier calibración [oficial]",
     "Confirme que la impresora esté en reposo («Idle»), sin trabajos en curso [oficial]",
     "Inspeccione el tanque en busca de residuos y verifique que la plataforma esté limpia y seca [oficial]",
     "Use el mismo lavado y curado de su flujo habitual: la resina sin lavar en la pieza de prueba altera el resultado [oficial]",
     "Si la impresora pide nivelarse, compruebe el nivel físico; un acelerómetro mal calibrado puede indicar desnivel inexistente [oficial]",
     "Compare primero con las tolerancias típicas de la Form 4 antes de concluir que hay un error dimensional [oficial]"
    ],
    "guias": [
     "actualizar-firmware",
     "inspeccionar-tanque",
     "limpiar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/"
    ],
    "fotos": [
     "C21-01"
    ]
   },
   {
    "id": "21.3",
    "t": "Fit Tuning de la Form 4",
    "p": "Fit Tuning ajusta el encaje dimensional imprimiendo un bloque con orificios cada vez más estrechos y probando una bola de rodamiento de 6 mm. Tiempo estimado: 15 minutos. Cada impresora y material requiere su propia prueba.",
    "items": [
     "Material: guantes de nitrilo, bloque de prueba de Fit Tuning (archivo STL oficial) y bola de rodamiento de 6 mm G100 o más fina (se compra aparte) [oficial]",
     "Abra el archivo en PreForm sin moverlo de su posición central predeterminada; elija la impresora, la resina y el grosor de capa que desea ajustar [oficial]",
     "Lave a fondo, retire el solvente con aire comprimido, seque, poscure según el material y deje enfriar a temperatura ambiente [oficial]",
     "El bloque tiene posiciones +20, +10, 0, -10 y -20: +20 es la más holgada y cada orificio es más ajustado hacia -20 [oficial]",
     "Ajuste válido: la bola cae en el orificio con facilidad o entra con fricción leve; si necesita presión constante o no entra, pruebe otro orificio. El número del orificio válido es el valor de Fit Tuning [oficial]",
     "Si la bola entra holgada en todos los orificios, imprima con -30 y sume ambos resultados (ejemplo: -30 + -10 = -40); si no entra en ninguno, use +30 (ejemplo: 30 + 10 = +40) [oficial]",
     "Aplique el valor en «Settings › Tools › Calibration › Fit Tuning › Calibrate a new material»: elija resina y versión, introduzca el grosor de capa y el resultado, y pulse «Confirm» [oficial]",
     "El valor se aplica a futuros trabajos de ese material y grosor de capa en esa impresora; vuelva a subir los trabajos existentes para que lo usen [oficial]",
     "Para corregir un valor guardado, use «Reset» (y repita la prueba) o «Edit» (introduzca un nuevo valor sin repetirla) [oficial]"
    ],
    "guias": [
     "fit-tuning"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C21-01",
     "C21-02",
     "C21-03"
    ]
   },
   {
    "id": "21.4",
    "t": "Z-Axis Fine Tune (ajuste fino del eje Z)",
    "p": "Función avanzada de diagnóstico que cambia la altura de la plataforma sobre la película del tanque antes de que la primera capa se adhiera. No modifica los ajustes de PreForm.",
    "items": [
     "Sobrecompresión (piezas más cortas de lo diseñado): suba la plataforma con el botón «˄» sobre «Z Offset» en pasos de 50 µm; valor máximo 1000 µm. Comience con 50 µm [oficial]",
     "Falta de adherencia (plataforma vacía sin error): baje la plataforma con «˅» en pasos de 50 µm; valor mínimo -1000 µm. Comience con -50 µm [oficial]",
     "Ruta: «Settings › Tools › Calibration › Z-Axis Fine Tune»; pulse «Apply» para guardar [oficial]",
     "Imprima modelos pequeños para probar cada cambio y siga ajustando hasta obtener soportes y balsas consistentes [oficial]",
     "Ejecutar «Align build platform» restablece el «Z Offset» a 0 µm [oficial]",
     "Para corregir la compresión en Z de un solo modelo, ajuste «Z-Compression Correction» en PreForm [oficial]",
     "Si las piezas nunca se adhieren o siguen desplazándose, restablezca los valores predeterminados y contacte a Formlabs Support o al distribuidor autorizado [oficial]"
    ],
    "guias": [
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
    ],
    "fotos": [
     "C21-04",
     "C21-05"
    ]
   },
   {
    "id": "21.5",
    "t": "Alineación de la plataforma (Align build platform)",
    "p": "La impresión exige que la plataforma y la superficie del LPU sean paralelas. La impresora viene precalibrada, pero cada plataforma puede calibrarse individualmente.",
    "items": [
     "Úsela ante sobrecompresión, falta de adherencia o después de reemplazar el LPU; repítala al cambiar de plataforma si está diagnosticando esos problemas [oficial]",
     "Herramientas: cuatro calzas de alineación y llave hexagonal de 4 mm, ambas en la caja de herramientas de la impresora [oficial]",
     "Preparación: firmware actualizado, impresora en reposo, guantes limpios, plataforma completamente libre de resina, tanque tapado y retirado junto con el mezclador y el cartucho [oficial]",
     "En «Settings › Tools › Align build platform», coloque las cuatro calzas en las esquinas del LPU cuando se le indique e inserte la plataforma limpia [oficial]",
     "Afloje 1–2 vueltas los dos tornillos de alineación del lado derecho de la plataforma, sin retirarlos, hasta poder moverla a mano [oficial]",
     "Cierre la cubierta: la plataforma baja hasta apoyarse sobre la textura del LPU. Ábrala y, presionando la plataforma plana, apriete los tornillos en dos pasadas [oficial]",
     "Cierre la cubierta para que la impresora calibre el límite del eje Z, devuelva las calzas, reinstale tanque, mezclador y cartucho, e imprima modelos pequeños de prueba [oficial]",
     "Esta alineación restablece cualquier «Z Offset» de Z-Axis Fine Tune [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "La plataforma toca el LPU durante la alineación; cualquier residuo de resina puede contaminarlo o dañarlo [oficial]"
     }
    ],
    "guias": [
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "C13-08",
     "C13-09"
    ]
   },
   {
    "id": "21.6",
    "t": "Calibración del acelerómetro",
    "p": "La impresora usa un acelerómetro interno para comprobar que está nivelada. Si está mal calibrado, puede creer que no lo está aunque sí lo esté.",
    "items": [
     "Recalibre cuando aparezca «Error 1.4.1: Printer is out of level» (impresora fuera de nivel) o se le pida nivelar estando la impresora físicamente nivelada [oficial]",
     "Una impresora desnivelada tiene más probabilidad de fallar o de dosificar una cantidad incorrecta de resina en el tanque [oficial]",
     "Herramientas: nivel de burbuja y disco de nivelación [oficial]",
     "En «Settings › Tools › Calibration › Accelerometer», pulse «Start», abra la cubierta y retire el mezclador y el tanque [oficial]",
     "Coloque el nivel de burbuja sobre el LPU a lo ancho y ajuste las patas con el disco; repita a lo largo del LPU; con ambos ejes nivelados, pulse «Calibrate» [oficial]",
     "No mueva ni ajuste la impresora durante la calibración; al terminar aparece «Calibration successful» y debe pulsar «Close» [oficial]",
     "Una calibración incorrecta provoca fallos de impresión; si los problemas de nivelación continúan, contacte a soporte [oficial]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
    ],
    "fotos": [
     "R-encender-01"
    ]
   },
   {
    "id": "21.7",
    "t": "Precisión dimensional con el Print Settings Editor",
    "p": "Herramienta de PreForm para usuarios avanzados. Al ajustar un material personalizado, los factores de escala y el Outer Boundary Offset (OBO) determinan la exactitud dimensional.",
    "items": [
     "Parámetros de «Dimensional Accuracy»: «X/Y/Z Correction Factor» (factores de escala por eje, para elementos de más de varios milímetros) y «Outer Boundary Offset» (desplazamiento estático en el plano XY, para elementos de escala milimétrica) [oficial]",
     "Procedimiento: en un ajuste personalizado, ponga los factores en 1 y el OBO en 0, imprima una pieza con varias dimensiones en X e Y, posprocésela y mida con micrómetro u otro instrumento de alta precisión [oficial]",
     "Calcule la pendiente y la ordenada al origen de la recta de mejor ajuste (medida frente a nominal): la pendiente es el nuevo factor de corrección y el OBO es la ordenada dividida entre -2; promedie los OBO de X e Y [oficial]",
     "Si no partió de factores 1 y OBO 0, multiplique los factores calculados por los anteriores y sume el OBO calculado al anterior [oficial]",
     "Cualquier cambio de exposición afecta la exactitud dimensional y puede requerir ajustar el OBO [oficial]",
     "Formlabs Support pedirá volver al ajuste predeterminado si hay problemas con ajustes personalizados y no ayuda a desarrollarlos; no use el editor para diagnosticar fallos de impresión [oficial]",
     "Use ajustes personalizados solo con autorización del responsable técnico y documente cada versión [ACP]"
    ],
    "tabla": {
     "cab": [
      "Nominal (mm)",
      "Medida X (mm)",
      "Medida Y (mm)"
     ],
     "filas": [
      [
       "2,5",
       "2,789",
       "2,746"
      ],
      [
       "5",
       "5,231",
       "5,234"
      ],
      [
       "10",
       "10,230",
       "10,208"
      ],
      [
       "15",
       "15,248",
       "15,220"
      ],
      [
       "20",
       "20,296",
       "20,208"
      ],
      [
       "25",
       "25,237",
       "25,184"
      ],
      [
       "Pendiente",
       "0,9999",
       "0,9977"
      ],
      [
       "Ordenada",
       "0,256",
       "0,246"
      ],
      [
       "OBO",
       "-0,128",
       "-0,123 (promedio -0,126)"
      ]
     ],
     "nota": "Ejemplo del artículo Improving dimensional accuracy with the Print Settings Editor (fórmulas SLOPE e INTERCEPT de hoja de cálculo). Datos ilustrativos, no valores para la Form 4 de la institución."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Improving-dimensional-accuracy-with-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Using-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Introduction-to-the-Print-Settings-Editor/"
    ],
    "fotos": [
     "C14-18"
    ]
   },
   {
    "id": "21.8",
    "t": "Verificación dimensional, interpretación y soporte",
    "p": "Compare las mediciones con las tolerancias publicadas para la Form 4 antes de corregir. Distinga entre desviaciones en XY (Fit Tuning, factores, OBO) y en Z (Z-Axis Fine Tune, alineación).",
    "items": [
     "Tolerancias típicas en XY de la Form 4 (Grey Resin V5, 100 µm, poscurado 5 min a temperatura ambiente, tres impresoras): 1–30 mm ±0,15 % (mínimo ±0,02 mm); 31–80 mm ±0,2 % (mínimo ±0,06 mm); 81–150 mm ±0,3 % (mínimo ±0,15 mm) [oficial]",
     "Pieza más corta de lo esperado, balsa delgada y difícil de retirar: sobrecompresión (Z) [oficial]",
     "Base ensanchada donde la pieza toca la plataforma: pata de elefante; las capas inferiores impresas directamente sobre la plataforma salen sobredimensionadas en XY [oficial]",
     "Superficies inferiores más gruesas de lo previsto (error típico de 100–500 µm según material y ajustes): efecto Z-bleed, compensable en el Print Settings Editor [oficial]",
     "Tras reemplazar el LPU, ejecute «Align build platform» e imprima modelos pequeños de prueba [oficial]",
     "Tras otras reparaciones o sustituciones de componentes, imprima el bloque de Fit Tuning y una pieza de referencia y compare con los registros previos [ACP]",
     "Para solicitar soporte, reúna registros de diagnóstico, nombre de serie de la impresora, pasos intentados, resina y lote, grosor de capa, archivos FORM e historial de impresiones [oficial]",
     "Valores de referencia de Fit Tuning y mediciones de la impresora institucional: registrar en la bitácora tras cada calibración [ACP]"
    ],
    "tabla": {
     "cab": [
      "Rango del elemento",
      "Tolerancia",
      "Límite inferior"
     ],
     "filas": [
      [
       "1–30 mm",
       "±0,15 %",
       "±0,02 mm"
      ],
      [
       "31–80 mm",
       "±0,2 %",
       "±0,06 mm"
      ],
      [
       "81–150 mm",
       "±0,3 %",
       "±0,15 mm"
      ]
     ],
     "nota": "Design specifications for 3D models (Form 4 generation). Elementos en el plano XY."
    },
    "guias": [
     "solicitar-soporte",
     "fit-tuning",
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Using-the-Print-Settings-Editor/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
    ],
    "fotos": [
     "C21-06"
    ]
   }
  ]
 },
 {
  "n": 22,
  "id": "defectos",
  "icon": "alert",
  "nivel": "Operador capacitado",
  "titulo": "Defectos de impresión y calidad",
  "resumen": "Método para diagnosticar defectos comparando síntomas con las categorías oficiales de Formlabs: piezas ausentes, incompletas o dañadas, deformación, defectos de superficie, desviaciones dimensionales y problemas originados en el posprocesado o en la óptica. Un mismo síntoma puede tener varias causas.",
  "secciones": [
   {
    "id": "22.1",
    "t": "Método de diagnóstico",
    "p": "Formlabs propone comparar los síntomas con ejemplos fotográficos para acotar la causa. No asuma que un defecto tiene una única causa: revise modelo, orientación, soportes, tanque, plataforma, óptica y posprocesado.",
    "items": [
     "Categorías oficiales: piezas ausentes, piezas incompletas o dañadas, mala calidad superficial y exactitud dimensional [oficial]",
     "Antes de cada impresión, inspeccione el tanque en busca de residuos y verifique que la plataforma esté limpia y seca [oficial]",
     "Use un mezclador por tanque; si lo pasa a un tanque de otro material, lávelo en solvente limpio 5–10 minutos (por ejemplo, en la Form Wash) [oficial]",
     "Revise en PreForm las zonas sin soporte (resaltadas en rojo) y las copas de succión (resaltadas en amarillo con «Show Cups») [oficial]",
     "Si el defecto persiste, inspeccione la óptica con «Settings › Tools › Inspect optics» [oficial]",
     "Para soporte, aporte registros de diagnóstico, fotos, resina y lote, grosor de capa, archivo FORM y pasos intentados [oficial]",
     "Fotografíe la pieza defectuosa junto a una pieza correcta y adjunte ambas al registro del incidente [ACP]"
    ],
    "guias": [
     "inspeccionar-tanque",
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
     "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
    ],
    "fotos": [
     "C22-06"
    ]
   },
   {
    "id": "22.2",
    "t": "Piezas ausentes: falta de adherencia y silueta de balsa",
    "p": "La plataforma queda casi vacía al terminar. Formlabs distingue la falta de adherencia (piezas parcial o totalmente desprendidas) de la silueta de balsa (solo las primeras capas adheridas).",
    "items": [
     "Falta de adherencia (non-adherence): las primeras capas no se adhieren a la plataforma y las piezas quedan parcial o totalmente desprendidas [oficial]",
     "Silueta de balsa (raft silhouetting): las primeras capas se adhieren y dejan una silueta de la balsa en la plataforma [oficial]",
     "Corrección con Z-Axis Fine Tune: baje la plataforma en pasos de -50 µm e imprima modelos pequeños de prueba [oficial]",
     "Alinee la plataforma con «Align build platform» si la falta de adherencia afecta zonas de la plataforma [oficial]",
     "Piezas impresas directamente sobre la plataforma: deje al menos un borde de la cara apoyada sin chaflán si no se adhieren; añada un borde (brim) en piezas esbeltas [oficial]",
     "Tras una impresión fallida, retire los restos curados del tanque antes de volver a imprimir: los residuos en la película causan defectos en las piezas [oficial]"
    ],
    "guias": [
     "diagnosticar-adhesion",
     "ajustar-paralelismo",
     "retirar-impresion-fallida"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
    ],
    "fotos": [
     "C16-02",
     "C22-01"
    ]
   },
   {
    "id": "22.3",
    "t": "Piezas incompletas o dañadas",
    "p": "La impresión se completa, pero las piezas presentan capas separadas, zonas sin formar, rupturas o agujeros.",
    "items": [
     "Delaminación: las capas curadas de la impresión se separan entre sí [oficial]",
     "Elementos no desarrollados (undeveloped features): una zona no cura bien y el área faltante se expande hacia afuera en las capas siguientes [oficial]",
     "Reventón por copa (cupping blowout): se rompe un orificio en el lateral de una pieza cóncava o hueca [oficial]",
     "Agujeros o cortes (pinholes or cuts): una pequeña región no se forma y deja un orificio, un túnel o una ranura [oficial]",
     "Las copas de succión pueden causar separación de capas, defectos estructurales, deformación y fallos, además de contaminar la resina o dañar el tanque [oficial]",
     "Los huecos cerrados deben rellenarse o llevar orificios de drenaje (diámetro mínimo de 0,75 mm en la Form 4) para reducir la succión durante la impresión [oficial]",
     "Los rayones o residuos en la película del tanque causan defectos en las piezas; las perforaciones desvían la luz y además suponen riesgo de fuga [oficial]"
    ],
    "guias": [
     "orientar-modelo",
     "piezas-huecas",
     "inspeccionar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C16-03",
     "C16-04",
     "C22-02"
    ]
   },
   {
    "id": "22.4",
    "t": "Deformación y alabeo",
    "p": "El alabeo es uno de los problemas más comunes: produce piezas inexactas, defectos de superficie o fallos tempranos. La orientación es la principal herramienta de prevención en la Form 4.",
    "items": [
     "Contracción en barra H: aparece en la capa donde aumenta bruscamente el área transversal (piezas en forma de caja, C o con nervaduras); oriente a unos 45° respecto a la horizontal [oficial]",
     "Curvado de bordes: la acumulación de fuerzas de contracción de cada capa deforma la pieza o la arranca de los soportes; oriente a 45° [oficial]",
     "Curvado de superficies grandes: gire la superficie mayor lejos de la plataforma; imprimir directamente sobre la plataforma la mantiene plana, pero sobredimensiona las capas inferiores [oficial]",
     "Efecto alas de murciélago (bat-winging): caras con poca inclinación se curvan en los extremos por baja densidad de soportes; oriente más vertical o aumente la densidad con puntos de contacto uniformes [oficial]",
     "Piezas largas con la sección pequeña cerca de la plataforma tienen pocos puntos de contacto al inicio y pueden arrancarse de los soportes; oriente la parte más pesada hacia la plataforma [oficial]",
     "Elementos que se fusionan durante la impresión aumentan el riesgo de fallo: oriente para que las ramas crezcan desde una base común [oficial]",
     "Combado en el poscurado: piezas pesadas sin soporte suficiente se deforman en la Form Cure; los tiempos largos y los materiales blandos son más propensos [oficial]",
     "Paredes de 0,2 mm o menos pueden deformarse o desprenderse; voladizos horizontales de más de 5 mm no se forman por completo [oficial]"
    ],
    "guias": [
     "orientar-modelo",
     "generar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/"
    ],
    "fotos": [
     "C01-06",
     "C01-07",
     "C22-03"
    ]
   },
   {
    "id": "22.5",
    "t": "Defectos de superficie",
    "p": "Las piezas se completan, pero con colgajos, textura rugosa, hoyuelos, marcas o patrones de puntos.",
    "items": [
     "Ragging: resina curada o parcialmente curada forma colgajos finos que cuelgan horizontalmente de la pieza [oficial]",
     "Rashing: textura rugosa en uno o más lados de una impresión por lo demás correcta [oficial]",
     "Hoyuelos por la textura de liberación del LPU: aparecen en superficies paralelas a la plataforma; oriente las superficies grandes con un ángulo leve (Mayús + rotar gira en pasos de 15° en PreForm) [oficial]",
     "Cavitación de la película del tanque: puntos o copos de unos 1 mm por imprimir repetidamente secciones pequeñas en la misma zona; afecta la superficie. Imprima en otras zonas del tanque [oficial]",
     "Daños en la textura de liberación del LPU pueden desviar la luz y afectar la calidad; si no se eliminan, fotografíelos y contacte a soporte [oficial]",
     "Marcas de soporte: oriente los detalles lejos de la plataforma para que los soportes queden en superficies menos visibles; lije después [oficial]",
     "Polvo bajo el LPU puede oscurecer zonas localizadas; la limpieza requiere retirar el LPU [tecnico]"
    ],
    "guias": [
     "inspeccionar-tanque",
     "limpiar-release-texture",
     "orientar-modelo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/"
    ],
    "fotos": [
     "C22-04",
     "C22-05",
     "C11-04"
    ]
   },
   {
    "id": "22.6",
    "t": "Defectos dimensionales",
    "p": "La pieza se completa pero sus medidas no coinciden con el modelo.",
    "items": [
     "Sobrecompresión: menos espacio entre plataforma y tanque deja las capas iniciales muy delgadas; la pieza queda más corta de lo esperado [oficial]",
     "Síntomas de sobrecompresión: balsa comprimida y más delgada, piezas muy difíciles de retirar, balsa completamente plana y soportes notablemente más cortos [oficial]",
     "Corrección: Z-Axis Fine Tune en pasos de +50 µm o «Align build platform»; para un solo modelo, «Z-Compression Correction» en PreForm [oficial]",
     "Pata de elefante (build platform flashing): material curado adicional se extiende donde la pieza toca la plataforma [oficial]",
     "La plataforma restringe la contracción, por lo que las capas inferiores de piezas impresas sobre ella salen sobredimensionadas en XY [oficial]",
     "Desviaciones de encaje en XY: use Fit Tuning; para materiales personalizados, factores de corrección y OBO en el Print Settings Editor [oficial]"
    ],
    "guias": [
     "fit-tuning",
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
     "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C22-06"
    ]
   },
   {
    "id": "22.7",
    "t": "Defectos originados en el lavado y el poscurado",
    "p": "Varios defectos no se deben a la impresión sino al solvente, al tiempo de lavado, al secado o al poscurado.",
    "items": [
     "Piezas pegajosas tras el lavado: resina diluida que queda al evaporarse el IPA o solvente con alta concentración de resina; relave en solvente limpio [oficial]",
     "Superficie cerosa: efecto del TPM en varias resinas; desaparece con el poscurado o, en algunas, con el tiempo [oficial]",
     "Piezas turbias tras el enjuague con agua: normal en Clear Resin o Tough 2000 Resin; se corrige al secar [oficial]",
     "Transferencia de color o partículas adheridas: recipientes de lavado compartidos entre resinas oscuras y claras, o con resinas con partículas de vidrio o cerámica [oficial]",
     "Deformación o debilitamiento por sobrelavado: paredes delgadas y alambres absorben IPA; materiales con tiempo máximo de lavado [oficial]",
     "Grietas: pieza introducida en la Form Cure después del precalentamiento [oficial]",
     "Amarilleo: poscurar Color Resin más de lo recomendado causa amarilleo [oficial]",
     "Piezas pegajosas o débiles tras el poscurado: pieza húmeda, solvente saturado o LED de la Form Cure degradados [oficial]"
    ],
    "guias": [
     "usar-form-wash",
     "cambiar-solvente",
     "secar-piezas",
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Washing-Prints/",
     "https://formlabs.com/global/support/Washing-prints-with-TPM/",
     "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
     "https://formlabs.com/global/support/Design-specifications-for-3D-models-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
     "https://formlabs.com/global/support/Using-Color-Resin/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "ILU-05"
    ]
   },
   {
    "id": "22.8",
    "t": "Defectos causados por el tanque y la óptica",
    "p": "El estado de la película del tanque, de la textura del LPU y de la unidad de retroiluminación influye directamente en la calidad. Las sustituciones de componentes ópticos corresponden a personal autorizado.",
    "items": [
     "Restos curados en la película tras un fallo: retírelos a mano con la espátula plástica o imprimiendo una lámina de limpieza [oficial]",
     "Abolladuras: pueden aparecer al presionar restos antiguos; no deberían afectar la calidad. Si la afectan, imprima en otra zona con «Layout» en PreForm o reemplace el tanque [oficial]",
     "Rayas del mezclador: daño estético que no debería afectar la impresión; verifique que las tiras de desgaste estén presentes y bien instaladas [oficial]",
     "Arañazos en la película: se producen al limpiar con materiales distintos de paños sin pelusa; limpie con IPA limpio y PEC*PAD [oficial]",
     "Perforaciones o cortes en la película: deseche y reemplace el tanque de inmediato [oficial]",
     "Inspección óptica: regiones oscuras aisladas sugieren LED fallidos en la unidad de retroiluminación; puntos brillantes, píxeles fallidos del LPU; manchas oscuras pequeñas cerca de los bordes, zonas fallidas del LPU [oficial]",
     "Reemplazo de la unidad de retroiluminación o del LPU [tecnico]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No mire directamente la retroiluminación UV durante la inspección óptica; cubra el LPU con papel como indica la pantalla [oficial]"
     }
    ],
    "guias": [
     "identificar-tanque-danado",
     "imprimir-lamina-limpieza",
     "sustituir-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C11-02",
     "C11-03",
     "C22-07"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "22.1",
    "m": "defectos"
   }
  ]
 },
 {
  "n": 23,
  "id": "mantenimiento-preventivo",
  "icon": "calendar",
  "nivel": "Operador capacitado",
  "titulo": "Mantenimiento preventivo: programa general",
  "resumen": "Programa de mantenimiento de la Form 4 basado en la tabla oficial «Schedule of maintenance (Form 4 generation)»: tareas entre impresiones, al cambiar de resina e incidentales, más una propuesta ACP de inspecciones periódicas adaptada al clima de Panamá.",
  "secciones": [
   {
    "id": "23.1",
    "t": "Enfoque del programa y alcance",
    "p": "Formlabs organiza el mantenimiento de la Form 4 en tres grupos: entre impresiones, al cambiar de tipo de resina e incidental (según necesidad). Formlabs no publica intervalos diarios, semanales, mensuales ni anuales para la impresora; cuando este manual usa esas frecuencias, son propuestas institucionales identificadas como [ACP].",
    "items": [
     "Formlabs considera que el mantenimiento proactivo es clave para que la Form 4 imprima con éxito y presenta su tabla como un programa de procedimientos sugeridos [oficial]",
     "La tabla también existe como guía descargable en PDF (solo en inglés), enlazada desde el artículo «Schedule of maintenance (Form 4 generation)» [oficial]",
     "Cada tarea oficial indica componente, inspección, pasos de mantenimiento y tiempo estimado, entre 0,1 y 0,5 horas [oficial]",
     "Las frecuencias diarias, semanales, mensuales, trimestrales, semestrales y anuales de este manual no son requisitos de Formlabs; deben ser aprobadas por la División de Ingeniería antes de aplicarse [ACP]",
     "Los consumibles (tanque, mezclador, cartucho, solvente y módulos LED de la Form Cure) se controlan por desgaste, uso o evento, no por una fecha fija [oficial]",
     "Las reparaciones y sustituciones internas (LPU, Backlight Unit, difusor, bisagras, placa base, fuente de alimentación) corresponden solo a personal técnico autorizado [tecnico]",
     "Si los pasos de solución no resuelven un fallo, contacte a Formlabs Support o al distribuidor autorizado [oficial]"
    ],
    "av": [
     {
      "nivel": "NOTA",
      "txt": "En el calendario interactivo, las tareas sin intervalo oficial aparecen como «Pendiente de inspección» hasta que la ACP apruebe un intervalo [ACP]"
     }
    ],
    "guias": [
     "mantenimiento-preventivo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ],
    "fotos": [
     "C01-01"
    ]
   },
   {
    "id": "23.2",
    "t": "Entre impresiones (tabla oficial)",
    "p": "Formlabs indica cuatro inspecciones entre impresiones; cada una requiere unas 0,1 horas.",
    "items": [
     "Antes de iniciar una impresión, Formlabs recomienda inspeccionar el tanque en busca de residuos y comprobar que la plataforma esté limpia y seca [oficial]",
     "Si usa la Flex Build Platform, verifique que la superficie de impresión esté plana, alineada y con las varillas de alineación asentadas [oficial]",
     "Al terminar la impresión, retire el cartucho y cierre la tapa de ventilación; no almacene cartuchos dentro de la impresora porque pueden causar fugas [oficial]",
     "Inspeccione la válvula de mordida del cartucho antes de usarlo; si está dañada, suelta o falta, deje de usar el cartucho de inmediato [oficial]",
     "Agite el cartucho y remueva la resina del tanque antes de iniciar una impresión [oficial]",
     "El número de lote está en el faldón del cartucho; regístrelo en el inventario para controlar la vida útil [ACP]"
    ],
    "tabla": {
     "cab": [
      "Componente",
      "Inspección",
      "Mantenimiento",
      "Tiempo est."
     ],
     "filas": [
      [
       "Plataforma de impresión",
       "Buscar resina líquida, pegajosidad o resina curada en la superficie de impresión.",
       "Retirar la resina líquida o la pegajosidad con alcohol isopropílico (IPA) y toallas de papel; retirar la resina curada con un rascador.",
       "0,1 h"
      ],
      [
       "Cartucho de resina",
       "Inspeccionar a fondo si hay fugas, sobre todo alrededor del faldón del cartucho y de la válvula de mordida de goma.",
       "No usar el cartucho si hay fugas. Colocarlo en una bolsa plástica y contactar a Formlabs Support o al distribuidor autorizado.",
       "0,1 h"
      ],
      [
       "Cartucho de resina",
       "Comprobar si la resina superó su vida útil (24 meses para la mayoría de las resinas). La fecha de producción está en una etiqueta en la base del cartucho.",
       "Eliminar la resina líquida conforme a la normativa ambiental.",
       "0,1 h"
      ],
      [
       "Tanque de resina",
       "Buscar resina curada u otros residuos en el tanque.",
       "Con la espátula plástica incluida con la impresora, inspeccionar con cuidado la película y retirar los residuos.",
       "0,1 h"
      ]
     ],
     "nota": "Traducción de la tabla «Between prints» del artículo oficial Schedule of maintenance (Form 4 generation)."
    },
    "guias": [
     "inspeccionar-tanque",
     "limpiar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "C09-04",
     "C04-07"
    ]
   },
   {
    "id": "23.3",
    "t": "Al cambiar de tipo de resina",
    "p": "El único componente que la tabla oficial asocia al cambio de resina es el mezclador, pero otros artículos oficiales añaden reglas para tanques y accesorios.",
    "items": [
     "Formlabs recomienda usar un mezclador por tanque [oficial]",
     "Si transfiere un mezclador a un tanque con otro material, lávelo antes con solvente limpio (por ejemplo, en la Form Wash) durante 5–10 minutos [oficial]",
     "Transferir mezcladores entre resinas opacas y transparentes puede causar contaminación de color [oficial]",
     "Use un tanque distinto para cada tipo de resina; limpiar un tanque para cambiar de resina puede causar contaminación y fallos de impresión [oficial]",
     "Para aplicaciones biocompatibles, mantenga accesorios dedicados: tanque, plataforma y equipo de acabado [oficial]",
     "Si el tanque instalado no corresponde al material del cartucho, la impresora puede mostrar el Error 1.6.10 (tanque incorrecto) [oficial]",
     "Identifique cada tanque y mezclador con el material asignado mediante una etiqueta exterior que no cubra la película ni las asas [ACP]"
    ],
    "tabla": {
     "cab": [
      "Componente",
      "Inspección",
      "Mantenimiento",
      "Tiempo est."
     ],
     "filas": [
      [
       "Mezclador",
       "Si reutiliza el mismo mezclador con varios tipos de resina, límpielo por completo al cambiar a una resina nueva.",
       "Desenganchar y retirar el mezclador; limpiarlo con un solvente como IPA o TPM; dejarlo secar por completo antes de reinstalarlo. Si usó un solvente que no se evapora con facilidad, como el TPM, puede ser necesario secarlo manualmente.",
       "0,2 h"
      ]
     ],
     "nota": "Traducción de la tabla «When changing resin types» del Schedule of maintenance (Form 4 generation)."
    },
    "guias": [
     "limpiar-mezclador",
     "cambiar-resina"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-05"
    ]
   },
   {
    "id": "23.4",
    "t": "Mantenimiento incidental (según necesidad)",
    "p": "Estas tareas se realizan cuando aparece un síntoma o un evento. La tabla reproduce el contenido oficial.",
    "items": [
     "La vida de más de 75 000 capas es una estimación del fabricante; la vida real depende de las capas impresas, el desgaste físico y los daños accidentales [oficial]",
     "El Error 1.6.11 indica que el tanque superó su vida recomendada; considere sustituirlo [oficial]",
     "Iniciar una impresión antes de que la impresora alcance la temperatura correcta puede provocar mala adherencia a la plataforma [oficial]",
     "Las actualizaciones de PreForm y de firmware que requieran internet o nube deben contar con autorización de seguridad informática de la ACP [ACP]",
     "Registre en la bitácora cada intervención incidental con fecha, síntoma, acción y resultado [ACP]"
    ],
    "tabla": {
     "cab": [
      "Componente o situación",
      "Inspección o síntoma",
      "Mantenimiento oficial",
      "Tiempo est."
     ],
     "filas": [
      [
       "PreForm",
       "Comprobar si hay versión nueva en Help › About PreForm (Ayuda › Acerca de PreForm).",
       "Si PreForm no puede conectarse a internet, descargar la versión manualmente.",
       "0,1 h"
      ],
      [
       "Firmware de la impresora",
       "En PreForm: nombre de la impresora › Job Setup › Printer Details › Firmware Update.",
       "Sin internet, descargar el firmware al computador y cargarlo desde PreForm en la ventana Firmware Update.",
       "0,1 h"
      ],
      [
       "Fallo de impresión (adherencia)",
       "La impresión no se adhiere a la plataforma o partes de la balsa (raft) se despegan.",
       "Inspeccionar la LPU por polvo o residuos; probar la Backlight Unit y la LPU; esperar a que la impresora alcance la temperatura correcta; revisar la primera capa con la herramienta Slicer de PreForm.",
       "0,5 h"
      ],
      [
       "Cartucho de resina",
       "La impresora permanece en Filling (llenado) mucho tiempo sin dispensar resina.",
       "Verificar que la tapa de ventilación esté abierta. Con guantes, cerrar la tapa, retirar el cartucho y presionar varias veces la válvula de mordida contra la carcasa hasta que se abra. Si no se abre, contactar a soporte.",
       "0,1 h"
      ],
      [
       "Tanque de resina",
       "Error 1.6.9 (tanque ausente) o Error 1.6.12 (tanque no bloqueado) con el tanque instalado.",
       "Comprobar que ambos seguros del tanque estén cerrados; probar otro tanque para saber si el problema es del tanque o de la impresora.",
       "0,1 h"
      ],
      [
       "Tanque de resina",
       "Tras un fallo de impresión, inspeccionar daños y desgaste. Vida estimada: más de 75 000 capas con cualquier material Formlabs.",
       "Sustituir si hay perforaciones, cortes, arrugas o surcos en la película, desgaste que afecte la calidad o fallos que ocurren solo con ese tanque. Sustituir el mezclador junto con el tanque.",
       "0,2 h"
      ],
      [
       "Light Processing Unit (LPU)",
       "Retirar plataforma, mezclador, tanque y cartucho; inspeccionar la release texture por polvo o residuos.",
       "Retirar la contaminación con una toallita fotográfica seca (PEC*PAD) y una pera de aire de goma; si cuesta, aplicar un poco de IPA en la toallita. Limpiar con pasadas lentas y rectas de un lado al otro hasta eliminar la contaminación.",
       "0,2 h"
      ],
      [
       "Husillo del eje Z",
       "Retirar plataforma, mezclador, tanque y cartucho; desenchufar; girar el husillo con la mano enguantada.",
       "Detectar zonas con ruido, atascos o movimiento irregular y residuos; si es necesario, limpiar y relubricar con una capa ligera de grasa de litio para rodamientos de bolas.",
       "0,3 h"
      ]
     ],
     "nota": "Traducción de la tabla «Incidental (as needed)» del Schedule of maintenance (Form 4 generation)."
    },
    "guias": [
     "diagnosticar-adhesion",
     "identificar-tanque-danado",
     "limpiar-release-texture",
     "limpiar-husillo-z",
     "actualizar-firmware"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C01-05"
    ]
   },
   {
    "id": "23.5",
    "t": "Organización por frecuencia (oficial y propuesta ACP)",
    "p": "La tabla reúne las actividades por momento o frecuencia. Las filas marcadas [ACP] son propuestas institucionales para las condiciones del laboratorio; no son requisitos de Formlabs.",
    "items": [
     "Ninguna frecuencia [ACP] sustituye las inspecciones oficiales entre impresiones ni las acciones ante eventos [ACP]",
     "Ajuste los intervalos [ACP] según la cantidad de impresiones, los tipos de resina en uso y el estado observado de los consumibles [ACP]",
     "Si una inspección [ACP] revela contaminación o desgaste, aplique el procedimiento oficial correspondiente [ACP]",
     "Con poco uso, mantenga al menos la inspección mensual: el polvo, la humedad y la resina almacenada evolucionan aunque la impresora no imprima [ACP]"
    ],
    "tabla": {
     "cab": [
      "Frecuencia",
      "Actividad",
      "Origen"
     ],
     "filas": [
      [
       "Antes de cada impresión",
       "Inspeccionar el tanque (residuos), plataforma limpia y seca, válvula de mordida; agitar el cartucho y remover la resina; con Flex, revisar la superficie de impresión.",
       "[oficial]"
      ],
      [
       "Después de cada impresión",
       "Retirar el cartucho y cerrar la tapa de ventilación; limpiar la plataforma; limpiar la espátula del tanque tras usarla; cerrar la cubierta.",
       "[oficial]"
      ],
      [
       "Diariamente (días de uso)",
       "Inspección visual del área y de derrames, cartuchos cerrados y registro de temperatura y humedad del local.",
       "[ACP]"
      ],
      [
       "Semanalmente",
       "Revisar el almacén de resinas (fugas, temperatura, vencimientos) y medir la concentración de resina del solvente de la Form Wash.",
       "[ACP] (Formlabs pide revisar el almacén «regularmente»)"
      ],
      [
       "Mensualmente",
       "Aspirar el filtro de malla trasero; inspeccionar la release texture con linterna (limpiar solo si hay contaminación); revisar bajo el plato de la Form Cure; verificar el kit de derrames.",
       "[ACP]"
      ],
      [
       "Trimestralmente",
       "Girar a mano el husillo del eje Z con la impresora desenchufada para detectar ruidos o atascos; limpiar y lubricar solo si es necesario.",
       "[ACP]"
      ],
      [
       "Semestralmente",
       "Ejecutar Settings › Tools › Inspect optics (Configuración › Herramientas › Inspeccionar óptica).",
       "[ACP]"
      ],
      [
       "Anualmente",
       "Revisión general por técnico autorizado: bisagras, filtros, óptica, firmware y bitácora.",
       "[ACP] [tecnico]"
      ],
      [
       "Horas de uso o capas",
       "Tanque: más de 75 000 capas estimadas y Error 1.6.11. Form Cure V2: módulos LED nominales para 660 horas.",
       "[oficial]"
      ],
      [
       "Cambio de material",
       "Limpiar el mezclador o usar uno dedicado; tanque distinto para cada resina.",
       "[oficial]"
      ],
      [
       "Según desgaste",
       "Película del tanque, mezclador, plataforma (rayones profundos o rebabas), filtro de malla, filtro del ventilador de la LPU, película de la puerta de la Form Cure V2, junta de la tapa de la Form Wash V2.",
       "[oficial]"
      ],
      [
       "Después de una impresión fallida",
       "Inspeccionar el tanque, imprimir la lámina de limpieza, filtrar la resina; si hubo falta de adherencia, revisar la LPU y probar la óptica.",
       "[oficial]"
      ],
      [
       "Después de un derrame",
       "Aplicar el procedimiento oficial de derrames (capítulo 30) y dejar secar todo antes de reconectar.",
       "[oficial]"
      ],
      [
       "Después de una reparación",
       "Tras sustituir la LPU: Inspect optics, Align build platform e impresión de prueba. Tras otras reparaciones: impresión de prueba y resultados a soporte.",
       "[oficial]"
      ]
     ],
     "nota": "Fuentes: Schedule of maintenance, Best practices, Resin cartridge maintenance and storage, Troubleshooting the Form Cure V2 y guías oficiales de sustitución. Intervalos [ACP] sujetos a aprobación."
    },
    "guias": [
     "mantenimiento-preventivo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
    ]
   },
   {
    "id": "23.6",
    "t": "Condiciones ambientales del laboratorio (Panamá)",
    "p": "La humedad, el polvo, la ventilación y la temperatura afectan la impresora, las resinas y los solventes. Formlabs especifica la temperatura de operación, pero las fuentes consultadas no indican un rango de humedad relativa para la Form 4.",
    "items": [
     "Entorno de operación de la Form 4: 18–28 °C (64–82 °F) [oficial]",
     "Ante el Error 1.3.3 (resina sobrecalentada), Formlabs pide asegurar una temperatura ambiente inferior a 28 °C y, si el entorno es caluroso, reubicar la impresora o enfriar el local [oficial]",
     "Ubique la impresora lejos de maquinaria o herramientas que generen polvo o chispas, como equipos de carpintería o metalmecánica [oficial]",
     "Mantenga la cubierta cerrada cuando la impresora no se use, para proteger la release texture del polvo [oficial]",
     "Almacene la resina entre 10 y 25 °C, lejos de la luz solar directa, en un lugar seco, fresco y ventilado [oficial]",
     "La SDS de Grey Resin V5 indica evitar el almacenamiento a más de 38 °C y la exposición a la luz solar directa y al calor [SDS]",
     "El agua contenida en el IPA de baja pureza puede oxidar las piezas metálicas de la Form Wash; use IPA de 90 % o más [oficial]",
     "Rango de humedad relativa de operación y de almacenamiento: no indicado en las fuentes consultadas [verificar]",
     "Instale la impresora en un local con aire acondicionado y registre a diario la temperatura y la humedad relativa con un termohigrómetro [ACP]",
     "Evite ubicar la impresora frente a salidas de aire acondicionado, ventanas con sol directo o puertas al exterior [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Si la temperatura del local supera 28 °C, no inicie impresiones; registre el evento y solicite la corrección de la climatización [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
    ],
    "fotos": [
     "C04-01"
    ]
   },
   {
    "id": "23.7",
    "t": "Mantenimiento después de eventos",
    "items": [
     "Tras una impresión fallida: retire la impresión, inspeccione el tanque con la espátula plástica, imprima una lámina de limpieza y filtre la resina con un filtro fino de 190 micras [oficial]",
     "Si la falla fue de adherencia: inspeccione la release texture, ejecute Inspect optics y revise la primera capa en PreForm [oficial]",
     "Tras un derrame: cancele la impresión, desconecte la impresora, retire los consumibles, limpie según el capítulo 30 y deje secar todo antes de reconectar [oficial]",
     "Si la resina llegó al interior de la impresora, fotografíe el derrame y contacte a soporte antes de volver a usarla [oficial]",
     "Tras sustituir la LPU: ejecute Inspect optics, Settings › Tools › Align build platform (alinear plataforma) y una impresión de prueba [oficial]",
     "Tras sustituir la Backlight Unit, el filtro del ventilador de la LPU u otro componente: haga una impresión de prueba pequeña y comparta el resultado con soporte [oficial]",
     "Si limpió el husillo con IPA (por ejemplo, después de un derrame), lubríquelo con Rheolube 362HB antes de volver a imprimir [oficial]",
     "Después de cualquier reparación, el técnico registra en la bitácora los componentes sustituidos, la prueba realizada y el resultado [ACP]"
    ],
    "guias": [
     "retirar-impresion-fallida",
     "imprimir-lamina-limpieza",
     "derrame",
     "derrame-extenso"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C07-03"
    ]
   },
   {
    "id": "23.8",
    "t": "Registro e información para soporte",
    "p": "Formlabs indica la información que acelera la atención de un caso. Conviene registrarla desde el primer síntoma.",
    "items": [
     "Cargue los registros de diagnóstico (diagnostic logs) de la impresora [oficial]",
     "Indique el nombre de serie de la impresora (formato Form4-AdjetivoAnimal), visible en el panel trasero o al tocar el icono de la impresora en Home; no lo publique en documentos de acceso abierto [oficial]",
     "Describa los pasos de solución ya intentados, por ejemplo «reorienté el modelo e inspeccioné el tanque sin ver daños» [oficial]",
     "Indique la formulación de la resina y el número de lote, ubicado dentro del faldón del cartucho [oficial]",
     "Indique el espesor de capa (Queue en la pantalla Home) y adjunte los archivos FORM correspondientes [oficial]",
     "Indique los intentos previos de imprimir la pieza y cuáles tuvieron éxito [oficial]",
     "Mantenga una bitácora por equipo con fecha, responsable, tarea, resultado y estado (Al día, Próximo a vencer, Vencido, Pendiente de inspección, Requiere servicio técnico) [ACP]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C07-02"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "23.1",
    "m": "mantenimiento"
   }
  ]
 },
 {
  "n": 24,
  "id": "limpieza-general",
  "icon": "spray",
  "nivel": "Operador capacitado",
  "titulo": "Limpieza general, exterior, sensores y ventilación",
  "resumen": "Productos y métodos autorizados para la cubierta, la carcasa, la pantalla, los puertos, los filtros de aire, la cámara y los sensores accesibles de la Form 4, con una tabla de productos permitidos y prohibidos por superficie.",
  "secciones": [
   {
    "id": "24.1",
    "t": "Materiales de limpieza autorizados",
    "p": "Use solo los materiales que Formlabs indica para cada superficie. En superficies ópticas, la mínima limpieza es la mejor limpieza.",
    "items": [
     "Suministros adicionales recomendados para el espacio de trabajo: IPA de 90 % o más y/o TPM, toallas de papel de baja pelusa, paño de microfibra no abrasivo, guantes de nitrilo, PEC*PADs y gafas de seguridad [oficial]",
     "Suministros para derrames: guantes de nitrilo, agua y jabón, toallas de baja pelusa o paños de microfibra desechables, IPA limpio (70 % o más), hisopos de algodón, PEC*PADs, Novus 1 Plastic Clean & Shine o limpiador de plásticos similar, espátula plástica, linterna y jeringas o goteros desechables [oficial]",
     "Para la release texture se requiere IPA de 90 % o más, no reciclado, y toallitas no abrasivas [oficial]",
     "Use guantes de nitrilo o neopreno (no de látex) al manipular resina líquida, componentes o piezas sin lavar [oficial]",
     "Para retirar resina de la piel, lave con abundante agua y jabón; nunca use IPA, desinfectante de manos con alcohol ni otros solventes [oficial]",
     "No use espátulas metálicas sobre la carcasa ni herramientas metálicas o afiladas sobre la película del tanque o la release texture [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "El IPA es inflamable: úselo y almacénelo lejos de fuentes de ignición, en recipientes etiquetados y sellados, y consulte la SDS del proveedor [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
    ],
    "fotos": [
     "C03-03"
    ]
   },
   {
    "id": "24.2",
    "t": "Cubierta naranja",
    "p": "La cubierta naranja protege la resina de la luz ambiente y la release texture del polvo. El artículo oficial de derrames de la Form 4 indica limpiarla con agua y jabón.",
    "items": [
     "Inspeccione el interior y el exterior de la cubierta naranja [oficial]",
     "Limpie la resina líquida con toallas de papel humedecidas con agua y jabón [oficial]",
     "Mantenga la cubierta cerrada cuando no use la impresora, para proteger la release texture del polvo [oficial]",
     "Si no puede limpiar un derrame de inmediato, mantenga la cubierta cerrada para evitar que la luz ambiente cure la resina [oficial]",
     "En la Form 2, Formlabs advierte que el IPA u otros químicos pueden agrietar la cubierta de policarbonato y recomienda solo Novus 1 o un limpiador de plásticos similar; el artículo de la Form 4 no repite esa advertencia, pero tampoco indica IPA para la cubierta [oficial]",
     "No use IPA ni otros solventes sobre la cubierta naranja de la Form 4; use agua y jabón o Novus 1 [ACP]",
     "Material exacto de la cubierta de la Form 4 y compatibilidad con otros limpiadores: no indicados en las fuentes consultadas [verificar]",
     "Abrir la cubierta durante la impresión pausa el trabajo por seguridad (Error 1.1.17); ciérrela para continuar [oficial]",
     "Si la cubierta se cierra sola o queda desalineada, las bisagras pueden haber fallado; su sustitución es una reparación (capítulo 28) [tecnico]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No limpie la cubierta naranja con IPA, acetona ni limpiadores abrasivos [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-After-a-Resin-Spill/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-cover-hinges/"
    ],
    "fotos": [
     "C02-05"
    ]
   },
   {
    "id": "24.3",
    "t": "Carcasa y pantalla táctil",
    "items": [
     "Absorba la resina líquida de la carcasa con toques de toalla de papel, sin esparcirla [oficial]",
     "Si la resina se curó sobre la carcasa, ráspela con una espátula plástica; una espátula metálica puede rayarla [oficial]",
     "Limpie los restos de resina de las superficies externas con agua y jabón [oficial]",
     "Pantalla táctil: inspecciónela y limpie la resina líquida con un paño de microfibra humedecido con una pequeña cantidad de IPA [oficial]",
     "La pantalla es táctil, de 7 pulgadas y 1280 × 800 píxeles; si deja de responder o se daña, su sustitución es una reparación [tecnico]",
     "La ranura izquierda del tanque de la Form 4 desvía los derrames hacia fuera de la impresora; revise esa zona de la carcasa después de cada derrame [oficial]",
     "Para el polvo, limpie la carcasa con un paño de microfibra seco o ligeramente humedecido con agua; frecuencia propuesta: semanal [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/"
    ],
    "fotos": [
     "C03-01"
    ]
   },
   {
    "id": "24.4",
    "t": "Puertos, conectores y cable de alimentación",
    "items": [
     "Inspeccione los puertos USB y Ethernet, el conector de alimentación y el interruptor de la parte trasera por contaminación con resina [oficial]",
     "Si es necesario, limpie los contactos con hisopos de algodón y una pequeña cantidad de IPA, con la impresora desconectada [oficial]",
     "Deje secar por completo todos los componentes antes de reconectar la impresora a la alimentación [oficial]",
     "Requisitos de alimentación: 100–240 VAC, máximo 4,8 A, 50/60 Hz, 480 W [oficial]",
     "Nunca retire paneles con la impresora enchufada ni la reconecte con paneles desmontados; espere cinco minutos tras desconectarla antes de intervenir [oficial]",
     "Inspeccione el cable de alimentación (aislamiento, enchufe y tensión mecánica) en la inspección mensual; no use la impresora con un cable dañado [ACP]",
     "El Error 1.1.40 indica que la fuente entrega una tensión menor que la esperada; la sustitución de la fuente es una reparación [tecnico]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "24.5",
    "t": "Filtro de malla trasero",
    "p": "El filtro de malla trasero está junto al interruptor de alimentación, se fija con imanes y cubre la toma de aire de la LPU. Mantenerlo limpio evita que la LPU y la resina se sobrecalienten.",
    "items": [
     "Si es necesario, mueva la impresora para acceder a la parte trasera [oficial]",
     "Retire el filtro de malla, que se sujeta magnéticamente [oficial]",
     "Aspírelo hasta que quede libre de residuos [oficial]",
     "Si no se puede limpiar, sustitúyalo [oficial]",
     "Vuelva a colocarlo alineado con las rejillas de la toma de aire [oficial]",
     "Formlabs indica limpiarlo «regularmente», sin intervalo; también es un paso de solución para el Error 1.3.3 (resina sobrecalentada) y el Error 1.5.1 (Backlight Unit sobrecalentada) [oficial]",
     "Inspeccione y aspire el filtro mensualmente, o antes si hay polvo u obras cerca del local [ACP]"
    ],
    "guias": [
     "limpiar-filtro-malla"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-12"
    ]
   },
   {
    "id": "24.6",
    "t": "Filtro del ventilador de la LPU, ventiladores y rejilla inferior",
    "items": [
     "El filtro del ventilador de la LPU impide que el polvo contamine el sistema óptico; un filtro sucio puede afectar la calidad de impresión [oficial]",
     "Para limpiarlo, retírelo según la guía de sustitución, aspire ambos lados y reinstálelo; si no se puede limpiar, sustitúyalo [oficial]",
     "Acceso: retirar el panel izquierdo (cuatro tornillos, destornillador hexagonal de 2,5 mm); el filtro está junto al ventilador y tiene una lengüeta blanca; tiempo estimado 15 minutos [tecnico]",
     "Sujete el filtro por su marco metálico sin tocar el medio filtrante; debe entrar en su alojamiento sin resistencia [oficial]",
     "Compruebe que la rejilla del ventilador en la base de la impresora esté libre de residuos o resina curada [oficial]",
     "Errores de ventiladores: 1.1.32 (LPU), 1.1.33 y 1.1.54–1.1.56 (Backlight Unit) y 1.1.34 (fuente); seguir usando la impresora puede dañar el componente [oficial]",
     "Ante un error de ventilador, reinicie y verifique el firmware; si persiste, la sustitución del ventilador o del componente es una reparación [tecnico]",
     "Respete el espacio mínimo de acceso de 40,7 × 47,8 × 84,4 cm y no obstruya las tomas de aire [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C04-13",
     "C24-01"
    ]
   },
   {
    "id": "24.7",
    "t": "Cámara y sensores accesibles",
    "items": [
     "La Form 4 tiene seis sensores: calentamiento de resina con medición infrarroja de temperatura, Ultrasonic Resin Level Sense (nivel de resina), sensor de fuerza del eje Z, celda de carga del cartucho, sensor de nivelación y cámara [oficial]",
     "La cámara está a la izquierda de la torre del eje Z y apunta a la plataforma y al tanque; puede desactivarse, cubrirse o retirarse [oficial]",
     "Procedimiento oficial de limpieza del lente de la cámara: no encontrado en las fuentes [verificar]",
     "Si el lente se ensucia, retire el polvo con una pera de aire y no aplique solventes hasta confirmar el método con soporte [ACP]",
     "La activación de la cámara y el envío de fotos a Formlabs se ajustan en la configuración de privacidad; aplique la política de seguridad informática de la ACP [ACP]",
     "Detección de plataforma: un émbolo en la esquina superior derecha del soporte debe sobresalir 4–5 mm; si se atasca, siga el procedimiento del Error 1.6.14 y nunca lo recorte sin la herramienta de recorte [oficial]",
     "Los cartuchos de la Form 4 no usan chip de contactos; llevan etiquetas RFID que no deberían requerir mantenimiento [oficial]",
     "Si la impresora indica falta de nivel (Error 1.4.1) estando físicamente nivelada, recalibre el acelerómetro según la guía oficial [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
    ],
    "fotos": [
     "C08-06",
     "C24-02"
    ]
   },
   {
    "id": "24.8",
    "t": "Tabla de productos por superficie",
    "p": "Referencia rápida para el puesto de trabajo. Las celdas marcadas [ACP] son propuestas institucionales.",
    "items": [
     "Ante una superficie no listada, no improvise solventes: consulte a soporte [ACP]",
     "Para resina sobre superficies fuera de la impresora, Formlabs indica agua y jabón y, si usa IPA u otro solvente, probarlo antes en una zona poco visible [oficial]",
     "Las frecuencias oficiales «según necesidad» se programan en el calendario solo como propuesta [ACP]",
     "Imprima esta tabla y colóquela junto a la impresora [ACP]"
    ],
    "tabla": {
     "cab": [
      "Componente",
      "Producto autorizado",
      "Herramienta",
      "Frecuencia",
      "Producto prohibido",
      "Fuente"
     ],
     "filas": [
      [
       "Cubierta naranja",
       "Agua y jabón; Novus 1 o limpiador de plásticos similar",
       "Toalla de papel de baja pelusa o microfibra",
       "Tras derrame [oficial]; polvo: semanal [ACP]",
       "IPA y otros solventes [ACP]; abrasivos",
       "Cleaning after a resin spill (Form 4); Form 2 (advertencia sobre policarbonato)"
      ],
      [
       "Carcasa",
       "Agua y jabón",
       "Toalla de papel; espátula plástica para resina curada",
       "Tras derrame [oficial]; polvo: semanal [ACP]",
       "Espátula metálica [oficial]",
       "Cleaning after a resin spill (Form 4)"
      ],
      [
       "Pantalla táctil",
       "Pequeña cantidad de IPA",
       "Paño de microfibra",
       "Si hay resina [oficial]",
       "Abrasivos [ACP]",
       "Cleaning after a resin spill (Form 4)"
      ],
      [
       "Puertos y conector de alimentación",
       "Pequeña cantidad de IPA",
       "Hisopos de algodón",
       "Si hay contaminación [oficial]",
       "Limpiar con la impresora enchufada [oficial]",
       "Cleaning after a resin spill (Form 4)"
      ],
      [
       "Filtro de malla trasero",
       "Ninguno (en seco)",
       "Aspiradora",
       "Regularmente [oficial]; mensual [ACP]",
       "Líquidos [ACP]",
       "Cleaning the rear mesh filter (Form 4)"
      ],
      [
       "Filtro del ventilador de la LPU",
       "Ninguno (en seco)",
       "Aspiradora; destornillador hexagonal de 2,5 mm",
       "Según necesidad [oficial] [tecnico]",
       "Tocar el medio filtrante [oficial]",
       "Replacing the Form 4 LPU fan filter"
      ],
      [
       "Release texture (LPU)",
       "IPA de 90 % o más, no reciclado",
       "Toallita no abrasiva o PEC*PAD; pera de aire; espátula plástica para resina curada",
       "Según necesidad [oficial]",
       "Otros limpiadores (dañan el recubrimiento antirreflejo); herramientas afiladas [oficial]",
       "Cleaning the release texture (Form 4)"
      ],
      [
       "Película del tanque",
       "IPA limpio",
       "Paño sin pelusa o PEC*PAD; espátula plástica",
       "Entre impresiones [oficial]",
       "Toallas de papel, abrasivos y herramientas metálicas [oficial]",
       "Inspecting and cleaning resin tanks (Form 4)"
      ],
      [
       "Plataforma",
       "IPA",
       "Toallas de papel; rascador",
       "Entre impresiones [oficial]",
       "Dejar resina expuesta a la luz [oficial]",
       "Schedule of maintenance (Form 4)"
      ],
      [
       "Husillo del eje Z",
       "Grasa de litio Rheolube 362HB o similar para rodamientos de bolas",
       "Herramienta de limpieza de roscas; aplicador; toallas de papel",
       "Según necesidad [oficial]",
       "Otros lubricantes no indicados [ACP]",
       "Cleaning and lubricating the Z-axis lead screw (Form 4)"
      ],
      [
       "Cámara",
       "Por verificar [verificar]",
       "Pera de aire [ACP]",
       "Si hay suciedad [ACP]",
       "Solventes hasta confirmar [ACP]",
       "Sin procedimiento oficial"
      ],
      [
       "Bisagras de la cubierta",
       "Ninguno (no se indica lubricación)",
       "Kit de sustitución [tecnico]",
       "Si fallan [oficial]",
       "Lubricantes [ACP]",
       "Replacing the Form 4 cover hinges"
      ]
     ],
     "nota": "Celdas [ACP]: propuestas institucionales. Resto: artículos oficiales de Formlabs indicados."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-After-a-Resin-Spill/",
     "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-cover-hinges/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "C02-04"
    ]
   }
  ]
 },
 {
  "n": 25,
  "id": "mant-tanque-mezclador",
  "icon": "tank",
  "nivel": "Operador capacitado",
  "titulo": "Mantenimiento del tanque y del mezclador",
  "resumen": "Inspección de la película, tipos de daño, retiro de residuos, limpieza de bandas de desgaste, cuidado del mezclador, almacenamiento sin contaminación cruzada y criterios de sustitución basados en desgaste y uso.",
  "secciones": [
   {
    "id": "25.1",
    "t": "Componentes y control de uso del tanque",
    "items": [
     "La base del tanque es una película transparente compuesta de dos capas; la luz atraviesa esta película para curar la resina [oficial]",
     "El tanque tiene dos bandas de desgaste montadas sobre la película que la protegen del mezclador [oficial]",
     "Vida estimada: más de 75 000 capas con cualquier material Formlabs (por ejemplo, unas 190 impresiones de un modelo de 39 mm de alto a 100 µm); la vida real depende de las capas impresas, el desgaste físico y los daños accidentales [oficial]",
     "El Error 1.6.11 indica que el tanque superó su vida recomendada; considere sustituirlo [oficial]",
     "Dashboard permite seguir el uso de resina y de tanques; su uso requiere conexión a la nube y autorización de seguridad informática [oficial] [ACP]",
     "Formlabs recomienda sustituir el mezclador cada vez que se sustituye el tanque [oficial]",
     "Lleve un registro por tanque: identificador, material, fecha de primer uso, impresiones o capas, incidentes y estado [ACP]",
     "No asigne al tanque una fecha de caducidad fija: decida su sustitución por desgaste, uso y resultados de impresión [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C04-03"
    ]
   },
   {
    "id": "25.2",
    "t": "Herramientas: qué puede tocar la película y qué no",
    "p": "La película del tanque se daña con facilidad. Distinga siempre las herramientas que pueden tocarla de las que nunca deben usarse.",
    "items": [
     "Aplique la fuerza mínima y no use las esquinas de la espátula para escarbar bajo la impresión [oficial]",
     "Limpie la espátula después de cada uso: a mano con IPA limpio en una toalla de papel, o en la Form Wash durante 5 minutos (más si el solvente está muy usado); déjela secar al aire [oficial]",
     "Sujete el tanque por las asas laterales y con guantes para no contaminar ni dañar su cara inferior [oficial]",
     "Guarde la espátula del tanque separada de las herramientas metálicas del Finish Kit e identifíquela como «solo película» [ACP]"
    ],
    "tabla": {
     "cab": [
      "Herramienta o material",
      "¿Puede tocar la película?",
      "Uso indicado",
      "Fuente"
     ],
     "filas": [
      [
       "Espátula plástica del tanque (incluida)",
       "Sí, con fuerza mínima y de plano",
       "Inspeccionar la película y retirar resina curada lateralmente con el borde plano",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "Paño sin pelusa con IPA limpio",
       "Sí",
       "Limpiar la película y su cara inferior con el tanque vacío",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "PEC*PAD con IPA limpio",
       "Sí",
       "Limpiar la película",
       "Resin tank damage and wear"
      ],
      [
       "Lámina de limpieza (Print cleaning sheet)",
       "Sí, se imprime sobre la película",
       "Atrapar residuos después de un fallo",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "Filtro de pintura fino (190 micras)",
       "No; se usa con la resina vertida",
       "Filtrar la resina",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "Herramientas metálicas",
       "No",
       "Prohibidas: pueden dañar la película y causar fallos o derrames",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "Herramientas afiladas o esquinas de la espátula",
       "No",
       "Prohibidas: causan surcos y perforaciones",
       "Resin tank damage and wear"
      ],
      [
       "Toallas de papel o limpiadores abrasivos",
       "No",
       "Prohibidos sobre la película: la rayan",
       "Inspecting and cleaning resin tanks"
      ],
      [
       "Dedos o manos",
       "No",
       "No toque directamente la base del tanque",
       "Resin tank damage and wear"
      ]
     ],
     "nota": "Las toallas de papel sí se usan para la espátula y para la plataforma, nunca sobre la película."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "25.3",
    "t": "Inspección de la película y tipos de daño",
    "p": "Inspeccione el tanque entre impresiones y antes de guardarlo. El daño en una o ambas capas de la película puede afectar la calidad o causar un derrame.",
    "items": [
     "Use la espátula plástica para comprobar al tacto si hay resina curada sobre la película [oficial]",
     "Revise debajo de las bandas de desgaste, a lo largo del borde de la película [oficial]",
     "Verifique que no haya resina atrapada entre las dos capas de la película; si ocurre, el tanque queda inutilizable [oficial]",
     "Inspeccione el marco plástico: puede agrietarse por impactos o fuerza excesiva [oficial]",
     "Ante dudas sobre un daño, contacte a Formlabs Support [oficial]"
    ],
    "tabla": {
     "cab": [
      "Daño",
      "Aspecto o causa",
      "Acción"
     ],
     "filas": [
      [
       "Abolladuras",
       "La plataforma presiona impresiones contra residuos anteriores.",
       "No deberían afectar la calidad; si la afectan, imprima en otra zona con la herramienta Layout de PreForm o sustituya el tanque."
      ],
      [
       "Rayado por el mezclador",
       "Rayas cosméticas cuando el mezclador toca una zona elevada de la película por residuos.",
       "No debería afectar la impresión; confirme que las bandas de desgaste estén presentes y bien instaladas."
      ],
      [
       "Surcos y perforaciones",
       "Atraviesan ambas capas; causas: herramientas afiladas, fuerza excesiva, fallos, residuos en el tanque o entre tanque y LPU, tocar la base.",
       "Desechar y sustituir de inmediato: riesgo de fuga y daño a la impresora."
      ],
      [
       "Rayones",
       "Limpiar la película con materiales distintos de paños sin pelusa.",
       "Limpiar solo con IPA limpio y PEC*PAD; sustituir si afecta la calidad."
      ],
      [
       "Cavitación",
       "Puntos o formas de copo de unos 1 mm por imprimir repetidamente detalles pequeños en la misma zona.",
       "Si se nota en las piezas, imprimir en otra región; alternar regiones con regularidad."
      ]
     ],
     "nota": "Resumen de Resin tank damage and wear (Form 4 and Form 4L generation)."
    },
    "guias": [
     "inspeccionar-tanque",
     "identificar-tanque-danado"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "C11-02",
     "C11-04",
     "C11-03"
    ]
   },
   {
    "id": "25.4",
    "t": "Retiro de residuos tras una impresión fallida",
    "items": [
     "Un fallo puede dejar trozos de resina parcialmente curada flotando o resina dura adherida a la película; retírelos a mano o con una lámina de limpieza [oficial]",
     "La lámina de limpieza tarda de 2 a 15 segundos según el material; todas las resinas Formlabs tienen una duración predefinida [oficial]",
     "Desde el firmware 1.15.0 puede fijarse un tiempo personalizado por resina con Edit; el máximo equivale a una exposición de 5000 mJ/cm² [oficial]",
     "Requisitos: impresora en Idle (inactiva), tanque afectado instalado y bloqueado, sin mezclador, plataforma ni cartucho; luego Maintenance › Print cleaning sheet (Mantenimiento › Imprimir lámina de limpieza) › Start [oficial]",
     "Formlabs recomienda el soporte de lámina de limpieza (cleaning sheet holder), imprimible en cualquier material y colocado en el centro del borde derecho de la LPU [oficial]",
     "Para retirarla no saque el tanque: levante el soporte, o una esquina con la espátula plástica, y despegue la lámina; si cuesta, reimprímala para que sea más resistente [oficial]",
     "Retirar la lámina puede desprender las bandas de desgaste: límpielas y reinstálelas [oficial]",
     "Si quedan fragmentos, filtre la resina con un filtro de pintura fino de 190 micras [oficial]",
     "Formlabs indica que la lámina curada puede desecharse con la basura; en la ACP, deséchela según la normativa local y el procedimiento institucional de residuos [ACP]"
    ],
    "guias": [
     "imprimir-lamina-limpieza",
     "retirar-impresion-fallida"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
    ],
    "fotos": [
     "C33-02"
    ]
   },
   {
    "id": "25.5",
    "t": "Limpieza de bandas de desgaste, película y exterior",
    "items": [
     "Bandas de desgaste: con guantes, retire el tanque y luego el mezclador sin derramar; extraiga la banda y límpiela con IPA limpio en una toallita no abrasiva sin pelusa; déjela secar al aire [oficial]",
     "Reinstale cada banda alineando los puntos de montaje centrales con sus orificios; los puntos exteriores encajan con un clic; monte ambas bandas [oficial]",
     "Coloque el mezclador y verifique que se desliza libremente sobre las bandas [oficial]",
     "Película: vacíe la resina en un recipiente opaco; con el tanque vacío sobre una superficie limpia y plana, limpie con IPA limpio en un paño sin pelusa hasta que no queden vetas [oficial]",
     "Cara inferior de la película: coloque el tanque vacío boca abajo sobre una superficie limpia y plana y limpie del mismo modo [oficial]",
     "Exterior: limpie con un paño sin pelusa e IPA limpio; mantenga los costados limpios y la base sin resina ni residuos, porque contacta la LPU [oficial]",
     "No use toallas de papel ni limpiadores abrasivos sobre la película [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No permita que la resina quede atrapada o se cure entre las dos capas de la película: el tanque queda inutilizable [oficial]"
     }
    ],
    "guias": [
     "limpiar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
    ],
    "fotos": [
     "C11-01",
     "C04-04"
    ]
   },
   {
    "id": "25.6",
    "t": "Mezclador: inspección, limpieza y reensamblaje",
    "items": [
     "El mezclador tiene dos piezas: el cuerpo, que va dentro del tanque, y el brazo, que lo une a la impresora [oficial]",
     "Para reensamblarlo, coloque el cuerpo con las dos muescas redondas hacia arriba, inserte los pernos del brazo (solo encajan en una orientación) y gire el brazo a la vertical [oficial]",
     "Al cambiar de resina, desenganche y retire el mezclador, límpielo con IPA o TPM y déjelo secar por completo; con TPM puede requerir secado manual [oficial]",
     "Para pasarlo a otro material, lávelo antes con solvente limpio durante 5–10 minutos, por ejemplo en la Form Wash [oficial]",
     "Ante el Error 1.1.6 (el mezclador detectó residuos), revise daños o residuos en el mezclador, la limpieza del borde del tanque por donde se desliza y que el brazo esté totalmente asentado en el cuerpo [oficial]",
     "Si el error persiste, apague la impresora y mueva el mezclador a mano para notar cambios de resistencia; si persisten sin tanque, la sustitución del conjunto de accionamiento del mezclador es una reparación [tecnico]",
     "Ante el Error 1.8.1 (mezclador no detectado), compruebe que esté insertado y enganchado [oficial]",
     "Sustituya el mezclador si está dañado y siempre que sustituya el tanque [oficial]"
    ],
    "guias": [
     "limpiar-mezclador",
     "diagnosticar-mezclador",
     "instalar-mezclador",
     "retirar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C04-05",
     "C12-01"
    ]
   },
   {
    "id": "25.7",
    "t": "Almacenamiento y prevención de contaminación cruzada",
    "items": [
     "Use un tanque distinto para cada tipo de resina [oficial]",
     "Para uso biocompatible, dedique tanque, plataforma y equipo de acabado [oficial]",
     "Antes de guardar el tanque, inspecciónelo por daños y desgaste y cúbralo con su tapa [oficial]",
     "Los tanques de la Form 4 se apilan en plano; no coloque un tanque sobre otro objeto, porque la película puede dañarse [oficial]",
     "Para almacenamiento prolongado, vierta la resina en un recipiente opaco aparte; Formlabs recomienda botellas de boca ancha de HDPE o polipropileno [oficial]",
     "No vierta resina de vuelta al cartucho: puede contaminarlo [oficial]",
     "Es buena práctica mezclar a mano la resina que lleva varias semanas en el tanque, con la espátula o un utensilio de esquinas redondeadas [oficial]",
     "Para usar un tanque con una resina distinta de la programada, siga el artículo oficial de reprogramación de tanques de la Form 4 [oficial]",
     "Guarde tanques y mezcladores en un estante dedicado, a la sombra, entre 10 y 25 °C y etiquetados por material [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Reprogramming-a-resin-tank-Form-4-generation/"
    ],
    "fotos": [
     "G-retirar-tanque-04"
    ]
   },
   {
    "id": "25.8",
    "t": "Sustitución, eliminación y verificación antes de reinstalar",
    "items": [
     "Sustituya el tanque ante perforaciones, cortes, arrugas o surcos; desgaste que afecte la calidad; o fallos que solo ocurren con ese tanque [oficial]",
     "Para desecharlo: guantes nuevos; retire la plataforma; saque el tanque sujetándolo por las paredes; trasvase la resina (fíltrela si tiene residuos); limpie el tanque con toalla de papel; cure los restos al sol o con luz UV; deséchelo según la normativa local [oficial]",
     "La resina líquida, disuelta en solvente o parcialmente curada puede clasificarse como residuo peligroso; consulte la SDS y a las autoridades locales [oficial]",
     "Antes de reinstalar: base limpia y seca, bandas de desgaste instaladas, mezclador que se desliza libremente y exterior sin resina [oficial]",
     "Inserte el tanque presionando sus costados con los pulgares y cierre ambos seguros, para evitar los Errores 1.6.9 y 1.6.12 [oficial]",
     "Si un Error 1.1.6 o 1.1.7 persiste con tanque y plataforma limpios, pruebe con otro tanque [oficial]",
     "Registre la baja del tanque, la causa y las capas o impresiones acumuladas en la bitácora de tanques [ACP]"
    ],
    "guias": [
     "sustituir-tanque",
     "instalar-tanque"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Disposing-of-resin-tanks/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C16-07"
    ]
   }
  ]
 },
 {
  "n": 26,
  "id": "mant-plataforma",
  "icon": "platform",
  "nivel": "Operador capacitado",
  "titulo": "Mantenimiento de la plataforma",
  "resumen": "Limpieza, inspección, sujeción, alineación con la LPU, uso de la Flex Build Platform, almacenamiento y criterios de sustitución de la plataforma de impresión de la Form 4.",
  "secciones": [
   {
    "id": "26.1",
    "t": "Tipos de plataforma y compatibilidad",
    "items": [
     "La Form 4 puede usar la plataforma estándar o la Form 4 Flex Build Platform [oficial]",
     "La Flex Build Platform tiene dos piezas: el cuerpo y la superficie de impresión, unidas con imanes en los canales de alineación y en la cara superior del cuerpo [oficial]",
     "La superficie de la Flex se flexiona al empujar hacia dentro las lengüetas de liberación, lo que suelta las piezas [oficial]",
     "La Flex no es compatible con Durable Resin, Flexible 80A Resin ni Elastic 50A Resin; con ellas use la plataforma estándar [oficial]",
     "La Flex está aprobada para aplicaciones biocompatibles con resinas Formlabs; para el cumplimiento total no debe usarse con otras resinas [oficial]",
     "Las plataformas de la Form 4 se almacenan en plano y son apilables [oficial]",
     "Identifique cada plataforma (estándar o Flex, número interno y uso biocompatible si aplica) para registrar su alineación y su estado [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "C13-01"
    ]
   },
   {
    "id": "26.2",
    "t": "Limpieza después de imprimir",
    "items": [
     "Entre impresiones, inspeccione la superficie de impresión por resina líquida, pegajosidad o resina curada; tiempo estimado 0,1 h [oficial]",
     "Retire la resina líquida o la pegajosidad con IPA y toallas de papel [oficial]",
     "Retire la resina curada con un rascador [oficial]",
     "Retire la plataforma antes que los demás consumibles para no gotear resina sobre la LPU [oficial]",
     "Limpie la resina de la placa: la luz ambiente puede curarla y causar problemas de adherencia [oficial]",
     "Ante los Errores 1.7.2 o 1.7.3 (residuos detectados durante el pre-impreso), retire con un rascador la resina curada de la plataforma y reintente [oficial]",
     "Con la Flex, lave las piezas con la plataforma completa y libérelas después del lavado [oficial]",
     "Antes de imprimir, la plataforma debe estar limpia y seca [oficial]",
     "Use el rascador solo sobre la plataforma, nunca sobre la película del tanque ni sobre la release texture [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "Use guantes al manipular piezas y superficies contaminadas con resina líquida o solvente [oficial]"
     }
    ],
    "guias": [
     "limpiar-plataforma",
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/",
     "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
    ],
    "fotos": [
     "C13-01"
    ]
   },
   {
    "id": "26.3",
    "t": "Inspección y desgaste",
    "items": [
     "Revise la plataforma en busca de residuos o daños como rayones profundos o rebabas; límpiela o sustitúyala si es necesario (pasos de los Errores 1.1.6 y 1.1.7) [oficial]",
     "Flex: compruebe que la superficie esté plana y alineada con el cuerpo [oficial]",
     "Flex: accione las lengüetas más cercanas a usted y verifique que las dos varillas de alineación estén asentadas en sus canales [oficial]",
     "Flex: la resina bajo la superficie puede curvarla y provocar falsos errores de residuos (grupo de errores 7, por ejemplo 1.7.2); limpie ambas caras de la superficie [oficial]",
     "Imprimir con una Flex mal ensamblada puede dañar la plataforma, el tanque o la impresora [oficial]",
     "Vida útil de la plataforma o de la superficie Flex: no indicada en las fuentes [verificar]",
     "Inspeccione la superficie de impresión con luz rasante en la revisión mensual y registre rayones o rebabas [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C13-03",
     "C13-06"
    ]
   },
   {
    "id": "26.4",
    "t": "Sujeción y detección de la plataforma",
    "items": [
     "Para retirarla, levante el seguro de la plataforma y extráigala [oficial]",
     "El émbolo de detección está en la esquina superior derecha del soporte; en estado normal sobresale 4–5 mm [oficial]",
     "Si aparece el Error 1.6.14 (no se detecta la plataforma) con una plataforma limpia insertada, puede tocar Ignore (Ignorar) para continuar [oficial]",
     "Si el émbolo está atascado, empújelo con la mano, reinicie, verifique el firmware y revise el interruptor de límite en U, según el artículo de errores [oficial]",
     "No recorte el émbolo sin la herramienta de recorte: cortar de más rompe la detección de forma permanente [oficial]",
     "La plataforma de la Form 4 tiene dos tornillos de alineación en el lado derecho (llave hexagonal de 4 mm); no los afloje salvo durante la alineación [oficial]",
     "Antes de cada impresión, verifique que la plataforma quedó asentada y el seguro cerrado [ACP]"
    ],
    "guias": [
     "instalar-plataforma",
     "retirar-plataforma"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "C04-08",
     "C13-02"
    ]
   },
   {
    "id": "26.5",
    "t": "Alineación (paralelismo) con la LPU",
    "items": [
     "La impresora viene precalibrada; Align build platform es una función avanzada de solución de problemas [oficial]",
     "Formlabs recomienda usarla ante sobrecompresión, falta de adherencia o después de sustituir la LPU [oficial]",
     "Herramientas: cuatro calzas de alineación y llave hexagonal de 4 mm, ubicadas en el tool caddy (estuche de herramientas) [oficial]",
     "La plataforma debe estar totalmente libre de resina: toca la textura de la LPU durante la alineación [oficial]",
     "Resumen: firmware actualizado; impresora en Idle; retirar plataforma, tanque tapado, mezclador y cartucho; Settings › Tools › Align build platform; calzas en las esquinas de la LPU; aflojar 1–2 vueltas los dos tornillos; cerrar la cubierta; presionar la plataforma plana y apretar en dos pasadas [oficial]",
     "La alineación restablece el desplazamiento Z fijado en Z-Axis Fine Tuning [oficial]",
     "Pequeñas diferencias entre plataformas pueden requerir alinear cada una; repita la alineación al cambiar de plataforma si investiga esos problemas [oficial]",
     "Al terminar, devuelva las calzas al tool caddy, reinstale los consumibles e imprima modelos pequeños de prueba [oficial]"
    ],
    "guias": [
     "ajustar-paralelismo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "C13-07",
     "C13-08",
     "C13-09"
    ]
   },
   {
    "id": "26.6",
    "t": "Retiro de piezas de la Flex Build Platform",
    "items": [
     "Retire la plataforma de la impresora y lave las piezas adheridas con el solvente elegido [oficial]",
     "Piezas grandes: tras lavar, monte la plataforma en el soporte (jib) con las piezas hacia arriba y empuje poco a poco con los pulgares las lengüetas más cercanas [oficial]",
     "Piezas pequeñas: coloque la plataforma de lado con las piezas hacia fuera, cúbralas con una toalla de papel y presione las dos lengüetas superiores hacia el centro [oficial]",
     "Piezas grandes o frágiles: apoye la plataforma plana, sujete la pieza con una mano y empuje una lengüeta a la vez [oficial]",
     "Para facilitar la liberación, oriente los modelos perpendiculares al eje de flexión (frente de la plataforma) [oficial]",
     "Las piezas de 3 cm o menos pueden no soltarse: agrúpelas con balsas superpuestas (Overlap Rafts) y evite las mini-balsas [oficial]",
     "Si piezas rectangulares macizas impresas directamente desacoplan la superficie o se deforman, use balsas de soporte y reoriente [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "No apunte la superficie de la Flex hacia la cara: piezas o residuos pueden salir despedidos [oficial]"
     }
    ],
    "guias": [
     "retirar-piezas"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C15-02",
     "C13-05"
    ]
   },
   {
    "id": "26.7",
    "t": "Almacenamiento, sustitución y comprobación posterior",
    "items": [
     "Almacene las plataformas limpias, secas y en plano; son apilables [oficial]",
     "Mantenga una plataforma dedicada para aplicaciones biocompatibles [oficial]",
     "Sustituya la plataforma si presenta rayones profundos o rebabas que la limpieza no corrige [oficial]",
     "Criterio para sustituir solo la superficie de impresión de la Flex: no indicado en las fuentes [verificar]",
     "Tras sustituir o cambiar de plataforma, si hay problemas de adherencia, ejecute Align build platform [oficial]",
     "Comprobación posterior: imprima modelos pequeños; si los fallos persisten, contacte a soporte [oficial]",
     "No guarde plataformas con resina líquida expuestas a la luz ambiente [ACP]",
     "Registre en la bitácora la plataforma usada en cada trabajo y las alineaciones realizadas [ACP]"
    ],
    "guias": [
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ],
    "fotos": [
     "S26-01"
    ]
   }
  ]
 },
 {
  "n": 27,
  "id": "mant-optico",
  "icon": "eye",
  "nivel": "Operador capacitado",
  "titulo": "Mantenimiento del sistema óptico",
  "resumen": "Función de la Backlight Unit, el difusor, la LPU y la release texture; inspección y limpieza autorizada de la release texture, prueba Inspect optics, criterios para detener el trabajo y sustituciones reservadas al técnico autorizado.",
  "secciones": [
   {
    "id": "27.1",
    "t": "Componentes ópticos y su función",
    "p": "En la Form 4, la luz de la Backlight Unit atraviesa el difusor y la LPU antes de llegar a la película del tanque.",
    "items": [
     "Backlight Unit (unidad de retroiluminación): matriz de LED y lentes que producen y enfocan la luz que cura la resina; está en la base de la impresora [oficial]",
     "Panel difusor: situado entre la Backlight Unit y la LPU, distribuye la luz de forma uniforme y es necesario para el sistema óptico [oficial]",
     "Light Processing Unit 4 (LPU 4): contiene un panel LCD, calentadores y sensores; se monta bajo el tanque [oficial]",
     "Release texture: superficie texturizada de la LPU que evita la succión entre la película y la LPU y reduce las fuerzas de despegue; tiene un recubrimiento antirreflejo [oficial]",
     "Cualquier contaminación en la release texture puede difuminar o debilitar la luz y causar defectos de impresión [oficial]",
     "El filtro del ventilador de la LPU y el filtro de malla trasero protegen el sistema óptico del polvo [oficial]",
     "La limpieza rutinaria del operador se limita a la cara superior de la release texture; desmontar la LPU, la Backlight Unit o el difusor es trabajo técnico [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-diffuser-panel/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/"
    ],
    "fotos": [
     "C01-04",
     "C01-03"
    ]
   },
   {
    "id": "27.2",
    "t": "Orden oficial de retiro de consumibles",
    "p": "Retire siempre los consumibles antes de cualquier mantenimiento para no gotear resina sobre la release texture.",
    "items": [
     "1) Levante el seguro de la plataforma y retire la plataforma [oficial]",
     "2) Cierre la tapa de ventilación del cartucho y retire el cartucho [oficial]",
     "3) Desenganche el mezclador [oficial]",
     "4) Cubra el tanque y el mezclador, desenganche el tanque y retírelo de la impresora [oficial]",
     "Sujete el tanque por las asas laterales con guantes y déjelo sobre una superficie limpia y plana [oficial]",
     "Para inspeccionar la release texture, apague la impresora con el interruptor en la posición 0 [oficial]",
     "La herramienta Inspect optics guía en pantalla el retiro de los consumibles [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
    ],
    "fotos": [
     "C27-01"
    ]
   },
   {
    "id": "27.3",
    "t": "Inspección de la release texture",
    "items": [
     "Busque polvo, vetas de grasa, huellas dactilares o resina curada [oficial]",
     "Atenúe o apague las luces del local para obtener mejores resultados [oficial]",
     "Use siempre guantes limpios al manipular superficies ópticas [oficial]",
     "Ilumine con una fuente secundaria (linterna, LED o luz de teléfono) en el ángulo más rasante posible [oficial]",
     "Desde los bordes de los tres lados accesibles, pase la luz de un lado a otro sobre la textura [oficial]",
     "Como en la mayoría de superficies ópticas, la mínima limpieza es la mejor limpieza: limpie solo si observa contaminación [oficial]",
     "Inspeccione con linterna una vez al mes aunque no haya fallos, y antes de reanudar el uso tras periodos de inactividad [ACP]"
    ],
    "guias": [
     "limpiar-release-texture"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C01-05"
    ]
   },
   {
    "id": "27.4",
    "t": "Limpieza autorizada de la release texture",
    "p": "Materiales: guantes de nitrilo, linterna, toallitas no abrasivas e IPA de 90 % o más no reciclado. Tiempo estimado: 10 minutos.",
    "items": [
     "Use solo IPA: cualquier otra solución puede degradar el recubrimiento antirreflejo [oficial]",
     "Póngase guantes de nitrilo nuevos; sujete la toallita por arriba y empape con IPA limpio su mitad inferior [oficial]",
     "Arrastre la toallita lentamente sobre la LPU: debe tardar 20–30 segundos en recorrer su ancho [oficial]",
     "No toque la textura con la mano ni presione la toallita; con residuos cerca del borde, arrastre siempre hacia el borde [oficial]",
     "Espere a que el IPA se seque y repita hasta eliminar el contaminante [oficial]",
     "El Schedule of maintenance indica como alternativa una toallita fotográfica seca (PEC*PAD) y una pera de aire, con un poco de IPA si la contaminación cuesta, en pasadas lentas y rectas [oficial]",
     "Resina curada: no sale con IPA; deslice la espátula plástica por debajo en ángulo bajo; si cuesta, aplique IPA limpio y espere a que seque [oficial]",
     "No use herramientas afiladas, paños abrasivos ni otros solventes sobre la release texture [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "Limpiar la release texture con materiales no recomendados puede dañar la superficie y afectar la calidad de impresión [oficial]"
     }
    ],
    "guias": [
     "limpiar-release-texture"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C27-02",
     "C27-03",
     "C27-04"
    ]
   },
   {
    "id": "27.5",
    "t": "Prueba posterior y criterios para detener el procedimiento",
    "items": [
     "Tras limpiar, inserte un tanque usado con resina (sin plataforma, mezclador ni cartucho) e imprima una lámina con Maintenance › Print cleaning sheet [oficial]",
     "Retire la lámina con la espátula plástica y busque agujeros; sin agujeros, la textura está limpia [oficial]",
     "Si hay agujeros, limpie de nuevo; si la limpieza adicional no funciona, contacte a soporte [oficial]",
     "Si la contaminación no sale, deténgase y contacte a soporte con fotos de la textura iluminada con luz secundaria y la lista de pasos intentados [oficial]",
     "Daño de la textura: parece resina curada o textura faltante; suele deberse a que la plataforma aplasta residuos durante la impresión; puede desviar la luz [oficial]",
     "Si ve un daño que no puede retirar, fotografíelo y contacte a soporte; no insista con herramientas [oficial]",
     "Detenga el uso de la impresora si la textura muestra daño visible o agujeros repetidos en la lámina, hasta la evaluación de soporte [ACP]"
    ],
    "guias": [
     "imprimir-lamina-limpieza",
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "C27-05"
    ]
   },
   {
    "id": "27.6",
    "t": "Inspección de la Backlight Unit y la LPU (Inspect optics)",
    "p": "Use esta prueba ante defectos de impresión. Pruebe primero la Backlight Unit sola y luego junto con la LPU.",
    "items": [
     "Atenúe las luces y vaya a Settings › Tools › Inspect optics (Configuración › Herramientas › Inspeccionar óptica); retire los consumibles cuando se indique [oficial]",
     "Coloque una hoja de papel sobre la LPU para proteger los ojos de la luz UV y deje la cubierta abierta [oficial]",
     "Backlight only: el papel debe verse uniformemente iluminado con luz tenue; si no se ilumina, el entorno puede estar demasiado claro [oficial]",
     "Zonas oscuras aisladas indican LED fallidos en la Backlight Unit; bandas oscuras grandes o falta total de luz pueden indicar un problema de la fuente de alimentación [oficial]",
     "Pequeños puntos brillantes pueden indicar píxeles fallidos en la LPU; una luz amarillenta es normal [oficial]",
     "Backlight and LPU: el papel debe verse uniforme y más brillante que antes; si no es más brillante, parpadea o una sección no se ilumina, la LPU puede haber fallado [oficial]",
     "Pequeñas manchas oscuras cerca de los bordes indican zonas fallidas de la LPU; zonas localizadas más oscuras pueden deberse a polvo bajo la LPU [oficial]",
     "Ante resultados dudosos, contacte a soporte o al proveedor de servicio autorizado [oficial]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No mire directamente la luz UV de la Backlight Unit durante la inspección [oficial]"
     }
    ],
    "guias": [
     "diagnosticar-adhesion"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
    ],
    "fotos": [
     "C02-03",
     "C22-07",
     "C27-06"
    ]
   },
   {
    "id": "27.7",
    "t": "Polvo bajo la LPU y filtro del ventilador",
    "items": [
     "Con el tiempo, el polvo de los ventiladores puede acumularse en la cara inferior de la LPU; el filtro de admisión retiene la mayor parte, pero puede entrar por las juntas de la carcasa [oficial]",
     "Para limpiarlo hay que retirar la LPU según su guía de sustitución y limpiar la cara inferior con una toallita no abrasiva ligeramente humedecida con IPA [tecnico]",
     "Limpie el polvo visible de la cavidad y reinstale la LPU [tecnico]",
     "Limpie (aspirando ambos lados) o sustituya el filtro del ventilador de la LPU y limpie el filtro de malla trasero [oficial]",
     "Aleje la impresora de maquinaria que genere polvo [oficial]",
     "Con la LPU retirada, evite que caiga polvo o residuos en la cavidad óptica [oficial]",
     "Mantener la cubierta cerrada y los filtros limpios es la medida preventiva principal del operador [ACP]"
    ],
    "guias": [
     "limpiar-filtro-malla"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/"
    ],
    "fotos": [
     "C27-07"
    ]
   },
   {
    "id": "27.8",
    "t": "Sustitución de LPU, Backlight Unit y difusor",
    "p": "Estas sustituciones exponen la cavidad óptica y las conexiones eléctricas. Solo las realiza personal técnico autorizado siguiendo la guía oficial completa.",
    "items": [
     "Preparación común: retirar consumibles, limpiar la resina acumulada alrededor de la LPU, local ventilado y sin polvo, desenchufar y esperar cinco minutos antes de intervenir [tecnico]",
     "LPU: 15–30 minutos; destornillador hexagonal de 2,5 mm; aflojar los ocho tornillos cautivos; desconectar el cable HDMI y el del calentador del tanque; al instalar, apretar en patrón diagonal sin exceso y retirar la película protectora [tecnico]",
     "Tras sustituir la LPU: Inspect optics, Align build platform e impresión de prueba [oficial]",
     "Backlight Unit: 30 minutos; la impresora se apoya sobre su parte trasera con al menos 15 cm libres al frente; retirar los cuatro tornillos de cabeza cilíndrica (no los de cabeza redonda); desconectar el cable del driver y el del ventilador LED [tecnico]",
     "No toque las lentes expuestas; si la Backlight Unit se contamina, límpiela con un PEC*PAD con un poco de IPA y déjela secar al aire [oficial]",
     "Difusor: 30 minutos; requiere retirar la Backlight Unit; cuatro tornillos Phillips; retirar los protectores de ambas caras, manipularlo por los bordes, montarlo en su única orientación y no apretar en exceso [tecnico]",
     "Rayar el difusor puede causar fallos persistentes; si se contamina, límpielo con IPA en paño sin pelusa y déjelo secar [oficial]",
     "Deseche los componentes retirados como residuo electrónico y comparta el resultado de la prueba con soporte [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Riesgo de descarga eléctrica: nunca retire paneles con la impresora enchufada ni la reconecte con paneles desmontados [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-diffuser-panel/"
    ],
    "fotos": [
     "C27-08",
     "C27-09",
     "C27-10"
    ]
   },
   {
    "id": "27.9",
    "t": "Errores ópticos y térmicos relacionados",
    "items": [
     "Error 1.5.1 (Backlight Unit sobrecalentada): la impresión se reanuda al enfriarse; limpiar el filtro de malla, despejar la rejilla inferior y dejar enfriar 30 minutos; si persiste, reasentar el cable o sustituir la Backlight Unit [oficial] [tecnico]",
     "El texto oficial del Error 1.5.1 menciona una temperatura ambiente «inferior a 18 °C», cifra que contradice el rango de operación de 18–28 °C [verificar]",
     "Error 1.5.2 (Backlight Unit no detectada) y errores relacionados 1.5.5, 1.5.7, 1.5.9–1.5.11: seguir los pasos oficiales del artículo de errores [oficial]",
     "Error 1.5.6: la Backlight Unit estuvo encendida más de cinco minutos y la impresora la apagó como autoprotección [oficial]",
     "Error 1.3.3 (resina sobrecalentada): temperatura ambiente inferior a 28 °C, dejar enfriar el tanque 30 minutos, limpiar el filtro de malla y el filtro del ventilador de la LPU [oficial]",
     "Error 1.1.32 (ventilador de la LPU fallido): seguir usando la impresora puede dañar la LPU [oficial]",
     "Ante cualquier error óptico repetido, detenga el uso y contacte a soporte con los registros de diagnóstico [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C27-11"
    ]
   }
  ]
 },
 {
  "n": 28,
  "id": "eje-z",
  "icon": "wrench",
  "nivel": "Operador capacitado",
  "titulo": "Eje Z y sistema mecánico",
  "resumen": "Componentes del sistema de elevación de la Form 4, la única lubricación que indica Formlabs (husillo del eje Z con grasa de litio), diagnóstico de ruidos y atascos, bisagras de la cubierta y criterios para contactar a soporte.",
  "secciones": [
   {
    "id": "28.1",
    "t": "Componentes del sistema de elevación",
    "items": [
     "El conjunto del eje Z contiene el motor y el husillo que mueven el carro de la plataforma; deben estar limpios para que la plataforma se mueva con suavidad y precisión [oficial]",
     "El husillo tiene una tuerca antiholgura que con el tiempo puede degradarse y dejar residuo negro en la grasa [oficial]",
     "Un interruptor de límite del eje Z indica a la impresora la posición de inicio de la plataforma [oficial]",
     "El sensor de fuerza del eje Z controla y minimiza las fuerzas de impresión [oficial]",
     "Bajo la ranura del cartucho hay un recolector de goteo en la base de la torre que ayuda a mitigar derrames [oficial]",
     "El mezclador se mueve con un conjunto de accionamiento propio con placa codificadora [oficial]",
     "Las guías lineales del eje Z no tienen procedimiento de mantenimiento del operador en las fuentes consultadas [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ],
    "fotos": [
     "C04-09"
    ]
   },
   {
    "id": "28.2",
    "t": "Qué requiere limpieza o lubricación según Formlabs",
    "p": "Formlabs publica un único procedimiento de lubricación para la Form 4: el husillo del eje Z. No lubrique ningún otro mecanismo.",
    "items": [
     "Husillo del eje Z: limpiar y relubricar con una capa ligera de grasa de litio específica para rodamientos de bolas [oficial]",
     "Lubricante indicado: Rheolube 362HB o una grasa de litio similar específica para rodamientos de bolas [oficial]",
     "El residuo negro de la tuerca antiholgura puede hacer que el soporte de la plataforma se atasque o haga ruido durante la impresión [oficial]",
     "La tabla oficial lo trata como mantenimiento incidental: solo si la inspección detecta ruido, atascos, movimiento irregular o residuos [oficial]",
     "No aplique grasa ni aceite a guías, bisagras, mezclador, seguros ni otros mecanismos: Formlabs no lo indica [ACP]",
     "No use aceites en aerosol, lubricantes penetrantes ni grasas no indicadas sobre el husillo [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C28-06"
    ]
   },
   {
    "id": "28.3",
    "t": "Inspección del husillo (incidental)",
    "items": [
     "Retire la plataforma, el mezclador, el tanque y el cartucho [oficial]",
     "Desenchufe la impresora [oficial]",
     "Con la mano enguantada, gire el husillo del eje Z [oficial]",
     "Mientras el soporte de la plataforma sube y baja, detecte zonas con ruido o donde el carro se atasque o se mueva con menos suavidad [oficial]",
     "Inspeccione visualmente que ningún residuo u objeto obstruya el husillo o su movimiento [oficial]",
     "Tiempo estimado: 0,3 horas [oficial]",
     "Realice esta inspección cada tres meses como propuesta preventiva, además de hacerla ante ruidos o atascos [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "Las piezas móviles y los husillos presentan riesgo de aplastamiento y atrapamiento: desenchufe y apague la impresora antes de tocar el husillo [oficial]"
     }
    ],
    "guias": [
     "limpiar-husillo-z"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/"
    ],
    "fotos": [
     "C28-01"
    ]
   },
   {
    "id": "28.4",
    "t": "Limpieza del husillo",
    "p": "Suministros: herramienta de limpieza de roscas y aplicador de grasa (archivos imprimibles de Formlabs), grasa Rheolube 362HB o similar, toallas de papel y guantes de nitrilo. Tiempo estimado: 5–10 minutos.",
    "items": [
     "Prepare la impresora: retire la plataforma, el cartucho (tapa cerrada) y el tanque tapado; desenchúfela; local ventilado y sin polvo [oficial]",
     "Limpie suavemente el husillo con una toalla de papel seca [oficial]",
     "Asiente una mitad de la herramienta en las roscas superiores y cierre la otra mitad a presión; la flecha debe apuntar hacia arriba y la herramienta debe girar libremente [oficial]",
     "Gire la parte superior de la herramienta en sentido horario: baja por el husillo; continúe hasta el fondo [oficial]",
     "Retire la herramienta y vuelva a limpiar el husillo con una toalla de papel seca [oficial]",
     "Los archivos de la herramienta y del aplicador están en la carpeta de recursos de la Form 3, pero el artículo de la Form 4 los indica para esta impresora [oficial]"
    ],
    "guias": [
     "limpiar-husillo-z"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/"
    ],
    "fotos": [
     "C28-02",
     "C28-03",
     "C28-04"
    ]
   },
   {
    "id": "28.5",
    "t": "Lubricación y comprobación posterior",
    "items": [
     "Retire el aplicador de su empaque; en algunas regiones viene con un cordón de grasa ya aplicado [oficial]",
     "Si usa grasa propia, ponga una pequeña cantidad en un aplicador limpio, como un depresor lingual o un mezclador de pintura [oficial]",
     "Extienda la grasa de manera uniforme a lo largo del husillo [oficial]",
     "Cierre la puerta, conecte el cable de alimentación y deje que la impresora se inicialice [oficial]",
     "Haga una impresión de prueba: tras el pre-impreso la plataforma desciende y reparte la grasa; verifique que se mueva con suavidad, sin ruido ni atascos [oficial]",
     "Comparta el resultado del procedimiento con soporte o con el distribuidor autorizado [oficial]",
     "Si limpió el husillo con IPA tras un derrame, lubríquelo con Rheolube 362HB antes de volver a imprimir [oficial]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La grasa de litio puede causar irritación o reacción alérgica en la piel: use guantes al aplicarla [oficial]"
     }
    ],
    "guias": [
     "limpiar-husillo-z"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "C28-05",
     "C28-06"
    ]
   },
   {
    "id": "28.6",
    "t": "Diagnóstico de ruidos, atascos y errores de movimiento",
    "items": [
     "Ruido o atasco del soporte de la plataforma: inspeccione y, si hay residuo negro, limpie y lubrique el husillo [oficial]",
     "Error 1.1.1 (no se pudo llevar un motor a su posición de inicio): retire residuos del tanque o la plataforma; el error se eliminó en el firmware 1.4, por lo que si se repite debe actualizarse [oficial]",
     "Error 1.1.47 (la plataforma no vuelve al inicio): busque obstrucciones hasta la parte superior del eje Z; reasentar o sustituir el interruptor de límite es una reparación [oficial] [tecnico]",
     "Error 1.1.48 (el mezclador no vuelve al inicio): busque obstrucciones; reasentar la placa codificadora o sustituir el conjunto de accionamiento es una reparación [oficial] [tecnico]",
     "Error 1.1.6 persistente con tanque y plataforma limpios: con la impresora apagada, mueva el mezclador a mano para notar cambios de resistencia [oficial]",
     "Error 1.4.1 (impresora desnivelada): nivele la impresora; si está nivelada, recalibre el acelerómetro según la guía oficial [oficial]",
     "Si la resina se filtró por el husillo hacia los rodamientos o el motor, fotografíelo y contacte a soporte [oficial]",
     "Vibraciones, holguras o resistencia anormal sin causa visible: detenga el uso y solicite evaluación técnica [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "C28-01"
    ]
   },
   {
    "id": "28.7",
    "t": "Bisagras de la cubierta",
    "p": "Las bisagras mantienen la cubierta alineada y la sostienen abierta. Están en la parte trasera, bajo el panel posterior.",
    "items": [
     "Síntomas de falla: la cubierta se cierra sola o queda desalineada con la impresora [oficial]",
     "Formlabs no indica lubricar las bisagras [ACP]",
     "Su sustitución requiere el kit de bisagras (izquierda y derecha), la herramienta de cubierta imprimible, dos tornillos M4 × 8 mm, destornilladores hexagonales de 2 y 2,5 mm, cinta adhesiva y guantes [tecnico]",
     "Tiempo estimado de la sustitución: 30–45 minutos; incluye retirar los ocho tornillos del panel trasero [tecnico]",
     "Antes de intervenir: retirar consumibles, local ventilado y sin polvo, desenchufar y esperar cinco minutos [oficial]",
     "Si la cubierta se cierra de forma inesperada, no trabaje bajo ella hasta la reparación: riesgo de golpe en manos [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-cover-hinges/"
    ],
    "fotos": [
     "C28-07",
     "C28-08"
    ]
   },
   {
    "id": "28.8",
    "t": "Cuándo contactar a soporte",
    "items": [
     "La plataforma sigue haciendo ruido o atascándose después de limpiar y lubricar el husillo [oficial]",
     "Hay resina en los rodamientos o en el motor del eje Z [oficial]",
     "Los Errores 1.1.47, 1.1.48 o 1.1.6 se repiten tras los pasos oficiales [oficial]",
     "El mezclador presenta cambios de resistencia incluso sin el tanque instalado [oficial]",
     "Las bisagras fallaron o la cubierta no se mantiene abierta [oficial]",
     "Adjunte los registros de diagnóstico, fotos o videos del movimiento anormal y los pasos intentados [oficial]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-cover-hinges/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C04-09"
    ]
   }
  ]
 },
 {
  "n": 29,
  "id": "mant-wash-cure",
  "icon": "wash",
  "nivel": "Operador capacitado",
  "titulo": "Mantenimiento de Form Wash y Form Cure",
  "resumen": "Limpieza, control de saturación y cambio de solvente de la Form Wash (V1 y V2), limpieza y diagnóstico de la Form Cure (V1 y V2), película de la puerta, fusible y sustituciones reservadas al técnico.",
  "secciones": [
   {
    "id": "29.1",
    "t": "Identificación de la generación del equipo",
    "p": "Varios procedimientos cambian según la generación. Confirme la generación de cada equipo de la ACP antes de aplicar una guía.",
    "items": [
     "Form Wash V1: capacidad de 8,6 L, bomba de sifón manual incluida, líneas de llenado mínima y máxima, comando Open en la pantalla [oficial]",
     "Form Wash V2: llenado máximo de 15 L y tres niveles (7, 10 y 14 L) que corresponden a las tres posiciones del brazo de la plataforma; no incluye bomba de sifón; comando Raise; tapa exterior con junta [oficial]",
     "Form Cure V1: cubierta que se levanta; contador Total LED Time [oficial]",
     "Form Cure V2: puerta con película interior, tres módulos LED, fusible y pantalla Settings › System › Statistics [oficial]",
     "Ambas Form Cure deben operar en un local bien ventilado a 18–28 °C [oficial]",
     "Generación de las unidades Form Wash y Form Cure del laboratorio de la ACP: no confirmada [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-IPA/",
     "https://formlabs.com/global/support/Cleaning-and-maintaining-the-Form-Wash/",
     "https://formlabs.com/global/support/Cleaning-and-Maintaining-Form-Cure/",
     "https://formlabs.com/global/support/Receiving-and-setting-up-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Form-Cure-Overview-and-Set-Up/"
    ],
    "fotos": [
     "C17-02",
     "C19-01",
     "C19-02"
    ]
   },
   {
    "id": "29.2",
    "t": "Form Wash: limpieza y buenas prácticas",
    "items": [
     "Opere la Form Wash solo con suficiente solvente limpio en la cubeta [oficial]",
     "No lave piezas sueltas en la cubeta sin la cesta: pueden dañar los componentes internos [oficial]",
     "El IPA sirve para limpiar la mayoría de las superficies, incluida resina curada y sin curar; para superficies exteriores use un paño no abrasivo y un limpiador de uso general [oficial]",
     "Tapa exterior: inspeccione restos de resina, grietas o daños y límpiela con microfibra no abrasiva y agua jabonosa o limpiacristales [oficial]",
     "Pantalla: inspeccione la resina, compruebe que la perilla gira con facilidad y que la pantalla responde; límpiela con microfibra y limpiacristales [oficial]",
     "Cubeta: la resina disuelta se acumula en las paredes; límpiela periódicamente al cambiar el solvente, enjuagándola y secándola con toalla de papel [oficial]",
     "Para reducir la evaporación, baje la cesta y mantenga cerrada la tapa exterior cuando no use el equipo [oficial]",
     "Mantenga actualizado el firmware de la Form Wash [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "El IPA es inflamable: consulte la SDS del proveedor, úselo lejos de fuentes de ignición y almacénelo en recipientes etiquetados y sellados [oficial]"
     }
    ],
    "guias": [
     "usar-form-wash"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-maintaining-the-Form-Wash/"
    ],
    "fotos": [
     "C17-05"
    ]
   },
   {
    "id": "29.3",
    "t": "Saturación y cambio de solvente",
    "items": [
     "IPA: sustitúyalo cuando la concentración de resina llegue al 10 % o cuando la junta tórica del hidrómetro incluido (calibrado en IPA nuevo) suba por encima de las aletas altas del flotador [oficial]",
     "TPM: sustitúyalo con 30–32 % de resina o gravedad específica superior a 1,0 (hidrómetro de 0,962–1,000) [oficial]",
     "Formlabs Resin Washing Solution: gravedad específica de 0,94 en nuevo; sustitúyala por encima de 0,975 (hidrómetro de 0,900–1,000; el de la Form Wash no sirve) [oficial]",
     "V1: comando Open, retirar cubeta y tapa interior, trasvasar con la bomba de sifón con la cubeta más alta que el recipiente receptor, rellenar entre las líneas mínima y máxima [oficial]",
     "V2: comando Raise, retirar cubeta y tapa interior, trasvasar con bomba eléctrica (opcional) o verter, rellenar al nivel deseado; la tapa interior debe quedar bajo las pestañas de la tapa exterior o el elevador se atasca [oficial]",
     "Use recipientes químicamente resistentes y suficientes para todo el solvente usado e IPA de 90 % o más [oficial]",
     "No vierta solvente con resina disuelta al desagüe ni lo deseche con la basura; consulte la SDS y la normativa local [oficial]",
     "No destile IPA en el laboratorio; gestione el solvente usado con el procedimiento institucional de residuos peligrosos [ACP]"
    ],
    "guias": [
     "cambiar-solvente"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-IPA/",
     "https://formlabs.com/global/support/Cleaning-and-maintaining-the-Form-Wash/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
    ],
    "fotos": [
     "C17-08",
     "C17-09",
     "C17-10"
    ]
   },
   {
    "id": "29.4",
    "t": "Form Wash: resolución de problemas",
    "items": [
     "Pasos generales: firmware actualizado; apagar con el interruptor trasero al menos 30 segundos; reinstalar o revertir el firmware si el problema empezó tras una actualización [oficial]",
     "Motor(s) Jammed: tapa interior mal asentada; desenchufar, subir el elevador a mano, enchufar, retirar la cubeta, presionar la tapa interior hasta quedar a ras y reinsertar [oficial]",
     "Ruidos del impulsor (V2): deslice suavemente la cubeta hacia delante respecto a la base; si persiste, sustituya el impulsor [oficial] [tecnico]",
     "La cesta choca con la tapa interior (V2): con Raise, sujete la torre y empuje el soporte y la cesta hacia la torre para doblar ligeramente el metal; luego pruebe con Lower [oficial]",
     "Junta de la tapa exterior (V2): si se sale, vuelva a colocarla; si está dañada, sustituya la tapa exterior [oficial] [tecnico]",
     "El impulsor no gira: compruebe las demás funciones, escuche el motor y revise el montaje del impulsor; sin sonido de motor, contacte a soporte [oficial]",
     "Placa elevadora oxidada (V2): no llene la Form Wash con agua; sustituya la placa y el solvente, y use IPA de mayor pureza [oficial] [tecnico]",
     "Para soporte, aporte fotos o videos del equipo completo, la zona de la torre y el interior de la cubeta [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/",
     "https://formlabs.com/global/support/troubleshooting-the-form-wash-v1/",
     "https://formlabs.com/global/support/Replacing-the-Form-Wash-2nd-Generation-impeller/",
     "https://formlabs.com/global/support/Replacing-the-Form-Wash-2nd-Generation-outer-lid-assembly/"
    ],
    "fotos": [
     "C29-01",
     "C17-11",
     "C29-02"
    ]
   },
   {
    "id": "29.5",
    "t": "Form Cure: limpieza de cámara, plato y cubierta",
    "items": [
     "Lave y seque por completo las piezas antes del poscurado; no opere la Form Cure con resina sin curar, parcialmente curada u otros líquidos en el plato, su base o el interior [oficial]",
     "La resina curada en el plato o el interior bloquea la luz; los solventes poco volátiles (TPM) pueden dejar depósitos en el recubrimiento reflectante y los difusores si las piezas no están secas [oficial]",
     "Plato giratorio: levántelo periódicamente, retire partículas de resina curada arriba y abajo y limpie el plato o la base con IPA si es necesario [oficial]",
     "Interior: inspeccione el recubrimiento reflectante por resina, grietas o daños y límpielo con IPA según necesidad [oficial]",
     "Difusores de luz: inspecciónelos y límpielos con IPA según necesidad [oficial]",
     "Deje que el IPA se evapore por completo antes de iniciar un ciclo [oficial]",
     "Cubierta o puerta y pantalla: microfibra no abrasiva con agua jabonosa o limpiacristales; compruebe que la perilla gira y la pantalla responde [oficial]",
     "La cubierta tiene un enclavamiento que pausa el calentamiento y apaga los LED al abrirse; no lo anule [oficial]"
    ],
    "guias": [
     "usar-form-cure"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-Maintaining-Form-Cure/",
     "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "C29-03"
    ]
   },
   {
    "id": "29.6",
    "t": "Película de la puerta (Form Cure V2) y daños por solución de lavado",
    "items": [
     "Poscurar piezas aún húmedas de Formlabs Resin Washing Solution daña el equipo [oficial]",
     "En la Form Cure V2, la película interior de la puerta forma burbujas, se desprende o presenta zonas transparentes [oficial]",
     "En la Form Cure V1, la película reflectante de las paredes se empaña y pierde eficacia [oficial]",
     "El daño de la película no es un problema de seguridad salvo que partes de la ventana queden transparentes en lugar de naranjas [oficial]",
     "Si aparecen zonas transparentes, deje de usar la Form Cure hasta sustituir la puerta [ACP]",
     "La película no se vende por separado: se sustituye la puerta completa (unos 10 minutos) [tecnico]",
     "Prevención: enjuague con agua y seque por completo las piezas lavadas con solventes poco volátiles antes de poscurar [oficial]",
     "Foto pendiente: estado de la puerta de la Form Cure del laboratorio, tomada en el equipo institucional [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cure-chamber-door-film-peeling-Form-Cure-V2-and-Form-Cure-L-V2/",
     "https://formlabs.com/global/support/Replacing-the-Form-Cure-2nd-Generation-door/",
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
    ],
    "fotos": [
     "S29-01"
    ]
   },
   {
    "id": "29.7",
    "t": "Form Cure V2: resolución de problemas y fusible",
    "items": [
     "Errores 1–3 y 100–102: seguir los pasos generales (firmware, apagar 30 segundos, reinstalar firmware) [oficial]",
     "Errores 200 y 201 (sensor de temperatura): pasos generales y, si persiste, soporte [oficial]",
     "Error 202 (sobretemperatura de un LED): comprobar el ventilador y limpiar el polvo de tomas de aire, ventilador y disipadores; reasentar cables LED es trabajo técnico [oficial] [tecnico]",
     "Error 203: desenchufar y dejar enfriar por completo; Errores 204 y 205: temperatura bajo el mínimo, posible sustitución de calentadores [oficial] [tecnico]",
     "No calienta o se apaga sola: revisar enchufe y cable; la revisión o sustitución del fusible es trabajo técnico [oficial] [tecnico]",
     "Fusible: caja en la parte trasera; contiene el fusible instalado (abajo) y uno de repuesto (arriba); destornillador plano, pulsera antiestática, 20 minutos y esperar cinco minutos tras desconectar [tecnico]",
     "El plato no gira: revisar residuos y no sobrecargarlo; la sustitución del motor es trabajo técnico [oficial] [tecnico]",
     "Piezas pegajosas o débiles: verificar secado y saturación del solvente; los módulos LED están valorados para 660 horas y su degradación suele ser gradual [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Nunca retire carcasas con el equipo enchufado ni lo reconecte con carcasas desmontadas [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-Cure-2nd-Generation-fuse/",
     "https://formlabs.com/global/support/Replacing-the-Form-Cure-2nd-Generation-LED-modules/",
     "https://formlabs.com/global/support/Replacing-the-Form-Cure-2nd-Generation-heater/"
    ],
    "fotos": [
     "C29-04",
     "C29-05"
    ]
   },
   {
    "id": "29.8",
    "t": "Form Cure V1: no enciende y mensaje ON FIRE",
    "items": [
     "Compruebe si el LED verde de la fuente está encendido; si no, pruebe otro tomacorriente y, si sigue apagado, sustituya la fuente (solo fuente oficial Formlabs) [oficial]",
     "En la placa base, el LED 24V indica que llega alimentación y el LED 3V3 que se regula bien; si 3V3 está apagado, contacte a soporte [oficial] [tecnico]",
     "Con ambos LED encendidos y pantalla apagada, el reasentado del cable plano y la sustitución de la pantalla son trabajo técnico [tecnico]",
     "Si el plato se mueve solo y la unidad no responde, la placa base probablemente está dañada: contacte a soporte [oficial]",
     "ON FIRE: el sensor de temperatura detectó un valor irreal (desconectado o roto) y detuvo el ciclo [oficial]",
     "Si reasentar el sensor no lo resuelve, el sensor no es reemplazable en la V1: contacte a soporte por opciones de sustitución del equipo [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Display-and-or-Form-Cure-will-not-turn-on/",
     "https://formlabs.com/global/support/Device-on-fire-error-message-Form-Cure-V1/",
     "https://formlabs.com/global/support/Replacing-the-Form-Cure-1st-Generation-display-assembly/"
    ],
    "fotos": [
     "C29-06"
    ]
   },
   {
    "id": "29.9",
    "t": "Horas de uso, firmware y derrames en los equipos",
    "items": [
     "Form Cure V2: Settings › System › Statistics muestra Total Cycles, Heat Cycles y horas de LED Usage [oficial]",
     "Form Cure V1: mantenga presionada la perilla hasta ver Total LED Time; en unidades fabricadas antes del firmware de PreForm 3.6.0 (18 de junio de 2020) puede mostrar Unknown [oficial]",
     "Registre las horas de LED en la bitácora en cada revisión mensual [ACP]",
     "Mantenga actualizado el firmware de la Form Wash y de la Form Cure [oficial]",
     "Si se derrama resina o solvente sobre la pantalla o la perilla, limpie y documente con fotos, y contacte a soporte lo antes posible [oficial]",
     "Ante un derrame de solvente, siga el procedimiento del capítulo 30 (desenchufar, absorber y gestionar los residuos como peligrosos) [oficial]",
     "Sustituciones de pantalla, impulsor, elevador, tapas, LED, calentadores, motor, puerta o fusible: solo personal técnico autorizado [tecnico]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-and-Maintaining-Form-Cure/",
     "https://formlabs.com/global/support/Cleaning-and-maintaining-the-Form-Wash/",
     "https://formlabs.com/global/support/Cleaning-a-solvent-spill/"
    ],
    "fotos": [
     "HER-06"
    ]
   }
  ]
 },
 {
  "n": 30,
  "id": "derrames",
  "icon": "alert",
  "nivel": "Operador capacitado",
  "titulo": "Derrames de resina",
  "resumen": "Módulo de atención a derrames: clasificación, protección personal, aislamiento, limpieza oficial de superficies externas e internas de la Form 4, derrames extensos con resina bajo la LPU, derrames de solvente, gestión de residuos, registro y criterios para llamar a soporte.",
  "secciones": [
   {
    "id": "30.1",
    "t": "Clasificación del derrame",
    "p": "Formlabs distingue los derrames pequeños en el exterior, que son inofensivos y pueden ocurrir en el uso normal, de los extensos o internos, que pueden contaminar o erosionar componentes críticos.",
    "items": [
     "Los derrames pequeños en el exterior de la impresora son inofensivos y pueden ocurrir durante el uso normal [oficial]",
     "La resina dentro de la impresora puede contaminar o erosionar componentes críticos [oficial]",
     "Si el derrame es extenso o la resina pudo llegar al interior, fotografíelo y contacte de inmediato a soporte [oficial]",
     "Ante un derrame que pueda afectar componentes eléctricos o internos, la seguridad es prioritaria: no reconecte la impresora y espere al técnico autorizado [ACP]",
     "No desmonte la impresora más allá de lo que indique la guía oficial y sin autorización [ACP]"
    ],
    "tabla": {
     "cab": [
      "Tipo",
      "Ejemplos",
      "Respuesta",
      "Quién"
     ],
     "filas": [
      [
       "Pequeño",
       "Gotas en carcasa, cubierta, pantalla, accesorios o mesa de trabajo.",
       "Limpieza con agua y jabón o IPA según la superficie (30.4).",
       "Operador capacitado"
      ],
      [
       "Interno",
       "Resina en la zona del tanque, la plataforma, la release texture, la torre del eje Z o el recolector de goteo.",
       "Desconectar, retirar consumibles y aplicar 30.5; fotografiar.",
       "Operador capacitado; soporte si llegó a rodamientos o motor"
      ],
      [
       "Extenso",
       "Resina bajo el tanque o bajo el borde de la LPU, fugas del tanque o del cartucho, resina dentro de componentes, posible daño eléctrico.",
       "Detener el uso, fotografiar, contactar a soporte; limpieza óptica interna solo por técnico (30.6).",
       "Técnico autorizado"
      ]
     ],
     "nota": "Clasificación propuesta por la ACP a partir de los artículos oficiales de derrames de la Form 4."
    },
    "guias": [
     "derrame",
     "derrame-extenso"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "30.2",
    "t": "Acciones inmediatas y protección personal",
    "items": [
     "Si hay una impresión en curso, cancélela en la pantalla táctil [oficial]",
     "Limpie el derrame lo antes posible; si no puede hacerlo de inmediato, mantenga la cubierta naranja cerrada para que la luz ambiente no cure la resina [oficial]",
     "Use guantes de nitrilo; la SDS indica guantes, ropa y protección ocular (gafas de seguridad) [oficial] [SDS]",
     "Ventile el área, evite el contacto con piel, ojos y ropa, y no camine sobre el material derramado [SDS]",
     "Si la resina toca la piel, lave con abundante agua y jabón; si hay irritación o erupción, busque atención médica; nunca use IPA ni solventes sobre la piel [oficial] [SDS]",
     "Impida que la resina llegue a desagües, alcantarillas o cursos de agua [SDS]",
     "Aparte al personal innecesario y señalice la zona mientras dura la limpieza [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "La resina puede causar irritación o reacción alérgica en la piel: use guantes al manipular resina líquida o superficies con resina [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "30.3",
    "t": "Aislamiento de la impresora y materiales",
    "items": [
     "Ponga el interruptor en la posición 0 y desconecte el cable de alimentación [oficial]",
     "Retire primero la plataforma para no gotear resina sobre la LPU y limpie la resina de su superficie [oficial]",
     "Retire el cartucho y cierre la tapa de ventilación [oficial]",
     "Desenganche el mezclador, tape el tanque con su tapa y retírelo con el mezclador; compruebe que el tanque no gotee [oficial]",
     "Si el derrame es extenso, tome fotos antes de limpiar para enviarlas a soporte [oficial]",
     "Materiales: guantes de nitrilo, agua y jabón, toallas de baja pelusa o microfibra desechable, IPA limpio (70 % o más), hisopos, PEC*PADs o toallitas no abrasivas sin pelusa, Novus 1, espátula plástica, linterna y jeringas o goteros desechables [oficial]",
     "Mantenga un kit de derrames completo junto a la impresora y revíselo mensualmente [ACP]"
    ],
    "guias": [
     "derrame"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "30.4",
    "t": "Superficies externas, accesorios y área de trabajo",
    "items": [
     "Cubierta naranja: inspeccione ambas caras y limpie la resina con toallas de papel humedecidas con agua y jabón [oficial]",
     "Carcasa: absorba con toques, raspe la resina curada con espátula plástica (no metálica) y termine con agua y jabón [oficial]",
     "Pantalla táctil: microfibra con una pequeña cantidad de IPA [oficial]",
     "Puertos USB y Ethernet, conector de alimentación e interruptor: inspeccione y limpie los contactos con hisopos y poco IPA [oficial]",
     "La ranura izquierda del tanque desvía los derrames hacia el exterior de la impresora para proteger sus componentes [oficial]",
     "Mesa y otras superficies fuera de la impresora: lave con agua y jabón; si usa IPA u otro solvente, pruébelo antes en una zona poco visible [oficial]",
     "Almacén de cartuchos: revise regularmente si hay fugas y limpie la resina derramada con agua y jabón [oficial]"
    ],
    "guias": [
     "derrame"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
    ],
    "fotos": [
     "C02-05",
     "C30-01"
    ]
   },
   {
    "id": "30.5",
    "t": "Derrame interno: eje Z, tanque y release texture",
    "items": [
     "Torre del eje Z: limpie las gotas con toalla de papel o hisopo humedecido con agua jabonosa [oficial]",
     "Recolector de goteo: ilumínelo con linterna, retire la resina acumulada con jeringa, absorba el resto con toalla y termine con agua jabonosa [oficial]",
     "Motor y husillo: ilumine el husillo hacia abajo; si la resina llegó a los rodamientos o al motor, tome fotos y contacte a soporte [oficial]",
     "Si solo el husillo tiene resina, límpielo con toalla o hisopo y poco IPA, y lubríquelo con Rheolube 362HB antes de imprimir [oficial]",
     "Tanque: inspecciónelo con la espátula plástica, retire impresiones fallidas, imprima una lámina de limpieza y filtre la resina [oficial]",
     "Deseche el tanque si la película tiene desgaste o daño significativo o si la resina se filtra por grietas [oficial]",
     "Release texture: limpie la resina con PEC*PADs, humedecidos con IPA si hace falta, porque la resina en la textura contamina la base del tanque [oficial]"
    ],
    "guias": [
     "derrame",
     "limpiar-release-texture",
     "imprimir-lamina-limpieza"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
    ],
    "fotos": [
     "C28-01"
    ]
   },
   {
    "id": "30.6",
    "t": "Derrame extenso: resina bajo la LPU, el difusor o la Backlight Unit",
    "items": [
     "La resina líquida puede filtrarse bajo el borde de la LPU y contaminarla, así como al difusor o a la Backlight Unit [oficial]",
     "Si ve resina bajo el borde de la LPU, deje de usar la impresora y contacte a soporte con fotos [oficial] [ACP]",
     "La retirada de la LPU, la Backlight Unit y el difusor se hace con sus guías de sustitución; hay que retirar la Backlight Unit para acceder al difusor [tecnico]",
     "Las superficies contaminadas se limpian con un poco de IPA limpio en paño sin pelusa y se dejan secar al aire antes de reinstalar [tecnico]",
     "Deje secar por completo todos los componentes antes de reconectar la impresora a la alimentación [oficial]",
     "Si sospecha resina en conectores o componentes eléctricos, no reconecte la impresora: requiere evaluación técnica [ACP]",
     "Para soporte: foto del derrame inicial, foto superior de la release texture, tipo y versión de resina, archivo FORM, registros de diagnóstico y causa [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Riesgo de descarga eléctrica: no retire paneles con la impresora enchufada ni la reconecte con paneles desmontados o componentes húmedos [oficial]"
     }
    ],
    "guias": [
     "derrame-extenso",
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/"
    ],
    "fotos": [
     "C30-02"
    ]
   },
   {
    "id": "30.7",
    "t": "Derrame de solvente (IPA o TPM)",
    "items": [
     "El IPA derramado es un riesgo inmediato de incendio y para la salud: límpielo de inmediato y solo con materiales desechables [oficial]",
     "EPP: delantal, guantes de nitrilo no reactivos, gafas de seguridad y cubrezapatos; para derrames grandes de IPA, considere un kit para solventes inflamables [oficial]",
     "Procedimiento: guantes; cancelar el ciclo de lavado; desenchufar el equipo; absorber con toallas de papel; limpiar el residuo con toallas mojadas en agua [oficial]",
     "El TPM no es un riesgo inmediato de incendio, pero deja un residuo aceitoso resbaladizo y no se seca solo; límpielo igual que el IPA [oficial]",
     "Deseche toallas y guantes con solvente como residuo peligroso según la normativa local [oficial]",
     "Mantenga el equipo de emergencia en un lugar conocido y accesible [oficial]",
     "Si el solvente daña la Form Wash, documente con fotos y contacte a soporte [oficial]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "IPA: mantenga alejado el calor, las chispas y las llamas; ventile el área y consulte la SDS del proveedor [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-a-solvent-spill/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
    ],
    "fotos": [
     "C02-01"
    ]
   },
   {
    "id": "30.8",
    "t": "Recolección, eliminación de residuos y registro",
    "items": [
     "Contenga y recoja el derrame y colóquelo en un recipiente adecuado para su eliminación posterior, según la normativa aplicable [SDS]",
     "Deseche la resina y los materiales contaminados según la SDS [oficial]",
     "Formlabs indica dejar el agua jabonosa y las toallas o hisopos sucios al sol para que la resina cure y luego desecharlos con la basura doméstica [oficial]",
     "En la ACP, la resina curada no se considera automáticamente residuo ordinario: siga la normativa local y el procedimiento institucional de residuos [ACP]",
     "Nunca vierta resina, IPA contaminado ni soluciones de lavado al desagüe, al suelo o al fregadero [oficial]",
     "Registre el incidente: fecha, equipo, tipo y extensión, causa probable, materiales usados, residuos generados, fotos y estado final [ACP]",
     "Cambie el estado del equipo a «Requiere servicio técnico» en el calendario si el derrame fue interno o extenso [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Cleaning-and-maintaining-the-Form-Wash/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "30.9",
    "t": "Prevención y cuándo solicitar soporte",
    "items": [
     "Causas más comunes: impresiones fallidas, tanque dañado y válvula de mordida del cartucho dañada [oficial]",
     "El mezclador está diseñado para detectar fallos y pausar la impresora, pero puede derramarse algo de resina [oficial]",
     "Evite dañar la película: no apoye el tanque sobre otros objetos ni use herramientas afiladas; el marco puede agrietarse por impactos [oficial]",
     "Una válvula de mordida dañada puede dispensar resina de más y, en casos raros, desbordar el tanque; inspecciónela antes de usar el cartucho [oficial]",
     "Al llenar el tanque a mano, no supere la línea de llenado máximo [oficial]",
     "Retire el cartucho antes que el tanque para que los goteos caigan en el pico del tanque [oficial]",
     "Solicite soporte si el derrame es extenso, si la resina llegó al interior, a los rodamientos o al motor, si hay resina bajo la LPU o si no logra limpiar la release texture [oficial]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Resin-Care/"
    ],
    "fotos": [
     "C04-07"
    ]
   }
  ]
 },
 {
  "n": 31,
  "id": "errores",
  "icon": "alert",
  "nivel": "Operador capacitado",
  "titulo": "Mensajes de error y diagnóstico",
  "resumen": "Método para leer los mensajes de error de la Form 4, decidir cuándo detenerse y qué datos reunir. La biblioteca de mensajes y los árboles de diagnóstico son módulos aparte del manual; este capítulo explica cómo usarlos.",
  "secciones": [
   {
    "id": "31.1",
    "t": "Cómo presenta la Form 4 los mensajes de error",
    "p": "Ante una anomalía, la pantalla táctil muestra un mensaje de error y permite ver más detalles. Algunos mensajes informan de etapas normales de funcionamiento y no indican una falla.",
    "items": [
     "Ante cualquier anomalía, la pantalla táctil muestra el mensaje de error y más detalles sobre él [oficial]",
     "Los mensajes se conservan en inglés en este manual, tal como aparecen en pantalla, con su traducción en la biblioteca de errores [ACP]",
     "Algunos códigos son informativos y aparecen en el uso normal: 1.3.12 (Heating resin to printing temperature) y 1.9.20 (Filling tank) [oficial]",
     "Otros indican pausas de seguridad o de abastecimiento que se resuelven al corregir la condición: 1.1.17 (Cover opened), 1.6.2 (Cartridge is missing) y 1.9.7 (Printing paused due to low resin) [oficial]",
     "Si aparece un código que no figura en el artículo oficial, aplique los pasos generales de solución (31.5) y prepare una solicitud de soporte [oficial]",
     "Lea siempre el mensaje completo antes de tocar Ignore (Ignorar) o cerrarlo: Ignore puede reprogramar un tanque (1.6.10, 1.22.1) o continuar sin detectar la plataforma (1.6.14) [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C06-02"
    ]
   },
   {
    "id": "31.2",
    "t": "Estructura del código de error (X.YY.ZZ)",
    "p": "El código identifica la máquina, el subsistema y el fallo concreto. Conocer el grupo orienta el diagnóstico antes de consultar la ficha.",
    "items": [
     "Los códigos de la generación Form 4 tienen el formato X.YY.ZZ: X es el código de máquina, YY el subsistema (grupo) y ZZ el código único del aviso [oficial]",
     "El código de máquina de la generación Form 4 es 1, por lo que todos los códigos empiezan por 1 [oficial]",
     "Ejemplo oficial: el grupo 3 corresponde al calentador y la temperatura de la resina; el error 1.3.1 indica que la resina no alcanzó la temperatura objetivo [oficial]",
     "Anote siempre el código completo de tres partes; dos códigos del mismo grupo pueden requerir acciones muy distintas [ACP]",
     "Algunos códigos se documentan en pareja o en grupo porque comparten procedimiento (por ejemplo, 1.3.6 y 1.3.7, o 1.9.13 a 1.9.19) [oficial]"
    ],
    "tabla": {
     "cab": [
      "Grupo",
      "Subsistema",
      "Subcódigos según la fuente"
     ],
     "filas": [
      [
       "1",
       "Comunicación de subsistemas y control de motores",
       "1–61"
      ],
      [
       "3",
       "Calentador",
       "1–12"
      ],
      [
       "4",
       "Acelerómetro",
       "1–7"
      ],
      [
       "5",
       "Unidad de retroiluminación UV",
       "1–11"
      ],
      [
       "6",
       "Consumibles (cartucho, tanque, plataforma)",
       "1–32"
      ],
      [
       "7",
       "Detección de residuos en la preimpresión",
       "1–7"
      ],
      [
       "8",
       "Mezclador",
       "1"
      ],
      [
       "9",
       "Sistema de dispensado de resina",
       "1–25"
      ],
      [
       "10",
       "Light Processing Unit (LPU)",
       "1–9"
      ],
      [
       "12",
       "Cámara",
       "1–5"
      ],
      [
       "13",
       "Fase de compresión (squish)",
       "No indicado"
      ],
      [
       "15",
       "Estado de la impresión",
       "1–6"
      ],
      [
       "20",
       "Resin Pumping System",
       "1–15"
      ],
      [
       "22",
       "Color Resin",
       "1–4"
      ],
      [
       "227",
       "Cartucho insertado",
       "1–4 (la fuente documenta además 1.227.5 y 1.227.6)"
      ],
      [
       "23, 196, 225, 226, 240",
       "Varios e internos",
       "Códigos sueltos"
      ]
     ],
     "nota": "Fuente: Form 4 and Form 4L generation error messages (consultado el 2026-12-03). La discrepancia del grupo 227 se registra en 31.10."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "ILU-21"
    ]
   },
   {
    "id": "31.3",
    "t": "Método de lectura de un mensaje",
    "p": "Propuesta de método institucional para pasar del mensaje a la acción correcta, apoyado en los pasos oficiales de Formlabs.",
    "items": [
     "Paso 1. No cierre el mensaje de inmediato: fotografíe la pantalla con el código y el texto completos. Formlabs pide fotos del código en las solicitudes de soporte [oficial] [ACP]",
     "Paso 2. Anote la hora, el trabajo, la resina y su versión, el tanque, la plataforma y lo que ocurría (preimpresión, impresión, tras una actualización) [oficial] [ACP]",
     "Paso 3. Clasifique el mensaje: informativo, consumible (cartucho, tanque, plataforma), residuos, ambiente (temperatura, nivel), archivo o versión (PreForm y firmware) o hardware interno [ACP]",
     "Paso 4. Busque el código en la biblioteca de errores del manual y lea la ficha completa: significado, causas, comprobaciones, procedimiento y criterio de soporte [ACP]",
     "Paso 5. Aplique solo los pasos de su nivel de autorización. Los pasos marcados [tecnico] (reasentar cables internos, sustituir placas, LPU o fuente) quedan reservados al técnico autorizado [ACP]",
     "Paso 6. Registre en la bitácora el mensaje, los pasos realizados y el resultado, aunque el problema se haya resuelto [ACP]",
     "Paso 7. Si el mensaje persiste o se repite, escale con los datos de la sección 35.2 [oficial] [ACP]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ],
    "fotos": [
     "C06-02"
    ]
   },
   {
    "id": "31.4",
    "t": "Cuándo detenerse",
    "p": "Situaciones en las que el operador debe detener el trabajo, no continuar imprimiendo y avisar al responsable.",
    "items": [
     "Error 1.3.4 (Heater is overheated): detenga los trabajos en curso; continuar puede dañar la impresora [oficial]",
     "Errores 1.1.32, 1.1.33 y 1.1.34 (fallas de ventiladores): seguir usando la impresora puede dañar la LPU, la retroiluminación o la fuente [oficial]",
     "Error 1.10.8 (LPU has exceeded lifetime): seguir imprimiendo puede provocar fallos de impresión [oficial]",
     "Error 1.227.5 con un cartucho de lote anterior al 20251022: deje de usar el cartucho [oficial]",
     "Derrame extenso o resina que pudo entrar en la impresora: cancele la impresión, desconecte la impresora y contacte a soporte con fotos [oficial]",
     "Tanque con perforaciones o surcos en la película: retírelo de inmediato por riesgo de fuga [oficial]",
     "Falta un imán de enclavamiento de la cubierta (1.1.17): contacte a soporte [oficial]",
     "Cualquier paso que exija retirar paneles o desconectar cables internos: deténgase y avise al técnico autorizado [ACP]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Antes de cualquier intervención interna, desconecte el cable de alimentación y espere cinco minutos. No haga mantenimiento con la impresora conectada [oficial] [tecnico]"
     },
     {
      "nivel": "ADVERTENCIA",
      "txt": "La resina puede irritar la piel o causar una reacción alérgica. Use guantes al tocar resina o superficies con resina y lave la piel con abundante agua y jabón [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/"
    ]
   },
   {
    "id": "31.5",
    "t": "Pasos generales de solución (oficiales)",
    "p": "Formlabs recomienda estos pasos para la mayoría de los problemas de errores de programa, software o electricidad. En la ACP, los pasos de firmware se hacen solo como actualización autorizada (capítulo 32).",
    "items": [
     "Asegúrese de que el firmware de la impresora esté actualizado [oficial]",
     "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo [oficial]",
     "Apague y encienda la impresora con el interruptor trasero y déjela apagada al menos 30 segundos [oficial]",
     "Si el problema persiste con el firmware actualizado, reinstale manualmente el paquete de firmware más reciente [oficial]",
     "Si el problema empezó justo después de actualizar el firmware, vuelva a la versión anterior [oficial]",
     "Toda reinstalación o reversión de firmware se registra y la autoriza el responsable del equipo [ACP]"
    ],
    "guias": [
     "actualizar-firmware",
     "apagar",
     "encender"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Updating-firmware-SLA/"
    ],
    "fotos": [
     "C14-01"
    ]
   },
   {
    "id": "31.6",
    "t": "Avisos de operación normal y de consumibles",
    "p": "Mensajes frecuentes que el operador capacitado puede resolver sin intervención técnica, siguiendo la ficha correspondiente.",
    "items": [
     "1.6.12 (Tank is not locked): presione los lados del tanque con los pulgares y cierre los pestillos [oficial]",
     "1.6.27 (Cartridge mismatch): la resina y la versión del material del cartucho deben coincidir con las del trabajo [oficial]",
     "1.6.28 y 1.9.22: el cartucho dispensó su litro de resina; sustitúyalo y deséchelo según el procedimiento institucional [oficial] [ACP]",
     "1.6.11 (Tank has exceeded lifetime): considere sustituir el tanque y revise los criterios de daño del capítulo 25 [oficial]",
     "1.7.2 y 1.7.3 (residuos en la preimpresión): retire la resina curada de la plataforma con un rascador y reintente [oficial]",
     "1.15.5 (Fit tuning incompatible): vuelva a cargar el trabajo desde PreForm [oficial]",
     "1.15.6 y 1.196.3 (almacenamiento): elimine trabajos de la cola (Queue) [oficial]",
     "1.12.2 (Camera is not connected): ignórelo si la cámara se desconectó a propósito por decisión institucional [oficial] [verificar]"
    ],
    "tabla": {
     "cab": [
      "Código",
      "Mensaje",
      "Tipo"
     ],
     "filas": [
      [
       "1.3.12",
       "Heating resin to printing temperature",
       "Informativo"
      ],
      [
       "1.9.20",
       "Filling tank",
       "Informativo"
      ],
      [
       "1.9.7",
       "Printing paused due to low resin",
       "Pausa de abastecimiento"
      ],
      [
       "1.1.17",
       "Cover opened",
       "Pausa de seguridad"
      ],
      [
       "1.6.2",
       "Cartridge is missing",
       "Consumible"
      ],
      [
       "1.6.9",
       "Tank is missing",
       "Consumible"
      ],
      [
       "1.6.14",
       "Could not detect build platform",
       "Consumible"
      ]
     ],
     "nota": "Fuente: artículo oficial de mensajes de error de la generación Form 4."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "ERR-01"
    ]
   },
   {
    "id": "31.7",
    "t": "Registros de diagnóstico (diagnostic logs)",
    "p": "La Form 4 guarda registros de diagnóstico con información detallada de su funcionamiento. Adjuntarlos acelera la solución con Formlabs o con el distribuidor.",
    "items": [
     "Con internet (Wi-Fi o Ethernet): toque el engranaje de la pantalla Home › Support › Send diagnostic information (Enviar información de diagnóstico) › Upload; aparece una confirmación al terminar [oficial]",
     "Sin internet: en PreForm, Edit Job Setup › seleccione el nombre de serie de la impresora › Download Logs › Browse › elija la carpeta › OK [oficial]",
     "Los registros descargados se guardan cifrados, en formato FORMLOGS, y se adjuntan a la solicitud de soporte [oficial]",
     "Si PreForm muestra ERROR_BAD_STATE, puede faltar espacio en la impresora: elimine trabajos de la cola, reinicie e intente de nuevo [oficial]",
     "El restablecimiento de fábrica borra los registros: descárguelos antes de restablecer [oficial]",
     "En la ACP, use preferentemente la descarga por PreForm (USB o red local autorizada); no conecte la impresora a internet para cargar registros sin autorización de seguridad informática [ACP]",
     "Guarde el archivo FORMLOGS en la carpeta institucional del caso y anote su nombre en la bitácora [ACP]"
    ],
    "guias": [
     "solicitar-soporte",
     "conectar-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ]
   },
   {
    "id": "31.8",
    "t": "Restablecimiento de fábrica",
    "p": "Puede corregir comportamientos anómalos, como mensajes de error desconocidos, actualizaciones de firmware incompletas, una pantalla táctil que no responde o problemas de conexión con PreForm.",
    "items": [
     "El restablecimiento borra la configuración personalizada, los trabajos de la cola (Queue), las conexiones de red y los registros de diagnóstico [oficial]",
     "Desde la pantalla: Settings › General › Factory reset › Reset; confirme con Reset [oficial]",
     "Con el botón físico: apague la impresora, enciéndala y, cuando aparezca el logotipo de Formlabs, mantenga pulsado el botón de reinicio (sobre el puerto USB trasero) al menos 10 segundos, hasta ver Resetting to factory defaults [oficial]",
     "Si pulsa el botón demasiado pronto, la impresora no arranca y la pantalla parpadea hasta que la apague y encienda; si lo suelta antes de tiempo, repita el proceso. Puede usar un clip u otra herramienta pequeña [oficial]",
     "La pantalla muestra Factory reset complete antes de inicializar. Para confirmar, toque Queue: la cola debe estar vacía [oficial]",
     "Si el restablecimiento no resuelve el problema, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
     "En la ACP, el restablecimiento solo lo realiza o autoriza el responsable del equipo; después hay que volver a configurar la conexión autorizada [ACP]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "El restablecimiento de fábrica borra toda la información de los trabajos, la configuración personalizada y los registros de diagnóstico. Cargue o descargue los registros antes de restablecer [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C06-03",
     "C04-14"
    ]
   },
   {
    "id": "31.9",
    "t": "Asistencia remota y analítica para soporte",
    "p": "Durante un diagnóstico, Formlabs Support puede pedir acceso remoto o más datos de la impresora. Ambas funciones requieren conexión a internet.",
    "items": [
     "Remote Assistance (Asistencia remota): con el firmware actualizado, toque el engranaje › Support › Remote Assistance; el interruptor se vuelve azul al activarse [oficial]",
     "Analytics (Analítica): engranaje › Analytics › active Share print logs y Share post-print photos [oficial]",
     "Ambas funciones envían datos o dan acceso a terceros: no las active sin autorización escrita de seguridad informática [ACP]",
     "Si se autorizan, actívelas solo durante el caso de soporte, desactívelas al cerrarlo y regístrelo en la bitácora [ACP]",
     "La cámara toma fotos posteriores a la impresión; revise la configuración de privacidad de la cámara antes de compartir fotos [oficial] [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No habilite acceso remoto, nube ni Wi-Fi sin autorización de seguridad informática de la ACP [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Connectivity-and-Security/"
    ],
    "fotos": [
     "C07-05"
    ]
   },
   {
    "id": "31.10",
    "t": "Alcance de la biblioteca y discrepancias registradas",
    "p": "La biblioteca de errores del manual incluye solo los mensajes aplicables a la Form 4. El artículo oficial cubre también la Form 4L.",
    "items": [
     "Se excluyeron los códigos exclusivos de la Form 4L: 1.1.51 a 1.1.56 (ventiladores dobles), 1.6.4 a 1.6.7, 1.9.9 a 1.9.12, 1.22.3, 1.22.4, 1.227.2 a 1.227.4 y 1.227.6 [oficial]",
     "Los códigos 1.6.27, 1.6.28, 1.9.22, 1.9.23, 1.22.2 y 1.227.1 son exclusivos de la generación Form 4 [oficial]",
     "Discrepancia: para el error 1.5.1, el artículo pide un ambiente «below 18 °C», mientras que la especificación de la Form 4 indica de 18 a 28 °C y el error 1.3.3 usa 28 °C como límite [verificar]",
     "Discrepancia: el programa de mantenimiento llama «Tank missing alert» al error 1.6.9 y el artículo de errores, «Tank is missing» [verificar]",
     "Discrepancia: el grupo 227 se declara con subcódigos 1 a 4, pero se documentan 1.227.5 y 1.227.6 [verificar]",
     "Los códigos 1.23.3, 1.196.3, 1.225.1 y 1.240.5 se documentan sin el texto del mensaje en pantalla; compruebe el texto exacto en el equipo cuando aparezcan [verificar]",
     "Las fichas de la biblioteca reflejan el artículo consultado el 2026-12-03; revíselas cuando Formlabs actualice el artículo o el firmware [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/3d-printers/resin/tech-specs/"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "31.1",
    "m": "diagnostico"
   },
   {
    "sec": "31.1",
    "m": "errores"
   }
  ]
 },
 {
  "n": 32,
  "id": "firmware",
  "icon": "refresh",
  "nivel": "Operador capacitado",
  "titulo": "Firmware y actualizaciones",
  "resumen": "Cómo consultar la versión de firmware de la Form 4, comprobar su compatibilidad con PreForm y aplicar una actualización autorizada por USB o por red, con verificación posterior y solución de fallos. La impresora no se actualiza de forma automática y solo se usa firmware oficial de Formlabs.",
  "secciones": [
   {
    "id": "32.1",
    "t": "Qué es el firmware y política institucional",
    "p": "El firmware es el programa interno que controla la impresora; se ejecuta en el módulo SOM, conectado a la placa base. Formlabs publica versiones nuevas con nuevas funciones, ajustes de impresión y correcciones.",
    "items": [
     "Formlabs publica con regularidad versiones de firmware que corrigen errores y mejoran el funcionamiento [oficial]",
     "El SOM (System on Module) se conecta a la placa base y ejecuta el firmware de la impresora [oficial]",
     "Política propuesta: en la ACP no se aceptan actualizaciones automáticas. Cada actualización la aprueba y ejecuta una persona autorizada, tras leer las notas de versión [ACP]",
     "Use solo firmware descargado de fuentes oficiales de Formlabs: PreForm, el artículo de descargas y notas de versión o Dashboard [oficial] [ACP]",
     "Está prohibido instalar firmware modificado, de terceros o no oficial [ACP]",
     "Registre en la bitácora cada actualización: fecha, versión anterior, versión nueva, versión de PreForm, persona responsable y resultado [ACP]",
     "Nota de la fuente: si la impresora tiene internet, recibe avisos de firmware nuevo y basta tocar Install para actualizar; en la ACP, no acepte esos avisos sin autorización [oficial] [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No instale firmware no oficial ni modificado. Puede dejar la impresora inoperante y anular el soporte del fabricante [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/",
     "https://formlabs.com/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/"
    ],
    "fotos": [
     "ERR-06"
    ]
   },
   {
    "id": "32.2",
    "t": "Consultar la versión instalada",
    "p": "Antes de cualquier actualización o solicitud de soporte, anote la versión de firmware instalada. Hágalo sin trabajos en curso.",
    "items": [
     "En la pantalla de la Form 4: Settings › Firmware Updates (Configuración › Actualizaciones de firmware) [oficial]",
     "El artículo genérico de consulta indica Settings › System › Printer Details › Firmware Version, una ruta de otras generaciones; en la Form 4, compruebe la ruta en el equipo [verificar]",
     "Settings › General › About this printer muestra los datos de la impresora: modelo (Model), almacenamiento (Storage), nombre de serie y direcciones MAC [oficial]",
     "Desde PreForm: Edit Job Setup › seleccione la impresora › Firmware Update. La ventana muestra la versión actual y avisa si hay una más reciente [oficial]",
     "Compare la versión con la última publicada en el artículo de notas de versión del firmware [oficial]",
     "Asegúrese de que no haya ningún trabajo en curso antes de consultar o actualizar [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/viewing-the-mac-address-of-your-formlabs-device/",
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/"
    ],
    "fotos": [
     "C01-02"
    ]
   },
   {
    "id": "32.3",
    "t": "Versiones vigentes y notas de versión",
    "p": "Datos tomados del artículo oficial de descargas y notas de versión, consultado el 2026-12-03. Antes de actualizar, compruebe que no haya una versión más reciente.",
    "items": [
     "Última versión publicada para la Form 4: firmware 1.17.1, del 23 de septiembre de 2026 [oficial]",
     "El mismo paquete de firmware (form4-public-1.17.1) se publica para la Form 4, Form 4B, Form 4L y Form 4BL [oficial]",
     "Todas las versiones de 2026 indican «Compatible with PreForm 3.40.1 and later» [oficial]",
     "La versión 1.15.0 añadió el tiempo personalizado de la lámina de limpieza y el modo High Volume Manufacturing; la 1.15.2, el menú Settings › Configuration › Notifications and alerts [oficial]",
     "La versión 1.17.1 añadió compatibilidad con la aplicación Form Mobile, que envía datos a la nube. Su uso requiere autorización de seguridad informática [oficial] [ACP]",
     "Las versiones anteriores a 2025 están en los archivos de firmware heredado (Legacy firmware archive) [oficial]"
    ],
    "tabla": {
     "cab": [
      "Versión",
      "Fecha",
      "Cambios principales (resumen)"
     ],
     "filas": [
      [
       "1.17.1",
       "2026-09-23",
       "Compatibilidad con Form Mobile; correcciones del nivel de resina mostrado y de la reconexión a la nube"
      ],
      [
       "1.17.0",
       "2026-08-18",
       "Optimización de memoria y disco; lámina de limpieza en Open Material Mode"
      ],
      [
       "1.16.1",
       "2026-06-18",
       "Marcar trabajos como favoritos; pestañas separadas de cola e historial"
      ],
      [
       "1.15.2",
       "2026-05-26",
       "Menú de notificaciones y alertas; corrección del dispensado al ignorar el aviso de exceso de resina"
      ],
      [
       "1.15.1",
       "2026-03-23",
       "Corrección de entradas duplicadas de Fit Tuning y de la comunicación con Dashboard"
      ],
      [
       "1.15.0",
       "2026-02-02",
       "Tiempo personalizado de la lámina de limpieza; modo High Volume Manufacturing; mensaje Downloading job"
      ]
     ],
     "nota": "Fuente: Firmware downloads and release notes, sección Form 4. Todas las versiones listadas: compatibles con PreForm 3.40.1 y posteriores."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Firmware-Release-Notes/"
    ]
   },
   {
    "id": "32.4",
    "t": "Compatibilidad con PreForm",
    "p": "El firmware y PreForm deben ser compatibles. Un trabajo generado con una versión de PreForm incompatible puede ser rechazado (error 1.15.3).",
    "items": [
     "Consulte la versión de PreForm en Help › About PreForm (Windows) o PreForm › About PreForm (Mac) [oficial]",
     "Última versión de PreForm publicada al consultar las fuentes: 3.65.1, del 20 de noviembre de 2026 [oficial]",
     "Las notas de PreForm 3.52.1 indican que la Form 4 es compatible con firmware 1.7.2 y posteriores [oficial]",
     "Las notas de firmware indican la compatibilidad con PreForm en la sección What's New de cada versión [oficial]",
     "PreForm busca actualizaciones a diario al abrirse si el equipo tiene internet. En Windows, el actualizador se activa o desactiva en File › Settings › Updater [oficial]",
     "Defina con TI si PreForm se actualiza solo o de forma controlada, y mantenga la misma versión en todos los equipos que envían trabajos [ACP]",
     "Errores asociados a la incompatibilidad: 1.10.5, 1.15.1 y 1.15.3. Se resuelven actualizando PreForm y el firmware y volviendo a cargar el trabajo [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/How-do-I-update-PreForm/",
     "https://formlabs.com/global/support/PreForm-Release-Notes/",
     "https://formlabs.com/global/support/Firmware-Release-Notes/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C14-01"
    ]
   },
   {
    "id": "32.5",
    "t": "Requisitos previos y precauciones",
    "p": "Lista de comprobación antes de una actualización autorizada.",
    "items": [
     "Confirme el modelo en Settings › General › About this printer › Model. La Form 4 no imprime materiales biocompatibles; la Form 4B sí [oficial]",
     "Lea las notas de la versión de destino y confirme su compatibilidad con la versión de PreForm instalada [oficial]",
     "Compruebe que la impresora esté inactiva (Idle), sin trabajos en curso [oficial]",
     "Libere espacio si es necesario: Settings › General › About this printer › Storage permite eliminar trabajos de la cola [oficial]",
     "Si usa el Resin Pumping System, déjelo conectado durante la actualización; la desconexión de la bomba durante la actualización produce el error 1.20.6 [oficial]",
     "La actualización desde la pantalla táctil requiere internet; por USB no se necesita ninguna red [oficial]",
     "Prefiera la conexión USB con un equipo autorizado; no conecte la impresora a Wi-Fi ni a internet sin autorización de seguridad informática [ACP]",
     "Descargue los registros de diagnóstico y anote la versión actual antes de actualizar, para poder volver atrás o informar a soporte [ACP]",
     "No apague ni desconecte la impresora mientras se instala el firmware [ACP]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Compruebe que las versiones de PreForm y del firmware sean compatibles antes de actualizar o de volver a una versión anterior [oficial]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/Connectivity-and-Security/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C07-02"
    ]
   },
   {
    "id": "32.6",
    "t": "Actualización autorizada con PreForm (USB o red)",
    "p": "Procedimiento oficial para actualizar desde PreForm. La versión manual, con un archivo descargado, permite actualizar sin conectar la impresora a internet.",
    "items": [
     "Abra la versión más reciente de PreForm instalada en el equipo autorizado [oficial]",
     "Conecte la impresora al equipo por USB, Ethernet o Wi-Fi, según la conexión autorizada [oficial] [ACP]",
     "Haga clic en Edit Job Setup, seleccione la impresora y haga clic en Firmware Update [oficial]",
     "Con internet en el equipo: haga clic en Update; PreForm descarga el firmware y luego lo carga en la impresora [oficial]",
     "Sin internet (actualización manual): descargue el archivo oficial desde las notas de versión en un equipo autorizado; en Firmware Update, haga clic en Upload File, seleccione el archivo, haga clic en Open y luego en Update [oficial]",
     "En la impresora, toque Continue para terminar la instalación. Si no aparece, vaya a Settings › Firmware Updates [oficial]",
     "Al terminar, confirme el reinicio en la pantalla o espere 30 segundos al reinicio automático [oficial]"
    ],
    "guias": [
     "actualizar-firmware",
     "conectar-preform"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Connectivity-and-Security/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "32.7",
    "t": "Actualización desde Dashboard (Bulk Firmware Updater)",
    "p": "Dashboard permite gestionar el firmware de varias impresoras. Requiere que la impresora esté conectada a internet y registrada en Dashboard, algo que en la ACP debe autorizar seguridad informática.",
    "items": [
     "Solo los administradores de un grupo de impresoras ven el Bulk Firmware Updater; los miembros, no [oficial]",
     "Ruta: Dashboard › Printers › Manage updates; para cada impresora puede elegir Automatic updates o Manual update [oficial]",
     "Manual update muestra las cinco versiones de firmware más recientes de la impresora [oficial]",
     "Al pulsar Apply, la actualización empieza de inmediato si la impresora está inactiva; si está imprimiendo, empieza al terminar el trabajo [oficial]",
     "Los modelos distintos tienen versiones distintas: para fijar una versión concreta, filtre el grupo por tipo de impresora [oficial]",
     "Política propuesta: mantenga la Form 4 en Manual update y nunca en Automatic updates [ACP]",
     "El uso de Dashboard es opcional y depende de la autorización de seguridad informática [opcional] [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Using-the-Bulk-Firmware-Updater-in-Dashboard/"
    ],
    "fotos": [
     "C32-01"
    ]
   },
   {
    "id": "32.8",
    "t": "Verificación posterior y reinicio",
    "p": "Después de actualizar, compruebe que la impresora funcione con normalidad antes de devolverla a producción.",
    "items": [
     "Confirme el reinicio o espere el reinicio automático de 30 segundos [oficial]",
     "Compruebe la nueva versión en Settings › Firmware Updates o en la ventana Firmware Update de PreForm [oficial] [verificar]",
     "Compruebe que la impresora reconozca el cartucho, el tanque, el mezclador y la plataforma, sin mensajes de error [ACP]",
     "Vuelva a cargar desde PreForm los trabajos de la cola si la impresora los rechaza; puede ocurrir con trabajos generados con versiones anteriores (1.15.3) o tras cambios de Fit Tuning (1.15.5) [oficial]",
     "Haga una impresión de prueba pequeña con un material conocido. Formlabs pide probar el funcionamiento tras actualizar el firmware cuando se sustituye el SOM [oficial] [ACP]",
     "Registre el resultado en la bitácora y actualice el dato de versión en el control del equipo [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C07-04"
    ]
   },
   {
    "id": "32.9",
    "t": "Fallos de actualización",
    "p": "Soluciones oficiales a los problemas más comunes durante o después de una actualización.",
    "items": [
     "Pantalla congelada durante o después de la actualización: desenchufe la impresora, espere al menos 30 segundos y vuelva a conectarla [oficial]",
     "Espacio insuficiente (Not enough space): elimine trabajos de la cola en Settings › General › About this printer › Storage [oficial]",
     "Error «decryption failed» o actualización automática incompleta: haga una actualización manual con PreForm y el archivo descargado [oficial]",
     "Error 1.1.31 (Incompatible firmware): actualice o reinstale el firmware más reciente y reinicie [oficial]",
     "Problema surgido justo después de actualizar, o error 1.23.3: vuelva a la versión anterior [oficial]",
     "Para volver a una versión anterior: compruebe el modelo y la versión de PreForm, elija en las notas de versión un firmware compatible con ambos, descárguelo y cárguelo como actualización manual [oficial]",
     "El restablecimiento de fábrica puede corregir actualizaciones incompletas, pero borra registros y configuración; requiere autorización [oficial] [ACP]"
    ],
    "guias": [
     "actualizar-firmware"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C03-02"
    ]
   },
   {
    "id": "32.10",
    "t": "Información para soporte y registros de diagnóstico",
    "p": "Datos de firmware y software que conviene incluir en cualquier solicitud de soporte relacionada con una actualización.",
    "items": [
     "Versión de firmware anterior y actual, y versión de PreForm del equipo usado [oficial] [ACP]",
     "Contexto: si el problema apareció justo después de una actualización de software o de firmware [oficial]",
     "Frecuencia del problema: persistente o intermitente [oficial]",
     "Registros de diagnóstico (archivo FORMLOGS descargado con PreForm, o carga desde Settings › Support si está autorizado) [oficial]",
     "Fotos del mensaje de error y lista de pasos ya intentados [oficial]",
     "No incluya en documentos compartidos direcciones IP, contraseñas ni nombres de red [ACP]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Updating-firmware-SLA/"
    ]
   }
  ]
 },
 {
  "n": 33,
  "id": "herramientas",
  "icon": "tool",
  "nivel": "Operador capacitado",
  "titulo": "Herramientas, consumibles y repuestos",
  "resumen": "Inventario de referencia de herramientas, EPP, consumibles, piezas imprimibles y repuestos de la Form 4 según Formlabs, con su uso y su nivel de autorización. La galería visual del manual amplía cada elemento. No supone que la institución disponga de todos ellos.",
  "secciones": [
   {
    "id": "33.1",
    "t": "Contenido de la caja y accesorios incluidos",
    "p": "El paquete estándar de la Form 4 llega en varias cajas: la impresora, el Finish Kit, el tanque y la plataforma. El tanque, la plataforma, los cartuchos y los accesorios llegan aparte.",
    "items": [
     "Accesorios incluidos: cable de alimentación, disco de nivelación, calzas de paralelismo y llaves hexagonales (en la bandeja de herramientas) y cable USB [oficial]",
     "La bandeja de herramientas (tool caddy), sobre la impresora, guarda las calzas de paralelismo, una llave hexagonal de 2,5 mm y otra de 4 mm [oficial]",
     "El cable de alimentación y el cable USB-C vienen sobre la espuma, dentro de la caja de la impresora; si no los encuentra, revise todas las cajas del envío [oficial]",
     "Para imprimir se necesitan cartucho, plataforma, tanque y mezclador [oficial]",
     "Suministros adicionales recomendados antes de recibir la impresora: guantes desechables no reactivos (nitrilo o neopreno), toallas de papel y un disolvente de lavado adecuado [oficial]",
     "Guarde el embalaje completo: se exige para el servicio en garantía [oficial]"
    ],
    "tabla": {
     "cab": [
      "Paquete",
      "Dimensiones",
      "Peso"
     ],
     "filas": [
      [
       "Impresora",
       "52,3 × 55 × 71,4 cm",
       "22,6 kg"
      ],
      [
       "Finish Kit",
       "48,0 × 32,0 × 28,0 cm",
       "3,4 kg"
      ],
      [
       "Cartucho de resina",
       "8,9 × 10,2 × 28,6 cm",
       "1,5 kg"
      ],
      [
       "Tanque de resina",
       "41,3 × 40,0 × 8,7 cm",
       "0,9 kg"
      ],
      [
       "Plataforma",
       "24,0 × 15,0 × 10,0 cm",
       "1 kg"
      ],
      [
       "Mezclador",
       "28,0 × 12,5 × 3,9 cm",
       "0,1 kg"
      ]
     ],
     "nota": "Dimensiones y pesos de los paquetes de envío. Fuente: Receiving and unboxing your Form 4 generation printer."
    },
    "guias": [
     "desembalar"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Printable-parts-for-Formlabs-devices/"
    ],
    "fotos": [
     "C03-03",
     "C33-01"
    ]
   },
   {
    "id": "33.2",
    "t": "Finish Kit (Form 4)",
    "p": "Herramientas para retirar la pieza de la plataforma, enjuagarla y quitar los soportes.",
    "items": [
     "Dos cubetas de enjuague con tapas a presión que reducen la evaporación del disolvente [oficial]",
     "Cesta de enjuague para pasar las piezas de una cubeta a otra; puede apoyarse en el borde para escurrir [oficial]",
     "Botella de enjuague con disolvente limpio para enjuagar piezas y canales internos [oficial]",
     "Rascador plástico para inspeccionar y limpiar el tanque de la Form 4, y rascador metálico solo para retirar piezas de la plataforma [oficial]",
     "Plantilla (jig) que sujeta la plataforma: fíjela al borde de la mesa con las abrazaderas de tornillo y deslice el mango de la plataforma con la pieza hacia arriba [oficial]",
     "Alicates de corte al ras para retirar soportes con cuidado [oficial]",
     "Guantes de nitrilo desechables y paños de microfibra sin pelusa para limpiar los componentes ópticos [oficial]"
    ],
    "av": [
     {
      "nivel": "PRECAUCIÓN",
      "txt": "Las herramientas afiladas pueden resbalar de golpe sobre una plataforma con resina. Oriéntelas lejos del cuerpo, sobre todo al cortar o raspar [oficial]"
     }
    ],
    "guias": [
     "configurar-finish-kit",
     "retirar-piezas",
     "retirar-soportes"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/"
    ],
    "fotos": [
     "C11-05"
    ]
   },
   {
    "id": "33.3",
    "t": "Equipo de protección personal (EPP)",
    "p": "Requisitos de protección tomados de la hoja de datos de seguridad (SDS) en español y de los artículos de Formlabs.",
    "items": [
     "Guantes impermeables y resistentes a productos químicos; revíselos antes de usarlos y quíteselos sin tocar la cara exterior [SDS]",
     "Formlabs indica guantes desechables no reactivos de nitrilo o neopreno para resina e IPA [oficial]",
     "Gafas o anteojos de seguridad aprobados según normas nacionales reconocidas; la resina provoca irritación ocular grave (H319) [SDS]",
     "Ropa de protección elegida según la tarea y aprobada por un especialista [SDS]",
     "Protección respiratoria solo si la ventilación no mantiene la exposición bajo los límites aplicables [SDS]",
     "Debe haber estaciones lavaojos y duchas de seguridad cerca del lugar de uso [SDS]",
     "Si la resina toca la piel, lave con abundante agua y jabón; no use IPA en la piel [oficial] [SDS]",
     "Use guantes nuevos y limpios para tocar la textura de liberación de la LPU [oficial]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "No coma, beba ni fume al manipular productos químicos. Lávese las manos después de manipularlos, antes de las pausas y al final de la jornada [SDS]"
     }
    ],
    "fuentes": [
     "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
    ],
    "fotos": [
     "S02-01"
    ]
   },
   {
    "id": "33.4",
    "t": "Herramientas de limpieza del tanque y de la óptica",
    "p": "Use solo materiales y procesos aprobados por Formlabs para limpiar el tanque, la película y la óptica.",
    "items": [
     "Rascador plástico: retira la resina curada de la película con el borde plano, de forma lateral y con la mínima fuerza [oficial]",
     "Lámina de limpieza (Maintenance › Print cleaning sheet) con su soporte imprimible: el archivo oficial contiene 66 soportes para la Form 4 [oficial]",
     "Toallitas no abrasivas o PEC*PAD con IPA limpio al 90 % o más, no reciclado, para la textura de liberación de la LPU [oficial]",
     "Perilla sopladora de goma y toallita fotográfica seca para retirar polvo de la LPU [oficial]",
     "Linterna, luz LED o luz de teléfono para inspeccionar la textura con luz rasante [oficial]",
     "Para limpiar la película del tanque, use IPA limpio y PEC*PAD; otros materiales la rayan [oficial]",
     "No use hisopos, toallitas prehumedecidas o secas, tensioactivos, desnaturalizantes ni otros productos en la óptica, salvo que Formlabs o un proveedor certificado los recomienden [oficial]"
    ],
    "av": [
     {
      "nivel": "AVISO",
      "txt": "No use herramientas metálicas ni afiladas para inspeccionar el tanque ni para retirar resina curada de la película o de la LPU: pueden dañarlas y provocar fallos o derrames [oficial]"
     }
    ],
    "guias": [
     "inspeccionar-tanque",
     "limpiar-tanque",
     "imprimir-lamina-limpieza",
     "limpiar-release-texture"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Formlabs-approved-distributors-for-supplies-SLA/"
    ],
    "fotos": [
     "C27-02",
     "C33-02"
    ]
   },
   {
    "id": "33.5",
    "t": "Disolventes de lavado",
    "p": "Consumibles para lavar piezas y limpiar resina. Los tiempos de lavado por material están en el capítulo 17.",
    "items": [
     "IPA al 90 % o más para la mayoría de las resinas; al 96 % o más para resinas biocompatibles [oficial]",
     "El IPA es volátil e inflamable: úselo y guárdelo lejos de fuentes de ignición, en recipientes rotulados y cerrados; la SDS del proveedor es la fuente principal [oficial]",
     "La solución de lavado Formlabs (Formlabs Resin Washing Solution) no es inflamable, se recomienda para Form Wash V2 y Form Wash L y disuelve el doble de resina que el IPA [oficial]",
     "Tras lavar con la solución, enjuague las piezas en agua de 30 a 60 segundos, dentro de las 8 horas; si quedan húmedas, pueden hincharse [oficial]",
     "El TPM es una alternativa al IPA según el caso de uso; se lava con un segundo baño de agua [oficial] [opcional]",
     "Nunca vierta al desagüe disolvente con resina disuelta; elimínelo como residuo peligroso según la normativa local y el procedimiento institucional [oficial] [ACP]"
    ],
    "guias": [
     "usar-form-wash",
     "cambiar-solvente"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
     "https://formlabs.com/global/support/Formlabs-Resin-Washing-Solution/",
     "https://media.formlabs.com/m/2442d3f96153aefb/original/-ES-Safety-Data-Sheet-Resin-Washing-Solution.pdf",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C02-02",
     "C02-01"
    ]
   },
   {
    "id": "33.6",
    "t": "Materiales para derrames",
    "p": "Suministros que Formlabs recomienda tener a mano para limpiar un derrame de resina en la Form 4.",
    "items": [
     "Guantes de nitrilo, y agua y jabón [oficial]",
     "Toallas de papel de baja pelusa o paños de microfibra desechables [oficial]",
     "IPA limpio al 70 % o más e hisopos de algodón para puertos y contactos [oficial]",
     "PEC*PAD o toallitas no abrasivas sin pelusa [oficial]",
     "Limpiador de plásticos Novus 1 (Plastic Clean & Shine) o similar [oficial]",
     "Espátula plástica: una metálica raya la carcasa [oficial]",
     "Linterna, para inspeccionar el recolector de goteo de la torre Z [oficial]",
     "Jeringas o goteros desechables para retirar la resina acumulada [oficial]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "Si el derrame es extenso o la resina pudo entrar en la impresora, desconéctela, fotografíe el derrame y contacte a Formlabs Support o al distribuidor autorizado [oficial]"
     }
    ],
    "guias": [
     "derrame",
     "derrame-extenso"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C02-04"
    ]
   },
   {
    "id": "33.7",
    "t": "Consumibles de impresión: tanques, mezcladores, cartuchos y plataformas",
    "p": "Su sustitución depende del desgaste y del estado observado, no de una fecha fija.",
    "items": [
     "Tanque: sustitúyalo si la película tiene perforaciones, cortes, arrugas o surcos, si el desgaste afecta la calidad o si hay fallos que solo ocurren con ese tanque [oficial]",
     "Formlabs estima una vida de más de 75 000 capas por tanque con cualquier material Formlabs. Es una estimación del fabricante, no un criterio de sustitución; el error 1.6.11 avisa cuando se supera la vida recomendada [oficial]",
     "Mezclador: Formlabs recomienda sustituirlo cada vez que se sustituye el tanque y limpiarlo a fondo al cambiar de resina [oficial]",
     "Cartucho: contiene y dispensa de forma fiable un litro. La mayoría de las resinas dura 24 meses; la fecha de producción está en la etiqueta de la base [oficial]",
     "Revise entre impresiones si hay fugas en el faldón y en la válvula de mordida del cartucho; si las hay, no lo use [oficial]",
     "Plataforma estándar: imprescindible con Durable, Flexible 80A y Elastic 50A. La Form 4 Flex Build Platform no es compatible con estas resinas [oficial]",
     "Una plataforma con rayas profundas o rebabas debe limpiarse o sustituirse [oficial]"
    ],
    "guias": [
     "sustituir-tanque",
     "identificar-tanque-danado",
     "instalar-cartucho",
     "instalar-mezclador"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
    ],
    "fotos": [
     "C04-03",
     "C09-04"
    ]
   },
   {
    "id": "33.8",
    "t": "Piezas imprimibles oficiales",
    "p": "Formlabs publica archivos para imprimir accesorios y piezas de la Form 4. Imprímalos con el material indicado.",
    "items": [
     "Imprima solo los archivos descargados del artículo oficial de piezas imprimibles [oficial] [ACP]",
     "Registre en el inventario las piezas imprimidas y su material [ACP]",
     "Las piezas que se instalan dentro de la impresora (clip HDMI, herramienta de cubierta, herramienta de recorte del émbolo) las usa solo el técnico autorizado [tecnico]",
     "El tapón de escape permite conectar el VOC Extractor o diseñar un adaptador propio de extracción de aire [oficial] [opcional]",
     "La calza para cartuchos Tough evita interrupciones del dispensado con cartuchos de lote 20251022 o posterior [oficial]"
    ],
    "tabla": {
     "cab": [
      "Pieza",
      "Uso",
      "Material indicado"
     ],
     "filas": [
      [
       "Tapón de escape (Exhaust plug)",
       "Acceso para extracción de aire",
       "No indicado (STL y STEP)"
      ],
      [
       "Bandeja de herramientas",
       "Guarda calzas y llaves",
       "Diseñada para Fuse 1 (SLS)"
      ],
      [
       "Soporte para plataformas",
       "Guardar plataformas",
       "No indicado (STL, STEP y FORM)"
      ],
      [
       "Soportes para lámina de limpieza (66)",
       "Retirar la lámina de limpieza",
       "Cualquier resina Formlabs"
      ],
      [
       "Mango de la plataforma",
       "Sustituir un mango roto",
       "No indicado (STL)"
      ],
      [
       "Clip de retención HDMI",
       "Sujetar el cable HDMI de la LPU",
       "Nylon 12 (SLS) o la mayoría de las resinas"
      ],
      [
       "Faldón de la bomba (RPS)",
       "Posicionar la bomba de resina",
       "Tough 2000 V2 recomendada"
      ],
      [
       "Calza para cartuchos Tough",
       "Mitigar el dispensado lento",
       "General Purpose, Fast Model o familia Tough"
      ],
      [
       "Herramienta de cubierta",
       "Alinear las bisagras",
       "Cualquier material no flexible"
      ],
      [
       "Herramienta de recorte del émbolo",
       "Recortar el émbolo atascado",
       "Resina rígida (Grey, Tough 1500, Rigid 10K)"
      ]
     ],
     "nota": "Fuente: Printable parts for Formlabs devices y Form 4 generation error messages."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Printable-parts-for-Formlabs-devices/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C33-03",
     "C33-04"
    ]
   },
   {
    "id": "33.9",
    "t": "Repuestos y componentes reemplazables (técnico autorizado)",
    "p": "Formlabs publica guías de sustitución para la Form 4. Son procedimientos de reparación reservados al técnico autorizado; el operador solo identifica la necesidad y la comunica.",
    "items": [
     "Componentes con guía oficial: LPU 4, unidad de retroiluminación, panel difusor, filtro del ventilador de la LPU, SOM, placa base (anterior y posterior al 2024-11-15), fuente de alimentación, pantalla táctil y bisagras de la cubierta [oficial] [tecnico]",
     "La biblioteca de errores cita además: placa LevelSense, placas RFID de cartucho y de tanque, piso del cartucho, accionamiento del mezclador, sensor de temperatura de resina, cámara, final de carrera Z, pestillo del tanque y ventilador de la LPU [oficial] [tecnico]",
     "Herramientas: destornillador hexagonal de 2,5 mm (bandeja de herramientas), hexagonal de 2 mm, destornillador Phillips, pinzas antiestáticas y muñequera antiestática, según la guía [oficial] [tecnico]",
     "Las piezas incorrectas pueden causar quemaduras, descargas, incendio o explosión. Deseche las piezas según la normativa local [oficial]",
     "Tras sustituir la LPU: Inspect optics, Align build platform e impresión de prueba [oficial] [tecnico]",
     "Tras sustituir el SOM: actualice el firmware y pruebe la impresora [oficial] [tecnico]",
     "El filtro de malla trasero sí lo limpia el operador: se retira con la mano, se aspira y se vuelve a colocar [oficial]",
     "No suponga que la institución tiene repuestos: confirme las existencias en el inventario antes de programar una intervención [ACP] [verificar]"
    ],
    "av": [
     {
      "nivel": "PELIGRO",
      "txt": "Desconecte el cable de alimentación y espere cinco minutos antes de cualquier sustitución. No haga mantenimiento con la impresora conectada [oficial] [tecnico]"
     }
    ],
    "tabla": {
     "cab": [
      "Componente",
      "Tiempo estimado",
      "Herramientas indicadas"
     ],
     "filas": [
      [
       "LPU 4",
       "15–30 min",
       "Hexagonal de 2,5 mm, guantes"
      ],
      [
       "Unidad de retroiluminación",
       "30 min",
       "Hexagonal de 2,5 mm, guantes"
      ],
      [
       "Filtro del ventilador de la LPU",
       "15 min",
       "Hexagonal de 2,5 mm, guantes"
      ],
      [
       "SOM",
       "30 min",
       "Hexagonales de 2,5 y 2 mm, pinzas ESD, guantes"
      ],
      [
       "Panel difusor",
       "30 min",
       "Hexagonal de 2,5 mm, Phillips, guantes"
      ],
      [
       "Fuente de alimentación",
       "45 min",
       "Hexagonal de 2,5 mm, Phillips, guantes"
      ],
      [
       "Pantalla táctil",
       "20 min",
       "Hexagonal de 2,5 mm, guantes"
      ],
      [
       "Bisagras de la cubierta",
       "30–45 min",
       "Hexagonales de 2,5 y 2 mm, herramienta de cubierta, guantes"
      ],
      [
       "Placa base",
       "No indicado",
       "Hexagonales de 2,5 y 2 mm, muñequera antiestática, guantes"
      ]
     ],
     "nota": "Fuente: guías oficiales Replacing the Form 4… Solo técnico autorizado."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit-fan-filter/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-motherboard-post-2024-11-15/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-motherboard-pre-2024-11-15/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-diffuser-panel/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-power-supply/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-cover-hinges/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C01-04",
     "C01-03"
    ]
   },
   {
    "id": "33.10",
    "t": "Adquisición de repuestos y suministros",
    "p": "Criterios para comprar y reponer elementos sin salirse de las recomendaciones del fabricante.",
    "items": [
     "Los repuestos de la Form 4 (LPU, retroiluminación, placa base, fuente, filtros y placas) se venden en la tienda de Formlabs o se piden a soporte, como el final de carrera Z [oficial]",
     "Algunos suministros de mantenimiento no se venden en formlabs.com; Formlabs lista proveedores externos por región (Norteamérica, UE, Suiza y Reino Unido) [oficial]",
     "Las fuentes consultadas no listan proveedores para Panamá ni para América Latina: confirme el canal con el distribuidor autorizado [verificar]",
     "Formlabs no ha probado ni aprobado ningún UPS. Consumo de la Form 4/4B: de 150 a 250 W en uso normal y 480 W en pico; no requiere onda sinusoidal pura [oficial]",
     "Mantenga en el inventario un mínimo de consumibles críticos (guantes, IPA, toallas, PEC*PAD) definido por el responsable del equipo [ACP]",
     "Antes de comprar, confirme la compatibilidad exacta con la Form 4 (no Form 4L ni Form 3) y la versión del material [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Formlabs-approved-distributors-for-supplies-SLA/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Printable-parts-for-Formlabs-devices/"
    ],
    "fotos": [
     "C28-07"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "33.1",
    "m": "herramientas"
   }
  ]
 },
 {
  "n": 34,
  "id": "registros",
  "icon": "calendar",
  "nivel": "Todos",
  "titulo": "Registros: calendario, inventario, tanques y bitácora",
  "resumen": "Cómo usar los cuatro registros locales del manual: calendario de mantenimiento, inventario de resinas, control de tanques y bitácora. Los datos se guardan solo en el navegador del equipo (localStorage), no se sincronizan entre computadoras y deben exportarse con regularidad como respaldo.",
  "secciones": [
   {
    "id": "34.1",
    "t": "Propósito y alcance de los registros",
    "p": "Los registros documentan el uso y el mantenimiento de la Form 4 con datos que introduce el personal. No se conectan con la impresora.",
    "items": [
     "El manual incluye cuatro registros: calendario de mantenimiento, inventario de resinas, control de tanques y bitácora de impresiones y mantenimiento [ACP]",
     "Todos los datos se introducen a mano; el manual no lee los sensores ni el historial de la impresora [ACP]",
     "Las estadísticas que muestra el manual se calculan solo con los registros introducidos; no estiman ni inventan datos de producción [ACP]",
     "Los criterios de mantenimiento y sustitución proceden de Formlabs; los intervalos de calendario que no fija Formlabs son propuestas institucionales [oficial] [ACP]",
     "Los registros complementan, pero no sustituyen, los sistemas oficiales de mantenimiento y activos de la ACP [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ]
   },
   {
    "id": "34.2",
    "t": "Dónde se guardan los datos (localStorage)",
    "p": "El manual funciona sin conexión y guarda los registros en el almacenamiento local (localStorage) del navegador con el que se abre.",
    "items": [
     "Los datos quedan solo en ese navegador y en ese perfil de usuario de esa computadora [ACP]",
     "No se sincronizan entre computadoras, navegadores ni usuarios: lo registrado en un equipo no aparece en otro [ACP]",
     "Borrar los datos de navegación o del sitio, usar una ventana privada o de incógnito, reinstalar el navegador o cambiar de perfil puede eliminar o esconder los registros [ACP]",
     "Abrir el manual desde otra ubicación o carpeta puede tratarse como un sitio distinto y mostrar registros vacíos [ACP] [verificar]",
     "Designe una sola computadora y un solo navegador como puesto oficial de registro de la Form 4 [ACP]",
     "No guarde en los registros contraseñas, direcciones IP, nombres de red ni datos personales sensibles [ACP]"
    ],
    "av": [
     {
      "nivel": "ADVERTENCIA",
      "txt": "Si se borran los datos del navegador, se pierden los registros no exportados. Exporte un respaldo con regularidad [ACP]"
     }
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ]
   },
   {
    "id": "34.3",
    "t": "Respaldo, exportación e importación",
    "p": "Procedimiento propuesto para no perder información y poder trasladarla a otro equipo.",
    "items": [
     "Exporte un respaldo JSON completo al menos una vez por semana y siempre antes de actualizar el navegador o el sistema [ACP]",
     "Use la exportación CSV para análisis en hojas de cálculo o informes; para restaurar, use el respaldo JSON [ACP]",
     "Guarde los respaldos en una carpeta institucional con copia de seguridad, no solo en el escritorio del equipo [ACP]",
     "Nombre los archivos con la fecha, por ejemplo «form4_registros_AAAA-MM-DD.json» [ACP]",
     "Para pasar los datos a otro equipo: exporte en el original e importe el JSON en el nuevo; compruebe después que estén todos los registros [ACP]",
     "Compruebe en la pantalla de importación si los datos se combinan con los existentes o los reemplazan antes de confirmar [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ]
   },
   {
    "id": "34.4",
    "t": "Calendario de mantenimiento",
    "p": "El programa oficial de la Form 4 organiza las tareas por momento (entre impresiones, al cambiar de resina, según necesidad) y no por fechas fijas.",
    "items": [
     "Cada tarea muestra componente, nombre, frecuencia, fuente, última ejecución, próxima revisión, responsable, estado, procedimiento y observaciones [ACP]",
     "Estados disponibles: Al día, Próximo a vencer, Vencido, Pendiente de inspección y Requiere servicio técnico [ACP]",
     "Las tareas entre impresiones se registran por impresión, no por fecha [oficial] [ACP]",
     "Las tareas según necesidad (LPU, husillo Z, firmware y PreForm) llevan un intervalo de revisión propuesto por la institución, marcado como [ACP] en el calendario [ACP]",
     "Los consumibles que dependen del desgaste (tanque, mezclador y cartucho) se evalúan con los criterios oficiales de daño, desgaste o vida útil, no con una fecha inventada [oficial] [ACP]",
     "Formlabs ofrece el programa de mantenimiento en PDF (solo en inglés) como recurso descargable [oficial]"
    ],
    "tabla": {
     "cab": [
      "Componente",
      "Tarea oficial",
      "Momento",
      "Tiempo estimado"
     ],
     "filas": [
      [
       "Plataforma",
       "Inspeccionar y limpiar resina líquida o curada",
       "Entre impresiones",
       "0,1 h"
      ],
      [
       "Cartucho",
       "Revisar fugas en el faldón y en la válvula de mordida",
       "Entre impresiones",
       "0,1 h"
      ],
      [
       "Cartucho",
       "Comprobar la vida útil (24 meses para la mayoría de las resinas)",
       "Entre impresiones",
       "0,1 h"
      ],
      [
       "Tanque",
       "Revisar residuos con el rascador plástico",
       "Entre impresiones",
       "0,1 h"
      ],
      [
       "Mezclador",
       "Limpiar a fondo con IPA o TPM",
       "Al cambiar de resina",
       "0,2 h"
      ],
      [
       "PreForm",
       "Buscar actualizaciones",
       "Según necesidad",
       "0,1 h"
      ],
      [
       "Firmware",
       "Consultar si hay actualizaciones (instalación autorizada)",
       "Según necesidad",
       "0,1 h"
      ],
      [
       "Tanque",
       "Inspeccionar daños y desgaste tras un fallo",
       "Según necesidad",
       "0,2 h"
      ],
      [
       "LPU",
       "Inspeccionar la textura de liberación",
       "Según necesidad",
       "0,2 h"
      ],
      [
       "Husillo del eje Z",
       "Inspeccionar; limpiar y lubricar si hace falta",
       "Según necesidad",
       "0,3 h"
      ]
     ],
     "nota": "Fuente: Schedule of maintenance (Form 4 generation). Los intervalos de calendario adicionales son propuestas [ACP]"
    },
    "guias": [
     "mantenimiento-preventivo"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ]
   },
   {
    "id": "34.5",
    "t": "Inventario de resinas",
    "p": "Registro de cada cartucho o envase recibido, con identificación visual del material.",
    "items": [
     "Campos: nombre de la resina, versión, color, código de lote, fecha de recepción, apertura y vencimiento, cantidad estimada, tanque asignado, ubicación, estado y observaciones [ACP]",
     "El número de lote está en la parte inferior o en el faldón del cartucho; en los cartuchos con formato AAAAMMDD indica la fecha de producción [oficial]",
     "Calcule el vencimiento con la fecha del lote y la vida útil de cada resina, según el artículo oficial de elección de material (24 meses para la mayoría) [oficial]",
     "Ejemplo oficial: una Clear Resin con lote 20190531 debería imprimir bien al menos hasta el 31 de mayo de 2021 [oficial]",
     "La cantidad restante se estima y registra a mano; el manual no lee el nivel real del cartucho [ACP]",
     "Para las resinas de la familia Tough, registre el lote: los lotes anteriores al 20251022 requieren atención ante el error 1.227.5 [oficial]",
     "Registre la versión del material: el cartucho debe coincidir en resina y versión con el trabajo (error 1.6.27) [oficial]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-Care/",
     "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ],
    "fotos": [
     "C09-04"
    ]
   },
   {
    "id": "34.6",
    "t": "Control de tanques",
    "p": "Registro individual de cada tanque, con sus inspecciones y su estado, sin porcentajes de vida inventados.",
    "items": [
     "Campos: identificador interno, material asignado, fechas de instalación y de primer uso, horas y capas (si se dispone del dato), impresiones, estado de la película, de las bandas de desgaste y del mezclador, inspecciones, última limpieza, observaciones y fecha de sustitución [ACP]",
     "Estados: Disponible, En uso, Pendiente de limpieza, Pendiente de inspección, Dañado y Retirado [ACP]",
     "Criterios oficiales para marcarlo como dañado: perforaciones, cortes, arrugas o surcos en la película; desgaste que afecta la calidad; fallos que solo ocurren con ese tanque [oficial]",
     "Los rayones del mezclador y la cavitación (puntos de unos 1 mm) suelen ser daños estéticos: regístrelos y cambie la zona de impresión [oficial]",
     "Compruebe y registre que las dos bandas de desgaste estén instaladas; protegen la película del mezclador [oficial]",
     "Registre como capas el dato que muestre la impresora o Dashboard, si lo hay; no calcule porcentajes de vida útil [verificar] [ACP]",
     "Al reprogramar un tanque para otra resina (Ignore en el error 1.6.10), el tanque debe estar limpio y sin resina; registre el cambio [oficial] [ACP]"
    ],
    "guias": [
     "inspeccionar-tanque",
     "identificar-tanque-danado"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
     "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Reprogramming-a-resin-tank-Form-4-generation/"
    ],
    "fotos": [
     "C04-04"
    ]
   },
   {
    "id": "34.7",
    "t": "Bitácora de impresiones y mantenimiento",
    "p": "Registro cronológico de cada impresión, incidencia y tarea de mantenimiento.",
    "items": [
     "Campos de impresión: fecha, proyecto, pieza, resina y versión, altura de capa, tiempo de impresión, consumo estimado, tanque, plataforma, operador y resultado [ACP]",
     "Campos de posprocesado: tiempo y equipo de lavado, tiempo y temperatura de curado y equipo de curado, según las tablas oficiales de cada material [ACP]",
     "Ante un error, registre el código completo, el texto en inglés, la foto, los pasos realizados y el resultado [oficial] [ACP]",
     "Registre las actualizaciones de firmware y PreForm (versiones anterior y nueva) y los restablecimientos de fábrica [ACP]",
     "La bitácora aporta los datos que pide soporte: intentos previos, impresiones correctas y fallidas, altura de capa y resina [oficial]",
     "Edite o elimine entradas solo para corregir errores de captura; deje constancia en Observaciones [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/"
    ]
   },
   {
    "id": "34.8",
    "t": "Buenas prácticas de calidad del registro",
    "p": "Recomendaciones para que los registros sean fiables y útiles en auditorías y en casos de soporte.",
    "items": [
     "Registre cada tarea el mismo día en que se realiza, con fechas en formato AAAA-MM-DD [ACP]",
     "Use siempre los mismos identificadores internos de tanques, plataformas y cartuchos [ACP]",
     "Identifique al responsable de cada entrada con su nombre o código de empleado, según la política institucional [ACP]",
     "Revise una vez al mes las tareas vencidas y los materiales próximos a vencer [ACP]",
     "Guarde el nombre de serie de la impresora solo en el inventario institucional restringido, no en documentos compartidos [ACP]",
     "Conserve los respaldos exportados el tiempo que establezca la política de archivo de la ACP [ACP] [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "34.5",
    "m": "inventario"
   },
   {
    "sec": "34.6",
    "m": "tanques"
   },
   {
    "sec": "34.7",
    "m": "bitacora"
   }
  ]
 },
 {
  "n": 35,
  "id": "soporte",
  "icon": "help",
  "nivel": "Todos",
  "titulo": "Soporte técnico, referencias y datos por verificar",
  "resumen": "Cómo preparar una solicitud de soporte con los datos que pide Formlabs, sin publicar identificadores sensibles; documentación oficial de referencia; distribuidores y suministros; niveles de autorización propuestos; y lista de datos y discrepancias pendientes de verificar.",
  "secciones": [
   {
    "id": "35.1",
    "t": "Canales de soporte oficiales",
    "p": "Formlabs atiende las solicitudes por su portal de soporte y por medio de los distribuidores autorizados (partners).",
    "items": [
     "Formlabs Support: formulario de contacto en support.formlabs.com/s/contact-support [oficial]",
     "Distribuidor autorizado: listado oficial de partners en formlabs.com/global/company/partners/ [oficial]",
     "Ante un derrame extenso, o si la resina pudo entrar en la impresora, contacte de inmediato y envíe fotos [oficial]",
     "En la ACP, las solicitudes las canaliza la persona designada como responsable del equipo, que guarda el número de caso en la bitácora [ACP]",
     "El distribuidor autorizado de la institución y sus datos de contacto están por confirmar [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
    ]
   },
   {
    "id": "35.2",
    "t": "Preparar una solicitud de soporte",
    "p": "Datos que Formlabs pide para dar la respuesta más rápida y eficaz.",
    "items": [
     "Registros de diagnóstico de la impresora (archivo FORMLOGS o carga autorizada) [oficial]",
     "Nombre de serie de la impresora, enviado solo por el canal oficial de soporte [oficial] [ACP]",
     "Fotos del código de error y de cualquier otro síntoma [oficial]",
     "Contexto: si ocurrió tras la instalación, tras una actualización de software u otro cambio; frecuencia, y si es persistente o intermitente [oficial]",
     "Resina, versión y número de lote; altura de capa y ajustes de impresión [oficial]",
     "Archivos FORM del modelo y descripción de intentos previos, con las impresiones correctas y fallidas [oficial]",
     "Todos los pasos de solución ya intentados; por ejemplo: «Reorienté el modelo en PreForm. Inspeccioné el tanque y no vi daños, opacidad ni residuos» [oficial]",
     "Para derrames: foto del derrame inicial, foto cenital de la textura de liberación, resina y versión, archivo FORM, registros y causa (impresión fallida o tanque dañado) [oficial]"
    ],
    "guias": [
     "solicitar-soporte"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/"
    ]
   },
   {
    "id": "35.3",
    "t": "Identificación del equipo sin publicar datos sensibles",
    "p": "Formlabs identifica cada máquina con un nombre de serie (serial name), no con un número de serie. Es un dato que se entrega a soporte, pero que no debe publicarse.",
    "items": [
     "El nombre de serie está en la etiqueta del panel trasero, con el formato Form4-AdjetivoAnimal (Form4-AdjectiveAnimal) [oficial]",
     "En la pantalla se ve en la barra de estado (formato AdjectiveAnimal), salvo que la impresora tenga un nombre personalizado; también en Settings › General › About this printer [oficial]",
     "El programa de mantenimiento indica además tocar el icono de la impresora en la pantalla Home [oficial]",
     "Un nombre de visualización personalizado (Settings › General) evita mostrar el nombre de serie en la barra de estado [oficial] [ACP]",
     "El modelo (Form 4 o Form 4B) aparece en el campo Model de About this printer [oficial]",
     "Las direcciones MAC están en Settings › General › About this printer › Wi-Fi MAC address y Ethernet MAC address; entréguelas solo a TI [oficial] [ACP]",
     "No incluya el nombre de serie, la IP, contraseñas ni nombres de red en este manual, en capturas de pantalla ni en documentos compartidos [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/viewing-the-mac-address-of-your-formlabs-device/",
     "https://formlabs.com/global/support/Changing-your-printer-s-display-name-Form-4-and-Form-4L-generation/"
    ],
    "fotos": [
     "C07-02"
    ]
   },
   {
    "id": "35.4",
    "t": "Garantía, traslado y envío a servicio",
    "p": "El embalaje original se exige para el servicio en garantía y protege la impresora en el transporte.",
    "items": [
     "El embalaje incluye una caja de cartón, dos insertos inferiores de espuma, uno superior, una bolsa de nailon y una funda de microfibra [oficial]",
     "Antes de embalar, retire la plataforma, el mezclador, el tanque y el cartucho, apague la impresora y desconéctela [oficial]",
     "Limpie la resina de la plataforma y guárdela lejos de la luz solar; guarde el tanque con su tapa y el cartucho con la tapa de ventilación cerrada [oficial]",
     "Si envía la impresora a Formlabs para servicio, no incluya la plataforma, el tanque, los cables ni otros accesorios: no se devuelven [oficial]",
     "Precinte la caja con cinta reforzada en todas las juntas y esquinas [oficial]",
     "Coordine cualquier envío con el área de compras o logística y regístrelo en la bitácora [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Shipping-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/"
    ],
    "fotos": [
     "C05-08"
    ]
   },
   {
    "id": "35.5",
    "t": "Documentación oficial de referencia",
    "p": "Documentos oficiales que respaldan este manual. Prevalece siempre la versión más reciente publicada por Formlabs.",
    "items": [
     "Manual de la Form 4 en PDF, disponible en español en el artículo Manuals and documentation [oficial]",
     "Guía de inicio rápido de la Form 4 (artículo y PDF en inglés) [oficial]",
     "Programa de mantenimiento de la generación Form 4 (artículo y PDF en inglés) [oficial]",
     "Mensajes de error de la generación Form 4 y notas de versión del firmware y de PreForm [oficial]",
     "Hojas de datos de seguridad (SDS) y fichas técnicas (TDS) de cada resina y de la solución de lavado. Formlabs publica SDS en español para la mayoría de sus resinas y para la solución de lavado [SDS] [TDS]",
     "Lea el manual de instrucciones y sus indicaciones de seguridad antes de usar la Form 4 [oficial]"
    ],
    "tabla": {
     "cab": [
      "Documento",
      "Uso",
      "Enlace"
     ],
     "filas": [
      [
       "Form 4 manual (ES)",
       "Manual de instrucciones y seguridad",
       "https://media.formlabs.com/m/24f22be14aa1525e/original/-ES-Form-4-Manual.pdf"
      ],
      [
       "Manuals and documentation",
       "Índice de manuales y guías",
       "https://formlabs.com/global/support/Manuals-and-documentation/"
      ],
      [
       "Quick Start Guide (Form 4)",
       "Instalación y primeros pasos",
       "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/"
      ],
      [
       "Schedule of maintenance (Form 4 generation)",
       "Mantenimiento preventivo",
       "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
      ],
      [
       "Form 4 generation error messages",
       "Mensajes de error",
       "https://formlabs.com/global/support/Form-4-generation-error-messages/"
      ],
      [
       "Firmware release notes",
       "Versiones de firmware",
       "https://formlabs.com/global/support/Firmware-Release-Notes/"
      ],
      [
       "PreForm release notes",
       "Versiones de PreForm",
       "https://formlabs.com/global/support/PreForm-Release-Notes/"
      ],
      [
       "SDS Grey Resin V5 (ES)",
       "Seguridad química de referencia",
       "https://media.formlabs.com/m/7454582a3b77ccf4/original/-ES-Safety-Data-Sheet-Grey-V5-Resin.pdf"
      ]
     ],
     "nota": "Enlaces copiados de los artículos oficiales consultados el 2026-12-03."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Manuals-and-documentation/",
     "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Firmware-Release-Notes/",
     "https://formlabs.com/global/support/PreForm-Release-Notes/"
    ],
    "fotos": [
     "C01-01"
    ]
   },
   {
    "id": "35.6",
    "t": "Distribuidores y suministros aprobados",
    "p": "Formlabs publica una lista de proveedores externos para los suministros de mantenimiento que no vende directamente.",
    "items": [
     "Suministros listados por Formlabs: guantes de nitrilo no reactivos, PEC*PAD, TPM, acetato de n-butilo, IPA al 90 % o más (UE y Reino Unido) y rascadores plásticos para tanque [oficial]",
     "La lista cubre Norteamérica, la Unión Europea, Suiza y el Reino Unido; no incluye Panamá [oficial] [verificar]",
     "No use en la óptica productos no recomendados por Formlabs o por un proveedor de servicio certificado: pueden dañar la máquina [oficial]",
     "Formlabs no ha probado ni aprobado ningún UPS; considere el consumo de la Form 4/4B (de 150 a 250 W normal, 480 W pico) [oficial]",
     "Los repuestos y consumibles de marca Formlabs se compran en la tienda oficial o a través del distribuidor autorizado [oficial] [verificar]",
     "Consulte la sección «Formlabs-approved distributors» antes de cualquier compra de mantenimiento [ACP]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Formlabs-approved-distributors-for-supplies-SLA/"
    ]
   },
   {
    "id": "35.7",
    "t": "Niveles de autorización (propuesta)",
    "p": "Propuesta de reparto de tareas para la Form 4 en la División de Ingeniería. Debe aprobarla la jefatura correspondiente.",
    "items": [
     "Usuario nuevo: consulta el manual, prepara modelos en PreForm y opera la impresora bajo supervisión [ACP]",
     "Operador capacitado: imprime, retira piezas, lava, cura, limpia el tanque, la plataforma, la LPU y el filtro de malla, resuelve errores de consumibles y descarga registros [ACP]",
     "Técnico autorizado: reasienta cables internos y sustituye la LPU, la retroiluminación, el SOM, la placa base, la fuente, las placas de sensores y otros componentes según las guías oficiales [ACP] [tecnico]",
     "Responsable del equipo: autoriza actualizaciones de firmware, restablecimientos de fábrica y reprogramación de tanques, y canaliza el soporte [ACP]",
     "Seguridad informática: autoriza cualquier conexión Wi-Fi, a internet, Dashboard, Form Mobile, Remote Assistance o Analytics [ACP]",
     "Salud ocupacional y ambiente: valida el EPP y el procedimiento de eliminación de resina, disolventes y piezas curadas [ACP]"
    ],
    "tabla": {
     "cab": [
      "Tarea",
      "Nivel mínimo propuesto"
     ],
     "filas": [
      [
       "Consultar la versión de firmware",
       "Operador capacitado"
      ],
      [
       "Instalar o revertir firmware",
       "Responsable del equipo o técnico autorizado"
      ],
      [
       "Restablecimiento de fábrica",
       "Responsable del equipo"
      ],
      [
       "Descargar registros de diagnóstico",
       "Operador capacitado"
      ],
      [
       "Limpiar el tanque y la LPU",
       "Operador capacitado"
      ],
      [
       "Align build platform",
       "Operador capacitado"
      ],
      [
       "Sustituir el filtro del ventilador de la LPU",
       "Técnico autorizado"
      ],
      [
       "Sustituir la LPU, la placa base o el SOM",
       "Técnico autorizado"
      ],
      [
       "Activar Wi-Fi, Dashboard o Remote Assistance",
       "Con autorización de seguridad informática"
      ]
     ],
     "nota": "Propuesta institucional [ACP], no aprobada."
    },
    "fuentes": [
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
    ]
   },
   {
    "id": "35.8",
    "t": "Datos por verificar en el equipo institucional",
    "p": "Información que no puede obtenerse de las fuentes oficiales y que debe confirmarse en la Form 4 de la ACP o con documentación adicional.",
    "items": [
     "Modelo exacto (Form 4 o Form 4B) en Settings › General › About this printer › Model [verificar]",
     "Versión de firmware instalada y versión de PreForm de cada computadora que envía trabajos [verificar]",
     "Fecha de fabricación, para saber qué guía de placa base aplica (anterior o posterior al 2024-11-15), y tipo de imanes de la cubierta (pegados o bajo el embellecedor) [verificar]",
     "Modo de conexión autorizado (USB, Ethernet o Wi-Fi) y si se debe deshabilitar el hardware Wi-Fi con el procedimiento oficial [verificar] [opcional]",
     "Existencias de repuestos y consumibles: tanques, mezcladores, plataformas, filtros, cartuchos, IPA y PEC*PAD [verificar]",
     "Distribuidor autorizado en Panamá, estado de la garantía y ubicación del embalaje original [verificar]",
     "Equipos de posprocesado disponibles (generación de Form Wash y Form Cure) y disolvente usado [verificar]",
     "Normativa local y procedimiento institucional para eliminar resina líquida, disolvente contaminado y resina curada [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Checking-a-printer-s-model-type/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-motherboard-post-2024-11-15/",
     "https://formlabs.com/global/support/Replacing-the-Form-4-motherboard-pre-2024-11-15/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/",
     "https://formlabs.com/global/support/Disposing-of-resin/"
    ],
    "fotos": [
     "S35-01"
    ]
   },
   {
    "id": "35.9",
    "t": "Discrepancias registradas en las fuentes",
    "p": "Contradicciones o diferencias detectadas entre artículos oficiales. Se aplica el criterio más conservador mientras se confirman.",
    "items": [
     "Ruta de la versión de firmware: el artículo genérico indica Settings › System › Printer Details; el de actualización indica Settings › Firmware Updates para la Form 4, y los datos del equipo están en Settings › General › About this printer [verificar]",
     "Error 1.5.1: la fuente pide un ambiente «below 18 °C», pero el rango de funcionamiento especificado es de 18 a 28 °C [verificar]",
     "Concentración de IPA: los artículos de derrames citan IPA limpio al 70 % o más; la limpieza de la textura de liberación, al 90 % o más no reciclado; el lavado, al 90 % o más. Use al menos el 90 % en la óptica [oficial] [ACP]",
     "Limpieza de la LPU: el programa de mantenimiento indica toallita fotográfica seca y perilla sopladora (IPA solo si hace falta); el artículo de la textura de liberación indica toallita no abrasiva empapada en IPA [oficial] [verificar]",
     "Resina curada: varios artículos permiten desecharla como residuo doméstico; en la ACP, la eliminación sigue la normativa local y el procedimiento institucional [oficial] [ACP]",
     "Error 1.6.9: «Tank missing alert» en el programa de mantenimiento y «Tank is missing» en el artículo de errores [verificar]",
     "Nombre de serie: etiqueta trasera y Settings › General › About this printer (artículo de desembalaje), frente a tocar el icono de la impresora en Home (programa de mantenimiento) [verificar]",
     "El artículo de desembalaje enlaza la configuración del Finish Kit con un artículo de la Form 2; use el artículo específico de la generación Form 4 [verificar]"
    ],
    "fuentes": [
     "https://formlabs.com/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/",
     "https://formlabs.com/global/support/Updating-firmware-SLA/",
     "https://formlabs.com/global/support/Form-4-generation-error-messages/",
     "https://formlabs.com/3d-printers/resin/tech-specs/",
     "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
     "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
     "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
     "https://formlabs.com/global/support/Disposing-of-resin/",
     "https://formlabs.com/global/support/Receiving-and-unboxing-your-Form-4-generation-printer/",
     "https://formlabs.com/global/support/Setting-up-and-using-the-Finish-Kit-Form-4-generation/"
    ]
   }
  ],
  "modulos": [
   {
    "sec": "35.8",
    "m": "verificar"
   }
  ]
 }
];
