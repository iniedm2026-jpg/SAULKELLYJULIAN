/* Árboles de diagnóstico. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.diagTrees = [
 {
  "id": "impresion-sin-pieza",
  "titulo": "La impresión terminó, pero no hay ninguna pieza en la plataforma",
  "cat": "impresion",
  "sintomas": [
   "plataforma vacía",
   "no salió nada",
   "la pieza quedó en el tanque",
   "solo quedó la balsa",
   "impresión terminada sin pieza"
  ],
  "cap": 16,
  "fuentes": [
   "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
   "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
   "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
   "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
   "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/",
   "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
   "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Existe resina curada dentro del tanque?",
    "ayuda": "Con guantes, recorra la película del tanque con el raspador plástico incluido (nunca con herramientas metálicas). La pieza completa o una silueta de la balsa pueden haber quedado adheridas a la película.",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "n2": {
    "q": "¿La película del tanque está perforada o tiene gubias, o el tanque pierde resina por la base?",
    "ayuda": "Inspeccione la película a contraluz sin apoyar el tanque sobre otros objetos.",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el uso de la impresora. Si hay fuga, coloque el interruptor en la posición 0, desconecte el cable de alimentación y siga el procedimiento de derrame. Un tanque perforado o con gubias debe desecharse y sustituirse de inmediato por riesgo de fuga. Si la resina llegó al interior de la impresora o debajo del LPU, no intente repararlo: tome fotos y escale a soporte autorizado de Formlabs o al distribuidor autorizado. [oficial] [tecnico]",
    "causas": [
     "Película del tanque perforada o con gubias",
     "Restos curados entre el tanque y el LPU",
     "Uso de herramientas afiladas dentro del tanque"
    ],
    "guia": "derrame",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "n3": {
    "q": "¿La plataforma estaba correctamente instalada (seguro bajado) y limpia antes de imprimir?",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Antes de reintentar, retire cualquier resina curada del tanque imprimiendo una lámina de limpieza («Maintenance › Print cleaning sheet», Mantenimiento › Imprimir lámina de limpieza) y filtre la resina con un filtro de malla fina de 190 µm. Limpie la plataforma con IPA y toallas de papel, retire la resina curada con un raspador y vuelva a instalarla con el seguro bajado. La resina líquida dejada en la plataforma puede curarse con la luz ambiental y causar problemas de adherencia. [oficial]",
    "causas": [
     "Plataforma mal asegurada",
     "Resina líquida o curada en la superficie de la plataforma"
    ],
    "guia": "limpiar-plataforma",
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "n4": {
    "q": "¿Se verificó en PreForm que el material y su versión coinciden con el cartucho y el tanque instalados?",
    "ayuda": "En PreForm: «Edit Job Setup» (Editar configuración del trabajo) › material y versión. Compare con la etiqueta del cartucho.",
    "op": [
     {
      "t": "Sí",
      "go": "n5"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Seleccione en «Edit Job Setup» la resina y la versión exactas del cartucho instalado, regenere el trabajo y vuelva a cargarlo. Las versiones de un material son formulaciones distintas y no siempre son compatibles entre sí. Antes de reintentar, retire cualquier resina curada del tanque con una lámina de limpieza y filtre la resina. [oficial]",
    "causas": [
     "Material o versión de material incorrectos en el trabajo"
    ],
    "guia": "preparar-modelo-preform",
    "ref": "https://formlabs.com/global/support/Selecting-a-material-in-PreForm/"
   },
   "n5": {
    "q": "¿La impresión utilizaba soportes y balsa adecuados (PreForm no marcaba zonas en rojo sin soporte)?",
    "op": [
     {
      "t": "Sí",
      "go": "n6"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Genere soportes con «Supports › Auto-Generate All» y añada puntos de contacto manuales donde PreForm marque zonas en rojo. Si imprime directamente sobre la plataforma, deje al menos un borde de la cara de apoyo sin chaflán. Revise la primera capa con la herramienta «Slicer»: la balsa puede ser demasiado pequeña o estrecha. Antes de reintentar, limpie el tanque con una lámina de limpieza. [oficial]",
    "causas": [
     "Modelo sin soportes o con soportes insuficientes",
     "Balsa pequeña o estrecha",
     "Pieza directa en plataforma con todos los bordes achaflanados"
    ],
    "guia": "generar-soportes",
    "ref": "https://formlabs.com/global/support/Supporting-a-model-PreForm/"
   },
   "n6": {
    "q": "¿La pieza estaba orientada correctamente (secciones grandes cerca de la plataforma y sin copas de succión marcadas en amarillo con «Show Cups»)?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Reoriente el modelo: secciones de mayor área cerca de la plataforma, inclinación cercana a 45° cuando corresponda y abertura de las cavidades hacia abajo o inclinada 5–15° para evitar succión. Regenere los soportes. Antes de reintentar, limpie el tanque con una lámina de limpieza y filtre la resina. [oficial]",
    "causas": [
     "Orientación desfavorable",
     "Copas de succión en cavidades"
    ],
    "guia": "orientar-modelo",
    "ref": "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Causa probable: falta de adherencia (non-adherence). Limpie el tanque, confirme que la impresión empezó con la resina a temperatura, inspeccione y limpie la textura de liberación del LPU y ajuste el eje Z en «Settings › Tools › Calibration › Z-Axis Fine Tune» (Configuración › Herramientas › Calibración › Ajuste fino del eje Z), bajando el «Z Offset» en pasos de −50 µm y probando con modelos pequeños. Si persiste, siga el árbol «Impresión que no se adhiere» o contacte a soporte. [oficial]",
    "causas": [
     "Falta de adherencia a la plataforma",
     "Distancia plataforma–película excesiva",
     "Contaminación en la textura de liberación del LPU",
     "Impresión iniciada antes de alcanzar la temperatura"
    ],
    "guia": "diagnosticar-adhesion",
    "ref": "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
   }
  },
  "foto": "C16-02"
 },
 {
  "id": "no-enciende",
  "titulo": "La impresora no enciende",
  "cat": "energia",
  "sintomas": [
   "no prende",
   "pantalla negra",
   "no arranca",
   "se apaga sola",
   "se reinició durante la impresión"
  ],
  "cap": 6,
  "fuentes": [
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Replacing-the-Form-4-power-supply/",
   "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/",
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿El cable de alimentación está bien conectado a la impresora y a un tomacorriente que funciona, y el interruptor trasero (lado posterior izquierdo) está encendido?",
    "ayuda": "La Form 4 requiere 100–240 VAC, 50/60 Hz, máximo 4,8 A y 480 W. Compruebe el tomacorriente con otro equipo.",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Conecte el cable de alimentación a la impresora y a un tomacorriente que cumpla los requisitos (100–240 VAC, 50/60 Hz, máximo 4,8 A, 480 W) y encienda con el interruptor de la parte posterior izquierda. Si duda del tomacorriente, pruebe otro tomacorriente u otro cable, si dispone de uno. [oficial]",
    "causas": [
     "Cable desconectado",
     "Interruptor apagado",
     "Tomacorriente sin energía"
    ],
    "guia": "encender",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "¿Se enciende la pantalla táctil (aparece el logotipo de Formlabs o algún mensaje)?",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "n4"
     }
    ]
   },
   "n3": {
    "q": "¿Qué ocurre después del encendido?",
    "op": [
     {
      "t": "Se queda en el arranque y no inicializa",
      "go": "n5"
     },
     {
      "t": "Inicializa, pero se reinició durante una impresión («Error 1.226.5: Printer reset while printing»)",
      "go": "r5"
     },
     {
      "t": "Inicializa y funciona con normalidad",
      "go": "r6"
     }
    ]
   },
   "n5": {
    "q": "¿La cubierta naranja está cerrada y conserva los dos imanes redondos de enclavamiento en su borde inferior?",
    "ayuda": "Abra la cubierta y revise el borde inferior. Un imán desprendido puede haberse adherido a la carcasa o haber quedado debajo de uno de los seguros del tanque.",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Cierre la cubierta. Si falta un imán, búsquelo en la carcasa o debajo de los seguros del tanque; Formlabs indica volver a pegarlo a la cubierta con un adhesivo fuerte y cerrar la cubierta cuando el adhesivo esté seco. Si no aparece el imán, contacte a soporte de Formlabs o al distribuidor autorizado. [oficial] Registre la intervención en la bitácora del equipo. [ACP]",
    "causas": [
     "Cubierta abierta",
     "Imán de enclavamiento desprendido"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Con ambos imanes presentes, apague con el interruptor trasero, espere al menos 30 segundos y vuelva a encender. Si sigue sin inicializar, contacte a soporte autorizado: un módulo SOM defectuoso puede hacer que la impresora se congele durante la inicialización o no encienda, y su sustitución corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Fallo de firmware durante el arranque",
     "Módulo SOM defectuoso"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/"
   },
   "n4": {
    "q": "¿Hay resina, líquido o daños visibles en el puerto de alimentación, el interruptor o el cable?",
    "ayuda": "Inspeccione la parte trasera sin retirar paneles.",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el uso. Deje el interruptor en 0 y desconecte el cable desde el tomacorriente sin tocar las zonas contaminadas. No vuelva a conectar la impresora con un cable dañado ni con contactos contaminados. Escale a soporte técnico autorizado; la limpieza oficial de contactos con hisopos e IPA, y el secado completo antes de reconectar, debe hacerla personal capacitado. [oficial] [tecnico]",
    "causas": [
     "Resina o líquido en el puerto de alimentación o en el interruptor",
     "Cable de alimentación dañado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Pruebe otro tomacorriente y otro cable de alimentación, si dispone de uno. Si la pantalla sigue apagada, la fuente de alimentación puede estar averiada: una fuente defectuosa impide que la impresora funcione. Su sustitución requiere retirar paneles y está reservada a un técnico autorizado. No retire paneles de la impresora. [oficial] [tecnico]",
    "causas": [
     "Tomacorriente o cable defectuoso",
     "Fuente de alimentación averiada",
     "Módulo SOM defectuoso"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Replacing-the-Form-4-power-supply/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "La impresora se reinició durante la impresión, probablemente por un problema de energía, y no reanuda el trabajo. Conéctela a otro tomacorriente, pruebe otro cable y, si el edificio sufre apagones o caídas de tensión, considere un sistema de alimentación ininterrumpida (UPS). Si el error persiste, la fuente de alimentación puede estar averiada: escale a un técnico autorizado. [oficial]",
    "causas": [
     "Interrupción o caída de energía",
     "Tomacorriente o cable defectuoso",
     "Fuente de alimentación averiada"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r6": {
    "tipo": "ok",
    "txt": "La impresora enciende e inicializa con normalidad. Si observa otro síntoma, use el árbol correspondiente (por ejemplo, «La pantalla no responde»). [ACP]",
    "causas": [],
    "guia": null,
    "ref": null
   }
  },
  "foto": "C04-14"
 },
 {
  "id": "pantalla-no-responde",
  "titulo": "La pantalla no responde",
  "cat": "energia",
  "sintomas": [
   "pantalla congelada",
   "no responde al tacto",
   "pantalla trabada",
   "touch no funciona",
   "se colgó la pantalla"
  ],
  "cap": 7,
  "fuentes": [
   "https://formlabs.com/global/support/Updating-firmware-SLA/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
   "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/",
   "https://formlabs.com/global/support/Replacing-the-Form-4-SOM/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Cuál es el estado de la pantalla?",
    "op": [
     {
      "t": "Se congeló durante o después de una actualización de firmware",
      "go": "r1"
     },
     {
      "t": "Está encendida, pero no responde o se congela en uso normal",
      "go": "n2"
     },
     {
      "t": "Está completamente apagada",
      "go": "r0"
     }
    ]
   },
   "r0": {
    "tipo": "accion",
    "txt": "Si la pantalla está totalmente apagada, siga el árbol «La impresora no enciende». [ACP]",
    "causas": [
     "Falta de alimentación eléctrica"
    ],
    "guia": "encender",
    "ref": null
   },
   "r1": {
    "tipo": "accion",
    "txt": "Haga un ciclo de energía: desconecte la impresora, espere al menos 30 segundos y vuelva a conectar el cable. Después compruebe la versión de firmware; si la actualización no se completó, repítala o haga una actualización manual desde PreForm («Edit Job Setup › Firmware Update › Upload File»). [oficial]",
    "causas": [
     "Actualización de firmware incompleta o bloqueada"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/"
   },
   "n2": {
    "q": "¿Hay resina u otra suciedad sobre la pantalla táctil?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Con guantes de nitrilo, limpie la resina líquida de la pantalla con un paño de microfibra humedecido con una pequeña cantidad de IPA y deje secar antes de usarla. [oficial]",
    "causas": [
     "Resina o suciedad sobre la pantalla"
    ],
    "guia": "derrame",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "n3": {
    "q": "Después de apagar con el interruptor trasero, esperar al menos 30 segundos y volver a encender, ¿la pantalla responde?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "n4"
     }
    ]
   },
   "r3": {
    "tipo": "ok",
    "txt": "La pantalla responde. Verifique que el firmware esté actualizado («Settings › Firmware Updates», Configuración › Actualizaciones de firmware) para evitar que el fallo se repita. Anote la frecuencia y el contexto del bloqueo en la bitácora. [oficial] [ACP]",
    "causas": [
     "Bloqueo transitorio de firmware"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/"
   },
   "n4": {
    "q": "¿Está autorizado a hacer un restablecimiento de fábrica? (Borra la cola de impresión, la configuración personalizada, las conexiones de red y los registros de diagnóstico.)",
    "ayuda": "Si es posible, descargue antes los registros de diagnóstico desde PreForm: «Edit Job Setup» › seleccionar la impresora › «Download Logs».",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Restablecimiento de fábrica con el botón físico: apague con el interruptor trasero, vuelva a encender y, cuando aparezca el logotipo de Formlabs, mantenga pulsado al menos 10 segundos el botón de reinicio situado sobre el puerto USB (puede necesitar un clip) hasta que aparezca «Resetting to factory defaults». Suelte el botón y espere «Factory reset complete». Confirme en «Queue» (Cola) que la cola quedó vacía. Si el comportamiento continúa, contacte a soporte. [oficial] Requiere autorización del responsable del equipo. [ACP]",
    "causas": [
     "Comportamiento anómalo del firmware",
     "Configuración dañada"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Contacte a soporte de Formlabs o al distribuidor autorizado con fotos del síntoma y los registros de diagnóstico. Una pantalla táctil averiada o un módulo SOM defectuoso requieren sustitución por un técnico autorizado; no retire paneles. [oficial] [tecnico]",
    "causas": [
     "Conjunto de pantalla táctil averiado",
     "Módulo SOM defectuoso"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/"
   }
  },
  "foto": "C03-01"
 },
 {
  "id": "preform-no-detecta",
  "titulo": "PreForm no detecta la impresora",
  "cat": "red",
  "sintomas": [
   "PreForm no ve la impresora",
   "no aparece en la lista",
   "no puedo enviar la impresión",
   "impresora desconectada en PreForm"
  ],
  "cap": 8,
  "fuentes": [
   "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
   "https://formlabs.com/global/support/PreForm-Software-Issues/",
   "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Cómo intenta conectar la impresora con PreForm?",
    "op": [
     {
      "t": "Por red (Wi-Fi o Ethernet)",
      "go": "n1"
     },
     {
      "t": "Por cable USB",
      "go": "n5"
     }
    ]
   },
   "n1": {
    "q": "¿La computadora con PreForm y la impresora están en la misma red?",
    "ayuda": "En la impresora, revise «Settings › Connectivity» (Configuración › Conectividad). No anote direcciones IP ni nombres de red en este manual.",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Conecte la computadora y la impresora a la misma red autorizada. Use solo la red aprobada por Seguridad Informática; no habilite Wi-Fi, impresión remota ni servicios en la nube sin esa autorización. [oficial] [ACP]",
    "causas": [
     "Computadora e impresora en redes distintas"
    ],
    "guia": "conectar-preform",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n2": {
    "q": "En PreForm, ¿seleccionó «Show All» en el menú «Choose Printer» y está en «Standard Workspace» («View › Choose Workspace»)?",
    "ayuda": "La Form 4 no es una impresora dental ni médica y solo aparece en el Standard Workspace.",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Seleccione «Show All» (Mostrar todo) en «Choose Printer» y cambie a «View › Choose Workspace › Standard Workspace». [oficial]",
    "causas": [
     "Filtros activos en PreForm",
     "Espacio de trabajo dental o médico seleccionado"
    ],
    "guia": "conectar-preform",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n3": {
    "q": "¿PreForm y el firmware están actualizados y el sistema operativo concedió a PreForm acceso a la red local?",
    "ayuda": "PreForm: «Help › About PreForm». Windows: «Settings › Privacy & Security › Windows Security › Firewall & Network Protection › Allow an App through Firewall». macOS: «System Settings › Privacy & Security › Local Network».",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Actualice PreForm y el firmware. Si el sistema operativo no concedió acceso a la red local, PreForm no podrá conectar con impresoras en red aunque estén en la misma red: conceda el permiso (en Windows, permisos «Private/Public» en el firewall). Si las políticas de TI lo impiden, solicite el cambio a Seguridad Informática o contacte a soporte de Formlabs. [oficial] [ACP]",
    "causas": [
     "PreForm o firmware desactualizados",
     "Permiso de red local denegado",
     "Política de TI restrictiva"
    ],
    "guia": "conectar-preform",
    "ref": "https://formlabs.com/global/support/PreForm-Software-Issues/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Apague y encienda la impresora y agréguela manualmente en PreForm con la dirección IP que muestra «Settings › Connectivity». Si sigue sin aparecer, pruebe con otra computadora y haga ping a la impresora desde la computadora con PreForm; si ninguna computadora responde al ping, hay restricciones de seguridad en la red: consulte a TI (firewall, VPN, filtros, listas blancas). Para soporte, aporte el sistema operativo, el nombre de serie de la impresora, la versión de PreForm y el registro de diagnóstico. [oficial]",
    "causas": [
     "Descubrimiento automático bloqueado",
     "Firewall o VPN",
     "Restricciones de la red",
     "Problema de la computadora"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n5": {
    "q": "¿Probó otro cable USB (si usa USB-C a USB-C, uno USB-C a USB-A) y el puerto USB está libre de resina?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Pruebe otro cable; si un cable USB-C a USB-C da problemas, use uno USB-C a USB-A. Si el puerto tiene resina, con la impresora apagada y desconectada limpie el puerto con hisopos e IPA y deje secar completamente antes de reconectar. [oficial]",
    "causas": [
     "Cable USB defectuoso o incompatible",
     "Puerto USB contaminado con resina"
    ],
    "guia": "conectar-preform",
    "ref": "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Compruebe si la impresora aparece en la lista de dispositivos USB (Windows: «Device Manager», bajo los dispositivos USB; macOS: «System Information › USB»); si no aparece, actualice los controladores USB. Si aún no conecta y no puede usar otro método, puede haber un problema del SOM o de la placa base: escale a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Controladores USB desactualizados",
     "Módulo SOM o placa base con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   }
  },
  "foto": "C04-01"
 },
 {
  "id": "wifi-no-conecta",
  "titulo": "La impresora no se conecta a Wi-Fi",
  "cat": "red",
  "sintomas": [
   "no conecta al wifi",
   "no encuentra la red",
   "error de conexión inalámbrica",
   "Error 1.225.1"
  ],
  "cap": 8,
  "fuentes": [
   "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
   "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Seguridad Informática autorizó el uso de Wi-Fi para esta impresora?",
    "ayuda": "Consulte el registro interno de configuración de red autorizada.",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No o no lo sé",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "No configure Wi-Fi. Use la conexión autorizada (USB o Ethernet) y solicite la autorización a Seguridad Informática. [ACP] Según los requisitos de seguridad de la organización, Formlabs prevé incluso deshabilitar físicamente el hardware Wi-Fi; ese procedimiento corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Wi-Fi no autorizado por la política institucional"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/"
   },
   "n2": {
    "q": "¿El router o punto de acceso está encendido y otros dispositivos se conectan a esa red?",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "escalar",
    "txt": "La falla está en la red inalámbrica. Solicite a TI que revise o reinicie el router o punto de acceso. [oficial] [ACP]",
    "causas": [
     "Router o punto de acceso apagado o con falla"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n3": {
    "q": "¿La red usa una configuración compatible con la Form 4 (2,4 GHz o 5 GHz; IEEE 802.11 b/g/n/ac; seguridad WPA/WPA2)?",
    "ayuda": "Consulte a TI. Las fuentes oficiales solo mencionan WPA/WPA2; la compatibilidad con otros esquemas de seguridad debe confirmarse.",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No o no lo sé",
      "go": "r3"
     }
    ]
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Pida a TI una red compatible (2,4/5 GHz, 802.11 b/g/n/ac, WPA/WPA2) o use Ethernet (1000 Mbit) o USB. [oficial] La compatibilidad con otros esquemas de seguridad no figura en las fuentes. [verificar]",
    "causas": [
     "Red con seguridad o banda no compatible"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/"
   },
   "n4": {
    "q": "¿La pantalla muestra «Error 1.225.1» al intentar conectar?",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "n5"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "El error indica un fallo al conectar con la red Wi-Fi seleccionada. Reinicie la impresora y, si es posible (coordinado con TI), el router Wi-Fi, e intente de nuevo. [oficial]",
    "causas": [
     "Fallo de conexión con la red seleccionada"
    ],
    "guia": "conectar-wifi",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n5": {
    "q": "En «Settings › Connectivity › Wi-Fi», con «Use Wi-Fi» en ON, tras tocar «Forget Network» y volver a ingresar la contraseña, ¿se conecta?",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "r6"
     }
    ]
   },
   "r5": {
    "tipo": "ok",
    "txt": "Impresora conectada. Compruebe que PreForm la detecte desde una computadora de la misma red. No registre contraseñas ni nombres de red en este manual. [ACP]",
    "causas": [],
    "guia": "conectar-preform",
    "ref": null
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Pida a TI que asigne una IP estática (botón «Manual IP» en la pantalla de la red Wi-Fi) y revise firewall y restricciones; haga ping a la impresora desde la computadora. Si no hay conexión y no puede usar otro método, la antena interna o el SOM pueden requerir revisión o sustitución por un técnico autorizado (verifique también si el hardware Wi-Fi fue deshabilitado físicamente). [oficial] [tecnico]",
    "causas": [
     "Restricciones de red",
     "Antena Wi-Fi interna desconectada",
     "Hardware Wi-Fi deshabilitado",
     "Módulo SOM con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   }
  },
  "foto": "C07-02"
 },
 {
  "id": "ethernet",
  "titulo": "Problemas de conexión Ethernet",
  "cat": "red",
  "sintomas": [
   "no hay red por cable",
   "Ethernet no funciona",
   "cable de red",
   "sin conexión LAN"
  ],
  "cap": 8,
  "fuentes": [
   "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/",
   "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/",
   "https://formlabs.com/global/support/Troubleshooting-a-Dashboard-connection/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿El switch o router está encendido y otros equipos tienen red por ese mismo punto?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "escalar",
    "txt": "Solicite a TI que revise o reinicie el switch o router y el punto de red. [oficial] [ACP]",
    "causas": [
     "Switch o router apagado",
     "Punto de red sin servicio"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n2": {
    "q": "¿El LED del puerto del switch o router donde está conectada la impresora parpadea?",
    "ayuda": "Un LED parpadeante en ese puerto indica una conexión de red correcta.",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "n3": {
    "q": "Si conecta ese mismo cable a una computadora, ¿la computadora accede a la red?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "El cable o el puerto probablemente fallan. Use otro cable Ethernet (Formlabs indica cable CAT-5 blindado) u otro puerto del switch o router. [oficial]",
    "causas": [
     "Cable Ethernet dañado",
     "Puerto del switch defectuoso"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Connecting-Formlabs-SLA-printers/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "Vuelva a conectar el cable a la impresora y reinicie PreForm. Revise el puerto Ethernet de la impresora: si tiene resina, apague y desconecte la impresora, limpie el puerto con hisopos e IPA y deje secar completamente antes de reconectar. [oficial]",
    "causas": [
     "Conexión floja",
     "Puerto Ethernet de la impresora contaminado con resina"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   },
   "n4": {
    "q": "¿La computadora con PreForm responde al ping hacia la dirección IP de la impresora («Settings › Connectivity»)?",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "La red funciona. Agregue la impresora manualmente en PreForm con su dirección IP, confirme «Standard Workspace» y «Show All», y actualice PreForm y el firmware. Si el problema es Dashboard, el firewall debe permitir la comunicación con *.formlabs.com por el puerto 443; habilítelo solo si Seguridad Informática autoriza la conexión a Internet. [oficial] [ACP]",
    "causas": [
     "Descubrimiento automático bloqueado",
     "Firewall que bloquea Dashboard"
    ],
    "guia": "conectar-preform",
    "ref": "https://formlabs.com/global/support/Troubleshooting-a-Dashboard-connection/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Pruebe desde otra computadora. Si ninguna responde al ping, hay restricciones de seguridad en la red: consulte a TI. Si no logra conectar por Ethernet ni por otro método, la placa base podría requerir sustitución por un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Restricciones de seguridad de la red",
     "Placa base con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-connectivity-on-a-Formlabs-SLA-printer/"
   }
  },
  "foto": "C08-02"
 },
 {
  "id": "cartucho-no-detectado",
  "titulo": "Cartucho no detectado",
  "cat": "consumibles",
  "sintomas": [
   "no reconoce el cartucho",
   "cartucho faltante",
   "Cartridge is missing",
   "cartucho incorrecto",
   "Cartridge mismatch"
  ],
  "cap": 10,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
   "https://formlabs.com/global/support/Checking-a-printer-s-model-type/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje muestra la pantalla?",
    "op": [
     {
      "t": "«Error 1.6.2: Cartridge is missing» o «Error 1.6.3: Printing paused because of missing cartridge»",
      "go": "n1"
     },
     {
      "t": "«Error 1.6.27: Cartridge mismatch» o «Error 1.22.2: Cartridge color mismatch»",
      "go": "r3"
     },
     {
      "t": "«Error 1.227.1: Resin cartridge is incompatible»",
      "go": "r4"
     }
    ]
   },
   "n1": {
    "q": "¿El cartucho está insertado y asentado, con su parte superior al nivel de la parte superior de la impresora?",
    "ayuda": "El cartucho queda suelto dentro de la ranura. Al detectarlo, la impresora muestra un mensaje y emite un sonido.",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Con guantes, alinee el cartucho con la abertura posterior y bájelo hasta que su parte superior quede al nivel de la impresora; debe quedar suelto para que la celda de carga mida bien. Si lo retiró durante la impresión, reinsértelo para continuar. [oficial]",
    "causas": [
     "Cartucho no insertado o mal asentado",
     "Cartucho retirado durante la impresión"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "Tras reiniciar la impresora y comprobar el firmware, ¿otro cartucho sí es detectado (o el original funciona en otra impresora)?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r2": {
    "tipo": "escalar",
    "txt": "La falla está en el cartucho. Los cartuchos de la Form 4 usan etiquetas RFID que no deberían requerir mantenimiento: no los limpie con IPA. Aparte el cartucho y contacte a soporte de Formlabs o al distribuidor autorizado indicando el número de lote. [oficial]",
    "causas": [
     "Etiqueta RFID del cartucho dañada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Actualice o reinstale manualmente el firmware. Si ningún cartucho es detectado, el cable o la placa RFID del cartucho requieren revisión o sustitución por un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Cable RFID del cartucho suelto",
     "Placa RFID del cartucho averiada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "La resina del cartucho no coincide con la del trabajo (tipo, número de versión o color). Inserte un cartucho con la misma resina y la misma versión seleccionadas en PreForm. Si coinciden y el error persiste: reinicie, actualice el firmware, actualice PreForm, regenere y vuelva a cargar el trabajo, y pruebe otro cartucho. [oficial]",
    "causas": [
     "Resina, versión o color distintos a los del trabajo",
     "Trabajo generado con otro material"
    ],
    "guia": "cambiar-resina",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "El cartucho contiene una resina para aplicaciones biocompatibles, que la Form 4 no imprime (requiere una Form 4B). Retírelo y use una resina compatible con la Form 4. [oficial]",
    "causas": [
     "Resina biocompatible insertada en una Form 4"
    ],
    "guia": "cambiar-resina",
    "ref": "https://formlabs.com/global/support/Checking-a-printer-s-model-type/"
   }
  },
  "foto": "C09-04"
 },
 {
  "id": "cartucho-vacio",
  "titulo": "Cartucho vacío",
  "cat": "consumibles",
  "sintomas": [
   "se acabó la resina",
   "Cartridge is empty",
   "no alcanza la resina",
   "Cartridge check recommended",
   "cartucho agotado"
  ],
  "cap": 10,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Using-Tough-1500-Resin/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje aparece?",
    "op": [
     {
      "t": "«Error 1.9.22: Cartridge is empty» o «Error 1.6.28: Cartridge has exceeded limit»",
      "go": "n1"
     },
     {
      "t": "«Error 1.9.6: Not enough resin to finish print»",
      "go": "r3"
     },
     {
      "t": "«Error 1.227.5: Cartridge check recommended»",
      "go": "n3"
     }
    ]
   },
   "n1": {
    "q": "¿El cartucho está realmente vacío (ya dispensó su litro de resina)?",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Cada cartucho contiene y dispensa de forma fiable un litro de resina. Cierre la tapa de ventilación, retire el cartucho y sustitúyalo por uno nuevo de la misma resina y versión; reinicie la impresión si se detuvo. [oficial] Deseche el cartucho vacío según el procedimiento institucional de residuos. [ACP]",
    "causas": [
     "Cartucho agotado"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r2": {
    "tipo": "escalar",
    "txt": "Pruebe otro cartucho, reinicie, actualice o reinstale el firmware y recalibre la celda de carga del piso del cartucho. Si persiste, el cableado o el piso del cartucho requieren un técnico autorizado. La impresora también puede dejar de dispensar sin mostrar ningún error. [oficial] [tecnico]",
    "causas": [
     "Celda de carga descalibrada",
     "Cableado o piso del cartucho con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "El trabajo requiere más resina de la que hay en el tanque y el cartucho; puede ser necesario cambiar el cartucho durante la impresión, y la impresora se pausará cuando se vacíe. Tenga a mano un cartucho de la misma resina y versión. Si el aviso parece incorrecto: nivele la impresora («Settings › Tools › Level printer»), recalibre el sensor de nivel de resina y la celda de carga del cartucho, reinicie y actualice el firmware; si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Resina insuficiente para el trabajo",
     "Impresora desnivelada",
     "Sensor de nivel o celda de carga descalibrados"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n3": {
    "q": "¿El cartucho todavía contiene una cantidad significativa de resina?",
    "ayuda": "Este aviso aparece con resinas de la familia Tough tras 50 ciclos de dispensado: la válvula de mordida puede hincharse y, en un número limitado de casos, desprenderse y causar un derrame importante.",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No, está vacío o casi vacío",
      "go": "r4"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Retire el cartucho, abra la cubierta y vierta resina del cartucho en el tanque hasta la línea de llenado máximo del marco, sin sobrellenar. Enrosque la tapa de ventilación. Inserte un cartucho nuevo; si no tiene otro, reinserte el original: la impresora puede indicar que está vacío, pero la impresión puede continuar con la resina del tanque. [oficial]",
    "causas": [
     "Válvula de mordida hinchada al final de la vida del cartucho"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n4": {
    "q": "¿El número de lote (8 dígitos con formato AAAAMMDD, en la parte inferior del cartucho) es 20251022 o posterior?",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "s1"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Reinserte el cartucho y continúe: puede dispensar lentamente, pero no hay riesgo de derrame. Para evitar interrupciones por hinchazón de la válvula, imprima e instale la cuña (shim) del cartucho según el artículo oficial de Tough 1500 Resin. [oficial]",
    "causas": [
     "Hinchazón de la válvula en resinas Tough"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Using-Tough-1500-Resin/"
   },
   "s1": {
    "tipo": "stop",
    "txt": "Deje de usar este cartucho: en lotes anteriores a 20251022 la válvula puede desprenderse y causar un derrame importante. Cierre la tapa de ventilación, guarde el cartucho en posición vertical dentro de una bolsa plástica y contacte a soporte de Formlabs o al distribuidor autorizado con el número de lote. [oficial]",
    "causas": [
     "Válvula de mordida hinchada en un cartucho de lote anterior a 20251022"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "HER-01"
 },
 {
  "id": "resina-no-fluye",
  "titulo": "La resina no fluye del cartucho al tanque",
  "cat": "consumibles",
  "sintomas": [
   "no llena el tanque",
   "se queda en Filling",
   "dispensa lento",
   "la resina no baja",
   "Printing paused due to low resin"
  ],
  "cap": 10,
  "fuentes": [
   "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Hay fuga de resina en el cartucho o la válvula de mordida (bite valve) está dañada, suelta o falta?",
    "ayuda": "Con guantes, cierre la tapa de ventilación, retire el cartucho y revise la parte inferior y la falda del cartucho.",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "n1"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "No use el cartucho: una válvula dañada puede causar derrames que dañen la impresora. Cierre la tapa de ventilación, coloque el cartucho en una bolsa plástica y contacte a soporte de Formlabs o al distribuidor autorizado. Si ya hay resina derramada en la impresora, siga el árbol «Derrame». [oficial]",
    "causas": [
     "Válvula de mordida dañada, suelta o ausente",
     "Fuga en el cartucho"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
   },
   "n1": {
    "q": "¿La tapa de ventilación del cartucho está abierta?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Presione la tapa de ventilación para abrirla antes de iniciar la impresión; de lo contrario el tanque no se llena correctamente. [oficial]",
    "causas": [
     "Tapa de ventilación cerrada"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "Con el cartucho fuera de la impresora e invertido, ¿la válvula de mordida se abre al apretarla?",
    "ayuda": "La resina puede curarse sobre la válvula y sellarla.",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "n3": {
    "q": "Después de apretarla varias veces contra la carcasa y, si hace falta, abrirla con la esquina redondeada de una espátula de plástico, ¿se abre?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Reinstale el cartucho y continúe. Inspeccione la válvula antes de cada uso. [oficial]",
    "causas": [
     "Válvula sellada por resina curada"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Contacte a soporte de Formlabs o al distribuidor autorizado y envíe fotos del sello de la válvula. No perfore la válvula con instrumentos afilados ni la retire: el flujo continuo de resina causaría daños graves a la máquina, no cubiertos por la garantía. [oficial]",
    "causas": [
     "Válvula de mordida bloqueada permanentemente"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/"
   },
   "n4": {
    "q": "¿La resina es de la familia Tough o aparece «Error 1.9.23: Cartridge is dispensing slowly»?",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Las resinas Tough más recientes hinchan la válvula con el tiempo y la hacen dispensar más lento. Imprima e instale la cuña (shim) del cartucho, agite el cartucho, compruebe que la temperatura ambiente esté entre 18 y 28 °C y pruebe otro cartucho. Si persiste, reinicie y actualice el firmware; la revisión del piso del cartucho corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Válvula hinchada por resinas Tough",
     "Resina sin mezclar",
     "Temperatura fuera de rango",
     "Piso del cartucho con falla"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Agite bien el cartucho, compruebe la temperatura ambiente (18–28 °C) y pruebe otro cartucho. Si aparece repetidamente «Error 1.9.7: Printing paused due to low resin», nivele la impresora, recalibre el sensor de nivel y la celda de carga y actualice el firmware. Con Open Material Mode la impresora no dispensa automáticamente: «Error 1.9.24» indica que debe rellenar el tanque a mano. Si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Resina sin mezclar",
     "Temperatura fuera de rango",
     "Sensor de nivel descalibrado",
     "Open Material Mode (llenado manual)"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "C04-07"
 },
 {
  "id": "tanque-no-detectado",
  "titulo": "Tanque no detectado",
  "cat": "consumibles",
  "sintomas": [
   "no reconoce el tanque",
   "Tank is missing",
   "Tank is not locked",
   "tanque incorrecto",
   "Unrecognized tank"
  ],
  "cap": 11,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Resin-Care/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje aparece?",
    "op": [
     {
      "t": "«Error 1.6.9: Tank is missing»",
      "go": "n1"
     },
     {
      "t": "«Error 1.6.12: Tank is not locked»",
      "go": "n2"
     },
     {
      "t": "«Error 1.6.10: Incorrect tank is inserted»",
      "go": "r4"
     },
     {
      "t": "«Error 1.6.33: Unrecognized tank inserted»",
      "go": "n3"
     }
    ]
   },
   "n1": {
    "q": "¿Hay un tanque de la generación Form 4 insertado y asegurado con ambos seguros?",
    "ayuda": "Use solo tanques de la Form 4; no use tanques de generaciones anteriores.",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Coloque el tanque de la Form 4 plano entre los seguros, con el pico alejado de usted; presione los lados con los pulgares y cierre ambos seguros. [oficial]",
    "causas": [
     "Tanque ausente o retirado durante la impresión",
     "Seguros abiertos"
    ],
    "guia": "instalar-tanque",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "Tras presionar los lados del tanque con los pulgares y cerrar ambos seguros, ¿desaparece el error?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "r2": {
    "tipo": "ok",
    "txt": "Tanque asegurado correctamente. [oficial]",
    "causas": [
     "Seguros mal cerrados"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Reinicie y actualice el firmware. Retire el tanque y revise los seguros: si alguno está dañado, debe sustituirse con el repuesto oficial siguiendo la guía de reparación de Formlabs, por un técnico autorizado o personal designado. [oficial] [tecnico]",
    "causas": [
     "Seguro del tanque dañado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "El tipo de resina registrado en el tanque no coincide con el del trabajo. Retire el tanque y use uno que corresponda a la resina del trabajo. La opción «Ignore» reprograma el tanque al tipo de resina del trabajo: úsela solo si el tanque realmente contiene esa resina, ya que Formlabs recomienda un tanque distinto para cada tipo de resina para evitar contaminación. [oficial]",
    "causas": [
     "Tanque asignado a otra resina"
    ],
    "guia": "cambiar-resina",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n3": {
    "q": "Tras reiniciar, ¿otro tanque de la Form 4 sí es reconocido (o el original funciona en otra impresora)?",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "r6"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "La falla está en el tanque original. Apártelo, inspecciónelo y, si sigue sin ser reconocido, sustitúyalo. [oficial]",
    "causas": [
     "Etiqueta del tanque dañada o no reconocida"
    ],
    "guia": "identificar-tanque-danado",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Actualice o reinstale manualmente el firmware. Si ningún tanque es reconocido, el cable o la placa RFID del tanque requieren revisión o sustitución por un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Cable RFID del tanque suelto",
     "Placa RFID del tanque averiada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "G-instalar-tanque-02"
 },
 {
  "id": "mezclador-no-detectado",
  "titulo": "Mezclador no detectado",
  "cat": "consumibles",
  "sintomas": [
   "no detecta el mezclador",
   "Mixer not detected",
   "Error 1.8.1",
   "mezclador suelto"
  ],
  "cap": 12,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿El mezclador está insertado en su soporte, con el cuerpo plano dentro del tanque y el seguro cerrado?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Abra el seguro del mezclador, insértelo en el soporte con el cuerpo plano dentro del tanque y cierre el seguro. [oficial]",
    "causas": [
     "Mezclador no insertado",
     "Seguro del mezclador abierto"
    ],
    "guia": "instalar-mezclador",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "¿El brazo y el cuerpo del mezclador están unidos y el brazo está completamente asentado en el cuerpo?",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Vuelva a ensamblar el mezclador: coloque el cuerpo sobre una superficie plana con las dos muescas redondas hacia arriba, inserte los pernos del extremo del brazo en las muescas (solo encajan en una orientación) y gire el brazo a posición vertical. [oficial]",
    "causas": [
     "Brazo y cuerpo del mezclador separados"
    ],
    "guia": "instalar-mezclador",
    "ref": "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/"
   },
   "n3": {
    "q": "¿El mezclador presenta daños o deformaciones visibles?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "n4"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Sustituya el mezclador por uno nuevo de la Form 4. Formlabs recomienda reemplazar el mezclador cada vez que se reemplaza el tanque. [oficial]",
    "causas": [
     "Mezclador dañado"
    ],
    "guia": "retirar-mezclador",
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "n4": {
    "q": "Tras reiniciar la impresora y comprobar el firmware, ¿persiste «Error 1.8.1: Mixer not detected»?",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Contacte a soporte. Reasentar la placa del codificador del mezclador o sustituir el conjunto de accionamiento del mezclador corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Placa del codificador del mezclador desconectada",
     "Conjunto de accionamiento del mezclador averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "ok",
    "txt": "Mezclador detectado. Anote el evento en la bitácora si se repite. [ACP]",
    "causas": [],
    "guia": null,
    "ref": null
   }
  },
  "foto": "G-instalar-mezclador-02"
 },
 {
  "id": "mezclador-bloqueado",
  "titulo": "Mezclador bloqueado o detecta restos",
  "cat": "mecanico",
  "sintomas": [
   "mezclador trabado",
   "Mixer detected debris",
   "Could not home mixer",
   "el mezclador choca",
   "el mezclador se mueve solo"
  ],
  "cap": 12,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje o síntoma observa?",
    "op": [
     {
      "t": "«Error 1.1.6: Mixer detected debris» o «Error 1.7.2: Mixer detected debris»",
      "go": "n1"
     },
     {
      "t": "«Error 1.1.48: Could not home mixer»",
      "go": "r5"
     },
     {
      "t": "El mezclador se mueve solo al encender o con «Move motors», sin tanque ni mezclador",
      "go": "r6"
     }
    ]
   },
   "n1": {
    "q": "¿Hay resina curada o restos en el tanque, debajo de las tiras de desgaste, en el borde del tanque o en la plataforma?",
    "ayuda": "Use el raspador plástico; no use herramientas metálicas en el tanque.",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "n2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Retire la resina curada de la plataforma con un raspador. Limpie el tanque imprimiendo una lámina de limpieza, revise debajo de las tiras de desgaste y el borde por donde se desliza el mezclador, y filtre la resina si es necesario. Revise la plataforma en busca de rayas profundas o rebabas y límpiela o sustitúyala. Antes de reintentar, repase las buenas prácticas de impresión de la Form 4, porque los restos provienen de impresiones fallidas. [oficial]",
    "causas": [
     "Restos de una impresión fallida",
     "Resina curada bajo las tiras de desgaste o en el borde",
     "Plataforma con rebabas"
    ],
    "guia": "imprimir-lamina-limpieza",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n2": {
    "q": "¿Usa una resina viscosa (por ejemplo, Rigid 4000 o Rigid 10K) o la resina lleva varias semanas en el tanque?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Mezcle manualmente la resina del tanque con el limpiador o una espátula de esquinas redondeadas y active el precalentamiento en «Settings › Configuration» (Configuración) › «Resin preheating» en ON. Opcionalmente, en el Print Settings Editor iguale «Start Temperature» a «Operating Temperature» para reducir la viscosidad al inicio. [oficial]",
    "causas": [
     "Resina viscosa que provoca una detección falsa de restos",
     "Resina almacenada en el tanque sin mezclar"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n3": {
    "q": "Con la impresora apagada, al mover el mezclador lentamente a mano, ¿nota cambios de resistencia que persisten incluso después de retirar el tanque?",
    "ayuda": "Antes, compruebe que el mezclador no esté dañado y que el brazo esté completamente asentado en el cuerpo.",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Probable falla del conjunto de accionamiento del mezclador. Su sustitución corresponde a un técnico autorizado; contacte a soporte. [oficial] [tecnico]",
    "causas": [
     "Conjunto de accionamiento del mezclador averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Si el movimiento es suave, la causa era suciedad en el tanque, daño o suciedad en el mezclador, o un mal asentamiento. Limpie o sustituya el mezclador, alinee la plataforma («Settings › Tools › Align build platform») y pruebe con otro tanque. Si la plataforma quedó pegada al tanque al imprimir Fast Model Resin con ajustes Fast Arch de 160 µm, cambie a 100 o 200 µm. Si el error se repite, contacte a soporte. [oficial]",
    "causas": [
     "Mezclador sucio o mal asentado",
     "Plataforma desalineada",
     "Plataforma pegada al tanque"
    ],
    "guia": "diagnosticar-mezclador",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Retire cualquier obstrucción que impida al mezclador llegar a los lados del tanque. Si persiste, reasentar el cable de la placa del codificador o sustituir el accionamiento del mezclador corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Obstrucción en el recorrido del mezclador",
     "Cable del codificador suelto",
     "Accionamiento del mezclador averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Indica una falla del conjunto de accionamiento del mezclador. No imprima y contacte a soporte para su sustitución por un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Conjunto de accionamiento del mezclador averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "C06-02"
 },
 {
  "id": "plataforma-no-detectada",
  "titulo": "Plataforma no detectada",
  "cat": "consumibles",
  "sintomas": [
   "no detecta la plataforma",
   "Could not detect build platform",
   "Could not home build platform",
   "plataforma no reconocida"
  ],
  "cap": 13,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje aparece?",
    "op": [
     {
      "t": "«Error 1.6.14: Could not detect build platform»",
      "go": "n1"
     },
     {
      "t": "«Error 1.1.47: Could not home build platform»",
      "go": "r5"
     }
    ]
   },
   "n1": {
    "q": "¿La plataforma está insertada en su soporte con el seguro bajado?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Levante el seguro, alinee la plataforma con el soporte, empújela hasta su sitio y baje el seguro. Si está seguro de que hay una plataforma limpia insertada, puede tocar «Ignore» para continuar. [oficial]",
    "causas": [
     "Plataforma no insertada o mal asegurada"
    ],
    "guia": "instalar-plataforma",
    "ref": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/"
   },
   "n2": {
    "q": "Con la cubierta abierta y la plataforma retirada, ¿el pasador de detección (plunger) de la esquina superior derecha del soporte está visible y sobresale?",
    "ayuda": "En condiciones normales sobresale 4–5 mm por delante del soporte de la plataforma.",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No, está hundido o atascado",
      "go": "r3"
     }
    ]
   },
   "n3": {
    "q": "Al empujar el pasador con el dedo, ¿la impresora indica que detectó una plataforma?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "El sensor funciona. Pruebe con otra plataforma, si dispone de una; reinicie la impresora y actualice o reinstale el firmware. [oficial]",
    "causas": [
     "Plataforma que no acciona el pasador"
    ],
    "guia": "instalar-plataforma",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Reinicie, actualice o reinstale el firmware y compruebe que el interruptor de límite en forma de U, situado detrás del pasador, no esté dañado. Si persiste, contacte a soporte de Formlabs o al distribuidor autorizado. [oficial] [tecnico]",
    "causas": [
     "Interruptor de límite de detección dañado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "El pasador está atascado. Formlabs describe un procedimiento con «Settings › Tools › Move motors» y una herramienta de recorte impresa; cortar el pasador sin esa herramienta rompe de forma permanente la detección de la plataforma. Encárguelo solo a personal capacitado y autorizado, con apoyo de soporte de Formlabs. [oficial] [tecnico]",
    "causas": [
     "Pasador de detección atascado en el soporte"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Retire cualquier obstrucción que impida a la plataforma llegar a la parte superior del eje Z. Si persiste, el cable o el interruptor de límite del eje Z requieren un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Obstrucción en el eje Z",
     "Cable o interruptor de límite del eje Z con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "C13-03"
 },
 {
  "id": "impresion-no-adhiere",
  "titulo": "La impresión no se adhiere a la plataforma",
  "cat": "impresion",
  "sintomas": [
   "se despega",
   "no se pega a la plataforma",
   "balsa curvada",
   "pieza suelta en el tanque",
   "falta de adherencia"
  ],
  "cap": 16,
  "fuentes": [
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
   "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
   "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿La plataforma estaba limpia y seca (sin resina líquida, pegajosa ni curada) antes de imprimir?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Limpie la plataforma con IPA y toallas de papel y retire la resina curada con un raspador. La resina líquida dejada sobre la plataforma puede curarse con la luz ambiental y causar problemas de adherencia. Si quedaron restos en el tanque, límpielo con una lámina de limpieza antes de reintentar. [oficial]",
    "causas": [
     "Resina líquida, pegajosa o curada en la plataforma"
    ],
    "guia": "limpiar-plataforma",
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "n2": {
    "q": "¿La impresión pudo haber comenzado antes de que la resina alcanzara su temperatura?",
    "op": [
     {
      "t": "Sí o no lo sé",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Iniciar la impresión antes de alcanzar la temperatura correcta puede causar mala adhesión. Deje que la impresora complete el calentamiento y mantenga el ambiente entre 18 y 28 °C. [oficial]",
    "causas": [
     "Resina por debajo de la temperatura de impresión",
     "Ambiente frío"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "n3": {
    "q": "En la herramienta «Slicer» de PreForm, ¿la primera capa muestra buen contacto con la plataforma?",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Corrija la preparación: la balsa puede ser pequeña o estrecha. En piezas impresas directamente sobre la plataforma, deje al menos un borde de la cara de apoyo sin chaflán y, en piezas esbeltas, considere añadir un borde (brim). Reoriente y regenere los soportes. [oficial]",
    "causas": [
     "Balsa pequeña o estrecha",
     "Poca superficie de contacto con la plataforma"
    ],
    "guia": "preparar-modelo-preform",
    "ref": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
   },
   "n4": {
    "q": "¿La textura de liberación del LPU está limpia y la prueba «Settings › Tools › Inspect optics» (Inspeccionar óptica) ilumina el papel de forma uniforme?",
    "ayuda": "Retire los consumibles, revise la textura con una linterna en ángulo bajo y no mire directamente la luz UV.",
    "op": [
     {
      "t": "Sí",
      "go": "n5"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Limpie la textura de liberación con IPA (90 % o más, no reciclada) y toallitas no abrasivas según el procedimiento oficial, y compruebe el resultado imprimiendo una lámina de limpieza sin agujeros. Si la prueba óptica muestra zonas oscuras o puntos brillantes, escale a un técnico autorizado: puede haber falla del LPU o de la unidad de retroiluminación. [oficial] [tecnico]",
    "causas": [
     "Polvo o resina en la textura de liberación",
     "Píxeles o LED averiados"
    ],
    "guia": "limpiar-release-texture",
    "ref": "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
   },
   "n5": {
    "q": "¿Usa la Form 4 Flex Build Platform con Durable, Flexible 80A o Elastic 50A, o con la superficie mal ensamblada?",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "r6"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "La Flex Build Platform no es compatible con Durable, Flexible 80A ni Elastic 50A: use la plataforma estándar. Compruebe también que la superficie esté plana y que las dos varillas de alineación estén asentadas; imprimir con la plataforma mal ensamblada puede dañar la plataforma, el tanque o la impresora. [oficial]",
    "causas": [
     "Plataforma Flex con resina incompatible",
     "Superficie Flex mal ensamblada"
    ],
    "guia": "instalar-plataforma",
    "ref": "https://formlabs.com/global/support/Printing-with-the-Form-4-Build-Platform-Flex/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Ajuste fino del eje Z: en «Settings › Tools › Calibration › Z-Axis Fine Tune» baje el «Z Offset» en pasos de −50 µm y pruebe con modelos pequeños. Si persiste, alinee la plataforma con «Settings › Tools › Align build platform» (este paso restablece el Z Offset a 0). Si sigue fallando, contacte a soporte. [oficial]",
    "causas": [
     "Plataforma demasiado alta respecto a la película",
     "Plataforma no paralela al LPU"
    ],
    "guia": "ajustar-paralelismo",
    "ref": "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
   }
  },
  "foto": "C16-02"
 },
 {
  "id": "impresion-parcial",
  "titulo": "Impresión parcial",
  "cat": "impresion",
  "sintomas": [
   "se detuvo a la mitad",
   "pieza incompleta",
   "faltan partes",
   "impresión cancelada",
   "se cortó la impresión"
  ],
  "cap": 16,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
   "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
   "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
   "https://formlabs.com/global/support/PreForm-Software-Issues/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿La impresión se detuvo antes de terminar o terminó con piezas incompletas?",
    "op": [
     {
      "t": "Se detuvo, se pausó o se canceló",
      "go": "n1"
     },
     {
      "t": "Terminó, pero faltan partes de la pieza",
      "go": "n3"
     }
    ]
   },
   "n1": {
    "q": "¿Qué mensaje mostró la pantalla?",
    "op": [
     {
      "t": "«Error 1.226.5: Printer reset while printing»",
      "go": "r1"
     },
     {
      "t": "«Error 1.9.6: Not enough resin to finish print» o aviso de cartucho vacío",
      "go": "r2"
     },
     {
      "t": "Restos detectados: «Error 1.1.6», «Error 1.1.7» o «Error 1.13.1»",
      "go": "r3"
     },
     {
      "t": "«Error 1.1.17: Cover opened»",
      "go": "r4"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "La impresora se reinició durante la impresión, probablemente por un problema de energía, y no reanuda el trabajo. Use otro tomacorriente y otro cable; si hay cortes frecuentes, considere un UPS. Si persiste, la fuente de alimentación puede estar averiada y requiere un técnico autorizado. Antes de reimprimir, revise el tanque por restos de la impresión interrumpida. [oficial]",
    "causas": [
     "Interrupción de energía",
     "Fuente de alimentación averiada"
    ],
    "guia": "retirar-impresion-fallida",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "La resina disponible no alcanzó para el trabajo. Sustituya el cartucho por uno de la misma resina y versión y compruebe que el tanque y el cartucho tengan resina suficiente. Si el aviso parece incorrecto, siga el árbol «Cartucho vacío». [oficial]",
    "causas": [
     "Resina insuficiente en tanque y cartucho"
    ],
    "guia": "instalar-cartucho",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "La impresora detectó restos en el tanque o en la plataforma. Limpie el tanque (lámina de limpieza, tiras de desgaste y filtrado de la resina) y revise la plataforma por restos, rayas profundas o rebabas. Si el error se repite, siga el árbol «Mezclador bloqueado o detecta restos». [oficial]",
    "causas": [
     "Restos curados en el tanque o la plataforma",
     "Impresión fallida previa"
    ],
    "guia": "imprimir-lamina-limpieza",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Por seguridad, la impresión se pausa cuando la cubierta está abierta; ciérrela para continuar. Si estaba cerrada o el error no desaparece, revise los dos imanes de enclavamiento del borde inferior de la cubierta y reinicie la impresora; si falta algún imán, contacte a soporte. [oficial]",
    "causas": [
     "Cubierta abierta durante la impresión",
     "Imán de enclavamiento desprendido"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n3": {
    "q": "¿Quedaron trozos de resina curada en el tanque o el tanque tiene daños?",
    "op": [
     {
      "t": "Sí, y hay perforación o fuga en el tanque",
      "go": "s1"
     },
     {
      "t": "Sí, pero sin fuga",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "n5"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el uso. Coloque el interruptor en 0, desconecte la impresora y siga el procedimiento de derrame; deseche y sustituya el tanque perforado. Si la resina llegó al interior de la impresora o debajo del LPU, tome fotos y escale a soporte autorizado. [oficial] [tecnico]",
    "causas": [
     "Película del tanque perforada",
     "Fuga de resina"
    ],
    "guia": "derrame",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Retire los restos imprimiendo una lámina de limpieza, filtre la resina e inspeccione la película (abolladuras, rayas, cavitación); sustituya el tanque si el daño afecta la impresión. Revise la orientación y los soportes antes de reimprimir. [oficial]",
    "causas": [
     "Fragmentos curados en el tanque",
     "Desgaste de la película"
    ],
    "guia": "retirar-impresion-fallida",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "n5": {
    "q": "¿El modelo tiene cavidades o volúmenes huecos (copas marcadas en amarillo con «Show Cups») o zonas sin soporte marcadas en rojo?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r7"
     }
    ]
   },
   "r6": {
    "tipo": "accion",
    "txt": "La succión de las copas puede separar capas, deformar la pieza y causar fallos. Oriente la abertura de la cavidad hacia abajo o inclinada 5–15°, añada orificios de drenaje en volúmenes cerrados y regenere los soportes, agregando puntos de contacto en las zonas en rojo. [oficial]",
    "causas": [
     "Copas de succión",
     "Soportes insuficientes"
    ],
    "guia": "piezas-huecas",
    "ref": "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/"
   },
   "r7": {
    "tipo": "accion",
    "txt": "Revise el modelo con la herramienta «Slicer» y repare la malla si PreForm muestra «FILE IMPORT» o «BROKEN MODELS DETECTED». Compare el defecto con el artículo oficial de diagnóstico (delaminación, rasgos no desarrollados, agujeros o cortes). Si sospecha de la óptica, use «Settings › Tools › Inspect optics» y siga el árbol «Fallas del LPU». [oficial]",
    "causas": [
     "Malla del modelo defectuosa",
     "Delaminación",
     "Falla óptica"
    ],
    "guia": "preparar-modelo-preform",
    "ref": "https://formlabs.com/global/support/Diagnosing-a-print-failure/"
   }
  },
  "foto": "C15-02"
 },
 {
  "id": "soportes-rotos",
  "titulo": "Soportes rotos",
  "cat": "calidad",
  "sintomas": [
   "se rompieron los soportes",
   "pieza arrancada de los soportes",
   "soportes partidos",
   "la pieza se cayó"
  ],
  "cap": 22,
  "fuentes": [
   "https://formlabs.com/global/support/Supporting-a-model-PreForm/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/",
   "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
   "https://formlabs.com/global/support/Safety-with-Form-Wash/",
   "https://formlabs.com/global/support/Resin-Care/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Cuándo se rompieron los soportes?",
    "op": [
     {
      "t": "Durante la impresión (pieza desprendida o deformada)",
      "go": "n1"
     },
     {
      "t": "Durante el lavado, el curado o el retiro de la pieza",
      "go": "r5"
     }
    ]
   },
   "n1": {
    "q": "¿PreForm marca zonas en rojo o muestra «Unsupported Minima Detected» o «Models Need More Support»?",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "n2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Añada puntos de contacto: «Supports › Touchpoints Placements › Manual Placement», haga clic en las zonas rojas y luego «Generate Geometry»; repita hasta que el modelo quede soportado. En PreForm 3.32.0 o posterior puede usar «Support All Minima», aunque normalmente no basta por sí solo. [oficial]",
    "causas": [
     "Mínimos sin soporte",
     "Densidad de soportes insuficiente"
    ],
    "guia": "generar-soportes",
    "ref": "https://formlabs.com/global/support/Supporting-a-model-PreForm/"
   },
   "n2": {
    "q": "¿Las secciones pequeñas del modelo están junto a la plataforma (la pieza crece durante la impresión) o hay superficies grandes casi paralelas a la plataforma?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Reoriente con las secciones de mayor área cerca de la plataforma, para que haya más puntos de contacto desde las primeras capas. Incline las superficies grandes; si observa deformación en «ala de murciélago», oriente la pieza más vertical o aumente la densidad de soportes con puntos espaciados uniformemente. [oficial]",
    "causas": [
     "Pocos puntos de contacto al inicio",
     "Fuerzas de despegue sobre una sección pequeña",
     "Superficies poco inclinadas"
    ],
    "guia": "orientar-modelo",
    "ref": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
   },
   "n3": {
    "q": "¿El modelo tiene cavidades o volúmenes huecos (copas en amarillo con «Show Cups»)?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Gire el modelo para que la abertura de la cavidad quede hacia abajo o inclinada 5–15°, añada orificios de drenaje en volúmenes cerrados y regenere los soportes. [oficial]",
    "causas": [
     "Fuerzas de succión en cavidades"
    ],
    "guia": "piezas-huecas",
    "ref": "https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Revise que no haya restos en el tanque ni en la plataforma, que la resina esté vigente y bien mezclada (agite el cartucho y remueva la resina del tanque antes de imprimir) y que el tanque no tenga daños. Si el problema se repite con modelos bien preparados, contacte a soporte con el archivo FORM. [oficial]",
    "causas": [
     "Restos en el tanque",
     "Resina vencida o sin mezclar",
     "Tanque desgastado"
    ],
    "guia": "inspeccionar-tanque",
    "ref": "https://formlabs.com/global/support/Resin-Care/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Manipule las piezas con cuidado. En general, poscure las piezas antes de retirar los soportes para conservar su forma, y deje los soportes durante el curado siempre que sea posible. Al retirar soportes pueden saltar fragmentos: use gafas de seguridad y guantes. [oficial]",
    "causas": [
     "Manipulación de piezas en estado verde",
     "Retiro de soportes antes del poscurado"
    ],
    "guia": "retirar-soportes",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   }
  },
  "foto": "C01-06"
 },
 {
  "id": "capas-incompletas",
  "titulo": "Capas incompletas, agujeros o rasgos sin formar",
  "cat": "calidad",
  "sintomas": [
   "agujeros en la pieza",
   "capas faltantes",
   "huecos",
   "zonas sin curar",
   "cortes en la pieza"
  ],
  "cap": 22,
  "fuentes": [
   "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
   "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
   "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
   "https://formlabs.com/global/support/Resin-Care/",
   "https://formlabs.com/global/support/PreForm-Software-Issues/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿El defecto aparece en la misma zona del área de impresión en trabajos distintos?",
    "op": [
     {
      "t": "Sí",
      "go": "n1"
     },
     {
      "t": "No",
      "go": "n4"
     }
    ]
   },
   "n1": {
    "q": "¿La película del tanque presenta puntos de unos 1 mm tipo copo de nieve, rayas, abolladuras o restos en esa zona?",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "n2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "La cavitación de la película afecta sobre todo la superficie: coloque las piezas en otra región del tanque y alterne regiones con regularidad. Las rayas se producen al limpiar con materiales que no son paños sin pelusa: use solo IPA limpia y PEC*PAD. Sustituya el tanque si el desgaste afecta la calidad. [oficial]",
    "causas": [
     "Cavitación de la película",
     "Rayas en la película",
     "Restos en el tanque"
    ],
    "guia": "identificar-tanque-danado",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "n2": {
    "q": "Al revisar con una linterna en ángulo bajo, ¿la textura de liberación del LPU tiene polvo, resina o marcas?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Limpie la textura de liberación según el procedimiento oficial (IPA y toallitas no abrasivas; raspador plástico para resina curada) y compruebe con una lámina de limpieza: si tiene agujeros, repita la limpieza. Si observa daños en la textura que no se eliminan, tome una foto y contacte a soporte. [oficial]",
    "causas": [
     "Contaminación en la textura de liberación",
     "Daño en la textura"
    ],
    "guia": "limpiar-release-texture",
    "ref": "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
   },
   "n3": {
    "q": "En «Settings › Tools › Inspect optics», ¿el papel se ilumina de forma uniforme con «Backlight only» y con «Backlight and LPU»?",
    "ayuda": "Coloque una hoja de papel sobre el LPU y no mire directamente la luz UV.",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r3": {
    "tipo": "escalar",
    "txt": "La óptica parece normal. Imprima una lámina de limpieza y revise si tiene agujeros. Si el defecto persiste en la misma zona, contacte a soporte con fotos de las piezas y del resultado de la prueba. [oficial]",
    "causas": [
     "Causa no identificada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Zonas oscuras aisladas pueden indicar LED averiados en la unidad de retroiluminación; puntos brillantes o manchas oscuras cerca de los bordes, píxeles averiados del LPU; zonas más oscuras localizadas, polvo bajo el LPU; bandas grandes o retroiluminación apagada, un problema de la fuente. Retirar o sustituir el LPU o la retroiluminación corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "LED de retroiluminación averiados",
     "Píxeles del LPU averiados",
     "Polvo bajo el LPU",
     "Fuente de alimentación con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
   },
   "n4": {
    "q": "¿La resina está vencida o tiene una viscosidad anormalmente alta o grumos?",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "r6"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "La resina vencida pierde fotorreactividad y puede fallar. Revise el lote y la fecha de vida útil del cartucho, use resina vigente, agite el cartucho y remueva la resina del tanque antes de imprimir. [oficial] Deseche la resina vencida según la SDS y el procedimiento institucional de residuos. [ACP]",
    "causas": [
     "Resina vencida",
     "Resina sin mezclar"
    ],
    "guia": "cambiar-resina",
    "ref": "https://formlabs.com/global/support/Resin-Care/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Revise el modelo con la herramienta «Slicer» (huecos o valores desconocidos) y repare la malla si aparece «BROKEN MODELS DETECTED». Filtre la resina si hay partículas y compare el defecto con el artículo oficial de diagnóstico (agujeros o cortes, rasgos no desarrollados, delaminación). [oficial]",
    "causas": [
     "Malla del modelo defectuosa",
     "Partículas en la resina"
    ],
    "guia": "preparar-modelo-preform",
    "ref": "https://formlabs.com/global/support/PreForm-Software-Issues/"
   }
  },
  "foto": "C16-03"
 },
 {
  "id": "problemas-dimensionales",
  "titulo": "Problemas dimensionales",
  "cat": "calidad",
  "sintomas": [
   "medidas incorrectas",
   "pieza más corta",
   "no encaja",
   "pata de elefante",
   "pieza deformada"
  ],
  "cap": 21,
  "fuentes": [
   "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
   "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/",
   "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/",
   "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
   "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué tipo de desviación observa?",
    "op": [
     {
      "t": "Piezas más cortas en Z, balsa comprimida y soportes más cortos",
      "go": "n1"
     },
     {
      "t": "Material sobrante en la base que toca la plataforma",
      "go": "r2"
     },
     {
      "t": "Deformación, alabeo o curvatura",
      "go": "n2"
     },
     {
      "t": "Encajes en XY fuera de lo esperado",
      "go": "n3"
     }
    ]
   },
   "n1": {
    "q": "¿Se sustituyó recientemente el LPU o usa una plataforma distinta de la habitual?",
    "op": [
     {
      "t": "Sí",
      "go": "r1b"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Sobrecompresión: en «Settings › Tools › Calibration › Z-Axis Fine Tune» suba el «Z Offset» en pasos de +50 µm (máximo 1000 µm) y pruebe con modelos pequeños hasta que soportes y balsas salgan consistentes. Para un solo modelo, puede ajustar «Z-Compression Correction» en PreForm. [oficial]",
    "causas": [
     "Espacio reducido entre plataforma y tanque en las primeras capas"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Fine-tuning-Form-4-generation/"
   },
   "r1b": {
    "tipo": "accion",
    "txt": "Alinee la plataforma con «Settings › Tools › Align build platform», usando las cuatro cuñas de alineación y la llave hexagonal de 4 mm del portaherramientas, con la plataforma totalmente limpia. Repita la alineación al cambiar de plataforma si está resolviendo este problema; el proceso restablece el Z Offset a 0. [oficial]",
    "causas": [
     "Plataforma no paralela al LPU",
     "LPU sustituido"
    ],
    "guia": "ajustar-paralelismo",
    "ref": "https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "Rebaba de plataforma o pata de elefante: material curado de más donde la pieza toca la plataforma. Como la plataforma restringe la contracción, las capas inferiores de piezas impresas directamente sobre ella suelen quedar sobredimensionadas en XY: ajuste el modelo si el encaje es crítico o imprima con soportes. [oficial]",
    "causas": [
     "Impresión directa sobre la plataforma",
     "Exposición de las primeras capas"
    ],
    "guia": "orientar-modelo",
    "ref": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
   },
   "n2": {
    "q": "¿La deformación ocurrió durante la impresión o durante el poscurado?",
    "op": [
     {
      "t": "Durante la impresión",
      "go": "r3"
     },
     {
      "t": "Durante el poscurado",
      "go": "r4"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Reoriente para reducir los cambios bruscos de sección entre capas: incline la pieza unos 45° respecto a la horizontal, gire las superficies grandes lejos de la plataforma y, en piezas con poca inclinación, aumente la densidad de soportes. [oficial]",
    "causas": [
     "Contracción por cambios bruscos de sección",
     "Curvado de bordes o superficies",
     "Soportes espaciados en exceso"
    ],
    "guia": "orientar-modelo",
    "ref": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Las piezas pesadas pueden combarse en la cámara si no tienen soporte suficiente. Mantenga los soportes durante el curado, introduzca la pieza mientras el equipo precalienta y use los tiempos y temperaturas oficiales por material y versión; una temperatura más alta acelera el curado, pero puede deformar algunas geometrías. [oficial]",
    "causas": [
     "Pieza sin soporte en el curado",
     "Temperatura o tiempo inadecuados"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   },
   "n3": {
    "q": "¿La impresora está nivelada y tiene firmware 1.10.0 o posterior?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Nivele la impresora con «Settings › Tools › Level printer» y el disco de nivelación. Si indica desnivel estando nivelada, calibre el acelerómetro en «Settings › Tools › Calibration › Accelerometer» con un nivel de burbuja. Actualice el firmware a 1.10.0 o posterior para poder usar Fit Tuning. [oficial]",
    "causas": [
     "Impresora desnivelada",
     "Acelerómetro descalibrado",
     "Firmware antiguo"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Use Fit Tuning: imprima el bloque de prueba oficial sin moverlo del centro, lávelo y poscúrelo con su flujo habitual y pruebe una bola de rodamiento de 6 mm (G100 o mejor) desde la ranura +20 hacia −20. Introduzca el valor en «Settings › Tools › Calibration › Fit Tuning» para ese material, versión y espesor de capa, y vuelva a cargar los trabajos. Cada impresora y material requieren su propia prueba. [oficial]",
    "causas": [
     "Expansión horizontal propia de la impresora y el material"
    ],
    "guia": "fit-tuning",
    "ref": "https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/"
   }
  },
  "foto": "C21-01"
 },
 {
  "id": "resina-contaminada",
  "titulo": "Resina contaminada",
  "cat": "consumibles",
  "sintomas": [
   "partículas en la resina",
   "resina sucia",
   "grumos",
   "cambio de color",
   "trozos flotando"
  ],
  "cap": 9,
  "fuentes": [
   "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
   "https://formlabs.com/global/support/Resin-Care/",
   "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
   "https://formlabs.com/global/support/Resin-version-history/",
   "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/",
   "https://formlabs.com/global/support/Disposing-of-resin/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué observa en la resina?",
    "op": [
     {
      "t": "Partículas o trozos de resina curada",
      "go": "n1"
     },
     {
      "t": "Cambio de color o mezcla con otra resina",
      "go": "r3"
     },
     {
      "t": "Viscosidad anormalmente alta o grumos",
      "go": "r4"
     },
     {
      "t": "Polvo, pelusa u objetos extraños",
      "go": "r5"
     }
    ]
   },
   "n1": {
    "q": "¿Hubo recientemente una impresión fallida con esa resina?",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Retire la impresión fallida (raspador plástico y lámina de limpieza) y filtre la resina con un filtro de pintura de malla fina de 190 µm. Si se ve o se siente resina curada en el tanque, límpielo antes de imprimir: de lo contrario la siguiente impresión fallará. Inspeccione el tanque por daños. [oficial]",
    "causas": [
     "Fragmentos de una impresión fallida"
    ],
    "guia": "retirar-impresion-fallida",
    "ref": "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "Filtre la resina (malla fina de 190 µm), revise el mezclador y las tiras de desgaste y tape el tanque cuando no lo use. La luz ambiental puede curar la resina: mantenga la cubierta cerrada y guarde la resina a largo plazo en recipientes opacos de HDPE o polipropileno. [oficial]",
    "causas": [
     "Curado por luz ambiental",
     "Restos en el mezclador o las tiras de desgaste"
    ],
    "guia": "limpiar-tanque",
    "ref": "https://formlabs.com/global/support/Resin-Care/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "Use un tanque y un mezclador por cada resina; si traslada un mezclador a otro material, lávelo antes 5–10 minutos en solvente limpio. No vierta resina de vuelta en los cartuchos. No mezcle versiones incompatibles (por ejemplo, Grey Resin FLGPGR05 no se mezcla con versiones anteriores). [oficial] Si la resina no puede recuperarse por filtrado, deséchela según la SDS y el procedimiento institucional de residuos. [ACP]",
    "causas": [
     "Mezclador o tanque compartidos entre resinas",
     "Resina devuelta al cartucho",
     "Mezcla de versiones"
    ],
    "guia": "limpiar-mezclador",
    "ref": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Una viscosidad anormalmente alta y los grumos son señales de resina que superó su vida útil. Revise el número de lote y la vida útil del material. [oficial] Si está vencida, sepárela y deséchela según la SDS y la normativa local; la resina líquida puede clasificarse como residuo peligroso. [oficial] [ACP]",
    "causas": [
     "Resina vencida",
     "Almacenamiento fuera de 10–25 °C o expuesto a la luz"
    ],
    "guia": "cambiar-resina",
    "ref": "https://formlabs.com/global/support/Resin-Care/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Filtre la resina y limpie el exterior del tanque. Ubique la impresora lejos de maquinaria que genere polvo o chispas y mantenga la cubierta cerrada cuando no la use. [oficial]",
    "causas": [
     "Polvo del entorno",
     "Cubierta abierta"
    ],
    "guia": "limpiar-tanque",
    "ref": "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/"
   }
  },
  "foto": "C11-01"
 },
 {
  "id": "tanque-danado",
  "titulo": "Tanque dañado",
  "cat": "consumibles",
  "sintomas": [
   "tanque rayado",
   "película rota",
   "tanque perforado",
   "fuga en el tanque",
   "Tank has exceeded lifetime"
  ],
  "cap": 11,
  "fuentes": [
   "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
   "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Sale resina por la base del tanque o hay resina debajo del tanque o sobre el LPU?",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "n1"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga la impresión desde la pantalla, coloque el interruptor en 0 y desconecte la impresora. Retire primero la plataforma, cierre la tapa de ventilación y retire el cartucho, tape el tanque y retírelo con el mezclador. No vuelva a imprimir. Siga el procedimiento de derrame; si la resina llegó debajo del LPU o al interior de la impresora, tome fotos y escale a soporte autorizado (técnico autorizado). [oficial] [tecnico]",
    "causas": [
     "Película perforada",
     "Marco del tanque agrietado"
    ],
    "guia": "derrame-extenso",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "n1": {
    "q": "¿Qué daño observa en la película?",
    "op": [
     {
      "t": "Perforación, corte, gubia o arruga",
      "go": "r1"
     },
     {
      "t": "Resina atrapada entre las dos capas de la película",
      "go": "r2"
     },
     {
      "t": "Abolladuras",
      "go": "r3"
     },
     {
      "t": "Rayas",
      "go": "n2"
     },
     {
      "t": "Puntos de ~1 mm tipo copo de nieve",
      "go": "r4"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Un tanque con gubias o perforado debe desecharse y sustituirse de inmediato: desvía la luz y presenta riesgo de fuga. Sustitúyalo también si hay cortes o arrugas. Formlabs recomienda reemplazar el mezclador al reemplazar el tanque. Deseche el tanque según el procedimiento institucional. [oficial] [ACP]",
    "causas": [
     "Herramienta afilada dentro del tanque",
     "Fuerza excesiva al raspar",
     "Impresiones fallidas",
     "Restos entre el tanque y el LPU"
    ],
    "guia": "sustituir-tanque",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "La resina atrapada entre las capas de la película inutiliza el tanque: sustitúyalo. Evite que la resina se cure o quede atrapada entre las capas al limpiar el exterior del tanque. [oficial]",
    "causas": [
     "Resina entre las capas de la película"
    ],
    "guia": "sustituir-tanque",
    "ref": "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "Las abolladuras no deberían afectar la calidad. Si una abolladura empieza a afectarla, use la herramienta «Layout» de PreForm para imprimir fuera de esa zona o sustituya el tanque. [oficial]",
    "causas": [
     "Plataforma que presionó restos contra la película"
    ],
    "guia": "identificar-tanque-danado",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "n2": {
    "q": "¿Las dos tiras de desgaste están presentes y bien instaladas?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Con guantes, retire la tira, límpiela con IPA limpia en una toallita sin pelusa no abrasiva y déjela secar. Alinee los puntos centrales con los orificios, encaje los extremos y confirme que el mezclador se desliza libremente sobre ambas tiras. [oficial]",
    "causas": [
     "Tira de desgaste desprendida o mal instalada"
    ],
    "guia": "limpiar-tanque",
    "ref": "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Las rayas del mezclador son cosméticas y no deberían afectar la impresión. Si provienen de la limpieza, use solo paños sin pelusa (PEC*PAD) con IPA limpia; nunca toallas de papel, limpiadores abrasivos ni herramientas metálicas sobre la película. Sustituya el tanque si el desgaste afecta la calidad. [oficial]",
    "causas": [
     "Contacto del mezclador con la película",
     "Limpieza con materiales abrasivos"
    ],
    "guia": "identificar-tanque-danado",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Cavitación de la película, por imprimir repetidamente rasgos pequeños en la misma zona. Si se nota en las piezas, colóquelas en otra región del tanque y alterne regiones con regularidad. [oficial]",
    "causas": [
     "Impresión repetida de rasgos pequeños en la misma zona"
    ],
    "guia": "identificar-tanque-danado",
    "ref": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/"
   }
  },
  "foto": "C11-02"
 },
 {
  "id": "derrame",
  "titulo": "Derrame de resina",
  "cat": "consumibles",
  "sintomas": [
   "se derramó resina",
   "resina en la impresora",
   "fuga de resina",
   "resina en el piso",
   "resina en la mesa"
  ],
  "cap": 30,
  "fuentes": [
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/",
   "https://formlabs.com/global/support/Resin-Care/",
   "https://formlabs.com/global/support/Disposing-of-resin/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Dónde está la resina derramada?",
    "op": [
     {
      "t": "Poca cantidad, solo en el exterior (cubierta, carcasa, pantalla)",
      "go": "n1"
     },
     {
      "t": "Dentro de la impresora, debajo del tanque, sobre o debajo del LPU, o el derrame es extenso",
      "go": "s1"
     },
     {
      "t": "En la mesa o el piso, fuera de la impresora",
      "go": "r4"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Si hay una impresión en curso, cancélela. Coloque el interruptor en 0 y desconecte el cable. Con guantes, retire primero la plataforma (para no gotear sobre el LPU), cierre la tapa de ventilación y retire el cartucho, tape el tanque y retírelo con el mezclador. Si no puede limpiar de inmediato, mantenga la cubierta naranja cerrada. Tome fotos y escale a soporte de Formlabs o al distribuidor autorizado. Retirar el LPU, la retroiluminación o el difusor corresponde a un técnico autorizado. No reconecte la impresora hasta que todo esté seco y lo autorice soporte. [oficial] [tecnico]",
    "causas": [
     "Impresión fallida",
     "Tanque dañado",
     "Válvula de mordida dañada"
    ],
    "guia": "derrame-extenso",
    "ref": "https://formlabs.com/global/support/Cleaning-after-an-extensive-resin-spill-Form-4-and-Form-4L-generation/"
   },
   "n1": {
    "q": "Al revisar con una linterna el colector de goteo y el husillo del eje Z, ¿hay resina que haya llegado a los rodamientos o al motor Z?",
    "ayuda": "Antes de revisar, coloque el interruptor en 0 y desconecte la impresora.",
    "op": [
     {
      "t": "Sí",
      "go": "s2"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "s2": {
    "tipo": "stop",
    "txt": "No use la impresora. Mantenga la impresora desconectada, tome fotos y escale a soporte de Formlabs o al distribuidor autorizado para que evalúen los rodamientos y el motor Z. [oficial] [tecnico]",
    "causas": [
     "Resina filtrada por el husillo hacia los rodamientos o el motor"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "Si hay impresión en curso, cancélela. Con la impresora apagada y desconectada y con guantes de nitrilo: retire los consumibles; limpie la cubierta con toallas humedecidas con agua y jabón; absorba la resina de la carcasa sin extenderla y raspe la curada con espátula plástica; limpie la pantalla con microfibra y poca IPA y los puertos con hisopos y poca IPA; retire con jeringa la resina acumulada en el colector de goteo. Si limpia el husillo con IPA, debe volver a lubricarlo antes de imprimir. Inspeccione el tanque y deje secar todo por completo antes de reconectar. [oficial] Deseche los materiales contaminados según la SDS y el procedimiento institucional. [ACP]",
    "causas": [
     "Goteo durante el manejo de consumibles",
     "Impresión fallida"
    ],
    "guia": "derrame",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Con guantes, absorba la resina y lave las superficies con agua y jabón. Si usa IPA u otro solvente, pruébelo antes en una zona pequeña y poco visible. No vierta resina ni el agua de limpieza contaminada al desagüe. [oficial] Deseche toallas y residuos según la SDS y el procedimiento institucional de residuos. [ACP]",
    "causas": [
     "Goteo al manipular cartuchos, tanques o piezas"
    ],
    "guia": "derrame",
    "ref": "https://formlabs.com/global/support/Resin-Care/"
   }
  },
  "foto": "C02-04"
 },
 {
  "id": "fallo-lpu",
  "titulo": "Fallas del LPU (unidad de procesamiento de luz)",
  "cat": "impresion",
  "sintomas": [
   "LPU no detectado",
   "LPU has exceeded lifetime",
   "LPU fan failed",
   "puntos brillantes",
   "falla óptica"
  ],
  "cap": 27,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
   "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje o síntoma observa?",
    "op": [
     {
      "t": "«Error 1.10.1», «Error 1.10.3» o «Error 1.10.4» (LPU is not connected / LPU is not detected)",
      "go": "r1"
     },
     {
      "t": "«Error 1.10.8: LPU has exceeded lifetime»",
      "go": "r2"
     },
     {
      "t": "«Error 1.1.32: LPU fan failed»",
      "go": "r3"
     },
     {
      "t": "Defectos de impresión que sugieren una falla óptica",
      "go": "n1"
     }
    ]
   },
   "r1": {
    "tipo": "escalar",
    "txt": "Reinicie la impresora y actualice o reinstale el firmware. Si persiste, el cable HDMI o el SOM deben reasentarse: esa intervención corresponde a un técnico autorizado. Contacte a soporte. [oficial] [tecnico]",
    "causas": [
     "Cable HDMI del LPU suelto",
     "SOM mal asentado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r2": {
    "tipo": "escalar",
    "txt": "El LPU superó su vida útil recomendada y seguir imprimiendo puede causar fallos. Planifique su sustitución con soporte; la cambia un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "LPU al final de su vida útil"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Falló el ventilador de refrigeración del LPU; seguir usando la impresora puede dañar el LPU. Reinicie y actualice o reinstale el firmware. Si el error persiste, no siga imprimiendo y escale a soporte: la sustitución del ventilador corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Ventilador del LPU averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n1": {
    "q": "Con los consumibles retirados, ¿hay resina, polvo o marcas sobre la textura de liberación del LPU?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "n2": {
    "q": "¿La resina se introdujo por debajo del borde del LPU (no solo está sobre su superficie)?",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el uso: coloque el interruptor en 0 y desconecte la impresora. La resina bajo el borde del LPU puede contaminar el LPU, el difusor y la retroiluminación. Su desmontaje y limpieza siguen guías de reparación y corresponden a un técnico autorizado. Tome fotos y escale a soporte. [oficial] [tecnico]",
    "causas": [
     "Derrame que alcanzó el interior del sistema óptico"
    ],
    "guia": "derrame-extenso",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Limpie la textura de liberación con IPA y toallitas no abrasivas (y raspador plástico para resina curada) y compruebe con una lámina de limpieza. Si observa un daño en la textura que no se elimina, tómele una foto y contacte a soporte. [oficial]",
    "causas": [
     "Contaminación de la textura de liberación",
     "Restos aplastados por la plataforma"
    ],
    "guia": "limpiar-release-texture",
    "ref": "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/"
   },
   "n3": {
    "q": "En «Settings › Tools › Inspect optics», ¿el papel se ilumina de forma uniforme y es más brillante con «Backlight and LPU» que con «Backlight only»?",
    "ayuda": "Atenúe las luces de la sala, coloque una hoja de papel sobre el LPU y no mire directamente la luz UV. Que la luz se vea amarillenta es normal.",
    "op": [
     {
      "t": "Sí",
      "go": "r5"
     },
     {
      "t": "No",
      "go": "r6"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "La óptica parece funcionar con normalidad. Revise el tanque, la resina y la preparación del modelo con los árboles «Capas incompletas» e «Impresión parcial». [oficial]",
    "causas": [
     "Causa ajena a la óptica"
    ],
    "guia": "inspeccionar-tanque",
    "ref": "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Si la luz no es más brillante que en la prueba anterior, parpadea o una sección no se ilumina, el LPU puede haber fallado; si hay manchas oscuras localizadas, puede haber polvo bajo el LPU. La retirada, limpieza o sustitución del LPU corresponde a un técnico autorizado. Envíe a soporte las fotos de la prueba. [oficial] [tecnico]",
    "causas": [
     "LPU averiado",
     "Polvo bajo el LPU",
     "Retroiluminación averiada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/"
   }
  },
  "foto": "C01-04"
 },
 {
  "id": "temperatura",
  "titulo": "Problemas de temperatura",
  "cat": "impresion",
  "sintomas": [
   "no calienta la resina",
   "sobrecalentamiento",
   "Resin is overheated",
   "Heater is overheated",
   "Backlight overheating"
  ],
  "cap": 31,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
   "https://formlabs.com/global/support/Preparing-your-workspace-for-the-Form-4-generation-printer/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué mensaje aparece?",
    "op": [
     {
      "t": "«Error 1.3.12: Heating resin to printing temperature»",
      "go": "r1"
     },
     {
      "t": "«Error 1.3.1: Resin could not be heated»",
      "go": "n1"
     },
     {
      "t": "«Error 1.3.3: Resin is overheated» o «Error 1.5.1: Backlight overheating»",
      "go": "n2"
     },
     {
      "t": "«Error 1.3.4: Heater is overheated»",
      "go": "s1"
     },
     {
      "t": "«Error 1.3.5» a «Error 1.3.11» (calentador o sensor de temperatura)",
      "go": "r5"
     }
    ]
   },
   "r1": {
    "tipo": "ok",
    "txt": "Mensaje informativo: la impresora está calentando la resina y no indica necesariamente una falla. Si no termina de calentar tras un tiempo prolongado, trátelo como el «Error 1.3.1». [oficial]",
    "causas": [],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n1": {
    "q": "¿La temperatura ambiente alrededor de la impresora es superior a 18 °C?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "El rango de operación de la Form 4 es 18–28 °C. Reubique la impresora o climatice el área para superar los 18 °C y vuelva a intentar. [oficial]",
    "causas": [
     "Ambiente demasiado frío"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Actualice PreForm, regenere y vuelva a cargar el trabajo, reinicie y actualice o reinstale el firmware. Si persiste, los calentadores forman parte del LPU: reasentar sus cables o sustituir el LPU corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Cable del calentador suelto",
     "Calentador del LPU averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "n2": {
    "q": "¿La temperatura ambiente es inferior a 28 °C y el filtro de malla trasero y la rejilla del ventilador inferior están limpios?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No o no lo sé",
      "go": "r4"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Enfríe el ambiente o reubique la impresora (máximo 28 °C). Retire el filtro de malla trasero (magnético, junto al interruptor), aspírelo y vuelva a colocarlo alineado con las rejillas; compruebe que la rejilla del ventilador de la parte inferior no tenga suciedad ni resina curada. Deje enfriar el tanque o la retroiluminación 30 minutos (o use otro tanque), actualice PreForm, regenere y vuelva a cargar el trabajo. [oficial] El texto oficial del «Error 1.5.1» indica una temperatura inferior a 18 °C, cifra que contradice el rango de operación. [verificar]",
    "causas": [
     "Ambiente caluroso",
     "Filtro de malla obstruido",
     "Rejilla del ventilador obstruida"
    ],
    "guia": "limpiar-filtro-malla",
    "ref": "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Reinicie y actualice o reinstale el firmware. Si persiste, la limpieza del filtro del ventilador del LPU, la revisión de los cables del calentador o de la retroiluminación y la eventual sustitución de componentes siguen guías de reparación y corresponden a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Filtro del ventilador del LPU obstruido",
     "Cable del calentador o de la retroiluminación suelto",
     "Componente averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el trabajo de impresión en curso: la temperatura del calentador superó su rango seguro y continuar puede dañar la impresora. Deje enfriar el equipo y no reanude hasta comprobar la temperatura ambiente (máximo 28 °C), el filtro de malla trasero y la rejilla del ventilador. Si el error se repite, no siga usando la impresora y escale a soporte autorizado. [oficial] [tecnico]",
    "causas": [
     "Calentador por encima de su rango seguro",
     "Ventilación obstruida",
     "Ambiente caluroso"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Reinicie y actualice o reinstale el firmware. Si persiste, el calentador o el sensor infrarrojo de temperatura de la resina pueden estar desconectados o averiados: reasentar sus cables o sustituir el LPU o el sensor corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Calentador desconectado",
     "Sensor de temperatura de la resina con falla"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   }
  },
  "foto": "C04-12"
 },
 {
  "id": "ruidos-mecanicos",
  "titulo": "Ruidos mecánicos",
  "cat": "mecanico",
  "sintomas": [
   "ruido raro",
   "chirrido",
   "la plataforma se traba",
   "golpeteo",
   "ruido del eje Z"
  ],
  "cap": 28,
  "fuentes": [
   "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
   "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/",
   "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿De qué equipo proviene el ruido?",
    "op": [
     {
      "t": "De la impresora Form 4",
      "go": "n1"
     },
     {
      "t": "Del Form Wash (impulsor)",
      "go": "r5"
     }
    ]
   },
   "n1": {
    "q": "¿El ruido ocurre cuando se mueve la plataforma (eje Z) o la plataforma se atasca?",
    "op": [
     {
      "t": "Sí",
      "go": "n2"
     },
     {
      "t": "No",
      "go": "n3"
     }
    ]
   },
   "n2": {
    "q": "Con la impresora desconectada, los consumibles retirados y guantes puestos, al girar a mano el husillo del eje Z, ¿ve residuo negro, suciedad u objetos extraños?",
    "ayuda": "Las piezas móviles y el husillo presentan peligro de aplastamiento y atrapamiento: nunca toque el husillo con la impresora conectada.",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "n4"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Con el tiempo, la tuerca antiholgura del husillo se degrada y deja residuo negro en la grasa, lo que puede atascar el soporte de la plataforma o generar ruido. Limpie el husillo con toallas de papel y la herramienta impresa de limpieza de roscas, y vuelva a lubricarlo con Rheolube 362HB o una grasa de litio similar para rodamientos de bolas. Haga una impresión de prueba y compruebe que la plataforma se mueve suave y silenciosa. [oficial]",
    "causas": [
     "Degradación de la tuerca antiholgura",
     "Grasa contaminada",
     "Restos en el husillo"
    ],
    "guia": "limpiar-husillo-z",
    "ref": "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/"
   },
   "n4": {
    "q": "¿Hay resina en el husillo que haya llegado a los rodamientos o al motor Z?",
    "ayuda": "Ilumine con una linterna a lo largo del husillo y la base de la torre.",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "No use la impresora. Manténgala desconectada, tome fotos y escale a soporte de Formlabs o al distribuidor autorizado. [oficial] [tecnico]",
    "causas": [
     "Resina en los rodamientos o el motor del eje Z"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/"
   },
   "r2": {
    "tipo": "escalar",
    "txt": "Si el ruido o el atasco persisten con el husillo limpio y lubricado, o aparece «Error 1.1.47: Could not home build platform», contacte a soporte con un video y los registros de diagnóstico. [oficial] [tecnico]",
    "causas": [
     "Falla mecánica del eje Z",
     "Interruptor de límite del eje Z"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Schedule-of-maintenance-Form-4-generation/"
   },
   "n3": {
    "q": "¿El ruido proviene del mezclador o aparece un error de restos detectados por el mezclador?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Siga el árbol «Mezclador bloqueado o detecta restos»: limpie el tanque y el borde por donde se desliza el mezclador, revise las tiras de desgaste y, con la impresora apagada, mueva el mezclador a mano para detectar cambios de resistencia. [oficial]",
    "causas": [
     "Restos en el recorrido del mezclador",
     "Accionamiento del mezclador con falla"
    ],
    "guia": "diagnosticar-mezclador",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Anote en qué fase ocurre el ruido (precalentamiento, impresión o reposo) y contacte a soporte con un video y los registros de diagnóstico. Las fallas de ventiladores se indican con mensajes propios («Error 1.1.32», «Error 1.1.33», «Error 1.1.34»). [oficial]",
    "causas": [
     "Origen del ruido no identificado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "En el Form Wash V2, si el balde no está bien alineado con la base, el impulsor puede resonar o hacer ruidos: deslice el balde suavemente hacia adelante respecto de la base. Si no se resuelve, sustituya el impulsor según la guía oficial; si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Balde desalineado",
     "Impulsor dañado"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   }
  },
  "foto": "C28-02"
 },
 {
  "id": "camara-no-disponible",
  "titulo": "Cámara no disponible",
  "cat": "red",
  "sintomas": [
   "no hay foto final",
   "cámara desactivada",
   "Camera is not connected",
   "Photo capture failed",
   "no veo la impresión en Dashboard"
  ],
  "cap": 7,
  "fuentes": [
   "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Troubleshooting-a-Dashboard-connection/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿El ícono de la cámara en la esquina superior derecha de la pantalla aparece tachado?",
    "op": [
     {
      "t": "Sí",
      "go": "n1"
     },
     {
      "t": "No",
      "go": "n2"
     }
    ]
   },
   "n1": {
    "q": "¿La política de la ACP autoriza el uso de la cámara integrada?",
    "op": [
     {
      "t": "Sí",
      "go": "r2"
     },
     {
      "t": "No o no lo sé",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "La cámara está deshabilitada. Manténgala así hasta contar con la autorización de Seguridad Informática. [ACP] Formlabs indica que la cámara puede deshabilitarse, cubrirse o retirarse. [oficial]",
    "causas": [
     "Cámara deshabilitada por configuración o política"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "Habilite la cámara en «Settings › Configuration › Camera» (Configuración › Configuración › Cámara) en ON. Las fotos solo se envían a Formlabs si «Settings › Analytics › Share post-print photos» está en ON y hay conexión a Internet: deje esa opción según la política de la ACP. [oficial] [ACP]",
    "causas": [
     "Cámara deshabilitada"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/"
   },
   "n2": {
    "q": "¿Aparece «Error 1.12.2: Camera is not connected» o «Error 1.12.3: Photo capture failed»?",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r3"
     }
    ]
   },
   "n3": {
    "q": "¿La cámara se desconectó o retiró de forma intencional (por ejemplo, por política institucional)?",
    "op": [
     {
      "t": "Sí",
      "go": "r4"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r4": {
    "tipo": "ok",
    "txt": "Si la cámara se desconectó o retiró intencionalmente, ignore el mensaje. Registre la configuración en el registro interno del equipo. [oficial] [ACP]",
    "causas": [
     "Cámara retirada a propósito"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r5": {
    "tipo": "escalar",
    "txt": "Reinicie la impresora y actualice o reinstale el firmware. Si persiste, reasentar el cable plano de la cámara o sustituir la cámara corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Cable plano de la cámara suelto",
     "Cámara averiada"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "Si lo que no está disponible es la vista desde Dashboard (instantáneas o timelapses), esa función requiere que la impresora esté conectada a Internet, registrada en una cuenta Formlabs y con el registro de datos activado, lo que debe autorizar la ACP. Con trabajos generados en PreForm 3.35, el LED de la cámara puede parpadear al final aunque la cámara esté deshabilitada, sin tomar foto. [oficial] [ACP]",
    "causas": [
     "Impresora sin conexión a Internet",
     "Impresora no registrada en Dashboard"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-a-Dashboard-connection/"
   }
  },
  "foto": "C08-06"
 },
 {
  "id": "error-firmware",
  "titulo": "Error de firmware",
  "cat": "red",
  "sintomas": [
   "Incompatible firmware",
   "falló la actualización",
   "Print job is invalid",
   "decryption failed",
   "Could not open DFU device"
  ],
  "cap": 32,
  "fuentes": [
   "https://formlabs.com/global/support/Form-4-generation-error-messages/",
   "https://formlabs.com/global/support/Updating-firmware-SLA/",
   "https://formlabs.com/global/support/PreForm-Software-Issues/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué ocurre?",
    "op": [
     {
      "t": "«Error 1.1.31: Incompatible firmware»",
      "go": "r1"
     },
     {
      "t": "«Error 1.15.1», «Error 1.15.3: Print job is invalid» o «Error 1.10.5»",
      "go": "r2"
     },
     {
      "t": "La pantalla se congeló durante o después de la actualización",
      "go": "r3"
     },
     {
      "t": "Espacio insuficiente para instalar la actualización",
      "go": "r4"
     },
     {
      "t": "«decryption failed» o la actualización automática no termina",
      "go": "r5"
     },
     {
      "t": "Fallas que comenzaron justo después de actualizar (p. ej., «Error 1.23.3»)",
      "go": "r6"
     },
     {
      "t": "PreForm muestra «Could not open DFU device»",
      "go": "r7"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Actualice el firmware. Si ya está actualizado, reinstale manualmente el paquete más reciente desde PreForm, reinicie la impresora e intente de nuevo. [oficial]",
    "causas": [
     "Firmware incompatible o dañado"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "El trabajo pudo generarse con una versión de PreForm incompatible con el firmware. Actualice PreForm y el firmware y vuelva a cargar el trabajo. Los trabajos en cola antes de actualizar el firmware pueden no imprimirse: elimínelos de la cola y vuelva a cargarlos. [oficial]",
    "causas": [
     "Incompatibilidad entre PreForm y firmware",
     "Archivo de trabajo dañado"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/PreForm-Software-Issues/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "Haga un ciclo de energía: desconecte la impresora, espere al menos 30 segundos y vuelva a conectar el cable. Compruebe después la versión instalada y, si la actualización no terminó, repítala. [oficial]",
    "causas": [
     "Actualización interrumpida o bloqueada"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Elimine uno o más trabajos de la cola. Para borrar todos los trabajos en la Form 4: «Settings › General › About this printer › Storage» (Configuración › General › Acerca de esta impresora › Almacenamiento). Luego repita la actualización. [oficial]",
    "causas": [
     "Almacenamiento interno lleno"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Haga una actualización manual: descargue el archivo de firmware, abra PreForm, «Edit Job Setup», seleccione la impresora, «Firmware Update › Upload File», elija el archivo y pulse «Update». En la impresora, toque «Continue»; si no aparece, vaya a «Settings › Firmware Updates». Confirme el reinicio o espere 30 segundos. [oficial]",
    "causas": [
     "Falla de la actualización automática",
     "Archivo de firmware dañado"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Vuelva a la versión anterior de firmware que sea compatible con el modelo de impresora y con su versión de PreForm (vea las notas de versión de firmware). Si el «Error 1.23.3» persiste, reasentar el SOM o sustituir la placa base corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Regresión de la nueva versión de firmware",
     "SOM mal asentado"
    ],
    "guia": "actualizar-firmware",
    "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/"
   },
   "r7": {
    "tipo": "escalar",
    "txt": "Compruebe que no haya una impresión en curso, desconecte la impresora 30 segundos y vuelva a conectarla; guarde los archivos abiertos como FORM, cierre y vuelva a abrir PreForm. Si el mensaje persiste, la impresora puede estar en modo DFU o la computadora no la reconoce: contacte a soporte para recargar el firmware. [oficial]",
    "causas": [
     "Impresora en modo DFU",
     "Computadora que no reconoce la impresora"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/PreForm-Software-Issues/"
   }
  },
  "foto": "C03-02"
 },
 {
  "id": "form-wash-no-funciona",
  "titulo": "Form Wash no funciona",
  "cat": "postproceso",
  "sintomas": [
   "Form Wash no lava",
   "Motors Jammed",
   "el impulsor no gira",
   "la canasta choca",
   "Form Wash no enciende"
  ],
  "cap": 29,
  "fuentes": [
   "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/",
   "https://formlabs.com/global/support/troubleshooting-the-form-wash-v1/",
   "https://formlabs.com/global/support/Safety-with-Form-Wash/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Hay solvente derramado, un olor intenso de IPA cerca de fuentes de ignición, o el cable o el enchufe del Form Wash están dañados?",
    "op": [
     {
      "t": "Sí",
      "go": "s1"
     },
     {
      "t": "No",
      "go": "n1"
     }
    ]
   },
   "s1": {
    "tipo": "stop",
    "txt": "Detenga el uso. La IPA es inflamable: aleje cualquier fuente de ignición, ventile el área y, si puede hacerlo sin riesgo, desconecte el equipo de la alimentación. No opere el Form Wash con el cable o el enchufe dañados. Contenga el derrame según la SDS del solvente y escale a soporte autorizado y a Seguridad Industrial. [oficial] [ACP]",
    "causas": [
     "Derrame de solvente inflamable",
     "Cable o enchufe dañados"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Safety-with-Form-Wash/"
   },
   "n1": {
    "q": "¿Qué síntoma presenta?",
    "op": [
     {
      "t": "No enciende o la pantalla no responde",
      "go": "r1"
     },
     {
      "t": "Mensaje «Motors Jammed» (V2) o «MOTOR JAMMED - Power down and clear obstructions» (V1)",
      "go": "r2"
     },
     {
      "t": "El impulsor no gira",
      "go": "n2"
     },
     {
      "t": "Ruido inusual del impulsor",
      "go": "r4"
     },
     {
      "t": "La canasta choca con la tapa interior (V2)",
      "go": "r5"
     },
     {
      "t": "La tapa exterior no cierra (V2)",
      "go": "r6"
     },
     {
      "t": "Placa elevadora oxidada (V2)",
      "go": "r7"
     }
    ]
   },
   "r1": {
    "tipo": "escalar",
    "txt": "Compruebe el cable y el tomacorriente. Apague el equipo con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderlo; verifique que el firmware esté actualizado. Si el equipo no responde a las selecciones del menú, el conjunto de pantalla y perilla puede requerir sustitución: contacte a soporte. Nunca retire el panel inferior del equipo. [oficial] [tecnico]",
    "causas": [
     "Falta de alimentación",
     "Error de firmware",
     "Conjunto de pantalla averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "La tapa interior no está bien asentada y el elevador no puede bajar. Desconecte el equipo y levante el elevador a mano hasta su altura máxima; vuelva a conectarlo. Retire el balde, compruebe que la tapa interior quede bajo las pestañas cercanas a la bisagra (V2), presione sus bordes para que quede al ras del balde y reinserte el balde. Si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Tapa interior mal asentada",
     "Obstrucción del elevador"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "n2": {
    "q": "Al iniciar un ciclo y esperar a que baje el elevador, ¿se oye el motor del impulsor?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r3b"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Compruebe que el impulsor esté bien montado en el balde siguiendo la guía oficial. Si está dañado y no puede montarse, sustitúyalo; si el soporte del balde está dañado, sustituya el balde. Sin un impulsor que gire, las piezas no se limpian bien. [oficial]",
    "causas": [
     "Impulsor desmontado o dañado",
     "Soporte del balde dañado"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r3b": {
    "tipo": "escalar",
    "txt": "Si no se oye el motor, puede ser necesario reemplazar el equipo. Contacte a soporte de Formlabs o al distribuidor autorizado. [oficial]",
    "causas": [
     "Motor del impulsor averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Un balde mal alineado con la base puede hacer resonar el impulsor: deslice el balde suavemente hacia adelante respecto de la base. Si no se resuelve, sustituya el impulsor según la guía oficial; si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Balde desalineado",
     "Impulsor dañado"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Toque «Raise» para subir el elevador al máximo. Sujetando la torre con una mano, empuje el soporte y la canasta hacia la torre (el metal se dobla ligeramente). Toque «Lower» y compruebe que la canasta sube y baja sin chocar; repita si es necesario. Si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Componentes de las tapas desalineados"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "La junta de la tapa exterior se salió de su sitio: empújela de nuevo a su lugar. Si está dañada o no se mantiene, sustituya el conjunto de la tapa exterior. Mantenga la tapa cerrada para reducir la evaporación del solvente. [oficial]",
    "causas": [
     "Junta de la tapa exterior desplazada o dañada"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   },
   "r7": {
    "tipo": "accion",
    "txt": "El óxido puede impedir el movimiento de la placa elevadora o contaminar el solvente y las piezas. Sustituya la placa (si está en garantía, contacte a soporte) y cambie el solvente. No llene el Form Wash V2 con agua; si usa IPA de baja pureza, considere un solvente de mayor pureza. [oficial]",
    "causas": [
     "Agua en el balde",
     "IPA de baja pureza con contenido de agua"
    ],
    "guia": "cambiar-solvente",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Wash-2nd-Generation/"
   }
  },
  "foto": "HER-05"
 },
 {
  "id": "form-cure-no-funciona",
  "titulo": "Form Cure no funciona",
  "cat": "postproceso",
  "sintomas": [
   "Form Cure no enciende",
   "no calienta",
   "las luces no prenden",
   "el plato no gira",
   "ON FIRE"
  ],
  "cap": 29,
  "fuentes": [
   "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/",
   "https://formlabs.com/global/support/Display-and-or-Form-Cure-will-not-turn-on/",
   "https://formlabs.com/global/support/Device-on-fire-error-message-Form-Cure-V1/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué generación de Form Cure tiene?",
    "ayuda": "Consulte el registro institucional del equipo. La V2 tiene dos calentadores de 450 W y tres bancos de LED; sus mensajes son códigos numéricos («Error 202», etc.).",
    "op": [
     {
      "t": "Form Cure V1 (1.ª generación)",
      "go": "n1"
     },
     {
      "t": "Form Cure V2 (2.ª generación)",
      "go": "n2"
     }
    ]
   },
   "n1": {
    "q": "¿Qué ocurre con la Form Cure V1?",
    "op": [
     {
      "t": "No enciende o la pantalla no muestra nada",
      "go": "r1"
     },
     {
      "t": "Muestra el mensaje «ON FIRE»",
      "go": "s1"
     }
    ]
   },
   "r1": {
    "tipo": "escalar",
    "txt": "Compruebe si el LED verde de la fuente de alimentación está encendido; si no, pruebe otro tomacorriente. Si no enciende en ningún tomacorriente, sustituya la fuente (use solo la fuente oficial de Formlabs). Si la fuente funciona y el equipo sigue sin responder, la revisión de los LED de la placa base y del cable plano de la pantalla corresponde a un técnico autorizado; contacte a soporte. [oficial] [tecnico]",
    "causas": [
     "Fuente de alimentación averiada",
     "Cable plano de la pantalla suelto",
     "Pantalla o placa base averiadas"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Display-and-or-Form-Cure-will-not-turn-on/"
   },
   "s1": {
    "tipo": "stop",
    "txt": "Desconecte el equipo y déjelo enfriar. El mensaje aparece cuando el sensor detecta una temperatura irrealmente alta y detiene el ciclo; la causa documentada es un sensor de temperatura desconectado o roto. No vuelva a usar el equipo y escale a soporte autorizado: el sensor no es un repuesto sustituible en la V1 y reasentar su cable requiere abrir el equipo (técnico autorizado). Si hubiera humo o fuego real, aplique el plan de emergencia institucional. [oficial] [tecnico] [ACP]",
    "causas": [
     "Sensor de temperatura desconectado",
     "Sensor de temperatura roto"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Device-on-fire-error-message-Form-Cure-V1/"
   },
   "n2": {
    "q": "¿Qué ocurre con la Form Cure V2?",
    "op": [
     {
      "t": "«Error 1», «Error 2», «Error 3», «Error 100» a «Error 102», «Error 200» o «Error 201»",
      "go": "r2"
     },
     {
      "t": "«Error 202» o «Error 203» (sobretemperatura)",
      "go": "s2"
     },
     {
      "t": "«Error 204», «Error 205» o no calienta",
      "go": "r3"
     },
     {
      "t": "Las LED no encienden",
      "go": "r4"
     },
     {
      "t": "El plato giratorio no gira",
      "go": "r5"
     },
     {
      "t": "Se apaga sola",
      "go": "r6"
     },
     {
      "t": "Pantalla sin respuesta o con fallas",
      "go": "r7"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Siga los pasos generales: actualice el firmware, apague con el interruptor trasero al menos 30 segundos y vuelva a encender, reinstale manualmente el firmware si ya está actualizado o vuelva a la versión anterior si el problema empezó tras actualizar. Si persiste, contacte a soporte. [oficial]",
    "causas": [
     "Error puntual de firmware",
     "Falla de software",
     "Error del sensor de temperatura"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "s2": {
    "tipo": "stop",
    "txt": "El equipo se apagó para evitar daños por exceso de temperatura. Desconéctelo y déjelo enfriar por completo antes de volver a conectarlo. Para el «Error 202», compruebe que el ventilador funcione y que las entradas de aire, el ventilador y los disipadores de las LED no tengan polvo; reasentar los cables de las LED corresponde a un técnico autorizado. Si el error se repite, no siga usando el equipo y escale a soporte. [oficial] [tecnico]",
    "causas": [
     "Sobretemperatura en las LED o en la cámara",
     "Ventilador averiado",
     "Acumulación de polvo"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r3": {
    "tipo": "escalar",
    "txt": "Desconecte el equipo y déjelo enfriar por completo antes de reconectar. Si no alcanza o no mantiene la temperatura, revisar el fusible y los calentadores, y sustituirlos, corresponde a un técnico autorizado. Contacte a soporte. [oficial] [tecnico]",
    "causas": [
     "Fusible fundido",
     "Calentador desconectado o averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r4": {
    "tipo": "escalar",
    "txt": "Reasentar o sustituir los cables o los módulos LED corresponde a un técnico autorizado. Contacte a soporte con fotos de los tres módulos. [oficial] [tecnico]",
    "causas": [
     "Cable de módulo LED suelto",
     "Módulo LED averiado"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "Revise la cámara y retire cualquier objeto que bloquee el plato; no lo sobrecargue. Si sigue sin girar, la sustitución del motor del plato corresponde a un técnico autorizado. [oficial] [tecnico]",
    "causas": [
     "Objeto que bloquea el plato",
     "Plato sobrecargado",
     "Motor del plato averiado"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r6": {
    "tipo": "accion",
    "txt": "Conecte el equipo a otro tomacorriente, pruebe otro cable de alimentación y actualice o reinstale el firmware. La revisión del fusible corresponde a un técnico autorizado. Si persiste, contacte a soporte. [oficial] [tecnico]",
    "causas": [
     "Alimentación inestable",
     "Fusible dañado",
     "Firmware"
    ],
    "guia": null,
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r7": {
    "tipo": "escalar",
    "txt": "Apague con el interruptor trasero, espere al menos 30 segundos y vuelva a encender. Si la falla persiste (pantalla sin respuesta, invertida o con colores invertidos), contacte a soporte: puede ser necesario reemplazar el equipo. [oficial]",
    "causas": [
     "Falla de la pantalla",
     "Error de firmware"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   }
  },
  "foto": "HER-06"
 },
 {
  "id": "piezas-pegajosas",
  "titulo": "Piezas pegajosas",
  "cat": "postproceso",
  "sintomas": [
   "pieza pegajosa",
   "superficie cerosa",
   "tacto pegajoso",
   "residuo de resina",
   "pieza blanda"
  ],
  "cap": 17,
  "fuentes": [
   "https://formlabs.com/global/support/Washing-Prints/",
   "https://formlabs.com/global/support/Form-Wash-Time-Settings/",
   "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/",
   "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/",
   "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Con qué solvente lavó las piezas?",
    "op": [
     {
      "t": "IPA",
      "go": "n1"
     },
     {
      "t": "TPM o Formlabs Resin Washing Solution",
      "go": "r3"
     }
    ]
   },
   "n1": {
    "q": "¿La IPA tiene una concentración de resina alta (el anillo del hidrómetro calibrado sube por encima de las alas altas, alrededor del 10 %) o se usa para muchas resinas distintas?",
    "op": [
     {
      "t": "Sí",
      "go": "r1"
     },
     {
      "t": "No",
      "go": "n2"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Sustituya la IPA cuando la concentración de resina alcance el 10 % según el hidrómetro calibrado en IPA limpia. Vuelva a lavar las piezas de inmediato en IPA limpia, antes de que la resina residual se cure con la luz ambiental. Si lava varias resinas en un mismo balde, cambie el solvente con más frecuencia o use baldes separados. [oficial] Gestione la IPA usada según el procedimiento institucional; no la vierta al desagüe. [ACP]",
    "causas": [
     "IPA saturada de resina",
     "Balde compartido entre resinas"
    ],
    "guia": "cambiar-solvente",
    "ref": "https://formlabs.com/global/support/Isopropyl-Alcohol-IPA/"
   },
   "n2": {
    "q": "¿Se respetó el tiempo de lavado de la tabla oficial para esa resina y versión, incluido el segundo ciclo en solvente limpio cuando la tabla indica dos tiempos?",
    "op": [
     {
      "t": "Sí",
      "go": "n3"
     },
     {
      "t": "No",
      "go": "r2"
     }
    ]
   },
   "r2": {
    "tipo": "accion",
    "txt": "Lave según la tabla oficial de tiempos del Form Wash para ese material y versión, sin exceder los tiempos recomendados. Si la tabla indica dos tiempos, haga el segundo ciclo con solvente limpio. Añada 5 minutos si el baño tiene una concentración alta de resina. [oficial]",
    "causas": [
     "Tiempo de lavado insuficiente",
     "Falta del segundo ciclo de lavado"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Form-Wash-Time-Settings/"
   },
   "n3": {
    "q": "¿La pieza estaba completamente seca antes del poscurado?",
    "op": [
     {
      "t": "Sí",
      "go": "n4"
     },
     {
      "t": "No",
      "go": "r4"
     }
    ]
   },
   "r4": {
    "tipo": "accion",
    "txt": "Deje secar las piezas por completo, con tiempo y ventilación suficientes para que la IPA se evapore; puede usar aire comprimido limpio o un ventilador. Revise que no quede solvente en cavidades. Curar piezas con solvente puede impedir que alcancen su resistencia. [oficial] No use fuentes de calor domésticas para secar. [ACP]",
    "causas": [
     "Solvente residual en la pieza"
    ],
    "guia": "secar-piezas",
    "ref": "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
   },
   "n4": {
    "q": "¿Se poscuró con los ajustes oficiales del material y la versión en el Form Cure?",
    "op": [
     {
      "t": "Sí",
      "go": "r6"
     },
     {
      "t": "No",
      "go": "r5"
     }
    ]
   },
   "r5": {
    "tipo": "accion",
    "txt": "Poscure con el tiempo y la temperatura de la tabla oficial correspondiente a la generación de su Form Cure y a la versión del material; introduzca las piezas mientras el equipo precalienta. No use tiempos genéricos. [oficial]",
    "causas": [
     "Poscurado insuficiente o con ajustes de otro material"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
   },
   "r6": {
    "tipo": "escalar",
    "txt": "Si las piezas limpias y secas siguen pegajosas tras un curado correcto, en la Form Cure V2 revise las horas de uso de las LED en «Settings › System › Statistics» (LED Usage). Los módulos están clasificados para 660 horas, aunque la degradación suele ser gradual; su sustitución corresponde a un técnico autorizado. Contacte a soporte si no identifica la causa. [oficial] [tecnico]",
    "causas": [
     "Módulos LED degradados"
    ],
    "guia": "solicitar-soporte",
    "ref": "https://formlabs.com/global/support/Troubleshooting-the-Form-Cure-2nd-Generation/"
   },
   "r3": {
    "tipo": "accion",
    "txt": "El TPM y la Formlabs Resin Washing Solution no se evaporan con facilidad. Tras el primer lavado, deje escurrir bien las piezas y haga un segundo lavado con agua o IPA limpia para retirar el solvente; con TPM, la IPA ayuda a eliminar la textura cerosa y el agua da resultados distintos según la resina. Deje secar por completo antes de poscurar. [oficial]",
    "causas": [
     "Solvente poco volátil sin enjuagar",
     "Textura cerosa propia del TPM"
    ],
    "guia": "usar-form-wash",
    "ref": "https://formlabs.com/global/support/Washing-Prints/"
   }
  },
  "foto": "C17-02"
 },
 {
  "id": "curado-incorrecto",
  "titulo": "Curado incorrecto",
  "cat": "postproceso",
  "sintomas": [
   "pieza débil",
   "pieza agrietada",
   "pieza combada en el curado",
   "curado desigual",
   "cámara empañada"
  ],
  "cap": 19,
  "fuentes": [
   "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
   "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/",
   "https://formlabs.com/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/",
   "https://formlabs.com/global/support/Introduction-to-Post-Curing-Prints/"
  ],
  "nodos": {
   "inicio": {
    "q": "¿Qué síntoma presenta la pieza después del poscurado?",
    "op": [
     {
      "t": "Blanda, débil o pegajosa",
      "go": "n1"
     },
     {
      "t": "Agrietada",
      "go": "r2"
     },
     {
      "t": "Deformada o combada",
      "go": "n2"
     },
     {
      "t": "Zonas menos curadas a la sombra de soportes densos",
      "go": "r4"
     },
     {
      "t": "Empañamiento en las superficies internas del Form Cure",
      "go": "r5"
     }
    ]
   },
   "n1": {
    "q": "¿La pieza estaba limpia y totalmente seca antes del curado?",
    "op": [
     {
      "t": "Sí",
      "go": "r1b"
     },
     {
      "t": "No",
      "go": "r1"
     }
    ]
   },
   "r1": {
    "tipo": "accion",
    "txt": "Lave y seque por completo antes de curar. Curar piezas que contienen solvente y resina disuelta puede curar el solvente dentro de la pieza, impedir que se fortalezca y alterar sus propiedades. No opere el Form Cure con resina sin curar ni solventes sobre el plato. [oficial]",
    "causas": [
     "Solvente o resina residual en la pieza"
    ],
    "guia": "secar-piezas",
    "ref": "https://formlabs.com/global/support/Using-the-Form-Cure-2nd-Generation/"
   },
   "r1b": {
    "tipo": "accion",
    "txt": "Compruebe que seleccionó en el Form Cure el material y la versión correctos y que usó el tiempo y la temperatura de la tabla oficial para su generación de equipo; las tablas indican cuándo un sobrecurado no es aceptable. Si el problema persiste en una Form Cure V2, siga el árbol «Piezas pegajosas» para revisar las horas de uso de las LED. [oficial]",
    "causas": [
     "Ajustes de curado de otro material o versión",
     "LED degradadas"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Form-Cure-2nd-Generation-time-and-temperature-settings/"
   },
   "r2": {
    "tipo": "accion",
    "txt": "La pieza debe estar dentro del equipo mientras calienta: si se introduce después del precalentamiento, puede agrietarse. En piezas grandes o gruesas, prevea más tiempo para que el equipo alcance la temperatura objetivo. [oficial]",
    "causas": [
     "Pieza introducida después del precalentamiento",
     "Choque térmico en piezas gruesas"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   },
   "n2": {
    "q": "¿La pieza es pesada, larga o delgada y se curó sin soportes?",
    "op": [
     {
      "t": "Sí",
      "go": "r3"
     },
     {
      "t": "No",
      "go": "r3b"
     }
    ]
   },
   "r3": {
    "tipo": "accion",
    "txt": "Las piezas pesadas sin soporte suficiente se comban durante el curado, y las delgadas o mal soportadas pueden deformarse. Cure la mayoría de las piezas antes de retirar los soportes; coloque los objetos delgados y planos directamente sobre el plato. En la Form Cure, el plato mide 19,3 cm de diámetro y la altura máxima de pieza es 18,5 cm. [oficial]",
    "causas": [
     "Pieza sin soportes durante el curado",
     "Rasgos delgados sin soporte"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   },
   "r3b": {
    "tipo": "accion",
    "txt": "Una temperatura más alta acelera el poscurado, pero puede deformar algunos materiales según la geometría: use los ajustes recomendados para el material. Si la deformación ya estaba presente antes del curado, revise la orientación de impresión con el árbol «Problemas dimensionales». [oficial]",
    "causas": [
     "Temperatura de curado excesiva para la geometría",
     "Deformación originada en la impresión"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Introduction-to-Post-Curing-Prints/"
   },
   "r4": {
    "tipo": "accion",
    "txt": "Los soportes densos o gruesos pueden bloquear la luz. Retire los soportes necesarios para que la luz llegue a todas las superficies, pero déjelos siempre que sea posible para evitar deformaciones, y distribuya las piezas espaciadas sobre el plato. [oficial]",
    "causas": [
     "Soportes que bloquean la luz",
     "Piezas demasiado juntas"
    ],
    "guia": "usar-form-cure",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   },
   "r5": {
    "tipo": "accion",
    "txt": "El solvente que queda en las piezas se evapora y se condensa en las superficies internas, empañando las superficies reflectantes. Seque las piezas por completo antes de curarlas y limpie el equipo según el artículo oficial de mantenimiento del Form Cure. [oficial]",
    "causas": [
     "Piezas húmedas de solvente"
    ],
    "guia": "secar-piezas",
    "ref": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/"
   }
  },
  "foto": "C19-01"
 }
];
