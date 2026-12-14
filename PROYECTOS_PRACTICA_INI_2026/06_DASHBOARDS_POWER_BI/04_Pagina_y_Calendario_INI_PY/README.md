# Página de SharePoint y calendario de cumpleaños de INI-PY

## Qué es
Nueva página de SharePoint del **Equipo de Ingeniería de Proyectos (INI-PY)**, dentro del sitio de Ingeniería en SharePoint, y su **calendario de cumpleaños**: una lista de SharePoint con los cumpleaños del equipo y un informe de Power BI de una página que los muestra mes a mes. Aquí solo hay capturas: la página, la lista y el informe viven en SharePoint y Power BI.

**La página** (diapositiva 14; capturas del 09/12/2026):
- Título «INGENIERÍA DE PROYECTOS» y la foto del equipo.
- Mosaico de accesos: «Ingeniería de Proyectos», «Equipo» y «Portafolio de proyectos».
- «Misión del Equipo de Ingeniería de Proyectos»: INI-PY como autoridad técnica de la ACP dentro del modelo VMO (*Value Management Office*), que acompaña los proyectos de inversión desde la necesidad hasta la puesta en servicio.
- «ENLACES»: 21 accesos directos a sistemas y documentos de uso diario:
  - normas y especificaciones: Estándares ASTM, Especificaciones Sistemas Eléctricos, Especificaciones de Proyectos;
  - SIA: Creación de nuevo SIA, SIA Diario;
  - herramientas: GIS, AutoDesk, Aula Virtual, Sistema de Administración de Activos;
  - vehículos: Vehículos INIE, Vehículos INIC;
  - personal: Formularios del Canal, Kiosco del Colaborador, Registro de Tiempo y Planilla;
  - proyectos: Submittals (PDMS-INI), Proyectos prioritarios, Estimados de Costos Enviados, Documentos y plantillas, **Bóveda de Planos**;
  - cumpleaños: Coordinación de Cumpleaños, **Calendario de Cumpleaños**.
- «NUESTRO COMPROMISO», con la frase del equipo.

![Misión y enlaces de la página de INI-PY](DOCUMENTACION/Capturas/inipy_04.png)

**El calendario de cumpleaños** (diapositiva 15):
- **Lista de SharePoint** `Calendario_Cumpleaños_INI-PY`, en el sitio «Lista_VMO» (el mismo de VMO). Tiene las columnas Nombre, Fecha, Mes (etiqueta de color por mes) y Usuario. Se abre desde el enlace «Calendario de Cumpleaños» de la página.
- **Informe de Power BI** `Calendario_Cumpleaños_INI-PY`. Su estructura se leyó del `.pbix` sin abrir los datos:
  - una sola página (1320 × 720) titulada «Calendario de Cumpleaños», con el subtítulo «EQUIPO DE INGENIERÍA DE PROYECTOS - INI-PY» y los textos «Doce meses para celebrar a las personas que hacen el equipo» y «Que cada quien tenga su día»;
  - 12 tablas, una por mes. Si un mes no tiene fechas, muestra «Sin celebraciones este mes»;
  - tarjetas con el total de celebraciones y los meses con fecha;
  - tema Fluent 2 y la marca «Uso interno».
- No hay captura del informe: para la presentación se usó la lista.

![Lista del calendario de cumpleaños, con los datos personales tapados](DOCUMENTACION/Capturas/inipy_07_calendario.png)

**Sesión de fotos del personal** (diapositiva 16, solo como referencia): Saúl hizo una sesión de retratos del personal de INI-PY con fondo verde (croma), para tener fotos uniformes que se puedan recortar y usar en distintos materiales del equipo. Las fotos **no se incluyen** porque son imágenes de personas.

No confundir este calendario con el flujo «OBS Automatización Calendario» (`01_POWER_PLATFORM_Y_FLUJOS/04_Flujos_Varios/03_OBS_Calendario_Cumpleanos`). Ese flujo genera cada mes la imagen de cumpleaños de toda la División INI para las pantallas OBS, a partir de otra lista y otro sitio.

