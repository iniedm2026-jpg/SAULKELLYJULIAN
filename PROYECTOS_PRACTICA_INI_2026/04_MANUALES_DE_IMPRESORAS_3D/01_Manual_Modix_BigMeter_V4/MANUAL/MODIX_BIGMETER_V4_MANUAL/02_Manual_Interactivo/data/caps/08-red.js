/* Capítulo 8 · Conexión WiFi y red.
   Fuentes: Troubleshoot: WiFi issues, V4 General Macros Guide (macros de red), Begin Firmware update process (support.modix3d.com);
   docs.duet3d.com: M552, M587, M588, M589, M997, M122, Getting connected to your Duet, Duet 2 WiFi Hardware Overview.
   Este capítulo NO contiene direcciones IP, nombres de red ni contraseñas reales: se usan marcadores genéricos.
   Las credenciales y la dirección por defecto del modo punto de acceso de Modix no se reproducen. */
MDX.cap({
  id: 'red',
  n: 8,
  t: 'Conexión WiFi y red',
  icon: 'wifi',
  resumen: 'Conexión del módulo WiFi de la Duet 2 WiFi a la red local con autorización de TI: modos del módulo (M552), redes guardadas (M587, M588), modo punto de acceso (M589), intensidad de señal, resolución de problemas y reglas de seguridad. Sin direcciones, nombres de red ni contraseñas reales.',
  aut: 'TECNICO',
  portada: 'E65',
  secs: [
    {
      id: 'politica', t: 'Política de red y responsabilidades', aut: 'OPERADOR', b: [
        ['av', 'advertencia', 'La conexión de la impresora a cualquier red debe estar **autorizada por el área de Tecnología de la Información (TI)** de la ACP y cumplir la política institucional. Este manual no sustituye esa política. {ACP}', 'Autorización de TI'],
        ['ul', [
          '**No** abrir puertos, **no** exponer la impresora a internet y **no** crear redes inalámbricas no autorizadas (incluidos puntos de acceso y zonas de conexión de teléfonos). {ACP}',
          '**No** publicar ni anotar en documentos abiertos la dirección IP, el nombre de red ni contraseñas. {ACP}',
          'La configuración de red la realiza el **técnico autorizado** con el apoyo de TI. El operador solo usa la conexión ya configurada. {TEC}',
          'Los ejemplos de este capítulo usan marcadores genéricos como `"NombreDeRed"`, `"ContraseñaDeRed"` y `<dirección-de-la-impresora>`.',
        ]],
      ]
    },
    {
      id: 'arquitectura', t: 'Cómo se conecta la impresora', aut: 'OPERADOR', b: [
        ['p', 'La Duet 2 WiFi tiene un **módulo WiFi propio con antena externa**. Solo se conecta a redes de **2,4 GHz** con cifrado WPA2; no se conecta a redes de 5 GHz. {DUET} {MODIX}'],
        ['ilus', 'a-red-flujo', 'Conexión permitida: equipo autorizado → red local institucional → módulo WiFi de la Duet → Duet Web Control. Sin acceso desde internet. {ILUS}'],
        ['tabla', ['Modo', 'Descripción', 'Uso en la ACP'], [
          ['Cliente', 'La impresora se une a una red existente y recibe una dirección (por DHCP o fija, definida en `M587`).', 'Modo normal, con autorización de TI. {ACP}'],
          ['Punto de acceso', 'La impresora crea su propia red inalámbrica a la que se conecta directamente un equipo.', 'Solo con autorización expresa de TI, de forma temporal. {ACP}'],
          ['Desactivado', 'Módulo WiFi apagado; la impresora se maneja desde la pantalla.', 'Opción válida si no se autoriza la red. {ACP}'],
        ], 'Modos de red'],
        ['av', 'info', 'Las conexiones a DWC son **http sin cifrar**. Por eso la impresora debe estar solo en una red local de confianza. {DUET}'],
        ['fig', 'E65', 'Antena WiFi en la caja electrónica de una máquina IDEX (imagen de Modix).'],
        ['pendiente', 'Antena WiFi montada en la caja electrónica del equipo de la ACP (sin etiquetas ni datos de red visibles).'],
      ]
    },
    {
      id: 'modos', t: 'Estado y modos del módulo: M552', aut: 'TECNICO', b: [
        ['tabla', ['Comando', 'Efecto'], [
          ['`M552`', 'Sin parámetros, informa el estado del módulo de red.'],
          ['`M552 S0`', 'Pone el módulo WiFi en reposo (idle). Necesario antes de `M587`, `M588` o `M589`.'],
          ['`M552 S1`', 'Activa la red como **cliente** y se conecta a la red guardada con mejor señal.'],
          ['`M552 S2`', 'Activa la red como **punto de acceso**.'],
          ['`M552 S-1`', 'Desactiva el módulo WiFi.'],
        ], 'M552 en la Duet 2 WiFi (Duet3D)'],
        ['p', 'Al enviar `M552 S1` aparece uno de dos mensajes: {MODIX}'],
        ['ul', [
          '«WiFi module is connected to access point …, IP address is …»: conexión correcta; el mensaje indica la dirección asignada.',
          '«WiFi reported error: no known networks found, WiFi module is idle»: no encuentra ninguna red guardada. Ver [Resolución de problemas](#/cap/red/problemas).',
        ]],
        ['p', 'El **LED azul** del módulo parpadea una vez al recibir alimentación, varias veces mientras busca la red y queda **encendido fijo** cuando está conectado. {DUET}'],
        ['cmd', 'M552', 'Estado y modo del módulo WiFi.'],
      ]
    },
    {
      id: 'configurar', t: 'Configurar la conexión a la red autorizada', aut: 'TECNICO', b: [
        ['av', 'peligro', 'Procedimiento exclusivo del técnico autorizado, con los datos de red entregados por TI. No escribir los datos reales en este manual, en la bitácora compartida ni en fotografías. {TEC}', 'Antes de empezar'],
        ['pasos', [
          { t: 'Poner el módulo en reposo', d: 'Desde la consola de la pantalla o de DWC enviar `M552 S0`.' },
          { t: 'Guardar la red', d: 'Enviar `M587 S"NombreDeRed" P"ContraseñaDeRed"` con los datos exactos. Nombre y contraseña distinguen mayúsculas y minúsculas y van entre comillas dobles rectas. En la pantalla, las comillas se escriben con la tecla de mayúsculas y la tecla de mayúsculas está activa por defecto al escribir la contraseña. {MODIX} {DUET}', av: ['precaucion', 'Los caracteres especiales (por ejemplo @ # $ % ^ & * y apóstrofos) pueden no guardarse bien. Si el nombre de red los contiene, consultar con TI.'] },
          { t: 'Comprobar la red guardada', d: 'Enviar `M587`: lista los nombres de red guardados, **sin mostrar las contraseñas**. Comprobar que el nombre coincide exactamente. {DUET}' },
          { t: 'Dirección fija (si TI lo exige)', d: 'TI puede pedir una dirección fija; se añade a `M587` con los parámetros I (dirección), J (puerta de enlace) y K (máscara). Sin I, la dirección se obtiene por DHCP. {DUET}' },
          { t: 'Activar el módulo', d: 'Enviar `M552 S1` y esperar el mensaje de conexión con la dirección asignada.' },
          { t: 'Probar el acceso', d: 'Desde un equipo autorizado, abrir `http://<dirección-de-la-impresora>`. Ver [Duet Web Control › Acceso](#/cap/dwc/acceso).' },
          { t: 'Registrar de forma confidencial', d: 'Anotar los datos en el registro interno indicado por TI, no en el manual. Ver [Registro de la configuración](#/cap/red/registro).' },
        ]],
        ['av', 'info', '`M587` guarda la red en el módulo WiFi de forma **permanente**: no hay que repetirlo en cada arranque y **no debe usarse dentro de config.g**. `M552 S1` sí se ejecuta en cada arranque desde config.g. {DUET}', 'Persistencia'],
        ['code', 'M552 S0\nM587 S"NombreDeRed" P"ContraseñaDeRed"\nM587\nM552 S1', 'Ejemplo con marcadores genéricos (no son datos reales)'],
        ['cmd', 'M587', 'Guardar una red o listar las redes guardadas.'],
        ['guia', 'conectar-wifi'],
      ]
    },
    {
      id: 'olvidar', t: 'Eliminar redes guardadas: M588', aut: 'TECNICO', b: [
        ['tabla', ['Comando', 'Efecto (Duet3D)'], [
          ['`M588 S"NombreDeRed"`', 'Elimina esa red de la lista y borra su contraseña.'],
          ['`M588 S"*"`', 'Olvida **todas** las redes; en modo autónomo también restablece el módulo WiFi a su configuración de fábrica.'],
        ], 'M588'],
        ['ul', [
          'El módulo debe estar fuera de reinicio: enviar antes `M552 S0`. {DUET}',
          'Eliminar la red a la que está conectado no la desconecta en ese momento, pero impedirá conectarse después. {DUET}',
          'Tras eliminar, comprobar con `M587` y volver a añadir la red correcta. {MODIX}',
        ]],
        ['av', 'precaucion', 'Al retirar la impresora de servicio o entregarla a otra área, el técnico debe borrar las redes guardadas con `M588 S"*"` para no dejar credenciales en el módulo. {ACP}'],
        ['cmd', 'M588', 'Olvidar una red o todas.'],
      ]
    },
    {
      id: 'punto-acceso', t: 'Modo punto de acceso: M589 y macros de red', aut: 'TECNICO', b: [
        ['p', 'En modo punto de acceso, la Duet crea su propia red WiFi para conectar directamente una computadora o un teléfono. Modix lo propone como prueba del módulo o cuando no hay red disponible. {MODIX}'],
        ['av', 'advertencia', 'Crear una red inalámbrica propia **requiere autorización expresa de TI**. Sin ella, este modo no se usa en la ACP. {ACP}', 'Autorización necesaria'],
        ['tabla', ['Parámetro de M589', 'Significado (Duet3D)'], [
          ['S"…"', 'Nombre de la red que creará la impresora.'],
          ['P"…"', 'Contraseña: **al menos 8 caracteres**. Con menos, el comando no da error pero no funciona.'],
          ['I…', 'Dirección IP que usará la impresora.'],
          ['C…', 'Canal WiFi (opcional).'],
        ], 'M589'],
        ['ul', [
          '`M589` no se usa dentro de config.g; se envía una vez desde la consola o una macro. Para arrancar siempre como punto de acceso, config.g debe usar `M552 S2` en lugar de `M552 S1` (cambio del técnico). {DUET} {MODIX}',
          'Por defecto se usa cifrado WPA2. {DUET}',
        ]],
        ['tabla', ['Macro de red de Modix', 'Qué hace'], [
          ['Create Access Point Network', 'Configura y arranca el punto de acceso con un nombre, una contraseña y una dirección **predeterminados por Modix**. Modix aconseja usarlo solo de forma temporal. Esos valores no se reproducen en este manual.'],
          ['Disable WiFi', 'Desactiva por completo el módulo de red; al reiniciar vuelve a la configuración por defecto.'],
          ['Network Mode Toggle', 'Alterna el modo de arranque entre cliente y punto de acceso; se aplica en el siguiente arranque.'],
          ['WiFi reset', 'Intenta una nueva conexión y, si no lo logra, ofrece reinstalar el firmware del módulo WiFi. Solo desde la pantalla.'],
        ], 'Macros de red (V4 General Macros Guide)'],
        ['av', 'peligro', 'Si se usa la macro «Create Access Point Network», la red creada tendrá credenciales predeterminadas conocidas públicamente. Con autorización de TI, cambiarlas de inmediato con `M589` o no usar la macro. {ACP}', 'Credenciales predeterminadas'],
        ['cmd', 'M589', 'Configurar el punto de acceso.'],
      ]
    },
    {
      id: 'senal', t: 'Intensidad de señal y estabilidad', aut: 'TECNICO', b: [
        ['p', 'La intensidad de señal (RSSI) aparece en el diagnóstico `M122`, en la consola de DWC o de la pantalla. Valores de referencia de Modix: {MODIX}'],
        ['ilus', 'a-wifi-rssi', 'Escala de intensidad de señal WiFi (RSSI) según Modix. {ILUS}'],
        ['tabla', ['RSSI', 'Calidad'], [
          ['−30 a −50 dBm', 'Buena'],
          ['−50 a −60 dBm', 'Aceptable'],
          ['−60 a −70 dBm', 'Marginal'],
          ['Inferior a −70 dBm', 'Débil; probablemente inestable'],
        ], 'Intensidad de señal'],
        ['p', 'Medidas sugeridas por Modix para mejorar la señal, que en la ACP **se coordinan con TI**: {MODIX} {ACP}'],
        ['ul', [
          'Acercar la impresora y el punto de acceso de la red.',
          'Evitar cerca de la impresora motores grandes, ventiladores, teléfonos inalámbricos o microondas (interfieren en 2,4 GHz).',
          'Usar un canal fijo que no se solape (1, 6 u 11); cambiar canales y añadir repetidores es decisión de TI.',
          'En DWC, Settings › Machine-Specific: «Maximum number of AJAX retries» de al menos 8.',
        ]],
        ['cmd', 'M122', 'Diagnóstico con la intensidad de señal WiFi.'],
      ]
    },
    {
      id: 'problemas', t: 'Resolución de problemas de WiFi', aut: 'TECNICO', b: [
        ['p', 'Secuencia basada en la guía de Modix «Troubleshoot: WiFi issues». {MODIX}'],
        ['pasos', [
          { t: 'Probar la macro WiFi reset', d: 'Desde la pantalla: Macros › General Macros › WiFi reset.', img: 'C91' },
          { t: 'Reinstalar el firmware del módulo WiFi', d: 'En la consola de la pantalla, enviar `M997 S1`. Tarda alrededor de un minuto. Después, reactivar el módulo con `M552 S1`.' },
          { t: 'Comprobar el estado', d: 'Enviar `M552 S1` y leer el mensaje: conectado con dirección, o «no known networks found».' },
          { t: 'Revisar la red guardada', d: 'Con `M552 S0` y luego `M587`, comprobar que el nombre guardado coincide exactamente (mayúsculas, espacios, apóstrofos). Si no coincide, eliminarlo con `M588` y volver a guardarlo con `M587`.' },
          { t: 'Comprobar la banda y la señal', d: 'La red debe ser de 2,4 GHz. Medir el RSSI con `M122`.' },
          { t: 'Escalar a TI', d: 'Si persiste, TI debe revisar la red (filtrado, aislamiento de clientes, canal). Las pruebas con zona de conexión de teléfono o con punto de acceso que sugiere Modix **solo con autorización de TI**. {ACP}' },
        ]],
        ['cmd', 'M997', 'M997 S1 reinstala el firmware del módulo WiFi (solo técnico).'],
        ['diag', 'wifi'],
        ['diag', 'sin-ip'],
        ['diag', 'perdida-comunicacion'],
      ]
    },
    {
      id: 'usb', t: 'Conexión por USB como alternativa', aut: 'TECNICO', b: [
        ['p', 'Para configurar la red o diagnosticar sin WiFi, Modix utiliza una conexión **USB** entre una computadora y la Duet con un programa de terminal (YAT). Es el primer paso de su proceso de actualización «Option 1». {MODIX}'],
        ['ul', [
          'Algunos programas de terminal envían todo en mayúsculas, lo que estropea el nombre de red y la contraseña; Duet3D recomienda programas que respeten mayúsculas y minúsculas. {DUET}',
          'La computadora usada debe ser un equipo institucional autorizado. {ACP}',
        ]],
        ['av', 'precaucion', 'Conectar el cable USB a la Duet implica acceder a la caja electrónica o a su puerto: tarea del técnico, sin manipular otros conectores con el equipo energizado. {TEC}'],
        ['p', 'Proceso completo en [Firmware y actualizaciones](#/cap/firmware).'],
      ]
    },
    {
      id: 'seguridad-red', t: 'Seguridad de la red: lo que no se debe hacer', aut: 'OPERADOR', b: [
        ['tabla', ['No hacer', 'Motivo'], [
          ['Abrir puertos o redirigirlos en un enrutador', 'Expondría la impresora a internet. {ACP}'],
          ['Conectar la impresora a redes públicas o de invitados', 'DWC usa http sin cifrar. {DUET} {ACP}'],
          ['Crear puntos de acceso o zonas de conexión sin autorización', 'Crea redes no controladas por TI. {ACP}'],
          ['Compartir la dirección de la impresora fuera del equipo de trabajo', 'Cualquiera en la red podría enviar órdenes. {ACP}'],
          ['Guardar contraseñas de red en el manual, la bitácora o el navegador', 'Riesgo de divulgación. {ACP}'],
          ['Iniciar trabajos o referenciar a distancia', 'Modix lo desaconseja: debe haber alguien presente. {MODIX}'],
          ['Instalar complementos de DWC no indicados por Modix', 'Comportamiento no garantizado. {DUET}'],
        ], 'Prohibiciones'],
        ['av', 'ok', 'Si TI no autoriza la conexión, la impresora puede operarse **desde la pantalla** con el módulo WiFi desactivado (macro «Disable WiFi» o `M552 S-1`, a cargo del técnico). La forma de transferir trabajos en ese caso debe definirse con el técnico. {ACP} {VERIFICAR}', 'Operación sin red'],
      ]
    },
    {
      id: 'registro', t: 'Registro de la configuración de red', aut: 'TECNICO', b: [
        ['p', 'Los datos de red se guardan en un registro interno y confidencial según indique TI, **no en este manual**. {ACP}'],
        ['check', 'red-registro', [
          'Autorización de TI documentada (fecha y responsable).',
          'Modo de red aprobado (cliente, punto de acceso o desactivado).',
          'Método de asignación de dirección (DHCP o fija) acordado con TI.',
          'Red guardada comprobada con `M587` (sin anotar la contraseña en el manual).',
          'RSSI medido con `M122` y registrado.',
          'Acceso a DWC probado desde un equipo autorizado.',
          'Fecha de la última revisión de la configuración.',
        ]],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'Troubleshoot: WiFi issues', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/wifi-troubleshooting/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – General Macros Guide (Network)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'Gen4' },
    { cat: 'Modix', t: 'Begin Firmware update process', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/begin-firmware-update-process/', v: 'RRF 3.5.3' },
    { cat: 'RepRapFirmware', t: 'G-code reference: M552, M587, M588, M589, M997, M122', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes', v: 'RRF 3.x' },
    { cat: 'Duet', t: 'Getting connected to your Duet', a: 'Duet3D', u: 'https://docs.duet3d.com/en/How_to_guides/Getting_connected/Getting_connected_to_your_Duet', v: 'Duet 2' },
    { cat: 'Duet', t: 'Duet 2 WiFi/Ethernet Hardware Overview', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Duet_2_family/Duet_2_WiFi_Ethernet_Hardware_Overview', v: 'Duet 2' },
  ],
});
