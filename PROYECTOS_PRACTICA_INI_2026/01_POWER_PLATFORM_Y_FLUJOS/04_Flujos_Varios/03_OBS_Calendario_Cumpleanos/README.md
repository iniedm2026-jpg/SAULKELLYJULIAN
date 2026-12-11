# OBS calendario de cumpleaños — PNG 4K mensual

## Qué es

El flujo **OBS Automatización Calendario** (IN_Prod) corre el **día 28 de cada mes a las 5:00** (hora de Panamá).
Genera la imagen del calendario de cumpleaños de la División INI del mes siguiente, para la pantalla OBS. La imagen
es «Cumpleaños INI \<Mes\> \<Año\>.png», de 3840×2160, y se guarda en `Documents/Calendarios OBS` del sitio
CumpleaosdivisionINI.

- **Cumpleaños**: «Lista cumpleañeros INI». El Title es «APELLIDO, NOMBRE». Se usan el mes y el día de
  FechaParaCalendario.
- **Feriados**: «Calendario Dias Festivos» del sitio TestTeam, la misma lista que usan los flujos de horas SIA.
- **Días de pago**: lunes cada 14 días desde el 3/2/2025. Si caen en feriado, pasan al día hábil anterior. La regla se
  dedujo de los ejemplos.
- **Día opcional**: todos los viernes.

**Proceso**:

1. Arma el HTML.
2. Lo comprime con el Office Script **CrearZipHtml** de OPP-S (libro `OPPSzip.xlsx`; ver el proyecto OPP-S).
3. Adobe `CreatePDFFromStaticHtml` lo pasa a PDF.
4. Adobe `ExportPDFToImage` lo pasa a PNG dentro de un zip.
5. Lo descomprime en «_temporal», que después va a la papelera.
6. Guarda el PNG con `CreateFile`.
7. Comprueba que los primeros 24 bytes sean los de un PNG de 3840×2160.

La variable `MesAGenerar` (aaaa-mm) permite regenerar un mes concreto; vacía significa el mes siguiente.

**Adornos opcionales** en `Calendarios OBS/Adornos`:

- «Adornos MM.png» o «Adornos general.png»: franja derecha de 646×1800, opaca.
- «Adornos MM barra.png»: 270×280, va sobre la barra.

## Versión incluida

- `ENTREGABLE\OBS Automatización Calendario__6a4f0a16-….json`: versión viva, modificada el 01/12/2026 14:31 UTC
  (versión 4K) y descargada el 11/12/2026.
- `ENTREGABLE\ejemplo_salida\real_2027-01.png`: salida real de enero de 2027, de la prueba del 01/12 (run
  `08584054711962981824575090017CU23`).
- `FUENTE\generar.py`: genera la definición y una vista previa local. Uso: `py -I generar.py [aaaa-mm]`. La vista
  previa necesita `listas.json`, que no se copió porque tiene datos personales; se vuelve a bajar con
  `leer_listas.mjs`.
- `DATOS\adornos4k\`: los adornos usados en la versión 4K.
- `DOCUMENTACION\pruebas\`: vistas previas y recortes de comprobación (zoom 4K, estrella, flujo reducido).

## Lecciones de Adobe

- Adobe exporta a 72 ppp: los px CSS × 0,75 son los px del PNG. Por eso la página mide 5120×2880 px, el contenido se
  escala ×2,667 y los adornos ×2.
- Cualquier transparencia (opacity o un PNG con alfa) hace que el PNG salga con los colores apagados, porque pasa por
  CMYK. Los globos y los adornos tienen que ser opacos.
- `pageSize: "Default"` respeta el `@page` del HTML.
- El conector de SharePoint entrega las columnas de solo fecha sin zona («…T00:00:00»); la API REST las entrega en UTC.

## Pendientes

- Unos 9 nombres están invertidos en la lista («NOMBRE, APELLIDO»).
- La lista de feriados llegaba solo hasta el 1/1/2027: hay que completarla para 2027.