## Autores y fechas
- **Saúl Barría**, según la presentación (diapositivas 14 a 16) y la repartición de archivos: «página INI-py (modificada y cambiada, mostrar como se ve)», «Calendario» y «fotos INI-py».
- Página: en las capturas del 09/12/2026 dice «Published on 12/2/26» (formato de EE. UU.: 2 de diciembre de 2026). Es la fecha de la última publicación, no necesariamente la de la primera versión.
- Informe de Power BI: el `.pbix` se guardó el 09/12/2026 (fecha interna del archivo). No se puede confirmar cuándo se crearon la lista y el informe.
- Fotos: 16 de las 23 fotos extraídas tienen fecha EXIF del 01/10/2026. El ZIP interno es del 29/10/2026.
- Las capturas las tomó Claude Code el 09/12/2026 para la presentación, en el Edge con la sesión de trabajo. No hay sesiones de Claude Code sobre la construcción de la página, la lista o el informe.

## Versión incluida
- **Solo capturas**: 7 PNG del 09/12/2026, copiados de `08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/02_Presentacion_Practica_INI_2026/DATOS/capturas/inipy_*.png`. Cuando se copiaron (14/12/2026) se taparon datos personales e internos:
  - en todas: el nombre y la foto de la cuenta en la barra de SharePoint;
  - en `inipy_06.png`: la dirección interna que mostraba la barra de estado del navegador;
  - en `inipy_07_calendario.png`: los nombres, las fechas y los usuarios de la lista. Solo queda visible la columna Mes.
- La foto del equipo de `inipy_01.png` e `inipy_02.png` no se tapó porque es parte de la página publicada.
- No se incluye el `.pbix` ni ningún dato de cumpleaños (ver «Archivos no incluidos»).

## Estructura de la carpeta
```text
DOCUMENTACION/Capturas/
  inipy_01.png              inicio: título «Ingeniería de Proyectos» y foto del equipo
  inipy_02.png              foto del equipo y mosaico (Ingeniería de Proyectos, Equipo, Portafolio de proyectos)
  inipy_03.png              mosaico y misión del equipo
  inipy_04.png              misión y primeros enlaces
  inipy_05.png              los 21 enlaces y «Nuestro compromiso»
  inipy_06.png              igual que la 05, con el cursor sobre «Bóveda de Planos»
  inipy_07_calendario.png   lista Calendario_Cumpleaños_INI-PY (datos personales tapados)
```

## Cómo abrir o usar
- **Página**: sitio de Ingeniería en SharePoint, área «INI», página «Ingeniería de Proyectos». Se necesita la cuenta de trabajo.
- **Lista**: enlace «Calendario de Cumpleaños» de la página, o sitio «Lista_VMO» > `Calendario_Cumpleaños_INI-PY`.
- **Informe**: en el servicio de Power BI (el `.pbix` está vinculado a un informe publicado), o abriendo el `.pbix` original con Power BI Desktop (ruta en «Archivos no incluidos»).

## Manual
No existe.

## Tecnologías y librerías
- SharePoint Online: página moderna con imagen, mosaico, texto y enlaces rápidos; listas de SharePoint.
- Power BI Desktop y servicio: informe en formato PBIR, tema Fluent 2 (CY26SU08), objetos visuales de tabla, tarjeta, forma, cuadro de texto e imagen.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\Presentación viernes\Saul\Calendario_Cumpleaños_INI-PY.pbix` (1,4 MB, 09/12/2026) | **Datos personales**: su modelo contiene los nombres y fechas de cumpleaños del equipo |
| Lista `Calendario_Cumpleaños_INI-PY` (sitio «Lista_VMO») | **Datos personales**; no se exportó |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Saul\FOTOS INI-PY.zip` (194 MB) y su copia en `…\Saul\PARA PRESENTACION - Saúl Barria\FOTOS INI-PY.zip` | **Fotos de personas** (retratos del personal) |
| `D:\ClaudeTemp\PresentacionViernes\fuentes\fotos_inipy\` (23 imágenes extraídas el 09/12/2026) | **Fotos de personas** |
| `D:\ClaudeTemp\PresentacionViernes\capturas\_inipy_fotos.jpg` y `_inipy_mosaico.png` | Hojas de contacto temporales de la presentación |
| Capturas originales sin tapar: `08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/02_Presentacion_Practica_INI_2026/DATOS/capturas/inipy_*.png` | Se usaron las versiones con datos tapados. Las originales siguen en el proyecto de la presentación |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- La página está publicada (última publicación vista: 02/12/2026). La lista y el informe están en SharePoint y Power BI.
- **Pendiente:** una captura del informe de Power BI con datos de prueba, o con los nombres tapados, para documentarlo.
- La sesión de fotos (diapositiva 16) solo se menciona; sus archivos no se guardan en el repositorio.
