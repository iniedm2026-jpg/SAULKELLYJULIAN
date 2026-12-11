# MODIX BIGMETER UV4 · Versión 8 para Windows

## Instalar

Abre **MODIX_Principal_8_Instalador.exe** en la PC de la impresora y cámara USB. Lleva **MODIX_Cliente_8_Instalador.exe** a la otra computadora. Cada aplicación se entrega en un único instalador EXE, con Python y dependencias incluidos. Instalan una vez los archivos en tu perfil de Windows y crean accesos directos. No necesitas instalar Python ni pedir permisos de administrador. Cierra las aplicaciones anteriores antes de abrir la versión 8.

La carpeta de esta entrega también contiene las dos aplicaciones portables completas. Si usas ese modo, conserva toda su carpeta, incluido `_runtime`. El instalador y la carpeta de la **principal son privados**: incluyen la configuración de publicación de tu estación. Comparte únicamente el instalador o la carpeta del cliente.

## Cambios de la versión 8

- Interfaz nativa en azul oscuro, rojo y cian basada en tu imagen. Barra lateral, seis indicadores, modelo/cámara y G-code. El emblema blanco del Canal usa el archivo del sitio oficial, sin una estrella tipográfica. En ventanas pequeñas los paneles se apilan y permiten desplazamiento vertical.
- **Ampliar** o doble clic en el vídeo abre una ventana grande con la misma captura USB. Dentro puedes elegir pantalla completa; Esc vuelve a ventana. No se abre una segunda captura.
- Captura, compresión, análisis visual, telemetría, subida de modelos y vídeo remoto trabajan por separado. Siempre se muestra el fotograma más reciente disponible. Una descarga del modelo 3D no bloquea el canal de vídeo.
- Se reutiliza la sesión Duet. Los metadatos auxiliares se consultan con menos frecuencia; un fallo de uno no desconecta toda la estación. Un fallo breve muestra **Reintentando** y la antigüedad de los datos; varios fallos consecutivos muestran pérdida de comunicación. Las órdenes se bloquean si los datos dejan de ser recientes.
- **Alertas e IA** reúne fallos de calentadores, sensores del extrusor activo, pausas, parada, impresión abortada y avisos de falta de avance. El cliente también recibe estos avisos.
- Análisis visual **local** con un clasificador ONNX real incluido. Se activa durante una impresión, toma como máximo una imagen por segundo y exige persistencia para avisar. Puedes seleccionar el área de la pieza arrastrando en el vídeo y ajustar el umbral. No envía imágenes a servicios de IA.
- La IA distingue imagen normal/posible fallo; no localiza ni identifica con certeza cada defecto. Sus avisos pueden ser falsos o faltar: revisa la imagen. **No pausa ni cancela automáticamente.** Hace falta validar su utilidad con tu encuadre, iluminación y piezas reales. El número mostrado es la puntuación del modelo, no una garantía de precisión.
- Se conserva el ciclo M591 dinámico con E informado por el firmware, los controles de máquina/luces, placa/boquillas confirmadas, preparación, laminado externo, heightmap y recuperación.

## Uso rápido

1. Conecta Duet con su IP y contraseña.
2. Selecciona la cámara USB y **Activar**. Empieza por **Fluida**; mira los FPS reales mostrados. Usa **Ampliar** para verla grande.
3. En **Alertas e IA**, comprueba que la IA esté lista y encuadra la pieza. Durante la impresión se inicia el análisis.
4. En **Segunda PC → Internet · cualquier red**, pulsa **Compartir por Internet**. El enlace se genera y se copia automáticamente. No escribas un servidor ni restaures bridge.json.
5. En la otra PC abre el cliente, pega ese enlace y conecta. La principal debe seguir abierta. El cliente supervisa; el control de la máquina queda en la principal.

El puente utiliza tu servicio gratuito existente de Render. La velocidad remota depende de la red y las cuotas. Mantiene el límite preventivo de 1 GB de salida por mes e instancia; el vídeo no es ilimitado y no se contrató un plan de pago. Puedes elegir Ahorro o usar la red local.

Se probaron software, transporte y pantallas con datos simulados y HTTP real. No se ejecutaron movimientos, calentadores ni M591 en tu impresora física. Consulta **VERIFICACIONES.md**.

