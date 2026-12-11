# Replicar o continuar con Claude: informe final y documento técnico (UTP-FISC)

## Contexto mínimo
Julián Fumarola debía entregar a la UTP-FISC su trabajo de graduación (práctica profesional en la División de
Ingeniería de la ACP). Claude generó por programa tres documentos:
- el **informe de avance** (octubre): un anexo al anteproyecto;
- el **informe final**, que sigue el Plan de Contenido del anteproyecto y los Art. 52-54 del reglamento de 2018;
- el **documento técnico** de cómo se hizo cada solución.

Lo que hay que leer primero es `FUENTE/InformeFinal/PLAN_CONTINUAR.md`: tiene el estado, la lista de partes y las reglas.

## Requisitos del equipo
- Windows 10, **Python 3.12 con el lanzador `py`**. En Bash, `python` es el alias de la Tienda: no usarlo.
- Librerías ya instaladas: Pillow 12 y matplotlib 3.8. **pip está bloqueado** por el proxy corporativo (falla SSL), así
  que hay que usar lo que ya está instalado.
- Microsoft Word de escritorio (COM) para actualizar campos y exportar el PDF.
- Fuente Arial instalada (Windows la trae).
- Disco C: casi lleno: trabajar en `D:\ClaudeTemp\InformeFinal` y `D:\ClaudeTemp\Anteproyecto`.
- Solo para rehacer los inventarios: Node.js y el servidor MCP `power-automate` (`C:\Users\FABLAB\mcp-servers\power-automate\lib.mjs`
  da el token). También el MCP `pac-cli`. Todo en solo lectura.

## Reconstruir el informe final y el documento técnico
Los scripts tienen rutas absolutas. Lo más simple es copiar `FUENTE/InformeFinal` a `D:\ClaudeTemp\InformeFinal` y
`FUENTE/Anteproyecto` a `D:\ClaudeTemp\Anteproyecto`. Los generadores toman el logo de la FISC de
`Anteproyecto/unpacked/word/media/image2.png`. Si no, cambie las constantes `FIG`, `CAP`, `LOGO_FISC` y `sys.path` de
cada script.

