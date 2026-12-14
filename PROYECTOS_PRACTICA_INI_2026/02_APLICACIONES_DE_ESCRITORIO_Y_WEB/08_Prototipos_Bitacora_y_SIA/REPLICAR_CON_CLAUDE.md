# Replicar o continuar con Claude: prototipos de la Bitácora y del SIA

## Contexto mínimo
Kelly Reyes preparó dos propuestas para la División de Ingeniería:
- **Bitácora INI**: un prototipo navegable en un solo HTML (sin frameworks, datos ficticios en `localStorage`), con las vistas Mi trabajo (semáforo), Mi Gantt, Bandeja del equipo, Personas y competencias, Novedades, Reportes y exportaciones, y Configuración.
- **SIGSI**: una propuesta funcional y visual en PDF (v0.1, 01/10/2026, 145 páginas) de un sistema único en el que cada solicitud de servicio de ingeniería conserva un solo número (SOL-XXXXXX) durante todo su ciclo de vida.

Ninguno se conecta con sistemas de la ACP. El prototipo funcional del SIGSI que menciona el PDF no está en el PC.

## Requisitos del equipo
- Microsoft Edge o Chrome para abrir el HTML. Las exportaciones a PDF y Excel necesitan Internet (cdnjs o jsDelivr).
- Para revisar el HTML con Claude: Node.js 26 y el cliente propio del protocolo DevTools (`cdp.mjs`, en `08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS\02_Presentacion_Practica_INI_2026\FUENTE`) con Edge sin ventana.
- Para leer o renderizar el PDF: PyMuPDF, ya instalado (`py -I`).
- El disco C: está casi lleno: trabaje en `D:\ClaudeTemp\Bitacora_SIA`.

## Pasos para reconstruir, ejecutar y probar
1. Copie `ENTREGABLE\Bitacora_INI_prototipo.html` a `D:\ClaudeTemp\Bitacora_SIA\` y trabaje sobre la copia.
2. Todo el código está en el único `<script>` del archivo:
   - las personas de ejemplo están en `PEOPLE`;
   - los trabajos de ejemplo se crean en `seed()`;
   - la clave de `localStorage` es `bitacora-ini-demo-v1`. Si cambia la estructura de los datos, suba `version` para que no se carguen datos viejos;
   - las imágenes van en base64 dentro de `<template>`.
3. Ábralo con doble clic y recorra las vistas con los tres perfiles. Revise también la vista móvil (barra inferior) con una ventana angosta.
4. Para el SIGSI: el `.docx` fuente no está. Cualquier cambio exige rehacer el documento o pedírselo a Kelly.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de 02_APLICACIONES_DE_ESCRITORIO_Y_WEB\08_Prototipos_Bitacora_y_SIA.
Es el prototipo HTML de la Bitácora INI (un solo archivo, sin frameworks, datos ficticios en localStorage) de la
práctica INI 2026. Trabaja en una copia en D:\ClaudeTemp\Bitacora_SIA y no uses datos reales del personal.
Mantén el archivo único (imágenes en base64) y que funcione sin Internet salvo las exportaciones.
Cambio que necesito: <p. ej. agregar una vista / conectar a una lista de SharePoint / cambiar los estados>.
Al terminar, abre el HTML en Edge sin ventana, toma capturas de las vistas afectadas y dime qué probaste.
```

## Decisiones de diseño y lecciones aprendidas
No hay notas de la autora sobre sus decisiones. Esto es lo que se ve en los archivos:
- **Archivo único y sin servidor**: se abre con doble clic, sin instalar nada. Las librerías de exportación se cargan solo cuando se usan, y si un CDN falla se prueba el otro.
- **Datos de demostración**: personas ficticias y la advertencia «MODO DEMOSTRACIÓN» en la cabecera. La página aclara que no se conecta con SIA ni con Power Apps.
- **Semáforo y avance declarado**: cada trabajo muestra su salud (verde, amarillo, rojo o sin datos), su avance, la fecha objetivo y las horas reales frente a las estimadas. Las alertas destacan lo que necesita atención.
- **SIGSI**: la solicitud es la entidad central y su número no cambia al aprobarse. La propuesta deja SAA/MAXIMO y SIA solo como antecedentes. Marca su contenido como hecho con apoyo de IA (TD-NCI-013, num. 5.2) y deja la autoría por confirmar.

## Cómo verificar que quedó bien
- El HTML abre con doble clic sin errores en la consola y muestra «Mi trabajo» con las tarjetas de ejemplo.
- Al cambiar de perfil cambian las acciones disponibles. Los cambios siguen ahí al recargar, y «Restaurar datos iniciales» (en Reportes y exportaciones) vuelve al estado original.
- Con Internet, «Descargar dossier PDF» y «Descargar Excel (.xlsx)» generan los archivos.
- El PDF del SIGSI abre con sus 145 páginas.
