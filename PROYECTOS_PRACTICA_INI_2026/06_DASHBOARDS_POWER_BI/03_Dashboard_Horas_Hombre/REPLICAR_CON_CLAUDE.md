# Replicar o continuar con Claude: Dashboard de Horas Hombre

## Contexto mínimo
Tablero de Power BI de la División de Ingeniería con la distribución de horas hombre por sección, equipo, año fiscal, macrocuenta y proyecto, y una página de cálculo de personal (puestos ocupados frente a necesarios). Saúl Barría lo arregló. La versión vigente, «INI - DASHBOARD - HORAS HOMBRE v7», está publicada en el servicio de Power BI. En esta carpeta **solo hay capturas**.

## Requisitos del equipo
- Windows 10 con **Power BI Desktop** (Microsoft Store) y una cuenta de la ACP con acceso al área de trabajo donde está publicado el informe.
- Microsoft Edge con la sesión de trabajo iniciada, para abrir el informe en el servicio.
- El disco C: está casi lleno: trabaja en `D:\ClaudeTemp\<proyecto>`.

## Pasos para reconstruir, ejecutar y probar
1. En el servicio de Power BI, abre «INI - DASHBOARD - HORAS HOMBRE v7» y usa **Archivo > Descargar este archivo** para obtener el `.pbix`.
2. Guárdalo en `D:\ClaudeTemp\HorasHombre\`. Si Claude va a editarlo, ábrelo en Desktop y usa **Guardar como > .pbip** (PBIR + TMDL).
3. Haz los cambios, actualiza y vuelve a publicar en la misma área de trabajo.
4. Copia el `.pbix` final a `ENTREGABLE\` de esta carpeta.

## Prompt sugerido
```text
Quiero continuar el "INI - DASHBOARD - HORAS HOMBRE v7" (Power BI). Lee el README.md de
06_DASHBOARDS_POWER_BI\03_Dashboard_Horas_Hombre y mira las 5 capturas de DOCUMENTACION\Capturas.
Ya descargué el .pbix y lo guardé como PBIP en D:\ClaudeTemp\HorasHombre.
Edita solo los archivos PBIR/TMDL con Power BI Desktop cerrado, conserva el estilo de los tableros INI
(ver 06_DASHBOARDS_POWER_BI\02_Dashboard_INI_Seguimiento_Proyectos) y dime qué abrir para comprobarlo.
Cambio que necesito: <describe el cambio>
```

Para retomar el video interrumpido:
```text
Haz un video del dashboard "INI - DASHBOARD - HORAS HOMBRE v7" parecido al de D:\1930 (Puzzle Verse).
El informe está abierto en Edge. Usa las capturas de D:\ClaudeTemp\PresentacionViernes\boveda\hh\ como
referencia del recorrido por las 5 páginas. Trabaja en D:\ClaudeTemp, no en C:.
```

## Decisiones de diseño y lecciones aprendidas
- El tablero sigue el estilo INI: encabezado azul marino con el logo del Canal y la sigla INI, tarjetas blancas redondeadas y segmentadores con fondo #3F3E6C.
- La página «Cálculo de personal» indica en su nota al pie que el personal necesario se calcula con estadísticas de los AF2023 y AF2024, promediando las horas de los proyectos que no están en el máster.
- En el intento de video (10/12/2026), el informe se abrió en pantalla completa en el segundo monitor y la grabación movía el ratón del usuario. Para salir de la pantalla completa de Power BI se pulsa **Esc**.

## Cómo verificar que quedó bien
- El informe muestra las 5 páginas, con las mismas cifras de las capturas para los mismos filtros (por ejemplo, año fiscal 2025 en la página 1).
- Los filtros de año fiscal, vista, sección y equipo afectan a todos los visuales.
- La fecha «Datos actualizados el …» del encabezado del servicio es la de la última actualización.
