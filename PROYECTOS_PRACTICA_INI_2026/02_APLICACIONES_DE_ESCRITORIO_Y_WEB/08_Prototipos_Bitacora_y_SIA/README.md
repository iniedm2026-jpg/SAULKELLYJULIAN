# Prototipos de mejora de la Bitácora y del SIA

## Qué es
Dos propuestas de Kelly Reyes para mejorar las herramientas de seguimiento de la División de Ingeniería: un **prototipo funcional de la Bitácora INI** (un solo archivo HTML que se abre con doble clic y usa datos de demostración) y la **propuesta funcional y visual del SIGSI** (Sistema Integrado de Gestión de Servicios de Ingeniería), un PDF de 145 páginas que replantea la gestión del SIA.

**Bitácora INI** (`ENTREGABLE/Bitacora_INI_prototipo.html`). Es una bitácora más visual para seguir los trabajos del equipo:
- **Mi trabajo**: tarjetas con semáforo (verde, amarillo, rojo o sin datos), avance declarado, fecha objetivo, horas reales frente a estimadas y alertas. Se puede buscar por título, SIA o SR y filtrar por estado.
- **Mi Gantt**: plazos, avances y reuniones agrupados por coordinador, por año, trimestre o mes, en gráfico o en agenda.
- **Bandeja del equipo**, **Personas y competencias**, **Novedades**, **Reportes y exportaciones** (PDF y Excel) y **Configuración**.
- Cada trabajo registra hitos con peso, reuniones, riesgos, horas e historial de cambios.
- Hay tres perfiles de demostración: Ingeniero, Supervisor y Administrador. Solo cambian los permisos visuales.
- Las personas y los trabajos son ficticios. La página dice «MODO DEMOSTRACIÓN» y «No hay conexión con SIA ni con Power Apps».

![Bitácora INI: Mi trabajo](DOCUMENTACION/capturas/kelly_bit_01.png)

![Bitácora INI: Mi Gantt](DOCUMENTACION/capturas/kelly_bit_02_gantt.png)

**SIGSI** (`ENTREGABLE/01_Propuesta_Funcional_Visual SIA.pdf`). Propone un solo sistema en el que la **solicitud de trabajo** es la entidad central. Tiene un único número (SOL-XXXXXX) desde que se pide hasta que se cierra, sin convertirse en otro proyecto ni recibir un segundo número. Hoy, en cambio, las solicitudes y los trabajos se manejan en sistemas separados (SAA/MAXIMO y SIA).
- Sus 39 secciones cubren:
  - situación actual, problema, objetivo y alcance;
  - comparación entre el modelo actual y el propuesto;
  - arquitectura funcional, modelo de datos y diagrama entidad-relación;
  - flujo y estados de la solicitud, roles, matriz de permisos y mapa de navegación;
  - evaluación, estimados, aprobaciones, planificación, actividades, asignación de personal y registro de horas;
  - documentos, historial y auditoría, notificaciones y reportes;
  - pantallas por rol;
  - plan de implementación, épicas, features, historias de usuario y Kanban;
  - accesos, requisitos, estrategia de pruebas y trazabilidad.
- Las páginas 58 a 122 son capturas de su prototipo funcional, pantalla por pantalla.
- Es la **versión 0.1** (borrador para revisión, 01/10/2026), «pendiente de revisión y aprobación por los roles competentes de la ACP». Sus datos de ejemplo son ficticios.

![Portada de la propuesta SIGSI](DOCUMENTACION/capturas/sia_portada.png)

## Autores y fechas
- **Kelly Reyes**, según la presentación (diapositivas 23 y 24) y la repartición de archivos: «Prototipo de mejora de bitácora» y «Prototipo de mejora de SIA», en la carpeta de Kelly.
- El PDF no trae autor:
  - «Elaborado por», «Revisado por», «Aprobado por» y el autor del historial de versiones quedaron como marcadores `{{…}}`;
  - en cada página dice «Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)»;
  - no se sabe con qué herramienta de IA se hizo.
- Fechas:
  - PDF: fechado el 01/10/2026 (versión 0.1). Según sus metadatos, se exportó de Word el 01/10/2026; el archivo es del 06/10/2026.
  - HTML: archivo del 07/12/2026, 15:09.
  - Ambos llegaron el 09/12/2026 en `kelly.zip`, para la presentación.
