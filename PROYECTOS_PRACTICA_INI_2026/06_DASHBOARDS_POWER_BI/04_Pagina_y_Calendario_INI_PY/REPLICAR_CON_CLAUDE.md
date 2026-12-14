# Replicar o continuar con Claude: página y calendario de cumpleaños de INI-PY

## Contexto mínimo
Saúl Barría renovó la página de SharePoint del Equipo de Ingeniería de Proyectos (INI-PY), dentro del sitio de Ingeniería, área «INI». Tiene la foto del equipo, un mosaico (Ingeniería de Proyectos, Equipo, Portafolio de proyectos), la misión, 21 enlaces rápidos y «Nuestro compromiso».

También armó el calendario de cumpleaños del equipo:
- la lista de SharePoint `Calendario_Cumpleaños_INI-PY`, en el sitio «Lista_VMO», con las columnas Nombre, Fecha, Mes y Usuario;
- un informe de Power BI de una página, con 12 tablas (una por mes) y tarjetas de totales.

En esta carpeta **solo hay capturas**, con los datos personales tapados. El `.pbix` y las fotos del personal no se guardan aquí porque contienen datos personales.

## Requisitos del equipo
- Cuenta de trabajo con permiso de edición en la página de INI-PY y en el sitio «Lista_VMO». Si Edge pide iniciar sesión, que lo haga el usuario.
- Power BI Desktop (Microsoft Store) para el informe.
- Para capturas automáticas: el Edge con la sesión de trabajo (`edgereal.exe` y las herramientas del proyecto `08_…\02_Presentacion_Practica_INI_2026\FUENTE\herramientas_navegador`).
- El disco C: está casi lleno: trabaje en `D:\ClaudeTemp\INI-PY`.

## Pasos para reconstruir, ejecutar y probar
1. **Página**: edite la página en SharePoint (**Editar**). Cambie solo lo que pida el usuario y vuelva a **Publicar**. SharePoint guarda el historial de versiones de la página, por si hay que deshacer.
2. **Lista**: para agregar o corregir cumpleaños, edite la lista directamente. No copie sus datos fuera de SharePoint.
3. **Informe**:
   - copie el `.pbix` original (`C:\Users\FABLAB\Downloads\Presentación viernes\Saul\Calendario_Cumpleaños_INI-PY.pbix`) a `D:\ClaudeTemp\INI-PY\`;
   - ábralo con Power BI Desktop y actualice los datos;
   - si Claude va a editarlo, guárdelo como `.pbip`: ya usa el formato PBIR, con una página y visuales `tableEx`, `cardVisual`, `textbox`, `shape` e `image`;
   - publíquelo en la misma área de trabajo.
4. Para documentarlo en el repositorio, tome capturas y **tape nombres, fechas, usuarios y fotos de perfil** antes de copiarlas (como `inipy_07_calendario.png`).

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de 06_DASHBOARDS_POWER_BI\04_Pagina_y_Calendario_INI_PY.
Es la página de SharePoint de INI-PY y su calendario de cumpleaños (lista Calendario_Cumpleaños_INI-PY y un
informe de Power BI de una página). Son datos personales: no copies nombres ni fechas fuera de SharePoint y
tapa cualquier dato personal en las capturas. Trabaja en D:\ClaudeTemp\INI-PY. No publiques la página ni el
informe sin preguntarme. Responde en español.
Cambio que necesito: <p. ej. agregar un enlace a la página / resaltar el mes actual en el informe>
```

## Decisiones de diseño y lecciones aprendidas
No hay notas del autor sobre sus decisiones. Esto es lo que se ve en las capturas y en el `.pbix`:
- **Enlaces en una sola sección** («ENLACES»): 21 mosaicos azules con icono, entre ellos SIA, Registro de Tiempo y Planilla, Kiosco del Colaborador y Bóveda de Planos.
- **Lista simple para los cumpleaños**: Nombre, Fecha, Mes (etiqueta de color) y Usuario.
- **Informe de una página**: 12 tablas fijas, una por mes, con el texto «Sin celebraciones este mes» cuando un mes queda vacío. Usa las columnas Nombre, Fecha y Mes y las medidas `TotalCelebraciones`, `MesesConFechas`, `AñoActual` y `ColorFondoMes`.
- **Privacidad**: los datos de cumpleaños y los retratos no se guardan en el repositorio. Las capturas se publican con esos datos tapados.
- En la presentación (09/12/2026), el `.pbix` no se abrió (requería Power BI Desktop) y se mostró la lista abierta desde la página de INI-PY.

## Cómo verificar que quedó bien
- La página muestra el título, la foto del equipo, el mosaico, la misión, los 21 enlaces y «Nuestro compromiso». Cada enlace abre su destino; «Calendario de Cumpleaños» abre la lista.
- En el informe, cada persona aparece en la tabla de su mes, los meses vacíos dicen «Sin celebraciones este mes» y las tarjetas cuadran con la lista.
- Ninguna captura ni archivo nuevo del repositorio muestra nombres, fechas de cumpleaños, usuarios ni retratos del personal. La única excepción es la foto del equipo que forma parte de la página publicada.
