/* Componentes de la Form 4. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.components = [
 {
  "id": "cubierta",
  "nombre": "Cubierta naranja",
  "en": "Cover (orange cover)",
  "vista": "exterior",
  "ubicacion": "Parte superior frontal de la impresora; se abre hacia arriba y gira sobre bisagras situadas en la parte trasera, bajo el panel posterior.",
  "funcion": "Protege la resina del tanque de la luz ambiente y la Release Texture del polvo. Lleva dos imanes de interbloqueo en su borde inferior: si se abre durante la impresión, la impresión se pausa por seguridad.",
  "precauciones": [
   "Mantenga la cubierta cerrada cuando no use la impresora para proteger la Release Texture del polvo [oficial]",
   "Tras un derrame que no pueda limpiar de inmediato, manténgala cerrada para que la luz ambiente no cure la resina [oficial]",
   "No intente anular el interbloqueo magnético [ACP]"
  ],
  "mantenimiento": [
   "Limpie la resina del interior y el exterior con toallas de papel humedecidas en agua y jabón [oficial]",
   "Compruebe que los dos imanes de interbloqueo sigan en el borde inferior [oficial]"
  ],
  "fallos": [
   "La impresora no inicializa porque un imán de interbloqueo se despegó; vuelva a pegarlo con adhesivo [oficial]",
   "Error 1.1.17: cubierta abierta durante la impresión [oficial]",
   "Si fallan las bisagras, la cubierta puede cerrarse de golpe o desalinearse; su sustitución es [tecnico]"
  ],
  "guias": [
   "encender",
   "derrame"
  ],
  "cap": 4,
  "fuente": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "estado": "oficial",
  "foto": "C04-11",
  "x": 19.3,
  "y": 35,
  "num": 8
 },
 {
  "id": "pantalla",
  "nombre": "Pantalla táctil",
  "en": "Printer touchscreen (touchscreen assembly)",
  "vista": "exterior",
  "ubicacion": "Cara frontal de la impresora, bajo la cubierta; el conjunto de la pantalla forma el frente del equipo entre los paneles laterales.",
  "funcion": "Medio principal para controlar la impresora: pantalla interactiva de 7 in y 1280 × 800 con la cola de trabajos, la configuración, las herramientas y los mensajes de error.",
  "precauciones": [
   "No toque la pantalla con guantes cubiertos de resina [ACP]",
   "Detrás del conjunto de la pantalla está la fuente de alimentación; no lo retire [tecnico]"
  ],
  "mantenimiento": [
   "Limpie la resina con un paño de microfibra humedecido con una pequeña cantidad de IPA [oficial]",
   "Retire la película protectora en el primer encendido [oficial]"
  ],
  "fallos": [
   "Pantalla que no responde: Formlabs propone el restablecimiento de fábrica con el botón trasero [oficial]",
   "Una pantalla rota o defectuosa puede impedir el uso normal; la sustitución del conjunto es [tecnico]"
  ],
  "guias": [
   "encender"
  ],
  "cap": 7,
  "fuente": "https://formlabs.com/global/support/Replacing-the-Form-4-touchscreen-assembly/",
  "estado": "oficial",
  "foto": "C03-01",
  "x": 70,
  "y": 73.3,
  "num": 5
 },
 {
  "id": "interruptor",
  "nombre": "Interruptor de encendido y botón de restablecimiento",
  "en": "Power switch / reset button",
  "vista": "posterior",
  "ubicacion": "Interruptor en la parte trasera izquierda, junto a la toma de alimentación y al filtro de malla. El botón de restablecimiento está sobre el puerto USB trasero.",
  "funcion": "El interruptor enciende (posición ON) y apaga (posición 0) la impresora; es el único control de alimentación documentado. El botón de restablecimiento solo restaura valores de fábrica cuando la pantalla no responde.",
  "precauciones": [
   "No se documenta botón de encendido frontal ni apagado por software [verificar]",
   "El restablecimiento de fábrica borra trabajos, configuración, redes y registros [oficial]"
  ],
  "mantenimiento": [
   "Revise que el interruptor no tenga resina; límpielo con hisopo y poca IPA si es necesario [oficial]"
  ],
  "fallos": [
   "Si se pulsa el botón de restablecimiento demasiado pronto, la impresora no arranca y la pantalla parpadea hasta reiniciarla [oficial]"
  ],
  "guias": [
   "encender",
   "apagar"
  ],
  "cap": 6,
  "fuente": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
  "estado": "oficial",
  "foto": "C04-14",
  "x": 87.3,
  "y": 27.4,
  "num": 11
 },
 {
  "id": "plataforma",
  "nombre": "Plataforma de impresión",
  "en": "Build platform",
  "vista": "exterior",
  "ubicacion": "Montada en el soporte del carro del eje Z, sobre el tanque de resina, dentro de la cubierta.",
  "funcion": "Superficie sobre la que se imprime cada pieza; desciende al tanque en cada capa. Existe la variante opcional Form 4 Flex Build Platform, cuya superficie se flexiona para liberar piezas.",
  "precauciones": [
   "Retírela antes que los demás consumibles para no gotear resina sobre la LPU [oficial]",
   "La Flex Build Platform no es compatible con Durable, Flexible 80A ni Elastic 50A [opcional]",
   "No apunte la superficie flexible hacia la cara al liberar piezas [opcional]"
  ],
  "mantenimiento": [
   "Antes de imprimir, verifique que esté limpia y seca [oficial]",
   "Limpie la resina de su superficie: la luz ambiente puede curarla y causar problemas de adherencia [oficial]"
  ],
  "fallos": [
   "Rayaduras profundas o rebabas pueden provocar detección de residuos (Error 1.1.6) [oficial]",
   "Error 1.6.14: no se detecta la plataforma [oficial]"
  ],
  "guias": [
   "instalar-plataforma",
   "retirar-plataforma",
   "limpiar-plataforma"
  ],
  "cap": 13,
  "fuente": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
  "estado": "oficial",
  "foto": "C13-01",
  "x": 58.8,
  "y": 28.2,
  "num": 2
 },
 {
  "id": "sujecion-plataforma",
  "nombre": "Sistema de sujeción de la plataforma",
  "en": "Build platform mount and latch (detection plunger)",
  "vista": "interior",
  "ubicacion": "Extremo del carro del eje Z; el émbolo de detección está en la esquina superior derecha del soporte y el interruptor de límite en U al otro lado del émbolo.",
  "funcion": "Fija la plataforma mediante un pestillo que se levanta para insertarla y se baja para asegurarla. El émbolo y el interruptor de límite detectan si hay una plataforma colocada.",
  "precauciones": [
   "Asegure siempre el pestillo antes de imprimir [oficial]",
   "No fuerce el émbolo con herramientas no indicadas por Formlabs [ACP]"
  ],
  "mantenimiento": [
   "Si el émbolo queda atascado, Formlabs ofrece una herramienta imprimible de recorte; el émbolo debe sobresalir 4–5 mm del soporte [oficial]"
  ],
  "fallos": [
   "Error 1.6.14: émbolo atascado o interruptor de límite dañado [oficial]"
  ],
  "guias": [
   "instalar-plataforma"
  ],
  "cap": 13,
  "fuente": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "estado": "oficial",
  "foto": "C04-08"
 },
 {
  "id": "brazo",
  "nombre": "Brazo o carro de la plataforma",
  "en": "Build platform carriage",
  "vista": "interior",
  "ubicacion": "Pieza móvil unida a la torre del eje Z que sostiene el soporte de la plataforma.",
  "funcion": "Desplaza verticalmente la plataforma, accionado por el motor y el husillo del eje Z. Formlabs usa el término «carriage» (carro); «brazo de impresión» no es un término oficial.",
  "precauciones": [
   "Partes móviles con riesgo de aplastamiento: no introduzca las manos con la impresora en movimiento [oficial]"
  ],
  "mantenimiento": [
   "Mantenga el conjunto limpio de resina para que la plataforma se mueva con suavidad y precisión [oficial]"
  ],
  "fallos": [
   "Movimiento anómalo de la plataforma por resina en el husillo; consulte el eje Z [oficial]"
  ],
  "guias": [
   "limpiar-husillo-z"
  ],
  "cap": 28,
  "fuente": "https://formlabs.com/global/support/Cleaning-after-a-resin-spill-Form-4-generation/",
  "estado": "oficial",
  "foto": "C13-08",
  "x": 47,
  "y": 14
 },
 {
  "id": "eje-z",
  "nombre": "Eje Z (torre, motor y husillo)",
  "en": "Z-axis assembly (Z-tower, Z-motor, lead screw)",
  "vista": "interior",
  "ubicacion": "Torre vertical en la parte trasera del interior; la cámara está a su izquierda. El motor está en la base de la torre, junto al colector de goteo.",
  "funcion": "Contiene el motor y el husillo con tuerca antijuego que mueven el carro de la plataforma. Un interruptor de límite indica la posición del motor.",
  "precauciones": [
   "Desconecte y apague antes de manipular el husillo: riesgo de aplastamiento y atrapamiento [oficial]",
   "No lubrique salvo con el procedimiento y la grasa indicados por Formlabs [oficial]"
  ],
  "mantenimiento": [
   "Limpie y lubrique el husillo según el artículo oficial (herramienta de limpieza de rosca) [oficial]",
   "Si se limpió con IPA, lubricar con Rheolube 362HB antes de imprimir [oficial]"
  ],
  "fallos": [
   "Residuo negro en la grasa por degradación de la tuerca antijuego [oficial]",
   "Resina filtrada al motor o rodamientos: fotografíe y contacte a Formlabs Support [oficial]"
  ],
  "guias": [
   "limpiar-husillo-z"
  ],
  "cap": 28,
  "fuente": "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
  "estado": "oficial",
  "foto": "C04-09",
  "x": 41,
  "y": 36
 },
 {
  "id": "guia-movimiento",
  "nombre": "Guía y mecanismo de movimiento",
  "en": "No documentado (linear guide)",
  "vista": "interior",
  "ubicacion": "No documentada en las fuentes descargadas.",
  "funcion": "Las fuentes solo describen el husillo, el motor Z, la tuerca antijuego, los rodamientos y el conjunto de accionamiento del mezclador; no nombran una guía lineal ni su ubicación. Confirme con Formlabs antes de colocar un punto en el mapa.",
  "precauciones": [
   "No lubrique ni ajuste guías: Formlabs solo documenta la lubricación del husillo [oficial]"
  ],
  "mantenimiento": [
   "Sin procedimiento oficial documentado [verificar]"
  ],
  "fallos": [
   "Sin información en las fuentes [verificar]"
  ],
  "guias": [],
  "cap": 28,
  "fuente": "https://formlabs.com/global/support/Cleaning-and-lubricating-the-Z-axis-lead-screw-Form-4-generation/",
  "estado": "verificar",
  "foto": "C04-09"
 },
 {
  "id": "tanque",
  "nombre": "Tanque de resina",
  "en": "Resin tank (Flexible Film Resin Tank)",
  "vista": "tanque",
  "ubicacion": "Centro de la impresora, plano entre los dos pestillos azules (tank latches), sobre la LPU, con el pico vertedor hacia atrás.",
  "funcion": "Contenedor principal de la resina dosificada desde el cartucho. Tiene asas laterales, pico vertedor, tapa y una ranura a la izquierda que desvía los derrames fuera de la impresora. La impresora lo identifica por RFID.",
  "precauciones": [
   "Sujételo por las asas y con guantes [oficial]",
   "No use herramientas metálicas en el tanque [oficial]",
   "No lo apoye sobre otros objetos: puede dañarse la película [oficial]"
  ],
  "mantenimiento": [
   "Inspeccione residuos antes de cada impresión con el raspador de plástico [oficial]",
   "Retire residuos con la hoja de limpieza (Maintenance › Print cleaning sheet) [oficial]",
   "Guárdelo con su tapa [oficial]"
  ],
  "fallos": [
   "Error 1.6.12: tanque no bloqueado [oficial]",
   "Error 1.6.10: tanque con resina distinta a la del trabajo [oficial]",
   "Error 1.6.11: tanque que superó su vida útil recomendada [oficial]",
   "Marco agrietado por impacto [oficial]"
  ],
  "guias": [
   "instalar-tanque",
   "retirar-tanque",
   "inspeccionar-tanque",
   "limpiar-tanque",
   "sustituir-tanque"
  ],
  "cap": 11,
  "fuente": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
  "estado": "oficial",
  "foto": "C04-03",
  "x": 81,
  "y": 56
 },
 {
  "id": "pelicula",
  "nombre": "Película del tanque",
  "en": "Tank film (composite flexible film)",
  "vista": "tanque",
  "ubicacion": "Fondo del tanque de resina, en contacto con la Release Texture de la LPU.",
  "funcion": "Película compuesta y flexible de dos capas a través de la cual pasa la luz que cura cada capa.",
  "precauciones": [
   "Nunca use espátulas ni herramientas metálicas sobre la película [oficial]",
   "Limpie la película solo con IPA limpio y PEC*PAD o paños sin pelusa [oficial]"
  ],
  "mantenimiento": [
   "Mantenga limpias la cara superior y la inferior de la película [oficial]",
   "Inspeccione bajo las bandas de desgaste en el borde de la película [oficial]"
  ],
  "fallos": [
   "Gubias o perforaciones: desechar y reemplazar el tanque de inmediato [oficial]",
   "Rayaduras por limpiar con materiales no indicados [oficial]",
   "Cavitación: puntos o copos de unos 1 mm por imprimir repetidamente detalles pequeños en la misma zona [oficial]",
   "Marcas del mezclador si hay residuos que elevan la película [oficial]"
  ],
  "guias": [
   "inspeccionar-tanque",
   "identificar-tanque-danado"
  ],
  "cap": 11,
  "fuente": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
  "estado": "oficial",
  "foto": "C11-03",
  "x": 44,
  "y": 45
 },
 {
  "id": "bandas-desgaste",
  "nombre": "Bandas de desgaste",
  "en": "Wear strips",
  "vista": "tanque",
  "ubicacion": "Dos bandas montadas a lo largo de los bordes del tanque, por encima de la película, sujetas en postes de montaje.",
  "funcion": "Protegen la película del contacto con el mezclador, que se desliza sobre ellas.",
  "precauciones": [
   "Retirar una hoja de limpieza puede desprender una o ambas bandas; vuelva a colocarlas [oficial]"
  ],
  "mantenimiento": [
   "Retírelas, límpielas con IPA y paño sin pelusa, déjelas secar y reinstálelas asegurando todos los puntos de montaje [oficial]",
   "Compruebe que el mezclador se mueva libremente sobre ellas [oficial]"
  ],
  "fallos": [
   "Rayas en la película si faltan o están mal instaladas [oficial]",
   "Residuos atrapados bajo las bandas [oficial]"
  ],
  "guias": [
   "limpiar-tanque"
  ],
  "cap": 11,
  "fuente": "https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/",
  "estado": "oficial",
  "foto": "C04-04",
  "x": 56,
  "y": 31
 },
 {
  "id": "mezclador",
  "nombre": "Mezclador",
  "en": "Mixer (mixer body and mixer arm)",
  "vista": "tanque",
  "ubicacion": "Dentro del tanque (cuerpo), unido a la impresora por el brazo, que se fija en el soporte del mezclador.",
  "funcion": "Mezcla la resina de forma uniforme, ayuda a distribuir la temperatura y detecta residuos o impresiones caídas; puede pausar la impresión ante una falla.",
  "precauciones": [
   "Use un mezclador por tanque [oficial]",
   "Si lo cambia de material, lávelo antes 5–10 minutos con solvente limpio [oficial]"
  ],
  "mantenimiento": [
   "Al cambiar de resina, límpielo con IPA o TPM y déjelo secar por completo [oficial]",
   "Si el brazo y el cuerpo se separan, reensámblelos según el artículo oficial [oficial]"
  ],
  "fallos": [
   "Error 1.1.6: el mezclador detectó residuos [oficial]",
   "Brazo no asentado en el cuerpo [oficial]"
  ],
  "guias": [
   "instalar-mezclador",
   "retirar-mezclador",
   "limpiar-mezclador",
   "diagnosticar-mezclador"
  ],
  "cap": 12,
  "fuente": "https://formlabs.com/global/support/Reassembling-the-Form-4-generation-mixer/",
  "estado": "oficial",
  "foto": "C04-05",
  "x": 39,
  "y": 70
 },
 {
  "id": "base-mezclador",
  "nombre": "Base (soporte) del mezclador",
  "en": "Mixer mount and latch (mixer drive assembly)",
  "vista": "interior",
  "ubicacion": "Junto al tanque, dentro de la cubierta; el conjunto de accionamiento es interno.",
  "funcion": "Recibe el brazo del mezclador y lo bloquea con un pestillo; el conjunto de accionamiento (mixer drive assembly) mueve el mezclador a lo largo del tanque.",
  "precauciones": [
   "Abra el pestillo antes de insertar el mezclador y ciérrelo después [oficial]",
   "Un mezclador sin bloquear anula la detección de residuos [oficial]"
  ],
  "mantenimiento": [
   "Mantenga limpio el borde del tanque por el que se desliza el mezclador [oficial]"
  ],
  "fallos": [
   "Cambios de resistencia al mover el mezclador a mano (impresora apagada): puede requerir sustituir el conjunto de accionamiento [tecnico]"
  ],
  "guias": [
   "instalar-mezclador"
  ],
  "cap": 12,
  "fuente": "https://formlabs.com/global/support/Setting-up-your-Form-4-generation-printer/",
  "estado": "oficial",
  "foto": "G-diagnosticar-mezclador-10"
 },
 {
  "id": "cartucho",
  "nombre": "Cartucho de resina",
  "en": "Resin cartridge (Resin Cartridge V2)",
  "vista": "exterior",
  "ubicacion": "Ranura de la parte trasera superior; el cartucho queda a ras de la parte superior de la impresora.",
  "funcion": "Almacena la resina que se dosifica al tanque. Tiene tapa de ventilación (vent cap), válvula de mordida y chip de identificación en su parte inferior.",
  "precauciones": [
   "Agítelo antes de insertarlo [oficial]",
   "Abra la tapa de ventilación antes de imprimir y ciérrela para almacenarlo [oficial]",
   "Retírelo antes que el tanque para que los goteos caigan en el pico del tanque [oficial]"
  ],
  "mantenimiento": [
   "Inspeccione fugas alrededor de la falda y de la válvula [oficial]",
   "Limpie el chip con un hisopo y IPA limpio si se contamina [oficial]",
   "Almacénelo vertical, sin luz solar directa, en lugar ventilado [oficial]"
  ],
  "fallos": [
   "Error 1.6.2: cartucho ausente [oficial]",
   "Llenado prolongado sin dosificar: tapa de ventilación cerrada o válvula sellada [oficial]"
  ],
  "guias": [
   "instalar-cartucho",
   "cambiar-resina"
  ],
  "cap": 10,
  "fuente": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
  "estado": "oficial",
  "foto": "HER-01",
  "x": 43.2,
  "y": 10.8,
  "num": 1
 },
 {
  "id": "valvula-cartucho",
  "nombre": "Válvula del cartucho",
  "en": "Bite valve",
  "vista": "posterior",
  "ubicacion": "Parte inferior del cartucho de resina, junto al chip de identificación; puede llevar una cubierta naranja de protección.",
  "funcion": "Válvula de goma que controla la salida de resina: el brazo dosificador la aprieta cuando hay que llenar el tanque.",
  "precauciones": [
   "No la retire ni la pinche con objetos afilados: el flujo continuo de resina causaría daños graves no cubiertos por la garantía [oficial]",
   "Si está dañada, floja o falta, deje de usar el cartucho [oficial]"
  ],
  "mantenimiento": [
   "Inspecciónela antes de usar el cartucho [oficial]",
   "Si está sellada por resina curada, ábrala presionando con la esquina redondeada de una espátula de plástico [oficial]"
  ],
  "fallos": [
   "Válvula dañada que dosifica en exceso y puede desbordar el tanque [oficial]",
   "Hinchazón de la válvula con resinas Tough recientes que ralentiza la dosificación [oficial]"
  ],
  "guias": [
   "instalar-cartucho"
  ],
  "cap": 10,
  "fuente": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
  "estado": "oficial",
  "foto": "C04-07"
 },
 {
  "id": "suministro-resina",
  "nombre": "Sistema de suministro de resina",
  "en": "Resin dispensing system (High-Speed Automatic Resin Handling)",
  "vista": "posterior",
  "ubicacion": "Bajo la ranura del cartucho: piso del cartucho (cartridge floor) con motor dosificador y celda de carga; colector de goteo (drip catcher) en la base de la torre.",
  "funcion": "Dosifica automáticamente la resina del cartucho al tanque apretando la válvula de mordida. El Resin Pumping System es un accesorio opcional con bomba que se inserta en la ranura del cartucho.",
  "precauciones": [
   "El cartucho debe quedar suelto en su ranura para medir bien la resina [oficial]",
   "Enrute el tubo del Resin Pumping System sin interferir con la cubierta ni partes móviles [opcional]"
  ],
  "mantenimiento": [
   "Inspeccione el colector de goteo con linterna y retire la resina acumulada con jeringa [oficial]"
  ],
  "fallos": [
   "Errores del grupo 9 (dosificador) y del grupo 20 (Resin Pumping System) [oficial]"
  ],
  "guias": [
   "instalar-cartucho",
   "derrame"
  ],
  "cap": 10,
  "fuente": "https://formlabs.com/global/support/Resin-cartridge-maintenance-and-storage/",
  "estado": "oficial",
  "foto": "C04-07"
 },
 {
  "id": "sensor-nivel",
  "nombre": "Sensores de nivel de resina",
  "en": "Ultrasonic Resin Level Sense (LevelSense board) / Resin Cartridge Load Cell",
  "vista": "interior",
  "ubicacion": "LevelSense: junto a la cámara, apuntando hacia la esquina trasera izquierda del tanque. Celda de carga: en el piso del cartucho.",
  "funcion": "El sensor ultrasónico controla el nivel de resina en el tanque; la celda de carga mide el nivel exacto de resina en el cartucho.",
  "precauciones": [
   "No obstruya el sensor ni el espacio entre el sensor y el tanque [oficial]"
  ],
  "mantenimiento": [
   "Si tiene gotas de resina, límpielo con un paño sin pelusa humedecido con IPA (puede necesitar un espejo para verlo) [oficial]",
   "Recalibre el sensor de nivel o la celda de carga cuando lo indique el diagnóstico [oficial]"
  ],
  "fallos": [
   "Error 1.9.4: no se pudo medir el nivel de resina [oficial]",
   "Errores 1.1.4 y 1.1.5: fallo de la placa LevelSense [oficial]",
   "Error 1.9.5: tanque sobrellenado [oficial]"
  ],
  "guias": [],
  "cap": 24,
  "fuente": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "estado": "oficial",
  "foto": "C04-10"
 },
 {
  "id": "sensor-identificacion",
  "nombre": "Sensores de identificación",
  "en": "Resin tank RFID board / Resin cartridge RFID board / cartridge ID chip",
  "vista": "interior",
  "ubicacion": "Placas RFID del tanque y del cartucho dentro de la impresora (ubicación exacta no descrita); el chip de identificación está en la parte inferior del cartucho, junto a la válvula.",
  "funcion": "Identifican el cartucho y el tanque y su material, para comprobar que coincidan con el trabajo de impresión.",
  "precauciones": [
   "Proteja el chip del cartucho de resina y daños [oficial]"
  ],
  "mantenimiento": [
   "Limpie el chip del cartucho frotando sus dos contactos plateados con un hisopo y IPA limpio; déjelo secar [oficial]"
  ],
  "fallos": [
   "Error 1.6.9: tanque ausente (placa RFID del tanque) [oficial]",
   "Cartucho no detectado por chip contaminado [oficial]",
   "Reasentar o sustituir placas RFID es [tecnico]"
  ],
  "guias": [
   "instalar-cartucho"
  ],
  "cap": 4,
  "fuente": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "estado": "oficial",
  "foto": "C09-04"
 },
 {
  "id": "sensor-fuerza",
  "nombre": "Sensor de fuerza",
  "en": "Z-Axis Force Sensor",
  "vista": "interior",
  "ubicacion": "No documentada en las fuentes descargadas.",
  "funcion": "Su existencia es oficial: controla y minimiza las fuerzas de impresión y optimiza calidad y velocidad según la geometría y el material. Las fuentes no indican dónde está montado, por lo que no puede situarse en el mapa sin confirmación.",
  "precauciones": [
   "No intente localizarlo desmontando el equipo [tecnico]"
  ],
  "mantenimiento": [
   "Sin procedimiento de usuario documentado [verificar]"
  ],
  "fallos": [
   "Sin códigos de error específicos identificados en las fuentes [verificar]"
  ],
  "guias": [],
  "cap": 4,
  "fuente": "https://formlabs.com/3d-printers/resin/tech-specs/",
  "estado": "verificar",
  "foto": "ILU-19"
 },
 {
  "id": "sensor-temperatura",
  "nombre": "Sensor de temperatura y calentadores de la resina",
  "en": "Resin temperature sensor (IR) / tank heaters",
  "vista": "lpu",
  "ubicacion": "Sensor infrarrojo montado bajo la LPU; los calentadores del tanque forman parte de la LPU, en su marco.",
  "funcion": "Calientan la resina por conducción a 25–45 °C según el material y miden su temperatura por infrarrojos.",
  "precauciones": [
   "Mantenga el ambiente entre 18 y 28 °C [oficial]"
  ],
  "mantenimiento": [
   "Mantenga limpios el filtro de malla trasero y el filtro del ventilador de la LPU para evitar sobrecalentamiento [oficial]"
  ],
  "fallos": [
   "Error 1.3.1: la resina no alcanzó la temperatura [oficial]",
   "Error 1.3.3: resina sobrecalentada [oficial]",
   "Errores 1.3.6 y 1.3.7: no se pudo medir la temperatura de la resina [oficial]"
  ],
  "guias": [
   "limpiar-filtro-malla"
  ],
  "cap": 4,
  "fuente": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "estado": "oficial",
  "foto": "C01-04"
 },
 {
  "id": "sensor-nivelacion",
  "nombre": "Sensor de nivelación (acelerómetro)",
  "en": "Printer Leveling Sensor (accelerometer)",
  "vista": "interior",
  "ubicacion": "Interno; su ubicación exacta no se describe en las fuentes.",
  "funcion": "Comprueba que la impresora esté nivelada para dosificar la cantidad correcta de resina.",
  "precauciones": [
   "No mueva la impresora durante la calibración del acelerómetro [oficial]"
  ],
  "mantenimiento": [
   "Recalibre en Settings › Tools › Calibration › Accelerometer con un nivel de burbuja si pide nivelación estando nivelada [oficial]"
  ],
  "fallos": [
   "Error 1.4.1: impresora desnivelada [oficial]",
   "Errores 1.4.2 y 1.4.3: acelerómetro no conectado [oficial]"
  ],
  "guias": [
   "instalar-impresora"
  ],
  "cap": 5,
  "fuente": "https://formlabs.com/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/",
  "estado": "oficial",
  "foto": "C05-05"
 },
 {
  "id": "camara",
  "nombre": "Cámara integrada",
  "en": "Camera",
  "vista": "exterior",
  "ubicacion": "A la izquierda de la torre del eje Z, apuntando a la plataforma y al tanque.",
  "funcion": "Cámara de 5 MP (2592 × 1944) para fotos al final de cada impresión, timelapses e instantáneas remotas vía Dashboard. Puede deshabilitarse, cubrirse o retirarse.",
  "precauciones": [
   "Las funciones remotas y la analítica envían imágenes fuera de la red: no las active sin autorización [ACP]"
  ],
  "mantenimiento": [
   "Desactívela en Settings › Configuration › Camera si la política institucional lo exige [oficial]"
  ],
  "fallos": [
   "Error 1.12.2: cámara no conectada (ignórelo si se retiró a propósito) [oficial]",
   "Error 1.12.3: falló la captura de foto [oficial]"
  ],
  "guias": [],
  "cap": 8,
  "fuente": "https://formlabs.com/global/support/Adjusting-the-camera-privacy-settings-Form-4-generation/",
  "estado": "oficial",
  "foto": "C08-06",
  "x": 29.8,
  "y": 50.7,
  "num": 7
 },
 {
  "id": "lpu",
  "nombre": "Unidad de procesamiento de luz (LPU)",
  "en": "Light Processing Unit 4 (LPU 4)",
  "vista": "lpu",
  "ubicacion": "Bajo el tanque de resina, sobre la cavidad óptica, fijada con ocho tornillos cautivos.",
  "funcion": "Contiene el panel LCD que enmascara la luz de la Backlight Unit para formar cada capa, además de calentadores y sensores.",
  "precauciones": [
   "Retire la plataforma antes que el tanque para no gotear resina sobre la LPU [oficial]",
   "No mire directamente la luz UV en la prueba de óptica [oficial]"
  ],
  "mantenimiento": [
   "Pruebe con Settings › Tools › Inspect optics [oficial]",
   "La limpieza del polvo bajo la LPU exige retirarla [tecnico]"
  ],
  "fallos": [
   "Puntos brillantes o zonas oscuras en la prueba: píxeles o zonas fallidas [oficial]",
   "Errores 1.10.1 y 1.10.4: LPU no conectada [oficial]",
   "Error 1.10.8: LPU que superó su vida útil [oficial]",
   "La sustitución de la LPU es [tecnico]"
  ],
  "guias": [
   "limpiar-release-texture"
  ],
  "cap": 27,
  "fuente": "https://formlabs.com/global/support/Replacing-the-Form-4-Light-Processing-Unit/",
  "estado": "oficial",
  "foto": "C01-04",
  "x": 73,
  "y": 70
 },
 {
  "id": "release-texture",
  "nombre": "Release Texture",
  "en": "Release Texture",
  "vista": "lpu",
  "ubicacion": "Superficie superior de la LPU, en contacto con la película del tanque.",
  "funcion": "Superficie texturizada con recubrimiento antirreflectante que evita la succión entre la película y la LPU y reduce las fuerzas de despegue entre capas.",
  "precauciones": [
   "Límpiela solo con IPA al 90 % o más no reciclado: otros limpiadores pueden degradar el recubrimiento [oficial]",
   "No use herramientas afiladas; para resina curada use el raspador de plástico [oficial]",
   "No la toque con la mano ni presione el paño [oficial]"
  ],
  "mantenimiento": [
   "Inspeccione con luz rasante con la impresora apagada (interruptor en 0) [oficial]",
   "Arrastre lentamente un paño no abrasivo empapado en IPA (20–30 segundos por pasada) [oficial]",
   "Compruebe la limpieza imprimiendo una hoja de limpieza y buscando agujeros [oficial]"
  ],
  "fallos": [
   "Contaminación que difumina la luz y causa defectos [oficial]",
   "Daño de textura por residuos aplastados por la plataforma: fotografíe y contacte a Formlabs Support [oficial]",
   "Hoyuelos en superficies paralelas a la plataforma [oficial]"
  ],
  "guias": [
   "limpiar-release-texture",
   "imprimir-lamina-limpieza"
  ],
  "cap": 27,
  "fuente": "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
  "estado": "oficial",
  "foto": "C01-05",
  "x": 45,
  "y": 30
 },
 {
  "id": "backlight",
  "nombre": "Unidad de retroiluminación",
  "en": "Backlight Unit (BLU)",
  "vista": "lpu",
  "ubicacion": "En la parte inferior de la cavidad óptica, bajo el panel difusor y la LPU; se accede apoyando la impresora sobre su parte trasera.",
  "funcion": "Matriz de 60 LED de 405 nm con lentes plano-convexas y refrigeración por aire que produce y enfoca la luz de curado. Entre ella y la LPU hay un panel difusor que uniformiza la luz.",
  "precauciones": [
   "No mire directamente la luz UV [oficial]",
   "No toque las lentes expuestas [oficial]"
  ],
  "mantenimiento": [
   "Pruebe con Settings › Tools › Inspect optics › Backlight only; la luz amarillenta es normal [oficial]"
  ],
  "fallos": [
   "Zonas oscuras aisladas: LED fallidos [oficial]",
   "Bandas oscuras grandes o sin luz: posible problema de la fuente de alimentación [oficial]",
   "Error 1.1.33: fallo del ventilador de la Backlight Unit [oficial]",
   "La sustitución es [tecnico]"
  ],
  "guias": [],
  "cap": 27,
  "fuente": "https://formlabs.com/global/support/Replacing-the-Form-4-Backlight-Unit/",
  "estado": "oficial",
  "foto": "C01-03"
 },
 {
  "id": "ventiladores",
  "nombre": "Ventiladores y filtros de aire",
  "en": "LPU cooling fan, Backlight Unit fan, PSU fan / LPU fan filter / rear mesh filter",
  "vista": "posterior",
  "ubicacion": "Filtro de malla trasero junto al interruptor (entrada de aire de la LPU); filtro del ventilador de la LPU detrás del panel izquierdo; rejilla de ventilador en la base de la impresora.",
  "funcion": "Refrigeran la LPU, la Backlight Unit y la fuente de alimentación; los filtros evitan que el polvo contamine el sistema óptico.",
  "precauciones": [
   "No continúe usando la impresora con un ventilador averiado: puede dañar la LPU, la Backlight Unit o la fuente [oficial]",
   "Mantenga despejadas la parte trasera y la rejilla inferior [oficial]"
  ],
  "mantenimiento": [
   "Retire el filtro de malla trasero (magnético) y aspírelo; sustitúyalo si no queda limpio [oficial]",
   "El filtro del ventilador de la LPU se aspira o sustituye retirando el panel izquierdo [tecnico]"
  ],
  "fallos": [
   "Error 1.1.32: ventilador de la LPU [oficial]",
   "Error 1.1.33: ventilador de la Backlight Unit [oficial]",
   "Error 1.1.34: ventilador de la fuente [oficial]",
   "Resina sobrecalentada por filtros sucios (Error 1.3.3) [oficial]"
  ],
  "guias": [
   "limpiar-filtro-malla"
  ],
  "cap": 24,
  "fuente": "https://formlabs.com/global/support/Cleaning-the-rear-mesh-filter-Form-4-generation/",
  "estado": "oficial",
  "foto": "C04-12",
  "x": 58.6,
  "y": 68.3,
  "num": 13
 },
 {
  "id": "puertos",
  "nombre": "Puertos traseros",
  "en": "Rear ports (USB-C, Ethernet, power port, optional fume exhaust port)",
  "vista": "posterior",
  "ubicacion": "Panel trasero de la impresora.",
  "funcion": "USB-C 2.0 para conexión directa con PreForm, Ethernet RJ-45 de 1000 Mbit, toma de alimentación y puerto opcional de extracción de humos (tapón removible al que se conecta el VOC Extractor).",
  "precauciones": [
   "Mantenga los puertos libres de resina [oficial]",
   "No conecte a la red sin autorización de seguridad informática [ACP]"
  ],
  "mantenimiento": [
   "Si hay resina, limpie los contactos con hisopo y poca IPA y déjelos secar antes de conectar [oficial]"
  ],
  "fallos": [
   "Fallos de conexión USB-C a USB-C: pruebe un cable USB-C a USB-A [oficial]",
   "Puerto contaminado con resina que impide la conexión [oficial]"
  ],
  "guias": [
   "conectar-preform"
  ],
  "cap": 8,
  "fuente": "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
  "estado": "oficial",
  "foto": "C03-02",
  "x": 16.7,
  "y": 84,
  "num": 14
 },
 {
  "id": "alimentacion",
  "nombre": "Alimentación eléctrica",
  "en": "Power port / power cable / power supply (PSU)",
  "vista": "posterior",
  "ubicacion": "Toma de alimentación en la parte trasera; fuente de alimentación interna detrás del conjunto de la pantalla táctil.",
  "funcion": "Alimenta la impresora: 100–240 V CA, 4,8 A máx., 50/60 Hz, 480 W pico (150–250 W en uso normal).",
  "precauciones": [
   "No opere con cable o enchufe dañado [oficial]",
   "Desconecte y espere cinco minutos antes de mantenimiento [oficial]",
   "Un corte durante la impresión hace fallar el trabajo; se recomienda un SAI (UPS) [oficial]"
  ],
  "mantenimiento": [
   "Revise que la toma trasera no tenga resina [oficial]"
  ],
  "fallos": [
   "Error 1.226.5: reinicio durante la impresión por problema eléctrico [oficial]",
   "Error 1.1.40: tensión menor que la esperada [oficial]",
   "La sustitución de la fuente es [tecnico]"
  ],
  "guias": [
   "encender",
   "apagar"
  ],
  "cap": 6,
  "fuente": "https://formlabs.com/global/support/Replacing-the-Form-4-power-supply/",
  "estado": "oficial",
  "foto": "C05-04",
  "x": 88.7,
  "y": 53.6,
  "num": 12
 },
 {
  "id": "red",
  "nombre": "Conexiones de red",
  "en": "Wi-Fi (antenna on SOM) / Ethernet / motherboard",
  "vista": "posterior",
  "ubicacion": "Puerto Ethernet en la parte trasera; Wi-Fi interno con cable de antena conectado al SOM, sobre la placa base detrás del panel derecho.",
  "funcion": "Wi-Fi 2,4/5 GHz (802.11 b/g/n/ac, WPA/WPA2) y Ethernet 1000 Mbit para enviar trabajos desde PreForm en la red local y, si se autoriza, conectar con Dashboard. El Wi-Fi puede deshabilitarse por hardware con un puente en el conector Wi-Fi OFF.",
  "precauciones": [
   "No habilite Wi-Fi, nube ni acceso remoto sin autorización de seguridad informática [ACP]",
   "No publique IP, MAC ni nombres de red [ACP]",
   "El cable de antena Wi-Fi es muy frágil [tecnico]"
  ],
  "mantenimiento": [
   "Para olvidar una red: Settings › Connectivity › Wi-Fi › Forget Network [oficial]"
  ],
  "fallos": [
   "Error 1.225.1: error al conectar con la red Wi-Fi [oficial]",
   "Fallos persistentes pueden requerir reasentar o sustituir el SOM o la placa base [tecnico]"
  ],
  "guias": [
   "conectar-wifi",
   "conectar-preform"
  ],
  "cap": 8,
  "fuente": "https://formlabs.com/global/support/Disabling-Wi-Fi-hardware-Form-4-generation/",
  "estado": "oficial",
  "foto": "C08-02",
  "x": 22,
  "y": 90
 },
 {
  "id": "portaherramientas",
  "nombre": "Portaherramientas",
  "en": "Tool caddy",
  "vista": "exterior",
  "ubicacion": "En la impresora (elemento 9 de la imagen oficial de componentes); ubicación física exacta por confirmar en el equipo.",
  "funcion": "Guarda las calzas de paralelismo y las llaves hexagonales incluidas, entre ellas el destornillador hexagonal de 2,5 mm usado en las guías de reparación.",
  "precauciones": [
   "Las herramientas del portaherramientas para reparaciones con paneles retirados son de uso [tecnico]"
  ],
  "mantenimiento": [
   "Verifique periódicamente que estén todas las herramientas incluidas [ACP]"
  ],
  "fallos": [
   "Sin fallos documentados [verificar]"
  ],
  "guias": [
   "ajustar-paralelismo"
  ],
  "cap": 33,
  "fuente": "https://formlabs.com/global/support/Quick-Start-Guide-Form-4/",
  "estado": "verificar",
  "foto": "C01-01",
  "x": 26.8,
  "y": 20,
  "num": 9
 },
 {
  "id": "altavoz",
  "nombre": "Altavoz de alertas",
  "en": "Speaker for audio alerts",
  "vista": "interior",
  "ubicacion": "No documentada en las fuentes descargadas.",
  "funcion": "Las especificaciones oficiales mencionan un altavoz para alertas sonoras (por ejemplo, el aviso al detectar un cartucho), pero no su ubicación.",
  "precauciones": [
   "Sin precauciones específicas documentadas [verificar]"
  ],
  "mantenimiento": [
   "Sin mantenimiento documentado [verificar]"
  ],
  "fallos": [
   "Sin fallos documentados [verificar]"
  ],
  "guias": [],
  "cap": 7,
  "fuente": "https://formlabs.com/3d-printers/resin/tech-specs/",
  "estado": "verificar",
  "foto": "ILU-20"
 }
];
FL4.componentViews = [
 {
  "oficial": true,
  "id": "exterior",
  "t": "Vista general (numeración oficial)",
  "foto": "C01-01",
  "nota": "Imagen oficial de la Quick Start Guide de la Form 4. Números: 1 cartucho de resina, 2 plataforma, 3 tanque, 4 mezclador, 5 pantalla táctil, 6 pestillos del tanque, 7 cámara, 8 cubierta, 9 portaherramientas."
 },
 {
  "id": "interior",
  "t": "Interior (fotografía)",
  "foto": "C02-05",
  "nota": "Fotografía oficial de la Form 4 con la cubierta cerrada, sin tanque ni plataforma instalados. Puntos aproximados."
 },
 {
  "id": "tanque",
  "t": "Tanque y mezclador",
  "foto": "C04-03",
  "nota": "Fotografía oficial del Form 4 Resin Tank con el mezclador. Puntos aproximados."
 },
 {
  "id": "posterior",
  "oficial": true,
  "t": "Vista posterior (numeración oficial)",
  "foto": "C04-01",
  "nota": "Imagen oficial de la Quick Start Guide. Números: 10 puerto opcional de extracción de humos, 11 interruptor, 12 toma de alimentación, 13 filtro de malla trasero, 14 puertos USB y Ethernet."
 },
 {
  "id": "lpu",
  "t": "Unidad óptica (LPU)",
  "foto": "C01-04",
  "nota": "Fotografía oficial de la Light Processing Unit 4 como repuesto. Su desmontaje corresponde al técnico autorizado."
 }
];
