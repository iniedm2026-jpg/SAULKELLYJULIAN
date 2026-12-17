# SIGSI: propuesta funcional y visual del SIA

## Qué es
Propuesta de Kelly Reyes del **SIGSI** (Sistema Integrado de Gestión de Servicios de Ingeniería). Replantea la gestión que hoy se hace en el SIA. Es un PDF de 145 páginas.

Propone un solo sistema en el que la **solicitud de trabajo** es la entidad central:
- tiene un único número (SOL-XXXXXX) desde que se pide hasta que se cierra;
- no se convierte en otro proyecto ni recibe un segundo número.

Hoy, en cambio, las solicitudes y los trabajos se manejan en sistemas separados (SAA/MAXIMO y SIA).

![SIGSI: panel de supervisión del prototipo (datos ficticios)](DOCUMENTACION/capturas/sigsi_panel_supervision.png)

Sus 39 secciones cubren:
- situación actual, problema, objetivo y alcance;
- comparación entre el modelo actual y el propuesto;
- arquitectura funcional, modelo de datos y diagrama entidad-relación;
- flujo y estados de la solicitud, roles, matriz de permisos y mapa de navegación;
- evaluación, estimados, aprobaciones, planificación, actividades, asignación de personal y registro de horas;
- documentos, historial y auditoría, notificaciones y reportes;
- pantallas por rol: cliente, ingeniero, supervisor o gerente, administrador y dirección;
- plan de implementación, épicas, features, historias de usuario y Kanban;
- accesos, requisitos, estrategia de pruebas y trazabilidad.

Las páginas 58 a 122 son capturas de su **prototipo navegable**, pantalla por pantalla. Las dos capturas de esta carpeta salen de ahí.

![SIGSI: panel del ingeniero (datos ficticios)](DOCUMENTACION/capturas/sigsi_panel_ingeniero.png)

## Autores y fechas
- **Kelly Reyes**, según la presentación (diapositivas 23 y 24) y la repartición de archivos: «Prototipo de mejora de SIA», en la carpeta de Kelly.
- El PDF no trae autor:
  - «Elaborado por», «Revisado por», «Aprobado por» y el autor del historial de versiones quedaron como marcadores `{{…}}`;
  - en cada página dice «Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)».
- **Versión 0.1**, borrador para revisión del 01/10/2026. Según sus metadatos se exportó de Word el 01/10/2026; el archivo es del 06/10/2026. Llegó el 09/12/2026 en `kelly.zip`, junto con el prototipo de la Bitácora.

## Versión incluida
- `ENTREGABLE/01_Propuesta_Funcional_Visual SIA.pdf`: 7,6 MB, 145 páginas, tal cual.
  - Hasta el 17/12/2026 estuvo en `08_Prototipos_Bitacora_y_SIA`; se separó para que cada propuesta tenga su ficha.
  - El documento se declara «pendiente de revisión y aprobación por los roles competentes de la ACP».
- `DOCUMENTACION/capturas/`:
  - `sia_portada.png`: portada del PDF, renderizada el 14/12/2026 con PyMuPDF;
  - `sigsi_panel_supervision.png` y `sigsi_panel_ingeniero.png`: capturas del prototipo que trae el PDF en las páginas 62 y 61, extraídas el 17/12/2026 sin cambios. Las personas y los datos son ficticios, como indica el propio prototipo.

## Estructura de la carpeta
```text
ENTREGABLE/
  01_Propuesta_Funcional_Visual SIA.pdf  propuesta funcional y visual del SIGSI (v0.1)
DOCUMENTACION/capturas/
  sia_portada.png                        portada de la propuesta
  sigsi_panel_supervision.png            prototipo: panel de supervisión (página 62)
  sigsi_panel_ingeniero.png              prototipo: panel del ingeniero (página 61)
```

## Cómo abrir o usar
- **En línea:** [la propuesta en PDF](https://iniedm2026-jpg.github.io/SAULKELLYJULIAN/PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/09_Propuesta_SIGSI_SIA/ENTREGABLE/01_Propuesta_Funcional_Visual%20SIA.pdf).
- **En el PC:** abra el PDF. El índice está en las páginas 2 a 4 y las pantallas del prototipo, en las páginas 58 a 122.

## Manual
No aplica: el PDF es la documentación funcional.

## Tecnologías y librerías
Documento de Word (Microsoft 365) exportado a PDF. Las pantallas son capturas de un prototipo navegable en el navegador.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| Prototipo funcional del SIGSI (`/prototipo-final/`) y «Paquete de planificación del desarrollo» | El PDF los nombra como entregables relacionados. **No se encontraron** en D: ni en `C:\Users\FABLAB` |
| `01_Propuesta_Funcional_Visual.docx` (fuente del PDF, según su página 5) | **No se encontró** |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Es una propuesta, versión 0.1, pendiente de revisión y aprobación. No consta que se haya adoptado.
- Falta completar la autoría y los revisores en el documento.
- Faltan el prototipo navegable, el paquete de planificación y el `.docx` fuente: pídaselos a Kelly Reyes.