---

# MODIX 8 · Centro de control completo para Windows

**Principal:** abre `01_PRINCIPAL/MODIX_Principal_8.exe` en la PC conectada a la Modix y su cámara USB.
**Cliente:** lleva toda la carpeta `02_CLIENTE` a la otra computadora y abre `MODIX_Cliente_8.exe`.
Conserva `_runtime` junto a cada ejecutable; no necesitan instalar Python. Cierra las ventanas anteriores para usar esta versión.

## Primer uso

1. En la principal, escribe la IP del Duet, su contraseña si tiene y pulsa **Conectar**.
2. Conecta la cámara USB a la principal, selecciónala por nombre y pulsa **Activar**. El perfil **Fluida** prioriza la respuesta; **Equilibrada** y **Detalle** aumentan resolución. Se muestran resolución y FPS realmente obtenidos. El hardware puede ofrecer menos que los 30 FPS solicitados.
3. Abre **Segunda PC → Internet · cualquier red → Compartir por Internet**. El puente HTTPS ya está configurado en los datos locales de esta PC. El enlace se crea y se copia automáticamente; espera el mensaje **Enlace creado y copiado**. No hay que escribir una dirección ni una clave.
4. En la otra computadora, pega ese enlace en el cliente y pulsa **Conectar**. No necesita la IP del Duet ni una cámara propia. Mantén abierta la principal y las dos computadoras con Internet.
5. Al cerrar el acceso, el enlace queda revocado. La próxima sesión genera otra clave. Existe una pestaña de **Red local** para usar directamente la LAN.

## Ajuste responsive y compartir automático

La ventana inicial se ajusta al área disponible de la pantalla. Los indicadores pasan a 6, 3 o 2 columnas según el ancho, los botones cambian de fila y la barra lateral se compacta. Modelo y cámara pasan a una distribución vertical en ventanas estrechas. Las páginas grandes tienen desplazamiento vertical para mantener los controles accesibles.

**Compartir por Internet** utiliza la configuración de esta estación automáticamente y copia el enlace verificado al portapapeles. **Cerrar acceso** revoca el enlace sin bloquear la interfaz.

## M591 dinámico durante la impresión

Activado de forma predeterminada: cada 15 segundos (ajustable a 10) se consulta M591 del extrusor en uso. L toma la sensibilidad medida de la respuesta nueva y E conserva el valor informado por Duet. Se envía P7, S1, e0stop/e1stop y R5:800. Se omiten ajustes si faltan mediciones, hay un fallo o cambia el estado/extrusor. Ajustes y lecturas en **Control de máquina → Sensor de filamento**. Consulta **FILAMENTO_DINAMICO.md** para el alcance, efecto de R5:800 y reinicio de calibración del firmware.

## Mejoras de esta versión

- Cámara local con captura continua y último fotograma: no acumula una cola de imágenes atrasadas. Captura y compresión de vídeo trabajan fuera de la interfaz.
- Cliente con conexiones independientes para estado, imagen y modelo; un error del modelo no elimina la cámara. Reconexión automática, diagnóstico por recurso y retirada de imágenes antiguas.
- HTTPS público mediante puente en Render; ambas computadoras inician conexiones salientes por HTTPS. No se requieren puertos abiertos en el router. La conectividad depende de que la red permita acceder al puente.
- Tiempo transcurrido, tiempo restante estimado y duración total estimada según Duet. Capa, porcentaje, línea, posición de boquilla, temperaturas y eventos.
- Herramienta activa leída del firmware; diámetro de boquilla guardado por herramienta, con confirmación del operador.
- Dimensiones de placa/altura configurables y marcadas como referencia o confirmadas. Recorrido exacto configurado en Duet mostrado por separado. Contorno de placa y botón **Ver placa completa**.
- **Control de máquina:** movimiento XYZ con homing y límites, home, temperaturas por herramienta y zona de cama, selección de herramienta, velocidad, flujo, ventilador, apagar calentadores y parada de emergencia y consola Duet.
- **Luces:** lectura de macros, tiras LED, ventiladores nombrados como iluminación y GPIO existentes identificados en config.g. Selección de macros para encender/apagar, brillo de salidas identificadas y vista previa/ejecución de macros. No se asignan pines nuevos.
- Se conservan el monitor 3D y las capas del Python original, G-code local o descargado desde Duet, modos completo/manual/en vivo, arcos XY, colores, mapa de cama y deformación visual.
- Preparación de STL/OBJ/3MF, transformaciones, duplicación, distribución, proyectos y exportación STL. Laminado mediante PrusaSlicer/CuraEngine con perfil externo calibrado.
- Eventos, registros, recuperación del monitor original y archivos de reanudación para revisión del operador. Reanudación automática por filamento desactivada inicialmente.

