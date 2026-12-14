# VMO Dimensionamiento: app de Power Apps, carga de datos y tableros por ola

## Qué es
Aplicación de lienzo de Power Apps **VMO Dimensionamiento** (`VMO_INI_APP`, entorno IN_Prod) para seguir el portafolio de proyectos de VMO de la División de Ingeniería: prioridad, ola, NIP, sección, etapa FEL, horas y presupuesto. VMO es la *Value Management Office*. El proyecto incluye también la **carga de los datos de VMO** en listas de SharePoint y los **tableros de Power BI por ola**. Aquí solo hay capturas y una pantalla en YAML: la app, las listas y los tableros viven en Power Apps, SharePoint y Power BI.

**La app** (Julián Fumarola, diapositiva 5 de la presentación):
- **Pantalla principal** con cuatro módulos:
  - **Ingeniería**: consulta y visualización de los proyectos;
  - **Gerencia/Supervisores**: además asigna personal, edita registros y administra los proyectos a su cargo;
  - **Información**;
  - **Histórico de proyectos**.
- **Vista general de proyectos**:
  - un contador de proyectos (557 al tomar la captura) y búsqueda por nombre y por fecha;
  - filtros por prioridad, ola, NIP, sección (INI), etapa FEL y presupuesto;
  - cada tarjeta muestra la etapa FEL, la prioridad, el NIP, el VP y el presupuesto ejecutado.
- Valores del filtro de ola vistos el 10/12/2026: OLA 01, OLA 02, OLA 03, INDIO, GASODUCTO, TERMINALES, Por definir y No aplica.
- **Vista de edición de proyectos** (versión de agosto, en `FUENTE/`):
  - asignación de secciones, horas de diseño y de apoyo por año fiscal y estimados conceptuales;
  - prioridad global y por sección;
  - presupuesto total, del año fiscal, ejecutado acumulado y por ejecutar;
  - comentarios.
- Conectores: SharePoint y Office 365 Users (búsqueda de personas para asignarlas).

| Pantalla principal | Vista general de proyectos |
|---|---|
| ![Pantalla principal](DOCUMENTACION/Capturas/vmo_01_inicio.png) | ![Vista general de proyectos](DOCUMENTACION/Capturas/vmo_03_gerencia.png) |

**Carga de datos y tableros por ola** (Saúl Barría y Kelly Reyes, diapositiva 27):
- Los datos están en listas del sitio de SharePoint **«Lista_VMO»**:
  - `VMO_Proyectos` y `VMO_Secciones`;
  - `VMO_Asignacion_Seccion` y `VMO_Asignacion_HorasAF`;
  - `VMO_INI_Asignacion_Seccion`, `VMO_INI_EstimadosSeccion` y `VMO_INI_EstimadosConceptuales`;
  - una lista de trazabilidad de proyectos (`VMO_Proyectos_trazabili…`; el nombre sale cortado en la captura).
- La captura muestra `VMO_INI_Asignacion_Seccion`: prioridad, proyecto, sección, personas asignadas, horas de apoyo y de diseño, horas totales, horas del AF26 y del AF27 y horas por persona asignada.
- Tableros de Power BI **«OLA 1 – DETALLE POR FEL»** y **«OLA 2 – DETALLE POR FEL»**:
  - filtros de ola, equipo, proyecto y etapa FEL;
  - una tabla por fase (FEL 1 a FEL 4) con proyectos, esfuerzo estimado de INI (horas-hombre) y presupuesto (M$);
  - en la captura: 23 proyectos en la ola 1 y 53 en la ola 2.

| Datos en SharePoint | Tableros por ola |
|---|---|
| ![Lista VMO_INI_Asignacion_Seccion](<DOCUMENTACION/Capturas/VMO inserción de datos.png>) | ![Tableros por ola](<DOCUMENTACION/Capturas/Dashboards OLA.png>) |

