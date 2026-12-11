/* Mensajes de error de la Form 4. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.errors = [
 {
  "id": "e-1-1-1",
  "codigo": "1.1.1",
  "en": "Could not home motor",
  "es": "No se pudo llevar el motor a su posición de inicio",
  "comp": "Motores (plataforma y mezclador)",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresora se detiene y muestra el error; la plataforma o el mezclador no completan su recorrido.",
  "significado": "Un motor no alcanzó su posición de inicio. Formlabs indica que este error se eliminó en la versión de firmware 1.4 [oficial]",
  "causas": [
   "El motor se atascó por residuos en el tanque o en la plataforma [oficial]",
   "El final de carrera que indica la posición del motor puede estar dañado [oficial]",
   "Firmware anterior a la versión 1.4 [oficial]"
  ],
  "comprobaciones": [
   "Busque residuos de resina curada en el tanque y en la plataforma [oficial]",
   "Observe si la plataforma y el mezclador se desplazan con normalidad durante una impresión [oficial]",
   "Consulte la versión de firmware instalada (capítulo 32) [oficial]"
  ],
  "procedimiento": [
   "Retire los residuos del tanque y de la plataforma [oficial]",
   "Compruebe que la plataforma y el mezclador se desplacen con normalidad [oficial]",
   "Si el mensaje se repite, solicite la actualización autorizada del firmware, ya que este error se eliminó en la versión 1.4 [oficial] [ACP]"
  ],
  "soporte": "La fuente no indica un paso de escalamiento específico. Si el mensaje persiste con el firmware actualizado, contacte a soporte [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-09"
 },
 {
  "id": "e-1-1-3",
  "codigo": "1.1.3",
  "en": "Internal error",
  "es": "Error interno",
  "comp": "Placa base y comunicación interna",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla muestra Internal error con el código 1.1.3.",
  "significado": "Error de comunicación interna entre los subsistemas de la impresora [oficial]",
  "causas": [
   "Fallo de comunicación entre subsistemas [oficial]",
   "Posible fallo de la placa base si persiste tras el restablecimiento [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]",
   "Descargue los registros de diagnóstico antes de cualquier restablecimiento (capítulo 31) [oficial]"
  ],
  "procedimiento": [
   "Realice un restablecimiento de fábrica (Settings › General › Factory reset). Antes, cargue o descargue los registros de diagnóstico, porque el restablecimiento los borra junto con la cola y la configuración [oficial]. Requiere autorización del responsable del equipo [ACP]",
   "Si el error persiste, sustituya la placa base según la guía que corresponda a la fecha de fabricación: «Replacing the Form 4 motherboard (post 2024-11-15)» o «(pre 2024-11-15)» [oficial] [tecnico]"
  ],
  "soporte": "Ante un error interno, Formlabs recomienda cargar los registros de diagnóstico y contactar a Formlabs Support para recibir orientación específica [oficial]. La sustitución de la placa base es exclusiva de técnicos autorizados [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C06-03"
 },
 {
  "id": "e-1-1-4",
  "codigo": "1.1.4",
  "en": "Resin level sensor is not programmed",
  "es": "El sensor de nivel de resina no está programado",
  "comp": "Placa LevelSense",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresora muestra el error y no puede medir el nivel de resina.",
  "significado": "Indica un problema con la placa LevelSense de la impresora [oficial]",
  "causas": [
   "Problema de la placa LevelSense o de su programación [oficial]",
   "Cable de la placa LevelSense flojo o dañado [oficial]",
   "Firmware desactualizado o mal instalado [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]",
   "Consulte la versión de firmware instalada [oficial]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-10"
 },
 {
  "id": "e-1-1-5",
  "codigo": "1.1.5",
  "en": "Could not measure resin in the tank",
  "es": "No se pudo medir la resina en el tanque",
  "comp": "Placa LevelSense",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresora no puede medir la resina del tanque; puede aparecer durante una impresión.",
  "significado": "Indica un problema con la placa LevelSense. Si hay una impresión en curso, vigílela para que el tanque no se quede sin resina [oficial]",
  "causas": [
   "Problema de la placa LevelSense [oficial]",
   "Cable de la placa LevelSense flojo [oficial]"
  ],
  "comprobaciones": [
   "Si hay una impresión en curso, vigile el nivel de resina del tanque [oficial]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.1.4 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-10"
 },
 {
  "id": "e-1-1-6",
  "codigo": "1.1.6",
  "en": "Mixer detected debris",
  "es": "El mezclador detectó residuos",
  "comp": "Mezclador, tanque y plataforma",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresión se detiene y la pantalla indica que el mezclador chocó con residuos al desplazarse por el tanque.",
  "significado": "El mezclador chocó con residuos al moverse por el tanque de resina [oficial]",
  "causas": [
   "Resina curada o restos de una impresión fallida en el tanque o bajo las bandas de desgaste [oficial]",
   "Daño o residuos en la plataforma (rayas profundas o rebabas) o en el mezclador [oficial]",
   "Borde (labio) del tanque sucio, sobre el que se desliza el mezclador [oficial]",
   "Brazo del mezclador mal asentado en el cuerpo [oficial]",
   "Resinas viscosas (Rigid 4000, Rigid 10K) que provocan detecciones falsas [oficial]",
   "Plataforma adherida al tanque durante la impresión, con choque del mezclador [oficial]"
  ],
  "comprobaciones": [
   "Inspeccione el tanque, incluso bajo las bandas de desgaste junto al borde de la película [oficial]",
   "Revise la plataforma y el mezclador en busca de daños o residuos [oficial]",
   "Compruebe que el borde del tanque esté limpio y que el brazo del mezclador esté completamente asentado [oficial]"
  ],
  "procedimiento": [
   "Verifique que el firmware esté actualizado (capítulo 32) [oficial]",
   "Inspeccione y limpie el tanque con una lámina de limpieza (Print cleaning sheet); revise bajo las bandas de desgaste. Opcionalmente, filtre la resina [oficial]",
   "Limpie o sustituya la plataforma si tiene residuos, rayas profundas o rebabas [oficial]",
   "Limpie o sustituya el mezclador si está dañado o sucio, y limpie el borde del tanque [oficial]",
   "Con resinas viscosas: mezcle manualmente la resina del tanque con una espátula de esquinas redondeadas y active Settings › Configuration › Resin preheating (precalentamiento de resina). Puede subir la Start Temperature al valor de la Operating Temperature con el Print Settings Editor [oficial]",
   "Si persiste con tanque y plataforma limpios: apague la impresora, mueva el mezclador a mano lentamente y perciba cambios de resistencia; repita sin el tanque. Si la resistencia persiste, se debe sustituir el conjunto de accionamiento del mezclador [oficial] [tecnico]",
   "Alinee la plataforma (Settings › Tools › Align build platform) y pruebe con otro tanque, si dispone de uno [oficial]",
   "Si el mezclador chocó porque la plataforma se adhirió al tanque: con Fast Model Resin a 160 micras (Fast Arch), cambie a 100 o 200 micras. En otros casos, Formlabs indica sustituir la LPU, en especial si superó su vida útil o está dañada [oficial] [tecnico]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]. Si el error aparece al encender o el mezclador se mueve de forma inesperada con Move motors sin tanque ni mezclador, Formlabs indica sustituir el conjunto de accionamiento del mezclador [oficial] [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-05"
 },
 {
  "id": "e-1-1-7",
  "codigo": "1.1.7",
  "en": "Build platform detected debris",
  "es": "La plataforma detectó residuos",
  "comp": "Plataforma y tanque",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresión se detiene mientras la plataforma desciende hacia el tanque.",
  "significado": "La plataforma encontró residuos al bajar hacia el tanque de resina [oficial]",
  "causas": [
   "Resina curada en el tanque o bajo las bandas de desgaste [oficial]",
   "Residuos o daños en la plataforma (rayas profundas, rebabas) [oficial]",
   "Plataforma no alineada [oficial]"
  ],
  "comprobaciones": [
   "Inspeccione el tanque y la zona bajo las bandas de desgaste [oficial]",
   "Revise la plataforma en busca de residuos o daños [oficial]"
  ],
  "procedimiento": [
   "Verifique que el firmware esté actualizado (capítulo 32) [oficial]",
   "Inspeccione y limpie el tanque, incluida la zona bajo las bandas de desgaste [oficial]",
   "Imprima una lámina de limpieza (Print cleaning sheet) y filtre la resina [oficial]",
   "Limpie o sustituya la plataforma si presenta residuos o daños [oficial]",
   "Alinee la plataforma [oficial]",
   "Pruebe con otro tanque, si dispone de uno [oficial]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C33-02"
 },
 {
  "id": "e-1-1-17",
  "codigo": "1.1.17",
  "en": "Cover opened",
  "es": "Cubierta abierta",
  "comp": "Cubierta e imanes de enclavamiento",
  "cat": "Control y motores (grupo 1)",
  "sint": "La impresión se pausa con la cubierta abierta, o el mensaje aparece aunque la cubierta esté cerrada.",
  "significado": "La cubierta se abrió durante la impresión. Por seguridad, la impresión se pausa siempre que la cubierta está abierta [oficial]",
  "causas": [
   "Cubierta abierta durante la impresión [oficial]",
   "Imán de enclavamiento ausente o desprendido de la cubierta [oficial]"
  ],
  "comprobaciones": [
   "Cierre la cubierta para continuar [oficial]",
   "Si la cubierta estaba cerrada, ábrala y compruebe los dos imanes redondos del borde inferior (en equipos recientes están bajo el embellecedor de la cubierta) [oficial]"
  ],
  "procedimiento": [
   "Cierre la cubierta para continuar la impresión [oficial]",
   "Si el mensaje no desaparece, abra la cubierta y compruebe la presencia de los dos imanes de enclavamiento (grado N52, 10 mm de diámetro y 2 mm de espesor) [oficial]",
   "Reinicie la impresora [oficial]"
  ],
  "soporte": "Si falta algún imán, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-11"
 },
 {
  "id": "e-1-1-23",
  "codigo": "1.1.23",
  "en": "Motherboard communication failed",
  "es": "Falló la comunicación con la placa base",
  "comp": "Placa base",
  "cat": "Control y motores (grupo 1)",
  "sint": "El mensaje aparece al encender o durante el uso.",
  "significado": "La impresora no pudo enviar un mensaje a la placa base [oficial]",
  "causas": [
   "Fallo de comunicación con la placa base [oficial]",
   "Dispositivos USB conectados al puerto USB-C durante el arranque [oficial]",
   "Firmware desactualizado o dañado [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]",
   "Anote si el error aparece al encender [oficial]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Si ocurre al encender, desconecte todos los dispositivos USB del puerto USB-C y reinicie. Si arranca bien, puede volver a conectarlos [oficial]",
   "Deje la impresora desenchufada durante la noche antes de intentar otra impresión [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-02"
 },
 {
  "id": "e-1-1-31",
  "codigo": "1.1.31",
  "en": "Incompatible firmware",
  "es": "Firmware incompatible",
  "comp": "Firmware",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla indica un problema con el firmware instalado.",
  "significado": "Hay un problema con el firmware instalado en la impresora [oficial]",
  "causas": [
   "Firmware desactualizado, incompleto o incompatible [oficial]"
  ],
  "comprobaciones": [
   "Consulte la versión instalada y compárela con las notas de versión (capítulo 32) [oficial]"
  ],
  "procedimiento": [
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Vuelva a intentarlo [oficial]"
  ],
  "soporte": "La fuente no indica un paso de escalamiento específico. Si persiste tras reinstalar el firmware, contacte a soporte con los registros [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C03-02"
 },
 {
  "id": "e-1-1-32",
  "codigo": "1.1.32",
  "en": "LPU fan failed",
  "es": "Falló el ventilador de la LPU",
  "comp": "Ventilador de la LPU",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla indica una falla del ventilador de refrigeración de la LPU.",
  "significado": "El ventilador de refrigeración de la Light Processing Unit (LPU) falló. Seguir usando la impresora puede dañar la LPU [oficial]",
  "causas": [
   "Falla del ventilador de la LPU [oficial]",
   "Error de firmware [oficial]"
  ],
  "comprobaciones": [
   "Detenga el uso hasta resolverlo, para no dañar la LPU [oficial] [ACP]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Si el error persiste, sustituya el ventilador de la LPU según la guía «Replacing the Form 4 Light Processing Unit fan» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-13"
 },
 {
  "id": "e-1-1-33",
  "codigo": "1.1.33",
  "en": "Backlight fan failed",
  "es": "Falló el ventilador de la retroiluminación",
  "comp": "Unidad de retroiluminación",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla indica una falla del ventilador de la unidad de retroiluminación.",
  "significado": "El ventilador de refrigeración de la unidad de retroiluminación (Backlight Unit) falló. Seguir usando la impresora puede dañar esa unidad [oficial]",
  "causas": [
   "Falla del ventilador de la unidad de retroiluminación [oficial]"
  ],
  "comprobaciones": [
   "Detenga el uso hasta resolverlo [oficial] [ACP]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-1-34",
  "codigo": "1.1.34",
  "en": "PSU fan failed",
  "es": "Falló el ventilador de la fuente de alimentación",
  "comp": "Fuente de alimentación",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla indica una falla del ventilador de la fuente de alimentación.",
  "significado": "El ventilador de la fuente de alimentación falló. Seguir usando la impresora puede dañar la fuente [oficial]",
  "causas": [
   "Falla del ventilador de la fuente de alimentación [oficial]"
  ],
  "comprobaciones": [
   "Detenga el uso hasta resolverlo [oficial] [ACP]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Reinstale (reflash) el firmware y vuelva a intentarlo; solo personal autorizado [oficial] [ACP]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-03"
 },
 {
  "id": "e-1-1-40",
  "codigo": "1.1.40",
  "en": "Printer voltage lower than expected",
  "es": "El voltaje de la impresora es menor de lo esperado",
  "comp": "Fuente de alimentación",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla muestra la advertencia; las impresiones pueden salir bien o la retroiluminación puede no encender.",
  "significado": "La fuente de alimentación entrega un voltaje menor de lo esperado. Si las impresiones salen bien, Formlabs indica que puede ignorar el mensaje; el bajo voltaje puede afectar la impresión e impedir que encienda la retroiluminación [oficial]",
  "causas": [
   "Fuente de alimentación que entrega bajo voltaje [oficial]"
  ],
  "comprobaciones": [
   "Compruebe si las impresiones terminan correctamente [oficial]",
   "Registre la frecuencia del mensaje en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Si afecta la impresión, sustituya la fuente de alimentación según la guía «Replacing the Form 4 power supply» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado para obtener asistencia adicional [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-03"
 },
 {
  "id": "e-1-1-41",
  "codigo": "1.1.41",
  "en": "Internal error",
  "es": "Error interno",
  "comp": "Placa base y comunicación interna",
  "cat": "Control y motores (grupo 1)",
  "sint": "La pantalla muestra Internal error con el código 1.1.41.",
  "significado": "Error de comunicación interna entre los subsistemas de la impresora [oficial]",
  "causas": [
   "Fallo de comunicación entre subsistemas [oficial]",
   "Posible fallo de la placa base [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]",
   "Descargue los registros de diagnóstico antes de cualquier restablecimiento [oficial]"
  ],
  "procedimiento": [
   "Realice un restablecimiento de fábrica (Settings › General › Factory reset). Antes, cargue o descargue los registros de diagnóstico, porque el restablecimiento los borra junto con la cola y la configuración [oficial]. Requiere autorización del responsable del equipo [ACP]",
   "Si el error persiste, sustituya la placa base según la guía que corresponda a la fecha de fabricación: «Replacing the Form 4 motherboard (post 2024-11-15)» o «(pre 2024-11-15)» [oficial] [tecnico]"
  ],
  "soporte": "Cargue los registros de diagnóstico y contacte a Formlabs Support [oficial]. Nota: en el artículo fuente, los enlaces de este código apuntan a un sitio de pruebas de Formlabs; use las guías del sitio oficial [verificar]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C06-03"
 },
 {
  "id": "e-1-1-47",
  "codigo": "1.1.47",
  "en": "Could not home build platform",
  "es": "No se pudo llevar la plataforma a su posición de inicio",
  "comp": "Eje Z y final de carrera",
  "cat": "Control y motores (grupo 1)",
  "sint": "La plataforma no regresa a la parte superior del eje Z.",
  "significado": "La plataforma no volvió correctamente a su posición de inicio [oficial]",
  "causas": [
   "Obstrucción que impide que la plataforma llegue a la parte superior del eje Z [oficial]",
   "Cable del final de carrera del eje Z flojo [oficial]",
   "Final de carrera del eje Z dañado [oficial]"
  ],
  "comprobaciones": [
   "Busque obstrucciones en el recorrido del eje Z [oficial]"
  ],
  "procedimiento": [
   "Retire cualquier obstrucción [oficial]",
   "Inspeccione y reasiente el cable del final de carrera del eje Z según la guía «Replacing the Form 4 Z-axis limit switch», hasta «Step 2: Disconnect the Z-axis limit switch cable» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste, se debe sustituir el final de carrera del eje Z: contacte a Formlabs Support o al distribuidor autorizado para obtener el repuesto [oficial] [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-09"
 },
 {
  "id": "e-1-1-48",
  "codigo": "1.1.48",
  "en": "Could not home mixer",
  "es": "No se pudo llevar el mezclador a su posición de inicio",
  "comp": "Mezclador y su accionamiento",
  "cat": "Control y motores (grupo 1)",
  "sint": "El mezclador no regresa a los costados del tanque.",
  "significado": "El mezclador no volvió correctamente a su posición de inicio [oficial]",
  "causas": [
   "Obstrucción que impide que el mezclador llegue a los costados del tanque [oficial]",
   "Cable de la placa del codificador del mezclador flojo [oficial]",
   "Falla del conjunto de accionamiento del mezclador [oficial]"
  ],
  "comprobaciones": [
   "Busque obstrucciones en el recorrido del mezclador [oficial]"
  ],
  "procedimiento": [
   "Retire cualquier obstrucción [oficial]",
   "Inspeccione y reasiente el cable de la placa del codificador del mezclador según la guía «Replacing the Form 4 mixer drive assembly», hasta «Step 2: Unplug the mixer encoder board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya el conjunto de accionamiento del mezclador según la guía «Replacing the Form 4 mixer drive assembly» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-retirar-mezclador-05"
 },
 {
  "id": "e-1-3-1",
  "codigo": "1.3.1",
  "en": "Resin could not be heated",
  "es": "No se pudo calentar la resina",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "La resina no alcanza su temperatura objetivo y la impresión no avanza.",
  "significado": "La resina no alcanzó su temperatura objetivo después de cierto tiempo [oficial]",
  "causas": [
   "Temperatura ambiente inferior a 18 °C (64 °F) [oficial]",
   "Trabajo de impresión generado con una versión antigua de PreForm [oficial]",
   "Cable del calentador flojo o falla del calentador, que forma parte de la LPU [oficial]"
  ],
  "comprobaciones": [
   "Mida la temperatura ambiente junto a la impresora; debe superar 18 °C (64 °F) [oficial]"
  ],
  "procedimiento": [
   "Si el ambiente es frío, reubique la impresora o climatice el área [oficial]",
   "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo en la impresora [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]. Consulte también el artículo «Maintaining resin temperature» [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-3-3",
  "codigo": "1.3.3",
  "en": "Resin is overheated",
  "es": "La resina está sobrecalentada",
  "comp": "Calentador del tanque (LPU) y ventilación",
  "cat": "Calentador (grupo 3)",
  "sint": "La impresora informa que la resina superó su temperatura objetivo.",
  "significado": "La resina del tanque superó su temperatura objetivo [oficial]",
  "causas": [
   "Temperatura ambiente superior a 28 °C (82 °F) [oficial]",
   "Filtro de malla trasero, rejilla inferior o filtro del ventilador de la LPU obstruidos [oficial]",
   "Cable del calentador flojo o falla de la LPU [oficial]"
  ],
  "comprobaciones": [
   "Mida la temperatura ambiente; debe ser inferior a 28 °C (82 °F) [oficial]",
   "Revise el filtro de malla trasero y la rejilla inferior [oficial]"
  ],
  "procedimiento": [
   "Si el ambiente es caluroso, reubique la impresora o enfríe el área [oficial]",
   "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo en la impresora [oficial]. Deje enfriar el tanque 30 minutos o use otro tanque antes de reintentar [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y limpie el filtro de malla trasero: retírelo (se fija con imanes junto al interruptor), aspírelo y vuelva a colocarlo alineado con las rejillas [oficial]",
   "Compruebe que la rejilla del ventilador, en la parte inferior de la impresora, no tenga residuos ni resina curada [oficial]",
   "Inspeccione y limpie el filtro del ventilador de la LPU: guía «Replacing the Form 4 Light Processing Unit fan filter», hasta «Step 3: Removing the filter»; aspire el filtro. Si no puede limpiarse, sustitúyalo [oficial] [tecnico]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]. Consulte también el artículo «Maintaining resin temperature» [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-12"
 },
 {
  "id": "e-1-3-4",
  "codigo": "1.3.4",
  "en": "Heater is overheated",
  "es": "El calentador está sobrecalentado",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "La impresora indica que el calentador superó su rango seguro de funcionamiento.",
  "significado": "La temperatura del calentador superó su rango seguro. Detenga los trabajos en curso: continuar puede dañar la impresora y hacer fallar la impresión [oficial]",
  "causas": [
   "Las mismas que el error 1.3.3: ambiente caluroso, ventilación obstruida, cable o calentador defectuoso [oficial]"
  ],
  "comprobaciones": [
   "Detenga cualquier impresión en curso [oficial]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.3.3 [oficial]",
   "Inspeccione y limpie el filtro de malla trasero: retírelo (se fija con imanes junto al interruptor), aspírelo y vuelva a colocarlo alineado con las rejillas [oficial]",
   "Compruebe que la rejilla del ventilador, en la parte inferior de la impresora, no tenga residuos ni resina curada [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y limpie el filtro del ventilador de la LPU: guía «Replacing the Form 4 Light Processing Unit fan filter», hasta «Step 3: Removing the filter»; aspire el filtro. Si no puede limpiarse, sustitúyalo [oficial] [tecnico]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-3-5",
  "codigo": "1.3.5",
  "en": "Heater is not connected",
  "es": "El calentador no está conectado",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "La impresora no detecta el calentador.",
  "significado": "Es posible que el calentador no esté conectado. El calentador está en el marco del conjunto de la LPU [oficial]",
  "causas": [
   "Cable del calentador desconectado o flojo [oficial]",
   "Falla del calentador o de la LPU [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-3-6",
  "codigo": "1.3.6 / 1.3.7",
  "en": "Could not measure resin temperature",
  "es": "No se pudo medir la temperatura de la resina",
  "comp": "Sensor de temperatura de resina (IR)",
  "cat": "Calentador (grupo 3)",
  "sint": "La impresora no puede leer la temperatura de la resina y puede desactivar el calentador.",
  "significado": "La impresora no pudo medir la temperatura actual de la resina del tanque y puede tener que desactivar el calentador. La temperatura se mide con un sensor infrarrojo montado debajo de la LPU [oficial]",
  "causas": [
   "Cable del sensor de temperatura de resina flojo [oficial]",
   "Falla del sensor de temperatura de resina [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable del sensor de temperatura de resina según la guía «Replacing the Form 4 resin temperature sensor», hasta «Step 2: Disconnect the resin temperature sensor cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya el sensor de temperatura de resina según esa guía [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C30-02"
 },
 {
  "id": "e-1-3-8",
  "codigo": "1.3.8 / 1.3.9",
  "en": "Could not measure heater temperature",
  "es": "No se pudo medir la temperatura del calentador",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "La impresora no puede leer la temperatura del calentador.",
  "significado": "La impresora no pudo medir la temperatura actual del calentador, que está bajo el marco del conjunto de la LPU [oficial]",
  "causas": [
   "Cable del calentador flojo [oficial]",
   "Falla del calentador o de la LPU [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-3-10",
  "codigo": "1.3.10 / 1.3.11",
  "en": "Heater current is too high",
  "es": "La corriente del calentador es demasiado alta",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "El error aparece durante la preimpresión o la impresión.",
  "significado": "El calentador tuvo un problema durante la preimpresión o la impresión. El calentador está en el marco del conjunto de la LPU [oficial]",
  "causas": [
   "Falla del calentador o de su cableado [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos de los errores 1.3.8 y 1.3.9 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Los calentadores del tanque forman parte de la LPU. Inspeccione y reasiente el cable del calentador según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 3: Disconnect the tank heater cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-3-12",
  "codigo": "1.3.12",
  "en": "Heating resin to printing temperature",
  "es": "Calentando la resina a la temperatura de impresión",
  "comp": "Calentador del tanque (LPU)",
  "cat": "Calentador (grupo 3)",
  "sint": "Mensaje informativo mientras la impresora calienta la resina antes de imprimir.",
  "significado": "Informa que la impresora está calentando la resina del tanque. No indica necesariamente un problema [oficial]",
  "causas": [
   "Funcionamiento normal durante la preimpresión [oficial]",
   "Si se prolonga demasiado, posible problema del calentador [oficial]"
  ],
  "comprobaciones": [
   "Espere a que termine el calentamiento [oficial]",
   "Verifique que la temperatura ambiente esté entre 18 y 28 °C [oficial]"
  ],
  "procedimiento": [
   "Si la impresora no logra calentar la resina tras un tiempo prolongado, revise siguiendo los pasos de los errores del calentador, empezando por el 1.3.1 [oficial]"
  ],
  "soporte": "Solo si el calentamiento no termina y los pasos del error 1.3.1 no lo resuelven [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-4-1",
  "codigo": "1.4.1",
  "en": "Printer is out of level",
  "es": "La impresora está desnivelada",
  "comp": "Acelerómetro y nivelación",
  "cat": "Acelerómetro (grupo 4)",
  "sint": "La pantalla pide nivelar la impresora.",
  "significado": "Las impresoras SLA de Formlabs funcionan mejor perfectamente niveladas; la pantalla pide nivelar cuando es necesario [oficial]",
  "causas": [
   "Impresora desnivelada [oficial]",
   "Acelerómetro mal calibrado: el aviso aparece aunque la impresora esté nivelada [oficial]"
  ],
  "comprobaciones": [
   "Toque Settings › Tools › Level printer para ver el estado de nivelación [oficial]",
   "Compruebe con un nivel de burbuja sobre la LPU si la impresora está realmente nivelada [oficial]"
  ],
  "procedimiento": [
   "En la pantalla táctil, toque Settings › Tools › Level printer (Configuración › Herramientas › Nivelar impresora) para ver el estado de nivelación y siga las indicaciones con el disco de nivelación [oficial]",
   "Si el aviso aparece con la impresora físicamente nivelada, calibre el acelerómetro: Settings › Tools › Calibration › Accelerometer, con nivel de burbuja y disco de nivelación; no mueva la impresora durante la calibración [oficial]",
   "Si el error persiste, reinstale (reflash) el firmware; solo personal autorizado [oficial] [ACP]"
  ],
  "soporte": "Si los problemas de nivelación continúan, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "R-encender-01"
 },
 {
  "id": "e-1-4-2",
  "codigo": "1.4.2 / 1.4.3",
  "en": "Accelerometer is not connected",
  "es": "El acelerómetro no está conectado",
  "comp": "Acelerómetro",
  "cat": "Acelerómetro (grupo 4)",
  "sint": "La pantalla indica que no detecta el acelerómetro.",
  "significado": "Indica un problema con el acelerómetro de la impresora [oficial]",
  "causas": [
   "Problema del acelerómetro o de su conexión [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Reinstale (reflash) el firmware y vuelva a intentarlo; solo personal autorizado [oficial] [ACP]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "R-encender-01"
 },
 {
  "id": "e-1-4-7",
  "codigo": "1.4.7",
  "en": "Accelerometer recalibration failed",
  "es": "Falló la recalibración del acelerómetro",
  "comp": "Acelerómetro",
  "cat": "Acelerómetro (grupo 4)",
  "sint": "La rutina de calibración del acelerómetro termina con error.",
  "significado": "La rutina de calibración del acelerómetro falló [oficial]",
  "causas": [
   "Impresora desnivelada o en movimiento durante la calibración [oficial]",
   "Firmware desactualizado [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que la impresora esté nivelada y que nada la mueva [oficial]"
  ],
  "procedimiento": [
   "Asegúrese de que la impresora esté nivelada y quieta [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Repita la calibración (Settings › Tools › Calibration › Accelerometer) [oficial]"
  ],
  "soporte": "Si continúan los problemas de nivelación, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "R-encender-01"
 },
 {
  "id": "e-1-5-1",
  "codigo": "1.5.1",
  "en": "Backlight overheating",
  "es": "Sobrecalentamiento de la retroiluminación",
  "comp": "Unidad de retroiluminación y ventilación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La impresión se pausa hasta que la retroiluminación se enfría.",
  "significado": "La unidad de retroiluminación se está sobrecalentando. La impresión se reanuda cuando se enfría [oficial]",
  "causas": [
   "Ambiente demasiado caluroso [oficial]",
   "Filtro de malla trasero o rejilla inferior obstruidos [oficial]",
   "Cable de la retroiluminación flojo o unidad defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Mida la temperatura ambiente. El artículo dice «below 18 °C», pero las especificaciones de la Form 4 indican un rango de 18 a 28 °C y el error 1.3.3 usa 28 °C como límite; trate 28 °C como valor máximo y confirme con Formlabs [verificar]",
   "Revise el filtro de malla trasero y la rejilla inferior [oficial]"
  ],
  "procedimiento": [
   "Si el ambiente es caluroso, reubique la impresora o enfríe el área [oficial]",
   "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo en la impresora [oficial]. Deje enfriar la retroiluminación 30 minutos antes de reintentar [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y limpie el filtro de malla trasero: retírelo (se fija con imanes junto al interruptor), aspírelo y vuelva a colocarlo alineado con las rejillas [oficial]",
   "Compruebe que la rejilla del ventilador, en la parte inferior de la impresora, no tenga residuos ni resina curada [oficial]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-12"
 },
 {
  "id": "e-1-5-2",
  "codigo": "1.5.2",
  "en": "Backlight is not detected",
  "es": "No se detecta la retroiluminación",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La impresora no detecta la unidad de retroiluminación.",
  "significado": "No se pudo detectar la unidad de retroiluminación (Backlight Unit) [oficial]",
  "causas": [
   "Cable de la retroiluminación flojo [oficial]",
   "Unidad de retroiluminación defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-5-5",
  "codigo": "1.5.5",
  "en": "Backlight is not recognized",
  "es": "No se reconoce la retroiluminación",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La impresora no reconoce la unidad de retroiluminación.",
  "significado": "No se pudo reconocer la unidad de retroiluminación [oficial]",
  "causas": [
   "Cable flojo o unidad defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.5.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-5-6",
  "codigo": "1.5.6",
  "en": "Backlight is on too long",
  "es": "La retroiluminación estuvo encendida demasiado tiempo",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La impresora apaga la retroiluminación como autoprotección.",
  "significado": "La retroiluminación estuvo encendida más de cinco minutos y la impresora la apagó como mecanismo de autoprotección [oficial]",
  "causas": [
   "Trabajo de impresión generado con una versión antigua de PreForm [oficial]",
   "Cable flojo o unidad defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo en la impresora [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-5-7",
  "codigo": "1.5.7",
  "en": "Backlight is not responsive",
  "es": "La retroiluminación no responde",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La retroiluminación no responde a las órdenes de la impresora.",
  "significado": "La unidad de retroiluminación no respondió a una orden de la impresora [oficial]",
  "causas": [
   "Cable flojo o unidad defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.5.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-5-9",
  "codigo": "1.5.9 / 1.5.10",
  "en": "Could not measure backlight temperature",
  "es": "No se pudo medir la temperatura de la retroiluminación",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La impresora no puede leer la temperatura de la retroiluminación.",
  "significado": "La impresora no pudo medir la temperatura de la unidad de retroiluminación [oficial]",
  "causas": [
   "Cable flojo o unidad defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.5.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-5-11",
  "codigo": "1.5.11",
  "en": "Could not turn on backlight",
  "es": "No se pudo encender la retroiluminación",
  "comp": "Unidad de retroiluminación",
  "cat": "Retroiluminación (grupo 5)",
  "sint": "La retroiluminación no enciende.",
  "significado": "La impresora no pudo encender la unidad de retroiluminación [oficial]",
  "causas": [
   "Cable flojo, unidad defectuosa o bajo voltaje (véase 1.1.40) [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.5.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit», hasta «Step 5: Unhook the backlight driver cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la unidad de retroiluminación según la guía «Replacing the Form 4 Backlight Unit» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-03"
 },
 {
  "id": "e-1-6-2",
  "codigo": "1.6.2",
  "en": "Cartridge is missing",
  "es": "Falta el cartucho",
  "comp": "Cartucho de resina y lector RFID",
  "cat": "Consumibles (grupo 6)",
  "sint": "Se retiró el cartucho durante la impresión, o la impresora no lo detecta.",
  "significado": "Si se retira el cartucho durante la impresión, esta puede continuar un tiempo con la resina del tanque; la impresora muestra este error para indicarlo [oficial]",
  "causas": [
   "Cartucho retirado o mal insertado [oficial]",
   "Cartucho defectuoso [oficial]",
   "Cable o placa RFID del cartucho con fallas [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que el cartucho esté insertado [oficial]"
  ],
  "procedimiento": [
   "Vuelva a insertar el cartucho para continuar [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Pruebe con otro cartucho de resina, si dispone de uno [oficial]",
   "Pruebe el cartucho original en otra impresora, si dispone de una [oficial]",
   "Inspeccione y reasiente el cable RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board», hasta «Step 3: Disconnect the resin cartridge RFID cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-instalar-cartucho-03"
 },
 {
  "id": "e-1-6-3",
  "codigo": "1.6.3",
  "en": "Printing paused because of missing cartridge",
  "es": "Impresión pausada por falta de cartucho",
  "comp": "Cartucho de resina y lector RFID",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresión se pausa después de retirar el cartucho.",
  "significado": "Tras retirar el cartucho, la impresión continúa un tiempo con la resina del tanque y luego se pausa; este error indica esa pausa [oficial]",
  "causas": [
   "Cartucho retirado durante la impresión [oficial]",
   "Falla del cartucho o de su lector RFID [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que el cartucho esté insertado [oficial]"
  ],
  "procedimiento": [
   "Vuelva a insertar el cartucho para continuar [oficial]",
   "Si no se resuelve, siga los pasos del error 1.6.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Pruebe con otro cartucho de resina, si dispone de uno [oficial]",
   "Pruebe el cartucho original en otra impresora, si dispone de una [oficial]",
   "Inspeccione y reasiente el cable RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board», hasta «Step 3: Disconnect the resin cartridge RFID cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-instalar-cartucho-03"
 },
 {
  "id": "e-1-6-9",
  "codigo": "1.6.9",
  "en": "Tank is missing",
  "es": "Falta el tanque",
  "comp": "Tanque de resina y lector RFID",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora no detecta el tanque, o el tanque se retiró durante la impresión.",
  "significado": "Falta el tanque de resina o se retiró durante la impresión. La tabla de mantenimiento de Formlabs lo nombra «Error 1.6.9: Tank missing alert» [oficial]",
  "causas": [
   "Tanque retirado o con los pestillos sin cerrar [oficial]",
   "Tanque defectuoso [oficial]",
   "Cable o placa RFID del tanque con fallas [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que ambos pestillos del tanque estén completamente cerrados [oficial]",
   "Pruebe con otro tanque para saber si la falla está en el tanque o en la impresora [oficial]"
  ],
  "procedimiento": [
   "Vuelva a insertar el tanque y asegúrelo con los pestillos [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Pruebe con otro tanque, si dispone de uno [oficial]",
   "Pruebe el tanque original en otra impresora, si dispone de una [oficial]",
   "Inspeccione y reasiente el cable RFID del tanque según la guía «Replacing the Form 4 resin tank RFID board», hasta «Step 4: Disconnect the resin tank RFID cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa RFID del tanque según la guía «Replacing the Form 4 resin tank RFID board» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-6-10",
  "codigo": "1.6.10",
  "en": "Incorrect tank is inserted",
  "es": "Se insertó un tanque incorrecto",
  "comp": "Tanque de resina",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora rechaza el tanque porque su resina no coincide con la del trabajo.",
  "significado": "El tipo de resina registrado en el tanque no coincide con el que exige el trabajo [oficial]",
  "causas": [
   "Tanque asignado a otra resina [oficial]"
  ],
  "comprobaciones": [
   "Compare la resina del tanque con la del trabajo en PreForm [oficial]"
  ],
  "procedimiento": [
   "Retire el tanque y coloque uno que coincida con el trabajo [oficial]",
   "El botón Ignore (Ignorar) reprograma el tanque para la resina del trabajo. Hágalo solo si el tanque está limpio y sin resina, porque mezclar resinas puede dañar el tanque o afectar las impresiones [oficial]",
   "No reprograme tanques sin autorización del responsable del equipo y registre el cambio en el control de tanques [ACP]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-6-11",
  "codigo": "1.6.11",
  "en": "Tank has exceeded lifetime",
  "es": "El tanque superó su vida útil",
  "comp": "Tanque de resina",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora avisa que el tanque superó su vida útil recomendada.",
  "significado": "El tanque superó su vida útil recomendada. Considere sustituirlo para asegurar impresiones correctas [oficial]",
  "causas": [
   "Uso acumulado del tanque por encima de lo recomendado [oficial]"
  ],
  "comprobaciones": [
   "Inspeccione la película: sustitúyalo si presenta perforaciones, cortes, arrugas o surcos, desgaste que afecte la calidad o fallos que solo ocurren con ese tanque [oficial]"
  ],
  "procedimiento": [
   "Planifique la sustitución del tanque y del mezclador; Formlabs recomienda sustituir el mezclador cada vez que se sustituye el tanque [oficial]",
   "Registre la fecha y el motivo en el control de tanques [ACP]"
  ],
  "soporte": "No requiere soporte salvo dudas sobre daños del tanque [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-6-12",
  "codigo": "1.6.12",
  "en": "Tank is not locked",
  "es": "El tanque no está bloqueado",
  "comp": "Tanque de resina y pestillos",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora indica que el tanque no está asegurado con los pestillos.",
  "significado": "El tanque no está bloqueado en su sitio con los pestillos [oficial]",
  "causas": [
   "Pestillos sin cerrar [oficial]",
   "Pestillos dañados [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que ambos pestillos estén completamente cerrados [oficial]"
  ],
  "procedimiento": [
   "Presione los lados del tanque con los pulgares y cierre los pestillos [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Retire el tanque e inspeccione los pestillos en busca de daños [oficial]",
   "Si un pestillo está dañado, sustitúyalo según la guía «Replacing the Form 4 resin tank latch» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-instalar-impresora-08"
 },
 {
  "id": "e-1-6-14",
  "codigo": "1.6.14",
  "en": "Could not detect build platform",
  "es": "No se pudo detectar la plataforma",
  "comp": "Plataforma y émbolo de detección",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora no detecta la plataforma aunque esté instalada, o falta la plataforma.",
  "significado": "La impresora no pudo detectar una plataforma de impresión [oficial]",
  "causas": [
   "Plataforma ausente o mal asegurada [oficial]",
   "Émbolo de detección atascado dentro del soporte de la plataforma [oficial]",
   "Final de carrera en U dañado [oficial]",
   "Mango de la plataforma roto [oficial]"
  ],
  "comprobaciones": [
   "Retire la plataforma e inspeccione el émbolo de la esquina superior derecha del soporte de la plataforma [oficial]",
   "Compruebe que el final de carrera en U, detrás del émbolo, no esté dañado [oficial]"
  ],
  "procedimiento": [
   "Inserte y asegure una plataforma. Si tiene la certeza de que hay una plataforma limpia instalada, puede tocar Ignore [oficial]",
   "Si el émbolo es visible: empújelo con la mano. Si la impresora detecta la plataforma, pruebe con otra plataforma, si dispone de una [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Si el émbolo está atascado, se corrige con la herramienta de recorte del émbolo (plunger trim tool), impresa en una resina rígida como Grey, Tough 1500 o Rigid 10K (no en Elastic 50A ni Flexible 80A), con Settings › Tools › Move motors › Z Axis › Mid y alicates de corte al ras. El émbolo debe sobresalir de 4 a 5 mm [oficial] [tecnico]",
   "No corte el émbolo sin la herramienta de recorte: un corte excesivo inutiliza para siempre la detección de la plataforma [oficial]"
  ],
  "soporte": "Si el error persiste, contacte a Formlabs Support o al distribuidor autorizado [oficial]. Formlabs también puede suministrar la herramienta de recorte [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-08"
 },
 {
  "id": "e-1-6-27",
  "codigo": "1.6.27",
  "en": "Cartridge mismatch",
  "es": "El cartucho no coincide",
  "comp": "Cartucho de resina y lector RFID",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora pide insertar un cartucho que coincida con el trabajo.",
  "significado": "La impresora comprueba que la resina del tanque y la del cartucho coincidan con la del trabajo. Si no coinciden, muestra este error. El tipo de resina y el número de versión del material deben coincidir. Error exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Cartucho de otra resina o de otra versión de material [oficial]",
   "Trabajo generado para otra resina o versión [oficial]",
   "Falla del lector RFID del cartucho [oficial]"
  ],
  "comprobaciones": [
   "Compare la resina y la versión del cartucho con las del trabajo en PreForm [oficial]"
  ],
  "procedimiento": [
   "Inserte un cartucho con la misma resina y versión que el trabajo [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Actualice PreForm, regenere el trabajo de impresión y vuelva a cargarlo en la impresora [oficial]",
   "Pruebe con otro cartucho de resina, si dispone de uno [oficial]",
   "Pruebe el cartucho original en otra impresora, si dispone de una [oficial]",
   "Inspeccione y reasiente el cable RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board», hasta «Step 3: Disconnect the resin cartridge RFID cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa RFID del cartucho según la guía «Replacing the Form 4 resin cartridge RFID board» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "R-apagar-01"
 },
 {
  "id": "e-1-6-28",
  "codigo": "1.6.28",
  "en": "Cartridge has exceeded limit",
  "es": "El cartucho superó su límite",
  "comp": "Cartucho de resina",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora indica que el cartucho llegó al final de su vida útil.",
  "significado": "Cada cartucho contiene y puede dispensar de forma fiable un litro de resina. Cuando se supera esa vida útil, aparece este error. Exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Se dispensó el litro completo del cartucho [oficial]",
   "Aviso erróneo por falla de lectura [oficial]"
  ],
  "comprobaciones": [
   "Compruebe la resina restante en el cartucho [oficial]"
  ],
  "procedimiento": [
   "Deseche el cartucho según el procedimiento institucional de residuos y continúe con uno nuevo [oficial] [ACP]",
   "Reinicie la impresión cuando haya sustituido el cartucho agotado [oficial]",
   "Si el aviso es erróneo, siga los pasos del error 1.6.27 [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-instalar-cartucho-03"
 },
 {
  "id": "e-1-6-33",
  "codigo": "1.6.33",
  "en": "Unrecognized tank inserted",
  "es": "Se insertó un tanque no reconocido",
  "comp": "Tanque de resina y lector RFID",
  "cat": "Consumibles (grupo 6)",
  "sint": "La impresora no reconoce el tanque insertado.",
  "significado": "Formlabs tiene varios tipos de tanque para sus impresoras SLA; este error indica que la impresora no reconoció el tanque insertado [oficial]",
  "causas": [
   "Tanque no compatible o defectuoso [oficial]",
   "Cable o placa RFID del tanque con fallas [oficial]"
  ],
  "comprobaciones": [
   "Confirme que el tanque es un tanque de la Form 4 [oficial]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Pruebe con otro tanque, si dispone de uno [oficial]",
   "Pruebe el tanque original en otra impresora, si dispone de una [oficial]",
   "Inspeccione y reasiente la conexión RFID del tanque según la guía «Replacing the Form 4 resin tank RFID board» (la fuente remite a «Step 4: Remove the resin tank RFID board») [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa RFID del tanque según la guía «Replacing the Form 4 resin tank RFID board» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-7-2",
  "codigo": "1.7.2",
  "en": "Mixer detected debris",
  "es": "El mezclador detectó residuos",
  "comp": "Mezclador y plataforma",
  "cat": "Detección de residuos (grupo 7)",
  "sint": "El error aparece en la preimpresión, durante el raspado de la plataforma.",
  "significado": "El mezclador encontró residuos durante el raspado de la plataforma en la preimpresión [oficial]",
  "causas": [
   "Resina curada en la plataforma [oficial]",
   "Con la Form 4 Flex Build Platform: resina bajo la superficie de impresión, que la arquea y provoca una detección falsa [oficial]"
  ],
  "comprobaciones": [
   "Revise la plataforma; con la plataforma Flex, revise ambas caras de la superficie de impresión [oficial]"
  ],
  "procedimiento": [
   "Retire con un rascador la resina curada de la plataforma y vuelva a intentarlo [oficial]",
   "Con la plataforma Flex, limpie ambas caras de la superficie de impresión y compruebe que asiente plana [oficial]",
   "Si persiste, siga los pasos del error 1.1.6 [oficial]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C13-06"
 },
 {
  "id": "e-1-7-3",
  "codigo": "1.7.3",
  "en": "Build platform detected debris",
  "es": "La plataforma detectó residuos",
  "comp": "Plataforma y tanque",
  "cat": "Detección de residuos (grupo 7)",
  "sint": "El error aparece en la preimpresión, al bajar la plataforma al tanque.",
  "significado": "La plataforma encontró residuos al bajar hacia el tanque durante la preimpresión [oficial]",
  "causas": [
   "Resina curada en la plataforma o en el tanque [oficial]",
   "Resina bajo la superficie de la plataforma Flex [oficial]"
  ],
  "comprobaciones": [
   "Revise la plataforma y el tanque [oficial]"
  ],
  "procedimiento": [
   "Retire con un rascador la resina curada de la plataforma y vuelva a intentarlo [oficial]",
   "Si persiste, siga los pasos del error 1.1.7 [oficial]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-8-1",
  "codigo": "1.8.1",
  "en": "Mixer not detected",
  "es": "No se detecta el mezclador",
  "comp": "Mezclador y su accionamiento",
  "cat": "Mezclador (grupo 8)",
  "sint": "La impresora indica que no detecta el mezclador.",
  "significado": "La impresora no detectó el mezclador [oficial]",
  "causas": [
   "Mezclador sin insertar o sin trabar [oficial]",
   "Placa del codificador del mezclador mal conectada [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que el mezclador esté insertado y trabado [oficial]"
  ],
  "procedimiento": [
   "Inserte y trabe el mezclador [oficial]",
   "Inspeccione y reasiente la placa del codificador del mezclador según la guía «Replacing the Form 4 mixer drive assembly», hasta «Step 2: Unplug the mixer encoder board» [oficial] [tecnico]",
   "Si el error persiste, sustituya el conjunto de accionamiento del mezclador según la guía «Replacing the Form 4 mixer drive assembly» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-05"
 },
 {
  "id": "e-1-9-4",
  "codigo": "1.9.4",
  "en": "Could not measure resin level",
  "es": "No se pudo medir el nivel de resina",
  "comp": "Sensor LevelSense",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La impresora no puede medir la cantidad de resina del tanque.",
  "significado": "La impresora no pudo medir la cantidad de resina del tanque [oficial]",
  "causas": [
   "Burbujas en la resina [oficial]",
   "Obstrucción o gotas de resina en el sensor [oficial]",
   "Impresora desnivelada o sensor sin calibrar [oficial]",
   "Cable o placa LevelSense con fallas [oficial]"
  ],
  "comprobaciones": [
   "Reintente la impresión: si el error no se repite, pudo deberse a burbujas [oficial]",
   "Compruebe que nada obstruya el sensor de nivel de resina, ni sobre el sensor ni entre el sensor y el tanque. Está junto a la cámara y apunta hacia la esquina trasera izquierda del tanque [oficial]",
   "Busque gotas de resina en el sensor (puede necesitar un espejo para mirar hacia arriba). Si hay resina, límpiela con un paño sin pelusa humedecido con alcohol isopropílico (IPA) [oficial]"
  ],
  "procedimiento": [
   "Limpie el sensor si tiene resina [oficial]",
   "En la pantalla táctil, toque Settings › Tools › Level printer (Configuración › Herramientas › Nivelar impresora) para ver el estado de nivelación y siga las indicaciones con el disco de nivelación [oficial]",
   "Recalibre el sensor de nivel de resina (LevelSense) [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-10"
 },
 {
  "id": "e-1-9-5",
  "codigo": "1.9.5",
  "en": "Tank is overfilled with resin",
  "es": "El tanque tiene exceso de resina",
  "comp": "Tanque y sensor LevelSense",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La impresora avisa que el tanque está demasiado lleno.",
  "significado": "El tanque de resina tiene exceso de resina [oficial]",
  "causas": [
   "Exceso real de resina en el tanque [oficial]",
   "Lectura errónea por obstrucción, desnivel o falla del sensor [oficial]"
  ],
  "comprobaciones": [
   "Compare el nivel con la línea de llenado máximo del marco del tanque [oficial]",
   "Compruebe que nada obstruya el sensor de nivel de resina, ni sobre el sensor ni entre el sensor y el tanque. Está junto a la cámara y apunta hacia la esquina trasera izquierda del tanque [oficial]"
  ],
  "procedimiento": [
   "Retire pequeñas cantidades de resina con una jeringa o un vaso desechable pequeño y viértala en otro recipiente [oficial]",
   "Si el aviso es erróneo: En la pantalla táctil, toque Settings › Tools › Level printer (Configuración › Herramientas › Nivelar impresora) para ver el estado de nivelación y siga las indicaciones con el disco de nivelación [oficial]",
   "Recalibre el sensor de nivel de resina (LevelSense) [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-9-6",
  "codigo": "1.9.6",
  "en": "Not enough resin to finish print",
  "es": "No hay suficiente resina para terminar la impresión",
  "comp": "Cartucho, tanque y sensores de nivel",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "Aviso antes o durante la impresión; la impresora se pausa cuando el cartucho se vacía.",
  "significado": "El trabajo necesita más resina de la disponible en el tanque y el cartucho. Puede ser necesario cambiar el cartucho durante la impresión; la impresora se pausa con este error cuando el cartucho se vacía [oficial]",
  "causas": [
   "Resina insuficiente en el tanque y el cartucho [oficial]",
   "Lectura errónea del sensor de nivel o de la celda de carga [oficial]"
  ],
  "comprobaciones": [
   "Confirme que el tanque y el cartucho tengan resina suficiente [oficial]",
   "Pruebe con otro cartucho, si dispone de uno [oficial]"
  ],
  "procedimiento": [
   "Asegure resina suficiente o tenga listo un cartucho de reemplazo [oficial]",
   "En la pantalla táctil, toque Settings › Tools › Level printer (Configuración › Herramientas › Nivelar impresora) para ver el estado de nivelación y siga las indicaciones con el disco de nivelación [oficial]",
   "Recalibre el sensor de nivel de resina (LevelSense) [oficial]",
   "Recalibre la celda de carga del piso del cartucho [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Inspeccione y reasiente los cables del piso del cartucho según la guía «Replacing the Form 4 cartridge floor», hasta «Step 2: Disconnect the dispense motor and load cell cables» [oficial] [tecnico]",
   "Sustituya la placa LevelSense o el piso del cartucho si el problema continúa [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "HER-01"
 },
 {
  "id": "e-1-9-7",
  "codigo": "1.9.7",
  "en": "Printing paused due to low resin",
  "es": "Impresión pausada por resina baja",
  "comp": "Dispensado (cartucho y LevelSense)",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La impresión se pausa para rellenar el tanque.",
  "significado": "El sistema LevelSense mide la resina del tanque y dispensa resina del cartucho cuando el nivel baja. Este error indica que la impresora se pausó para rellenar el tanque [oficial]",
  "causas": [
   "Cartucho vacío o tapa de ventilación cerrada [oficial]",
   "Válvula de mordida (bite valve) del cartucho que no abre [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que el cartucho no esté vacío y que la tapa de ventilación esté abierta [oficial]",
   "Revise la válvula de mordida de la parte inferior del cartucho: debe abrirse al presionarla [oficial]"
  ],
  "procedimiento": [
   "Abra la tapa de ventilación o sustituya el cartucho vacío [oficial]",
   "Si se repite, siga los pasos del error 1.9.6 [oficial]"
  ],
  "soporte": "Si el mensaje se repite tras los pasos del error 1.9.6, contacte a soporte [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-07"
 },
 {
  "id": "e-1-9-13",
  "codigo": "1.9.13 / 1.9.14 / 1.9.15 / 1.9.19",
  "en": "LevelSense recalibration distance errors",
  "es": "Errores de distancia en la recalibración de LevelSense",
  "comp": "Sensor LevelSense",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La recalibración de LevelSense termina con uno de estos códigos.",
  "significado": "En la Form 4, LevelSense mide la distancia del sensor a la resina líquida. Si no puede medirla o queda fuera del rango esperado durante la recalibración, aparece uno de estos errores [oficial]",
  "causas": [
   "Falta la tarjeta de plástico bajo el sensor durante la recalibración [oficial]",
   "Obstrucción o contaminación con resina en el sensor [oficial]",
   "Cable o placa LevelSense con fallas [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que haya una tarjeta de plástico plana sobre la LPU, debajo del sensor, como indica la pantalla [oficial]",
   "Compruebe que nada obstruya el sensor de nivel de resina, ni sobre el sensor ni entre el sensor y el tanque. Está junto a la cámara y apunta hacia la esquina trasera izquierda del tanque [oficial]",
   "Busque gotas de resina en el sensor (puede necesitar un espejo para mirar hacia arriba). Si hay resina, límpiela con un paño sin pelusa humedecido con alcohol isopropílico (IPA) [oficial]"
  ],
  "procedimiento": [
   "Coloque la tarjeta y repita la recalibración [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-10"
 },
 {
  "id": "e-1-9-16",
  "codigo": "1.9.16 / 1.9.17 / 1.9.18",
  "en": "LevelSense temperature errors",
  "es": "Errores de temperatura de LevelSense",
  "comp": "Sensor LevelSense",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La recalibración de LevelSense termina con uno de estos códigos.",
  "significado": "LevelSense también mide la temperatura ambiente para medir con exactitud el nivel. Si durante la recalibración no puede medirla o está fuera del rango esperado, aparece uno de estos errores [oficial]",
  "causas": [
   "Temperatura ambiente alrededor de la placa LevelSense fuera de 10 a 40 °C (50 a 104 °F) [oficial]",
   "Cable o placa LevelSense con fallas [oficial]"
  ],
  "comprobaciones": [
   "Mida la temperatura ambiente junto a la impresora [oficial]"
  ],
  "procedimiento": [
   "Asegure de 10 a 40 °C alrededor de la placa LevelSense; reubique la impresora o climatice el área si es necesario [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-10"
 },
 {
  "id": "e-1-9-20",
  "codigo": "1.9.20",
  "en": "Filling tank",
  "es": "Llenando el tanque",
  "comp": "Dispensado (cartucho)",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "Mensaje informativo mientras la impresora llena el tanque.",
  "significado": "Informa que la impresora está llenando el tanque de resina. No indica necesariamente un problema [oficial]",
  "causas": [
   "Funcionamiento normal [oficial]",
   "Si se prolonga, problema de dispensado del cartucho [oficial]"
  ],
  "comprobaciones": [
   "Si la etapa Filling se prolonga sin dispensar, compruebe que la tapa de ventilación esté abierta [oficial]",
   "Con guantes de nitrilo, cierre la tapa, retire el cartucho y presione varias veces la válvula de mordida contra la carcasa hasta que se abra [oficial]"
  ],
  "procedimiento": [
   "Si la impresora no llena el tanque tras un tiempo prolongado, revise el cartucho como en los errores de dispensado (1.9.23) [oficial]"
  ],
  "soporte": "Si no logra abrir la válvula de mordida, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-07"
 },
 {
  "id": "e-1-9-21",
  "codigo": "1.9.21",
  "en": "Could not determine offset",
  "es": "No se pudo determinar el desplazamiento",
  "comp": "Piso del cartucho (celda de carga)",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La calibración de la celda de carga del piso del cartucho falla.",
  "significado": "Las lecturas del sensor del cartucho no fueron estables durante la calibración de la celda de carga del piso del cartucho [oficial]",
  "causas": [
   "Objetos apoyados sobre el piso del cartucho [oficial]",
   "Cables o piso del cartucho con fallas [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que no haya nada sobre el piso del cartucho [oficial]"
  ],
  "procedimiento": [
   "Retire cualquier objeto y repita la calibración del piso del cartucho [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente los cables del piso del cartucho según la guía «Replacing the Form 4 cartridge floor», hasta «Step 2: Disconnect the dispense motor and load cell cables» [oficial] [tecnico]",
   "Si el error persiste, sustituya el piso del cartucho según la guía «Replacing the Form 4 cartridge floor» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C09-04"
 },
 {
  "id": "e-1-9-22",
  "codigo": "1.9.22",
  "en": "Cartridge is empty",
  "es": "El cartucho está vacío",
  "comp": "Cartucho y piso del cartucho",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La impresora indica que el cartucho no tiene resina.",
  "significado": "El cartucho no tiene más resina. Cada cartucho dispensa de forma fiable un litro. Exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Cartucho agotado [oficial]",
   "Lectura errónea de la celda de carga o del piso del cartucho [oficial]"
  ],
  "comprobaciones": [
   "Compruebe si el cartucho realmente está vacío [oficial]"
  ],
  "procedimiento": [
   "Deseche el cartucho según el procedimiento institucional y continúe con uno nuevo [oficial] [ACP]",
   "Si el cartucho no está vacío: Pruebe con otro cartucho de resina, si dispone de uno [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Recalibre la celda de carga del piso del cartucho [oficial]",
   "Inspeccione y reasiente los cables del piso del cartucho según la guía «Replacing the Form 4 cartridge floor», hasta «Step 2: Disconnect the dispense motor and load cell cables» [oficial] [tecnico]",
   "Si el error persiste, sustituya el piso del cartucho según la guía «Replacing the Form 4 cartridge floor» [oficial] [tecnico]",
   "La impresora también puede dejar de dispensar sin mostrar error; aplique estos mismos pasos [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-instalar-cartucho-03"
 },
 {
  "id": "e-1-9-23",
  "codigo": "1.9.23",
  "en": "Cartridge is dispensing slowly",
  "es": "El cartucho dispensa lentamente",
  "comp": "Cartucho y piso del cartucho",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "La resina se dispensa más lento de lo esperado, con o sin mensaje.",
  "significado": "La resina sale del cartucho más lento de lo esperado. Si el cartucho no está vacío, un problema del cartucho puede impedir el dispensado. Exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Válvula de mordida hinchada con las resinas más recientes de la familia Tough, sobre todo al final del cartucho [oficial]",
   "Válvula de mordida que no abre [oficial]",
   "Resina sin mezclar o temperatura fuera de 18 a 28 °C [oficial]",
   "Cables o piso del cartucho con fallas [oficial]"
  ],
  "comprobaciones": [
   "Revise la válvula de mordida: debe abrirse al presionarla [oficial]",
   "Verifique que la temperatura de la impresora y del almacén de resina esté entre 18 y 28 °C (64 a 82 °F) [oficial]"
  ],
  "procedimiento": [
   "Con resinas de la familia Tough, imprima e instale la calza para cartuchos (cartridge shim), en especial si apareció el error 1.227.5 [oficial]",
   "Agite el cartucho para mezclar bien la resina [oficial]",
   "Pruebe con otro cartucho de resina, si dispone de uno [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente los cables del piso del cartucho según la guía «Replacing the Form 4 cartridge floor», hasta «Step 2: Disconnect the dispense motor and load cell cables» [oficial] [tecnico]",
   "Si el error persiste, sustituya el piso del cartucho según la guía «Replacing the Form 4 cartridge floor» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-07"
 },
 {
  "id": "e-1-9-24",
  "codigo": "1.9.24",
  "en": "Printing paused due to low resin",
  "es": "Impresión pausada por resina baja (Open Material Mode)",
  "comp": "Dispensado (Open Material Mode)",
  "cat": "Dispensado de resina (grupo 9)",
  "sint": "En Open Material Mode, la impresión se pausa para rellenar el tanque a mano.",
  "significado": "Las impresoras con Open Material Mode no dispensan automáticamente desde el cartucho. Este error indica que la impresora se pausó para que el usuario rellene el tanque manualmente [oficial]",
  "causas": [
   "Nivel bajo en el tanque durante una impresión con Open Material Mode [oficial]",
   "Lectura errónea de nivel [oficial]"
  ],
  "comprobaciones": [
   "Compruebe el nivel de resina del tanque [oficial]"
  ],
  "procedimiento": [
   "Rellene el tanque manualmente sin superar la línea de llenado máximo [oficial]",
   "Si se repite: En la pantalla táctil, toque Settings › Tools › Level printer (Configuración › Herramientas › Nivelar impresora) para ver el estado de nivelación y siga las indicaciones con el disco de nivelación [oficial]",
   "Recalibre el sensor de nivel de resina (LevelSense) [oficial]",
   "Recalibre la celda de carga del piso del cartucho [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable de la placa LevelSense según la guía «Replacing the Form 4 LevelSense board», hasta «Step 2: Disconnect the LevelSense board cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa LevelSense según la guía «Replacing the Form 4 LevelSense board»; el repuesto está en la tienda de Formlabs [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-03"
 },
 {
  "id": "e-1-10-1",
  "codigo": "1.10.1 / 1.10.4",
  "en": "LPU is not connected",
  "es": "La LPU no está conectada",
  "comp": "Light Processing Unit (LPU)",
  "cat": "Light Processing Unit (grupo 10)",
  "sint": "La impresora indica que la LPU no está conectada.",
  "significado": "La Light Processing Unit (LPU) no está conectada [oficial]",
  "causas": [
   "Cable HDMI de la LPU flojo [oficial]",
   "Módulo SOM mal asentado [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable HDMI según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 2: Unplug the HDMI cable» [oficial] [tecnico]",
   "Reasiente el módulo SOM (System on Module) según la guía «Replacing the Form 4 SOM», hasta «Step 8: Remove the SOM» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C30-02"
 },
 {
  "id": "e-1-10-3",
  "codigo": "1.10.3",
  "en": "LPU is not detected",
  "es": "No se detecta la LPU",
  "comp": "Light Processing Unit (LPU)",
  "cat": "Light Processing Unit (grupo 10)",
  "sint": "La impresora no detecta la LPU.",
  "significado": "No se pudo detectar la Light Processing Unit (LPU) [oficial]",
  "causas": [
   "Cable HDMI flojo o SOM mal asentado [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos de los errores 1.10.1 y 1.10.4 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable HDMI según la guía «Replacing the Form 4 Light Processing Unit», hasta «Step 2: Unplug the HDMI cable» [oficial] [tecnico]",
   "Reasiente el módulo SOM (System on Module) según la guía «Replacing the Form 4 SOM», hasta «Step 8: Remove the SOM» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-10-5",
  "codigo": "1.10.5",
  "en": "Could not load print file",
  "es": "No se pudo cargar el archivo de impresión",
  "comp": "Trabajo de impresión",
  "cat": "Light Processing Unit (grupo 10)",
  "sint": "La impresora no puede cargar el trabajo enviado.",
  "significado": "Hay un problema con un archivo del trabajo cargado [oficial]",
  "causas": [
   "Archivo dañado o generado con una versión de PreForm incompatible con el firmware [oficial]"
  ],
  "comprobaciones": [
   "Compruebe las versiones de PreForm y del firmware (capítulo 32) [oficial]"
  ],
  "procedimiento": [
   "Actualice PreForm y el firmware de la impresora (actualización autorizada) y vuelva a cargar el trabajo [oficial] [ACP]"
  ],
  "soporte": "Si persiste con versiones actualizadas, contacte a soporte con el archivo FORM [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-10-8",
  "codigo": "1.10.8",
  "en": "LPU has exceeded lifetime",
  "es": "La LPU superó su vida útil",
  "comp": "Light Processing Unit (LPU)",
  "cat": "Light Processing Unit (grupo 10)",
  "sint": "La impresora avisa que la LPU superó su vida útil recomendada.",
  "significado": "La LPU se usó más allá de su vida útil recomendada. Seguir imprimiendo puede provocar fallos de impresión [oficial]",
  "causas": [
   "Uso acumulado de la LPU por encima de lo recomendado [oficial]"
  ],
  "comprobaciones": [
   "Registre el aviso y revise la calidad de las impresiones recientes [ACP]"
  ],
  "procedimiento": [
   "Sustituya la LPU según la guía «Replacing the Form 4 Light Processing Unit» [oficial] [tecnico]",
   "Después de sustituirla, compruebe la óptica (Settings › Tools › Inspect optics), alinee la plataforma (Settings › Tools › Align build platform) y haga una impresión de prueba [oficial] [tecnico]"
  ],
  "soporte": "Coordine la compra del repuesto y la intervención con el técnico autorizado o el distribuidor [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C01-04"
 },
 {
  "id": "e-1-12-2",
  "codigo": "1.12.2",
  "en": "Camera is not connected",
  "es": "La cámara no está conectada",
  "comp": "Cámara",
  "cat": "Cámara (grupo 12)",
  "sint": "La impresora indica que la cámara no está conectada.",
  "significado": "La cámara, que toma las fotos posteriores a la impresión, no está conectada. Si la desconectó o retiró a propósito, ignore el mensaje [oficial]",
  "causas": [
   "Cámara desconectada a propósito [oficial]",
   "Cable plano de la cámara flojo o cámara defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Confirme si la cámara se desconectó por decisión institucional (por ejemplo, por privacidad) [ACP] [verificar]"
  ],
  "procedimiento": [
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable plano de la cámara según la guía «Replacing the Form 4 camera», hasta «Step 1: Disconnect the camera ribbon cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la cámara según la guía «Replacing the Form 4 camera» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C08-06"
 },
 {
  "id": "e-1-12-3",
  "codigo": "1.12.3",
  "en": "Photo capture failed",
  "es": "Falló la captura de la foto",
  "comp": "Cámara",
  "cat": "Cámara (grupo 12)",
  "sint": "La cámara no toma la foto posterior a la impresión.",
  "significado": "La cámara no pudo tomar una foto [oficial]",
  "causas": [
   "Cable plano flojo o cámara defectuosa [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.12.2 [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Verifique que el firmware esté actualizado; si ya lo está, reinstale manualmente el paquete de firmware más reciente. Solo personal autorizado, según el capítulo 32 [oficial] [ACP]",
   "Inspeccione y reasiente el cable plano de la cámara según la guía «Replacing the Form 4 camera», hasta «Step 1: Disconnect the camera ribbon cable» [oficial] [tecnico]",
   "Si el error persiste, sustituya la cámara según la guía «Replacing the Form 4 camera» [oficial] [tecnico]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C08-06"
 },
 {
  "id": "e-1-13-1",
  "codigo": "1.13.1",
  "en": "Build platform detected debris",
  "es": "La plataforma detectó residuos (fase de compresión)",
  "comp": "Plataforma y tanque",
  "cat": "Fase de compresión (grupo 13)",
  "sint": "La impresión se detiene durante el descenso de la plataforma en una capa.",
  "significado": "La fase de compresión (squish) de cada capa es el descenso de la plataforma hacia el tanque. Este error indica que se detectaron residuos en el tanque o en la plataforma durante esa fase [oficial]",
  "causas": [
   "Residuos en el tanque o en la plataforma [oficial]"
  ],
  "comprobaciones": [
   "Inspeccione el tanque y la plataforma [oficial]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.1.7: limpie el tanque, imprima una lámina de limpieza, filtre la resina, revise la plataforma, alinéela y pruebe con otro tanque [oficial]"
  ],
  "soporte": "Si el mensaje se repite, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C33-02"
 },
 {
  "id": "e-1-15-1",
  "codigo": "1.15.1",
  "en": "Could not load print job",
  "es": "No se pudo cargar el trabajo de impresión",
  "comp": "Trabajo de impresión",
  "cat": "Estado de impresión (grupo 15)",
  "sint": "La impresora no carga el trabajo enviado.",
  "significado": "Hay un problema con el trabajo de impresión cargado [oficial]",
  "causas": [
   "Trabajo dañado o incompatible con el firmware [oficial]"
  ],
  "comprobaciones": [
   "Compruebe las versiones de PreForm y del firmware [oficial]"
  ],
  "procedimiento": [
   "Actualice PreForm y el firmware de la impresora (actualización autorizada) y vuelva a cargar el trabajo [oficial] [ACP]"
  ],
  "soporte": "Si persiste con versiones actualizadas, contacte a soporte con el archivo FORM [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-15-2",
  "codigo": "1.15.2",
  "en": "Job already printing",
  "es": "Ya hay un trabajo en impresión",
  "comp": "Trabajo de impresión",
  "cat": "Estado de impresión (grupo 15)",
  "sint": "Un trabajo nuevo no se inicia.",
  "significado": "El trabajo nuevo no se inició porque ya había uno en curso [oficial]",
  "causas": [
   "Otro trabajo en curso [oficial]",
   "Estado interno incorrecto si no hay trabajos en curso [oficial]"
  ],
  "comprobaciones": [
   "Compruebe en la pantalla si hay un trabajo en curso [oficial]"
  ],
  "procedimiento": [
   "Espere a que termine la impresión actual antes de iniciar otra [oficial]",
   "Si no hay trabajos en curso, reinicie la impresora, reinstale el firmware (personal autorizado) y vuelva a intentarlo [oficial] [ACP]"
  ],
  "soporte": "Si persiste sin trabajos en curso, contacte a soporte [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-15-3",
  "codigo": "1.15.3",
  "en": "Print job is invalid",
  "es": "El trabajo de impresión no es válido",
  "comp": "Trabajo de impresión",
  "cat": "Estado de impresión (grupo 15)",
  "sint": "La impresora rechaza el trabajo cargado.",
  "significado": "Hay un problema con el trabajo cargado. Pudo generarse con una versión de PreForm incompatible con el firmware de la impresora [oficial]",
  "causas": [
   "Versión de PreForm incompatible con el firmware [oficial]"
  ],
  "comprobaciones": [
   "Compare la versión de PreForm (Help › About PreForm) con la compatibilidad indicada en las notas de versión del firmware [oficial]"
  ],
  "procedimiento": [
   "Actualice PreForm y el firmware de la impresora (actualización autorizada) y vuelva a cargar el trabajo [oficial] [ACP]"
  ],
  "soporte": "Si persiste con versiones compatibles, contacte a soporte [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-15-5",
  "codigo": "1.15.5",
  "en": "Fit tuning incompatible",
  "es": "Ajuste de encaje (Fit Tuning) incompatible",
  "comp": "Trabajo de impresión y Fit Tuning",
  "cat": "Estado de impresión (grupo 15)",
  "sint": "La impresora no inicia un trabajo cargado antes de modificar Fit Tuning.",
  "significado": "Los valores de Fit Tuning de la impresora se modificaron después de cargar este trabajo [oficial]",
  "causas": [
   "Cambio de los valores de Fit Tuning tras cargar el trabajo [oficial]"
  ],
  "comprobaciones": [
   "Revise si alguien modificó Fit Tuning recientemente y regístrelo en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Vuelva a cargar el trabajo desde PreForm [oficial]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C21-03"
 },
 {
  "id": "e-1-15-6",
  "codigo": "1.15.6",
  "en": "Not enough storage space to print",
  "es": "No hay espacio de almacenamiento suficiente para imprimir",
  "comp": "Almacenamiento interno",
  "cat": "Estado de impresión (grupo 15)",
  "sint": "La impresora no puede guardar los datos del trabajo.",
  "significado": "No hay almacenamiento suficiente para guardar los datos de impresión, aun después de borrar automáticamente trabajos del historial [oficial]",
  "causas": [
   "Cola con muchos trabajos o trabajos con timelapse [oficial]"
  ],
  "comprobaciones": [
   "Revise la cola (Queue) de la impresora [oficial]"
  ],
  "procedimiento": [
   "Elimine trabajos de la cola y vuelva a cargar el trabajo desde PreForm sin la función de timelapse [oficial]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-20-1",
  "codigo": "1.20.1",
  "en": "Check resin container",
  "es": "Revise el contenedor de resina",
  "comp": "Resin Pumping System (opcional)",
  "cat": "Resin Pumping System (grupo 20)",
  "sint": "La bomba de resina deja de alimentar la impresora.",
  "significado": "El Resin Pumping System bombea resina desde un contenedor de 5 L. Si el contenedor está vacío, sustitúyalo para continuar; si no lo está, puede haber un problema con la tarjeta de resina insertada en la bomba [oficial]",
  "causas": [
   "Contenedor de 5 L vacío [oficial]",
   "Problema con la tarjeta de resina de la bomba [oficial]"
  ],
  "comprobaciones": [
   "Compruebe si el contenedor está vacío [oficial]",
   "Confirme si la institución usa el Resin Pumping System [verificar]"
  ],
  "procedimiento": [
   "Sustituya el contenedor vacío para continuar [oficial]"
  ],
  "soporte": "Si el contenedor no está vacío, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-01"
 },
 {
  "id": "e-1-20-4",
  "codigo": "1.20.4",
  "en": "Resin pump is not connected",
  "es": "La bomba de resina no está conectada",
  "comp": "Resin Pumping System (opcional)",
  "cat": "Resin Pumping System (grupo 20)",
  "sint": "La impresora reconoce la bomba pero no se comunica con ella.",
  "significado": "El Resin Pumping System se comunica con la impresora por USB. La impresora reconoció la bomba por el sensor RFID del cartucho, pero no pudo comunicarse con ella por el cable USB [oficial]",
  "causas": [
   "Cable USB-C flojo o defectuoso [oficial]",
   "SOM mal asentado [oficial]",
   "Firmware de la bomba desactualizado [oficial]"
  ],
  "comprobaciones": [
   "Compruebe la conexión del cable USB-C de la bomba [oficial]"
  ],
  "procedimiento": [
   "Inspeccione y reasiente el cable USB-C de la bomba y compruebe que esté completamente enchufado en la impresora [oficial]",
   "Reasiente el módulo SOM según la guía «Replacing the Form 4 SOM» [oficial] [tecnico]",
   "Sustituya el cable USB-C según la guía «Replacing the Form 4 Resin Pumping System USB-C cable», con un cable de terceros que transmita energía y datos [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Con la bomba conectada a la impresora, actualice el firmware (actualización autorizada) [oficial] [ACP]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-04"
 },
 {
  "id": "e-1-20-6",
  "codigo": "1.20.6",
  "en": "Could not update resin pump firmware",
  "es": "No se pudo actualizar el firmware de la bomba de resina",
  "comp": "Resin Pumping System (opcional)",
  "cat": "Resin Pumping System (grupo 20)",
  "sint": "Falla la actualización del firmware de la bomba.",
  "significado": "La impresora intentó actualizar el firmware de la bomba y falló. Puede ocurrir si la bomba se desconecta durante la actualización [oficial]",
  "causas": [
   "Bomba desconectada durante la actualización [oficial]"
  ],
  "comprobaciones": [
   "No desconecte la bomba durante una actualización [oficial]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.20.4 [oficial]",
   "Inspeccione y reasiente el cable USB-C de la bomba y compruebe que esté completamente enchufado en la impresora [oficial]",
   "Reasiente el módulo SOM según la guía «Replacing the Form 4 SOM» [oficial] [tecnico]",
   "Sustituya el cable USB-C según la guía «Replacing the Form 4 Resin Pumping System USB-C cable», con un cable de terceros que transmita energía y datos [oficial]",
   "Reinicie la impresora: apáguela con el interruptor trasero, espere al menos 30 segundos y vuelva a encenderla [oficial]",
   "Con la bomba conectada a la impresora, actualice el firmware (actualización autorizada) [oficial] [ACP]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-04"
 },
 {
  "id": "e-1-20-14",
  "codigo": "1.20.14",
  "en": "Resin pump connection problem",
  "es": "Problema de conexión de la bomba de resina",
  "comp": "Resin Pumping System (opcional)",
  "cat": "Resin Pumping System (grupo 20)",
  "sint": "Comunicación intermitente o fallida con la bomba.",
  "significado": "Hay un problema con la conexión a la bomba de resina [oficial]",
  "causas": [
   "Bomba conectada mediante un concentrador (hub), un adaptador u otro accesorio USB [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que la bomba esté conectada directamente a la impresora con su cable USB integrado [oficial]"
  ],
  "procedimiento": [
   "Conecte la bomba directamente con el cable USB integrado; no use concentradores, adaptadores ni accesorios USB [oficial]",
   "Si persiste, siga los pasos del error 1.20.4 [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-04"
 },
 {
  "id": "e-1-20-15",
  "codigo": "1.20.15",
  "en": "Resin pump power problem",
  "es": "Problema de alimentación de la bomba de resina",
  "comp": "Resin Pumping System (opcional)",
  "cat": "Resin Pumping System (grupo 20)",
  "sint": "La bomba no recibe la energía adecuada.",
  "significado": "Hay un problema con la energía que recibe la bomba de resina [oficial]",
  "causas": [
   "Cable USB-C defectuoso o falla de la bomba [oficial]"
  ],
  "comprobaciones": [
   "Compruebe la conexión del cable USB-C [oficial]"
  ],
  "procedimiento": [
   "Siga los mismos pasos del error 1.20.4 [oficial]",
   "Si el error persiste, sustituya la bomba de resina [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-04"
 },
 {
  "id": "e-1-22-1",
  "codigo": "1.22.1",
  "en": "Tank color mismatch",
  "es": "El color del tanque no coincide",
  "comp": "Tanque (Color Resin)",
  "cat": "Color Resin (grupo 22)",
  "sint": "La impresora rechaza el tanque porque el color de su resina no coincide con el del trabajo.",
  "significado": "El color de la resina del tanque no coincide con el que exige el trabajo [oficial]",
  "causas": [
   "Tanque asignado a otro color de Color Resin [oficial]"
  ],
  "comprobaciones": [
   "Compare el color del tanque con el del trabajo [oficial]"
  ],
  "procedimiento": [
   "Retire el tanque y coloque uno que coincida con el trabajo [oficial]",
   "El botón Ignore reprograma el tanque para el color del trabajo; úselo solo con autorización y con el tanque limpio [oficial] [ACP]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-05"
 },
 {
  "id": "e-1-22-2",
  "codigo": "1.22.2",
  "en": "Cartridge color mismatch",
  "es": "El color del cartucho no coincide",
  "comp": "Cartucho (Color Resin)",
  "cat": "Color Resin (grupo 22)",
  "sint": "La impresora pide un cartucho del color del trabajo.",
  "significado": "El color de la resina del cartucho no coincide con el que exige el trabajo. Exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Cartucho de otro color [oficial]"
  ],
  "comprobaciones": [
   "Compare el color del cartucho con el del trabajo [oficial]"
  ],
  "procedimiento": [
   "Retire el cartucho y coloque uno que coincida con el trabajo [oficial]",
   "Si no se resuelve, siga los pasos del error 1.6.27 [oficial]"
  ],
  "soporte": "Si el error persiste después de los pasos anteriores, contacte a Formlabs Support o al distribuidor autorizado y adjunte fotos del mensaje y los registros de diagnóstico [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-05"
 },
 {
  "id": "e-1-227-1",
  "codigo": "1.227.1",
  "en": "Resin cartridge is incompatible",
  "es": "El cartucho de resina es incompatible",
  "comp": "Cartucho y modelo de impresora",
  "cat": "Consumibles (grupo 227)",
  "sint": "La impresora rechaza el cartucho.",
  "significado": "La resina del cartucho es incompatible con la impresora: ocurre cuando se inserta una resina para aplicaciones biocompatibles en una Form 4 en lugar de una Form 4B. Exclusivo de la generación Form 4 [oficial]",
  "causas": [
   "Resina biocompatible insertada en una Form 4, que no imprime materiales biocompatibles [oficial]"
  ],
  "comprobaciones": [
   "Confirme el modelo en Settings › General › About this printer, campo Model [oficial]",
   "Confirme el modelo de la impresora institucional [verificar]"
  ],
  "procedimiento": [
   "Si el cartucho se insertó en la impresora equivocada, páselo a la impresora correcta [oficial]",
   "La alternativa oficial es registrar en la impresora una licencia vitalicia de materiales biocompatibles, según la configuración de la Form 4B; requiere decisión institucional [oficial] [ACP]"
  ],
  "soporte": "Consulte con el distribuidor autorizado si necesita imprimir materiales biocompatibles [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "R-apagar-01"
 },
 {
  "id": "e-1-227-5",
  "codigo": "1.227.5",
  "en": "Cartridge check recommended",
  "es": "Se recomienda revisar el cartucho",
  "comp": "Cartucho de resina (familia Tough)",
  "cat": "Consumibles (grupo 227)",
  "sint": "Aviso tras 50 ciclos de dispensado del cartucho; el dispensado puede ser más lento.",
  "significado": "Las resinas más recientes de la familia Tough hinchan con el tiempo la válvula de mordida del cartucho y hacen más lento el dispensado. En un número limitado de casos, la válvula puede desprenderse y provocar un derrame importante. El aviso aparece cuando el cartucho cumple 50 ciclos de dispensado [oficial]",
  "causas": [
   "Válvula de mordida hinchada por resinas de la familia Tough [oficial]",
   "Cartuchos de lotes anteriores al 20251022, sin el cambio de hardware que impide que la válvula se desprenda [oficial]"
  ],
  "comprobaciones": [
   "Revise el número de lote en la parte inferior del cartucho: ocho dígitos en formato AAAAMMDD [oficial]"
  ],
  "procedimiento": [
   "Retire el cartucho de la impresora y abra la cubierta [oficial]",
   "Vierta resina del cartucho al tanque hasta la línea de llenado máximo del marco del tanque, sin sobrepasarla, y enrosque la tapa de ventilación [oficial]",
   "Si el cartucho está vacío o casi vacío, inserte uno nuevo. Si no tiene otro, reinserte el original: la impresora puede indicar que está vacío, pero puede continuar con la resina del tanque [oficial]",
   "Si queda mucha resina y el lote es 20251022 o posterior, reinserte el cartucho: puede dispensar lento, pero no hay riesgo de derrame. Puede instalar la calza para cartuchos para evitar interrupciones [oficial]",
   "Si el lote es anterior al 20251022, deje de usar el cartucho [oficial]"
  ],
  "soporte": "Si el lote es anterior al 20251022, deje de usar el cartucho y contacte a Formlabs Support [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C09-04"
 },
 {
  "id": "e-1-23-3",
  "codigo": "1.23.3",
  "en": "Error 1.23.3",
  "es": "Error 1.23.3 (la fuente no reproduce el texto del mensaje)",
  "comp": "Comunicación interna (SOM y placa base)",
  "cat": "Varios e internos",
  "sint": "La pantalla muestra el código 1.23.3.",
  "significado": "La impresora sufrió un error de comunicación interna [oficial]. El artículo no reproduce el texto exacto de la pantalla [verificar]",
  "causas": [
   "Actualización de firmware reciente [oficial]",
   "SOM mal asentado [oficial]",
   "Falla de la placa base [oficial]"
  ],
  "comprobaciones": [
   "Anote si el error apareció justo después de una actualización de firmware [oficial]",
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]"
  ],
  "procedimiento": [
   "Si apareció inmediatamente después de actualizar el firmware, vuelva a la versión anterior (solo personal autorizado) [oficial] [ACP]",
   "Reasiente el SOM según la guía «Replacing the Form 4 SOM» [oficial] [tecnico]",
   "Si el error persiste, sustituya la placa base según la guía que corresponda a la fecha de fabricación: «Replacing the Form 4 motherboard (post 2024-11-15)» o «(pre 2024-11-15)» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "ERR-06"
 },
 {
  "id": "e-1-196-3",
  "codigo": "1.196.3",
  "en": "Error 1.196.3",
  "es": "Error 1.196.3 (la fuente no reproduce el texto del mensaje)",
  "comp": "Almacenamiento interno",
  "cat": "Varios e internos",
  "sint": "La impresión no se inicia.",
  "significado": "Puede deberse a falta de almacenamiento libre en la impresora [oficial]",
  "causas": [
   "Almacenamiento insuficiente [oficial]"
  ],
  "comprobaciones": [
   "Revise la cola (Queue) de la impresora [oficial]"
  ],
  "procedimiento": [
   "Elimine trabajos antiguos de la cola y reintente la impresión [oficial]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-1-225-1",
  "codigo": "1.225.1",
  "en": "Error 1.225.1",
  "es": "Error 1.225.1 (la fuente no reproduce el texto del mensaje)",
  "comp": "Conectividad Wi-Fi",
  "cat": "Varios e internos",
  "sint": "Falla la conexión a la red Wi-Fi seleccionada.",
  "significado": "La impresora tuvo un error al conectarse a la red Wi-Fi seleccionada [oficial]",
  "causas": [
   "Problema de la red o del enrutador Wi-Fi [oficial]"
  ],
  "comprobaciones": [
   "Confirme que la conexión Wi-Fi está autorizada por seguridad informática [ACP]"
  ],
  "procedimiento": [
   "Reinicie la impresora y, si es posible, el enrutador Wi-Fi, y vuelva a intentarlo [oficial]",
   "No configure redes Wi-Fi sin autorización de seguridad informática; considere USB o Ethernet autorizados [ACP]"
  ],
  "soporte": "Si persiste, coordine con el departamento de TI antes de contactar a soporte [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C03-01"
 },
 {
  "id": "e-1-226-5",
  "codigo": "1.226.5",
  "en": "Printer reset while printing",
  "es": "La impresora se reinició durante la impresión",
  "comp": "Alimentación eléctrica y fuente",
  "cat": "Varios e internos",
  "sint": "La impresión se interrumpe y no se reanuda tras el reinicio.",
  "significado": "La impresora se reinició durante la impresión, probablemente por un problema de alimentación. Si se interrumpe la energía, la impresora no reanuda el trabajo al reiniciar [oficial]",
  "causas": [
   "Corte o caída de tensión [oficial]",
   "Cable de alimentación defectuoso [oficial]",
   "Fuente de alimentación defectuosa si el error persiste [oficial]"
  ],
  "comprobaciones": [
   "Registre si hubo cortes o variaciones de energía en el edificio [ACP]"
  ],
  "procedimiento": [
   "Conecte la impresora a otro tomacorriente o fuente de energía [oficial]",
   "Pruebe con otro cable de alimentación, si dispone de uno [oficial]",
   "Si el edificio sufre caídas o cortes frecuentes, considere un sistema de alimentación ininterrumpida (UPS); Formlabs no ha probado ni aprobado ningún modelo específico [oficial]",
   "Si el error persiste, sustituya la fuente de alimentación según la guía «Replacing the Form 4 power supply» [oficial] [tecnico]"
  ],
  "soporte": "Contacte a Formlabs Support o al distribuidor autorizado si el error se repite [oficial]. Las inspecciones internas y la sustitución de piezas solo las realiza un técnico autorizado [tecnico]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C05-04"
 },
 {
  "id": "e-1-240-5",
  "codigo": "1.240.5",
  "en": "Error 1.240.5",
  "es": "Error 1.240.5 (la fuente no reproduce el texto del mensaje)",
  "comp": "Trabajo de impresión y conexión",
  "cat": "Varios e internos",
  "sint": "La impresora rechaza un trabajo recién enviado.",
  "significado": "La impresora recibió un trabajo dañado. Puede ocurrir si hubo problemas de red durante el envío [oficial]",
  "causas": [
   "Conexión de red inestable durante el envío [oficial]"
  ],
  "comprobaciones": [
   "Revise la estabilidad de la conexión utilizada [oficial]"
  ],
  "procedimiento": [
   "Vuelva a cargar el trabajo [oficial]",
   "Si se repite, envíelo por una conexión más estable, como USB [oficial]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C14-19"
 },
 {
  "id": "e-error-interno-con-codigo-asociado",
  "codigo": null,
  "en": "Internal error",
  "es": "Error interno (con código asociado)",
  "comp": "Sistema (varios)",
  "cat": "Varios e internos",
  "sint": "La pantalla muestra Internal error junto con un código.",
  "significado": "En raras ocasiones, la impresora muestra Internal error con un código asociado [oficial]",
  "causas": [
   "Falla interna no documentada en la biblioteca [oficial]"
  ],
  "comprobaciones": [
   "Fotografíe la pantalla con el código completo antes de cerrar el mensaje y anote la hora, el trabajo, la resina y el tanque en la bitácora [ACP]",
   "Busque el código en esta biblioteca [ACP]"
  ],
  "procedimiento": [
   "Cargue o descargue los registros de diagnóstico de la impresora (capítulo 31) [oficial]",
   "Contacte a Formlabs Support para recibir orientación específica [oficial]"
  ],
  "soporte": "Siempre: cargue los registros de diagnóstico y contacte a Formlabs Support [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C06-02"
 },
 {
  "id": "e-la-impresora-no-se-inicializa",
  "codigo": null,
  "en": "Printer does not initialize",
  "es": "La impresora no se inicializa",
  "comp": "Cubierta e imanes de enclavamiento",
  "cat": "Varios e internos",
  "sint": "Al encender, la impresora no se inicializa ni muestra las indicaciones de configuración. Es un título del artículo, no un mensaje en pantalla.",
  "significado": "La impresora no completa el arranque. Formlabs lo relaciona con la cubierta abierta o con un imán de enclavamiento desprendido [oficial]",
  "causas": [
   "Cubierta abierta [oficial]",
   "Imán de enclavamiento desprendido, que puede haberse adherido a la carcasa o quedado bajo un pestillo del tanque [oficial]"
  ],
  "comprobaciones": [
   "Compruebe que la cubierta esté cerrada [oficial]",
   "Abra la cubierta y busque los dos imanes redondos del borde inferior [oficial]"
  ],
  "procedimiento": [
   "Si un imán se desprendió, péguelo a la cubierta con un adhesivo fuerte y cierre la cubierta cuando el adhesivo esté seco [oficial]",
   "Si ambos imanes están presentes, reinicie la impresora, actualice el firmware (actualización autorizada) y vuelva a intentarlo [oficial] [ACP]",
   "Informe al responsable del equipo antes de pegar el imán [ACP]"
  ],
  "soporte": "Si el problema persiste, contacte a Formlabs Support o al distribuidor autorizado [oficial]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "G-encender-07"
 },
 {
  "id": "e-estado-incorrecto-al-descargar-registros",
  "codigo": null,
  "en": "ERROR_BAD_STATE",
  "es": "Estado incorrecto (al descargar registros desde PreForm)",
  "comp": "PreForm y almacenamiento de la impresora",
  "cat": "Registros y PreForm",
  "sint": "PreForm muestra ERROR_BAD_STATE al intentar descargar los registros de diagnóstico.",
  "significado": "Puede no haber espacio suficiente en la impresora para preparar los registros [oficial]",
  "causas": [
   "Almacenamiento de la impresora casi lleno [oficial]"
  ],
  "comprobaciones": [
   "Revise la cola (Queue) de la impresora [oficial]"
  ],
  "procedimiento": [
   "Elimine trabajos de la cola para liberar espacio [oficial]",
   "Reinicie la impresora y vuelva a intentar la descarga (PreForm › Edit Job Setup › Download Logs) [oficial]"
  ],
  "soporte": "Si no logra descargar los registros, indíquelo en la solicitud de soporte [ACP]",
  "ref": "https://formlabs.com/global/support/Form-4-generation-error-messages/",
  "foto": "C04-01"
 },
 {
  "id": "e-fallo-el-descifrado-actualizacion-de-fir",
  "codigo": null,
  "en": "decryption failed",
  "es": "Falló el descifrado (actualización de firmware)",
  "comp": "Firmware",
  "cat": "Firmware y actualización",
  "sint": "La actualización de firmware no termina y aparece un error de descifrado.",
  "significado": "Formlabs indica realizar una actualización manual de firmware con PreForm si la impresora no completa la actualización automática o muestra el error «decryption failed» [oficial]",
  "causas": [
   "Actualización automática incompleta o archivo no válido [oficial]"
  ],
  "comprobaciones": [
   "Confirme que el archivo de firmware es el oficial para la Form 4 y compatible con su versión de PreForm [oficial]"
  ],
  "procedimiento": [
   "Descargue el archivo de firmware oficial desde las notas de versión [oficial]",
   "En PreForm: Edit Job Setup › seleccione la impresora › Firmware Update › Upload File › seleccione el archivo › Update [oficial]",
   "Toque Continue en la pantalla de la impresora; si no aparece, vaya a Settings › Firmware Updates [oficial]",
   "Confirme el reinicio o espere 30 segundos al reinicio automático [oficial]"
  ],
  "soporte": "Si la actualización manual también falla, contacte a soporte con los registros [ACP]",
  "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/",
  "foto": "C03-02"
 },
 {
  "id": "e-espacio-insuficiente-para-instalar-el-fi",
  "codigo": null,
  "en": "Not enough space error",
  "es": "Espacio insuficiente para instalar el firmware",
  "comp": "Almacenamiento interno y firmware",
  "cat": "Firmware y actualización",
  "sint": "La impresora informa que no tiene espacio para instalar la actualización. «Not enough space error» es el título del artículo; el texto exacto en pantalla no se reproduce [verificar]",
  "significado": "La impresora no tiene espacio suficiente para instalar una actualización de firmware [oficial]",
  "causas": [
   "Cola de impresión con muchos trabajos almacenados [oficial]"
  ],
  "comprobaciones": [
   "Revise el almacenamiento en Settings › General › About this printer › Storage [oficial]"
  ],
  "procedimiento": [
   "Elimine uno o más trabajos de la cola, o todos desde Settings › General › About this printer › Storage [oficial]",
   "Repita la actualización autorizada [oficial] [ACP]"
  ],
  "soporte": "No requiere soporte en condiciones normales [ACP]",
  "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/",
  "foto": "C03-02"
 },
 {
  "id": "e-la-pantalla-tactil-se-congela-durante-o-",
  "codigo": null,
  "en": "Touchscreen freezes during or after firmware update",
  "es": "La pantalla táctil se congela durante o después de la actualización",
  "comp": "Pantalla táctil y firmware",
  "cat": "Firmware y actualización",
  "sint": "La pantalla deja de responder durante o después de actualizar el firmware. Es un título del artículo, no un mensaje en pantalla.",
  "significado": "Formlabs indica apagar y encender la impresora por completo si la pantalla se congela durante o después de una actualización [oficial]",
  "causas": [
   "Actualización de firmware en curso o incompleta [oficial]"
  ],
  "comprobaciones": [
   "Espere un tiempo razonable antes de intervenir y registre la hora [ACP]"
  ],
  "procedimiento": [
   "Desenchufe la impresora [oficial]",
   "Espere al menos 30 segundos para un apagado completo [oficial]",
   "Vuelva a conectar el cable de alimentación para reiniciar [oficial]",
   "Compruebe la versión instalada y, si la actualización quedó incompleta, repítala o haga una actualización manual [oficial]"
  ],
  "soporte": "Si la pantalla sigue congelada o el firmware queda incompleto, contacte a soporte. El restablecimiento de fábrica también puede corregir actualizaciones incompletas, pero requiere autorización [oficial] [ACP]",
  "ref": "https://formlabs.com/global/support/Updating-firmware-SLA/",
  "foto": "C03-01"
 }
];