## Datos físicos de tu máquina

En **Configuración**, introduce y confirma el ancho, fondo y altura útil de tu Modix. Guarda también el diámetro de cada boquilla instalada. La aplicación no puede medir físicamente estos valores. Los valores heredados 980 × 1000 × 1000 mm y 0.4 mm son referencias hasta confirmarlos. El recorrido de los ejes y el área del heightmap no son una medición física de la placa.

Las luces se descubren al conectar Duet. Si el nombre de una macro no permite identificarla automáticamente, puedes leer su contenido y elegirla en las listas sin saber su nombre de antemano.

## Puente y plan gratuito

Servicio: https://modix-puente-saul.onrender.com . Esa dirección por sí sola no concede acceso: usa el enlace privado generado dentro de la principal. El cliente es de solo lectura; los controles permanecen en la estación principal.

Se desplegó en tu espacio **My Workspace**, plan **Free**, región Virginia. Código en `SafePilot/modix-puente` de tu GitHub, sin claves ni archivos de cámara. Los otros proyectos permanecen separados.

El vídeo remoto tiene perfiles independientes: Fluida hasta 640 px y 8 FPS, Ahorro hasta 480 px y 4 FPS, y Detalle hasta 960 px y 6 FPS. Son límites solicitados, no velocidad garantizada. La cámara local conserva su perfil y solicita hasta 30 FPS. El perfil Ahorro reduce transferencia; el vídeo continuo puede agotar pronto el límite gratuito. El puente solo guarda el último estado/modelo/imagen en memoria. Si se apaga la principal, los datos dejan de servirse tras 15 segundos. No se graba vídeo en el servidor.

Render Free puede dormir tras inactividad, tardar al despertar o suspenderse por cuotas compartidas de la cuenta. No se contrataron planes de pago. El servicio tiene un límite preventivo de salida de 1 GB por mes e instancia, reiniciado si Render reinicia el proceso; no sustituye las cuotas y facturación globales de la cuenta. Consulta el uso en Render; un plan gratuito no significa vídeo ilimitado. Documentación: https://render.com/docs/free .

La principal incluye su configuración en `01_PRINCIPAL/estacion_privada.json` y la carga automáticamente, incluso si faltan sus datos locales o se cambia de perfil de Windows. No hay que buscar, crear ni restaurar bridge.json. Este archivo contiene la credencial privada para publicar en tu puente: conserva la carpeta de la principal en privado y lleva únicamente **02_CLIENTE** a las computadoras de supervisión. El cliente no incluye esa credencial. No publiques el paquete de la principal ni su configuración en GitHub. Los datos locales y el respaldo DPAPI anterior se mantienen como compatibilidad con entregas anteriores.

## Pruebas y requisitos

Windows 10/11 x64, .NET Framework 4.x y controlador OpenGL compatible con Qt/pyqtgraph. Cada aplicación lleva su propio entorno privado. Las imágenes DEMO usan cámara e impresora simuladas; no representan una impresión de tu máquina. Ver **VERIFICACIONES.md**.

El seguimiento por bytes confirma coincidencia de nombre y tamaño del trabajo; no certifica físicamente cada trazo extruido. Los modelos remotos se muestrean hasta unos 50 000 segmentos. G-code en milímetros; G20 se rechaza. Las estimaciones dependen de lo informado por Duet.

La IP/selección de cámara se conservan en las preferencias existentes. Datos de la principal: `%LOCALAPPDATA%/MODIX_6`. Cliente: `%LOCALAPPDATA%/MODIX_6_Cliente`. Las fuentes originales de Downloads no se modificaron. Proyecto independiente, sin afiliación oficial a Modix ni Duet.
