# Replicar o continuar la clasificación de planos INI con Claude Code

## Contexto mínimo

Hay que identificar, en la bóveda SMPE-Raster (SharePoint del sitio de Ingeniería de la ACP), **solo** los planos de la División de Ingeniería (INI). Se trabaja con la exportación de la biblioteca a Excel y se entrega un inventario con enlaces y un control de revisión. El script es reanudable: lee lo anotado a mano en la hoja «Pendientes».

## Requisitos del equipo

- Python 3.12 (`py`) con pandas, lxml y openpyxl. En el equipo FABLAB ya están; `pip` puede fallar por el proxy.
- Excel (de escritorio o web) para revisar los resultados.
- Para la verificación visual (etapas 3 y 4), una de estas opciones:
  - una sesión de SharePoint en Edge que Claude pueda manejar (computer use, o la copia de Edge por CDP descrita en la memoria `edge-sesion-copia`);
  - la CLI `m365` con sesión iniciada (`! m365 login`).
- No pida credenciales ni extraiga cookies o tokens.

## Pasos para reconstruir, ejecutar y probar

1. Copie `FUENTE\` y `DATOS\` a una carpeta de trabajo en D:.
2. Genere los resultados:
   ```powershell
   py -I FUENTE\clasificar_planos_ini.py "DATOS\query (5)Saul_ 1.xlsx" "D:\trabajo_ini\resultados"
   ```
   Lee el Excel en solo lectura y crea una caché en `resultados\_trabajo`.
3. Para continuar desde lo entregado, copie primero `ENTREGABLE\CONTROL_REVISION_INI.xlsx` y `progreso.json` a la carpeta de salida. Luego anote `Resultado_Visual` (lista desplegable), `Numero_Leido_Cajetin` y `Evidencia_Visual` en «Pendientes» y vuelva a ejecutar.
4. Si hay que volver a exportar la biblioteca: abra `DATOS\query (5).iqy` con Excel de escritorio y sesión institucional, o exporte la vista desde SharePoint.

## Prompt sugerido

```text
Proyecto: identificación y clasificación de los planos electrónicos de la División de Ingeniería (INI) de la ACP en la
biblioteca SMPE-Raster. Carpeta: <RUTA> (copia de PROYECTOS_PRACTICA_INI_2026\02_APLICACIONES_DE_ESCRITORIO_Y_WEB\
05_Clasificacion_Planos_INI). Lee README.md y REPLICAR_CON_CLAUDE.md. Reglas del usuario: no modificar el Excel original
ni SharePoint; no incluir dudosos; no enviar planos a servicios externos; no pedir contraseñas ni extraer cookies o
tokens; no clasificar como INI solo por estar en el sitio de Ingeniería, por el logo, por el Edificio 721, Corozal
Oeste o la palabra «Ingeniería»; la serie 2077- sí es INI. Continúa con: <p. ej. «la verificación visual de los 54
pendientes usando el Edge con sesión» o «aplicar mis decisiones sobre Engineering Division/IPIG/2077 antiguos»>.
Reejecuta FUENTE\clasificar_planos_ini.py y entrega los Excel actualizados.
```

## Decisiones de diseño y lecciones aprendidas

Tomadas de la memoria `proyecto-planos-ini` y de la sesión `D--query`.

- **Criterios.**
  - Es INI: `Doc_Number` que empieza por `2077-` (se normalizan guiones y espacios y se conserva el valor original), o evidencia documental clara («División de Ingeniería», «Engineering Division», «Relocalización División de Ingeniería»…).
  - No basta la autoría «Engineering Division» en el membrete de planos históricos: hay 22 974 casos así, que quedaron descartados con indicio.
- **El nombre del archivo no es el número del plano.** Por ejemplo, `02P3.TIF` es el `2077-3`. En 155 de los 244 planos no coinciden.
- **Los hipervínculos no se pueden copiar sin más.**
  - Excel admite como máximo 65 530 hipervínculos por hoja. En el original, el resto venía como texto en `Name`.
  - El inventario vuelve clicables todos los enlaces, y se comprobaron contra las direcciones originales.
- **Fechas.** `Doc_Date` y `Rev_Date` vienen como números de serie de Excel (p. ej., 37468): se conserva el valor y solo se aplica formato de fecha.
- **Duplicados.** No se borran documentos distintos que comparten título. Las hojas y revisiones legítimas se conservan.
- **Honestidad de los contadores.** «Errores de acceso = 0» significa que no se intentó el acceso en vivo, no que todo abriera bien. No declare terminado el proceso mientras queden pendientes.
- **Herramientas del equipo.** En la sesión del 30/11 al 01/12, la columna «Código de edificio para planos» se agregó con Excel automatizado desde PowerShell. Ojo con la codificación: un script de PowerShell sin BOM daña las tildes.

## Cómo verificar que quedó bien

- Los dos `.xlsx` abren en Excel sin reparaciones, las fórmulas del «Resumen INI» calculan y los 4 gráficos se ven.
- Los enlaces de «Planos INI» abren el documento correcto.
- `progreso.json` cuadra: confirmados + descartados + pendientes = documentos revisados.
- El Excel original conserva su SHA-256 (`8BB0D743…`) y su fecha de modificación.