**Relación con el flujo LM_VMO**: el flujo [`04_Flujos_Varios/01_LM_VMO`](../04_Flujos_Varios/01_LM_VMO/README.md) (IN_DevTest) copia cada día a las 6:00 los proyectos nuevos de la lista `VMO_Proyectos` a la lista maestra `LM-Proyectos`, en el mismo sitio «Lista_VMO». Así, lo que se registra con esta app y se carga en estas listas llega a la lista maestra.

## Autores y fechas
- **Julián Fumarola**: la app (diapositiva 5; repartición: «VMO aplicación - ventana power apps»).
- **Saúl Barría y Kelly Reyes**: carga de datos y tableros por ola (diapositiva 27; repartición: «VMO datos» y «VMO olas», en la carpeta «saul y kelly»).
- Fechas confirmadas:
  - `VMO_INI_APP` (IN_Prod): creada el 08/07/2026, publicada el 24/09/2026 y modificada el 13/10/2026. Fuente: inventario de apps del 23/10/2026, `D:\ClaudeTemp\Anteproyecto\inventario\inventario.json`. No se conoce la fecha de cambios posteriores.
  - Vista de edición en YAML (`FUENTE/`): archivos del 18 y 19/08/2026.
  - Capturas: 09/12/2026. Las de la app las tomó Claude Code en la vista previa de Power Apps Studio para la presentación; las de datos y tableros las aportaron Saúl y Kelly.
- **No se pudo confirmar** cuándo se cargaron los datos ni cuándo se hicieron los tableros por ola.
- Tampoco se sabe quién escribió el YAML de `FUENTE/`. No hay sesiones de Claude Code sobre la construcción de la app ni de los tableros; la app solo aparece en el inventario del 23/10/2026 y en la sesión de la presentación (09–10/12/2026).

## Versión incluida
- **No hay exportación de la app** (`.msapp` ni paquete de solución). No se encontró ninguna en D: ni en `C:\Users\FABLAB`: el inventario del 23/10/2026 descargó los `.msapp` de otras apps, pero no el de VMO.
- `FUENTE/pantalla_VistaVMO/`: copia tal cual de `D:\videos\VMO\`.
  - `screen1.txt` (19/08/2026): YAML de Power Apps Studio de la pantalla `VistaVMO`, «VMO DIMENSIONAMIENTO - VISTA DE EDICIÓN DE PROYECTOS» (357 controles).
  - `coleccion.txt.txt` (18/08/2026): fórmula Power Fx que abre la edición de un proyecto y carga sus asignaciones y estimados.
  - `resoso.txt` (18/08/2026): búsqueda de usuarios con Office 365 Users.
  - Hay una pantalla `VistaVMO` en `VMO_INI_APP`: el 09/12/2026 ya era la vista general de proyectos. En esas mismas fechas de agosto también existía en IN_Prod una app de prueba, «VMOpruebas» (creada el 18/08 y modificada el 19/08/2026). **No se puede confirmar** si este YAML es de la versión vigente, de una anterior o de la app de prueba.
- `DOCUMENTACION/Capturas/` (09/12/2026):
  - `vmo_01_inicio.png` y `vmo_03_gerencia.png`, de `08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/02_Presentacion_Practica_INI_2026/DATOS/capturas/`;
  - `VMO inserción de datos.png` y `Dashboards OLA.png`, de `C:\Users\FABLAB\Downloads\Presentación viernes\saul y kelly\`.
- El 14/12/2026 se taparon la foto de perfil de la cuenta en las dos capturas de la app y los usuarios de la columna «Asignado 1» en la captura de la lista. El resto está igual que el original.

## Estructura de la carpeta
```text
DOCUMENTACION/Capturas/
  vmo_01_inicio.png              pantalla principal (4 módulos)
  vmo_03_gerencia.png            vista general de proyectos (557 proyectos, filtros)
  VMO inserción de datos.png     lista VMO_INI_Asignacion_Seccion en SharePoint (usuarios tapados)
  Dashboards OLA.png             tableros de Power BI «OLA 1/OLA 2 – DETALLE POR FEL»
