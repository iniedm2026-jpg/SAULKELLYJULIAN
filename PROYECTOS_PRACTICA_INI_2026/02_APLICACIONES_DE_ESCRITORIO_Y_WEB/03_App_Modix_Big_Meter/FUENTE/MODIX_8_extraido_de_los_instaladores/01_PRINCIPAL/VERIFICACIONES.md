# Verificaciones de MODIX 8 · 12 de noviembre de 2026

- **59 pruebas automatizadas aprobadas**, incluidos controles, lecturas Duet, autenticación, enlaces privados, filamento dinámico, pausas/cambios de herramienta, conservación de E, alertas del extrusor activo, persistencia del aviso de aborto y avisos visuales.
- **12 comprobaciones nativas aprobadas** con ventanas Qt/OpenGL reales, G-code de demostración, avance por bytes, capas, heightmap, preparación de STL, cliente HTTP de solo lectura y revocación del enlace. Cámara y firmware simulados; no se accionó la impresora física.
- Ventanas de **1366×749, 1024×640, 800×600 y 700×500**: el contenido no rebasa el ancho disponible, el G-code conserva tamaño visible y los paneles pasan a disposición vertical cuando corresponde. En pantallas pequeñas se usa desplazamiento vertical.
- La cámara ampliada reutiliza la imagen de la captura principal; no abre una segunda cámara USB. El cliente borra imágenes antiguas también en la ventana ampliada.
- Prueba de transporte con servidor HTTP real y cámara artificial: **6,33 fotogramas distintos por segundo** y **13 imágenes nuevas durante una descarga del modelo 3D demorada 2 segundos**. Los canales de vídeo, modelo y estado son independientes. Esto verifica concurrencia en esa prueba; no garantiza esos FPS a través de cualquier red.
- Clasificador ONNX real incluido y cargado en CPU. Una prueba local con imagen artificial obtuvo una mediana de **33,45 ms por inferencia**. No mide exactitud con tu Modix. Se analiza como máximo una imagen por segundo para reservar CPU para vídeo y telemetría.
- El clasificador usa la configuración del autor: clase 0 normal, clase 1 failure. Umbral predeterminado 0,85; exige varias lecturas y al menos 4 segundos de persistencia. Cinco lecturas bajas limpian el aviso. Los fallos visuales son sospechas; no detienen automáticamente la máquina.
- El puente Render existente se desplegó y su endpoint `/health` confirmó `implementation: 8`, `protocol: 7`, `ready: true`. Se conserva compatibilidad con los clientes y el límite gratuito preventivo existente. No se cambiaron planes de pago.

## Alcance físico pendiente

Hay que comprobar en la impresora real el encuadre/iluminación de la cámara, los FPS USB disponibles, la red, la compatibilidad de las respuestas de firmware, las medidas físicas de placa, las boquillas y las macros de luces. La aplicación muestra los FPS efectivos y diferencia los valores de referencia de los confirmados por el operador. Un corte físico de red o USB puede seguir ocurriendo; los reintentos no eliminan su causa.

Las capturas con texto DEMOSTRACIÓN representan datos de prueba, no una impresión real.