Las capturas de la app de planos (`CAP`) se leen de `D:\Proyectos práctica JFUMAROLA\Planos visión artificial\docs\capturas\`.
Las dos que se usan están en `DATOS/capturas_planos/`.

```powershell
cd D:\ClaudeTemp\InformeFinal\scripts
py figuras_final.py                       # regenera las figuras nuevas en ..\figuras (opcional; ya están)
py construir_informe.py D:\ClaudeTemp\InformeFinal\prueba\informe.docx
py construir_tecnico.py D:\ClaudeTemp\InformeFinal\prueba\tecnico.docx
powershell -ExecutionPolicy Bypass -File actualizar_word.ps1 -Docx D:\ClaudeTemp\InformeFinal\prueba\informe.docx -Pdf D:\ClaudeTemp\InformeFinal\prueba\informe.pdf
powershell -ExecutionPolicy Bypass -File actualizar_word.ps1 -Docx D:\ClaudeTemp\InformeFinal\prueba\tecnico.docx -Pdf D:\ClaudeTemp\InformeFinal\prueba\tecnico.pdf
```

Partes del informe, en este orden: `informe_parte1`, `informe_p2_marc`, `informe_p2_opps`, `informe_p2_planos`,
`informe_p2_cierre` e `informe_p3`, con `datos_planos`. Partes del documento técnico: `tecnico_parte0`, `tecnico_marc`,
`tecnico_opps`, `tecnico_planos` y `tecnico_cierre`.

El contenido se escribe como tuplas (`("h2", …)`, `("p", …)`, `("tabla", …)`, `("fig", …)`). Dentro del texto se usan
`**negrita**`, `*cursiva*`, `` `código` `` y citas `{cite:Tag}`. Las fuentes bibliográficas están en `fuentes.py`.

## Reconstruir el informe de avance (octubre)
```powershell
# construir_docx.py espera estos archivos en D:\ClaudeTemp\Anteproyecto:
#   unpacked\ (anteproyecto descomprimido; incluido en FUENTE) y original_2026-10-23.docx (= DATOS\Anteproyecto … FISC.docx)
copy "DATOS\Anteproyecto Fumarola Julián Final FISC.docx" D:\ClaudeTemp\Anteproyecto\original_2026-10-23.docx
cd D:\ClaudeTemp\Anteproyecto\scripts
py figuras.py D:\ClaudeTemp\Anteproyecto\figuras
py construir_docx.py D:\ClaudeTemp\Anteproyecto\informe_actualizado.docx
powershell -ExecutionPolicy Bypass -File actualizar_word.ps1 -Docx D:\ClaudeTemp\Anteproyecto\informe_actualizado.docx -Pdf D:\ClaudeTemp\Anteproyecto\informe_actualizado.pdf
```

## Prompt sugerido
```text
Lee README.md, REPLICAR_CON_CLAUDE.md y FUENTE/InformeFinal/PLAN_CONTINUAR.md de esta carpeta. Es el informe final y el
documento técnico de la práctica profesional (UTP-FISC) de Julián Fumarola, ya entregados el 04/12/2026.
Copia FUENTE/InformeFinal a D:\ClaudeTemp\InformeFinal y FUENTE/Anteproyecto a D:\ClaudeTemp\Anteproyecto (sin borrar
nada que ya exista) y trabaja ahí. No sobrescribas los documentos entregados: genera archivos NUEVOS.
Lo que necesito ahora es: <p. ej., redactar el subproyecto 2 (Gestión de Entregables) en sus espacios reservados:
3.3.2, 4.2.2 y anexo F del informe, y capítulo 4 del técnico>.
Reglas: documento para la universidad, sin GUID, URL internas, correos ni nombres del personal operativo (usar roles);
referencias IEEE con campos de Word; después de construir, ejecuta actualizar_word.ps1 y verifica que el cuerpo siga
teniendo 75 páginas o más. Responde en español y al terminar dame la ruta exacta de los archivos.
```

## Decisiones de diseño y lecciones aprendidas
- **Documento externo.** Va a la universidad: sin GUID, URL internas, correos ni nombres del personal operativo; se
  usan roles y nombres funcionales. Por eso solo se usaron dos capturas de la app de planos (`hallazgos.png` y
  `juego.png`): las demás muestran nombres o rutas personales.
- **Generador propio de OOXML** en lugar de python-docx (que no está instalado). Aplica el formato del reglamento:
  - Arial 12, interlineado 1,5 y tamaño carta;
  - márgenes de 1,5" a la izquierda y 1" en los demás lados;
  - preliminares con números romanos y cuerpo con arábigos;
  - portadillas de capítulo sin número.
- **Referencias.** Se hicieron con citas y bibliografía nativas de Word (`customXml/item1.xml`, LCID 2058) en estilo
  IEEE. Se verificó que cada URL respondiera 200.
- **Word deja «Available:» en inglés** en IEEE aunque el idioma sea español. `actualizar_word.ps1` lo traduce después de
  actualizar, y hay que volver a ejecutarlo si alguien pulsa F9.
- **Informe de avance.** Al actualizar con Word COM, actualizar **solo** los TOC del informe (código con
  `InformeAvance`, `\c "Tabla"` o `\c "Figura"`). Un `Fields.Update()` global renumera las citas y la bibliografía del
  anteproyecto. Después de cada cambio, comparar las págs. 1-22 contra el original.
- **Cuerpo del informe.** Debe tener 75 páginas o más (Art. 54); no cuentan los preliminares, la introducción, las
  referencias ni los anexos. Se mide con los marcadores `InicioCuerpo` y `FinCuerpo`.
- **Archivos abiertos.** Si el usuario tiene el documento abierto en Word, generar uno nuevo y no sobrescribirlo
  (así se hizo en octubre).
- **Qué no documentar:** la pantalla «Ayuda» de Marcaciones (se eliminará) ni «Screen1» (no es navegable). El flujo
  `Get_Teams_TimeCards_INI-PY` no es parte de la solución; solo se usó para validar en diciembre. **Nunca tocarlo.**
- **Datos fijos:** práctica del 11/05 al 30/10/2026, de 7:00 a 15:30, en Corozal Oeste. Versiones finales de las
  soluciones del 02/12/2026.
- **Agentes.** En la primera vuelta, los agentes de inventario se cortaron por el límite de uso. Conviene que escriban
  sus resultados por partes en archivos.
- **Secretos.** Los JSON de los flujos HTTP de Marcaciones traen el secreto de cliente de Azure AD. No los copie a
  ningún repositorio ni los cite en documentos.

## Cómo verificar que quedó bien
1. `construir_*.py` termina sin «Citas sin fuente» e imprime el número de tablas, figuras y citas.
2. `actualizar_word.ps1` informa las páginas totales y «Cuerpo: páginas físicas X a Y». El cuerpo del informe debe
   tener 75 páginas o más (la versión entregada tiene 81).
3. Abrir el PDF y revisar:
   - índices sin «Error! Bookmark not defined»;
   - bibliografía con «Disponible:»;
   - figuras visibles;
   - numeración en romanos y arábigos;
   - portadillas sin número.
4. Fuera de la bibliografía, buscar en el texto:
   - URL (`sharepoint`, `pancanal`, `make.powerapps`);
   - correos (`@`);
   - GUID;
   - nombres propios del personal.
   No debe aparecer nada interno.
