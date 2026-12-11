/* Defectos de impresión. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.defects = [
 {
  "id": "no-adherencia",
  "nombre": "Falta de adherencia a la plataforma",
  "en": "Non-adherence",
  "sintomas": "El trabajo termina sin error, pero la plataforma queda vacía o con piezas parcial o totalmente desprendidas [oficial]",
  "causas": [
   "La plataforma queda demasiado alta sobre la película del tanque al iniciar la primera capa; Formlabs lo corrige bajando la plataforma con Z-Axis Fine Tune [oficial]",
   "Falta de paralelismo entre la plataforma y el LPU; «Align build platform» está indicado ante la falta de adherencia [oficial]",
   "Piezas impresas directamente sobre la plataforma con todos los bordes de la cara apoyada achaflanados, o piezas esbeltas con poca superficie de contacto [oficial]",
   "Plataforma sucia o mojada, o residuos en el tanque; Formlabs pide revisarlos antes de cada impresión, pero no los vincula expresamente con este defecto [verificar]"
  ],
  "soluciones": [
   "Confirmar: busque restos curados adheridos a la película o flotando en la resina después del fallo [oficial]",
   "Inicial: retire los restos a mano con la espátula plástica o imprimiendo una lámina de limpieza; limpie y seque la plataforma [oficial]",
   "Inicial: en «Settings › Tools › Calibration › Z-Axis Fine Tune» (Configuración › Herramientas › Calibración), baje la plataforma en pasos de -50 µm e imprima modelos pequeños de prueba [oficial]",
   "Avanzada: ejecute «Align build platform» con las calzas y la llave hexagonal de 4 mm [oficial]",
   "Avanzada: si las piezas nunca se adhieren o siguen desplazándose, restablezca los valores de Z-Axis Fine Tune y contacte a Formlabs Support o al distribuidor autorizado [oficial]",
   "Prevención: en piezas impresas directamente sobre la plataforma, deje al menos un borde sin chaflán y añada un borde (brim) a las piezas esbeltas [oficial]"
  ],
  "desc_img": "Plataforma sin la impresión al terminar el trabajo. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "diagnosticar-adhesion",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C16-02"
 },
 {
  "id": "silueta-balsa",
  "nombre": "Silueta de balsa",
  "en": "Raft silhouetting",
  "sintomas": "Solo las primeras capas quedan adheridas a la plataforma y forman una silueta de la balsa o de las capas iniciales; el resto de la pieza falta [oficial]",
  "causas": [
   "Las fuentes descargadas no detallan las causas; el artículo específico Raft silhouetting no forma parte de las fuentes [verificar]",
   "Los residuos o rayones en la película del tanque causan defectos en las piezas y pueden contribuir [verificar]"
  ],
  "soluciones": [
   "Confirmar: compare la plataforma con la imagen de referencia y busque fragmentos curados en el tanque [oficial]",
   "Inicial: retire la impresión fallida y limpie el tanque a mano o con una lámina de limpieza antes de reintentar [oficial]",
   "Avanzada: reúna registros de diagnóstico, fotos, resina, lote y archivo FORM, y contacte a Formlabs Support o al distribuidor autorizado [oficial]",
   "Prevención: inspeccione el tanque en busca de residuos antes de cada impresión [oficial]"
  ],
  "desc_img": "Capas iniciales adheridas a la plataforma con la silueta de la balsa. El nombre del archivo alude a la sobrecompresión, pero el artículo usa la imagen para la silueta de balsa. Artículo genérico SLA, sin modelo de impresora indicado.",
  "guia": "retirar-impresion-fallida",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C22-01"
 },
 {
  "id": "delaminacion",
  "nombre": "Delaminación",
  "en": "Delamination",
  "sintomas": "Las capas curadas de la impresión se separan entre sí [oficial]",
  "causas": [
   "Fuerzas de succión de copas, es decir, cavidades con la abertura hacia arriba que atrapan aire contra el tanque; pueden separar capas y causar defectos estructurales [oficial]",
   "Rayones o residuos en la película del tanque, que causan defectos en las piezas [oficial]",
   "Otras causas no detalladas en las fuentes descargadas [verificar]"
  ],
  "soluciones": [
   "Confirmar: en PreForm abra «Job Info» (información del trabajo) y active «Show Cups» (mostrar copas); las copas se resaltan en amarillo [oficial]",
   "Inicial: gire la cavidad con la abertura hacia abajo o inclinada entre 5° y 15°, o añada orificios de drenaje [oficial]",
   "Inicial: inspeccione la película del tanque y retire residuos [oficial]",
   "Avanzada: si persiste, ejecute «Inspect optics» (inspeccionar la óptica) y contacte a soporte con fotos [oficial]",
   "Prevención: revise copas y zonas sin soporte en PreForm antes de imprimir [oficial]"
  ],
  "desc_img": "Pieza con capas separadas. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "orientar-modelo",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C16-03"
 },
 {
  "id": "elementos-no-desarrollados",
  "nombre": "Elementos no desarrollados",
  "en": "Undeveloped features",
  "sintomas": "Una zona de la pieza no cura bien y el área faltante se expande hacia afuera en las capas siguientes [oficial]",
  "causas": [
   "Perforaciones en la película del tanque, que desvían la luz e impiden que el LPU cure correctamente [oficial]",
   "Residuos curados en la película o entre el tanque y el LPU [verificar]",
   "Zonas oscuras por LED fallidos de la unidad de retroiluminación o por áreas fallidas del LPU [verificar]"
  ],
  "soluciones": [
   "Confirmar: inspeccione la película del tanque y, si está limpia, ejecute «Settings › Tools › Inspect optics» [oficial]",
   "Inicial: retire residuos del tanque con la espátula plástica o una lámina de limpieza; nunca use herramientas metálicas sobre la película [oficial]",
   "Avanzada: deseche y reemplace de inmediato un tanque perforado [oficial]",
   "Avanzada: el reemplazo de la unidad de retroiluminación o del LPU lo realiza personal autorizado [tecnico]",
   "Prevención: inspeccione el tanque antes de cada impresión [oficial]"
  ],
  "desc_img": "Pieza con una zona sin material que se ensancha en las capas superiores. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "inspeccionar-tanque",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "DEF-01"
 },
 {
  "id": "reventon-copa",
  "nombre": "Reventón por copa",
  "en": "Cupping blowout",
  "sintomas": "Se rompe un orificio en el lateral de una pieza cóncava o hueca [oficial]",
  "causas": [
   "Cavidad orientada con la abertura hacia arriba: atrapa aire entre la pieza y el tanque cuando la plataforma baja y genera succión [oficial]",
   "Huecos internos cerrados sin rellenar y sin orificios de drenaje [oficial]"
  ],
  "soluciones": [
   "Confirmar: active «Show Cups» en PreForm; aparece «Cup Detected» (copa detectada) y la zona se resalta en amarillo [oficial]",
   "Inicial: gire el modelo para que la abertura de la cavidad quede hacia abajo o inclinada entre 5° y 15° [oficial]",
   "Inicial: añada orificios de drenaje en PreForm o en el programa de diseño; diámetro mínimo de drenaje en la Form 4: 0,75 mm [oficial]",
   "Avanzada: rellene el hueco en el programa de diseño si la pieza no requiere ser hueca [oficial]",
   "Prevención: después de un reventón, revise si hay fragmentos en el tanque y posibles fugas antes de reimprimir [ACP]"
  ],
  "desc_img": "Pieza hueca con un orificio reventado en el lateral. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "piezas-huecas",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C16-04"
 },
 {
  "id": "agujeros-cortes",
  "nombre": "Agujeros o cortes",
  "en": "Pinholes or cuts",
  "sintomas": "Una pequeña región de la pieza no se forma y deja un orificio, un túnel que la atraviesa o una ranura [oficial]",
  "causas": [
   "Daño en la textura de liberación del LPU, que puede desviar la luz de la retroiluminación [oficial]",
   "Daño o residuos en la película del tanque [verificar]",
   "Píxeles o zonas fallidas del LPU [verificar]"
  ],
  "soluciones": [
   "Confirmar: compruebe si el defecto aparece en la misma posición de la plataforma en varios trabajos [ACP]",
   "Inicial: inspeccione y limpie la película del tanque; limpie la textura de liberación del LPU según el procedimiento oficial [oficial]",
   "Avanzada: ejecute «Inspect optics»; si ve daño en la textura que no puede retirar, fotografíelo y contacte a soporte [oficial]",
   "Prevención: imprima en distintas zonas del tanque y mantenga limpias la plataforma y la textura del LPU [ACP]"
  ],
  "desc_img": "Pieza con un pequeño orificio pasante. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "limpiar-release-texture",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C22-02"
 },
 {
  "id": "ragging",
  "nombre": "Colgajos de resina (ragging)",
  "en": "Ragging",
  "sintomas": "Resina curada o parcialmente curada forma colgajos finos que cuelgan horizontalmente de la pieza [oficial]",
  "causas": [
   "Las fuentes descargadas no documentan causas específicas para este defecto [verificar]",
   "Fragmentos parcialmente curados que flotan en el tanque tras un fallo [verificar]"
  ],
  "soluciones": [
   "Confirmar: compare con la imagen de referencia; el artículo oficial intercambia los encabezados «Rashing» y «Ragging», así que guíese por la descripción y la foto [oficial]",
   "Inicial: después de retirar un fallo, revise la resina y el tanque en busca de otros fragmentos pequeños [oficial]",
   "Avanzada: ejecute «Inspect optics» y contacte a soporte con fotos y registros si persiste [oficial]",
   "Prevención: inspeccione el tanque antes de cada impresión y use un mezclador por tanque [oficial]"
  ],
  "desc_img": "Piezas en la plataforma con colgajos finos de resina. En el artículo aparece bajo el encabezado «Rashing», pero su texto alternativo y su descripción corresponden a ragging. Artículo genérico SLA, sin modelo de impresora indicado.",
  "guia": "inspeccionar-tanque",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C22-04"
 },
 {
  "id": "rashing",
  "nombre": "Textura rugosa (rashing)",
  "en": "Rashing",
  "sintomas": "Se forma una textura superficial rugosa en uno o más lados de una impresión por lo demás correcta [oficial]",
  "causas": [
   "Las fuentes descargadas no documentan causas específicas para este defecto [verificar]",
   "La cavitación de la película del tanque afecta sobre todo la calidad superficial y puede contribuir [verificar]"
  ],
  "soluciones": [
   "Confirmar: compare con la imagen de referencia y revise si la película del tanque muestra puntos de cavitación [oficial]",
   "Inicial: si observa cavitación, imprima en otra zona del tanque con «Layout» (distribución) en PreForm [oficial]",
   "Avanzada: contacte a soporte con fotos de la pieza y del tanque si el defecto persiste [oficial]",
   "Prevención: alterne regularmente las zonas de impresión del tanque [oficial]"
  ],
  "desc_img": "Pieza con textura rugosa en un lado. En el artículo aparece bajo el encabezado «Ragging», pero su texto alternativo y su descripción corresponden a rashing. Artículo genérico SLA, sin modelo de impresora indicado.",
  "guia": "inspeccionar-tanque",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C22-05"
 },
 {
  "id": "sobrecompresion",
  "nombre": "Sobrecompresión",
  "en": "Overcompression",
  "sintomas": "Balsa comprimida y más delgada de lo esperado, piezas muy difíciles de retirar, balsa completamente plana y soportes notablemente más cortos; la pieza queda más baja que el modelo [oficial]",
  "causas": [
   "Menos espacio del necesario entre la plataforma y el tanque, que deja muy delgadas las capas iniciales [oficial]",
   "Falta de paralelismo entre la plataforma y el LPU; «Align build platform» está indicado ante la sobrecompresión [oficial]"
  ],
  "soluciones": [
   "Confirmar: mida la altura de una pieza de prueba y compárela con el modelo [oficial]",
   "Inicial: en «Z-Axis Fine Tune», suba la plataforma en pasos de +50 µm (máximo 1000 µm) e imprima modelos pequeños de prueba [oficial]",
   "Avanzada: ejecute «Align build platform»; restablece el «Z Offset» a 0 µm [oficial]",
   "Avanzada: para un solo modelo, ajuste «Z-Compression Correction» (corrección de compresión en Z) en PreForm [oficial]",
   "Prevención: repita la alineación tras reemplazar el LPU o al diagnosticar con otra plataforma [oficial]"
  ],
  "desc_img": "Sobrecompresión de la balsa (esquema) · Foto real pendiente: balsa comprimida de una pieza impresa en la Form 4 institucional.",
  "guia": "ajustar-paralelismo",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "ILU-01"
 },
 {
  "id": "pata-elefante",
  "nombre": "Pata de elefante (rebaba en la plataforma)",
  "en": "Build platform flashing / elephant's foot",
  "sintomas": "Material curado adicional se ensancha desde la pieza en la zona donde toca la plataforma [oficial]",
  "causas": [
   "La plataforma restringe la contracción, por lo que las capas inferiores de las piezas impresas directamente sobre ella salen sobredimensionadas en XY [oficial]",
   "Ajustes de exposición de las primeras capas («Early Layer Exposure and Offset»); Formlabs usa un desplazamiento negativo para crear un borde a propósito [oficial]"
  ],
  "soluciones": [
   "Confirmar: mida la base de la pieza y compárela con el resto de la sección [ACP]",
   "Inicial: achaflane los bordes de la cara que se apoya en la plataforma [oficial]",
   "Inicial: si el encaje de la base es crítico, ajuste el modelo o imprímalo con soportes [verificar]",
   "Avanzada: los ajustes de exposición personalizados del Print Settings Editor son solo para usuarios avanzados y quedan fuera del soporte de Formlabs [oficial]",
   "Prevención: tenga en cuenta el sobredimensionado inferior al diseñar piezas que se imprimen sin soportes [oficial]"
  ],
  "desc_img": "Comparación entre una pieza con material extra en la base y una pieza correcta. Imagen del artículo genérico de diagnóstico SLA, que no indica el modelo de impresora.",
  "guia": "preparar-modelo-preform",
  "fuente": "https://formlabs.com/global/support/Diagnosing-a-print-failure/",
  "cap": 22,
  "foto": "C22-06"
 },
 {
  "id": "contraccion-barra-h",
  "nombre": "Contracción por cambio brusco de sección",
  "en": "H-bar shrinkage",
  "sintomas": "La pieza se deforma en la capa donde aumenta bruscamente el área transversal, por ejemplo en piezas en forma de caja, en C o con nervaduras [oficial]",
  "causas": [
   "Contracción a lo largo de un tramo largo o de un área transversal grande [oficial]",
   "Orientación con cajas o nervaduras paralelas a la plataforma [oficial]"
  ],
  "soluciones": [
   "Confirmar: compruebe si la deformación coincide con la capa de mayor cambio de sección [oficial]",
   "Inicial: reoriente el modelo a unos 45° respecto a la horizontal [oficial]",
   "Avanzada: incline la pieza respecto a los ejes X e Y para reducir el cambio de sección entre capas [oficial]",
   "Prevención: si la nueva orientación crea una copa, añada un orificio de drenaje [oficial]"
  ],
  "desc_img": "Contracción por cambio brusco de sección (esquema) · Foto real pendiente: pieza deformada impresa en la Form 4 institucional.",
  "guia": "orientar-modelo",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
  "cap": 22,
  "foto": "ILU-02"
 },
 {
  "id": "curvado",
  "nombre": "Curvado de bordes y superficies grandes",
  "en": "Curling",
  "sintomas": "Los bordes o las superficies grandes se curvan; la pieza puede deformarse o arrancarse de los soportes [oficial]",
  "causas": [
   "Cada capa nueva ejerce una fuerza al contraerse y la acumulación de esas fuerzas deforma la pieza [oficial]",
   "Áreas transversales grandes por capa o cambios grandes de área entre capas [oficial]"
  ],
  "soluciones": [
   "Confirmar: apoye la pieza sobre una superficie plana de referencia y observe si los extremos se levantan [ACP]",
   "Inicial: reoriente a 45° respecto a la horizontal y oriente verticalmente la dimensión más larga [oficial]",
   "Inicial: gire la superficie más grande lejos de la plataforma [oficial]",
   "Avanzada: imprimir directamente sobre la plataforma mantiene la pieza plana, pero sobredimensiona las capas inferiores [oficial]",
   "Prevención: minimice el área transversal en XY de las capas y el cambio de área entre capas [oficial]"
  ],
  "desc_img": "Curvado de bordes (esquema) · Foto real pendiente: pieza curvada impresa en la Form 4 institucional.",
  "guia": "orientar-modelo",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
  "cap": 22,
  "foto": "ILU-03"
 },
 {
  "id": "alas-murcielago",
  "nombre": "Deformación en alas de murciélago",
  "en": "Bat-winging",
  "sintomas": "Caras poco inclinadas respecto a la plataforma se curvan alejándose de ella en los extremos de su eje largo [oficial]",
  "causas": [
   "Densidad de soportes insuficiente: los tramos largos entre puntos de contacto permiten que las fuerzas de impresión deformen la pieza [oficial]"
  ],
  "soluciones": [
   "Confirmar: revise si la deformación aparece en los extremos del eje largo de una cara poco inclinada [oficial]",
   "Inicial: oriente la pieza más verticalmente [oficial]",
   "Avanzada: si no es posible, aumente la densidad de soportes y distribuya los puntos de contacto de forma uniforme [oficial]",
   "Prevención: revise en PreForm las zonas resaltadas en rojo como insuficientemente soportadas y añada puntos de contacto [oficial]"
  ],
  "desc_img": "Deformación en alas de murciélago (esquema) · Foto real pendiente: pieza con deformación en los extremos impresa en la Form 4 institucional.",
  "guia": "generar-soportes",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
  "cap": 22,
  "foto": "ILU-04"
 },
 {
  "id": "desprendimiento-soportes",
  "nombre": "Pieza desprendida de los soportes por orientación",
  "en": null,
  "sintomas": "La pieza se separa de los soportes o falla durante la impresión, típicamente en piezas largas con poca sección cerca de la plataforma o con ramas que se fusionan [oficial]",
  "causas": [
   "Piezas largas con la parte más pesada lejos de la plataforma: pocos puntos de contacto en las primeras capas [oficial]",
   "Elementos ramificados que se imprimen por separado y se fusionan después, lo que aumenta el riesgo de fallo [oficial]"
  ],
  "soluciones": [
   "Confirmar: revise en PreForm qué sección se imprime primero y cuántos puntos de contacto tiene [oficial]",
   "Inicial: oriente la sección transversal más grande hacia la plataforma para que tenga más puntos de contacto al inicio [oficial]",
   "Inicial: oriente las piezas ramificadas para que las ramas crezcan desde una base común [oficial]",
   "Avanzada: incline la pieza más verticalmente para evitar además el curvado de la cara inferior [oficial]",
   "Prevención: después de un fallo, retire los restos del tanque antes de reimprimir [oficial]"
  ],
  "desc_img": "Captura de PreForm con una pieza larga orientada con su parte más pesada lejos de la plataforma (orientación desfavorable). Artículo de la generación Form 4.",
  "guia": "orientar-modelo",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
  "cap": 22,
  "foto": "C01-06"
 },
 {
  "id": "succion-expansion-simetrica",
  "nombre": "Defectos por succión en áreas que se expanden simétricamente",
  "en": "Suction forces from symmetric expanding areas",
  "sintomas": "Defectos en modelos con ejes de simetría, como conos, cuyas capas se agrandan progresivamente a lo largo del eje [oficial]",
  "causas": [
   "Las capas que crecen progresivamente pueden generar fuerzas de succión y causar defectos [oficial]"
  ],
  "soluciones": [
   "Confirmar: revise en PreForm si la sección crece de forma simétrica a lo largo de la impresión [oficial]",
   "Inicial: incline el modelo para evitar áreas en expansión y coloque las zonas más gruesas hacia abajo [oficial]",
   "Avanzada: si no es posible, oriéntelo en ángulo para evitar la expansión simétrica [oficial]",
   "Prevención: aplique la misma revisión a las copas con «Show Cups» [oficial]"
  ],
  "desc_img": "Cono orientado de modo que se expande simétricamente al alejarse de la plataforma (orientación a evitar). Artículo de la generación Form 4.",
  "guia": "orientar-modelo",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-printing-with-Form-4-generation-printers/",
  "cap": 22,
  "foto": "DEF-02"
 },
 {
  "id": "cavitacion-pelicula",
  "nombre": "Cavitación de la película del tanque",
  "en": "Film cavitation",
  "sintomas": "Puntos o formas de copo de nieve de unos 1 mm de diámetro en la película del tanque; afecta sobre todo la calidad superficial de las piezas [oficial]",
  "causas": [
   "Impresión repetida de secciones pequeñas, como soportes, en la misma zona del tanque [oficial]"
  ],
  "soluciones": [
   "Confirmar: inspeccione la película del tanque a contraluz en la zona donde aparece el defecto [oficial]",
   "Inicial: si la cavitación se observa en las piezas terminadas, imprima en otra zona del tanque [oficial]",
   "Avanzada: si la calidad sigue afectada en todas las zonas del tanque, evalúe su reemplazo [verificar]",
   "Prevención: imprima regularmente en distintas zonas del tanque [oficial]"
  ],
  "desc_img": "Puntos de cavitación de aproximadamente 1 mm en la película de un tanque de la generación Form 4.",
  "guia": "inspeccionar-tanque",
  "fuente": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
  "cap": 22,
  "foto": "C11-04"
 },
 {
  "id": "perforacion-pelicula",
  "nombre": "Perforaciones y cortes en la película del tanque",
  "en": "Gouges and punctures through film layer",
  "sintomas": "Cortes o perforaciones que atraviesan ambas capas de la película; desvían la luz, impiden el curado correcto y pueden provocar fugas de resina [oficial]",
  "causas": [
   "Uso de herramientas afiladas dentro del tanque o fuerza excesiva al rasparlo [oficial]",
   "Impresiones fallidas [oficial]",
   "Residuos o trozos de resina curada en el tanque o entre el tanque y el LPU [oficial]",
   "Tocar directamente el fondo del tanque [oficial]"
  ],
  "soluciones": [
   "Confirmar: inspeccione la película y compruebe si hay resina debajo del tanque o sobre el LPU [ACP]",
   "Inicial: deseche y reemplace el tanque de inmediato; no siga imprimiendo con él [oficial]",
   "Avanzada: si hubo fuga, aplique el procedimiento de derrames antes de reinstalar un tanque [ACP]",
   "Prevención: use solo la espátula plástica para inspeccionar el tanque y nunca herramientas metálicas sobre la película [oficial]"
  ],
  "desc_img": "Perforación en la película de un tanque de la generación Form 4.",
  "guia": "identificar-tanque-danado",
  "fuente": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
  "cap": 22,
  "foto": "C11-02"
 },
 {
  "id": "aranazos-pelicula",
  "nombre": "Arañazos y rayas en la película del tanque",
  "en": "Scratches on tank film / Scraping from mixer",
  "sintomas": "Líneas finas o rayas en la película del tanque; las rayas del mezclador son estéticas, mientras que los arañazos y residuos en la película pueden causar defectos en las piezas [oficial]",
  "causas": [
   "Limpiar la película con materiales distintos de paños sin pelusa, como papel u otros limpiadores abrasivos [oficial]",
   "Residuos en el tanque o entre el LPU y la película que levantan la película y hacen que el mezclador la roce [oficial]",
   "Tiras de desgaste del mezclador ausentes o mal instaladas [oficial]"
  ],
  "soluciones": [
   "Confirmar: distinga entre rayas del mezclador (estéticas) y arañazos o perforaciones que afectan la impresión [oficial]",
   "Inicial: limpie la película solo con IPA limpio y un PEC*PAD [oficial]",
   "Inicial: verifique que las tiras de desgaste del mezclador estén presentes y bien instaladas [oficial]",
   "Avanzada: si los daños afectan la calidad, imprima en otra zona con «Layout» o reemplace el tanque [oficial]",
   "Prevención: no use toallas de papel ni limpiadores abrasivos sobre la película [oficial]"
  ],
  "desc_img": "Arañazos en la película de un tanque de la generación Form 4 causados por limpiarla con materiales inadecuados.",
  "guia": "limpiar-tanque",
  "fuente": "https://formlabs.com/global/support/Resin-tank-damage-and-wear-Form-4-generation/",
  "cap": 22,
  "foto": "C11-03"
 },
 {
  "id": "textura-lpu-danada",
  "nombre": "Daño en la textura de liberación del LPU",
  "en": "LPU release texture damage",
  "sintomas": "Zonas de la textura del LPU que parecen resina curada o donde falta parte de la textura; puede afectar la calidad de impresión [oficial]",
  "causas": [
   "La plataforma aplasta residuos contra la textura durante una impresión [oficial]"
  ],
  "soluciones": [
   "Confirmar: inspeccione la textura; el daño puede ser muy pequeño y difícil de notar al tacto [oficial]",
   "Inicial: limpie la textura de liberación según el procedimiento oficial de la Form 4 [oficial]",
   "Avanzada: si no puede eliminar el daño, fotografíelo y contacte a Formlabs Support o al distribuidor autorizado [oficial]",
   "Prevención: retire los restos del tanque tras cada fallo y no deje residuos sobre el LPU [ACP]"
  ],
  "desc_img": "Daño en la textura de liberación del LPU de una impresora de la generación Form 4.",
  "guia": "limpiar-release-texture",
  "fuente": "https://formlabs.com/global/support/Cleaning-the-release-texture-Form-4-generation/",
  "cap": 22,
  "foto": "C27-05"
 },
 {
  "id": "defecto-optico",
  "nombre": "Fallas de la unidad de retroiluminación o del LPU",
  "en": "Failed Backlight Unit LEDs / failed LPU",
  "sintomas": "Durante «Inspect optics», el papel sobre el LPU muestra regiones oscuras aisladas, puntos brillantes, manchas oscuras pequeñas cerca de los bordes o zonas localmente más oscuras [oficial]",
  "causas": [
   "Regiones oscuras aisladas: LED fallidos en la unidad de retroiluminación [oficial]",
   "Puntos brillantes: píxeles fallidos del LPU; manchas oscuras pequeñas cerca de los bordes: áreas fallidas del LPU [oficial]",
   "Zonas localmente más oscuras: polvo depositado bajo el LPU [oficial]"
  ],
  "soluciones": [
   "Confirmar: en «Settings › Tools › Inspect optics», coloque una hoja de papel sobre el LPU y pruebe primero «Backlight only» (solo retroiluminación) [oficial]",
   "Inicial: si el papel no se ilumina, reduzca la luz ambiente o use papel más delgado y repita la prueba [oficial]",
   "Avanzada: el reemplazo de la unidad de retroiluminación o del LPU sigue la guía oficial y lo realiza personal autorizado [tecnico]",
   "Avanzada: documente con fotos y contacte a Formlabs Support o al distribuidor autorizado [oficial]"
  ],
  "desc_img": "Form 4 con signos de falla en la unidad de retroiluminación durante la inspección óptica.",
  "guia": "solicitar-soporte",
  "fuente": "https://formlabs.com/global/support/Inspecting-the-Form-4-Backlight-Unit-and-LPU/",
  "cap": 22,
  "foto": "C22-07"
 },
 {
  "id": "pieza-pegajosa",
  "nombre": "Pieza pegajosa después del lavado",
  "en": "Tacky parts",
  "sintomas": "La superficie de la pieza se siente pegajosa después del lavado y del secado [oficial]",
  "causas": [
   "Una capa de resina diluida en IPA recubre la pieza; al evaporarse el IPA, la resina queda en la superficie [oficial]",
   "Solvente con alta concentración de resina: más del 5 % en Draft o Tough 2000 V1/V1.1, o más del 10 % en Durable [oficial]",
   "Lavado en una sola etapa sin renovar el solvente [oficial]"
  ],
  "soluciones": [
   "Confirmar: mida la concentración del solvente con el hidrómetro adecuado [oficial]",
   "Inicial: vuelva a lavar de inmediato en IPA limpio para que la resina residual no cure con la luz ambiente [oficial]",
   "Avanzada: cambie el solvente si supera los límites oficiales (10 % de resina para el IPA) [oficial]",
   "Prevención: lave en varias etapas y renueve el solvente con regularidad [oficial]"
  ],
  "desc_img": "Pieza pegajosa después del lavado (esquema) · Foto real pendiente: pieza pegajosa del laboratorio institucional.",
  "guia": "cambiar-solvente",
  "fuente": "https://formlabs.com/global/support/Washing-Prints/",
  "cap": 22,
  "foto": "ILU-05"
 },
 {
  "id": "superficie-cerosa-turbia",
  "nombre": "Superficie cerosa o turbia tras lavar con TPM",
  "en": "Waxy or cloudy surface",
  "sintomas": "Tras lavar con TPM y enjuagar con agua, la pieza se ve turbia o se siente cerosa [oficial]",
  "causas": [
   "Efecto normal del TPM en varias resinas hasta que la pieza se seca o se poscura [oficial]",
   "Enjuague con agua en resinas como Clear o Tough 2000, que se ven turbias mientras están mojadas [oficial]",
   "TPM saturado: deja una película fina de resina en las piezas [oficial]"
  ],
  "soluciones": [
   "Confirmar: deje secar la pieza por completo; si recupera su aspecto, no es un defecto [oficial]",
   "Inicial: enjuague con IPA en lugar de agua para reducir la textura cerosa [oficial]",
   "Avanzada: si queda una película de resina, cambie el TPM (30–32 % de resina o gravedad específica superior a 1,000) [oficial]",
   "Prevención: poscure las piezas según la tabla oficial; una vez poscuradas, se sienten iguales a las lavadas en IPA [oficial]"
  ],
  "desc_img": "Superficie cerosa o turbia tras lavar con TPM (esquema) · Foto real pendiente: pieza lavada con TPM antes y después del secado.",
  "guia": "secar-piezas",
  "fuente": "https://formlabs.com/global/support/Washing-prints-with-TPM/",
  "cap": 22,
  "foto": "ILU-06"
 },
 {
  "id": "grietas-deformacion-poscurado",
  "nombre": "Grietas o deformación durante el poscurado",
  "en": null,
  "sintomas": "La pieza sale de la Form Cure agrietada, combada o deformada [oficial]",
  "causas": [
   "Pieza introducida en la Form Cure después del precalentamiento [oficial]",
   "Temperatura alta para materiales o geometrías propensos a deformarse [oficial]",
   "Piezas pesadas o delgadas mal soportadas, o soportes retirados antes del poscurado [oficial]"
  ],
  "soluciones": [
   "Confirmar: revise si la pieza se introdujo con el equipo ya caliente y qué ajuste se usó [oficial]",
   "Inicial: coloque la pieza en la Form Cure antes de iniciar el ciclo para que se caliente con el equipo [oficial]",
   "Inicial: poscure con los soportes puestos siempre que sea posible [oficial]",
   "Avanzada: use el ajuste de menor temperatura de la tabla oficial si existe (por ejemplo, «Low warp» en Tough 2000 V2) [oficial]",
   "Prevención: apoye directamente sobre la plataforma giratoria las piezas planas tipo lámina [oficial]"
  ],
  "desc_img": "Grietas o deformación en el poscurado (esquema) · Foto real pendiente: pieza deformada tras el poscurado.",
  "guia": "usar-form-cure",
  "fuente": "https://formlabs.com/global/support/Best-practices-for-post-curing-prints/",
  "cap": 22,
  "foto": "ILU-07"
 },
 {
  "id": "amarilleo-color",
  "nombre": "Amarilleo de piezas de Color Resin",
  "en": "Yellowing",
  "sintomas": "Las piezas de Color Resin V5 pierden exactitud de color y amarillean después del poscurado [oficial]",
  "causas": [
   "Poscurado más prolongado que el recomendado [oficial]"
  ],
  "soluciones": [
   "Confirmar: compare el ajuste de poscurado usado con la tabla oficial [oficial]",
   "Inicial: poscure con los mismos ajustes de las resinas de uso general y, si hay varios, use el más corto [oficial]",
   "Prevención: registre el material, el ajuste y el tiempo aplicados en la bitácora de posprocesado [ACP]"
  ],
  "desc_img": "Amarilleo de Color Resin (esquema) · Foto real pendiente: comparación de color de piezas del laboratorio.",
  "guia": "usar-form-cure",
  "fuente": "https://formlabs.com/global/support/Using-Color-Resin/",
  "cap": 22,
  "foto": "ILU-08"
 }
];