FUENTE/pantalla_VistaVMO/
  screen1.txt                    YAML de la pantalla de edición de proyectos (agosto de 2026)
  coleccion.txt.txt              fórmula de carga de colecciones al editar un proyecto
  resoso.txt                     búsqueda de usuarios (Office 365 Users)
```

## Cómo abrir o usar
- **App**: en Power Apps, entorno IN_Prod, abra `VMO_INI_APP` (VMO Dimensionamiento). Se necesita la cuenta de trabajo y permiso sobre la app.
- **Datos**: listas del sitio «Lista_VMO» en SharePoint (grupo privado).
- **Tableros por ola**: en el servicio de Power BI. No se encontró el `.pbix` ni el nombre del informe publicado.
- **YAML**: en Power Apps Studio, cree una pantalla en blanco o seleccione una existente y pegue el contenido de `screen1.txt` (**Pegar** en el árbol de pantallas). Necesita las mismas listas de SharePoint como orígenes de datos. Pruébelo en una copia de la app, nunca en la publicada.

## Manual
No existe.

## Tecnologías y librerías
- Power Apps (aplicación de lienzo, YAML de Studio, Power Fx, contenedores con diseño automático y de cuadrícula).
- Conectores de SharePoint y Office 365 Users.
- Listas de SharePoint del sitio «Lista_VMO».
- Power BI Desktop y servicio para los tableros por ola.
- Relacionado: Power Automate (flujo LM_VMO).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `.msapp` o solución de `VMO_INI_APP` | **No existe en el PC.** Se puede descargar desde Power Apps Studio (guardar una copia en el equipo) o por la API de Power Apps, como se hizo con otras apps en `D:\ClaudeTemp\Anteproyecto\inventario\bajar_msapp.mjs` |
| `.pbix` de los tableros por ola | **No se encontró** en D: ni en `C:\Users\FABLAB` |
| `D:\Downloads\PDMS\VMO SHAREPOINTv5.pbix` (65 MB, 28/08/2026) | Copia del tablero de horas hombre con dos páginas extra, «VMO» y «VMOsharepoint», que leen las listas de VMO y tienen filtros de ola. Pesa más de 50 MB y su modelo tiene datos internos. **No se puede confirmar** que sea parte de este trabajo |
| `C:\Users\FABLAB\Videos\Captures\Power Apps Studio  _  VMO_INI_APP (Editing) and 19 more pages - Work - Microsoft​ Edge 2026-12-10 14-01-09.mp4` (61 MB, 1:45 min, con audio) | Grabación del 10/12/2026 de la app abierta en Studio, filtrando por ola. Muestra la cuenta, la dirección del entorno y otras pestañas del navegador |
| `D:\videos\VMO\screen1.txt.bak`, `screen1.pre-rename.bak` | Versiones anteriores del YAML (18 y 19/08/2026) |
| `D:\ClaudeTemp\PresentacionViernes\capturas\_vmo_full.png` | Captura temporal de la presentación |
| Datos de las listas de VMO | Datos internos. Hay una exportación de `VMO_Proyectos` del 20/10/2026 en `04_Flujos_Varios/01_LM_VMO/DATOS/` |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- La app está en IN_Prod y se usaba al tomar las capturas (09–10/12/2026).
- **Pendiente:** exportar el `.msapp` de `VMO_INI_APP` desde Studio y guardarlo en `ENTREGABLE/`.
- **Pendiente:** ubicar el informe de Power BI de los tableros por ola y descargar su `.pbix`.
- En la captura de los tableros, las columnas de esfuerzo estimado y presupuesto muestran el mismo número en todas las filas: 4 en la ola 1 y 5 en la ola 2. Puede que esas medidas no estuvieran terminadas; no se puede confirmar sin el `.pbix`.
