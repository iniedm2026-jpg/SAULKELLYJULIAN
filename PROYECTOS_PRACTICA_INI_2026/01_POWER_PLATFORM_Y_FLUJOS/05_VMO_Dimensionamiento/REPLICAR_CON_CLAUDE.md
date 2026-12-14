# Replicar o continuar con Claude: VMO Dimensionamiento

## Contexto mínimo
`VMO_INI_APP` («VMO Dimensionamiento») es una app de lienzo de Power Apps del entorno **IN_Prod**, creada el 08/07/2026. Da seguimiento al portafolio de proyectos de VMO de la División de Ingeniería (prioridad, ola, NIP, sección, etapa FEL, horas y presupuesto). Tiene cuatro módulos: Ingeniería, Gerencia/Supervisores, Información e Histórico de proyectos.

Los datos están en listas del sitio de SharePoint «Lista_VMO»: `VMO_Proyectos`, `VMO_Secciones`, `VMO_Asignacion_Seccion`, `VMO_Asignacion_HorasAF`, `VMO_INI_Asignacion_Seccion`, `VMO_INI_EstimadosSeccion` y `VMO_INI_EstimadosConceptuales`. Saúl y Kelly cargaron datos en esas listas e hicieron tableros de Power BI por ola, con detalle por fase FEL.

El flujo `LM_VMO` (ver `04_Flujos_Varios\01_LM_VMO`) copia cada día los proyectos nuevos de `VMO_Proyectos` a `LM-Proyectos`. **En esta carpeta no está la app**: solo hay capturas y el YAML de una pantalla de agosto de 2026.

## Requisitos del equipo
- Cuenta de trabajo con acceso a la app en IN_Prod y al sitio «Lista_VMO». Si Edge pide iniciar sesión, que lo haga el usuario; Claude no elige cuentas ni escribe contraseñas.
- Servidores MCP `pac-cli` y `power-automate`. Para capturas, Edge con depuración remota y `cdp.mjs`, `preview.mjs` y `paso.mjs` del proyecto `08_…\02_Presentacion_Practica_INI_2026\FUENTE`.
- Power BI Desktop (Microsoft Store) para los tableros.
- El disco C: está casi lleno: trabaje en `D:\ClaudeTemp\VMO`.

## Pasos para reconstruir, ejecutar y probar
1. **Respaldo primero**: descargue el `.msapp` vigente de `VMO_INI_APP`, desde Studio (guardar una copia en el equipo) o con la API de Power Apps (`appUris.documentUri`, como en `D:\ClaudeTemp\Anteproyecto\inventario\bajar_msapp.mjs`). Guárdelo en `D:\ClaudeTemp\VMO\respaldos\` y copie la versión final a `ENTREGABLE\`.
2. Para cambiar una pantalla, haga que Claude genere el YAML y péguelo en Studio, tomando como modelo `FUENTE\pantalla_VistaVMO\screen1.txt` (contenedores GroupContainer, `Header`, colores `RGBA(0, 52, 102, 1)`). Pruebe en la vista previa antes de publicar.
3. **Publicar** la app solo con la confirmación del usuario.
4. Tableros por ola: busque el informe en el servicio de Power BI, descargue el `.pbix` y guárdelo como `.pbip` si Claude va a editarlo.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de 01_POWER_PLATFORM_Y_FLUJOS\05_VMO_Dimensionamiento y el README de
04_Flujos_Varios\01_LM_VMO. Trabajo en la app de Power Apps VMO_INI_APP (VMO Dimensionamiento, entorno IN_Prod),
con listas de SharePoint del sitio Lista_VMO (VMO_Proyectos, VMO_INI_Asignacion_Seccion, VMO_INI_Estimados*...).
Primero ayúdame a descargar un respaldo del .msapp a D:\ClaudeTemp\VMO\respaldos. No publiques nada sin
preguntarme. Entrega los cambios de pantallas como YAML para pegar en Studio, con el estilo de
FUENTE\pantalla_VistaVMO\screen1.txt. Responde en español.
Cambio que necesito: <describa el cambio>
```

## Decisiones de diseño y lecciones aprendidas
No hay notas de los autores sobre sus decisiones. Esto es lo que se ve en las capturas y en el YAML:
- **Módulos por función**: Ingeniería solo consulta. Gerencia/Supervisores, además, asigna personal, edita y administra los proyectos.
- **Filtros de la vista general**: prioridad, ola, NIP, sección, etapa FEL y presupuesto, además de búsqueda por nombre y fecha. La ola admite valores de programa (INDIO, GASODUCTO, TERMINALES) además de OLA 01–03.
- **Asignaciones y estimados en listas separadas**, relacionadas con el proyecto por `ProyectoID`. Al editar, la pantalla carga las colecciones `colAsignacionesProyecto` y `colEstimados` y refresca las listas (`coleccion.txt.txt`).
- **Búsqueda de personas** con `Office365Users.SearchUser` y el usuario como la parte del correo antes de la `@` (`resoso.txt`).
- En la presentación (09/12/2026), el modo «Play» pedía iniciar sesión, así que las capturas se tomaron en la **vista previa de Studio**, sin guardar ni publicar nada.

## Cómo verificar que quedó bien
- La pantalla principal muestra los cuatro módulos y la vista general carga el número de proyectos con los filtros funcionando, incluido el de ola.
- Al editar un proyecto se ven sus asignaciones por sección, horas por año fiscal y estimados. Los cambios quedan en las listas de SharePoint.
- Al día siguiente a las 6:00, los proyectos nuevos aparecen en `LM-Proyectos` (flujo LM_VMO).
- Los tableros por ola muestran, para cada fase FEL, proyectos, horas-hombre y presupuesto distintos y coherentes con las listas.