- Las capturas de la Bitácora las tomó Claude Code el 09/12/2026 para la presentación. No hay sesiones de Claude Code de este PC sobre la construcción de los prototipos.

## Versión incluida
Es todo lo que había en `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\Bitácora y SIA\kelly.zip` (carpeta `KELLY/`):
- `ENTREGABLE/Bitacora_INI_prototipo.html`: es `KELLY/index.html` (4,5 MB, 07/12/2026). Se le cambió el nombre para que se entienda qué es; el contenido es idéntico (mismo SHA-256).
- `ENTREGABLE/01_Propuesta_Funcional_Visual SIA.pdf`: 7,6 MB, 145 páginas, tal cual.
- `DOCUMENTACION/capturas/`:
  - `kelly_bit_01.png` (Mi trabajo) y `kelly_bit_02_gantt.png` (Mi Gantt), del 09/12/2026. Son las capturas de la presentación;
  - `sia_portada.png`: portada del PDF, renderizada el 14/12/2026 con PyMuPDF.

## Estructura de la carpeta
```text
ENTREGABLE/
  Bitacora_INI_prototipo.html            prototipo de la Bitácora INI (abrir con doble clic)
  01_Propuesta_Funcional_Visual SIA.pdf  propuesta funcional y visual del SIGSI (v0.1)
DOCUMENTACION/capturas/
  kelly_bit_01.png                       Bitácora: Mi trabajo
  kelly_bit_02_gantt.png                 Bitácora: Mi Gantt
  sia_portada.png                        portada de la propuesta SIGSI
```

## Cómo abrir o usar
- **Bitácora**: doble clic en `ENTREGABLE/Bitacora_INI_prototipo.html` (Edge o Chrome).
  - Funciona sin Internet: el logo y las imágenes van dentro del archivo.
  - Solo las exportaciones a PDF y Excel necesitan Internet, porque descargan sus librerías (jsPDF y SheetJS) de cdnjs o jsDelivr al usarlas.
  - Los cambios se guardan en el navegador (localStorage). Para empezar de cero, use **Reportes y exportaciones** > **Restaurar datos iniciales**.
  - El perfil (Ingeniero, Supervisor o Administrador) se cambia arriba a la derecha.
  - Por ser contenido descargado, al armar este proyecto no se abrió ni se ejecutó. Las capturas del 09/12/2026 muestran que funciona.
- **SIGSI**: abra el PDF. El índice está en las páginas 2 a 4.

## Manual
No existe. La Bitácora explica cada vista en pantalla. El PDF del SIGSI es en sí la documentación funcional.

## Tecnologías y librerías
- Bitácora:
  - HTML, CSS y JavaScript sin frameworks, en un solo archivo, con imágenes en base64;
  - datos en `localStorage`;
  - jsPDF 2.5.2 + jsPDF-AutoTable 3.8.4 y SheetJS (xlsx) 0.18.5, que se cargan solo al exportar.
- SIGSI: documento de Word (Microsoft 365) exportado a PDF.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\Bitácora y SIA\kelly.zip` | Ya extraído: sus 2 archivos están en `ENTREGABLE/` |
| Prototipo funcional del SIGSI (`/prototipo-final/`) y «Paquete de planificación del desarrollo» | El PDF los nombra como entregables relacionados. **No se encontraron** en D: ni en `C:\Users\FABLAB` |
| `01_Propuesta_Funcional_Visual.docx` (fuente del PDF, según su página 5) | **No se encontró** |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Bitácora INI\BITACORA INI 1.zip` | Un acceso directo reciente de Windows (09/12/2026) apunta ahí, pero ya no existe. Probablemente es el mismo material de `kelly.zip`; no se puede confirmar |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Los dos son prototipos o propuestas. No están conectados a SIA, Power Apps ni SharePoint, y no consta que se hayan adoptado.
- SIGSI: versión 0.1, pendiente de revisión y aprobación. Falta completar la autoría y los revisores.
- Faltan el prototipo funcional del SIGSI y el paquete de planificación (ver la tabla anterior).
