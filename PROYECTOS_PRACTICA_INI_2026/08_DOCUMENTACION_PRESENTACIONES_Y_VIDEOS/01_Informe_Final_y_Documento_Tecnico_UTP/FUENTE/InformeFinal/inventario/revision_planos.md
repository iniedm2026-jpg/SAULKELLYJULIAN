# Inventario técnico · Revisión de planos por medio de visión artificial (RevisionPlanos) · versión 2.7.4

| Dato | Valor |
|---|---|
| Elaborado | 04/12/2026 |
| Estado documentado | Versión **2.7.4**, compilada el **03/12/2026** |
| Método | Lectura de las fuentes en modo de solo lectura. No se ejecutó la aplicación, el instalador, el entrenamiento ni las pruebas. Para leer los PDF se usó PyMuPDF; las capturas se revisaron visualmente. |
| Raíz del proyecto | En este documento se llama «la raíz». Todas las rutas son relativas a ella; la ruta absoluta está en «Datos internos». |
| Convenciones | Cada dato numérico o de versión cita su archivo de origen. «No consta» = no aparece en las fuentes. «Calculado» = derivado por el documentador de los archivos citados; no está escrito en ellos. «Solo README» = el dato solo aparece en `README.md` y no hay registro de una ejecución que lo respalde. |
| Apartados de detalle | Los apartados de detalle reproducen, ordenados por tema, cuatro lecturas exhaustivas del código: lectura y extracción; lista y reglas; orquestación, datos, reportes e interfaz; entrenamiento y pruebas. Sus títulos se renumeraron, pero dentro del texto pueden quedar referencias a la numeración original. Así se traducen:<br>• **lectura** (§5.2): «A1»-«A13» = documento, ocr, orientacion, imagenes, fuentes, detector, idw, estructura, zonas, base_texto, modelos/modelo_plano, extraccion y dxf; «D1» = relectura/contraste/inventor; «D2» = simbolos/marco/unidades; «D3» = acotado/globos; «D4» = tablas/notas; «D5» = vistas/cotas; «D6» = cajetin/revisiones/fechas;<br>• **reglas**: «§1» = §5.4; «§2»-«§8» = §5.5 (referencia, ingeniería, verificación, partes, juego, ortografía, hallazgo); «§9»-«§10» = §5.6;<br>• **orquestación**: «§0» y «§2» = §3.5; «§1» = §7.6; «§3» = §8.2; «§4» = §8.3; «§5» = §9.2; «§6» = §7.5; «§7» = §7.4; «§9» = §3.6;<br>• **entrenamiento y pruebas**: «A.1»-«A.13» = §5.3; «B.1»-«B.5» = §11.2. |
| Anonimización | En las secciones 1 a 15 no se copian nombres de personas, correos ni rutas internas: se usan roles. Lo que hace falta conservar está en «Datos internos (no publicar)», al final. |

---

## 1. Propósito y alcance

### 1.1 Qué es

RevisionPlanos es una aplicación de escritorio para Windows que apoya la revisión de planos de **Diseño de Máquinas** de la Autoridad del Canal de Panamá (ACP). Fuentes: `README.md` línea 3 y docstring de `rvp/__init__.py`.

Hace cuatro cosas:
- lee el plano: Inventor `.idw` sin Inventor, PDF vectorial, PDF escaneado, imagen o DXF;
- extrae su contenido: cajetín, revisiones, vistas con su escala, cotas con tolerancias, tablas, notas, tolerancia general, globos, símbolos y zonas del marco;
- aplica la lista de verificación DM;
- entrega **hallazgos trazables** que un revisor valida.

La lista DM se basa en dos fuentes (`README.md`):
- «Guía para el desarrollo de planos 2025» de la ACP: §2.8, §B y Anexos 32 a 34;
- ASME Y14.5-2018.

### 1.2 Problema que resuelve

Revisar a mano un plano contra la Guía ACP 2025 y ASME Y14.5 obliga a comprobar decenas de puntos. El manual lista 103 códigos, de A-01 a IA-01 (`docs/Manual_de_usuario.pdf`, págs. 6-8; conteo calculado). Varios de esos puntos son tediosos y propensos a omisiones:
- consistencia del cajetín;
- fechas;
- correspondencia entre globos e ítems;
- formato de cada cota;
- ortografía;
- coherencia entre los planos de un juego.

A eso se suma que los planos llegan en formatos heterogéneos:
- `.idw` de Inventor 2009;
- PDF de AutoCAD con caracteres sin Unicode;
- PDF sin capa de texto con el dibujo girado;
- escaneos.

El piloto con el juego 5029 (30 planos `.idw`) mostró errores reales que la aplicación encuentra. Son candidatos, pendientes de validar (`README.md`, «Resultado del piloto con el juego 5029»):
- arrastre de celdas al copiar filas: «ASTM D2001 … G22» frente a «D2000 … G21»; «GRADE 90-60 → 90-61»;
- notas sin completar: «3.WELD ?????»;
- un bloque de notas duplicado fuera de la hoja;
- errores de plantilla repetidos en 14 planos: «DIMESIONAL TOLERANCES»;
- 3 cotas cuyo valor escrito no coincide con lo dibujado.

### 1.3 Qué entrega y qué no entrega

Cada hallazgo trae lo que pide la base de conocimiento del piloto (`Nuevo visor artificial/CLAUDE.md` §7; `README.md`):
- evidencia y ubicación;
- consecuencia;
- fundamento y su clasificación;
- corrección propuesta;
- prioridad: alta, media o baja;
- certeza: observable, inferencia o no verificable.

Además, el hallazgo se marca con su número sobre la hoja.

Los hallazgos quedan **pendientes** hasta que el revisor los valida. La validación puede ser: confirmado, descartado, requiere datos o pendiente.

La aplicación **no emite dictámenes de conformidad** (`README.md`; `docs/Manual_de_usuario.pdf` pág. 1). «Lo que no encuentra no demuestra que el plano cumpla».

### 1.4 Usuarios (roles)

| Rol | Uso |
|---|---|
| Revisor (usuario de la aplicación) | Analiza planos, valida cada hallazgo y genera los reportes. Su nombre se configura como «Usuario revisor» y queda en las validaciones (`docs/Manual_de_usuario.pdf` pág. 5). |
| Revisor senior de Diseño de Máquinas | Valida hallazgos y criterios. Decide los conflictos C-01 a C-07 entre fuentes (`Nuevo visor artificial/00_control/CONFIGURACION.md` §5). Según el manual, ningún punto está validado todavía por el senior (pág. 5). |
| Dibujante o ingeniero autor del plano | Recibe la corrección propuesta y «lo que aprende el autor» (`CLAUDE.md` §1: «Ayuda al dibujante, ingeniero y revisor»). |
| Responsable del piloto y contacto de TI | Roles previstos, con nombre «PENDIENTE» en `CONFIGURACION.md` §2. |

### 1.5 Alcance

**Disciplina:** solo Diseño de Máquinas (`CONFIGURACION.md` §3). Tipos de plano:
- **E**: ensamble o mecanismo (Anexo 32);
- **P**: partes (Anexo 33);
- **H**: hidráulico o neumático (Anexo 34).

Pueden aparecer también fabricación soldada y hojalatería.

**Fuera de alcance:** topografía, geotecnia, civil, arquitectura, estructural, sistemas mecánicos y eléctrica. La aplicación abre cualquier PDF, pero sus hallazgos no aplican a otras disciplinas (`README.md`, «Limitaciones conocidas»).

**Funciones:**
- analizar uno o varios planos, o una carpeta;
- cruzar el juego completo (M-01 a M-08);
- comparar con la revisión anterior del mismo número (L-03);
- validar los hallazgos;
- generar reportes PDF, Excel y Markdown;
- usarse desde la línea de comandos (`README.md`; `rvp/app.py`).

**Principios** (`docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` §5):
- ningún dato sale del equipo;
- no se modifican los CAD;
- las cotas de fabricación no se miden en píxeles;
- cada dato distingue lo escrito, lo extraído del CAD y lo inferido;
- los hallazgos nuevos empiezan pendientes;
- cada mejora se mide con una verdad transcrita a mano y con un control que nadie ajusta.

**Origen:** la aplicación nace del proyecto «Nuevo visor artificial». Es una base de conocimiento portable con la lista DM, criterios, decisiones, cobertura, normas, casos y plantillas (`Nuevo visor artificial/README.md`). Sus instrucciones están en `CLAUDE.md`, versión 1.1 del 13/10/2026.

---

## 2. Versión actual e historial

### 2.1 Versión actual: 2.7.4 del 03/12/2026

| Evidencia | Valor | Archivo |
|---|---|---|
| Constante de versión | `VERSION = "2.7.4"` | `rvp/__init__.py` |
| Título del README | «Revisión de Planos por Visión Artificial · versión 2.7.4» | `README.md` (modificado 03/12/2026 18:02) |
| Instalador | `#define AppVersion "2.7.4"` | `instalador/RevisionPlanos.iss` (03/12/2026 12:50) |
| Recurso de versión del .exe | `FileVersion` y `ProductVersion` = '2.7.4', **pero** la tupla `filevers=(2, 7, 2, 0)` y `prodvers=(2, 7, 2, 0)` quedó en 2.7.2 (inconsistencia) | `instalador/version_info.txt` |
| Ejecutable | `RevisionPlanos.exe`, 9 931 585 B, 03/12/2026 18:19:55 | `dist/RevisionPlanos/` |
| Instalador compilado | `RevisionPlanos_Setup_2.7.4.exe`, 92 902 452 B, 03/12/2026 18:20:54 | `salida/` |
| Manual | «Versión 2.7.4», 9 páginas, generado el 03/12/2026 18:18 | `docs/Manual_de_usuario.pdf` |
| Pie de la interfaz | «Versión 2.7.4» | `docs/capturas/*.png` |
| Fecha del plano modelo | «plano modelo indicado por el usuario (2026-12-03)», fuente del punto B-09 | `docs/Manual_de_usuario.pdf` pág. 6 |

### 2.2 Historial de versiones

**Fechas.** Son las marcas de tiempo de cada instalador en `salida/`. Además:
- `Nuevo visor artificial/00_control/CONFIGURACION.md` §1 fecha la construcción de la 2.0 (29/10), la 2.1 y la 2.2 (30/10), la 2.3 y la 2.3.1 (02/11), y la 2.4.0, la 2.5.0 y la 2.6.0 (11/11);
- los respaldos se llaman `respaldo_v1.0.0_2026-10-29.zip` y `respaldo_v2.3.1_2026-11-04.zip`.

**Cambios.** Salen de `README.md` (párrafo de «Instalación» y tablas), `CONFIGURACION.md` §1, `COBERTURA.md` y `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` §2.

| Versión | Fecha (instalador, tamaño) | Cambios principales |
|---|---|---|
| 1.0.0 | 12/10/2026 (87 336 468 B) | Primera versión, conservada en `respaldo_v1.0.0_2026-10-29.zip`: 73 entradas, archivos del 12/10/2026. Lista general «Verificación general de planos»: hoy `criterios.py` la conserva con 30 criterios (ROT, SEL, REV, CON, CAP, LIS, FOR, IA-01); no se verificó cuántos tenía la 1.0.0. Visión OpenCV, OCR de Windows, DXF y revisión opcional con IA. Interfaz con panel, listas, proyectos y detalle (`rvp/ui/detalle.py`, `listas.py`, `nuevo.py`, `panel.py`, `proyectos.py` en el respaldo). Sus módulos siguen en `rvp/criterios.py`, `extraccion.py`, `vision.py`, `dxf.py` y `ocr.py` (`README.md`, «Contenido del repositorio»). |
| 2.0.0 | 29/10/2026 (89 857 194 B) | Lector `.idw` sin Inventor ni FreeCAD (InventorLoader vendorizado, GPL-2.0, 31/31 planos idénticos a FreeCAD). Lista DM como datos, con los perfiles «Guía ACP 2025» y «Planos históricos». Análisis del juego, comparación de revisiones, exportación de decisiones y base de verdad del senior (Aprendizaje). Esquema de base de datos 2. Primer análisis del juego 5029 (`06_resultados/cv2010_5029/rev_PENDIENTE/2026-10-29/informes_aplicacion/LEEME.md`). |
| 2.1.0 | 30/10/2026 09:49 (93 841 980 B) | Detector de símbolos propio: red neuronal exportada a ONNX y ejecutada con OpenCV. Entrenado el 30/10/2026 (`CONFIGURACION.md`). |
| 2.2.0 | 30/10/2026 13:26 (94 094 526 B) | Inventario de las partes de cada plano (`partes.py`: qué se leyó, cómo y qué puntos la verifican). Segunda lectura de los escaneos por celdas y recortes (`relectura.py`). Antes de la 2.2, en el Anexo 32 no se leían el número, la lista de partes, la hoja, el tamaño, la tolerancia, la tabla de revisiones ni las zonas (`README.md`). |
| 2.3.0 | 02/11/2026 09:10 (94 435 652 B) | Verificación de cada dato del cajetín, de cada fecha y de cada cota (`verificacion.py`). Puntos B-10 (fechas) y B-11 (coherencia del cajetín). E-14 automático con `.idw`: valor de la cota frente a la geometría del CAD. Hoja girada y ampliada en escaneos. Fechas mal leídas por el OCR corregidas solo si dan una fecha real. |
| 2.3.1 | 02/11/2026 10:13 (94 467 879 B) | Corrección de la lectura de PDF vectoriales: cada texto sale tal como está en el PDF (`get_texttrace`), porque antes se unían textos del mismo renglón y el cajetín perdía número, fecha, nombres y hoja. También corrige escaneos. Respaldo `respaldo_v2.3.1_2026-11-04.zip` (123 entradas). |
| 2.4.0 | 11/11/2026 08:19 (93 420 514 B) | Lectura por partes medida contra una verdad transcrita a mano: 18 PDF de desarrollo y 4 hojas de control. Separación en `zonas.py`, `tablas.py`, `notas.py`, `vistas.py`, `acotado.py`, `globos.py`, `estructura.py`, `marco.py` y `unidades.py`. Orientación automática de hojas leídas por OCR. Caracteres de AutoCAD sin Unicode (`fuentes.ORDEN_MAC`). Formato de cajetín ACP 2025 en español, escalas arquitectónicas, cotas en pies y pulgadas, ítems y globos alfanuméricos, soldaduras de Inventor leídas de los trazos. |
| 2.5.0 | 11/11/2026 13:54 (93 506 613 B) | Marcas de los hallazgos (`marcas.py`): cada número de la lista aparece en la hoja, en el visor y en el reporte. Lectura OCR de contraste en los PDF vectoriales (`contraste.py`). Columna `cajas` en los hallazgos. |
| 2.6.0 | 11/11/2026 14:56 (92 828 839 B) | Interfaz reducida a «Analizar planos», «Hallazgos» y «Configuración». Se quitaron el panel de revisión, las listas, los proyectos, el aprendizaje, el «Acerca de», la revisión con IA y varias pestañas. |
| 2.6.1 | 12/11/2026 08:46 (92 806 543 B) | La lista general de la v1 queda inactiva: decía «No se encontró la etiqueta Título del plano» en planos ACP sin etiqueta. Se reconoce «LISTADO DE PARTES…» como título de la lista de partes (H-02). |
| 2.7.0 | 23/11/2026 18:35 (92 816 275 B) | Espacio de las revisiones de cada hoja (`revisiones.py`): tabla completa con filas vacías y casilla REV. Formato ACP 2025 de la Draga AAZ: «HOJA» y «TAMAÑO:» fuera de la tabla de revisiones, la fila de firmas no se toma como tabla y se une un nombre partido en dos renglones. L-01 y B-07 corregidos. Documento «Siguientes pasos» del 23/11/2026. |
| 2.7.1 | 24/11/2026 13:16 (92 816 459 B) | Recuadros con pluma cosmética de 1 a 2 px de pantalla, un poco por fuera de lo marcado. Números de 12 px de tamaño fijo (`ItemIgnoresTransformations`). La tinta tapada por las marcas bajó 99 % a ×2 y 100 % a ×4 en las ocho zonas más chicas (`README.md`). |
| 2.7.2 | 25/11/2026 10:41 (92 827 899 B) | Comprobación «Fracción» del punto E-06 en la pestaña Cotas y en los reportes (`reporte.con_fracciones`). Antes, la pestaña mostraba «Sin comprobaciones» en cotas que el hallazgo señala; la captura `CONSULTA.png` de la raíz lo muestra con la cota «1 3/4». |
| 2.7.3 | 25/11/2026 15:52 (92 840 146 B) | Plano de ejemplo «25119 - Yoke Panquiaco 2» (Inventor 2025, formato «Canal de Panamá», 2 hojas). Se agregan:<br>• títulos de vista «Pieza: Vista»;<br>• ajuste con desviaciones entre paréntesis como una sola cota;<br>• soldaduras apiladas que dejan de contar como cotas;<br>• lista de abreviaturas dentro de la nota;<br>• reglas A-02, I-06, B-01 (ANSI «B»), D-04 y C-04;<br>• relectura del recorte en el contraste OCR (`contraste.releer_recortes`).<br>Prueba `probar_yoke.py` con 18 comprobaciones (`README.md`). |
| **2.7.4** | **03/12/2026 18:20 (92 902 452 B)** | Ver §2.3. |

### 2.3 Qué cambió en la 2.7.4 (03/12/2026)

Todo lo que sigue sale de `README.md` (párrafo de «Instalación»), salvo que se indique otra fuente. Según el README, los cambios se hicieron a pedido del usuario.

1. **Plano modelo** (`rvp/referencia.py`). Todos los análisis toman como modelo el «25119 - Yoke Panquiaco 2».
   - El punto **B-09** antes quedaba «No verificable» porque faltaba la plantilla vigente.
   - Ahora compara cada hoja con **17 elementos** del cajetín y de la hoja del modelo: título de tres renglones, encabezado de la ACP, casillas (Dibujado, Diseñado, Verificado, Escala, Tolerancia, Fecha, Hoja «n de N», Tamaño, Revisado, Presentado, Aprobado), tabla de revisiones, símbolo de proyección, notas generales y lista de partes con sus columnas.
   - En la Guía ACP 2025, un elemento que falta es un hallazgo. En los planos históricos queda como referencia («No aplica»).
   - El modelo no tiene casilla de número de plano, así que A-03 lo sigue exigiendo.
2. **Datos del cajetín en español e inglés** en «Cajetín y fechas» y en los reportes («Dibujado por / Drawn by»). Se agregaron los rótulos «DISEÑÓ:», «ELABORÓ» y «PREPARED BY».
3. **Pestaña nueva «Información general»**, también como sección del PDF, el Excel y el Markdown. Resume:
   - archivo, número, título por hoja, equipo, hojas, tipo, formato, unidades, escalas, tolerancia, fecha y revisión;
   - responsables con su cargo, sello de idoneidad y firma;
   - partes, materiales, peso, vistas, cotas, soldaduras, notas y normas citadas;
   - resultado y comparación con el plano modelo.
   Cada análisis guarda además `sello`, `cargos` y `pesos`.
4. **«Que se enfoque en los errores».**
   - La lista de hallazgos muestra de entrada solo los errores (filtro «Solo hallazgos (errores)») y la hoja marca solo esos.
   - `referencia.PRACTICAS_MODELO` pasa a «No aplica» las prácticas que el plano modelo sigue: E-02, D-03, I-07, B-02, H-08, C-07, F-03, J-01 y B-01.
   - En planos en inglés, I-06 acepta las abreviaturas de ASME Y14.38.
   - **En los 29 archivos del usuario, los hallazgos bajan de 866 a 718.**
5. **N-05** deja de opinar sobre el material de las notas.
6. **Puntos nuevos de ingeniería mecánica.**
   - **F-08**: desviaciones de los ajustes H, h y JS según ISO 286-1, Tabla 1 (`rvp/ingenieria.py`).
   - **E-17**: el espesor de plancha de la lista de partes debe aparecer en las cotas de la pieza, o como pared de un anillo.
7. **N-01 (ortografía)** agrega:
   - tildes y eñes en hojas en español (`ortografia.tildes`);
   - nota sin espacio tras su número;
   - palabra repetida;
   - nombre de pieza con otras mayúsculas.
8. **Resultado en el plano modelo:** 12 hallazgos, todos errores:
   - sin número de plano (A-03);
   - casillas en blanco (B-03, D-04);
   - sello sin firmar (B-08);
   - vistas con el mismo título (C-04);
   - ortografía («Tip.», «1.Verificar», «Bearing plate»).
9. **Pruebas:** `pruebas/probar_yoke.py` (31 comprobaciones) y `pruebas/probar_ingenieria.py` (22). Hay detalle en §11.
10. **Archivos modificados el 03/12/2026** (marcas de tiempo):
    - `rvp/`: `referencia.py`, `reglas_dm.py`, `lista_dm.py`, `ingenieria.py`, `ortografia.py`, `marcas.py`, `motor.py`, `reporte.py`, `extraccion.py`, `__init__.py`, `ui/hallazgos.py`, `recursos/rvp.ico`, `recursos/rvp.png`;
    - `pruebas/`: `probar_dm.py`, `probar_yoke.py`, `probar_ingenieria.py`, `probar_interfaz.py`, `regresion.py`, `muestras/`;
    - además: `instalador/*`, `docs/*`, `dist/` y `salida/`.

---

## 3. Arquitectura

### 3.1 Capas

La aplicación es un programa de escritorio **monolítico y local** en Python, organizado en el paquete `rvp`. No usa servidor ni red: la única llamada externa posible es la revisión con IA, que está inactiva (§3.6). Tiene siete capas:

1. **Presentación.**
   - Interfaz Qt (PySide6): `rvp/ui/ventana.py`, `analizar.py`, `hallazgos.py`, `visor.py`, `configuracion.py`, `comunes.py` y `estilo.py`.
   - Trabajo en segundo plano con `QThread` (`trabajador.py`).
   - Línea de comandos (`rvp/app.py`).
2. **Orquestación.** `rvp/motor.py` maneja el análisis de un plano, del juego y el reanálisis.
3. **Lectura y extracción** (§5.2):
   - carga por formato: `documento.py`, `inventor.py` + `idw/`, `dxf.py` e `imagenes.py`;
   - OCR: `ocr.py`, `orientacion.py`, `relectura.py` y `contraste.py`;
   - estructura de la hoja: `zonas.py` (fachada de `tablas.py`, `notas.py`, `vistas.py`, `acotado.py` y `globos.py`), `estructura.py`, `marco.py`, `unidades.py` y `base_texto.py`;
   - datos: `cajetin.py`, `revisiones.py`, `cotas.py`, `fechas.py` y `fuentes.py`;
   - símbolos: `simbolos.py` y `detector.py`;
   - visión heredada de la v1: `vision.py` y `extraccion.py`.
4. **Análisis y verificación** (§5.4-5.5):
   - lista DM como datos (`lista_dm.py`) y reglas (`reglas_dm.py`);
   - plano modelo (`referencia.py`) e ingeniería mecánica (`ingenieria.py`);
   - verificación de cada dato (`verificacion.py`) e inventario de partes (`partes.py`);
   - juego (`juego.py`), comparación de revisiones (`comparar.py`) y ortografía (`ortografia.py`);
   - heredados: `criterios.py` (lista v1, inactiva) e `ia.py` (inactivo).
5. **Modelo y persistencia** (§8):
   - clases de datos y vocabulario (`modelos.py`);
   - `modelo.json` del plano (`modelo_plano.py`);
   - base SQLite (`datos.py`);
   - configuración JSON (`rutas.py`).
6. **Salida** (§9):
   - reportes PDF, Excel y Markdown (`reporte.py`);
   - disposición de las marcas (`marcas.py`), que comparten el visor y las hojas anotadas (`vision.anotar`).
7. **Recursos** (`rvp/recursos/`):
   - modelo ONNX del detector y `clases.json`;
   - script del OCR de Windows;
   - diccionarios, abreviaturas de la Guía, equivalencias de materiales e ícono.

**Fuera del ejecutable:**
- `entrenamiento/`: entrenamiento del detector con PyTorch;
- `pruebas/`: regresión;
- `docs/`: manual;
- `conversor_idw/`: conversor anterior;
- `assets/`: ícono y diccionarios;
- `Nuevo visor artificial/`: base de conocimiento del piloto.

### 3.2 Tabla de módulos

El detalle de cada módulo, con sus parámetros, está en §3.5-3.6, §5 y §8-9.

**Módulos de lectura y extracción.** El detalle está en §5.2.

| Módulo | Responsabilidad | Funciones y clases clave |
|---|---|---|
| `documento.py` | Carga cualquier formato y lo convierte en `Documento` / `Hoja`: render, texto vectorial por tramos, trazos, OCR (una o dos resoluciones), contraste OCR y hojas «mixtas» | `cargar()`, `EXTENSIONES`, `_cargar_pdf()`, `_textos_pdf()`, `_trazos_pdf()`, `_ocr_pdf()`, `_aplicar_ocr()`, `_ocr_contraste()`, `_completar_con_contraste()`, `_cargar_imagen()`, `_cargar_dxf()`, `_cargar_idw()` |
| `idw/` (InventorLoader + shims) | Lector `.idw` vendorizado, sin Inventor ni FreeCAD (GPL-2.0) | `leer_segmentos()` |
| `inventor.py` | `.idw` → PDF vectorial y modelo del plano: segmentos DL (geometría) y SM (anotaciones) | `convertir()`, `cargar_segmentos()`, `HojaIdw`, `escribir_pdf()`, `modelo_hoja()`, `TIPOS_SM`, `CAP = 0.716` |
| `dxf.py` | Lector de DXF ASCII y render | `leer()`, `primitivas()`, `resumen()`, `renderizar()` |
| `imagenes.py` | Lectura y escritura de imágenes; deja solo el texto antes del OCR | `leer()`, `guardar()`, `solo_texto()` |
| `ocr.py` + `recursos/ocr_windows.ps1` | OCR de Windows (Windows.Media.Ocr vía PowerShell) en mosaicos, con procesos persistentes | `reconocer()`, `preparar()`, `cerrar()`, `mosaicos()`, `unir()`, `renglones()`, `combinar()`, `LADO_MAXIMO = 9800` |
| `orientacion.py` | Detecta y corrige el giro de hojas leídas con OCR (4 giros) | `detectar()`, `girar_hoja()`, `elegir()`, `alto_letra()` |
| `fuentes.py` | Glifos de AutoCAD sin Unicode (orden Macintosh) y fuente AIGDT con Unicode | `glifo_mac()`, `a_unicode_aigdt()`, `ruta_aigdt()`, `ORDEN_MAC` |
| `relectura.py` | Segunda lectura de escaneos: líneas, marco, celdas, relectura sin líneas, recortes con votación, hoja girada y ampliada | `aplica()`, `mejorar()` |
| `contraste.py` (2.5) | Compara cada dato del PDF con lo que el OCR lee impreso en su zona | `anotar_datos()`, `releer_recortes()` (2.7.3), `MINIMO_COINCIDE = 0.88`, `MINIMO_PARECIDO = 0.68`, `MAXIMO_RECORTES = 60` |
| `estructura.py` | Celdas a partir de las líneas de una hoja vectorial | `completar()`, `celdas_vectoriales()`, `celdas_grandes()` |
| `zonas.py` | Fachada de la estructura: tablas → notas → tolerancias → vistas → cotas → globos | `analizar()` |
| `base_texto.py` | Utilidades de texto posicionado | `agrupar_filas()`, `renglones_texto()`, `valor_escala()`, `bloque_bajo()`, `altura_tipica()`, `fraccion()` |
| `tablas.py` | Lista de partes, lista de planos, revisiones y otras tablas, con sus columnas | `tablas()`, `clave_columna()`, `COLUMNAS`, `TITULO_LISTA` |
| `notas.py` | Notas numeradas y bloque de tolerancias generales (ISO 2768, decimales, fracciones, ángulos) | `notas()`, `tolerancias()`, `ENCABEZADO_NOTAS`, `ISO2768` |
| `vistas.py` | Vistas: tipo, letra, escala declarada y real, subrayado, «Pieza: Vista» (2.7.3) | `vistas()`, `_vistas_idw()`, `_Lector`, `PIEZA_Y_VISTA` |
| `acotado.py` | Arma las cotas de un PDF o escaneo (valor, tolerancias apiladas, prefijos, cantidad, notas) | `_ajuste_entre_parentesis()` (2.7.3), `escala_grafica()` |
| `cotas.py` | Interpreta cotas y tolerancias; compara con lo dibujado (E-14); comprobaciones de formato | `armar()`, `de_texto()`, `medir()`, `revisar()` |
| `globos.py` | Globos e identificadores de vista y de corte | `globos()`, `identificadores_vista()`, `llamadas_de_corte()`, `circulos_con_numero()`, `titulo_de_vista()` |
| `cajetin.py` | Campos del cajetín (bilingües), responsables, cargos y sello como filtros | `leer()`, `PERSONAS`, `CARGO`, `SELLO_PROFESIONAL` |
| `revisiones.py` (2.7.0) | Espacio de las revisiones: tabla con filas vacías y casilla REV. | `ubicar()`, `caja_bloque()` |
| `fechas.py` | Fechas en español e inglés, corrección de OCR y orden día/mes | `Fecha`, `PATRON` |
| `marco.py` | Marco, margen y rótulos de zona (letras y números) | `marco_lineas()`, `rotulos_zona()`, `rotulos_trazos()`, `rotulos_imagen()`, `en_margen()` |
| `unidades.py` | Unidades de la hoja con su origen | `unidades_y_origen()`, `unidades()` |
| `simbolos.py` | Símbolo de proyección (texto, vectores o detector), objetos de Inventor, soldaduras y capa «Símbolos reconocidos» | `detectar()`, `detecciones()`, `globos_detectados()`, `dibujar()`, `_pila_vertical()` (2.7.3), `CONFIANZA_ALTA = 0.8` |
| `detector.py` | Ejecuta la red ONNX con OpenCV DNN en mosaicos de 1536 px a 6 px/mm | `detectar()`, `detectar_gris()`, `decodificar()`, `suprimir()`, `disponible()`, `ruta_modelo()` |
| `vision.py` (v1, en uso) | OpenCV: marco, rótulo, sellos y celdas; dibuja las hojas anotadas | `ImagenHoja`, `detectar_marco()`, `detectar_rotulo()`, `detectar_sellos()`, `anotar()` |
| `extraccion.py` (v1, en parte) | Campos del cajetín (`CAMPOS`, 14 campos con rótulos en español e inglés; 2.7.4 agrega DISEÑÓ, ELABORÓ y PREPARED BY) y bloque de revisiones | `CAMPOS`, `bloque_revisiones()`, `revision_en_nombre()`, `PATRON_FECHA` |

**Análisis, persistencia, salida e interfaz:**

| Módulo | Responsabilidad | Funciones y clases clave |
|---|---|---|
| `app.py` | Arranque de la interfaz o del análisis por línea de comandos | `main()` (argparse: `--analizar`, `--salida`, `--lista`, `--juego`, `--numero`, `--revision`), `_cli()` |
| `motor.py` | Orquesta el análisis de un archivo y del juego. Guarda el modelo, las hojas anotadas y los hallazgos | `ejecutar()`, `ejecutar_juego()`, `recalcular()`, `anotar_validados()`, `datos_hoja()`, `_ordenar_y_numerar()`, `Cancelado` |
| `lista_dm.py` | Lista DM como datos: 103 puntos, 2 perfiles y migraciones | `PUNTOS`, `NOMBRES_PERFIL`, `criterios(perfil)`, `MIGRACIONES`, constantes de escalas |
| `reglas_dm.py` | Reglas de verificación de la lista DM y preparación de cada hoja (223 653 B) | `ContextoDM`, `preparar_hoja()`, `VERIFICACIONES` (73 tipos), `h()`, `v_*` (una por punto), `elementos_del_modelo()`, `cargos_de_firmas()`, `pesos_escritos()`, `bloque_sello()` |
| `referencia.py` (2.7.4) | Plano modelo «25119 - Yoke Panquiaco 2»: elementos, prácticas aceptadas e información general | `PLANO_MODELO`, `ELEMENTOS_MODELO` (17), `PRACTICAS_MODELO` (9), `aceptar_practicas_del_modelo()`, `informacion_general()`, `_sello()` |
| `ingenieria.py` (2.7.4) | Tolerancias ISO 286-1 (grados IT y desviaciones H, h y JS) y espesores de plancha | `RANGOS_MM`, `GRADOS_IT`, `espesor()` y funciones de desviación (§5.5) |
| `verificacion.py` | Estado de cada dato: Correcto, Revisar, Con dudas o Sin dato, con sus comprobaciones | `de_hoja()`, `revisar_cajetin()`, `revisar_fechas()`, `revisar_espacio_revisiones()`, `revisar_tolerancia()`, `revisar_cotas()` |
| `partes.py` | Inventario por hoja de cada parte del plano (estado de lectura, método y puntos que la verifican) | `inventario()`, `Origenes`, `NOMBRES`, `parte_de()`, `zonas_de()`, `unidades_de()` |
| `juego.py` | Cruces entre los planos de un juego (M-01 a M-08) | `ejecutar()`, `VERIFICACIONES` (8) |
| `comparar.py` | Comparación con la revisión anterior del mismo número (L-03) | Alineación de hojas e imagen `comparacion/hoja_NNN.png` |
| `ortografia.py` | Ortografía en inglés y español y tildes (2.7.4) | Diccionarios `*.txt.gz`, `TECNICOS`, `TILDES`, `tildes()` |
| `datos.py` | Base SQLite, migraciones, listas, análisis, hallazgos e historial | `BaseDatos`, `ESQUEMA`, `ESQUEMA_VERSION = 2`, `_migrar*()`, `validar()`, `reemplazar_analisis()` |
| `modelos.py` | Vocabulario y clases de datos | `Texto`, `Hoja`, `Documento`, `Hallazgo`, `PRIORIDADES`, `RESULTADOS`, `CERTEZAS`, `VALIDACIONES`, `NIVELES`, `conteo()`, `resumen()` |
| `modelo_plano.py` | Guarda y carga `modelo.json` (versión 2) | `guardar()`, `cargar()`, `a_json()` |
| `rutas.py` | Configuración, carpetas y recursos | `CONFIG_PREDETERMINADA`, `cargar_config()`, `guardar_config()`, `carpeta_datos()`, `recurso()` |
| `reporte.py` | Reportes PDF, Excel y Markdown, y vistas de cotas en fracciones | `generar_pdf()`, `generar_excel()`, `generar_markdown()`, `con_fracciones()`, `Paginador`, `separar()` |
| `marcas.py` | Disposición de recuadros y números sobre la hoja, sin solapes | `disponer()`, `de_la_hoja()`, `zonas()`, `union()` |
| `ui/ventana.py` | Ventana principal con navegación lateral | `VentanaPrincipal`, `mostrar_analisis()` |
| `ui/analizar.py` | Pantalla «Analizar planos» | `PaginaAnalizar`, `ListaArchivos` |
| `ui/hallazgos.py` | Pantalla «Hallazgos» con 4 pestañas | `PaginaHallazgos`, `_validar()`, `_reanalizar()`, `FILTROS_RESULTADO` |
| `ui/visor.py` | Visor de la hoja con zoom y marcas | `Visor(QGraphicsView)`, `cargar()`, `resaltar()`, `mostrar_zona()` |
| `ui/trabajador.py` | Análisis en un hilo aparte | `TrabajoAnalisis(QThread)` |
| `ui/configuracion.py`, `ui/comunes.py`, `ui/estilo.py` | Configuración, utilidades de widgets y hoja de estilo | `PaginaConfiguracion`, `boton()`, `tabla()`, `QSS` |
| `aprendizaje.py` | **Inactivo**: exporta decisiones y la base de verdad del senior | `exportar_decisiones()`, `plantilla_verdad()`, `comparar_verdad()` |
| `criterios.py` | **Heredado**: lista general v1, inactiva desde la 2.6.1. Siguen en uso `FORMATOS` y `ubicacion()` | `LISTA_PREDETERMINADA` (30 criterios), `FORMATOS` (17 tamaños) |
| `ia.py` | **Inactivo**: revisión complementaria con IA | `PROVEEDORES`, llamadas HTTP con `requests` |

### 3.3 Flujo de datos: desde que se abre un plano hasta el reporte

Fuentes: `rvp/motor.py`, `rvp/ui/*`, `rvp/app.py` y `README.md` («Qué hace»).

1. **Entrada.** El usuario arrastra archivos o carpetas a «Analizar planos», o usa `--analizar` en la línea de comandos. Elige la lista («Guía ACP 2025» o «Planos históricos») y, si hay varios planos, «Revisar también el juego completo». Extensiones aceptadas: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.dxf`, `.idw`.
2. **Hilo de trabajo.** `TrabajoAnalisis` (un `QThread` con su propia conexión a la base) llama a `motor.ejecutar()` por archivo.
3. **Copia y carpeta.** Se crea el código `RVP-AAAAMMDD-HHMMSS` y la carpeta `datos/analisis/<código>/`, y se copia allí el original con `shutil.copy2`. El análisis trabaja sobre esa copia.
4. **Carga** (`documento.cargar`). Depende del tipo:
   - **`.idw`:** se lee con el lector propio y se reconstruyen la hoja (PDF vectorial) y sus objetos: vistas con escala real, cotas con flechas, globos, GD&T y soldaduras.
   - **PDF vectorial:** texto por tramos, trazos y círculos. El OCR lee además la hoja impresa (contraste).
   - **PDF sin texto o imagen:** se endereza, se lee con el OCR de Windows y se hace la segunda lectura.
   - **DXF:** entidades, capas, bloques y atributos.

   Cada hoja se renderiza a `hojas/hoja_NNN.png` a 150 ppp (`dpi_render`).
5. **Preparación de cada hoja** (`reglas_dm.preparar_hoja`):
   - cajetín y campos;
   - espacio de revisiones;
   - tablas (lista de partes, lista de planos, revisiones);
   - notas y tolerancia general;
   - vistas con escala;
   - cotas y tolerancias;
   - globos;
   - zonas del marco y unidades;
   - símbolos: vectoriales, de Inventor o del detector ONNX en hojas sin objetos de Inventor;
   - tipo de hoja (E, P, H o L).
6. **Revisión anterior.** Se busca en la base otra revisión del mismo número de plano para L-03.
7. **Verificación.** Se evalúa cada punto activo de la lista con su función `v_*`. Luego:
   - `referencia.aceptar_practicas_del_modelo()` pasa a «No aplica» las prácticas del plano modelo (2.7.4);
   - en escaneos, «Observable» pasa a «Inferencia».
8. **Datos verificados e inventario.** `verificacion.de_hoja()` y `partes.inventario()` por hoja; `contraste.anotar_datos()` agrega la lectura OCR a cada dato.
9. **Guardado.**
   - `modelo.json`;
   - hallazgos ordenados (Hallazgo → No verificable → No aplica → Cumple; prioridad; hoja; código) y numerados;
   - hojas anotadas `anotadas/hoja_NNN.jpg` (solo los «Hallazgo» no descartados);
   - imagen de símbolos;
   - fila de `analisis` con conteos y `datos_rotulo` (JSON por hoja);
   - hallazgos en SQLite;
   - historial «Análisis».
10. **Juego** (si se pidió). `motor.ejecutar_juego()` carga el `modelo.json` de cada miembro y aplica M-01 a M-08. Guarda un análisis de tipo «juego».
11. **Revisión.** La pantalla «Hallazgos» muestra la hoja con los números (`marcas.disponer`), la lista filtrada («Solo hallazgos (errores)» por omisión), «Información general», «Cajetín y fechas» y «Cotas». El revisor confirma, descarta (con motivo), pide datos o deja pendiente. Sin pendientes, el análisis pasa a «Validado».
12. **Reportes.** Se generan a pedido, con «Reporte PDF» (vuelve a dibujar las hojas anotadas con las validaciones) o con «Excel». En la línea de comandos se generan siempre PDF, Excel y Markdown, más `resumen_analisis.json`.

### 3.4 Diagrama textual

```
 [Usuario] --arrastra planos--> ui/analizar.py --QThread--> ui/trabajador.py
                                                                  |
 [CLI app.py --analizar] ----------------------------------------+
                                                                  v
                                                        motor.ejecutar()
                                                                  |
   copia del original -> datos/analisis/RVP-.../                  |
                                                                  v
 +---------------------------- documento.cargar() -------------------------------+
 | .idw  -> idw/ (InventorLoader + shims) -> inventor.py (hoja, vistas, cotas)    |
 | PDF   -> PyMuPDF get_texttrace + fuentes.py (ORDEN_MAC, AIGDT)                 |
 |          + contraste.py (OCR de la hoja impresa: Coincide/Parecido/Difiere)    |
 | escaneo/imagen/PDF sin texto -> orientacion.py -> ocr.py (OCR de Windows)      |
 |          -> relectura.py (celdas, recortes, giro ±90°, ampliación)             |
 | DXF   -> dxf.py                                                                |
 +-------------------------------------------------------------------------------+
                                                                  |
                                                                  v
 reglas_dm.preparar_hoja(): cajetin, revisiones, zonas(tablas, notas, vistas,
   acotado/cotas, globos), marco, unidades, fechas, simbolos (+ detector.py ONNX
   via cv2.dnn en hojas sin objetos de Inventor), tipo de hoja E/P/H/L
                                                                  |
                                                                  v
 lista_dm.PUNTOS (perfil Guía 2025 | Históricos) --> reglas_dm.VERIFICACIONES v_*()
   + referencia (plano modelo B-09, PRACTICAS_MODELO) + ingenieria (F-08, E-17)
   + ortografia (N-01) + comparar (L-03)          [+ juego.py M-01..M-08 en lotes]
                                                                  |
                                                                  v
 verificacion.de_hoja() + partes.inventario() + contraste.anotar_datos()
                                                                  |
                                                                  v
 modelo_plano.guardar() -> modelo.json      datos.BaseDatos (SQLite revision_planos.db)
 marcas.disponer() + vision.anotar() -> anotadas/hoja_NNN.jpg
                                                                  |
                                                                  v
 ui/hallazgos.py (visor + pestañas) --validación--> hallazgos/historial (SQLite)
                                                                  |
                                                                  v
 reporte.py -> PDF (fitz.Story) | Excel (openpyxl) | Markdown (solo CLI) | resumen_analisis.json
```

### 3.5 Orquestación en detalle (`app.py` y `motor.py`)

Fuente: inventario del código de orquestación, persistencia e interfaz.

#### Mapa de módulos y estado en 2.7.4

| Módulo | Responsabilidad | Estado en 2.7.4 | Quién lo importa |
|---|---|---|---|
| `RevisionPlanos.py` | Lanzador y punto de entrada del .exe: `multiprocessing.freeze_support()` y `sys.exit(main())` | En uso | — |
| `rvp\app.py` | Arranca la interfaz o el análisis por línea de comandos | En uso | `RevisionPlanos.py` |
| `rvp\motor.py` | Orquesta el análisis de un plano y de un juego, reanaliza y recalcula | En uso | `app.py`, `ui\trabajador.py`, `ui\hallazgos.py` |
| `rvp\datos.py` | Base SQLite y migraciones | En uso | `app.py`, `motor.py`, `ui\ventana.py`, `ui\trabajador.py`, `aprendizaje.py` |
| `rvp\modelos.py` | Vocabulario y clases de datos (`Texto`, `Hoja`, `Documento`, `Hallazgo`), `conteo()` y `resumen()` | En uso | casi todos |
| `rvp\rutas.py` | Configuración (JSON), carpetas y recursos | En uso | `app.py`, `motor.py`, `ui\*`, `ia.py` |
| `rvp\reporte.py` | PDF, Excel y Markdown (también JSON y un listado, sin llamador) | En uso | `app.py`, `ui\hallazgos.py` |
| `rvp\marcas.py` | Disposición de recuadros y números sobre la hoja | En uso | `motor.py`, `vision.py` (`anotar`), `ui\visor.py`, `ui\hallazgos.py` |
| `rvp\ui\*.py` | Interfaz PySide6 | En uso | `app.py` |
| `rvp\vision.py` | Visión OpenCV heredada de la v1 y dibujo de las hojas anotadas | **Heredado y en uso** | `motor` (`anotar`), `cajetin`, `reglas_dm`, `criterios`, `tablas`, `extraccion`, `acotado`, `notas`, `partes`, `juego`, `relectura`, `revisiones`, `simbolos`, `vistas`, `marco`, `comparar`, `base_texto` |
| `rvp\extraccion.py` | Campos del cajetín (`CAMPOS`) y bloque de revisiones | **Heredado, en uso en parte** | `motor`, `reporte`, `contraste`, `cajetin`, `tablas`, `verificacion`, `vistas`, `relectura`, `revisiones`, `reglas_dm`, `criterios` |
| `rvp\dxf.py` | Lector mínimo de DXF ASCII y dibujo del DXF | **Heredado y en uso** (entrada .dxf) | `documento._cargar_dxf` |
| `rvp\criterios.py` | Lista general de la v1 con sus verificaciones | **Heredado; la lista está inactiva desde la 2.6.1.** Siguen en uso `FORMATOS`, `ubicacion` y `LISTA_PREDETERMINADA` | `datos`, `motor` (como `cr`), `reglas_dm`, `referencia`, `ia` |
| `rvp\ia.py` | Revisión complementaria con IA | **Heredado e inactivo en la práctica** (ver §9.5) | `motor.py` |
| `rvp\aprendizaje.py` | Exportar decisiones y la «base de verdad» del senior | **Inactivo**: ningún módulo de `rvp` ni de `pruebas` lo importa | nadie |

---

#### `motor.py`: orquestación

##### Constantes y funciones auxiliares

- `ORDEN_RESULTADO = {"Hallazgo": 0, "No verificable": 1, "No aplica": 2, "Cumple": 3}`.
- `class Cancelado(Exception)`.
- `_ordenar_y_numerar(hallazgos)`: ordena por resultado (desconocido = 4), luego por la prioridad en `PRIORIDADES` (Alta, Media, Baja; si no está, 9), luego por hoja y por `criterio_codigo`. Después numera `numero` desde 1.
- `es_lista_dm(criterios)`: es verdadero si algún `tipo` está en `reglas_dm.VERIFICACIONES` o empieza por `juego_`.
- `_anotar(carpeta, imagenes, hallazgos)`:
  - crea `anotadas/`;
  - por hoja toma `marcas.de_la_hoja(..., primera=numero == primera, resultados=("Hallazgo",))` y descarta los de `validacion == "Descartado"`;
  - llama a `vision.anotar(imagen, de_hoja, carpeta/"anotadas"/f"hoja_{numero:03d}.jpg")`.
  - En las hojas anotadas solo se marcan los «Hallazgo» no descartados.
- `_caja(caja)`: redondea a 5 decimales.
- `_lectura_hoja(ctx, h)`:
  - índice `partes.Origenes(h)`;
  - zonas del marco (`partes.zonas_de`) y unidades con su origen (`partes.unidades_de`, `origen_unidades`);
  - orientación (`giro`, `puntajes`, `origen = partes.VISION`), solo si `h.lectura` trae `orientacion`.
- `_campo_cajetin(h, d, idx)` devuelve `{valor, valores, etiqueta, origen, como, firma, sin_etiqueta, caja}`.
- `_completar_verificacion(vis, h, idx)`:
  - agrega `clave`, `origen`, `como` y `valores` a cada dato verificado;
  - el origen de cada cota es `partes.CAD` si la hoja tiene `anotaciones` (.idw); si no, `idx.de_caja(...)`.
- `_vista`, `_tabla` y `_nota` dan la forma guardada de vistas, tablas y notas. `_nota` marca `fuera` cuando `caja[0] >= 1.0`.
- `_sello_hoja(h)`: `{texto, caja}` de `reglas_dm.bloque_sello(h)`, o `{}`.
- `datos_hoja(doc, ctx, h, verificados, lectura)`: lo que se guarda de cada hoja, detallado en §3.4.

##### `ejecutar()`: análisis de un archivo

Firma: `ejecutar(db, config, ruta_archivo, opciones, progreso=None, cancelado=None, analisis_id=None)`.

**Preparación**
1. Guarda `inicio = time.time()`. La función `avisar(texto, avance)` lanza `Cancelado` si `cancelado()` es verdadero y, si no, llama a `progreso`.
2. `usuario = usuario_actual(config)`.
3. Carpeta del análisis:
   - **Reanálisis** (`analisis_id`): toma `codigo`, `carpeta` y `copia = archivo_ruta` del análisis previo. Analiza la **copia guardada**, no el original. Borra con `shutil.rmtree` las subcarpetas `hojas`, `anotadas`, `comparacion` y `simbolos`.
   - **Nuevo**: `codigo = db.nuevo_codigo()` → `RVP-AAAAMMDD-HHMMSS`; carpeta `carpeta_datos/analisis/<codigo>`; copia el original con `shutil.copy2` a `carpeta/<nombre>`.

**Lectura**
4. `avisar("Cargando el archivo", 5)` y `doc = documento.cargar(copia, carpeta/"hojas", config, ...)`.
5. Lista y criterios:
   - `lista_id = opciones["lista_id"] or db.lista_predeterminada()`;
   - `criterios = db.criterios(lista_id, solo_activos=True)`;
   - `declarados = {numero, revision, disciplina}`;
   - `dm = es_lista_dm(criterios)`;
   - `ctx = reglas_dm.ContextoDM(doc, declarados, config)`.
6. Por hoja, con avance `15 + int(30*i/n)` y el texto «Leyendo cajetín, tablas, notas, vistas, cotas y símbolos (hoja i de n)»: llama a `reglas_dm.preparar_hoja(ctx, hoja)` si `dm`; si no, a `criterios.preparar_hoja(ctx, hoja, criterios)` (v1).
7. Número de plano: el primer `datos_rotulo["numero_plano"]["valor"]` no vacío de las hojas o, si no hay, el declarado.
8. Revisión anterior para L-03: `db.anterior(numero, nombre_copia, analisis_id)` → `ctx.anterior = {carpeta, codigo, modelo=modelo_plano.cargar(...)}`. Queda `None` si no hay `modelo.json`.

**Verificaciones**
9. Se excluyen `tipo == "ia"` y `juego_*`. Para cada criterio, con avance `45 + int(35*i/max(1,n))` y el texto «Verificando {codigo}: {descripción[:60]}»:
   - la función sale de `reglas_dm.VERIFICACIONES` o de `criterios.VERIFICACIONES`;
   - si falla con una excepción, agrega `reglas_dm.h(crit, "No verificable", 0, "Error interno en la verificación: {exc}", certeza="No verificable")`;
   - `Cancelado` se vuelve a lanzar.
10. `referencia.aceptar_practicas_del_modelo(resultados)` (2.7.4) pasa a «No aplica» los hallazgos que solo señalan una práctica del plano modelo. Hay 9 reglas en `referencia.PRACTICAS_MODELO`: E-02, D-03, I-07, B-02, H-08, C-07, F-03, J-01 y B-01.
11. Hojas escaneadas o mixtas (`not texto_vectorial` o `lectura["fuente_ocr"] == "mixta"`): un «Hallazgo» con certeza «Observable» pasa a «Inferencia» con `confianza = min(confianza, 60)`.
12. `lectura_hojas = {n: _lectura_hoja(...)}`.
13. Solo con lista DM:
    - `patron` = `parametros["patron"]` del criterio A-03;
    - por hoja, `partes.inventario(...)` y `verificacion.de_hoja(ctx, hoja, patron)`. Si falla, se agrega a `doc.advertencias` «Hoja n: no se pudo armar la verificación de datos (…)»;
    - `r.zona` toma el nombre de la parte (`partes.NOMBRES[parte_de(codigo)]`) si estaba vacía.
14. IA, con avance 85 (ver §9.5): requiere el criterio `ia` activo, `config["ia"]["activa"]` y `opciones.get("usar_ia", True)`. Se revisan las hojas hasta `ia.max_hojas` (10).

**Guardado**
15. `avisar("Guardando el modelo del plano y las imágenes anotadas", 92)`. `modelo_plano.guardar(doc, carpeta, extra)` agrega por hoja `tipo_plano`, `zonas`, `unidades`, `orientacion` y `cajetin` y escribe `modelo.json`.
16. `hallazgos = _ordenar_y_numerar([asdict(h)])`, después `_anotar(...)` y, si `dm`, `simbolos.dibujar(doc.hojas, carpeta/"simbolos")`.
17. `texto_resumen, conteo = modelos.resumen(hallazgos)`.
18. `datos_rotulo` = JSON de `datos_hoja(...)` por hoja.
19. `datos` = la fila de `analisis` (columnas en §3.2): `estado="Pendiente de validación"`, `puntaje=None`, `criticos/mayores/menores` = `altas/medias/bajas`, `tipo_plano = ctx.tipo.get(1)` y `duracion` redondeada a 1 decimal.
20. `avisar("Guardando resultados", 97)`. Si es un reanálisis, `db.reemplazar_analisis(...)`. Si no, se agrega `datos["codigo"]` y se llama a `db.guardar_analisis(datos, hallazgos)`.

`motor.ejecutar` **no genera reportes**. Los genera la interfaz a pedido o el CLI.

##### `ejecutar_juego(db, config, lote, opciones, progreso=None, analisis_id=None)`

1. Miembros: `db.analisis_del_lote(lote)` sin los de tipo `juego`, ordenados por `archivo_nombre`. Con menos de 2 lanza `ValueError` («…al menos dos planos analizados en el mismo lote.»).
2. Lista: `opciones.lista_id`, o la del primer miembro, o la predeterminada. Solo se usan los criterios `juego_*` (M-01 a M-08); si no hay, lanza `ValueError`.
3. Carpeta: en un reanálisis se reutiliza y se borran `hojas` y `anotadas`; si es nuevo, `codigo = db.nuevo_codigo("JUEGO")` y la carpeta es `analisis/<codigo>`.
4. Por cada miembro (avance `40*i/n`, «Leyendo el modelo de …»):
   - `modelo_plano.cargar(a["carpeta"])`. Sin modelo, advierte «…sin modelo guardado; reanalice el plano con la versión 2.»;
   - copia la **primera hoja** del miembro a `hojas/hoja_{indice:03d}.png`.
5. «Cruzando la información de los planos» (60): `juego.ejecutar(miembros, criterios, reglas_dm.h)`, después ordenar, numerar y `_anotar`.
6. `datos_rotulo` mínimo por miembro: `campos` = {`numero_plano`, `titulo`}, `texto` = nombre del archivo, `rotulo_confianza` = 0.
7. Fila del análisis:
   - `archivo_nombre = "Juego {lote} ({n} planos)"`, `tipo = "juego"`, `tipo_plano = "juego"`;
   - `numero_plano = f"{j.familia[0]}*"`;
   - `notas = "Planos: …"`;
   - `capas = "[]"`, `ia_usada = 0`.

##### `recalcular()` y `anotar_validados()`

- `recalcular(db, id)` llama a `db.actualizar_resumen(id)`: vuelve a contar los hallazgos sin los descartados.
- `anotar_validados(db, id)` vuelve a dibujar `anotadas/` a partir de `hojas/hoja_*.png` con los hallazgos de la base. La interfaz lo llama antes de cada PDF.

##### Perfiles

`lista_dm.NOMBRES_PERFIL` define dos perfiles:
- `guia2025` = «Diseño de Máquinas · Guía ACP 2025 (planos nuevos)»;
- `historico` = «Diseño de Máquinas · Planos históricos».

`datos._asegurar_listas_dm` crea las dos listas. La de la Guía queda predeterminada la primera vez (se registra con `meta.predeterminada_dm = '1'`).

Ejemplos de cómo cambian los parámetros por perfil (`lista_dm.PUNTOS`):

| Punto | Guía ACP 2025 | Planos históricos |
|---|---|---|
| A-03 | patrón `^\d{4}-\d{4}-M-\d{4}$` | sin patrón |
| B-01 | `permitidos` ARCH D, ARCH C, ANSI B (Tabloide), A3 | `[]` |
| B-03 | 9 campos requeridos | 6 campos requeridos |
| B-05 | — | `certeza: Inferencia` |
| B-06 | activo | inactivo |
| B-09 | `exigir: True` | `exigir: False` |

El punto IA-01 se crea siempre con `activo = 0`.

##### Reanalizar desde la interfaz

`PaginaHallazgos._reanalizar`:
1. Avisa «Se perderán {n} validaciones registradas.» si las hay.
2. Pide la lista con `QInputDialog.getItem`, entre las listas activas. Si el análisis se hizo con una lista retirada, avisa «Se hizo con «…», que ya no se usa…» y propone la primera.
3. Crea `TrabajoAnalisis` con `reanalizar_id`, o con `reanalizar_juego=True` si es un juego, y muestra un `QProgressDialog` modal («Reanalizando…», 0–100, con «Cancelar»).

`db.reemplazar_analisis` actualiza la fila, borra **todos** los hallazgos, inserta los nuevos (vuelven a «Pendiente») y registra «Reanálisis». La fila vuelve a `estado="Pendiente de validación"`.

---


### 3.6 Módulos heredados de la versión 1

#### `criterios.py`: lista general v1 (inactiva desde la 2.6.1)

`LISTA_PREDETERMINADA` = «Verificación general de planos», con **30 criterios**:
- ROT-01 a ROT-11 (11);
- SEL-01 y SEL-02;
- REV-01 y REV-02;
- CON-01 a CON-03;
- CAP-01 a CAP-03;
- LIS-01 a LIS-03;
- FOR-01 a FOR-05;
- IA-01.

Prioridades de la v1: Crítico, Mayor, Menor e Informativo, que se convierten con `PRIORIDAD_V1`.

**Parámetros**
- SEL-02: `umbral_tinta` 0.012.
- CAP-01: `capas_no_permitidas` ["DEFPOINTS"], `objetos_en_capa_0` True.
- FOR-01: `tolerancia_mm` 6.
- FOR-03: `altura_minima_mm` 1.8 y `max_ejemplos` 5.
- FOR-05: `dpi_minimo` 150.
- LIS-01, LIS-02, LIS-03 y FOR-04: patrones de expresiones regulares.

**Otras constantes y funciones**
- `TIPOS`: 20 tipos.
- `FORMATOS`: 17 tamaños de hoja (A0 a A4, ANSI A a E, ARCH A a E1, Oficio). **Siguen en uso** por `reglas_dm` y `referencia`.
- `ubicacion(caja)`: tercios en 0.33 y 0.66, con texto «Zona superior izquierda (x %, y %)». **Sigue en uso** por `reglas_dm` e `ia`.
- `Contexto`: sin uso, porque `motor` crea `reglas_dm.ContextoDM`.
- `_h()`: certeza «Observable» con confianza de 75 o más, «Inferencia» por debajo.
- `preparar_hoja`: marco y rótulo (`vision`), bloque de revisiones y campos (`extraccion.extraer_campo`; busca fuera del rótulo si no lo encuentra dentro).
- `_ocr_ampliado`: recorte ampliado 3 veces si `max·3 < 9000`, borde blanco de 30 px, OCR con `ocr.reconocer` y descarte por IoU > 0.3.

**Umbrales de las 19 funciones `v_*`**
- `v_campo_rotulo`: densidad de tinta > 0.004; confianzas 85 / 65 / 70 / 60 / 45 / 50.
- `v_sello`: usa `vision.detectar_sellos`.
- `v_firmas`: densidad de tinta ≥ umbral; celda alternativa ×2.5.
- `v_hojas_consistentes`: «n DE/OF/ m».
- `v_lista_planos`: textos hasta 0.12 de desplazamiento en x y 0.6 en y por debajo.
- `v_formato_hoja`: ±6 mm.
- `v_texto_minimo`: 1.8 mm.
- `v_resolucion`: 150 ppp; no aplica a PDF ni a DXF.

Solo corre si la lista aplicada no es DM, y en 2.7.4 la lista v1 está inactiva y no se ofrece en la interfaz ni en el CLI.

#### `extraccion.py`

**En uso**
- `CAMPOS`, con 14 campos: numero_plano, titulo, escala, fecha, revision, disenado, dibujado, verificado, revisado, presentado, aprobado, tamano, proyecto y hoja. Cada uno tiene etiquetas en español e inglés y su patrón de valor.
- `PATRON_FECHA = fechas.PATRON`.
- `PATRON_PERSONA = r"[A-Z]{2,}|(?:[A-Z]\.\s?){2,}"`.
- `PULGADAS` y `PIES`.
- `TODAS_ETIQUETAS`: las de `CAMPOS` más DESCRIPCION, DISENAD, CONTRATO, SELLO, FIRMA y NOTAS.
- `orden_revision`.
- `bloque_revisiones(textos, hoja)`:
  - encabezado REV con DESCRIPCIÓN/DESCRIPTION/DETALLE en la misma fila (traslape 0.3), a no más de `h·60` hacia la derecha;
  - columna con un margen de ±0.8 veces el ancho del encabezado;
  - candidatos de 1 a 3 caracteres alfanuméricos a no más de `h·30` en vertical;
  - la fila se corta si el salto supera `h·4.5`, salvo celdas pegadas (solape ≥ 0.6, hueco ≤ `max(h, 3·px_mm)`; `px_mm` = 6.0 si no se conoce);
  - textos de la fila con traslape 0.35 y límite en x = fin de la descripción + `h·40`;
  - la descripción es el texto más largo de más de 3 caracteres.
- `revision_en_nombre`: expresión `R(EV)?` seguida de 1 o 2 caracteres.

**Solo los usa la v1:** `extraer_campo`, `valor_cercano`, `es_etiqueta`, `misma_fila` y `celda_de_texto`.
- `extraer_campo`: zona ampliada 0.01; prioriza la esquina inferior derecha (orden por −(cx+cy)); rechaza «POR», «DE» y «NO» como valor.
- `valor_cercano`:
  - `h = max(4, alto)`;
  - un valor dentro de la celda cuenta `0.1·(…)`;
  - en la misma fila (traslape 0.4), hasta `h·14`;
  - debajo, hasta `h·3.5`, cuenta `(dy·1.5 + |dx|·0.2 + h)`.
- `celda_de_texto`: área mayor que 1.5 veces la del texto y menor que 0.03.
- `es_etiqueta`: resto de 2 caracteres o menos.

#### `vision.py`: OpenCV de la v1, en uso

**`ImagenHoja`**
- Binarización Otsu invertida.
- Máscara de líneas: `largo = max(15, min(w, h)/60)` y dilatación 3×3.
- Rectángulos: se descartan los de `w < 12`, `h < 8`, área < 0.00005 o llenado < 0.80.
- `px_por_mm`: si no hay tamaño real, supone una hoja A1 (841 mm).

**Detección**
- `detectar_marco`: área ≥ 0.55 y < 0.995, con un desplazamiento > 0.002.
- `detectar_rotulo`, en este orden:
  1. rectángulos de área entre 0.004 y 0.40, sin los que tienen centro en cx < 0.45 y cy < 0.55; con 3 o más palabras clave y al menos el 70 % de la zona → confianza `min(95, 55 + 6p)`;
  2. reconstrucción por celdas (área < 0.03; 3 o más) → `min(92, 50 + 4n)`;
  3. el mejor rectángulo con 3 o más → `min(90, 50 + 6p)`;
  4. 2 o más palabras en la zona → unión ampliada 0.02, `min(70, 35 + 5n)`;
  5. 1 o más → 40.
- `detectar_sellos`:
  - escala `min(1, 2200/lado)`; radios de 11 a 36 mm;
  - `GaussianBlur` (5,5) con σ 1.5;
  - `HoughCircles` con dp 1.3, `minDist = max(10, 2·rmin)`, param1 120, param2 45 y radio mínimo `max(4, rmin)`;
  - hasta 40 círculos; contorno muestreado en 96 ángulos con dr de −4 a 4; borde ≥ 0.80 y tinta interior entre 0.02 y 0.6;
  - se excluye la «O» de un texto grande;
  - confianza 55 fuera de la zona del rótulo ampliada 0.08 y 75 dentro, más `20·(borde − 0.8)`;
  - sellos por texto (`PALABRAS_SELLO`): ampliación (0.03, 0.04) y densidad > 0.04 → confianza 60;
  - se eliminan solapes con IoU ≥ 0.3.

**Utilidades:** `densidad_tinta` (sin las líneas de tabla), `celda_de`, `area`, `contiene`, `union`, `expandir`, `coincide`, y `PALABRAS_ROTULO` (20) / `PALABRAS_SELLO` (7).

**`anotar`:** ver §6.

#### `dxf.py`: entrada .dxf, en uso

**`leer`**
- Rechaza el DXF binario («…expórtelo como DXF ASCII.»).
- Decodifica en utf-8, luego cp1252 y luego latin-1.
- Capas: visible si el color es ≥ 0; congelada si `flag & 1`; bloqueada si `flag & 4`.
- Bloques: una xref es `flags & 4`. También lee los atributos de INSERT, los vértices y el encabezado `$…`.

**Resto de funciones**
- `primitivas`: profundidad 4; los arcos se dividen en `max(12, fracción·48)` tramos; altura de texto por omisión 2.5; limpia el MTEXT (`%%c` → Ø, `%%d` → °, `%%p` → ±).
- `resumen`: `entidades_por_capa` (17 tipos de `ENTIDADES_DIBUJO`), `xrefs`, `atributos`, `unidades` (`$INSUNITS`) y `version` (`$ACADVER`).
- `renderizar`:
  - lado máximo 4000 px; percentiles 0.2 y 99.8; margen 0.02;
  - un DXF vacío da una imagen blanca de 1100×800;
  - texto de hasta 120 caracteres, escala `alto/22`, grosor `max(1, alto//12)`, alto mínimo 6.
- `documento._cargar_dxf`: mm solo si `$INSUNITS == "4"`; ancho estimado del texto `0.62·alto·len`.

#### `ia.py`: inactivo en la práctica

**Configuración**
- `PROVEEDORES`: «Anthropic (Claude)», «Azure OpenAI» y «Compatible con OpenAI».
- `MODELO_CLAUDE = "claude-opus-5-5"`, `ESFUERZO = "high"`.
- La clave se guarda cifrada con DPAPI de Windows (`CryptProtectData`, base64).
- TLS con los certificados de los almacenes ROOT y CA de Windows, volcados en `certificados_windows.pem`.

**Imagen y contexto**
- Imagen JPEG de calidad 88, con lado máximo 2000.
- Contexto de cada hoja (`_datos_hoja`): hasta 10 revisiones, 30 vistas, 60 globos y 40 del detector, 4 tablas, 3 bloques de notas (2500 caracteres) y 12 cotas de ejemplo.
- Hallazgos previos: hasta 3000 caracteres.

**Llamadas**
- Anthropic: `/v1/messages`, `max_tokens` 16000, `fallbacks: "default"`, `output_config` con esfuerzo y `json_schema`, encabezados `anthropic-version: 2023-06-01` y `anthropic-beta: server-side-fallback-2026-07-01`. Maneja `stop_reason` igual a «refusal» y «max_tokens».
- Azure y servicios compatibles: `chat/completions`, `max_tokens` 4000, `json_object`.

**Hallazgos de la IA**
- Hasta 25, con certeza «Inferencia», nivel «Asistido» y origen «IA».
- Cortes de texto: evidencia 1500, recomendación 800, consecuencia 600.
- Confianza por omisión 50; la caja se pasa de % a fracción.

**Por qué no se ejecuta en 2.7.4.** Hacen falta tres cosas a la vez:
1. el criterio IA-01 activo, pero se crea con `activo = 0` y desde la 2.6 no hay pantalla de listas para activarlo;
2. `config.ia.activa = True`, que por omisión es False y ya no se puede cambiar desde la Configuración;
3. `usar_ia`, que la interfaz envía en False. El CLI no lo envía, y queda en True por omisión.

---


---

## 4. Frameworks, lenguajes y librerías

### 4.1 Lenguajes y plataforma

| Elemento | Versión | Uso | Fuente |
|---|---|---|---|
| Python | 3.12. El equipo de desarrollo tiene 3.12.10 (64 bits) | Todo el código de la aplicación, las pruebas, el entrenamiento y los generadores de documentos. Se invoca con `py -3.12` | `build.ps1`; `README.md` («Compilación y pruebas»); `CONFIGURACION.md` §1; `py -3.12 -c "import sys"` |
| Windows | 10 u 11 de 64 bits | Plataforma de ejecución. El OCR usa el motor integrado de Windows, mediante PowerShell (`rvp/recursos/ocr_windows.ps1`) | `instalador/RevisionPlanos.iss` (`MinVersion=10.0`, `ArchitecturesAllowed=x64compatible`); `README.md` |
| PowerShell | Viene con Windows | Ejecuta el OCR de Windows. También corre `build.ps1` | `rvp/recursos/ocr_windows.ps1`; `build.ps1` |
| SQL (SQLite) | Módulo `sqlite3` de la biblioteca estándar | Base de datos local de análisis y hallazgos (§8) | `rvp/datos.py` |
| Inno Setup | 6 | Compila el instalador | `build.ps1`; `instalador/RevisionPlanos.iss` |

### 4.2 Librerías de la aplicación

Las versiones fijadas están en `requirements.txt`. La columna «Instalada» se consultó con `importlib.metadata` el 04/12/2026.

| Librería | `requirements.txt` | Instalada | Para qué se usa |
|---|---|---|---|
| PySide6-Essentials (Qt 6, con shiboken6) | 6.11.2 | 6.11.2 (shiboken6 6.11.2) | Interfaz gráfica con Qt Widgets: ventana, páginas, visor `QGraphicsView` y trabajo en segundo plano con `QThread`. Con la plataforma `offscreen` también toma las capturas del manual y las pruebas de interfaz (`rvp/ui/*`, `docs/generar_manual.py`). |
| PyMuPDF (`fitz`) | 1.27.2.3 | 1.27.2.3 | Lee los PDF: texto vectorial por tramos con `get_texttrace`, trazos y rasterizado. Además: genera el PDF vectorial reconstruido de un `.idw`, los reportes PDF (`fitz.Story`, `DocumentWriter`), el manual y «Siguientes pasos». |
| opencv-python (`cv2`) | 4.13.0.92 | **4.11.0.86** (no coincide con `requirements.txt`; `CONFIGURACION.md` dice «OpenCV 4.13») | Visión por computador: binarización, morfología, líneas, celdas y círculos (Hough). Ejecuta la red del detector (`cv2.dnn`, ONNX). Dibuja y lee imágenes. |
| NumPy | 1.26.4 | 1.26.4 | Matrices de imagen y cálculo numérico. |
| openpyxl | 3.1.5 | 3.1.5 | Reporte Excel; también la plantilla de la base de verdad del módulo inactivo `aprendizaje.py`. |
| Pillow (PIL) | 12.3.0 | 12.3.0 | Dibuja los números en las hojas anotadas (`vision.anotar`), genera el ícono (`assets/crear_icono.py`) y maneja imágenes. |
| requests | 2.32.4 | 2.32.4 | Solo lo importa `rvp/ia.py` (línea 146), que hace las llamadas HTTP a la revisión con IA. Ese módulo está inactivo en la 2.7.4 (§3.6). |
| olefile | no figura | 0.47 | Lee el contenedor OLE del `.idw` (`rvp/idw/__init__.py`, InventorLoader). Se declara como `hiddenimport` en `RevisionPlanos.spec`. |
| fontTools | no figura | 4.47.0 | Genera en cada equipo una copia de la fuente AIGDT con tabla Unicode, para los símbolos GD&T (`rvp/fuentes.py`; comentario de `RevisionPlanos.spec`). |
| PyInstaller | 6.22.3 | 6.22.3 | Empaqueta el ejecutable (§10). |
| InventorLoader (vendorizado) | — | — | Lector de `.idw` por ingeniería inversa, con licencia GPL-2.0. Funciona con módulos sustitutos («shims») de FreeCAD, en `rvp/idw/inventorloader` y `rvp/idw/shims` (`README.md`). |
| Diccionarios Hunspell | — | — | Listas de palabras en inglés (en_US, SCOWL) y en español (es_ES, RLA-ES), expandidas por `assets/generar_diccionarios.py` a `rvp/recursos/ortografia/*.txt.gz`. Solo se usan como listas de palabras. |

**Observaciones sobre `requirements.txt`:**
- Omite olefile y fontTools, que el código importa.
- Fija opencv 4.13.0.92, pero el entorno tiene 4.11.0.86.

### 4.3 Entrenamiento del detector (fuera del ejecutable)

| Elemento | Versión | Uso | Fuente |
|---|---|---|---|
| PyTorch | 2.14.1+cu130 (CUDA 13.0) | Entrenar la red | `entrenamiento/tmp/pip_torch.log` (según el inventario de entrenamiento, §5.3) |
| onnx | 1.23.2 | Exportar e inspeccionar el modelo (opset 13) | Ídem |
| NumPy (entorno de entrenamiento) | 2.5.4 | Generar las muestras | Ídem |
| GPU | Quadro RTX 4000 | Entrenamiento en CUDA | `entrenamiento/LEEME.md` |

El entorno `.venv` de entrenamiento está en D:, no se incluye en el instalador (`README.md`) y se creó con `--system-site-packages`.

### 4.4 Herramientas anteriores (conversor)

`conversor_idw/` contiene la versión anterior del conversor de `.idw` a PDF por lotes (`LEEME.txt`):
1. FreeCAD portable 1.1.3 + InventorLoader (`fc_idw_dump.py`, que corre en `freecadcmd`) vuelcan los segmentos del `.idw` a JSON;
2. `idw_render.py` dibuja la hoja en PDF vectorial (segmento DL: marco, rótulo, geometría y rayados; segmento SM: cotas, notas y símbolos), con la fuente `fonts/AIGDT_unicode.ttf` (42 272 B);
3. `exportar.py` arma un PDF por plano y uno combinado con marcadores.

`convertir.sh` orquesta los tres pasos en Bash. `convertir.py`, la versión actual, convierte por lotes **sin** FreeCAD usando el lector de la aplicación (`rvp.inventor.convertir`) y omite los archivos «Copy of…».

---

## 5. Técnicas de visión artificial y de análisis

### 5.1 Panorama de técnicas

| Técnica | Módulo(s) | Dónde se aplica | Tipo |
|---|---|---|---|
| Lectura directa de la estructura del CAD (contenedor OLE, segmentos DL/SM de Inventor) | `rvp/idw`, `inventor.py` | `.idw` | Ingeniería inversa; datos exactos |
| Extracción de texto vectorial por tramos (`get_texttrace`), recuperación de glifos sin Unicode por orden Macintosh, fuente AIGDT a Unicode | `documento.py`, `fuentes.py` | PDF vectorial | Determinista |
| Celdas y tablas a partir de las líneas vectoriales | `estructura.py`, `tablas.py` | PDF vectorial | Geométrica |
| OCR de Windows (Windows.Media.Ocr vía PowerShell) en dos resoluciones y en mosaicos, con procesos persistentes | `ocr.py`, `recursos/ocr_windows.ps1` | Escaneos, imágenes, PDF sin texto y contraste | OCR del sistema |
| Orientación automática: lectura de muestras en los 4 giros | `orientacion.py` | Hojas leídas por OCR | Heurística sobre OCR |
| Visión clásica con OpenCV: binarización de Otsu, morfología para líneas, rectángulos y celdas, marco, cajetín, círculos de Hough para sellos y densidad de tinta | `vision.py`, `relectura.py`, `marco.py` | Escaneos e imágenes | Procesamiento de imágenes |
| Segunda lectura de escaneos: celdas sin líneas a ×1 y ×2, recortes con votación, hoja girada ±90° y ampliada | `relectura.py` | Escaneos | OCR + visión |
| Contraste OCR: cada dato del PDF frente a lo impreso en su zona, con similitud de texto y relectura del recorte | `contraste.py` | PDF vectorial | OCR + comparación |
| **Detector de símbolos con red neuronal convolucional propia** (detección por centros, FPN, 0,86 M de parámetros), exportado a ONNX y ejecutado con OpenCV DNN | `detector.py`, `simbolos.py`; entrenamiento en `entrenamiento/` | Escaneos y PDF sin objetos de Inventor | Aprendizaje profundo supervisado, con etiquetas sacadas del CAD y datos sintéticos |
| Interpretación de cotas, tolerancias, ajustes, roscas, fechas y unidades | `cotas.py`, `acotado.py`, `fechas.py`, `unidades.py` | Todos | Expresiones regulares y gramática ad hoc |
| Comparación de cada cota con la longitud dibujada (distancia entre flechas × escala de la vista) | `cotas.py` (E-14) | `.idw` | Geométrica |
| Reglas de la lista DM | `reglas_dm.py`, `lista_dm.py`, `referencia.py`, `ingenieria.py`, `juego.py`, `comparar.py` | Todos | Sistema basado en reglas |
| Ortografía: diccionarios Hunspell expandidos, corrección a una edición de distancia, tildes | `ortografia.py` | Notas, títulos y tablas | Léxica |
| Comparación de revisiones: alineación de hojas y diferencias agregadas o eliminadas | `comparar.py` (L-03) | Dos revisiones del mismo número | Visión clásica |

**Sobre la certeza** (`README.md`; `motor.py`):
- Lo leído del CAD o del texto vectorial es «Observable».
- Lo leído con OCR o con el detector es «Inferencia».
- En hojas escaneadas o mixtas, un «Hallazgo» observable pasa a «Inferencia» con una confianza de 60 como máximo.

### 5.2 Lectura, OCR y extracción: detalle por módulo

Fuente: inventario del código de los módulos de lectura. En los módulos de lectura no hay comentarios con número de versión; los cambios por versión se atribuyen por el README y por los docstrings.

#### Flujo completo de lectura (orquestación)

1. **`motor.ejecutar`** copia el archivo a `<carpeta_datos>\analisis\<codigo>\`. Por omisión, `carpeta_datos` es `%LOCALAPPDATA%\RevisionPlanos\datos`. Luego llama a **`documento.cargar(copia, carpeta\hojas, config, progreso)`**, que elige el lector por extensión:
   - **.idw:**
     1. `documento._cargar_idw` → `inventor.convertir`.
     2. `inventor.cargar_segmentos` → `idw.leer_segmentos` (InventorLoader + olefile). Si falla la importación, se usa FreeCAD como respaldo (ver D1).
     3. `HojaIdw`: segmento DL (geometría) y SM (anotaciones).
     4. `escribir_pdf` genera un PDF vectorial con PyMuPDF y `modelo_hoja` arma el modelo de cada hoja.
     5. Se rasteriza a 150 ppp.
     - Resultado: textos «idw» exactos, vistas con su escala real, anotaciones por objeto, líneas y círculos.
   - **PDF vectorial:**
     1. `_cargar_pdf`: `_textos_pdf` (texttrace, orden Mac, AIGDT) y `_trazos_pdf`.
     2. `_ocr_contraste`: el OCR lee la hoja impresa a 1 o 2 ppp, más la hoja girada 90° y las tiras de textos inclinados.
     3. `_completar_con_contraste` deja la hoja como está, como «capa» (se lee como un PDF en trazos) o como «mixta» (se le agregan los renglones SHX).
   - **PDF sin texto o con el texto en trazos:**
     1. `_es_escaneo`.
     2. `_trazos_pdf` sin rellenos ni tramos de menos de 1 mm.
     3. `_ocr_pdf`:
        - `_resoluciones_ocr`, que da 2 ppp para una letra de 15 y 26 px;
        - `imagenes.solo_texto`;
        - `orientacion.detectar`;
        - `_orientar` (`orientacion.girar_hoja`).
     4. `_aplicar_ocr`: `ocr.reconocer` en mosaicos, `unir`, `combinar` y `renglones`.
   - **PDF escaneado:** igual, pero a una sola resolución (≤ 300 ppp y ≤ 9800 px) y sin limpiar. Si el PDF trae una capa de texto de otro OCR (`invisible > 0.5`), se compara su `calidad` con la del OCR de Windows: se usa si es mayor que 1.1 × esa calidad.
   - **Imagen** (png, jpg, tif, bmp; TIFF multipágina): `_cargar_imagen` → `orientacion.detectar` → `_aplicar_ocr`.
   - **.dxf:** `_cargar_dxf` → `dxf.leer`, `resumen`, `primitivas` y `renderizar`. Sin OCR.

   **Salida:** un `Documento` con sus `Hoja` y las advertencias.

2. **Preparación de cada hoja.** Con la lista DM, que es la habitual («Guía ACP 2025» o «Planos históricos»), la hace **`reglas_dm.preparar_hoja(ctx, hoja)`**:
   1. **Escaneo u hoja mixta** (`relectura.aplica` o `fuente_ocr == "mixta"`):
      - `simbolos.detecciones` (detector ONNX);
      - **`relectura.mejorar`**, con los globos del detector y el marco de `vision.detectar_marco`: líneas, celdas y bloques de la imagen, y relectura por celdas, recortes, globos, margen y hoja girada.
   2. **`estructura.completar`**: celdas a partir de las líneas, en hojas vectoriales.
   3. **`zonas.analizar`**: tablas → notas → tolerancias → vistas → cotas (`acotado`; en un .idw, `cotas.armar` por objeto) → globos.
   4. **`cajetin.leer(hoja, img, patron_numero)`** → `datos_rotulo`, `rotulo`, `rotulo_confianza` y `marco`. Para el marco usa `marco.marco_lineas` o `vision.detectar_marco`, y para los rótulos, `extraccion.CAMPOS`.
   5. Si no hay anotaciones, quita las vistas cuya etiqueta cae en el cajetín.
   6. **`simbolos.detectar`** → `hoja.simbolos`. Si no hay globos: `simbolos.globos_detectados`.
   7. Si no hay anotaciones, vuelve a calcular `hoja.cotas = zonas.cotas(hoja)`, ahora sin el cajetín, los símbolos ni el margen.
   8. `tipo_plano`; **`unidades.unidades_y_origen`**.
   9. Solo en .idw: **`cotas.medir(hoja, unidades)`** compara el valor de cada cota con la longitud dibujada. Si la hoja no tenía unidades, puede inferirlas («geometría de las cotas»).
   10. `hoja.revisiones` sale de la tabla de tipo «revisiones», con sus `_responsables`. Luego **`revisiones.ubicar(hoja)`** → `espacio_revisiones`.

   **Lista general v1** (`criterios.preparar_hoja`; según el README, inactiva desde 2.6.1): `vision.detectar_marco`, `vision.detectar_rotulo`, `extraccion.bloque_revisiones` y `extraccion.extraer_campo` por cada campo. Si un campo queda vacío en un escaneo, hace un segundo OCR ampliado (`_ocr_ampliado`).

3. **Después de las verificaciones**, `motor._lectura_hoja` calcula las zonas del marco (`partes.zonas_de` → `marco.rotulos_zona`), las unidades con su origen y la orientación.

4. **`modelo_plano.guardar`** escribe `modelo.json` (versión 2), con lo extra de `motor`.

5. **`motor.datos_hoja`** arma el JSON que se guarda en la base: cajetín, revisiones, vistas, tablas, notas, cotas, globos, símbolos, zonas, orientación y, desde 2.7.4, `sello`, `cargos` y `pesos`. Al final, `contraste.anotar_datos`, con `releer_recortes` (2.7.3), marca cada dato como Coincide, Parecido, Difiere o Sin lectura.

6. **`simbolos.dibujar`** genera la capa «Símbolos reconocidos» (lista DM).


#### `rvp\documento.py`: carga de PDF, imágenes, DXF e IDW

**Responsabilidad.** Convierte cualquier archivo admitido en un `Documento` con sus `Hoja`. Cada hoja trae su PNG en gris, los textos posicionados, las líneas y los círculos.

En las hojas sin texto vectorial orquesta:
- la orientación;
- el OCR a una o dos resoluciones;
- la combinación de lecturas.

En las hojas con texto vectorial hace la lectura OCR de contraste.

Según el docstring del módulo, un PDF con el texto en trazos se lee dos veces, con la letra a unos 15 y 26 px, y sin el dibujo (`imagenes.solo_texto`). Un escaneo se lee a su resolución, sin limpiar.

**Dependencias.**
- Externas: `cv2`, `fitz` (PyMuPDF), `numpy` y `PIL` (`Image`, `ImageSequence`), además de `re`, `tempfile`, `time`, `unicodedata` y `pathlib`.
- Internas: `dxf`, `fechas`, `imagenes`, `ocr`, `orientacion` y `modelos`. Dentro de funciones importa además `inventor`, `contraste`, `ortografia.calidad` y `fuentes.glifo_mac` / `a_unicode_aigdt`.

**Constantes.**

| Constante | Valor | Para qué sirve |
|---|---|---|
| `EXT_PDF` | `{.pdf}` | Extensiones de PDF |
| `EXT_IMAGEN` | `{.png, .jpg, .jpeg, .tif, .tiff, .bmp}` | Extensiones de imagen |
| `EXT_DXF` | `{.dxf}` | Extensión DXF |
| `EXT_IDW` | `{.idw}` | Extensión de Inventor |
| `MM_POR_PUNTO` | 25.4/72 | Conversión de puntos a mm |
| `MAX_LADO_OCR` | `ocr.LADO_MAXIMO` = 9800 px | Lado máximo de la imagen del OCR |
| `DPI_OCR` | 300 | Escaneo, o PDF en trazos sin letra medible |
| `LETRA_OCR` | (15, 26) px | Alto de letra objetivo de las dos lecturas |
| `DPI_MINIMO`, `DPI_MAXIMO` | 100, 900 | Comentario: una copia reducida, letra de 1 mm, se lee a 375 y 650 ppp |
| `PX_OCR_MAXIMO` | 160e6 px | Comentario: un ARCH E a 300 ppp son 135 Mpx, en 4 mosaicos |
| `PNG_RAPIDO` | `[cv2.IMWRITE_PNG_COMPRESSION, 1]` | Escritura rápida de PNG |
| `HOJAS_POR_TANDA` | 6 | Hojas que se orientan y leen con una llamada al OCR |
| `MINIMO_SIN_CAPA`, `FRACCION_SIN_CAPA` | 8, 0.10 | Umbrales de la hoja «mixta» |
| `COMPARADOS_CAPA`, `ACUERDO_MINIMO` | 20, 0.35 | Umbrales de la capa que no corresponde a lo impreso |
| `GIRO_RECTO` | 3° | Tolerancia para tratar un texto como derecho o girado 90° |
| `TIRA_SEPARACION` | 1.6 | Altos de letra entre recortes de la tira |
| `TIRA_ALTO_MAXIMO` | 9000 px | Alto máximo de una tira |

**Funciones de texto.**
- **`normalizar(texto)`:** pasa a NFKD, quita los diacríticos y «´», pasa a mayúsculas, cambia «º» y «°» por «O» y colapsa los espacios. Une las palabras escritas con letras sueltas con `\b(?:[A-Z] ){3,}[A-Z]\b` («D E S C R I P C I Ó N»).
- **`COTA_CERO`:** `(?:\d+\s*[xX]\s+)?0[1-9]\d*\.\d{2,3}(?:\s+(?:TYP|T[IÍ]P|REF|THRU|PASANTE)\.?)?`
- **`NO_COTA`:** `\b(FECHA|DATE|REV|HOJA|SHEET|PLANO|DWG|DRAWING|ENE|FEB|MAR|ABR|APR|MAY|JUN|JUL|AGO|AUG|SEP|SET|OCT|NOV|DIC|DEC|JAN)\w*`, con re.I.
- **`_diametro_ocr`:** el OCR de Windows lee «⌀» como «0».
  - Se cambia ese «0» por «⌀» delante de: `[1-9]\d*(\.\d+)?\s*±`, `[1-9]\d+\s*[xX×]\s*\d` o `[1-9]\d*\.\d+\s*/\s*\.?\d`.
  - Con decimales solos, solo se cambia si el texto entero es `COTA_CERO`, sin `NO_COTA`, y no es día y mes. Día y mes = 2 decimales, entero ≤ 31 y decimales entre 1 y 12.
- **`corregir_ocr(t)`:** correcciones en orden:
  - En códigos `[A-Z]{1,4}[-_.]` seguidos de alfanuméricos: l, I, | → 1 y O, o → 0.
  - `X-1-Y-` → `X-I-Y-`, y «l» entre mayúsculas → «I».
  - `_diametro_ocr`.
  - `^"` delante de una cifra → «⌀».
  - «RI», «Rl» o «R|» delante de una cifra → «R1».
  - « W p.» al final → « TYP.».
  - «EL -11 55» → «EL -11.55».
  - O, o, I, l → cifras en los decimales.
  - «I.» al comienzo de una nota → «1.».
  - «Oe» → «De».
  - «[2.701» → «[2.70]».
  - «SCALE 1.100» → «1:100».
  - «n DE I» → «n DE 1».
  - «5029-21 8» → «5029-218», solo si es todo el texto.
  - Hilos por pulgada con letras antes de UNC, UNF, UNEF, UNS o NPT.
  - Con rosca, «V» delante de una cifra → «↧».
  - Al final, `fechas.corregir`.
- **`_texto(t, caja, altura_mm, origen, **extra)`:** colapsa espacios; si el origen es «ocr» aplica `corregir_ocr`; recorta la caja a [0, 1]; redondea `altura_mm` a 2 decimales y calcula `norm`. Devuelve `Texto` o `None`.

**`cargar(ruta, carpeta_trabajo, config, progreso)`.** Elige el lector por extensión: `_cargar_pdf`, `_cargar_idw`, `_cargar_imagen` o `_cargar_dxf`. Sale con `ValueError` en dos casos:
- «Formato no admitido: …»;
- «El archivo no contiene hojas para analizar.».

**`_render(pagina, numero, carpeta, dpi)`.**
- Usa `dpi = config["dpi_render"]`, que vale 150 por defecto (`rutas.CONFIG_PREDETERMINADA`).
- Si el lado mayor pasa de 12 000 px, baja los dpi a `dpi·12000/lado`.
- Toma `get_pixmap(alpha=False, csGRAY)` y lo guarda como `hoja_NNN.png`.
- `ancho_mm` y `alto_mm` salen de `rect·MM_POR_PUNTO`, redondeados a 0.1.

**`_cargar_idw`.**
1. `inventor.convertir(ruta, ruta_pdf, config)` devuelve `(modelos, fuentes)` (ver D1).
2. Guarda `doc.fuentes` y `doc.pdf_generado`.
3. Rasteriza cada página.
4. Crea los textos con origen «idw»: `fuente`, `rotacion`, `grupo` (id del objeto SM), `vista` (nombre, solo si el texto es etiqueta) y `fuera`.
5. Fija `texto_vectorial=True`, `vistas`, `anotaciones`, `lineas` y `circulos`.
6. Pasa los avisos a `doc.advertencias`, salvo los que empiezan por «etiqueta sin posición».

**`_cargar_pdf`.**
- Sale con «El PDF está protegido con contraseña.» si el archivo lo pide.
- Las capas OCG van a `doc.capas` como `{nombre, visible, congelada, entidades, origen:"PDF"}`.
- Lee como máximo `max_hojas` hojas (60 por defecto) y avisa si el PDF trae más.
- Si `ocr_activo` y `ocr_contraste` están activos (los dos True por defecto), arranca el motor con `ocr.preparar(ocr_idioma)`.

Por página:
1. `_render`, `_textos_pdf` y `_es_escaneo` → `(escaneo, invisible)`.
2. `texto_vectorial = (caracteres ≥ 15) and not (escaneo and invisible > 0.5)`.
3. Si la hoja es vectorial o no es escaneo, extrae las líneas con `_trazos_pdf(sin_capa_texto = not vectorial)`.
   - Si no es vectorial y salen menos de 20 líneas, se vacían: el PDF dibuja las líneas como rellenos y salen de la imagen.
4. Escaneo con `invisible > 0.5` → `hoja.capa_ocr = "pendiente"`.
5. PDF en trazos → `lectura["imagenes"] = _imagenes_pdf`: logotipos, firmas y sellos.
6. Hoja vectorial con contraste → `lectura["imagenes_pdf"]`.

Después, por tandas de 6 hojas (`get_displaylist()` se interpreta una vez por página):
- las hojas sin texto van a `_ocr_pdf`;
- las vectoriales, a `_ocr_contraste`.

Si el contraste deja la hoja como «capa» o «mixta», se vuelven a extraer las líneas con `sin_capa_texto=True`.

**`_es_escaneo(pagina)`.**
- Escaneo = una imagen que cubre ≥ 0.85 del área de la página. Las cajas se giran con `rotation_matrix`, porque `get_image_info` no aplica /Rotate.
- `de_ocr` = fracción de caracteres de `get_texttrace` con `type == 3` (invisible), opacidad 0 o fuente `^\*.+-\d+$` («*Arial-44589», tipo ClearScan).

**`_textos_pdf(pagina)`** (texto vectorial). Respeta la división de textos del CAD.
- **`_partir_tramo`:** corta un tramo de `get_texttrace` cuando, medido en orígenes de carácter, el siguiente:
  - cambia de renglón (|Δv| > 0.5·tam);
  - retrocede más de 0.2·tam;
  - salta más de 2.0·tam.
  - Comentario: pasa con «Microsoft Print to PDF».
- **`_tramo`:**
  - quita el prefijo de subconjunto `^[A-Z]{6}\+`;
  - la fuente AIGDT pasa a Unicode;
  - calcula la rotación `-atan2(dy, dx)`;
  - calcula `u0`, `u1` y `v` en el sistema del renglón;
  - la caja no incluye los espacios.
- **`_contiguo(a, b)`:** une dos tramos si:
  - tienen la misma `dir`;
  - sus tamaños difieren ≤ 15 %;
  - |Δv| ≤ 0.25·tam;
  - el hueco está entre −0.2·tam y 0.3·tam (comentario: el espacio de Arial mide 0,28 em);
  - ninguno tiene espacio en el borde;
  - no hay un tramo blanco entre ellos.
- Al juntar, pone un espacio si el hueco es ≥ 0.12·tam.
- `altura_mm = tam·MM_POR_PUNTO·0.72`.
- `fuera` = el centro cae fuera de `page.rect`.
- **Respaldo:** `_textos_pdf_lineas`, con `get_text("dict", PRESERVE_WHITESPACE|MEDIABOX_CLIP)`, que corta los spans con hueco > 2.5·size.
- **`_fuentes_orden_mac`:** decodifica U+FFFD por número de glifo (`fuentes.glifo_mac`). Solo lo hace en una fuente si, entre sus caracteres con Unicode (32 < c < 127), hay al menos 3 y al menos el 95 % cumplen el orden Mac.

**`_trazos_pdf(pagina, maximo=250000, sin_capa_texto=False)`.**
- Recorre `get_drawings()` y gira las coordenadas por /Rotate.
- Con `sin_capa_texto`:
  - ignora los rellenos (`type == "f"`), que son letras y puntas de flecha;
  - ignora los segmentos de menos de 1 mm.
- Círculo = trazo formado solo por ≥ 4 curvas, con |w − h| ≤ 0.06·máx.
- Con `sin_capa_texto` y ≥ 2 curvas usa además `_circulos_de_arcos(tolerancia=0.04)`:
  - arco de circunferencia por p0, B(0.5) y p3, con r ≥ 0.3 mm, comprobado en B(0.25) y B(0.75) con tolerancia del 4 %;
  - agrupa arcos con centro y radio iguales a ±4 %r;
  - es círculo si el barrido suma ≥ 1.8π.
- Los items `l`, `re` (4 lados) y `qu` (4 lados) se convierten en segmentos.
- Se detiene al superar `maximo` líneas.
- **Salida:**
  - `lineas`: `(x0, y0, x1, y1, "", "")` normalizadas;
  - `circulos`: `(cx, cy, r/W, "", "")`.

**`_imagenes_pdf`:** cajas de las imágenes incrustadas que cubren menos del 50 % de la página.

**`_ocr_pdf(sin_texto, …)`** (PDF sin texto).
1. `_resoluciones_ocr`.
2. Primera imagen: si su ppp coincide con el del render, se reusa; si no, se renderiza. En un PDF en trazos se limpia con `imagenes.solo_texto(img, ppp/25.4)`.
3. `lectura["fuente_ocr"]` = «escaneo» o «trazos»; `dpi_ocr` = la lista de ppp.
4. `orientacion.detectar` de toda la tanda en una sola llamada al OCR, y luego `_orientar`.
5. Lecturas según el caso:
   - **Escaneo:** la imagen del OCR (`ocr_NNN.png`, ≤ 9800 px) es la misma que se lee.
   - **Trazos:** la lectura 0 es la imagen limpia. Se renderiza la hoja entera girada al ppp mayor, sin limpiar, y se guarda como `imagen_ocr` para relectura.py. Si hay dos ppp, la lectura 1 es `solo_texto` de esa imagen.
6. `_aplicar_ocr`.

**`_resoluciones_ocr(hoja, gris, dpi_hoja, escaneo)`.**
- Escaneo: `[min(300, int(9800 / lado_mayor_en_pulgadas))]`. Comentario: en un anexo ARCH E1, leer a 300 ppp en mosaicos dio peor resultado.
- PDF en trazos:
  1. `tope = sqrt(160e6 / (ancho_in·alto_in))`.
  2. `letra = orientacion.alto_letra_imagen(...)`.
  3. Con letra: `dpis = [min(tope, max(100, min(900, dpi_hoja·objetivo/letra))) for objetivo in (15, 26)]`.
  4. Sin letra: `[min(tope, dpi_hoja), min(tope, 300)]`.
  5. Un valor a ±10 % de `dpi_hoja` se ajusta a `dpi_hoja`.
  6. El segundo solo se conserva si es > 1.2 × el primero.

**`_lectura`:** recorta la imagen en `ocr.mosaicos` y guarda los mosaicos en PNG. Si cabe en uno y ya hay ruta, la reusa.

**`_aplicar_ocr(pendientes, …)`.**
1. Una sola llamada `ocr.reconocer(rutas, idioma, tiempo_espera=max(600, 20·n_mosaicos))`.
2. Por lectura, `ocr.unir` con el factor que lleva a la primera; luego `ocr.combinar` y `ocr.renglones(separadas=_raya_entre(...))`.
3. Textos con origen «ocr». `altura_mm` = alto de la caja / alto de la imagen × `alto_mm`.
4. Escaneo con `capa_ocr == "pendiente"`:
   - si `calidad(capa) > 1.1·calidad(propia)` → «usada», con los textos marcados «ocr»;
   - si no → «descartada».
   - En los dos casos queda una advertencia.
5. Se quitan los textos previos con el mismo `norm` cuya caja se solapa.

**`_raya_entre`:** hay una raya vertical de tinta entre dos textos (Otsu sobre `hoja.imagen`) si una columna tiene tinta en ≥ 0.8 del alto común. Evita unir celdas vecinas.

**`_ocr_contraste(tanda, …)`** (hoja con texto vectorial).
- Por hoja:
  - ppp de `_resoluciones_ocr(escaneo=False)`;
  - para cada ppp, lectura de `solo_texto`;
  - en la primera, además, la hoja girada 90° en sentido horario (`orientacion.girar`), para los textos verticales;
  - en la última, las tiras de textos inclinados.
- Una sola llamada a `ocr.reconocer`.
- Paso de coordenadas de la hoja girada: `(x, y)` → `(y, alto − x)`. Los textos verticales se guardan con `rotacion=90`.
- En las tiras, una línea leída pertenece al recorte cuya fila contiene su cy, con ±4 px de margen. Esos textos se guardan con `grupo="inclinado"`.
- Resultado:
  - `hoja.ocr_contraste` = lista de `Texto` con origen «ocr»;
  - `lectura["ocr_contraste"] = {ppp, segundos}`;
  - luego `_completar_con_contraste`.

**`_tiras_inclinadas` / `_recorte_enderezado`.**
- Textos con giro «i»: no están a ≤ 3° de 0° ni de 90°.
- El recorte lleva un margen de `letra = max(8, altura_mm·px_mm)`. Se endereza con `cv2.warpAffine` (ángulo `−rotacion`, fondo 255).
- Del recorte enderezado se toma la franja de ±1.1·letra de alto y `max(2·letra, len·letra·0.9 + 2m)` de largo.
- Los recortes se apilan con 1.6 × 26 px entre ellos, en tiras de ≤ 9000 px. El comentario lo explica: el OCR no lee un recorte chico suelto, pero sí una columna de ellos.

**`_completar_con_contraste(hoja, doc, lista, dpis)`.** Decide entre tres casos:
- **«capa»:** se cumplen `comparados ≥ 20`, `Coincide + Parecido < 0.35·n` y `calidad(OCR) > calidad(capa)`.
  - Los textos pasan a ser los del OCR y `texto_vectorial = False`.
  - Se guarda la imagen del OCR y se añade la advertencia de que «la capa de texto del PDF no corresponde a lo que se ve impreso».
- **«mixta»:** `len(texto_sin_capa) ≥ max(8, 0.10·textos visibles)`.
  - Se agregan los renglones de `texto_sin_capa(estricto=False)`.
  - La hoja sigue siendo vectorial, pero también pasa por relectura.py.
  - Advertencia: «… renglón(es) impresos no están en la capa de texto … SHX».
- **En otro caso:** nada cambia. El contraste solo compara.

**`_cargar_imagen`.**
- PIL con todos los cuadros (TIFF multipágina), hasta `max_hojas`, convertidos a «L».
- Tamaño en mm desde los DPI del archivo, si son > 50. Si no hay DPI, avisa: «La imagen no indica su resolución (DPI)…».
- Si el lado mayor pasa de 9800 px, reduce con LANCZOS.
- Por tandas de 6:
  - `px_mm = ancho / ancho_mm`, o `max(lado) / 420` si no se conoce el tamaño;
  - `orientacion.detectar` y `_orientar`;
  - `imagen_ocr = imagen`, `fuente_ocr = "imagen"`;
  - un solo mosaico;
  - `_aplicar_ocr`.

**`_cargar_dxf`.** Usa `dxf.py`.
- Solo DXF ASCII: «El DXF está en formato binario; expórtelo como DXF ASCII.».
- Decodifica en utf-8, cp1252 o latin-1.
- MTEXT se limpia: `%%c` → Ø, `%%d` → °, `%%p` → ±.
- Los INSERT se expanden hasta 4 niveles.
- Arcos y círculos se aproximan con `n = max(12, barrido/2π·48)` puntos.
- `dxf.resumen` da entidades por capa, xrefs, atributos, `$INSUNITS` y `$ACADVER`.
- `dxf.renderizar(lado_max=4000)`:
  - extensión por percentiles 0.2 y 99.8, margen del 2 %;
  - `cv2.polylines` y `cv2.putText` (HERSHEY_SIMPLEX).
- Textos con origen «dxf». La caja se estima con ancho = alto·0.62·caracteres y un alto mínimo de 4 px.
- Los mm se asignan solo si `$INSUNITS == "4"`. `texto_vectorial=True`.
- **No consta** soporte de .dwg.

**Discrepancia.** El docstring del módulo dice que una imagen de más de 10 000 px se lee en mosaicos. Sin embargo, `_cargar_imagen` y la lectura de escaneos reducen a ≤ 9800 px. En la práctica, los mosaicos se usan en las lecturas de PDF en trazos y en el contraste, a hasta 900 ppp y 160 Mpx.

#### `rvp\ocr.py` + `rvp\recursos\ocr_windows.ps1`: OCR de Windows

**Responsabilidad.** Es un OCR local con `Windows.Media.Ocr`, ejecutado mediante PowerShell. Se encarga de:
- leer en mosaicos con solape y unirlos;
- repartir los lotes entre procesos persistentes;
- combinar lecturas de dos tamaños de letra;
- volver a unir renglones partidos.

**Dependencias:** `subprocess`, `threading`, `queue`, `concurrent.futures.ThreadPoolExecutor`, `json`, `tempfile`, `atexit`, `rutas.recurso` y `ortografia.calidad` (en `combinar`).

**Constantes.**

| Constante | Valor | Comentario del código |
|---|---|---|
| `SIN_VENTANA` | 0x08000000 | `CREATE_NO_WINDOW` |
| `LADO_MAXIMO` | 9800 | El motor admite 10 000 px por lado |
| `SOLAPE` | 640 px | Más que una palabra larga a 300 ppp (5 cm) |
| `PROCESOS` | `max(1, min(3, cpu_count // 2))` | Con 4 mosaicos, 3 procesos tardan un 30 % menos que 1 |
| `ESPERA_LIBRE` | 180 s | Cierre de procesos sin uso |
| `FALLAS_MAXIMAS` | 3 | Procesos seguidos que mueren sin responder |

**Invocación (`_Proceso`, servidor persistente).**
- Comando: `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File <recursos>\ocr_windows.ps1 -Servidor <tmp rvp_ocr_…> -Idioma <idioma>`.
- Se abre con stdin y stdout en modo texto ASCII y `CREATE_NO_WINDOW`. Un hilo escucha stdout.
- Protocolo:
  1. Python escribe `N.json`, la lista de rutas.
  2. Envía «N\n».
  3. Espera la línea «N» dentro del `tiempo_espera`. Si no llega, lanza `TimeoutError`; si el proceso muere, `RuntimeError`.
  4. Lee `N.salida.json` en utf-8-sig.
- Para cerrar envía «FIN», espera 3 s y, si sigue vivo, lo mata.

**`_Pool`.**
- Procesos abiertos por idioma, con un cerrojo: una llamada a la vez.
- Temporizador de cierre de 180 s; también se cierra con `atexit`.
- Tras 3 procesos seguidos que mueren sin atender ningún pedido, no abre más. Desde ahí usa `_reconocer_lote`: proceso de una sola vez con `-Entrada <json> -Salida <json>` y `subprocess.run(timeout)`.

**`preparar(idioma, procesos)`:** abre los procesos sin bloquear mientras se dibujan las hojas.

**`reconocer(imagenes, idioma="es-MX", tiempo_espera=600, procesos=None)`.**
- Reparte las imágenes en `n = min(PROCESOS, imágenes)` lotes: la más pesada en bytes va al lote menos cargado.
- Los lotes corren en paralelo con `ThreadPoolExecutor`.
- Devuelve `{ruta: {lineas: [{texto, caja_px, palabras:[{texto, caja_px}]}], error}}`. Si todos los lotes fallan, relanza el primer error.

**Funciones de unión.**
- **`_dividir_linea`:** parte una línea del OCR donde el hueco entre palabras es > 2.2 × su alto medio (celdas distintas).
- **`mosaicos(ancho, alto, lado=9800, solape=640)`:** `n = ceil((total − solape)/(lado − solape))` y `paso = (total − solape)/n` por eje.
- **`unir(partes, ancho, alto)`:**
  - De una palabra repetida en el solape queda la lectura más alejada de un borde interior. Hay repetición si `_cubre` ≥ 0.3.
  - Los trozos de un renglón cortado entre mosaicos se vuelven a unir si:
    - comparten ≥ 0.5 del alto menor;
    - la razón de altos está entre 0.6 y 1.6;
    - el hueco está entre −1.0·h y 2.2·h.
- **`renglones(lineas, hueco=1.25, separadas=None)`:** une líneas partidas dentro de un renglón si:
  - el hueco es ≤ 1.25·máx(h); deja de buscar a > 3·1.25·h;
  - la razón de altos está entre 0.75 y 1.33;
  - el encime no pasa de 0.2·mín h;
  - los centros difieren ≤ 0.3·mín h;
  - `separadas()` no detecta una raya entre ellas.
  - El alto de letra es la mediana del alto de sus palabras (`_alto_letra`).
- **`combinar(lecturas)`:**
  - Agrupa con unión-búsqueda las líneas de lecturas distintas que se solapan: comparten ≥ 0.5 del alto y el hueco horizontal es > −0.3·mín h.
  - De cada grupo queda la lectura con mayor `ortografia.calidad`; en empate, la primera, que es la preferida.
  - Descarta un grupo que solo trae una lectura de apoyo con calidad < 1.
- **`ortografia.calidad`** (consultada): suma la longitud de los números, la longitud de las palabras de ≥ 2 letras que están en el diccionario y 0.25 por letra de las demás palabras. Resta 1 por cada símbolo raro.

**`ocr_windows.ps1`.**
- **Parámetros:** `-Entrada`, `-Salida`, `-Idioma` (por defecto «es-MX») y `-Servidor`.
- **Tipos WinRT** que carga (`Add-Type System.Runtime.WindowsRuntime`): `Windows.Storage.StorageFile`, `Windows.Media.Ocr.OcrEngine`, `Windows.Graphics.Imaging.BitmapDecoder` y `Windows.Globalization.Language`.
- **Asincronía:** usa `WindowsRuntimeSystemExtensions.AsTask` para `IAsyncOperation\`1` y espera con `Wait(-1)`.
- **Motor:** `OcrEngine.TryCreateFromLanguage(Language(Idioma))` si `IsLanguageSupported`. Si no, `TryCreateFromUserProfileLanguages()`.
- **Por imagen:** `GetFileFromPathAsync` → `OpenAsync(Read)` → `BitmapDecoder.CreateAsync` → `GetSoftwareBitmapAsync` → `RecognizeAsync`.
- **Salida:** por palabra `{t, x, y, w, h}` (enteros); por línea `{texto, palabras}`; por imagen `{ruta, lineas, error}`. Va en `ConvertTo-Json -Depth 6 -Compress`, en UTF-8 sin BOM.
- **Limpieza:** `Dispose` del bitmap y del flujo en cada imagen (un ARCH E son cientos de MB) y `[GC]::Collect()` tras cada pedido.
- **Modo servidor:** lee el número N de stdin, termina con «FIN» o EOF y, ante un error, escribe un JSON con `error`.

**Idiomas:** «es-MX» por defecto (`config["ocr_idioma"]`). Si el idioma no está instalado, usa los idiomas del perfil. **No consta** otro idioma en el código.

#### `rvp\orientacion.py`: orientación de hojas leídas con OCR

**Responsabilidad.** Detecta si el dibujo viene girado 0°, 90°, 180° o 270° (sentido horario). Para eso lee con el OCR muestras de la hoja en las 4 orientaciones. Luego gira la hoja completa: imagen, medidas, textos, líneas y círculos.

**Dependencias:** `cv2`, `numpy` e internas `imagenes`, `ocr` y `ortografia.calidad`.

**Constantes.**
- `GIROS` = (0, 90, 180, 270).
- `ALTO_LETRA` = 30 px. Comentario: lee bien de 20 a 40 px y casi nada por debajo de 12.
- `LADO_RECORTE` = 760 px, unas 25 letras.
- `RECORTES` = 9.
- `HUECO` = 50 px entre recortes.
- `VENTAJA` = 1.5 y `MINIMO` = 25.0.
- `ANALISIS_MAXIMO` = 5000 px.

**Algoritmo de `detectar(fuentes, idioma)`.**
1. Si la imagen supera 5000 px, se analiza una copia reducida.
2. `letras()`:
   - Otsu inverso y componentes conexas con conectividad 8;
   - lado entre `max(4, 0.6·px_mm)` y `10·px_mm`;
   - lado corto ≥ 0.2 × el lado;
   - área entre 0.12 y 0.75 de su caja.
3. `alto_letra`: la mediana; hacen falta ≥ 40 componentes. Si no hay suficientes, la hoja queda como está.
4. `zoom = clamp(30·f/h, 0.5, 8.0)`.
5. `regiones()`: cuadrícula de lado `760·f/zoom`; se toman hasta 9 celdas con ≥ 8 letras cada una.
6. Recortes de 760 × 760 px compuestos en una cuadrícula de `ceil(sqrt(n))` columnas con 50 px de hueco, una vez por cada giro.
7. Una sola llamada `ocr.reconocer(..., tiempo_espera=max(600, 10·n))` para todas las hojas.
8. Puntaje = `calidad` de cada orientación.
9. `elegir`: se gira solo si el mejor giro ≠ 0 y su puntaje es ≥ 1.5·puntaje(0°) + 25. Si alguna orientación falló, la hoja queda en 0°.

**Salida:** `[(giro, alto de letra en px o None, {giro: puntaje})]`.

**Geometría.**
- `girar(img, giro)`: `cv2.rotate`.
- `punto`:
  - 90: (1 − y, x);
  - 180: (1 − x, 1 − y);
  - 270: (y, 1 − x).
- `rotacion_texto` = `(rot − giro) % 360`.
- `circulos`: con 90° o 270°, el radio (que es una fracción del ancho) se multiplica por ancho/alto.
- `girar_hoja`: intercambia las medidas y gira textos, líneas, círculos y `lectura["imagenes"]`.

**`alto_letra_imagen`:** documento.py lo usa para calcular los ppp del OCR.

#### `rvp\imagenes.py`

**Responsabilidad:** lectura y escritura de imágenes con rutas Unicode, y limpieza de la imagen antes del OCR.
- `leer` y `guardar` usan `np.fromfile` + `cv2.imdecode` y `cv2.imencode` + `tofile`, porque así funcionan las rutas con acentos.
- **`solo_texto(gris, px_mm, maximo_mm=20.0, largo_mm=8.0, lineas=True)`:**
  1. Otsu inverso y componentes conexas con conectividad 8.
  2. Conserva las manchas con máx(w, h) ≤ 20 mm: letras, números y círculos chicos.
  3. Si `lineas=True`, conserva además las rectas horizontales y verticales de ≥ `max(15, 8 mm en px)`. Usa una apertura morfológica con rectángulos (largo, 1) y (1, largo).
  4. Dilata la máscara 3 × 3 y pinta de blanco todo lo demás.

  Según el docstring, una vista isométrica hace que el OCR lea inclinado. La función solo sirve con imágenes nítidas, no con escaneos.

#### `rvp\fuentes.py`

**Responsabilidad:** fuentes con las que inventor.py dibuja el PDF, traducción de la fuente AIGDT a Unicode y orden de glifos Mac para decodificar U+FFFD.

- **`CARPETA_FUENTES`:** `%WINDIR%\Fonts`.
- **`ARCHIVOS`:**
  - arial → arial/arialbd;
  - tahoma → tahoma/tahomabd;
  - times new roman → times/timesbd;
  - calibri → calibri/calibrib;
  - isocpeur → isocpeur.ttf.
- **`AIGDT_UNICODE`:**
  - a ∠, b ⊥, c ⏥, d ⌓, e ○, f ∥, g ⌭, h ↗, i ⌯, j ⌖;
  - k ⌒, l Ⓛ, m Ⓜ, n ⌀, o □, p Ⓟ, q ℄, r ◎, s Ⓢ, t ⌰;
  - u ⏤, v ⌴, w ⌵, x ↧, y ⌲, z ⌳, ` ±, ^ ⌒.
- **`ORDEN_MAC`:** orden estándar de 258 glifos (tabla «post»). Comentario: glifo = ASCII − 29; 131 = «°»; 147 = «±». `glifo_mac(gid)` devuelve el código o `None`.
- **`ruta_aigdt()`:**
  1. Genera una sola vez `%LOCALAPPDATA%\RevisionPlanos\fuentes\AIGDT_unicode.ttf` a partir de `AIGDT___.TTF`, con fontTools.
  2. La fuente de símbolos usa cmap (3, 0) en U+F0xx: se resta 0xF000.
  3. Cada letra se asigna a su símbolo Unicode y el resto de ASCII < 0x80 se conserva.
  4. El cmap se escribe en formato 4, o 12 si hace falta.
  - Sin AIGDT usa `seguisym.ttf`. La aplicación no redistribuye AIGDT.
- **`archivo_fuente(nombre, negrita)`:** si la fuente no está, devuelve Arial.

#### `rvp\detector.py` + `rvp\recursos\detector\`: detector ONNX de símbolos

**Archivos de `recursos\detector\`:**
- `clases.json` (3188 B);
- `simbolos.onnx` (3 446 399 B). Su SHA-256 `1d9ecd7a860ea3baffede2abdf82f3d52c7a65d9269a3e6c3f9f1ea0b8a3892d` coincide con el de `clases.json`; lo verifiqué con Get-FileHash.

**Responsabilidad.** Es una red neuronal propia de detección por centros, con salida cada 4 px. Según el docstring, se entrenó con 30 planos de una serie de la organización (etiquetas tomadas de los objetos del .idw) y con símbolos sintéticos; remite a `entrenamiento/LEEME.md`. Se ejecuta con OpenCV DNN, sin PyTorch ni servicios externos. Las detecciones son «Inferencia»: ubican símbolos, no leen ni miden cotas.

**Carga.**
- `cv2.dnn.readNetFromONNX(np.fromfile(ruta, np.uint8))`: se lee como bytes porque, según el comentario, con la ruta falla si la carpeta tiene acentos.
- La red es un singleton protegido con `threading.Lock`.
- `disponible()` exige que existan el .onnx y `clases.json`. `info()` carga `clases.json` en caché.

**Constantes:** `STRIDE` = 4; `MOSAICO` = 1536 (múltiplo de 32); `SOLAPE` = 320 (más que una soldadura de unos 45 mm a 6 px/mm); `PARES_EXCLUYENTES` = [("proyeccion_tercer", "proyeccion_primer")].

**Preprocesado (`detectar_gris`).**
1. Escala `f = px_mm_red/px_mm`, con `px_mm_red` = 6.0 de `clases.json`.
   - Si |f − 1| > 0.03 se reescala (INTER_AREA al reducir, INTER_LINEAR al ampliar), con un mínimo de 32 px.
   - Si no, f = 1.
2. `tinta = (255 − gris)/255` en float32: la tinta vale 1.
3. Mosaicos de 1536 px con paso 1536 − 320 = 1216. Con `fijo=True` cada mosaico se rellena con ceros hasta 1536 × 1536, porque la entrada del ONNX es fija.
4. Entrada `[1, 1, 1536, 1536]` y salida `[1, C+4, H/4, W/4]`.
5. Solo se conservan los centros del núcleo del mosaico: margen de 160 px en los bordes interiores.
6. Las cajas se devuelven a px de la imagen original dividiendo por f.

**Decodificación (`decodificar(salida, clases, umbrales, k=200)`).**
- Canales:
  - 0 a C−1: mapas de calor;
  - C y C+1: log del tamaño (w, h) en unidades de stride;
  - C+2 y C+3: desplazamiento (dx, dy).
- Picos: `m >= dilate(m, 3×3)` y `m >= umbral[c]`; como máximo 200 por clase, los de mayor puntaje.
- `cx = (x + dx)·4`, `cy = (y + dy)·4`, `w = exp(min(8, tam_w))·4` y `h = exp(min(8, tam_h))·4`.

**NMS (`suprimir(iou=0.5, contenida=0.7)`).**
- Ordena por puntaje y suprime dentro de cada clase. Tercer y primer ángulo forman un solo grupo.
- Descarta si el IoU es ≥ 0.5 o si la caja menor queda contenida en ≥ 0.7.

**`detectar(gris, px_mm, umbral_minimo=None, candidatos=None)`.**
- Umbral de cada clase = `max(umbral_minimo or 0, umbrales[c] or 0.3)`.
- Con `candidatos` ({clase: umbral}) se baja el umbral. Las detecciones por debajo del umbral del modelo salen marcadas `debil=True`. simbolos.py lo usa solo con `{"soldadura": 0.05}` en escaneos (ver D2).
- Salida: `[{clase, confianza (3 decimales), caja_px, debil}]`.

**`clases.json`** (transcrito):
- `"version"`: «detector de símbolos 2026-10-30».
- `"clases"`: globo, marco_gdt, simbolo_dato, soldadura, proyeccion_tercer, proyeccion_primer.
- `"px_mm"`: 6.0; `"mosaico"`: 1536; `"solape"`: 320.
- `"umbrales"`: globo 0.4, marco_gdt 0.4, simbolo_dato 0.55, soldadura 0.32, proyeccion_tercer 0.35, proyeccion_primer 0.5.
- `"entrenamiento"`: la serie de planos de entrenamiento sin 6 hojas apartadas para validación (los números están en «Datos internos»).
- `"modelo"`: «validado».
- `"validacion.nota"`: «Métricas del modelo entrenado sin esas hojas, medidas con OpenCV sobre las hojas degradadas como un escaneo a 6 px/mm y sobre recortes con símbolos sintéticos. Proyección y soldadura solo tienen validación sintética. No hay escaneos reales de la [organización] para validar.»
- Métricas **sobre hojas** (verdad / AP50 / aciertos / falsas / omitidos / precisión / sensibilidad):

  | Clase | Verdad | AP50 | Aciertos | Falsas | Omitidos | Precisión | Sensibilidad |
  |---|---|---|---|---|---|---|---|
  | globo | 102 | 0.999 | 101 | 1 | 1 | 0.99 | 0.99 |
  | marco_gdt | 13 | 0.994 | 12 | 1 | 1 | 0.923 | 0.923 |
  | simbolo_dato | 9 | 1.0 | 9 | 1 | 0 | 0.9 | 1.0 |
  | soldadura | 0 | 0.0 | 0 | 0 | 0 | 0.0 | null |
  | proyeccion_tercer | 0 | 0.0 | 0 | 0 | 0 | 0.0 | null |
  | proyeccion_primer | 0 | 0.0 | 0 | 0 | 0 | 0.0 | null |

- Métricas **sintéticas:**

  | Clase | Verdad | AP50 | Aciertos | Falsas | Omitidos | Precisión | Sensibilidad |
  |---|---|---|---|---|---|---|---|
  | globo | 281 | 0.897 | 250 | 19 | 31 | 0.929 | 0.89 |
  | marco_gdt | 194 | 0.893 | 175 | 11 | 19 | 0.941 | 0.902 |
  | simbolo_dato | 195 | 0.908 | 177 | 3 | 18 | 0.983 | 0.908 |
  | soldadura | 162 | 0.871 | 73 | 3 | 89 | 0.961 | 0.451 |
  | proyeccion_tercer | 124 | 0.909 | 119 | 0 | 5 | 1.0 | 0.96 |
  | proyeccion_primer | 117 | 0.996 | 116 | 1 | 1 | 0.991 | 0.991 |

- `"sha256"`: el hash citado arriba.

**Uso:** solo desde `simbolos.detecciones()`, que guarda el resultado en `hoja.detecciones`. Se activa con `config["detector_simbolos"]`, True por defecto. Ver D2.

#### `rvp\idw\__init__.py` + `idw\inventorloader\` + `idw\shims\`: lector .idw vendorizado

**Responsabilidad.** Lee archivos .idw (contenedor OLE) sin FreeCAD, con una copia sin modificar de **InventorLoader**.

- **Función pública:** `leer_segmentos(ruta_idw)` → `{segmento: {indice(str): {'t': tipo, 'p': props, 'size': n, 'rest': hex}}}`.
- Según el docstring, devuelve lo mismo que escribía en JSON `conversor_idw/fc_idw_dump.py`.
- Excepción: `ErrorLecturaIdw`.

**Funcionamiento.**
1. **Carpeta de InventorLoader:** `rvp\idw\inventorloader`; con PyInstaller, `<_MEIPASS>/rvp/idw/inventorloader`. Se añade al final de `sys.path`.
2. **Shims en `sys.modules`**, solo si el nombre no está ya cargado:
   - quedan registrados: FreeCAD, FreeCADGui, Part, Draft, Sketcher, Mesh, ImportGui, importerFreeCAD y PySide (QtCore, QtGui);
   - `xlrd` y `xlutils` solo durante la importación, para no tapar los paquetes reales.
3. **Importa 30 módulos** (`_MODULOS_IL`): importerConstants … Import_IPT. Comprueba que cada uno viene de esa carpeta.
4. **Parches en tiempo de ejecución** (ninguno toca los archivos):
   - `writeThumbnail` no hace nada;
   - `chooseImportStrategy` → `setStrategy(2)`, sin diálogo Qt;
   - `ReadWorkbook` y `ReadOle10Native` no hacen nada;
   - `importerReader.codecs.open` devuelve un escritor nulo (`_EscritorNulo`): los volcados .log se evalúan en UTF-8 estricto, por sus efectos secundarios, pero no se escriben;
   - `traceback.format_exc` se sustituye por `_TracebackLigero`, que devuelve «(traza omitida)». Según el docstring, formatear esas trazas era el 30 % del tiempo.
5. **Estado global.** Toma una instantánea de lo que pueden cambiar las lecturas: globales de módulo, copias profundas de dict/list/set, Vector, Matrix y atributos de clase (`SegmentReader.HandleBlock` añade `Read_XXXX = Read_Dummy`). La restaura antes y después de cada archivo; ORIGEN.txt cifra el costo en unos 5 ms. Las lecturas se serializan con un `threading.Lock`.
6. **Lectura:**
   1. `utils._inventor_file = ruta` y `_dump_folder` = carpeta temporal `rvp_idw_`.
   2. `olefile.OleFileIO(ruta)`. Si falla: «No es un archivo OLE de Inventor».
   3. `Import_IPT.read(ole)`.
   4. Serializa `getModel().RSeMetaData` con profundidad máxima 6. Vector → [x, y, z]; NodeRef → {'ref'}; Transformation → {'mat'}; NaN → NaN de `json.decoder`.
   5. Si la lectura falla a medias, se conserva lo leído y queda un aviso en el log. Si no se leyó nada, lanza `ErrorLecturaIdw`.

**`inventorloader\ORIGEN.txt`.**
- InventorLoader versión 1.5.1 (package.xml del 2024-12-12), commit `e94bdf5e29052a0dc7ce6fdf755e956ae507caec` del 2024-12-17, copiado el 2026-10-29.
- 30 archivos .py más `colors.json` y `LICENSE`, «idénticos byte a byte».
- **No copiados:** importerFreeCAD.py (lo sustituye el shim), los ViewProviders y Workbench, importerDXF, Resources y otros.
- **Licencia:** `LICENSE` es GPL-2.0; package.xml declara LGPL-3.0-or-later. ORIGEN.txt asume GPL-2.0, la más restrictiva, y recomienda que el responsable valore cómo afecta a la licencia de la aplicación completa.
- **Verificación:** se leyeron los 31 planos de prueba en orden directo e inverso y con varios hilos; los resultados fueron idénticos a los de FreeCAD.
- **Empaquetado:** PyInstaller 6.22.3 con `--onefile`, con la carpeta como datos (`--add-data`).
- **Para actualizar:** `py -3.12 -I pruebas\probar_idw.py`.

**`shims\`.**
- `FreeCAD.py` (40 KB) implementa Vector, Vector2d, Matrix, Rotation, Placement, BoundBox, Console, ParamGet y ConfigGet. Las fórmulas siguen el C++ de FreeCAD (Vector3D.cpp, Matrix.cpp, Rotation.cpp, Placement.cpp) para dar los mismos resultados.
- `_faltante.py` crea marcadores que lanzan `NotImplementedError` (`__getattr__` de módulo, PEP 562). Los usan Part, Draft, Sketcher, Mesh, ImportGui y FreeCADGui (unos 300 B cada uno).
- `importerFreeCAD.py` define `FreeCADImporter` y `createGroup` como marcadores.
- Subcarpetas `PySide\` (QtCore, QtGui), `xlrd\` (book) y `xlutils\` (copy).

#### `rvp\estructura.py`: celdas desde las líneas de una hoja vectorial

**Responsabilidad.** En hojas de PDF vectorial o .idw, saca de `hoja.lineas` las celdas cerradas (cajetín, tablas de revisiones y de partes) con el mismo criterio que se usa en los escaneos (`relectura.celdas_imagen`). Descarta las celdas de la franja de zonas.

- **Constantes:** `PX_MM` = 4.0 (resolución de la máscara, suficiente para separar celdas de 2.5 mm). `ALTO_MAXIMO_GRANDE` = 150 mm (el título de un cajetín ANSI E puede pasar de 40 mm).
- **`_mascara`:** dibuja con 1 px solo las rectas horizontales y verticales: lado menor ≤ 0.3 mm y lado mayor ≥ 2.0 mm.
- **`celdas_vectoriales(hoja)`:**
  - celdas = `relectura.celdas_imagen(mascara, 4.0, área)`;
  - quita las que caen fuera del marco interior (`_fuera_del_margen` con `marco.marco_lineas(hoja)[0]`);
  - forma bloques con `relectura.bloques(px, 4.0)`.
  - Devuelve `([celdas normalizadas], [bloques])`.
- **`celdas_grandes(hoja)`:** solo en hojas vectoriales. Busca el recuadro del título del cajetín.
  - Dilata 3 × 3 y busca componentes del fondo que no toquen el borde.
  - Condiciones: 40 mm < h ≤ 150 mm, w ≥ 2.5 mm, w·h ≤ 8 % de la hoja y relleno ≥ 0.80.
  - No se guardan en `hoja.celdas`.
- **`completar(hoja)`:** llena `hoja.celdas` y `hoja.bloques` si la hoja es vectorial y aún no los tiene. Lo llama `reglas_dm.preparar_hoja`.

#### `rvp\zonas.py`: fachada de la estructura (desde 2.4, según el README)

**Responsabilidad.** Reexporta, con los nombres de siempre:
- de acotado: COTA, ESCALA_ANTES, NOTA_ABAJO, PARTE_COTA, TIPICO y cotas;
- de base_texto: NUM, SIN_ESCALA y otras utilidades;
- `globos`;
- de notas: ENCABEZADO_NOTAS, ISO2768, PALABRAS_NUM, notas y tolerancias;
- de tablas: CLAVE_FILA, COLUMNAS, PRIORIDAD_CLAVE, clave_columna y tablas;
- de vistas: ESCALA_ILEGIBLE, ETIQUETA_VISTA y vistas.

**`analizar(hoja)`:** se ejecuta en este orden porque cada paso usa el anterior:
1. `hoja.tablas = tablas(hoja)`
2. `hoja.notas = notas(hoja)`
3. `hoja.tolerancias = tolerancias(hoja)`
4. `hoja.vistas = vistas(hoja)`
5. `hoja.cotas = cotas(hoja)`
6. `hoja.globos = globos(hoja)`

#### `rvp\base_texto.py`: utilidades de texto posicionado

- **`NUM`** = `(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)`.
- **`_alto(t)`** = `max(1e-4, y1 − y0)`, normalizado.
- **`agrupar_filas(textos, factor=0.6)`:** misma fila si |Δcy| ≤ 0.6·mín(alto); ordena por x.
- **`horizontal(t)`:** rotación a menos de 3° de 0.
- **`renglones_texto`:** une los textos de una fila salvo hueco > 1.5·máx alto. **`_unir`** crea el `Texto` unido.
- **`valor_escala(texto)`:**
  - FULL, FULLSIZE, NATURAL, 1:1 o 1/1 → 1.0;
  - HALF → 0.5;
  - `(\d+(\.\d+)?)[:/](\d+(\.\d+)?)` → a/b.
- **`SIN_ESCALA`** = `\b(NOT\s+TO\s+SCALE|N\.?T\.?S\.?|SIN\s+ESCALA|S/E|NONE|NO\s+SCALE)\b`.
- **`bloque_bajo(hoja, cabecera, maximo_hueco=2.4)`:**
  - En un .idw (grupo «SM…»): los textos del mismo objeto.
  - En los demás: textos debajo con x0 en [x0 − 2h, x0 + 25h]. Se corta cuando el hueco entre filas es > (2.4, o 3.6 bajo la cabecera) × máx(h).
- **`altura_tipica`:** la mediana. **`fraccion`:** «9 7/16», «1/2» o «2.500» → Fraction o float.

#### `rvp\modelos.py` (estructuras) y `rvp\modelo_plano.py` (persistencia)

**`Texto`** (dataclass):
- `texto: str`, `caja: tuple`, `altura_mm: float = 0.0`
- `origen: str = "pdf"` (pdf | ocr | dxf | idw)
- `norm: str = ""`, `fuente: str = ""`
- `rotacion: float = 0.0` (grados, antihorario)
- `grupo: str = ""` (objeto de origen, p. ej. «SM20»)
- `vista: str = ""`, `fuera: bool = False`
- `palabras: list`: `[(texto, caja)]` del OCR de contraste
- Propiedades: `cx`, `cy` y `alto`.
- Caja = (x0, y0, x1, y1) en fracciones de 0 a 1, con y hacia abajo.

**`Hoja`:**
- **Básicos:** `numero`, `ancho_mm`, `alto_mm`, `imagen`, `ancho_px`, `alto_px`, `textos`, `texto_vectorial`, `rotulo`, `rotulo_confianza`, `marco`, `datos_rotulo`, `revisiones` y `espacio_revisiones`.
- **Del modelo:**
  - `vistas`: `[{nombre, tipo, escala, escala_texto, etiqueta, caja, origen}]`;
  - `anotaciones`: `[{id, tipo, textos, caja, origen}]`;
  - `lineas`: `[(x0, y0, x1, y1, cat, grupo)]`;
  - `circulos`: `[(cx, cy, r/ancho, cat, grupo)]`;
  - `tablas`, `notas`, `tolerancias`, `simbolos`, `cotas` y `globos`.
- **De la lectura de escaneos:** `imagen_ocr`, `capa_ocr` («usada»/«descartada»), `celdas`, `bloques` y `lectura` (dict).
- **Otros:**
  - `detecciones`: caché del detector, que no se guarda;
  - `partes`;
  - `ocr_contraste`: lista de `Texto`.

**`Documento`:** `ruta`, `nombre`, `tipo` (pdf | imagen | dxf | idw), `hojas`, `capas`, `info_dxf`, `advertencias`, `fuentes` y `pdf_generado`.

**Claves de `hoja.lectura` que escribe la lectura:**
- `fuente_ocr`: escaneo, trazos, imagen, capa o mixta;
- `dpi_ocr`;
- `orientacion` y `orientacion_puntajes`;
- `imagenes` e `imagenes_pdf`;
- `ocr_contraste`: `{ppp, segundos, acuerdo, sin_capa, sin_capa_ejemplos, complemento}`;
- de relectura.py: `celdas`, `bloques`, `celdas_releidas`, `cortos_leidos`, `globos_leidos`, `margen_leidos`, `sin_leer_leidos`, `notas_cota_leidas`, `recortes`, `textos_girados` y `textos_ampliados`;
- de marco.py: `zonas_trazos` y `zonas_imagen`.

**`modelo_plano.py`** (`VERSION = 2`): guarda `modelo.json` en la carpeta del análisis.
- `a_json`: redondea a 5 decimales, pasa NaN a None y convierte los tipos de numpy, las tuplas y los conjuntos.
- `a_dict(doc, extra)` → `{version, nombre, tipo, fuentes, hojas:[…]}`. Por hoja:
  - `numero`, `ancho_mm`, `alto_mm`, `imagen` (solo el nombre del archivo), `texto_vectorial` y `rotulo`;
  - `textos` como `[texto, caja, altura, fuente, grupo, vista, fuera, origen, giro]`; los dos últimos campos existen desde la versión 2;
  - `vistas` sin `poligono`, más `pieza` (`partes.pieza_de_vista`) y `escala_equivalente`;
  - `cotas`, `tablas`, `notas`, `tolerancias`, `datos_rotulo`, `revisiones` (de `partes.revisiones`, sin la caja), `simbolos`, `globos`, `marco`, `capa_ocr`, `lectura` y `partes`.
- `motor.py` añade `extra`: `tipo_plano`, `zonas`, `unidades`, `orientacion` y `cajetin` (cada campo con su valor, valores, etiqueta, origen, como, firma, sin_etiqueta y caja).
- `cargar(carpeta)` devuelve `None` si no existe el archivo o hay un error.

#### `rvp\extraccion.py`: campos del rótulo, rótulos bilingües y bloque de revisiones de la v1

Es el diccionario de rótulos que usa `cajetin.py` (ver D6). Por eso lo documento aquí: en él están los **rótulos bilingües de 2.7.4**.

**Patrones base.**
- `PATRON_FECHA` = `fechas.PATRON`.
- `PATRON_PERSONA` = `[A-Z]{2,}|(?:[A-Z]\.\s?){2,}`.
- `PULGADAS` = `(?:\"|”|''|’’|′′)` y `PIES` = `(?:'|’|′)`.

**`CAMPOS`** (rótulos sobre `norm`, es decir, sin tildes y en mayúsculas):

| Campo | Rótulos | Valor |
|---|---|---|
| `numero_plano` | `\bPLANO\s*(N\s*O\|NUMERO\|NUM\|#)`, `\b(N\s*O\|NUMERO)\.?\s*(DE\s+)?(PLANO\|DIBUJO)\b`, `\bDWG\.?\s*(NO\|#)`, `\bDRAWING\s+(NO\|NUMBER)\b`, `^PLANO\s*:?$`, `\bDIBUJO\s+(N\s*O\|NUMERO\|NUM)` | `(?=[A-Z0-9\-_./]*\d)[A-Z0-9][A-Z0-9\-_./]{2,}` |
| `titulo` (valor completo) | `\bTITULO\b`, `\bTITLE\b`, `\bNOMBRE DEL PLANO\b`, `^CONTENIDO\s*:?$` | `[A-Z0-9][^\n]{3,}` |
| `escala` | `\bESCALA\b`, `\bSCALE\b` | `n"=n'(-n")` en pulgadas, `n[:/]n`, `S/E`, SIN ESCALA, NTS, INDICADA, SE INDICA, COMO SE MUESTRA, VARIAS, AS SHOWN, AS NOTED, NOT TO SCALE, FULL SIZE, HALF, N/A, NONE |
| `fecha` | `\bFECHA\b`, `\bDATE\b`, `^ISSUED\s*:?$`, `^(EMITIDO\|EMISION)\s*:?$` | `PATRON_FECHA` |
| `revision` | `^(N\s*O\.?\s*)?(DE\s+)?REV(\.\|ISION)?\s*(N\s*O\.?)?\s*:?$`, `\bREV(\.\|ISION)?\s*(N\s*O\|#)?\s*:`, `^REVISION\s+(N\s*O\|ACTUAL\|VIGENTE)` | `^[A-Z0-9]{1,3}$`; en el mismo renglón, `^[A-Z0-9]{1,3}\b` |
| `disenado` | `\bDISENAD[OA]\b`, `^DIS\.?\s*:?$`, `^DIS\.\s*:`, `\bDESIGNED\b`, `^DISENA[A-Z]{0,2}\s*:?$`, `^AUTHOR\s*:?$`, `^AUTOR\s*:?$`, **`^DISENO\s*:`** (comentario: «DISEÑÓ:»; el cargo «DISEÑO DE MÁQUINAS» no) | `PATRON_PERSONA` |
| `dibujado` | `\bDIBUJAD[OA]\b`, `\bDIBUJO\s*:`, `\bDIBUJO\s*$`, `\bDRAWN\b`, `^DIB\.?\s*:?$`, `^DIB\.\s*:`, `^DRN\.?(\s*BY)?\s*:?$`, `^DRAFTED(\s+BY)?\s*:?$`, **`^ELABOR(ADO\|O)(\s+POR)?\s*:?$`**, **`^PREPARED(\s+BY)?\s*:?$`** (comentario: «ELABORÓ», «PREPARED BY») | `PATRON_PERSONA` |
| `verificado` | `\bVERIFICAD[OA]\b`, `^VERIF\.?\s*:?$`, `^VERIF\.\s*:`, `\bCHECKED\b`, `^VERIFIC[A-Z]{0,3}\s*:?$`, `^CHK['’]?D?\.?(\s*BY)?\s*:?$` | `PATRON_PERSONA` |
| `revisado` | `\bREVISAD[OA]\b`, `\bREVISO\b`, `\bREVIEWED\b`, `\bREV\.?\s*POR\b` | `PATRON_PERSONA` |
| `presentado` | `\bPRESENTAD[OA]\b`, `\bSUBMITTED\b`, `^PRESENT[A-Z]{0,3}\s*:?$` | `PATRON_PERSONA` |
| `aprobado` | `\bAPROBAD[OA]\b`, `\bAPROBO\b`, `\bAPPROVED\b`, `\bAPROB\.?\s*POR\b`, `^APROBA\w{0,2}\s*:?$`, `^APP(R\|['’]?D)\.?(\s*BY)?\s*:?$` | `PATRON_PERSONA` |
| `tamano` | `\bTAMANO\b`, `^SIZE\s*:?$`, `\bSHEET SIZE\b`, `^FORMATO\s*:?$` | `\b(A[0-4]\|ARCH\s*[A-E]\|ANSI\s*[A-E]\|[A-E]\|B2\|CARTA\|TABLOIDE\|LETTER\|TABLOID)\b` |
| `proyecto` | `^PROYECTO\s*:?$`, `\bPROYECTO\s*:`, `^PROJECT(\s+(NAME\|TITLE))?\s*:?$`, `\bPROJECT(\s+(NAME\|TITLE))?\s*:`, `\bNOMBRE DEL PROYECTO\b` | `[A-Z0-9][^\n]{3,}` |
| `hoja` | `\bH\s?OJA\b`, `\bSHEET\b`, `\bLAMINA\b` | `\b\d+\s*(DE\|/\|OF)\s*\d+\b\|^\d+$` |

Los campos de persona (disenado, dibujado, verificado, revisado, presentado y aprobado) toman el valor completo.

**`TODAS_ETIQUETAS`** = todos los rótulos anteriores más `\bDESCRIPCION\b`, `\bDISENAD`, `\bCONTRATO\b`, `\bSELLO\b`, `\bFIRMA\b` y `\bNOTAS?\b`.

**`es_etiqueta`:** el texto es solo un rótulo si, quitado el patrón, quedan ≤ 2 caracteres.

**`valor_cercano(etq, …)`** (px; `h = max(4, alto del rótulo)`). Distancia según la posición del candidato:
- en la misma celda (`celda_de_texto`: celda con área > 1.5 × el texto y < 3 % de la hoja) y por debajo de `ey0 − 0.5h`: `0.1·(|dy| + |dx|)`;
- en la misma fila (traslape ≥ 0.4), a la derecha, hasta 14h: el hueco;
- debajo, hasta 3.5h, con traslape en x o |Δx0| ≤ 3h: `1.5·dy + 0.2·|dx| + h`.

**`extraer_campo`.**
- Zona = el rótulo ampliado 0.01.
- Los rótulos se ordenan por −(cx + cy): primero la esquina inferior derecha.
- Busca el valor en el mismo texto y descarta «POR», «DE» y «NO».
- Si no hay valor, devuelve solo el rótulo con valor vacío.

**`bloque_revisiones`** (lector v1, que usa `criterios.preparar_hoja`).
- Encabezado REV con DESCRIPCION, DESCRIPTION o DETALLE en la misma fila (0.3), hasta 60h.
- Columna = ±0.8 del ancho del encabezado.
- Revisiones `[A-Z0-9]{1,3}` a ≤ 30h.
- Las filas se encadenan si están a ≤ 4.5h, o si `_filas_contiguas`: solape ≥ 0.6 y hueco ≤ máx(h, 3 mm), con 6 px/mm por omisión.
- En cada fila: la primera fecha y, como descripción, el texto más largo de más de 3 caracteres, hasta x1(desc) + 40h.

**`revision_en_nombre`:** `(?:^|[_\-\s.])R(?:EV)?[_\-.\s]?([A-Z0-9]{1,2})(?=[_\-\s.(]|$)`.

**Sello, cargos y pesos (2.7.4).** No están en cajetin.py ni en extraccion.py, sino en `reglas_dm.py` y `referencia.py`. `motor.datos_hoja` los guarda por hoja como `sello`, `cargos` y `pesos`.
- **`reglas_dm.bloque_sello(hoja)`:** busca renglones que cumplan `SELLO_RENGLON = \b(LICENCIA\s+N|LIC\.\s*N|IDONEIDAD|JUNTA\s+TECNICA|J\.\s?T\.\s?I\.\s?A\.?|LEY\s+15\b|LICENSE\s+N)`.
  - **Base:** el renglón de licencia (`LICEN|LIC\.`).
  - **Grupo:** |Δcy| ≤ 0.1.
  - **Encima:** renglones a ≤ 2.5 altos, de ≤ 5 palabras (nombre y profesión).
  - **Debajo:** hasta 0.08, el «FIRMA» o «SIGNATURE» (SequenceMatcher ≥ 0.65, ≤ 2 palabras), o si no, el renglón de la ley o la junta.
  - **Devuelve** `{caja, licencia, firma, texto}`.
  - **`firma_en_sello`:** hay firma si la densidad de tinta entre la licencia y «FIRMA» es > 0.004, sin contar los textos.
- **`reglas_dm.cargos_de_firmas(hoja)`:** para revisado, presentado y aprobado, junta hasta 3 renglones bajo la casilla, en su columna.
  - **Límite derecho:** la casilla vecina en la misma fila (centro a < 2 altos), o el borde del rótulo.
  - **Se detiene** con un hueco > 0.8·alto, con otro rótulo (`TODAS_ETIQUETAS`) o con una fecha `\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}`.
- **`reglas_dm.pesos_escritos(hoja)`:** aplica `referencia.PESO = \b(PESO(?:\s+(?:ESTIMADO|APROXIMADO|APROX\.?))?|(?:ESTIMATED\s+|APPROX\.?\s+)?WEIGHT)\s*:?\s*(\d[\d.,]*\s*(?:LBS?|KG|KGS|TON|T)\b\.?)` (re.I) sobre los renglones y quita los repetidos.

#### `rvp\dxf.py` (lo que usa la lectura)

Ver `_cargar_dxf` en A1.

- **`ENTIDADES_DIBUJO`:** LINE, LWPOLYLINE, POLYLINE, CIRCLE, ARC, TEXT, MTEXT, INSERT, ELLIPSE, SPLINE, HATCH, DIMENSION, SOLID, POINT, LEADER, MLEADER y ATTDEF.
- **`primitivas(datos, profundidad=4)`:**
  - de cada TEXT, MTEXT y ATTRIB toma el texto con su alto real (grupo 40, 2.5 por omisión);
  - una polilínea cerrada se marca con el bit 1 del grupo 70.
- **`renderizar(prims, ruta, lado_max=4000)`:**
  - sin primitivas, crea un lienzo de 1100 × 800;
  - el alto del texto es `max(6, alto·escala)` px y la escala de fuente, `alto/22`.

---


#### `relectura.py`, `contraste.py` e `inventor.py`

##### `rvp\relectura.py` (1245 líneas): segunda lectura de hojas escaneadas

**Responsabilidad.** Es la segunda lectura OCR de las hojas sin texto vectorial y de las «mixtas».
1. Saca de la imagen las líneas, las celdas y los bloques: tablas y cajetín.
2. Relee:
   - cada bloque, sin las líneas y ampliado;
   - los textos cortos: celdas, globos, rótulos del margen, restos y notas de cota, en filas y en mosaicos con palabra guía;
   - la hoja girada 90° a cada lado, para las cotas verticales.
3. Mejora `hoja.textos`.

Docstring: «Todo usa el OCR integrado de Windows, sin servicios externos. La imagen solo se usa para leer texto: no se miden cotas». Corrige tres fallos del OCR de la hoja entera:
- pierde las letras que tocan líneas (p, q, g, j);
- junta en una línea las celdas vecinas;
- no lee caracteres sueltos.

**Dependencias:** `cv2`, `numpy`, `re`, `tempfile` y `pathlib`; PIL dentro de `_palabra`. Internas: `imagenes`, `ocr.reconocer`, `documento._texto`, `extraccion.TODAS_ETIQUETAS`, `ortografia.calidad` y `es_palabra`, `vision.contiene` y `union`, y `fuentes.archivo_fuente`.

**Constantes.**

| Constante | Valor |
|---|---|
| `GUIA` | «ITEM» |
| `ALTO_MOSAICO` | 36 px |
| `FILAS_MOSAICO` | 36 |
| `MAX_RECORTES` | 160 |
| `MAX_RESTOS` | 40 |
| `MAX_NOTAS` | 30 |
| `LADO_MAXIMO` | 9000 px (distinto de `ocr.LADO_MAXIMO` = 9800) |
| `PNG_RAPIDO` | compresión 1 |
| `NUMERO_GLOBO` | `\d{1,3}[A-Z]?` |
| `REFERENCIA_GLOBO` | `(?:[A-Z]{1,4}-)?\d{3,5}(?:-[A-Z0-9]{1,5}){0,3}` |
| `DIGITOS` | I, l, \|, i → 1; O, o, D → 0; S → 5; Z → 2; B → 8 |
| `GIROS_GLOBO` | ("", "cw", "ccw") |
| `ROTACION_GIRO` | {"": 0, "cw": 90, "ccw": 270} |
| `COTA_SUELTA` | `^(?:\d+X\s+)?(?:R\|⌀\|Ø)?\s*(?:\d+\s+\d+/\d+\|\d+/\d+\|\d*\.\d+\|\d+)(?:\s*°)?(?:\s*±\s*\d*\.?\d+)?$` |
| `CORTOS_CAJETIN` | `^(A[0-4]\|ARCH\s*[A-E]1?\|ANSI\s*[A-E]\|B2\|\d{1,2}\s*(?:DE\|/\|OF)\s*\d{1,2})$` (re.I) |
| `VOLTEADAS` | 6 ↔ 9 |
| `NOTA_COTA` | `\s+(\(?REF\.?\)?\|TYP\.?\|T[IÍ]P\.?\|MIN\.?\|MAX\.?\|NOM\.?)$` |
| `NOTA_SOLA` | `\(?REF\.?\)?\|TYP\.?\|T[IÍ]P\.?\|MIN\.?\|MAX\.?\|NOM\.?\|BASIC\|B[AÁ]SICA?` |
| `FRACCION_PULGADAS` | `(?:^\|[\s⌀R])\d{1,2}/(?:2\|4\|8\|16\|32\|64)\b` |
| `NUMERO_SOLO` | `((?:\d{1,2}\s?[xX]\s?)?(?:R\|⌀)?)(\d{3,5})((?:\"\|\s+(?:TYP\|REF)\.?)?)` |
| `DENOMINADORES` | 2, 4, 8, 16, 32, 64 |
| `ENTERO` | `(?:\d{1,2}\s?[xX]\s?)?(?:R\|⌀)?\d{1,3}` |
| `FRACCION` | `(\d{1,2})/(\d{1,2})(?:\"\|\s+(?:TYP\|T[IÍ]P\|REF)\.?)?` |

**Funciones públicas.**
- **`aplica(hoja)`** = `not texto_vectorial and bool(imagen_ocr or textos)`.
- **`lineas_imagen(binaria, px_mm, cajas_texto)`:**
  - largo mínimo: horizontal `max(15, 8·px_mm)`, vertical `max(15, 7·px_mm)`;
  - grosor máximo `max(3, 1.6·px_mm)` (comentario: el marco interior mide 1.4 mm en un ARCH E);
  - cierre de huecos `max(3, 0.4·px_mm)`.
  - Hace un cierre morfológico, luego una apertura, y descarta las componentes con grosor medio (área/largo) mayor que el máximo.
  - Descarta también las verticales cuyo centro cae en un texto (el «1» de 12 mm de un número de plano).
- **`marco_lineas(segmentos, ancho, alto)`:** horizontales ≥ 0.5·ancho y verticales ≥ 0.5·alto.
  - Candidatas: arriba < 0.15·alto, abajo > 0.85·alto, izquierda < 0.15·ancho y derecha > 0.85·ancho.
  - Toma la más interior de cada lado. Es otra función que la de marco.py, aunque se llame igual.
- **`celdas_imagen(mascara, px_mm, area_hoja)`:**
  - dilata 3 × 3 y toma las componentes del fondo que no tocan el borde (≤ 1 px);
  - ancho ≥ 2.5·px_mm, alto ≥ 1.8·px_mm, alto ≤ 40·px_mm y ancho ≤ 300·px_mm;
  - área ≤ 0.05 de la hoja y relleno ≥ 0.80.
- **`bloques(celdas, px_mm)`:** unión-búsqueda con tolerancia de 1.5·px_mm. Solo cuenta grupos de ≥ 2 celdas.
- **`mosaicos(recortes, alto=36)`:**
  - la guía «ITEM» se escribe en Arial de `int(alto·0.62)`;
  - hueco de alto·0.6; cada recorte se escala a `alto` y como máximo 8·alto de ancho;
  - paso `int(alto·2.2)`, margen de 60 px, ancho mínimo de 600 px y 36 filas.
- **`filas_sueltas(recortes, alto, separacion, por_fila=14, margen=60)`:** recortes de un carácter puestos en fila. Las filas cortas se repiten hasta tener al menos 6 caracteres (cada copia vota). Ancho mínimo de 400 px.
- **`paginas(limpia, gris, factor)`:** la hoja limpia, escalada por `factor` y girada cw y ccw. Si factor > 1.2, también la hoja gris ampliada sin girar, para las celdas angostas del cajetín («1 de 2», «A3»).
- **`lecturas_pagina(...)`:**
  - descarta lo que cae fuera del marco o tapa algo ya leído (±3 px), salvo los restos de lado (`_resto_de_lado`);
  - **hoja girada:** proporción alto ≥ `max(0.85, 0.42·alfanuméricos + 0.15·otros)·ancho`, o 1.3 con un solo carácter.
    - El valor sale de `_cota_ocr`.
    - Un «0» seguido solo de {0, 1, 6, 8, 9} se invierte con `VOLTEADAS` («009» → «600»); «0[1-9]…» → «⌀…».
    - Si no da cota, `_vertical_ocr`.
  - **hoja ampliada:** `_cifras_ocr` o `CORTOS_CAJETIN`.
- **`fracciones_sin_raya(textos, minimo=3)`:**
  - recupera «19132» → «19/32» si hay al menos 3 fracciones bien leídas en la hoja;
  - la lectura debe ser única: numerador impar, que no empiece en 0, menor que el denominador, y denominador en `DENOMINADORES`.
- **`unir_fracciones(textos, ancho_mm, alto_mm)`:** «17» + «1/2» → «17 1/2».
  - mismo giro (±3°), razón de altos entre 0.6 y 1.7;
  - solape vertical ≥ 0.6, hueco entre −0.3·ha y 1.0·ha; gana el hueco menor.

**Funciones privadas.**
- `_lineas_unidas(hueco_mm=1.6)`: cierra los huecos solo a lo largo de líneas largas, con k = `max(3, 1.6·px_mm)`. Sirve para los bordes punteados de un anexo escaneado.
- `_tinta_corta`: interior [2:−2], pieza mínima `max(6, (0.3·px_mm)²)`, alto de tinta entre 1.0 y 8·px_mm y ancho ≤ 6·alto.
- **`_sin_leer(maximo=3)`:**
  - celda ≥ 8 px; alto = mediana de las cajas − 4 px, que debe ser ≥ `max(6, 0.8·px_mm)`;
  - borde de 2 px; tapa lo ya leído con un margen de `max(2, 0.25·alto)`;
  - una pieza > 1.6·alto es una raya si su lado menor es ≤ `max(3, 0.2·alto)`; si no, la celda no se toca;
  - piezas: h ≥ 0.35·alto, w ≤ 1.6·alto, área ≥ 0.1·w·h; con más de 12 piezas, la celda no se toca;
  - las piezas forman palabra con solape ≥ 0.5 y hueco entre −0.2 y 0.8·alto; máximo 6 piezas y 6·alto de ancho;
  - se descarta lo pegado a un texto del mismo renglón a < 1.5·alto;
  - excluye las imágenes pegadas.
- **`_notas_de_cota`:**
  - cota de h ≥ 6 px; zona de x0 − 0.8h a x1 + 0.8h y de y1 + 0.15h a y1 + 1.9h;
  - piezas de 0.55h a 1.4h, w ≤ 1.6h, entre 2 y 6 piezas;
  - centros a ≤ 0.35h de la mediana y huecos ≤ 0.9h.
- `_tapado`: un texto cubre ≥ 0.3, o está en el mismo renglón (≥ 0.5h) a < 1.5h.
- **`_interior_globo`:**
  - semilado a = mín/2·0.72 (`None` si a < 4); máscara circular de 0.98a; giro;
  - raya del globo partido = fila a ±a/3 del centro con tinta ≥ 0.8 de la cuerda; el número va encima y la referencia desde y + 2.
- `_caja_en_hoja`: cw (x, y) → (alto − 1 − y, x); ccw (x, y) → (y, ancho − 1 − x); luego ÷ factor.
- `_cifras_ocr`: ≥ 2 cifras; «,» → «.»; C, D, O, o → 0 después de una cifra; `DIGITOS`; debe cumplir `COTA_SUELTA`.
- `_cota_ocr`: cota más `NOTA_COTA`. `_resto_de_lado`: ≤ 3 caracteres sin giro.
- `_vertical_ocr`: ≥ 4 alfanuméricos, una palabra conocida de ≥ 4 letras y `calidad` ≥ 0.8·letras.
- `_lectura_fila`: `[1lI|]+` → «4» (el «4» abierto de ISOCPEUR o Simplex); ±6 px en x, ±10 px en y.
- `_lectura_mosaico`: ±4 px en y, ±12 px en x, sin «ITEM».
- `_renglones`: |Δcy| ≤ 0.5·mín h; corta en huecos > 2.2h.
- `_tapa`: calidad < 1; otro renglón si el solape es ≤ 0.3.
- `_mayoria`: devuelve `None` si hay más de una lectura distinta y la primera tiene < 2 votos o empata.
- `_desempate_margen`: entre «6» y «8» queda «7». `_margen_coherente`: cada lado es todo cifras o todo letras (el «7» con barra de ISOCPEUR se lee «F»).
- `_umbral_tinta`: Otsu sobre [::3, ::3], acotado entre 128 y 210.
- `_marcas_division`: un rótulo es ancho si w/h ≥ 0.45 (se necesitan ≥ 2). Una marca está a medio paso: |k − round(k)| ≥ 0.35.
- **`_rotulos_margen`:**
  - tapa el interior del marco más `max(1, 0.3·px_mm)` y un borde de 2·px_mm;
  - piezas de 1.5 a 12·px_mm de alto, w ≤ 10·px_mm y área ≥ 0.08;
  - agrupa con |Δcy| < 0.3h y hueco entre −0.1h y 0.6h; máximo 60.

**Algoritmo de `mejorar(hoja, config, globos=(), marco=None)`.**
1. Imagen: `imagen_ocr` o `imagen`.
2. `px_mm = ancho / ancho_mm`, o máx/420 si no se conoce el tamaño.
3. Otsu y cajas de texto ±2 px.
4. `lineas_imagen`. Si `hoja.lineas` está vacío, se llena con estos segmentos.
5. `hoja.marco`.
6. `celdas_imagen`.
7. Las «tablas» (bloques de ≥ 6 celdas con ≥ 50 % de celdas con texto) se recortan con margen de 1·px_mm, se cierran con `_lineas_unidas` (1.6 mm) y se vuelven a buscar sus celdas.
8. Bloques e imagen `limpia` (líneas dilatadas en blanco).
9. Trabajos por bloque:
   - se omite si no tiene texto y tiene < 2 celdas de tinta corta;
   - escalas `{min(2.0, 8920/lado), min(1.0, 8920/lado)}` y borde de 40 px;
   - celdas de tinta corta → «celda»; `_sin_leer` → «resto».
10. Globos del detector en 3 giros, salvo los que ya tienen número. Si hay raya horizontal, solo el derecho.
11. Rótulos del margen.
12. Topes: recortes 160, restos `min(40, 160 − n)` y notas `min(30, 160 − n)`.
13. Recortes sueltos (ancho ≤ 1.15·alto) en `filas_sueltas` con (24; 0.8), (28; 1.0), (32; 1.0), (36; 1.5) y (40; 1.2). El comentario dice «tres tamaños», pero el código usa cinco. Los largos van a `mosaicos`.
14. Hoja completa: factor 2.0 si la mediana de alturas es < 30 px, si no 1.0, con tope 8920/lado. En una hoja de «trazos» la girada se lee con `solo_texto(lineas=False)`.
15. Guarda los PNG en la carpeta temporal `rvp_relectura_`.
16. Una sola llamada `ocr.reconocer(rutas, ocr_idioma)` con 600 s.
17. Bloques:
    - las palabras se pasan a la hoja con `origen + (coord − 40)/f`;
    - en cada celda gana la mayor `calidad`;
    - no se relee una celda con textos que no son OCR (hoja mixta);
    - no se aceptan menos separadores que en la primera lectura;
    - reemplaza si `calidad(nueva) ≥ calidad(propios) − 0.5`; «propios» = ≥ 0.7 de su ancho dentro de la celda;
    - conserva un rótulo que la nueva lectura perdió.
18. `separar`: un renglón que tocaba ≥ 2 celdas conserva el resto en las celdas no releídas.
19. Votos; `_margen_coherente`; `_desempate_margen`.
20. Globos:
    - vale la primera orientación que cumple `NUMERO_GLOBO`, aplicando `DIGITOS` si cumple `[\dIlOoi|SZB]{1,3}[A-Z]?`;
    - se añade la referencia si cumple `REFERENCIA_GLOBO`;
    - altura de letra = dimensión/px_mm·0.6.
21. Recortes según su tipo:
    - margen: `[A-Z]|\d{1,2}`;
    - resto: `[A-Z0-9][A-Z0-9./-]{0,5}`, sin tapar nada;
    - nota: `NOTA_SOLA`;
    - más de 8 caracteres → se descarta; si no hay mayoría, se descarta («mejor no inventar»);
    - altura = alto/px_mm × 1.0 (resto y nota) o 0.8.
22. `lecturas_pagina`: los textos que sobran se quitan solo si son OCR.
23. `fracciones_sin_raya` y luego `unir_fracciones`.
24. `hoja.bloques` y `hoja.lectura` (claves en A11).

**Quién la llama.** `reglas_dm.preparar_hoja`, en las líneas 205 a 208. `estructura.py` importa `bloques` y `celdas_imagen`.

##### `rvp\contraste.py` (445 líneas): lectura OCR de contraste

**Responsabilidad.** En los PDF con texto vectorial, compara cada dato leído del archivo con lo que el OCR lee impreso en su zona. El dato queda como «Coincide», «Parecido», «Difiere» o «Sin lectura».

Según el docstring, «no cambia lo leído ni crea hallazgos»: el OCR es una segunda lectura «Inferida». No se usa con escaneos, con PDF en trazos ni con .idw. A documento.py le da `acuerdo_capa` y `texto_sin_capa`.

**Dependencias:** `re`, `Counter`, `difflib.SequenceMatcher` y `documento` (`corregir_ocr`, `giro_de_lectura`, `normalizar`). Dentro de funciones: `imagenes`, `ocr`, `orientacion`, `extraccion.CAMPOS`, `ortografia.calidad`, `tempfile` y `cv2`.

**Constantes.**
- `ESTADOS`.
- `CONFUSIONES`: O, Q → 0; I, L, |, ! → 1; S → 5; Z → 2; B → 8; G → 6; los apóstrofos ' y ’ → 1 (el de los pies, en «2'-4"»).
- `MINIMO_COINCIDE` = 0.88 y `MINIMO_PARECIDO` = 0.68.
- `MAXIMO_RECORTES` = 60. Comentario: «una hoja con muchas diferencias tiene otro problema».
- `NOMBRE_PARTE`: Cajetín, Cotas, Tabla de revisiones, Vistas, Lista de partes, Otras tablas, Notas, Globos y Tolerancia general.

**Funciones.**
- **`clave`:** `normalizar`, quita ⌀Ø∅, aplica `CONFUSIONES` y deja solo `[A-Z0-9/]`.
- **`parecido(a, b)`:**
  - 1.0 si `a` está contenido en `b`;
  - si `len(b) ≤ n + 2`, el ratio de SequenceMatcher (`autojunk=False`);
  - si no, ventanas de largo n + 2 con paso `max(1, n//6)`; se detiene al llegar a ≥ 0.99.
- **`fichas` / `por_fichas`:** comparación palabra a palabra en cualquier orden.
  - Requiere ≥ 2 fichas; emparejamiento voraz con ratio ≥ 0.75.
  - Resultado: suma de ratio·largo / largo total.
- **`comparar(valor, leido)`:**
  - clave del valor de ≤ 2 caracteres: contra las palabras; igual → Coincide; ratio ≥ 0.66 → Parecido;
  - en otro caso: el máximo de `parecido` y `por_fichas`; ≥ 0.88 → Coincide, ≥ 0.68 → Parecido; si no, Difiere;
  - lectura vacía → Sin lectura.
- **`giro_zona`:** el giro más frecuente en la zona. **`_giro_linea`:** «inclinado» → i; |rot − 90| < 1 → v.
- **`leer_zona`:** margen `max(0.0015, 0.25·min(lado corto, 0.02))`.
- **`de_dato`:** `{texto, estado, parecido}`. No compara un dato corto (clave ≤ 3) horizontal en una zona de ancho > 8·alto.
- **`releer_recortes(hoja, pendientes, idioma="es-MX")`** (2.7.3):
  1. Solo los «Difiere», como máximo 60. Omite los de giro «i».
  2. Margen `max(4.0, 0.3·min(letra, 40))` px; letra = ancho si el giro es «v», alto si es «h».
  3. Recorte mínimo de 4 px. Los «v» se giran 90° en sentido horario.
  4. Se amplía ×2 (INTER_CUBIC) y se guarda en la carpeta temporal `rvp_recortes_`.
  5. `ocr.reconocer(..., tiempo_espera=max(120, 5·n))`.
  6. Aplica `corregir_ocr` y `comparar`. Si da Coincide o Parecido, actualiza el dict con `recorte=True`.
  - **Observaciones:** `anotar_datos` no pasa `idioma`, así que siempre usa «es-MX». Ningún módulo lee la marca `recorte`.
- **`_comprobar`:** Difiere → «Con dudas» («el OCR lee «…» en la hoja impresa: confirme…»); Parecido y Coincide → «Correcto».
- **`anotar_datos(hoja, datos)`:**
  - sin contraste: `{"hecho": False, "motivo": …}`;
  - con contraste compara:
    - el cajetín;
    - los datos verificados (`impreso` o `valor`);
    - las cotas y las revisiones;
    - las vistas;
    - las filas de las tablas (clave `_ocr`);
    - las notas y subnotas;
    - los globos que no vienen del detector;
    - la tolerancia;
  - omite lo «Inferido (OCR)»;
  - llama a `releer_recortes`;
  - escribe `{"hecho": True, "partes", "total", **ocr_contraste}`.
- **`datos_comparados`**, **`texto_estado(largo=60)`** y **`resumen`** («12 de 14 coinciden; …»).
- **`texto_sin_capa(hoja, estricto=True)`:**
  - ocupado = cerca de la capa a ≤ 0.4·alto de letra;
  - ignora las imágenes pegadas chicas (área < 0.02);
  - en modo estricto descarta las claves de < 3 caracteres, las de solo `[10/]` y las de calidad < 3;
  - siempre descarta las de < 2 caracteres o calidad < 2.
- **`acuerdo_capa`:** conteo por estado sobre los textos de la capa con clave de ≥ 3 caracteres.

**Quién la llama.** `motor.datos_hoja` (línea 192), `documento._completar_con_contraste` y `reporte.py`. El contraste se activa con `ocr_contraste` (True por defecto) y tiene su casilla en `ui\configuracion.py`.

##### `rvp\inventor.py` (716 líneas): .idw → PDF vectorial y modelo

**Responsabilidad.** Lee los segmentos del .idw con `rvp.idw` y reconstruye cada hoja (`HojaIdw`):
- **DL:** marco, cajetín, geometría de las vistas en coordenadas de modelo y rayados;
- **SM:** cotas, notas, globos, símbolos y tablas en coordenadas de hoja.

Las raíces DL con borde de vista se enlazan por orden con las vistas SM, que traen la escala. Después escribe el PDF y entrega el modelo. Unidades internas: cm de hoja, con el origen abajo a la izquierda.

**Dependencias:** `fitz`, `subprocess`, `json`, `math`, `re`, `shutil`, `tempfile`, `fuentes.a_unicode_aigdt` y `archivo_fuente`, y `idw.leer_segmentos`.

**Constantes.**
- `CAP` = 0.716: altura de mayúsculas / em. Inventor guarda la altura de mayúsculas.
- `PT` = 72/2.54.
- **`PRIMS`:**
  - A79EACC7 línea, A79EACCB polilínea, A79EACD2 triángulos rellenos;
  - A79EACCC arco, A79EACCD círculo;
  - A79EACD5 texto, AFD5CEEB elipse;
  - 87E26131 línea discontinua;
  - D3A55701 y D3A55702 B-spline.
- **`TIPOS_SM`** (código → tipo):
  - **cotas y notas:**
    - 5E4E86C7 cota_lineal, 028C9254 cota_diametro, 648CD16A cota_radio, 9B3499D1 cota_angular;
    - EF7D412D chaflan, CDB613FA nota_agujero, B86459E3 nota_guia;
  - **textos:** 5EB510C2 texto, 8DEAF986 texto_recuadro;
  - **símbolos:** 025E3388 globo, 502678E8 marco_gdt, F3F435A2 simbolo_dato, 4E52B139 linea_corte, 1513AE96 soldadura;
  - **tablas:** D0EEE1BA lista_partes, EA9293EA tabla;
  - **otros:** 45A1B92D eje, C0CA9B69 marca_centro, 5CBE01A1 flecha, 8A6D1381 vista.
- **`TIPOS_COTA`** = {lineal, diámetro, radio, angular, chaflán, nota_agujero}.
- **Nodos:**
  - A79EACCF: grupo o raíz DL;
  - F4A2F948: raíz SM;
  - B32BF6AC: estilo, con grosor f0 si 0 < f0 < 0.5 y trazo a1.
- **Valores de `s32_0`:**
  - −2: tamaño de la hoja;
  - −1: borde de vista;
  - −555: formato;
  - −5: etiqueta de vista.
  - Una polilínea con valor < 0 no se dibuja.

**Geometría.**
- `escala_de(m) = sqrt(|m00·m11 − m01·m10|)/(m33 or 1)`.
- `_conica`: `n = max(8, min(720, |Δa|/(π/90) + 1))`, un tramo cada 2°.
- `_bspline(n=120)`: de Boor racional.
- `recortar`: tolerancias 1e-15, 1e-12 y 1e-9.

**Lectura de segmentos.**
- `cargar_segmentos` usa `idw.leer_segmentos`. Solo si esa importación lanza `ImportError`, usa `_segmentos_freecad`:
  - ejecuta `freecadcmd` con `conversor_idw\fc_idw_dump.py`, con `timeout=900` y `CREATE_NO_WINDOW`;
  - pasa las variables de entorno `INV_FILE` y `OUT_JSON`.
- `hojas_del_idw`: claves `DLSheet*DLSegment`.
- `tabla_fuentes`: de `DlDirectorySegment.lst0` saca `{peso, h, wf, nombre}`.

**`HojaIdw`.**
- **Raíces DL:**
  - una raíz con borde −1 toma la siguiente vista SM y su matriz, y recorta su contenido con el polígono del borde;
  - una raíz −5 con transformación es la etiqueta de la vista; si |k·escala − 1| > 1e-3, queda un aviso;
  - una raíz sin borde que cae en la caja de la vista (margen 0.05·lado) hereda su matriz;
  - `_etiqueta_sin_posicion`: sin traslación (≤ 1e-6), solo textos y todos a menos de 5 cm del origen.
- **`_construir_sm`:**
  - desde F4A2F948 por `ref_1`, `lst0` y `objects`, con profundidad máxima 60;
  - no aplica la transformación del nodo vista;
  - `src` = «SM<i>:<tipo>»;
  - la fuente está en `u32_2` (en el DL, en `u32_1`).
- **`_primitiva`:**
  - discontinua: trazo [0.3175, 0.15875] cm, categoría «oculta»;
  - círculo con radio = r·escala_de(m);
  - los errores se convierten en avisos.
- **Sin tamaño de hoja:** supone (27.94, 21.59) cm, carta horizontal.

**`escribir_pdf`.**
- Grosor `st["w"]`; si no hay, vista 0.04, oculta 0.025 u otro 0.018 cm, con un mínimo de 0.25 pt.
- El flujo de contenido empieza con `q 1 J 1 j 0 0 0 RG 0 0 0 rg`.
- Los textos van con `fitz.TextWriter`, tamaño `h/CAP·PT·escala`. Negrita si `(peso & 0xFFFF) ≥ 600`. La matriz combina `wf` y la rotación.
- `subset_fonts()`.
- `_corregir_tounicode`: U+00A0 → U+0020 y U+00AD → U+002D en los CMap ToUnicode.
- Metadatos: `creator` = «Revisión de Planos (lector .idw)».
- `save(garbage=3, deflate=True)`.
- Fuente por omisión: h 0.3048, peso 400, wf 1.0, Arial.

**`modelo_hoja`.**
- **Textos:** `{texto, caja, altura_mm = round(h·escala·10, 2), fuente, negrita, rotacion, grupo, etiqueta, vista, fuera}`.
  - Caja por el ancho real (`text_length`·wf), de −0.21·em a h·escala.
- **Líneas:** solo las que están fuera de las vistas o en etiquetas; sin arcos ni splines.
- **Círculos.**
- **Vistas:** `{nombre, escala, caja, etiqueta, caja_etiqueta, fuera, origen: "idw"}`.
- **Anotaciones:** `{id "SMn", tipo, codigo, textos, caja, lineas, rellenos, fuera, origen, flechas}`.
  - `_puntas`: vértice opuesto al lado corto. Se descarta si el lado medio es < 1.3 × el corto. Duplicados a menos de 0.03 cm.
  - Las flechas las usa `cotas.armar`: sin dos flechas, la cota queda «no_medible».
- **Retorno:** `{tamano_mm, textos, vistas, anotaciones, lineas, circulos, avisos}`.

**`convertir(ruta_idw, ruta_pdf, config)`** devuelve `(modelos, tabla)`, con `tabla = [{indice, nombre, altura_mm, negrita}]`. El docstring dice que devuelve tres valores, pero devuelve dos. Si no hay hojas: «El archivo .idw no contiene hojas de dibujo.».

#### `simbolos.py`, `marco.py` y `unidades.py`

Quité el resumen del detector, que ya está en A6, y un párrafo de significado de glifos que el subagente marcó como «no está en el código».

##### `rvp\simbolos.py` (1299 líneas)

**Responsabilidad.** Ubica y clasifica:
- el símbolo de proyección (primer o tercer ángulo);
- globos;
- marcos GD&T;
- símbolos de dato;
- soldaduras;
- llamadas de corte;
- identificadores de vista.

Combina cuatro fuentes:
- objetos de Inventor;
- texto y trazos del PDF;
- el detector ONNX, cuyas detecciones confirma o descarta con evidencia del archivo o del OCR;
- en escaneos, la imagen y el OCR.

También dibuja la capa «Símbolos reconocidos». **No consta** el reconocimiento de rugosidad: `SERIE_RA` está en acotado.py y sirve para descartar.

**Dependencias:** `math`, `re`, `Counter`, `cv2` y `numpy`; PIL en `dibujar`. Internas: `globos` (como `lectura_globos`), `vision` (`contiene`, `expandir`, `union`), `detector`, `imagenes` y `fuentes.archivo_fuente`.

**Constantes.**
- **`TIPOS_OBJETO`:** globo, marco_gdt, simbolo_dato, soldadura, linea_corte, nota_agujero e identificador_vista, cada uno con su etiqueta.
- **Expresiones de GD&T y datos:**
  - `SIMBOLO_GDT` = `[⏤⌖⏥⌭⊥⟂∥⫽∠◎⌯↗⌰⌒⌓○◯]`;
  - `FUENTE_GDT` = `GDT` (re.I; AIGDT, AMGDT, SWGDT);
  - `VALOR_TOLERANCIA` = `[⌀Ø∅]?\s*\d*[.,]?\d+\s*(?:[ⓂⓁⓈⓅⓉⓊⒻⒺ]|\([MLSP]\))?`;
  - `VALOR_CON_DATOS` = el anterior + `(?:\s+[A-Z](?:\s*-\s*[A-Z])?\s*[ⓂⓁⓈ]?){1,3}`;
  - `DATOS_GDT` = `[A-Z](?:\s*-\s*[A-Z])?(?:\s+[A-Z](?:\s*-\s*[A-Z])?){0,2}`;
  - `LETRA_DATO` = `-?[A-Z]{1,2}-?`; `DATO_ANSI` = `-[A-Z]-`; `PALABRA` = `[A-Z]{4,}`.
- **Umbrales y OCR:**
  - `CONFIANZA_ALTA` = 0.8;
  - `VALOR_OCR` = `\d|[.,][0-9OoQ]{2,}`;
  - `DATOS_OCR` = `(?<![A-Za-z])[A-Z](?:\s+[A-Z]){1,2}(?![A-Za-z])`;
  - `CANDIDATOS_ESCANEO` = {"soldadura": 0.05}. Comentario: «el piso con que se evaluó el modelo».
- **Soldadura:**
  - `TAMANO_SOLDADURA` = `\d{1,2}(?:[.,]\d)?|\d{1,2}/\d{1,2}`;
  - `TIPICO` = `\bT[IY]P\b|\bTIPIC|\bTYPICAL`;
  - `_MEDIDA_SOLDADURA` = `(?:\d{1,2}\s\d{1,2}/\d{1,2}|\d{1,2}/\d{1,2}|\d{1,3}(?:[.,]\d{1,2})?)`;
  - `TEXTO_SOLDADURA` = `[az]?\(?M\)?(?:\s*\(M\))?(?:\s*-\s*M)?`;
  - `DATO_PILA` = `\(?M\)?|\d{1,3}(?:[.,]\d+)?\s*°`.
- **Capa dibujada:** `COLOR_TIPO` en RGB — proyeccion (0,140,0), globo (0,90,200), marco_gdt (170,0,170), simbolo_dato (200,120,0), soldadura (210,0,0), linea_corte (0,120,120), nota_agujero (90,90,90) e identificador_vista (90,90,160).
- **Índice espacial:** `_Trazos.CELDA` = 2.0 mm.
- **Proyección por texto:**
  - tercer ángulo: `\b(THIRD|3RD)\s+ANGLE\b|\bTERCER\s+(ANGULO|CUADRANTE)\b`;
  - primer ángulo: `\b(FIRST|1ST)\s+ANGLE\b|\bPRIMER\s+(ANGULO|CUADRANTE)\b`.

**Salida.** Los símbolos son dicts `{tipo, caja, certeza (Observable o Inferencia), origen (texto, vector, imagen, detector o idw), evidencia, texto, confianza, angulo (tercer, primer o ""), numero, titulo}`.
- `detecciones()` → `[{clase, confianza, debil, caja}]`.
- `globos_detectados()` → `[{numero, caja, origen: "detector", referencia}]`.

**`detecciones(hoja, config)`.**
- Requiere `config["detector_simbolos"]` y `detector.disponible()`. Se calcula una vez por hoja (caché `hoja.detecciones`).
- `px_mm = ancho_px/ancho_mm`, o 150/25.4 si no se conoce.
- **`giro_del_dibujo`:** rotación de los textos ponderada por caracteres.
  - Solo cuentan los textos a menos de 10° de un múltiplo de 90.
  - Con menos de 100 caracteres, 0. Hace falta una mayoría del 60 %.
- Si el dibujo está girado, endereza la imagen con `cv2.rotate`.
- Llama a `detector.detectar(gris, px_mm, candidatos = None si la hoja es vectorial, o CANDIDATOS_ESCANEO si no)` y devuelve las cajas a la orientación original con `_caja_sin_giro`.

**`por_detector`.** Variables: `vectorial = texto_vectorial and not anotaciones`; `del_archivo` = PDF en trazos. Filtros, en orden:
1. Una detección débil en una hoja vectorial se descarta.
2. Si no es globo y cae sobre texto (`_sobre_texto`), se descarta.
3. Un globo encima de un globo vectorial se descarta.
4. Un globo que es llamada de corte pasa a `linea_corte`.
5. Un globo con título de vista pasa a `identificador_vista`.
6. Proyección: «Inferencia», con la confianza a 2 decimales.
7. Un `simbolo_dato` con `\d\D*\d` es una cota y se descarta.
8. **Vectorial:** se exige `confirmar_en_archivo`.
9. **`del_archivo`:** un marco exige `_marco_en_trazos`, y además `_contenido_de_marco` si la confianza es < 0.8. Un dato exige `_recuadro_en_trazos`.
10. **Escaneo:** un marco con confianza < 0.8 y sin contenido se descarta. Una detección débil solo se acepta si es soldadura y `_soldadura_en_escaneo` lo confirma.
11. Al final, `_globos_del_mismo_tamano`.

**Proyección.** Se busca en orden: texto → vectores → detector. `proyeccion_por_imagen` solo se usa si no hay detector y la hoja no es vectorial.
- **`proyeccion_por_vectores`:** par de círculos con:
  - radio mayor entre 1.0 y 25 mm;
  - razón de radios entre 1.4 y 3.5;
  - centros a ≤ 0.15·r menor;
  - en la búsqueda, se corta cuando Δx > 4 mm.
- **`_cono_truncado`:**
  - cono dentro de [a − 7R, a + 7R] × [b − 1.6R, b + 1.6R], con ≥ 3 segmentos;
  - extremos perpendiculares: |Δu| ≤ 0.08·largo, a ≤ 0.2R del eje y a ≥ 1.05R del centro;
  - extremo grande de 1.6R a 2.5R; extremo chico de 1.5r a 2.6r;
  - grande ≥ 1.2 × chico; |(lg/lc)/(R/r) − 1| ≤ 0.25;
  - separación entre 0.4R y 5R; extremo cercano a ≤ 4R;
  - lados inclinados `_une` (tolerancia 0.25R);
  - se rechaza si `_cruzan_cono` cuenta ≥ 4 trazos ajenos (margen 0.25R, adentro 0.05R).
  - **Tercer ángulo:** el extremo chico está más cerca de los círculos.
- **`proyeccion_por_imagen`:**
  - zona = el rótulo, o (0.5, 0.6, 1, 1);
  - `ppm = ancho/(ancho_mm or 841)`;
  - `HoughCircles` sobre GaussianBlur (3,3) con sigma 1: dp 1.2, minDist 2, param1 120, param2 18, minRadius `max(3, 1.5·ppm)`, maxRadius `max(6, 15·ppm)`;
  - par concéntrico con razón entre 1.4 y 3.5 y distancia ≤ 0.2·r;
  - caja ±4R por ±R.
- **Filtros del detector:**
  - con ≥ 3 detecciones, solo cuentan las del cajetín (ampliado 0.03);
  - en un escaneo, las del cajetín o con confianza ≥ 0.8;
  - con trazos del archivo se exige `_proyeccion_confirmada`: círculos concéntricos en la caja ampliada 1 mm, y confianza ≥ 0.8 o posición en el cajetín.

**`confirmar_en_archivo`** (caja ampliada 0.5 mm).
- **Globo:**
  - se rechaza si cae en un identificador de vista o en un globo vectorial;
  - se acepta con un texto `NUMERO_GLOBO`;
  - se rechaza si hay otros textos, si la hoja ya tiene globos vectoriales o si un texto cubre ≥ 10 %;
  - número en trazos (SHX): círculo con centro a ≤ 0.25 w/h, radio entre 0.3 y 0.7 del lado mayor, y ≥ 3 segmentos dentro de la caja reducida un 15 %.
- **Marco GD&T:**
  - `SIMBOLO_GDT` o fuente GDT con otro símbolo;
  - o valor con datos, o valor más datos;
  - o valor y `_casillas` ≥ 2;
  - o, sin textos, confianza ≥ 0.8 y casillas ≥ 2.
  - `_casillas`: alto = máx(0.5, h); separadores con |Δx| ≤ 0.05·largo + 0.05 y largo entre 0.6 y 1.6·alto; posiciones distintas a > 0.4 mm.
- **Dato:** `LETRA_DATO` y `_letra_en_recuadro`, con lejos = 1.5·alto, desvío ≤ 0.05·largo + 0.05, cruce a 0.1 mm y rectas en los 4 lados.
- **Soldadura (`_soldadura_horizontal`):**
  - margen de 2.0 mm; horizontales > 0.5 con |Δy| ≤ 0.03·largo + 0.05;
  - tramo ≥ máx(6.0, 0.3·ancho);
  - `_toca_linea`: trazos de 1.0 a 12.0 mm, con |Δy| ≥ 0.3·largo y un extremo a ≤ 0.5 mm, entre xl + 0.8 y xr − 0.8;
  - `_flecha_desde`: tramo inclinado con |Δy| ≥ 0.25·largo y largo ≥ 4.0, a ≤ 1.5 mm del extremo.
- **`_punta_de_flecha(abertura=35)`:**
  - trazos de 0.5 a 6.0 mm a ≤ 5.0 mm de p, con |cos| ≥ cos(abertura);
  - vértice común (≤ 0.3 mm) sobre la prolongación (≤ 0.6 mm) y a ≤ 5.0 mm de p;
  - lados opuestos.

**PDF en trazos y escaneos.**
- `_llamada_de_corte`: círculo con radio entre 0.3 y 0.7 del lado mayor, más `globos.atraviesa`.
- `_marco_en_trazos`: horizontales que cubren ≥ 60 % cerca de los bordes (≤ 0.35·alto) y casillas ≥ 2.
- `_recuadro_en_trazos`: subcaja de ±15 %.
- `_contenido_de_marco`: `VALOR_OCR` o `DATOS_OCR`.
- **`_soldadura_en_escaneo`:**
  - horizontales con |Δy| ≤ 0.3 mm, fuera de los globos (ampliados 1 mm);
  - línea con m = 2.0 mm, de 4 a 60 mm de largo y ≥ 60 % dentro de la caja;
  - texto sobre: entre −0.3 y 2.0; texto bajo: igual;
  - «típico» a ≤ 6 mm;
  - se exige un par de textos, o uno más «típico», y además `_flecha_en_imagen`;
  - las zonas aceptadas se marcan como ocupadas (±0.5 mm).
- `_flecha_en_imagen`: ángulos de 15° a 69° en pasos de 3°; desplazamientos de −0.6 a 0.6 mm; cobertura ≥ 0.9.
- `_cobertura`: rayo de 0.8 a 6.0 mm con un paso de 0.5 px (expresado en mm); hay tinta si el mínimo 3 × 3 es < 225.
- `_sobre_texto`: centro en la etiqueta de una vista, o un texto con `PALABRA` que tapa ≥ 50 % (en proyección, ≥ 2 caracteres).
- `_globos_del_mismo_tamano`: con ≥ 3 globos típicos, se quitan los de diámetro < 0.5 × la mediana.

**`soldaduras_por_trazos`** (PDF vectorial, sin detector).
- Horizontales > 0.3 con |Δy| ≤ 0.03·largo + 0.05; textos con |sin(rot)| < 0.17.
- `_tramos_horizontales`: misma fila (≤ 0.3 mm) y huecos ≤ 1.0 mm.
- Línea de referencia de 5.0 a 60.0 mm.
- Los duplicados con intersección > 0.5 se eliminan.

**`_soldadura_en_linea`.**
1. `_apoyados`:
   - trazos de 1.0 a 12.0 mm, con |Δy| ≥ 0.3·largo y un extremo a ≤ 0.5 mm, entre xl + 0.8 y xr − 0.8;
   - si hay más de 16 los devuelve todos; se quitan las puntas (≤ 0.2 mm, coseno ≥ cos 40°);
   - se rechaza si queda vacío o tiene más de 8.
2. `_lado_de_rectangulo`: verticales ≥ 0.5 con |Δx| ≤ 0.1·largo, a ≤ 0.3 mm.
3. `junto`: `TEXTO_SOLDADURA` con x en ±8.0 mm del símbolo, ancho ≤ 0.8·L + 3.0 y y entre −0.6 y 2.5.
4. Se exige `junto`, cola o contorno.
5. `_flecha_quebrada`:
   - tolerancia 1.0, luego 0.3; con contorno, r + 0.4;
   - tramos de 1.0 a 50.0 mm; el primero ≥ 3.0 y con |Δy| entre 0.25 y 0.985 del largo (de 15° a 80°);
   - punta si el tramo es ≥ 2.0; hasta 3 tramos y 80.0 mm.
6. Se rechaza si la línea misma termina en punta (`abertura=25`, 5.0 mm).
7. Sin `junto`, se rechaza con `_trazos_alrededor(banda=4.0)` > 40.
8. La caja reúne línea ±0.5, símbolo, textos, cola (con TIPICO a ≤ 8.0 mm, banda ±1.0), contorno y pila.
- `_circulo_contorno`: r entre 0.5 y 3.0 mm, distancia ≤ r + 0.6.
- `_cola`: trazos a ≤ 0.4 mm, de 1.0 a 8.0 mm, entre 20° y 70°, uno arriba y otro abajo.

**`_pila_vertical(tr, simbolo, y, cajas)`** (2.7.3). Docstring: «Símbolos apilados de una soldadura (Inventor 2025, formato …): la raya vertical del símbolo que se apoya en la línea de referencia sigue de largo… y en esa línea vertical se apoyan más símbolos (el bisel con su ángulo y su abertura, el filete con su tamaño)». La caja de la soldadura abarca la pila «para que esos datos no se lean como cotas (`acotado._en_simbolos`)».
1. Verticales del símbolo: |Δx| ≤ 0.05·largo.
2. Desde el extremo lejano a la línea, mientras el recorrido sea ≤ 40.0 mm, busca el siguiente tramo con `tr.cerca(x, punta, 0.3)`:
   - vertical, de 1.0 a 15.0 mm;
   - x medio a ≤ 0.3 mm;
   - que avance ≥ 0.8 mm.
3. Se suman los «apoyados»: trazos de ≤ 12.0 mm que tocan un extremo a ≤ 0.3 mm.
4. Textos: los que cumplen `DATO_PILA`, con y en [y0 − 0.5, y1 + 0.5] y x en [x0 − 2.0, x1 + 2.0].

Devuelve `((x0, y0, x1, y1), textos)` en mm.

**`detectar(hoja, config)`.**
1. Proyección por texto o vectores.
2. Detector, salvo que haya anotaciones.
3. Filtros de proyección.
4. `proyeccion_por_imagen` si corresponde.
5. En una hoja vectorial:
   - `datos_ansi` («-X-», «Observable», caja +1 mm);
   - `soldaduras_por_trazos` (quita las del detector con intersección > 0.3);
   - `identificadores_vista`.
6. Sin anotaciones, `llamadas_de_corte`.
7. Anotaciones de Inventor de los tipos de `TIPOS_OBJETO`: «Observable».
8. Efecto secundario: agrega a `hoja.globos` los globos del detector con número.

**Otras funciones.**
- `de_tipo`: anotaciones o, si no hay, primero lo vectorial y luego lo del detector.
- `resumen`.
- `dibujar`: grosor `max(2, ancho/2500)`, Arial negrita de `max(12, ancho/220)`, rectángulo +3 px; solo con símbolos del detector o soldaduras vectoriales, y no en .idw.

**Quién la llama.**
- `reglas_dm`: `preparar_hoja`, `v_sistema_tolerancias`, `v_soldadura`, `globos_de_hoja`, `simbolo_proyeccion` y `elementos_del_modelo`.
- `motor`, `partes`, `acotado._en_simbolos` y `ui/configuracion`.

##### `rvp\marco.py` (539 líneas)

**Responsabilidad.** Ubica el marco interior y el borde exterior a partir de las rectas largas, y lee los rótulos de zona del margen de tres maneras:
- del texto;
- de los caracteres en trazos SHX, comparados con plantillas Hershey de OpenCV;
- de la imagen de un escaneo, leída como secuencia.

**No consta** una tabla de tamaños de hoja ISO o ANSI: eso está en `reglas_dm.formato_de` y `v_tamano_hoja`. El marco de un escaneo lo calculan `vision.detectar_marco` (≥ 55 % del área, según su docstring) o relectura.

**Constantes.**
- `ROTULO_ZONA` = `[A-K]|[1-9]|1[0-6]`.
- `ALTO_GLIFO` = 40 px.
- `COMO_CIFRA`: I → 1, L → 1, Z → 2, S → 5, G → 6, T → 7, B → 8.
- `COMO_LETRA`: 8 → B, 0 → D, 6 → G, 5 → S, 2 → Z.

**`marco_lineas(hoja)`** → `(interior, exterior)` o `None`.
1. `_rieles`:
   - horizontal si |Δy| < 0.0004 de la hoja (vertical igual con x);
   - descarta tramos ≤ 0.02;
   - agrupa por `round(pos/0.0008)` y une huecos ≤ 0.002;
   - cobertura ≥ 0.5.
2. `_rectangulos`:
   - tolerancia de 2 mm; prueba los 6 rieles más cercanos al borde;
   - área ≥ 0.4 (el docstring dice «media hoja»);
   - lados cubiertos ≥ 0.8 y esquinas cerradas.
3. `_partido`: descarta el rectángulo que comparte 3 lados con otro (difiere > 1.0 mm en uno), está contenido en él, y cuyo margen distinto es > 2 × la mediana de los otros.
4. `_deja_fuera`: descarta los rectángulos que dejan fuera más de `max(12, 0.02·textos)` textos que no son rótulos.
5. Interior = el de menor área. Exterior = el siguiente con margen > 3 mm, o el papel.

Auxiliares: `en_margen` y `lado`.

**Trazos SHX.**
- **Plantillas:** HERSHEY SIMPLEX, PLAIN, DUPLEX, COMPLEX y TRIPLEX, con «A-Z0-9».
  - Lienzo de 300², `putText` en (40, 220), escala 5, grosor 8, LINE_AA.
  - `_a_alto`: umbral > 60 y alto de 40 px.
- **`_dibujar`:** escala `(40·3 − 1)/alto_mm`, grosor 6.
- **`_distancia`:** distancia de chaflán simétrica con `distanceTransform(DIST_L2, 3)`.
- **`clasificar_glifo`:** la mejor de las 5 fuentes.
- **`rotulos_trazos`:**
  - trazos de ≤ 15 mm en el margen (más de 20 000 → []);
  - agrupa con 0.6 mm;
  - glifo de 2.0 a 15 mm de alto con w ≤ 1.3h;
  - aceptación: d ≤ 0.7 y d2 − d ≥ 0.2;
  - quita los que se apartan > 0.25 de la altura típica;
  - une cifras vecinas («10») con |Δy| < 0.2h y hueco entre 0 y 0.6h;
  - por lado, el tipo dominante.

**`rotulos_zona(hoja)`** → `(letras, numeros)`.
1. Textos sueltos que cumplen `ROTULO_ZONA`: fuera del marco en un escaneo, en el margen en una hoja vectorial.
2. Pares: |Δ| < 0.015 en un eje y > 0.5 en el otro.
3. Filas: coordenada ≤ 0.2 o ≥ 0.8, alineadas a < 0.006, con ≥ 3 textos.
4. `_zonas_trazos` (guarda `lectura["zonas_trazos"]`).
5. En un escaneo incompleto, `_zonas_imagen` (guarda `lectura["zonas_imagen"]`).

**`rotulos_imagen`** (escaneo, «Inferencia»).
- Franjas de hasta 15 mm fuera del marco, con 2 mm de borde del papel y 1 mm dentro del marco. Los lados opuestos se leen juntos.
- **`_glifos_franja`:**
  - quita las líneas con una apertura de `max(15, 4·px_mm)`;
  - glifos de 1 a 10 mm de alto, con 0.25h ≤ w ≤ 1.3h y área ≥ 0.08;
  - más de 120 glifos → [].
- **`_fila_regular`:**
  - ≥ 3 glifos a ≤ 0.5 de la altura típica en el otro eje, con alto ±0.35;
  - paso ≥ 2·típico; un glifo está en la cuadrícula si |pos/paso − entero| ≤ 0.2.
- **`_secuencia`:**
  - pasos a ≤ 15 % entre sí; posiciones con desvío ≤ 0.25·paso;
  - vota `(valor − sentido·k, sentido)`; la secuencia debe empezar o terminar en 1 o en «A»;
  - se acepta con ≥ 3 votos, ≥ 0.4 de las posiciones, ≥ 2 × la segunda y más que la mejor no válida.

**Quién la llama.** `cajetin.leer`, `estructura`, `reglas_dm` (`v_zonas_referencia`: «Cumple» con ≥ 2 letras y ≥ 2 números) y `partes.zonas_de`.

##### `rvp\unidades.py` (154 líneas)

**Responsabilidad.** Decide si el plano está en «in», en «mm» o sin unidad (`None`), y dice de dónde sale la decisión. Lo métrico se informa como mm.

**Dependencias:** `re`, `acotado.escala_grafica` y `documento.normalizar`.

**Expresiones regulares.**
- `_SOBRE` = `\b(?:DIMENSIONS?|DIMS?|MEDIDAS|DIMENSIONES|COTAS|ACOTACION(?:ES)?|ACOTADO|DIMENSIONADO)\b[^\d]{0,60}?`
- `_ROTULO` = `\b(?:UNITS?|UNIDAD(?:ES)?|SISTEMA(?:\s+DE\s+UNIDADES)?)\s*(?::|=|(?:ARE\s+)?IN\b|ARE\b|(?:ESTAN\s+|SON\s+)?EN\b|SON\b)\s*`
- `_METRICA` = `(?:MILLIMET\w*|MILIMETR\w*|MM|METERS?|METRES?|METROS?|CENTIMET\w*|CM|METRIC\w*)\b`
- `NOTA_PULGADAS` = `_SOBRE` + `\b(?:INCH|INCHES|PULGADAS?|FEET|PIES)\b`, o `_ROTULO` + `(?:INCH\w*|PULGADAS?|IN\b(?!\s*<_METRICA>)|"|IMPERIAL\w*|ENGLISH|INGLES\w*)`.
- `NOTA_MM` = `_SOBRE` + `\b(?:MILLIMET\w*|MILIMETR\w*|MM|METERS?|METRES?|METROS?|CENTIMET\w*|CM)\b`, o `_ROTULO` + `(?:MILLIMET\w*|MILIMETR\w*|MM\b|METRIC\w*|SI\b)`.
- **`INDICIOS_MM`:**
  - rosca métrica `\bM\d+(?:\.\d+)?\s*[X×]\s*\d+(?:\.\d+)?\b`;
  - `\d\s*(?:MM|CM)\b`;
  - par `\d\s*(?:N\s*[·.-]?\s*M|NM|KN\s*[·.-]?\s*M)\b`;
  - presión `\d\s*(?:MPA|KPA|N/MM2?|N/MM×|KG/CM2?)\b`.
- **`INDICIOS_IN`:**
  - rosca `\b\d+(?:\s+\d+/\d+|/\d+|\.\d+)?\s*"?\s*-\s*\d+\s*(?:UNC|UNF|UNEF|UNS|NPTF?|NPS)\b`;
  - medida `\d(?:"|''|\s*IN\.?$|IN\b|\s+INCH(?:ES)?\b|\s+PULG\w*)`;
  - pies `\d\s*(?:FT|FEET|PIES?)\b`;
  - libras `\d\s*(?:LB|LBS|LB-?FT|FT-?LBS?|IN-?LBS?)\b`;
  - psi `\d\s*(?:PSI|KSI)\b`.
- `METRICAS`: mm, cm, m → mm; in, ft → in.

**`unidades_y_origen(hoja)`.** Decide la primera fuente que da resultado:
1. **«nota de unidades»:** las notas y, si no, todo el texto. Si las dos coinciden, gana la que termina antes («DIMENSIONS IN MM [INCHES]»). Las notas con x ≥ 1.0 se omiten.
2. **«escala gráfica»:** `escala_grafica`.
3. **«unidad de las cotas»:**
   - excluye las cotas de nivel; las fracciones `\d/\d` que no son rosca ni límites cuentan como «in»;
   - gana una unidad si tiene ≥ 3 × la otra.
4. **«magnitud de las cotas (valores de 1000 o más, sin pies ni pulgadas)»:**
   - `None` si hay alguna cota en «in» que no es rosca, o fracciones, ' o ";
   - con ≥ 2 cotas ≥ 1000 → mm («pasarían de 25 m»).
5. **«evidencia del texto: roscas y medidas con unidad»:** solo si no hay anotaciones. Se decide con ≥ 2 indicios y ≥ 4 × los del otro sistema.
6. Si nada decide: `(None, "")`.

**Quién la llama.** `reglas_dm.preparar_hoja`, `v_nota_unidades`, `partes.unidades_de` y `acotado._nota_en_pulgadas` (por funciones privadas).

#### `acotado.py` y `globos.py`

Las cajas de los textos están normalizadas. Ambos módulos pasan a mm con W = `ancho_mm` y H = `alto_mm` (1000 si faltan). `h` o `g` es el alto o grueso de la letra en mm.

##### `rvp\acotado.py` (1584 líneas)

**Responsabilidad.** Extrae las cotas de la hoja:
- En un .idw: una cota por objeto de Inventor.
- En PDF y escaneos: agrupa los textos con forma de cota con su tolerancia, cantidad, prefijo y notas («4X ⌀.781 +.062/-.000»).

La lectura de cada cota la hace cotas.py; este módulo decide qué textos forman una cota y descarta lo que no lo es:
- rugosidad, contenido de símbolos y tamaños de soldadura;
- tablas sin líneas y escala gráfica;
- rótulos de zona, rótulos grandes y párrafos;
- tolerancias generales, tornillos, etc.

Según el docstring, un número con su línea de cota (que lo atraviesa o corre justo debajo) es cota.

**Dependencias:** `math`, `re`, `bisect`, `dataclasses.replace` y `statistics.median`. `numpy` se importa de forma perezosa con `try`; no usa fitz ni cv2. Internas:
- `cotas` (`PIES`, `AJUSTE`, `RE_EXPRESION`, `CHAFLAN`, `RADIO_SIN_VALOR`, `RE_ROSCA`, `TORNILLERIA`, `PREFIJOS`, `numero`, `rosca_ocr`, `armar` y `de_texto`);
- `base_texto`, `documento.normalizar` y `vision`;
- `unidades`, importado de forma perezosa para evitar un ciclo.

**Salida de `cotas(hoja)`.** Una lista de dicts de `cotas._cota()`:
- `{id, tipo, valor, numero, prefijo, tol_sup, tol_inf, limites, cantidad, rosca, otros, texto, caja, altura_mm, referencia, flechas, corregida}`;
- además `unidad` y `nivel`, y `fuera` en la vía .idw;
- tipos: cota, cota_lineal, cota_diametro, cota_radio, cota_angular, chaflan y nota_agujero.

**Constantes y expresiones regulares.**
- `COTA` = `^(?:\d+X\s+)?(?:R|Ø|⌀|SR|S⌀|@|ø|⌴⌀|⌵⌀|⌴|⌵|↧)?\s*(?:PIES|NUM(?:\s*(?:°(?:\s*\d+(?:\.\d+)?')?|'|"|IN|MM|O|º|\*))?)(?:\s*(?:±|\+/-)\s*NUM)?$`
- `ESCALA_ANTES` = `\b(SCALE|ESCALA)\s*:?\s*$`
- `TIPICO` = `^(T[IÍ]P|TYP)\.?$`
- `CALIFICADOR` = `^(?P<palabra>[A-ZÁÉÍÓÚÑ]{3,}\.?)\s+(?P<resto>.+)$`
- `APROXIMADO` = `(APPROX|APROX|APPROXIMATELY|APROXIMADAMENTE|ABOUT|NOM|NOMINAL)\.?`
- `SERIE_RA` = {0.025, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.3, 12.5, 25, 50, 1, 2, 4, 8, 16, 32, 63, 125, 250, 500, 1000}. Según el comentario, es la serie preferente de Ra de ISO 1302 y ASME Y14.36.
- `FECHA`: tres formas, con el separador repetido.
- `PROFUNDIDAD` = `\b(DEEP|DP|DEPTH|THRU|PROF\w*|PASANTE)\b|↧`
- `ILEGIBLE` = U+FFFD.
- `CONTINUA`: palabras finales que piden que la frase siga (ON, TO, OF, …, EN, DE, DEL, A, AL, CON, Y, O, PARA, POR, SOBRE, DESDE, HASTA).
- `MAGNITUD`: LENGTH, WIDTH, …, LONGITUD, LARGO, ANCHO, ALTURA, …, PASO.
- `OTRA_MAGNITUD` = `(?:KGF?|KGS|LBF?|LBS|OZ|TON|KN|N[·.\-]?M|KN[·.\-]?M|LBF?[·.\-]?(?:FT|IN)|(?:FT|IN)[·.\-]?LBF?S?|PSIG?|KSI|K?PA|MPA|GPA|BAR|GPM|LPM|L/MIN|RPM|HP|KW|VAC|VDC|HZ|GAL|LITR[OE]S?|LITERS?|KG/CM2?)\b`
- `MES_ANNO` = `[⌀Ø0]?(?:0?[1-9]|1[0-2])[./-](?:19[5-9]\d|20[0-4]\d)`
- `SIN_ESCALA_ROTULO`.
- `_SOLO_NUMERO`, `_VALOR_SOLO`, `_PIES_ABIERTO`.
- `_DESVIACION` = `[+\-−]\s*(?:\d*\.\d+|\d+)|0(?:\.0+)?`
- `_PIEZA_AJUSTE` = `cotas.AJUSTE`: clase ISO 286 («H11», «g6», «H7/g6»), con letras de agujero `(?:JS|CD|EF|FG|Z[ABC]|[A-HJKMNPR-VX-Z])\d{1,2}`.
- `_PIEZA_VALOR` = `(?:\d+\s*[X×]\s+)?(?:S?[⌀Ø]|S?R)?\s*NUM(?:\s+AJUSTE)?`
- `TAMANO_PIEZA` = «⌀130 x 35» o «25 X 25 X 3».
- `PALABRAS_AGUJERO`: más de 150 palabras de notas de agujero en inglés y español (THRU, DEEP, CBORE, CSK, UNC, PASANTE, ROSCA, AVELLANADO…). Según el comentario, sigue ASME Y14.5, ISO 129 y las notas de los CAD.
- `PARTE_COTA`: partes de cota escritas por separado (±, nX, ⌀, R, ↧, ⌴, TYP, REF, «(= », «SEE NOTE n»).
- `NOTA_ABAJO` = `^(SEE|VER)\s+NOT[EA]S?\s+\d+$`
- `SIMBOLO_GDT` = `[⏤⏥○⌭⌓⊥∠∥⫽◎⌖⌯↗⌰ⓂⓁⓅⓈⓉⓊⒻ]`. No incluye «⌒», que también es longitud de arco.
- `TAMANO_SOLDADURA` = `\(?(?:\d{1,2}|\d+/\d+|\d+\s+\d+/\d+)\)?`
- `DATO_SOLDADURA` = `\(?\d+(?:/\d+)?\)?|\d+(?:/\d+)?\s*-\s*\d+(?:/\d+)?|\d+(?:\.\d+)?\s*°`

**`cotas(hoja)`.**
1. **Vía .idw:** cada anotación de `TIPOS_COTA` → `cotas.armar(tipo, textos, caja, id, hoja_mm, flechas)`. Si hay alguna cota o alguna anotación, devuelve ese resultado.
2. **Vía de texto:**
   1. `escala_grafica`.
   2. `_libres` → `_unir_palabras` → `_mixtos_ocr` → `_normalizar_ocr` (pulgadas solo en OCR con nota en pulgadas).
   3. **`_ajuste_entre_parentesis`.**
   4. Candidatos.
   5. Escalas de vista: «SCALE» a la izquierda, con |Δcy| < 0.5h y hueco entre 0 y 4h.
   6. `_Lineas` y `en_marco`.
   7. Descartes: soldadura, zonas, escalas, escala gráfica, rugosidad, tabla de números, rótulos grandes, ruido OCR, frases, filas con fecha, tolerancias sueltas, numeración y en_marco.
   8. `_en_simbolos` y `_agrupar_cotas`.
   9. `_Renglones`.
   10. `esquema` = `_sin_escala` y no `_con_lineas_de_cota`.
   11. `seguir` y `previo`; se omiten los renglones de párrafo.
   12. `_componer`.
   13. `corregida`, `_con_cierre` y `_con_renglones`.
   14. `_es_cota`. Un «MM/AAAA» del OCR es fecha. En un esquema, un número solo sin línea es rótulo.

**Preparación de textos.**
- **`_libres`:** quita lo que está fuera del marco y dentro de tablas, notas, tolerancias, cajetín o etiquetas (+0.003); los números de globo repetidos fuera del globo; y lo que está fuera del papel.
- **`_cajetin`:** si los trazos cubren ≥ 0.5 del borde izquierdo y superior del rótulo, se excluye el rótulo entero; si no, solo sus celdas y datos. `_cubierto` usa una variación < 0.2 mm y una tolerancia de 1.0 mm.
- **`_unir_palabras`:**
  - solo textos «pdf»; letra = `altura_mm` o g/1.38;
  - banda v ± 0.25g, gruesos iguales a ±10 %, hueco entre −0.3 y 0.5·letra;
  - vecinos recíprocos, cadenas de hasta 40.
  - `_se_juntan`: dos números → solo un número mixto; pies abiertos más un valor; dos valores completos no se juntan.
- **`_mixtos_ocr`:** entero `(?:S?[⌀Ø]|S?R)?\d{1,3}` y fracción con 0 < num < den. Mismo giro (≤ 3°), gruesos ≤ 1.6, |v| ≤ 0.35·g y hueco entre −0.3 y 0.8·g.
- **`_normalizar_ocr`:**
  - «nx » → «nX »;
  - tolerancias con coma o espacio;
  - «_» final;
  - O → 0 en decimales;
  - número mixto pegado (`_fraccion_propia`: partición única con numerador impar, por ejemplo «61/2» → «6 1/2»; «115/16» queda igual);
  - total con «=» leído como «-», si |total − n·v| < 1e-3;
  - en pulgadas, «12X 300» → «12X 30°» si |n·m − 360| ≤ n/2.
- **`_juntar`:** sin espacio después de un prefijo, «(» o «[», ni antes de «)», «]», «,» o «;».

**`_ajuste_entre_parentesis(textos, hoja_mm)`** (2.7.3).
- **Docstring:** Inventor 2025 escribe las desviaciones de un ajuste apiladas entre dos paréntesis del alto de dos renglones, cada pieza en su tramo: «⌀» «8.68» «H11» «(» «+» «.01» «- .00» «)». Se juntan en «⌀8.68 H11 (+.01/-.00)», que cotas.py lee como valor, ajuste y desviaciones. Antes las desviaciones quedaban como otra cota («+ .01) - .00») y el diámetro, sin tolerancia.
- **Algoritmo** (mm, solo textos «pdf» horizontales):
  1. Para cada «(»: alto, centro («medio») y letra = alto/2.
  2. Busca el «)»: alto ±0.2, centro ±0.2·alto y 0 < hueco ≤ 6·letra. Toma el más a la izquierda.
  3. Dentro: x en [x1 − 0.3·letra, x) + 0.3·letra], y dentro del paréntesis y alto ≤ 0.7·alto.
     - Se separan en arriba y abajo; se concatenan con «−» → «-».
     - Cada parte debe cumplir `_DESVIACION`.
  4. Hacia la izquierda del «(»: candidatos con centro a ≤ 0.5·letra y hueco entre −0.3 y 1.2·letra; se toma el de mayor x1.
     - Ajuste → luego valor → luego prefijo (⌀, Ø, S⌀, R, SR), salvo que el valor ya lo traiga.
  5. Hace falta un valor. Texto = `_juntar(piezas)` + « (sup/inf)». Se reemplaza el valor con la caja unida y se quitan las demás piezas.

**Candidatos.**
- **`_es_candidato`:** `COTA` (sin la nota final), `PARTE_COTA`, `CHAFLAN`, `RADIO_SIN_VALOR`, o `RE_ROSCA` con inicio numérico. Si no, `de_texto(notas=True)` con `_forma_de_cota`. Si no, `_calificada`.
- **`_calificada`:** palabra que no es `CONTINUA`, ≤ 3 palabras en `otros`, y prefijo, o unidad con `APROXIMADO`.
- **`_forma_de_cota`:** no con `OTRA_MAGNITUD`, ni con más de 8 palabras, ni con un intervalo «TO/A/HASTA». Sí con chaflán, prefijo, cantidad, tolerancia, límites, unidad, «°», decimal o «[».

**Descartes.**
- **Zonas:** `[A-K]|\d{1,2}` fuera de (0.08, 0.92), misma línea < 0.006, ≥ 3 distintos. Serie ±1 de ≥ 3 con paso mediano ≥ 0.035. Comentario: zonas de 50 mm en A0 (ISO 5457) = 4.2 %.
- **Rugosidad:** número de `SERIE_RA` junto a una «V».
  - Trazos con extremo a < 7h y largo entre 0.8h y 7h; vértice a ≤ 3.5h; vértice común a ≤ 0.25 mm.
  - Lado corto de 0.8 a 2.5h, lado largo de 2 a 7h, razón de 1.8 a 4.5.
  - Ángulo entre 50° y 85°.
- **Tabla de números:** filas con |Δcy| < 0.4h; columnas con |Δcx| < h o |Δx1| < 0.8h. Se descartan 3 o más filas de 3 o más números, o 4 o más filas de 2.
- **Rótulos grandes:** con ≥ 5 alturas, enteros de ≤ 3 cifras con alto > 1.6 × la mediana.
- **Ruido OCR:** con ≥ 10 alturas, NUM < 0.55 × la mediana; una cifra sola < 0.8 × la mediana de las de 2 o más cifras. El docstring dice «media letra» y «4/5».
- **Frases:** número precedido en el mismo renglón (|Δcy| ≤ 0.35h, |Δalto| ≤ 0.25h, hueco < 0.9h) por una palabra.
- **Tolerancias sueltas:** valor tras «±» o «+/-» (0.4h, 1.5h) sin una cifra a la izquierda.
- **Numeración:** enteros en columna (≤ 0.6h), serie ±1 de ≥ 4, paso máximo ≤ 1.3 × el mínimo, mínimo > 0.9h.
- **Filas con fecha:** `FECHA` con |Δcy| < 0.4h y |Δcx| < 25h.
- **Soldadura:**
  1. Tamaños apilados con alineación < h y separación entre 0.6h y 2.4h; «imposible» = `\d+/0+`; con cola «Típ.» se descartan; con línea de cota son cotas.
  2. Tamaño con «Típ.» a un lado (hueco de 0.8h a 10h, |Δcy| < 1.5h) y textos intermedios `DATO_SOLDADURA`.
  3. `soldadura_al_lado`.

**Contenido de símbolos (`_en_simbolos`).**
- Usa `hoja.simbolos` sin las proyecciones.
- La caja se amplía 0.25h; un texto está dentro con fracción ≥ 0.6.
- `_cabe_en`: en un globo `\d{1,3}[A-Z]?`; en un dato `-?[A-Z]{1,2}-?`.
- En un marco GD&T no cuenta la cota básica (`_cota_basica`, ASME Y14.5 §7.2.2.2): giro ≤ 3°, holgura ≤ 2.0h, descentrado ≤ 0.5h.

**`_agrupar_cotas`** (mismo giro ≤ 3°).
- Descarte rápido: separación > largos + 6·g.
- Uniones:
  - **mismo renglón:** dy ≤ 0.45h, hueco ≤ 1.6h con nota o ≤ 0.9h sin ella, y no dos valores;
  - **apilada:** hueco entre −0.3 y 1.6h, dy entre 0.2 y 0.9h, grueso a la derecha ≤ 1.2 × (Inventor: 2.55 frente a 2.40);
  - **par de tolerancias:** bordes a ≤ 0.8h y dy entre 0.6 y 1.6h;
  - **debajo, `NOTA_ABAJO`:** dy entre 0.6 y 1.8h y bordes a ≤ 1.0h;
  - **límite apilado:** mismos decimales, alineación ≤ 0.6h, dy entre 0.7 y 1.35h, gruesos ±0.15h;
  - **prefijo al medio:** hueco entre −0.3 y 1.0h, dy ≤ 0.9h;
  - **arco «⌒»:** dy ≤ 1.0h (ASME Y14.5 §4.5.4).

**`_Renglones`.**
- `_vecino_a`: a ≤ 60g, gruesos ±25 %, distancia entre 0.85g y `hasta`·g, solape ≥ 0.4 o alineación ≤ g.
- `seguir`: hasta 6 renglones con hasta = 2.5. Por encima de 1.8, solo un renglón de agujero (≤ 2.3) o con línea entre ellos. Un renglón con valor solo sigue si es de agujero o tras `CONTINUA`.
- `previo`: `NOTA_ABAJO`, una magnitud con variable, o una palabra sola (solo con R o ⌀); alineación ≤ g.
- `en_parrafo`: 3 o más palabras, o 18 o más caracteres.
- `_renglon_de_cota`: ≤ 48 caracteres, ≤ 8 palabras, sin U+FFFD, sin número solo y sin GD&T.

**Composición.**
- `_componer`: `rosca_ocr`; un texto → `de_texto` o `nota_agujero`; varios → cantidad, prefijo, «⌒» y otros (renglón 0 si |v| < 0.75g), o `armar("cota")`. Al final, el tipo se ajusta por ⌀, R o °.
- `_con_cierre`: |v| ≤ 0.45g, hueco entre −0.3 y 0.9g.
- `_es_cota`: rechaza un 0 sin tolerancia, una nota de 10 o más palabras, un ángulo con 5 o más palabras, un tamaño de pieza, tornillería, «M..X..X..» sin profundidad y 2 o más palabras ajenas a `PALABRAS_AGUJERO`.
- `_sin_escala` y `_con_lineas_de_cota(minimo=3)`.

**Geometría.**
- `_forma`: inclinado con grueso = (altura o 2.5)·1.38; grueso mínimo 0.3.
- **`escala_grafica`:**
  - números que empiezan en 0, mismo renglón (< 0.5h) y alto ±0.3h;
  - pasos iguales a ±1 %, distancias entre x1/1.6 y 1.6·x1;
  - ≥ 2 números y unidad a < 3h; con dos números, a ≤ 40h;
  - normaliza in, ft y mm.
- **`_Lineas`:** completas si la hoja es vectorial o tiene ≥ 1000 segmentos.
  - `_cerca`: radio = largo/2 + 3g; paralelas con |Δv| ≤ 0.1|Δu| y |Δu| ≥ 0.5g.
  - `compartimiento`: paralelas entre 0.4 y 1.3g, lados de −mitad − 1.0g a −mitad + 0.1g, y división − 0.8g.
  - `soldadura_al_lado` (AWS A2.4): giro ≤ 2°, tolerancia 0.12·letra, ventana [x1 − letra, x1 + 6·letra] × ±4·letra, trazos de 0.8 a 3.2 letras.
    - **Filete:** cateto ≤ 1.5·letra e hipotenusa de 0.6 a 1.6.
    - **V:** de 0.35 a 0.95 y sube ≥ 0.6·letra.
  - `paralela` cubre ≥ 0.8; `atraviesa`: |v| ≤ 0.3g y termina en [−L/2 − 1.5g, −L/2 + 0.2g]; `debajo`: v entre 0.35 y 1.1g y solape ≥ 0.8.

**Quién la llama.** `zonas.analizar`, `reglas_dm.preparar_hoja` (segunda pasada, líneas 217-218) y `unidades.py` (`escala_grafica`).

##### `rvp\globos.py` (452 líneas)

**Responsabilidad.** Reconoce los globos de identificación de partes a partir de:
- objetos de Inventor;
- círculos del PDF con un número, simples o partidos (ítem arriba, referencia abajo);
- óvalos de Inventor.

Para `simbolos.py` ofrece funciones de apoyo sobre el detector. Separa además los identificadores de vista y las llamadas de corte.

**Dependencias:** `math`, `re`, `Counter`, `numpy` (obligatorio) e `imagenes` (perezoso).

**Constantes.**
- `NUMERO_GLOBO` = `(?!0+[A-Z]?$)\d{1,3}[A-Z]?`: el ítem 0 no existe.
- `ESCALA_TITULO` = `\b(SCALE|ESCALA|ESC)\b|\bN\.?T\.?S\b|\bSIN\s+ESCALA\b`.

**Funciones.**
- **`_Marco`:** coordenadas del renglón; mismo giro si < 3°.
- **`globos(hoja)`:**
  - .idw: anotaciones «globo» que no están fuera y con `NUMERO_GLOBO`; un globo apilado da un globo por ítem;
  - en otro caso: `circulos_con_numero` sin vista ni corte.
  - Salida: `[{numero, caja, origen "idw"|"vector", referencia}]`.
- **`circulos_con_numero`:**
  - de menor a mayor radio; radio entre 0.002 y 0.03 del ancho;
  - el número debe caber en la elipse con largo ≤ 2.2R;
  - un número, o el único que está arriba (> 0.1R);
  - referencia = lo que queda por debajo de −0.1R;
  - vista si tiene título; corte si tiene referencia y `atraviesa`;
  - los óvalos solo se buscan en hojas vectoriales o de «trazos».
- **`ovalos_con_numero`:**
  - rectas de 0.05 a 20 mm;
  - radio de búsqueda = `hypot(0.3 + 0.08·ancho, 2·alto) + 0.01`;
  - paralelas con |ΔB| ≤ 0.05 + 0.03L, L ≤ ancho + 0.3, centradas a ≤ 0.3 + 0.08·ancho, distancia entre 0.4 y 2.0·alto;
  - extremos iguales a ±0.15; R entre 1.0 y 15.0 mm; centro a ≤ 0.3R; alto ≤ 2R + 0.2; margen de 0.3;
  - no `_cerrada` (0.1 mm, ≥ 0.05 mm);
  - se confirma con `_extremos_en_imagen`: ángulos de −75° a 75° cada 15°, vecindad 3 × 3, trazo en R, adentro 0.6R, afuera 1.4R, contraste ≥ 12 niveles en ≥ 60 % de los puntos.
- **`atraviesa`:** extremos con |d − R| ≤ 0.15R que salen ≥ 0.3R, radiales (coseno ≥ 0.98) y opuestos (180° ± 6°).
- **`numero_y_referencia`:** un solo valor (si hay varios, el de arriba, < centro − 0.1·alto). Si está centrado y su alto es < 0.8 × la caja, no hay referencia.
- **`_titulo_de_vista`:**
  - altura de referencia = mín(altura, 0.45 × el diámetro), o 0.35 × el diámetro;
  - a la derecha (hueco de −0.3R a 1.2R), en la banda [cb − 1.4R, cb + 0.6R];
  - ≥ 4 mayúsculas y alto ≥ 0.8 × la referencia;
  - y además escala debajo (≤ 3·alto), etiqueta de vista o subrayado (≥ 0.5 del largo).

**Quién la llama.** `zonas.analizar`, `vistas` (`identificadores_vista`), `simbolos` y `acotado._libres`.


#### Convenciones comunes (tomadas de los módulos auxiliares)

- **Caja** = `(x0, y0, x1, y1)` en fracciones de 0 a 1 del ancho (x) y del alto (y) de la hoja, con y hacia abajo (comentario de `Caja` en `modelos.py`). Todas las tolerancias "sueltas" como 0.002, 0.01 o 0.03 son por tanto **fracciones de la hoja**, no mm ni pt.
- **`Texto`** (dataclass de `modelos.py`), campos:
  - `texto: str`, `caja: Caja`, `altura_mm: float = 0.0`
  - `origen: str = "pdf"` (pdf | ocr | dxf | idw), `norm: str = ""`, `fuente: str = ""`
  - `rotacion: float = 0.0` (grados, antihorario)
  - `grupo: str = ""` (objeto de origen, p. ej. «SM20» en un .idw)
  - `vista: str = ""`, `fuera: bool = False`, `palabras: list`
  - propiedades `cx`, `cy` y `alto`
- **Campos de `Hoja` que usan estos módulos:**
  - `textos`, `celdas` (cajas de celdas cerradas por líneas), `anotaciones` (`[{id, tipo, textos, caja, origen}]`, los objetos de Inventor)
  - `ancho_mm`, `alto_mm`, `ancho_px`, `alto_px`, `marco`
  - `lineas` (`[(x0, y0, x1, y1, categoría, grupo)]` normalizadas; se descarta todo elemento cuyo primer campo es `str`)
  - `tablas`, `notas`
- **`_alto(t)`** = `max(1e-4, y1 − y0)`: el alto se mide en fracción del alto de la hoja (`base_texto`).
- **`horizontal(t)`**: rotación 0 o 360, o a menos de 3° de 0 (`base_texto`).
- **`agrupar_filas(textos, factor=0.6)`**: junta textos en una fila si `|Δcy| <= factor·min(alto)` y ordena cada fila por x (`base_texto`).
- **`normalizar`**: pasa a mayúsculas, quita tildes, convierte «º» y «°» en «O», deja un solo espacio entre palabras y une las palabras escritas letra por letra (4 letras o más) (`documento.py`).
- **Medidas en x.** En `tablas.py` muchas distancias en x se comparan directamente con múltiplos de `h`, que es un alto en fracción del alto de la hoja, sin convertirlo (p. ej. `25 * h` en `_encabezado`). `notas.py` sí lo convierte con `_relacion(hoja)`: `hx = h · relación`.

---

#### `rvp/tablas.py`

##### Responsabilidad

Detecta y lee las tablas del plano a partir del texto posicionado, las líneas rectas y las celdas cerradas:
- lista de partes, lista de planos y tabla de revisiones;
- otras tablas con título, cuadrículas («TABLE 1: …») y leyendas.

Devuelve, por tabla, su tipo, título, columnas con su clave normalizada, filas por clave, cajas y límites de columna. También busca tablas en dibujos o tablas giradas 90° o 270°.

El docstring del módulo resume estos casos:
- **Encabezado conocido.** Se ubica la fila de encabezado y se toman las filas de encima o de debajo.
- **Celdas cerradas.** Si hay celdas cerradas, los renglones de una misma celda forman una sola fila.
- **Sin celdas.** Los renglones sin clave entre el encabezado y la primera fila van con esa fila.
- **PDF de Inventor.** Las palabras de un mismo rótulo se unen.
- **Rótulos del cajetín.** Los que están pegados a la tabla («VERIFICADO:») no son columnas.
- **Dos tablas lado a lado.** Se separan donde vuelve a empezar la secuencia de rótulos: una tabla tiene una sola columna de ítem o de revisión.
- **Bordes dibujados.** Lo que empieza al otro lado de un borde no es de la tabla, salvo el texto que desborda una celda. Tampoco lo es un renglón más allá de la línea que cierra la tabla (p. ej. «24. MARCO DE SOPORTE LARGO»). Entre las líneas de columna sí es de la tabla.
- **Sin líneas entre columnas.** El corte va en el hueco que dejan los datos.
- **Título partido.** Es el renglón junto al encabezado o junto a la última fila; «VER LISTA DE PARTES DEL PLANO …» no es título.
- **Tabla de revisiones.** Cada fila lleva `_responsables`. Una revisión leída por OCR corrige I y O por 1 y 0 («ABI» → «AB1»).
- **Cuadrículas.** Llevan encabezado y título; una leyenda no tiene encabezado.
- **Giro.** Si el dibujo o una tabla está girado (90° o 270°), las tablas se buscan en ese sistema y sus cajas se devuelven en el de la hoja.
- **Celdas.** Cada tabla deja en `celdas` las cajas de sus celdas: sus números no son cotas.
- **Ítem probable.** En una lista leída por OCR, la fila `_sin_item` que queda entre los ítems n−1 y n+1 lleva `_item_probable` = n, como inferencia.

##### Dependencias

- **Bibliotecas estándar:** `re`, `bisect` (`bisect_left`, `bisect_right`) y `dataclasses.replace`.
- **Bibliotecas externas:** ninguna. No usa fitz/PyMuPDF, cv2 ni numpy.
- **Módulos internos de rvp:**
  - `base_texto`: `_alto`, `_unir`, `agrupar_filas`, `horizontal`, `renglones_texto`, `del_grupo`, `_solapa`
  - `documento`: `normalizar`
  - `extraccion`: `CAMPOS` (se importa como `CAMPOS_CAJETIN`) y `PATRON_FECHA` (que es `fechas.PATRON`)
  - `modelos`: `Texto`
  - `vision`: `PALABRAS_ROTULO`, `coincide`, `contiene`, `expandir`, `union`

##### Constantes y patrones

**`COLUMNAS`** relaciona cada clave de columna con su regex. Se aplica sobre `norm` con `re.match`. Hay 19 claves:

- `item`: `^(ITEM|ITEM\s*(N.?\.?|#)|N.?\s*ITEM|ITEMS?|ITE\s?M?|FIND\s*N.?\.?)$`
- `cantidad`: `^(Q['’]?TY\.?|CANT\.?|CANTIDAD|QUANTITY|CANTI|Q['’]?TY\.?\s*REQ['’]?D\.?|CANT\.?\s*REQ\.?|(Q['’]?TY\.?|CANT\.?|CANTIDAD)\s*(PER|POR|/)\s*(ASSY|ASSEMBLY|CONJUNTO|ENSAMBLE|UNIT|UNIDAD)\.?)$`
- `parte`: `^(PART\s*(NUMBER|NO\.?|N.|#|NAME)?|PART|P/N|COMPONENTES?|COM\s?ONENTE|PARTE|DENOMINACION|(N.?\.?|NUMERO)\s*DE\s*PARTE|NOMBRE\s*DE\s*(LA\s*)?PARTE|DWG\.?\s*N.?|PLANO\s*N.?|N.?\s*DE\s*PLANO|DRAWING\s*(NO\.?|NUMBER))$`
- `descripcion`: `^((DESCRIPTION|DESCRIPCION|DESCRI\s?CION)(\s+(OF|DEL?|DE\s+LA)\s+(CHANGES?|CAMBIOS?|REVISION))?|REVISION\s+DESCRIPTION)$`
- `material`: `^MATERIAL(ES)?$`
- `especificacion`: `^(SPECIFICATIONS?|ESPECIFICACION(ES)?|NORMA)$`
- `stock`: `^(‹SIGLA›\s*STOCK\s*N.?|STOCK\s*N.?|N.?\s*DE\s*INVENTARIO|INVENTARIO)$`. ‹SIGLA› es la sigla de la organización; el regex textual va en «Datos internos».
- `observaciones`: `^(REMARKS|OBSERVACION(ES)?|COMMENTS?)$`
- `peso`: `^(((UNIT|TOTAL)\s*)?(WEIGHT|WT\.?)|PESO(\s*(UNITARIO|TOTAL))?)$`
- `revision`: `^(REV\.?|REVISION)$`
- `fecha`: `^(FECHA|DATE)$`
- `disenado`: `^(DISENADO|DESIGNED)$`
- `dibujado`: `^(DIBUJADO|DIS\./VER\.?|DIB\./VER\.?|DRAWN|DRN\.?|DIB\.?|DIS\.)$`
- `verificado`: `^(VERIFICADO|CHECKED|CHK['’]?D?\.?|CKD\.?|VER\.?)$`
- `revisado`: `^(REVISADO|REVIEWED)$`
- `presentado`: `^(PRESENTADO|SUBMITTED)$`
- `aprobado`: `^(APROBADO|APROB\w{0,2}\.?|APPROVED|APPR\.?|APP['’]?D\.?|APVD\.?|PRES\.|PRES\./APROB\.?)$`
- `torque`: `^TORQUE.*`
- `diametro`: `^DIAMETER.*`
- `ubicacion`: `^(LOCATION|UBICACION)$`

Según el comentario, incluye variantes que deja el OCR cuando pierde la «p» o la «t» («Descri ción», «Com onente», «Íte»). Las claves de personas usan los mismos nombres que los campos del cajetín (`extraccion.CAMPOS`).

**Otras constantes:**

- **`PERSONAS`** = `("disenado", "dibujado", "verificado", "revisado", "presentado", "aprobado")`
- **`TITULO_LISTA`** = `\b(LISTA(?:DO)?\s+DE\s+PARTES|PARTS\s+LIST|BILL\s+OF\s+MATERIALS?|LISTA(?:DO)?\s+DE\s+MATERIALES)\b`
- **`CLAVE_FILA`**:
  - `"revision"`: `^[A-Z0-9]{1,3}$`
  - `"item"`: `^\d{1,3}[A-Z]?(\s*[,;]\s*\d{1,3}[A-Z]?)*$`. Una fila de una tabla de torques puede citar varios ítems («1H, 2F»).
- **`IDENTIDAD`** = `("item", "revision")`: columnas que identifican cada fila; una tabla tiene una sola.
- **`PRIORIDAD_CLAVE`** = `("item", "revision", "cantidad", "parte", "descripcion")`
- **`ENLACE`** = `(DE|DEL|LA|LAS|LOS|EL|POR|PARA|Y|EN|OF|THE|PER|FOR|AND|IN|ON|TO|&|/)`: palabras de enlace; un rótulo no termina en ellas.
- **`NUMERICO`** = `[\d\s.,:/xX×±+\-⌀Ø()]+`
- **`TITULO_TABLA`** = `^(TABLE|TABLA|CUADRO)\b`
- **`GDT`** = `[ⓂⓁⓈⓅⒻⓊⓉ⌖⏥⌭⌯⌒⌓⟂∥∠⏊↗⌰]`: símbolos de un marco de tolerancia geométrica.
- **`LEYENDA`** = `\b(LEGENDS?|LEYENDAS?|SIMBOLOGIA|NOMENCLATURA|ABBREVIATIONS?|ABREVIATURAS?)\b`
- **`ROTULO_LEYENDA`** = `(SYMBOLS?|SIMBOLOS?|CODES?|CODIGOS?|ABBREVIATIONS?|ABREVIATURAS?|SIGLAS?|DESCRIPTION|DESCRIPCION|MEANING|SIGNIFICADO)\s*:?`
- **`ROTULOS_CAJETIN`**: todas las `etiquetas` de `extraccion.CAMPOS`, es decir, los regex de los rótulos de los campos del cajetín.
- **`vision.PALABRAS_ROTULO`** (importado y usado en `_tablas_de_celdas`): `\bPLANO\b`, `\bDIBUJ`, `\bREVISAD`, `\bREVISO\b`, `\bAPROB`, `\bESCALA\b`, `\bFECHA\b`, `\bPROYECTO\b`, `\bHOJA\b`, `\bTITULO\b`, `\bDISEN`, `\bCONTRATO\b`, `\bREV\b`, `\bSCALE\b`, `\bDRAWN\b`, `\bCHECKED\b`, `\bAPPROVED\b`, `\bSHEET\b`, `\bDATE\b`, `\bLAMINA\b`.

##### Clases

- **`_Lineas(lineas=())`**: índice de rectas horizontales y verticales, ordenadas para buscarlas con `bisect`.
  - Una recta es horizontal si `|y0 − y1| < 1e-4` y vertical si `|x0 − x1| <= 1e-4`.
  - `horizontales(ya, yb)` devuelve las `(y, x0, x1)` con `ya <= y <= yb`.
  - `verticales(xa, xb)` devuelve las `(x, y0, y1)` con `xa <= x <= xb`.
  - Según el docstring, existe porque un PDF de Inventor trae cientos de miles de trazos.
  - `_indice(lineas)` envuelve una lista en `_Lineas` si hace falta.
- **`_HojaGirada(hoja, giro)`**: vista de la hoja en el sistema del dibujo girado; no modifica la hoja.
  - Los textos pasan por `_girar_caja`. Si su rotación está a menos de 3° de `giro` quedan con `rotacion=0.0`; si no, con `(rotacion − giro) % 360`.
  - Gira las líneas con `_girar_linea` (descarta las que empiezan con `str`) y las celdas con `_girar_caja`.
  - Intercambia `ancho_mm` y `alto_mm`, y deja `anotaciones = []`.

##### Funciones (qué hace cada una, con sus números)

**Rótulos y claves**

- **`_revision_ocr(valor)`**: corrige una revisión leída por OCR.
  - Aplica `strip()` y `rstrip(".")`.
  - Solo actúa si el valor cumple `[A-Za-z0-9|]{1,3}`.
  - Pasa `l` y `|` a `1`, luego a mayúsculas, y luego `I` a `1` y `O` a `0`.
  - El docstring cita ASME Y14.35: las letras I y O no se usan como revisión.
  - Una celda con fecha no se toca.
- **`clave_columna(texto_norm)`** (pública): devuelve la primera clave de `_claves_rotulo` o `None`.
- **`_claves_rotulo(t)`**: quita `" :/"` de los extremos.
  - Si el texto entero tiene clave simple, devuelve esa.
  - Si tiene «/», devuelve la clave de cada parte (`DESIGNED/CHECKED` da disenado y verificado).
  - Basta que una parte no sea rótulo para devolver `[]` (p. ej. «SPRING/TORQUE ARM»).
- **`_clave_simple(t)`**: prueba los patrones de `COLUMNAS` con `re.match`.
  - Acepta un rótulo de persona seguido de `BY` o `POR` (`(.+?)\s+(BY|POR)`).
  - Acepta una unidad o aclaración corta entre paréntesis (`(.+?)\s*\([A-Z ./\-]{1,12}\)`, como «QTY (EA)» o «PESO (KG)»), de forma recursiva.
- **`_firmas_del_cajetin(tabla)`**: devuelve True si la tabla es de `tipo == "tabla"` y uno de sus rótulos de persona termina en «:» y va seguido de una columna sin clave, es decir, de un nombre. Así se descarta la fila de firmas del cajetín tomada como encabezado.
- **`_solo_personas(claves)`**: True si las claves, además de `None` y `"fecha"`, son solo de `PERSONAS`; son rótulos del cajetín.
- **`_rotulo_entero(t, grupo, lineas)`**: clave del rótulo completo al que pertenece una palabra.
  - Las palabras de su renglón tienen `|Δcy| < 0.5·h`.
  - Se unen mientras el hueco esté entre `−0.3·h` y `0.8·h` y no haya una línea vertical entre ellas.
- **`_rotulo_de_campo(t, de_revision)`**: un rótulo vecino es campo del cajetín si termina en «:». También lo es si es de persona o fecha y la tabla no tiene columnas de personas ni de revisión.
- **`_unir_palabras(cab, lineas)`**: une los rótulos de varias palabras (Inventor: «PART» «NUMBER»).
  - Solo actúa si `_limites_columnas` encuentra verticales.
  - Dos palabras están juntas si el hueco está entre `−0.3·h` y `0.8·h` (con h el mayor de los dos altos) y `|Δcy| < 0.5·h`.
  - Se unen si además no hay línea entre ellas y se da uno de tres casos: ninguna de las dos es rótulo, hay una palabra de `ENLACE` al final del grupo o sola, o juntas forman un rótulo.
- **`_en_frase(t, renglon, lineas)`**: True si la palabra forma parte de una frase. Tiene al lado una palabra sin clave a un hueco de `−0.3·h` a `0.8·h`, sin línea entre ellas, y juntas no forman un rótulo. Ejemplo: «VER» de «VER PLANO …» no es «VER.» de verificado.

**Encabezado**

- **`_encabezado(fila, lineas)`**: rótulos de una sola tabla dentro de una fila.
  - **Tramos de borde.** Toma las horizontales con y entre `y0 − 1.5·h` e `y1 + 1.5·h`, quedándose con las que están en `[y0 − 1.5h, y0 + 0.2h]` o en `[y1 − 0.2h, y1 + 1.5h]`. Redondea y a 3 decimales.
  - **Unión de tramos.** Une los tramos con la misma y separados por un hueco de hasta `0.01` si todo el texto es OCR, o `0.002` si no.
  - **Mejor tramo.** Elige el de más rótulos y, a igualdad, el más angosto. Exige 2 rótulos o más.
  - **Vecinos.** Agrega rótulos vecinos a menos de `25·h` del grupo. No toma los que están bajo otros tramos ajenos (a más de `0.002` del borde, y solo si no es OCR) ni los que son `_rotulo_de_campo`.
  - **Sin líneas.** Parte la fila donde el hueco es mayor que `25·h` y toma el grupo con más rótulos.
  - Termina siempre con `_recortar(_una_tabla(...))`.
- **`_una_tabla(grupo, lineas)`**: separa dos tablas lado a lado.
  - Si una clave de `IDENTIDAD` aparece 2 veces o más (confirmada con `_rotulo_entero`), parte el grupo.
  - El corte va antes de la próxima aparición de la primera clave del grupo, entre cada par de apariciones.
  - Se queda con la parte que tiene más rótulos.
- **`_recortar(grupo)`**: quita textos de los extremos.
  - Con OCR, recorta al tramo entre el primer y el último rótulo con clave.
  - Si no es OCR, solo actúa en una tabla de revisiones (clave `revision` y ninguna de `item`, `cantidad` o `parte`): quita de los extremos los textos que cumplen `ROTULOS_CAJETIN`, como «HOJA» o «TAMAÑO:».
  - El docstring menciona el formato de revisiones de la organización de 2025.

**Límites de columna y celdas**

- **`_limites_columnas(lineas, x0, x1, y0, y1)`**: abscisas de las verticales en `[x0 − 0.004, x1 + 0.004]` que cruzan la altura media del encabezado. Funde las que quedan a `0.0015` o menos.
- **`_borde_exterior(lineas, cab, y0, y1, lado)`**: busca el borde lejano de una columna ancha.
  - Toma la primera vertical, a hasta `0.25` más allá del rótulo del extremo, que cruce el encabezado.
  - Solo vale si una horizontal del encabezado (en `[y0 − 1.5h, y1 + 1.5h]`) termina a `0.003` o menos de ella.
- **`_celda_de(celdas, x, y)`**: la celda más chica que contiene el punto.
- **`_linea_entre(lineas, a, b)`**: True si hay una vertical entre dos textos (con un margen de `1e-4`) que cruza su y media.
- **`_con_desbordes(renglon, dentro, lineas)`**: agrega de forma iterativa los textos del renglón pegados a uno de la tabla. El hueco debe estar entre `−0.5·h` y `1.5·h` y no puede haber una vertical entre ellos.
- **`_unir_por_celdas(candidatas, celda_de, clave_fila, k_clave, columna_de, banda=None)`**: une los renglones de una misma fila usando la celda de la clave.
  - Descarta las celdas de clave más altas que `8·h`.
  - `banda` alarga la celda hasta el fondo de la fila.
  - No usa una celda que abarque otra clave.
  - Un renglón sin clave se une a la única fila cuya celda contiene su cy.
  - Con OCR, no se une si trae `cantidad` o `fecha` que la fila ya tiene.
  - La fila resultante guarda `celda`.
- **`_separar_fecha(celdas_f)`**: si la celda de revisión cumple `([A-Z0-9]{1,3})\s+(.+)`, no hay fecha y el resto cumple `PATRON_FECHA`, mueve el resto a `fecha`.
- **`_unir_renglones(grupo)`**: junta las celdas de varios renglones en orden de cy. El primero da la altura y la posición.
- **`_cuerpo(filas, i_enc, x0, x1)`**: textos de las filas seguidas al encabezado, dentro de `[x0 − 0.01, x1 + 0.01]`.
  - Avanza hacia arriba y hacia abajo y se corta cuando `|Δcy| > 2.6·max(h)`.
  - Devuelve el lado con más filas.
- **`_hueco_entre(cuerpo, a, b, h)`**: corte entre dos columnas sin línea. Toma el mayor hueco de los datos entre los centros de los dos rótulos, si mide `0.6·h` o más. Si no hay hueco, usa el punto medio entre los rótulos.
- **`_tipo(claves, todas, columnas, titulo)`**: clasifica la tabla; ver §1.6.D.
- **`_responsables(textos, claves, columna_de)`**: nombres de las columnas de `PERSONAS`, uno por renglón (`agrupar_filas`) de cada celda.

**Tablas**

- **`_tabla_de_textos(textos, lineas=(), estricta=False, celdas=())`**: el núcleo de la lectura; ver §1.6.C.
- **`_continuacion(textos, plantilla)`**: tabla sin encabezado que continúa otra (objetos .idw), con los límites de la plantilla.
  - El primer renglón de un solo texto que no empieza con un dígito es el título.
  - Cada texto va a la columna donde cae `caja[0] + 0.001`.
  - Si la plantilla tiene `item` y el renglón no lo trae, el renglón se une al anterior.
- **`_filas_de_celdas(celdas, tol_x, tol_y)`**: agrupa las celdas con el mismo borde de arriba y de abajo (a `tol_y` o menos).
  - Parte en tramos donde el hueco entre celdas supera `tol_x`.
  - Devuelve `[(x0, y0, x1, y1, [celdas])]` de arriba hacia abajo.
- **`_mismas_columnas(a, b, tol_x)`**: igual número de celdas y bordes x0 y x1 a `tol_x` o menos.
- **`_texto_celda(textos)`**: texto de una celda, renglón por renglón.
- **`_titulo_cuadricula(...)`**: título de una cuadrícula; ver §1.6.E.
- **`_claves_leyenda(n)`**: con `n == 1`, `["descripcion"]`; si no, `["simbolo", "columna_2", …, "columna_{n-1}", "descripcion"]`.
- **`_tablas_de_celdas(hoja, libres, ocupadas)`**: cuadrículas y leyendas; ver §1.6.E.

**Giro**

- **`_girar_caja(caja, giro)`**:
  - Con 270 y −90: `(y0, 1−x1, y1, 1−x0)`.
  - Con 90 y −270: `(1−y1, x0, 1−y0, x1)`.
- **`_girar_linea(ln, giro)`**:
  - Con 270: `(ya, 1−xa, yb, 1−xb, …)`.
  - Con cualquier otro: `(1−ya, xa, 1−yb, xb, …)`.
- **`_girar_tabla(t, giro)`**: devuelve al sistema de la hoja `caja`, `encabezado_caja`, el `_caja` de cada fila y `celdas`. Agrega `giro` y pone `limites = None`, porque los límites valen solo en el sistema del dibujo.
- **`_giro_del_dibujo(hoja)`**: devuelve 90 o 270 si al menos 8 textos (no `fuera`), y al menos el 30 % de todos, están a menos de 3° de ese giro. Devuelve `None` si la hoja tiene `anotaciones`.
- **`_giros_con_tablas(hoja)`**: el giro del dibujo. Si no lo hay y no hay anotaciones, los giros 90 o 270 en los que hay 3 claves de columna distintas o más con esa rotación (a menos de 3°).

**Orquestación**

- **`_seguidos(filas)`**: texto siguiente y anterior de cada texto en su renglón, si el hueco está entre `−0.5·h` y `1.5·h`. Distinto del `_seguidos` de `notas.py`.
- **`_tablas_orientadas(hoja)`**: lee todas las tablas en una orientación; ver §1.6.B.
- **`tablas(hoja)`** (pública): ver §1.6.A.

##### Algoritmos paso a paso

**A. `tablas(hoja)`**

1. `salida = _tablas_orientadas(hoja)`.
2. Para cada giro de `_giros_con_tablas(hoja)`: lee `_tablas_orientadas(_HojaGirada(hoja, giro))` y devuelve cada tabla al sistema de la hoja con `_girar_tabla`.
3. Agrega una tabla girada solo si su `caja` no se solapa (`_solapa`) con la de ninguna tabla ya leída.

**B. `_tablas_orientadas(hoja)`**

1. Indexa las rectas con `_Lineas` y toma `celdas = hoja.celdas or []`.
2. **Objetos de Inventor.** Para cada anotación de tipo `lista_partes` o `tabla`:
   - ejecuta `_tabla_de_textos` con los textos del grupo (`del_grupo`), las líneas del mismo objeto (`len(ln) > 5 and ln[5] == id`) y `celdas`, con `estricta=False`;
   - quita `_secciones`;
   - pone `origen = a.get("origen", "idw")` e `id`.
   - Si no sale tabla, queda pendiente.
3. **Pendientes.** Se leen con `_continuacion` contra la primera tabla con `limites` cuyo solape horizontal supere `0.7 ×` el ancho del pendiente.
4. **Texto libre** (PDF, OCR o el formato de hoja del .idw): textos horizontales no usados, agrupados con `agrupar_filas`, con su siguiente y anterior según `_seguidos`. Para cada fila:
   - a. Exige 3 claves de columna distintas o más entre los textos restantes y también en el `_encabezado` resultante.
   - b. **Región:** textos con cx en `[x0 − 0.03, x1 + 0.03]` (o que cruzan ese intervalo) y `|cy − fila.cy| < 80·h`. Se amplía con las palabras encadenadas a izquierda y derecha.
   - c. Ejecuta `_tabla_de_textos(region, indice, estricta=True, celdas=celdas)`.
   - d. **Aparta y reintenta** si la tabla es `_solo_personas`, es `_firmas_del_cajetin` o su encabezado (ampliado `0.001`) no contiene ningún rótulo de `cab`. Los textos de ese encabezado quedan «apartados» y se vuelve a buscar.
   - e. **Corta** si el encabezado se solapa con otra tabla ya leída, o si la tabla no tiene filas y ya hay en esa fila otra tabla del mismo tipo.
   - f. **Acepta** la tabla y sus `_secciones` con `origen = "texto"`. Marca como usados los textos de las filas, de las secciones (ampliadas `0.001`) y del encabezado. Si no se marcó nada nuevo, corta.
5. **Cuadrículas.** Agrega `_tablas_de_celdas(hoja, libres no usados, cajas de las tablas ya leídas)`.

**C. `_tabla_de_textos` (lectura de una tabla con encabezado)**

1. Toma solo los textos horizontales y forma las filas con `agrupar_filas` (factor 0.6).
2. **Fila de encabezado.** Descarta rápido las filas con no más rótulos que `max(mejor, 1)`. Al resto le aplica `_encabezado` y cuenta sus rótulos. Elige la de más rótulos y exige 2 o más; si no, devuelve `None`.
3. `cab = _unir_palabras(_encabezado(fila_enc))`, con su extensión `x0..x1`.
4. **Rótulos apilados.** Son rótulos de otras filas con `|Δcy| <= 2.2·h` (si toda esa fila es OCR) o `1.8·h`, con cx en `[x0 − 0.02, x1 + 0.02]` y que no forman parte de una frase (`_en_frase`). Se agregan a `cab` y quedan excluidos de los datos.
5. **Bordes.**
   - `bordes = _limites_columnas(lineas, x0 − 0.03, x1 + 0.03, y0, y1)`.
   - Si algún rótulo queda fuera de los bordes, se busca su `_borde_exterior` del lado que corresponda.
   - Estos son los «bordes reales» (`lineas_reales`).
6. **Columnas.**
   - Dos rótulos son de la misma columna si su solape horizontal supera `0.5 ×` el ancho del más angosto, como «Rev.» sobre «Fecha».
   - La clave de la columna se elige por `PRIORIDAD_CLAVE`.
   - Un rótulo sin clave da una clave con el texto: `re.sub(r"\W+", "_", norm.lower())`.
   - El nombre de la columna une las líneas con « / » y quita la «/» final («DESIGNED / CHECKED»).
7. **Límites con bordes.** Si hay rótulos más allá de los bordes, se agrega `x0 − 0.001` o `x1 + 0.001`. Con 2 bordes o más, para cada intervalo:
   - Si está vacío, el encabezado es todo OCR, el intervalo no es el primero ni el último y mide más de `0.01`, se crea una columna «(sin título)» con clave `sin_titulo_{k}`.
   - Si tiene varios rótulos, se parte en `_hueco_entre` usando el `_cuerpo`.
   - Hacen falta 2 columnas o más; si no, se trata como tabla sin límites.
8. **Límites sin líneas.** Los cortes van en `_hueco_entre`, y los extremos son `x0 − 1` y `x1 + 1`.
9. **Segunda clave de identidad.** Si se repite `item` o `revision`, la segunda lleva el sufijo `_2`.
10. **Pertenencia a la tabla.**
    - `margen = 0.01`.
    - `borde_izq` y `borde_der` solo cuentan si son bordes reales y el texto no es OCR.
    - La izquierda de un texto es `caja[0] + min(0.002, ancho/4)`.
    - `en_la_tabla`: cx dentro de `[x0 − 0.01, x1 + 0.01]` y la izquierda del texto dentro de los bordes.
    - `columna_de`: el intervalo que contiene la izquierda del texto o, si ninguno, la columna de centro más cercano.
11. **Renglones candidatos** (todos salvo el encabezado):
    - Un renglón de un solo texto que cumple `\b(LIST|LISTA|TABLE|TABLA|PARTS|PARTES|ITEMS)\b` es candidato a título.
    - Al resto se le aplica `_con_desbordes` y su texto se reparte por columna.
    - La revisión se corrige con `_revision_ocr` si sus textos son todos OCR.
12. **Clave de fila:** `item` o `revision`, la primera que exista.
13. **`celda_de(t)`**: la celda cerrada o, si no hay, la franja entre la horizontal más baja de las de arriba (de `cy − 10·h` a `caja[1] + 0.2·h`) y la más alta de las de abajo (de `caja[3] − 0.2·h` a `cy + 10·h`), dentro de los límites de la columna.
14. **`banda(c, h)`**: alarga la celda hasta el fondo de la celda más alta que empieza a la misma altura (`|Δy0| <= 0.3·h`), con un fondo de hasta `o[1] + 8·h` y centro dentro de la tabla.
15. **Unión por celdas y fechas.** Se ejecuta `_unir_por_celdas`. Si la clave es la revisión, también `_separar_fecha`. La celda del rótulo de la clave (`celda_enc`) es la unión de las celdas de sus rótulos apilados.
16. **Predicados:**
    - `valida`: la clave cumple `CLAVE_FILA`.
    - `cruza`: un renglón de un solo texto que pasa más de `0.5·alto` por encima de un corte de columna.
    - `abarca`: los textos del renglón pasan más de `0.5·h` por encima de un corte de columna.
    - `apilado`: sin clave, sin cantidad ni fecha y sin `cruza`. Además lo separa del encabezado una horizontal que cruza `[x0, x1]`, o queda a más de `1.5·max(h)`.
    - `entre_columnas`: todas las líneas de columna reales (no OCR) pasan por la cy del renglón, con margen `±0.001`.
    - `entre_bordes`: los dos bordes pasan por la cy.
    - `fuera_del_borde`: no OCR, con los dos bordes, y ni `entre_columnas` ni `entre_bordes`. Exige una horizontal de borde a borde (`tol = 0.003`) entre la fila anterior y esta, y que no haya otra horizontal de borde a borde del otro lado, a hasta `1.5·h` más allá del renglón.
17. **Recorrido de filas, por arriba (−1) y por abajo (+1) del encabezado**, en orden de distancia:
    - **`pegada`:** las celdas de la fila anterior y de esta se tocan dentro de `max(d.h, fila_enc.h)`.
    - **Corte por distancia:** si no está pegada y el hueco supera `3.2·max(h)` (primera fila) o `2.6·max(h)` (siguientes), se corta. La excepción es el modo estricto con clave y una fila `entre_columnas`.
    - **Modo estricto con clave**, caso por caso:
      - Fila válida: si está `fuera_del_borde`, se corta. Si hay pendientes a `1.8·max(h)` o menos, se une con ellos. Luego se toma.
      - Antes de la primera fila: un renglón `apilado` queda pendiente (hasta 3) y suma a `saltados`.
      - Con `clave_fila == "item"`, un renglón sin clave que cruza columnas es un título de sección (`seccion=True`).
      - Un renglón sin clave a hasta `1.8·h` es continuación, salvo que esté `fuera_del_borde` o que `abarca` y cumpla `TITULO_LISTA`; esos se ignoran.
      - Un renglón sin clave lejano pero `entre_columnas` queda pendiente (hasta 3).
      - Cualquier otro caso corta.
    - **Modo no estricto:** toma todo lo que está dentro de la distancia.
    - Al final se quitan las «secciones» sin filas válidas debajo: eran una nota bajo la tabla.
    - **Puntaje:** `(número de filas válidas, −saltados)`; gana el lado mayor.
18. **`armar`** (por sección):
    - Con OCR, las filas se ordenan por cy.
    - Con OCR y clave `item`, una fila sin ítem pero con cantidad se marca `_sin_item = "sí"`.
    - Con OCR, se descarta lo que esté sin clave antes de la primera fila.
    - Una fila sin clave se une a la anterior.
    - Una fila `_sin_item` entre los ítems a y b con `|a − b| == 2` recibe `_item_probable = (a + b) // 2`.
    - Con OCR y filas por encima del encabezado, se invierte el orden: según el comentario, se conserva el orden desde el encabezado porque lo usa el criterio H-08.
19. **Título.**
    - Primero, el candidato a título más cercano, a `3.5·h_enc` o menos del encabezado o de una fila.
    - Si no lo hay, el renglón dentro de la tabla que cumple `TITULO_LISTA`, a `3.5·h_enc` o menos del encabezado o de la última fila, y que no es parte de una fila con clave. En ese caso se quitan las filas a `0.3·h` o menos de él.
20. **Tipo**: `_tipo`; ver el punto D.

**D. `_tipo(claves, todas, columnas, titulo)`**

- **`lista_partes`** si se cumple alguna de estas condiciones:
  - hay `item` y además `parte` con `cantidad` o `descripcion`;
  - hay `item` junto con `cantidad` y `descripcion`;
  - hay `cantidad`, `parte` y `descripcion`;
  - el título cumple `\b(LISTA(?:DO)?\s+DE\s+PARTES|PARTS\s+LIST|BILL\s+OF\s+MATERIALS?)\b` y hay 2 claves o más.
- **`lista_planos`**: una columna con clave `parte` cuyo `norm` cumple `DWG|PLANO|DRAWING`, y además hay `material` entre las claves.
- **`revisiones`**: hay `revision` en las claves (incluidas las apiladas), no hay `item` ni `cantidad`, y hay `descripcion`, o bien `fecha` junto con alguna clave de persona.
- **`tabla`**: en cualquier otro caso.

**E. Cuadrículas: `_tablas_de_celdas(hoja, libres, ocupadas)`**

1. Requiere `len(hoja.celdas) >= 6` y `ancho_mm` y `alto_mm`.
2. `tol_x = 1.2 / ancho_mm`, `tol_y = 1.2 / alto_mm`: bordes a menos de 1,2 mm son la misma línea.
3. Asigna los textos libres (horizontales y no `fuera`) a su celda con `_celda_de` y arma los tramos con `_filas_de_celdas`.
4. **Primera fila.** Un tramo con 2 celdas o más y sin otro tramo de las mismas columnas encima (a `2·tol_y` o menos). Se baja mientras haya exactamente un tramo debajo (a `2·tol_y` o menos, con solape) con las mismas columnas. Hacen falta 2 filas o más. Se descarta si la caja, reducida en `0.001`, se solapa con algo ya ocupado.
5. **`_titulo_cuadricula`:**
   - Primero, una celda única pegada encima (a `2·tol_y` o menos) con el mismo ancho (a `tol_x` o menos).
   - Si no, un renglón (`renglones_texto`) de textos a `2·h` o menos de los costados que no esté dentro de la caja. Debe estar a `2.5·h` o menos arriba o abajo. Sirve si cumple `TITULO_TABLA` o `LEYENDA`, o si está arriba y centrado (`|Δcx| <= 0.25 ×` el ancho).
   - `h` es el mayor alto de los textos de la primera fila, o `0.01` si no hay ninguno.
6. **Leyenda:** el título cumple `LEYENDA` y ninguna celda de la primera fila es completa `ROTULO_LEYENDA`. Entonces no hay encabezado y las claves salen de `_claves_leyenda`.
7. **Si no es leyenda, la primera fila es el encabezado.** Se descarta en cualquiera de estos casos:
   - falta un rótulo después del primero;
   - el primero está vacío y hay menos de 3 columnas;
   - algún rótulo es solo `NUMERICO`;
   - ningún rótulo tiene `[A-Z]{3,}`;
   - algún rótulo tiene un símbolo `GDT`;
   - algún rótulo cumple `PALABRAS_ROTULO` o es de persona (lo leen `cajetin.py` y las revisiones);
   - hay menos de 2 filas de datos y no hay título, o el título no es `TITULO_TABLA` y los rótulos son de `ROTULOS_CAJETIN`.
   - La clave es `clave_columna`, o el texto pasado a clave, o `"columna"`. Las repetidas reciben `_2`, aplicado tantas veces como haga falta.
8. **Llenado:** se descarta si las celdas con valor son menos del `0.5 ×` de filas por columnas.
9. **Salida:**
   - `tipo` = `"tabla"` si es leyenda; si no, `_tipo(...)`.
   - `origen = "celdas"` y `leyenda = True` en las leyendas.
   - `limites` = (x0, x1) de cada celda de la primera fila.
   - `celdas` = todas las celdas de la cuadrícula más la del título.

##### Entradas y salidas

- **Entrada de `tablas(hoja)`:** un objeto `Hoja` (`textos`, `lineas`, `celdas`, `anotaciones`, `ancho_mm`, `alto_mm`).
- **Salida:** `list[dict]`, una entrada por tabla:
  - `tipo: str`: `"lista_partes"`, `"lista_planos"`, `"revisiones"` o `"tabla"`.
  - `titulo: str` y `columnas: list[str]` (nombres mostrados, p. ej. «DESIGNED / CHECKED»).
  - `claves: list[str]` (clave por columna, con sufijos `_2` y `sin_titulo_k`).
  - `claves_todas: list[str]`: claves de `COLUMNAS` presentes, incluidas las de rótulos apilados.
  - `filas: list[dict]`. Cada fila lleva:
    - `{clave: texto}` por columna y `_caja`;
    - en las revisiones, `_responsables: list[str]`;
    - con OCR, `_sin_item: "sí"` y `_item_probable: str` cuando corresponda.
  - `caja`, `encabezado_caja` (puede ser `None` en secciones y continuaciones) y `limites: list[(a, b)]` (`None` si la tabla estaba girada).
  - `celdas: list[Caja]`.
  - `origen`: `"texto"`, `"celdas"` o el de la anotación (por defecto `"idw"`).
  - Opcionales: `id` (.idw), `continua` (título de la tabla que continúa), `leyenda: True` y `giro: 90|270`.
- Las tablas internas `_secciones` (títulos de sección dentro de una lista) se devuelven como tablas aparte, con `encabezado_caja = None` y `continua = título`.

##### Versiones

No consta ninguna mención de versión («2.4», «2.7.3», «2.7.4» ni otra) en docstrings ni comentarios. Lo busqué con «versión», «v\d» y números de 2.4 a 2.7. Las únicas referencias normativas son ASME Y14.35 (`_revision_ocr`) y un «formato … 2025» de la organización (`_recortar`).

##### Quién lo llama

- `zonas.py` importa `CLAVE_FILA`, `COLUMNAS`, `PRIORIDAD_CLAVE`, `clave_columna` y `tablas`. Según su docstring, el módulo «mantiene los nombres de siempre».
- `zonas.analizar(hoja)` ejecuta `hoja.tablas = tablas(hoja)` antes que las notas.
- `zonas.analizar` lo llama `reglas_dm.preparar_hoja(ctx, hoja, criterios)` (línea 210), después de `estructura.completar(hoja)`, que arma las celdas desde las líneas en las hojas vectoriales, y antes de `cajetin.leer`.
- Ningún otro módulo de rvp importa `tablas` directamente ni usa esos nombres a través de `zonas`.
- **Quién usa la salida:**
  - `partes.py`, `reglas_dm.py` y `reporte.py` usan `_responsables`.
  - `partes.py` y `reglas_dm.py` usan `_sin_item`; `reglas_dm.py` usa además `claves_todas`.
  - `notas._listas_sin_cabecera` usa `hoja.tablas[*]["caja"]`.
  - Según el docstring de `cajas_celdas`, `acotado.py` usa `celdas` para no tomar por cotas los números de una celda.
  - Según grep, leen `hoja.tablas`, `notas` o `tolerancias`: acotado, cajetin, comparar, ia, partes, reglas_dm, revisiones, unidades, verificacion y vistas.

---

#### `rvp/notas.py`

##### Responsabilidad

Extrae los bloques de **notas numeradas** de la hoja (título, ítems numerados con subnotas, cajas) y el bloque de **tolerancias generales**: valores decimales, fracciones, ángulos, clase ISO 2768, o la «ISO 2768» escrita en el cajetín.

Según el docstring del módulo, el orden de búsqueda es:
1. **Bloques con cabecera** («NOTES:», «GENERAL NOTES», «NOTAS GENERALES», «NOTES FOR …», «NOTAS DE PINTURA»…).
   - «NOTE:», «WELDING NOTES:» y «NOTAS ESPECÍFICAS» cuentan solo si las siguen notas numeradas.
   - Las cabeceras de notas se leen antes que esas.
   - La cabecera es el renglón entero, porque hay PDF que entregan cada palabra por separado.
2. **Listas numeradas fuera de esos bloques:** la que hace de notas generales y los procedimientos con su título. Cada lista tiene su numeración propia y una nueva empieza donde se vuelve a 1 bajo otro título.
3. **Notas sueltas** del tipo «NOTE 1: …».

Cada nota une todos sus renglones; el número y el texto pueden ser textos aparte. Los subpuntos («1.1.», «2.10.») van en `subnotas` para que `numero` siga siendo un entero.

##### Dependencias

- **Bibliotecas estándar:** `re`, `dataclasses.replace` y `statistics.median`.
- **Bibliotecas externas:** ninguna (no usa fitz, cv2 ni numpy).
- **Módulos internos de rvp:**
  - `base_texto`: `_alto`, `_unir`, `agrupar_filas`, `horizontal` y `bloque_bajo`. `bloque_bajo(hoja, cab, maximo_hueco=2.4)` toma los textos bajo la cabecera, desde `x0 − 2h` hasta `x0 + 25h`, y corta en un hueco mayor que `(maximo_hueco + 1.2 si el anterior es la cabecera) · max(h)`. Con un grupo «SM…» de Inventor, devuelve los textos del grupo.
  - `documento`: `normalizar`
  - `vision`: `contiene` y `union`

##### Constantes y patrones

- **`ENCABEZADO_NOTAS`** = `^(GENERAL\s+NOTES|NOTAS\s+GENERALES|NOTES|NOTAS|NOTES\s+FOR\b.*|NOTAS\s+(DE|PARA)\b.*)\s*:?$`
- **`ENCABEZADO_SI_NUMERADO`** = `^(NOTE|NOTA|(GENERAL\s+NOTES|NOTAS\s+GENERALES)\b.+|(?!(SEE|VER|REFER)\b)(?!.*\bAND\b)[A-Z]+(\s+[A-Z]+)?\s+NOTES(\s*\(.*\))?|NOTAS\s+(?!(VER|DEL?|EN|PARA|Y)\b)[A-Z]+(\s+[A-Z]+)?(\s*\(.*\))?)\s*:?$`
- **`NOTA_SUELTA`** = `^\s*(NOTE|NOTA)\s*(\d{1,2})\s*(?:\.-|[:.)\-])\s*(?=\S)`, con `re.IGNORECASE`.
- **`NOTA_SOLA`** = `^(NOTE|NOTA)\s*:?$`
- **`GARABATO`** = `[\s�]*�[\s�]*`: renglón de una fuente sin decodificar.
- **`SOLO_NUMERO`** = `\s*(?:\[(\d{1,2})\]|(\d{1,2}(?:\.\d{1,2})?)\s*(\.-|[.)\-,»;])?)\s*`, usado con fullmatch.
- **`CORCHETE_OCR`** = `\s*\[\s*(\d{0,2})\s*([\]1lI|!)])?\s+(.*)$`: el OCR lee el «]» como «1», «l», «I», «|» o «!».
- **`DEFINICION`** = `^[A-ZÁÉÍÓÚÑa-záéíóúñ][\w.+/&-]{0,9}\s*[:=]\s*\S`, como en «Típ: Típico» o «PL. = PLACA».
- **`UNIDAD`** = `(?:MM|CM|M|IN|INCH(?:ES)?|FT|X|PL|PLACES?|EA|EACH|HOLES?|PCS|TYP|DEG|KG|LB|NM|TRAMOS?|PIES|VECES)\b`
- **`SUBTITULO_LETRA`** = `^\(?[A-Z]\s*[.,)»:;]\s+\S`
- **`ANTES_DE_REFERENCIA`** = `\b(SEE|VER|REFER|PER|SEGUN|IN|EN|AND|Y|THE|LAS|LOS|TO|A)$`
- **`PALABRAS_NUM`** = `{"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "UN": 1, "UNA": 1, "DOS": 2, "TRES": 3, "CUATRO": 4}`
- **`ISO2768`** = `(?:ISO\s*)?2768(?:\s*[-:]?\s*-?\s*([FMCV])\s*([HKL])?\b)?`
- **`CABECERA_TOLERANCIA`** = `^(UNLESS\s+OTHERWISE|SALVO\s|A\s+MENOS\s+QUE|EXCEPTO\s+(DONDE|QUE|LO)\b|TOLERANCIAS?\s+(GENERALES|DIMENSIONALES|NO\s+INDICADAS)|GENERAL\s+TOLERANCES?)`

##### Funciones

**Números y renglones**

- **`_numero(texto)`**: devuelve `(número, resto, con_signo)` o `None`. Prueba tres patrones en orden:
  1. `\s*\[(\d{1,2})\]\s*(.*)$`, con signo.
  2. `\s*(\d{1,2}(?:\.\d{1,2})?)\s*(?:\.-|[.)\-,»;])(?=\s|$|[A-Za-z(\"'])\s*(.*)$`, con signo. Acepta «6,» o «6»» del OCR.
  3. `\s*(\d{1,2}(?:\.\d{1,2})?)\s+(?=[A-ZÁÉÍÓÚÑ(\"'])(?!UNIDAD)(.*)$`, sin signo. Solo vale si lo confirma la numeración.
- **`_texto_de(textos)`**: une los textos con un espacio.
- **`_numero_fila(fila)`**: devuelve `(número, texto, x donde empieza el texto, con_signo)`.
  - Si el primer texto cumple `SOLO_NUMERO` y hay más textos, el número va aparte.
  - Si no, aplica `_numero` al renglón; el texto se toma al ras del número.
- **`_relacion(hoja)`**: `alto_mm / ancho_mm`, o si faltan `alto_px / ancho_px`, o `1.0`. Pasa una altura (fracción del alto) a fracción del ancho.
- **`_es_cabecera(norm)`**: cumple `ENCABEZADO_NOTAS` o `ENCABEZADO_SI_NUMERADO`.
- **`_candidatos(hoja)`**: textos horizontales que no son `GARABATO` y quedan dentro de `hoja.marco`, si lo hay.
- **`_seguidos(primero, textos, relacion)`**: el renglón desde `primero`.
  - Salta los textos más altos que `2 ×` el primero.
  - Corta en un hueco mayor que `3·alto·relación`.
- **`_fila_desde(t, candidatos, relacion)`**: los textos con `|Δcy| <= 0.5·alto(t)`, ordenados, pasados por `_seguidos`.
- **`_vecino_izquierdo(t, …)`**: el texto más cercano a la izquierda.
  - Debe tener `|Δcy| <= 0.5h` y borde derecho `<= t.x0 + 0.2·h·rel`.
  - El hueco debe ser `<= 1.2·h·rel`.
- **`_frase(t, …)`**: t y las palabras que lo siguen, hasta un hueco mayor que `1.2·h·rel`.

**Columnas e ítems**

- **`_columna(candidatos, izq, arriba, h, relacion, usados, primer_hueco=3.6, hueco=2.4)`**: renglones de una columna de notas, de arriba hacia abajo.
  - Toma los textos con cy debajo de `arriba` y `x0 >= izq − 2·hx`, con `agrupar_filas(…, 0.5)`.
  - Salta un renglón que empieza a más de `izq + 12·hx`.
  - **Límite de hueco:** `(hueco si ya hay renglones, si no primer_hueco) · max(h, alto)`. Un renglón más allá del límite (pero a menos de `2 ×` el límite) se acepta si trae el número que toca según `_siguientes`.
  - **Corta** en otra cabecera, o si el alto es menor que `0.6 ×` la mediana de las alturas (con más de 2 alturas leídas).
  - **Nueva lista:** si llega «1» con signo después de 2 renglones numerados o más y `_titulo_al_final` encuentra un título, corta antes de ese título.
  - Al final completa cada renglón con los textos que empiezan antes de `borde − hx` y miden como mucho `2 ×` el alto del primero; son valores tabulados.
- **`_titulo_al_final(filas, relacion)`**: cuántos renglones del final (0, 1 o 2) son el título de la lista siguiente.
  - `paso = pasos[len(pasos)//4]`, el primer cuartil del paso entre renglones.
  - El título no tiene número y empieza a `x_num + 1.5·hx` o menos.
  - Con 2 renglones, los dos deben ir al paso: corta si su separación supera `1.4·paso`.
  - Es título si lo separa de la nota anterior más de `1.4·paso`.
- **`_siguientes(items)`**: `{"n.(subnotas+1)", "n+1"}`.
- **`_continuacion(candidatos, columna, arriba, h, relacion, esperados, usados)`**: columna de al lado donde sigue la numeración. Distinta de la función homónima de `tablas.py`.
  - El texto debe empezar entre `x_der + hx` y `x_der + alcance`, con `alcance = max(ancho de la columna, 30·hx)`.
  - Su borde superior debe estar entre `arriba − 2h` y `arriba + 8h`.
  - Debe traer con signo el número esperado.
  - Se descarta si encima, en la misma columna (`|Δx| <= 2·hx`), hay otras notas numeradas.
  - Se elige la de menor (y, x) y se lee con `_columna(…, primer_hueco=99)`.
- **`_con_sangria(columnas, relacion)`**: decide por votación si las notas llevan sangría francesa.
  - Solo votan las notas con el número aparte (texto a más de `0.5·hx`) cuyo renglón siguiente no tiene número.
  - Ese renglón vota sangría si empieza en `x_texto − 0.5·hx` o más.
- **`_items(columnas, relacion, ocr=False)`**: reparte los renglones en notas. Devuelve `(items, previas)`. Ver §2.5.C.
- **`_salida_items(items)`**: arma `{numero, texto, inferido, caja, subnotas: [{numero, texto, caja}]}`. Si la nota no tiene cajas propias, su caja es la unión de las de sus subnotas.

**Bloques**

- **`_caja_bloque(hoja, cab, columnas)`**: la unión de las cajas de las columnas. Si esa unión contiene textos ajenos que no caen en ninguna columna, usa solo la caja de la primera columna. Devuelve `(caja, cajas)`.
- **`_filas_grupo(hoja, cab)`**: para un objeto de Inventor (grupo «SM…»), los renglones del grupo bajo la cabecera.
  - Se cortan en la siguiente cabecera del mismo grupo; por defecto el fin es `2.0`.
  - Toman los textos con `cy > cab.cy + 0.5h` y usan `agrupar_filas(…, 0.5)`.
- **`_bloque(hoja, cab, candidatos, usados, relacion, titulo=None, exigir_numeros=False, desde_nota=False)`**: ver §2.5.B.
- **`_en_caja(caja, otra)`**: el centro de `otra` cae dentro de `caja`.
- **`_titulo_lista(candidatos, t0, relacion, usados)`**: título de una lista sin cabecera; ver §2.5.D.
- **`_listas_sin_cabecera(hoja, candidatos, usados, relacion, exigir_titulo=False)`**: ver §2.5.D.
- **`_notas_sueltas(hoja, candidatos, usados, relacion)`**: ver §2.5.E.
- **`_cabeceras(hoja, candidatos, relacion)`**: ver §2.5.A.
- **`notas(hoja)`** (pública): ver §2.5.A.

**Tolerancias**

- **`_restituir_iso(texto, textos)`**: completa la norma cuando el OCR la pierde.
  - Solo actúa si todos los textos son OCR y el texto no cumple ya `\b(ISO|DIN|EN|UNE)\s*-?\s*2?2768`.
  - Reemplaza una vez `(?:\b[Il1|]S[O0]\s*)?(?<![\dA-Za-z])2768(?!\d)` por «ISO 2768».
  - Devuelve `(texto, restituido)`.
- **`_tolerancia_cajetin(hoja)`**: ver §2.5.F.
- **`_cabeceras_tolerancia(hoja)`**: generador de `(cabecera, textos del renglón)`.
  - Toma un texto que cumple `CABECERA_TOLERANCIA` o contiene `ISO\s*2768`.
  - Si no, toma una palabra horizontal que cumple completa `UNLESS|SALVO|A|EXCEPTO|TOLERANCIAS?|GENERAL`, empieza su renglón (sin `_vecino_izquierdo`) y cuya `_frase` unida cumple `CABECERA_TOLERANCIA`.
- **`tolerancias(hoja)`** (pública): ver §2.5.F.

##### Algoritmos paso a paso

**A. `notas(hoja)`**

1. Calcula `relacion = _relacion(hoja)` y los `candidatos`.
2. **`_cabeceras`.** Para cada texto horizontal que contiene `\bNOT(?:E|A)S?\b`:
   - Suma hasta 2 palabras pegadas a la izquierda (`_vecino_izquierdo`) y la `_frase` de la derecha.
   - Prueba en orden: izquierda + derecha, izquierda + t, última palabra de la izquierda + derecha, última palabra de la izquierda + t (solo combinaciones de más de una palabra) y por último t solo. Se queda con la primera que sea `_es_cabecera`.
   - Descarta la cabecera si la palabra a su izquierda cumple `ANTES_DE_REFERENCIA` («SEE GENERAL NOTES»).
   - La cabecera es un `Texto` unido (`_unir`) con el `grupo` del texto original.
3. **Bloques con cabecera.** Recorre primero las cabeceras que cumplen `ENCABEZADO_NOTAS`, en orden estable. Salta las que tienen algún texto ya usado. Ejecuta `_bloque` con `exigir_numeros` igual a «no cumple `ENCABEZADO_NOTAS`». Los bloques salen en el orden de `hoja.textos`.
4. **Listas sin cabecera.** Suma `_listas_sin_cabecera(…, exigir_titulo = algún bloque ya tiene ítems)`.
5. **Notas sueltas.** Suma `_notas_sueltas(…)` si encuentra alguna.

**B. `_bloque`**

1. `ocr = cab.origen == "ocr"` y `h = alto(cab)`.
2. **Columnas.**
   - Con un grupo «SM…» y sin `desde_nota`, una sola columna `_filas_grupo`.
   - Con `desde_nota`, `_columna(…, cab.x0, cab.y0, …, primer_hueco=99)`.
   - En otro caso, `_columna(…, cab.x0, cab.cy + 0.5h, …)`.
   - Después agrega columnas de continuación (`_continuacion` con los números esperados) mientras la última no esté vacía y haya menos de 4 columnas.
3. Ejecuta `_items(columnas, relacion, ocr)`.
4. **Nota 1 inferida.** Con OCR, si el primer ítem es el 2 y hay renglones previos, esos renglones forman la nota 1 con `inferido: True`.
5. `lineas` son todos los textos salvo los «:» sueltos.
6. **Descarte.** Devuelve `None` si `exigir_numeros` y no hay ítems, o si no hay ítems ni renglones. Un bloque con cabecera `ENCABEZADO_NOTAS` sin ítems pero con texto sí se devuelve. También devuelve `None` si la cabecera es `NOTA_SOLA` y el primer ítem no es el 1.
7. **Salida.** Marca los textos como usados y devuelve `{titulo (sin " :" al final), items, texto, caja, cajas, caja_titulo}`.

**C. `_items` (reparto en notas)**

- **Altura típica:** la mediana de las alturas de los renglones. `con_sangria` sale de `_con_sangria`.
- **Paso por columna:** la mediana de las distancias entre renglones. `col_num` es la x de los números.
- **`parrafo`:** es verdadero en cualquiera de estos casos:
  - el renglón tiene signo;
  - es el primero;
  - el último número no tenía signo;
  - el renglón anterior termina en `[.:;]`;
  - la distancia al anterior supera `1.35·paso`.
- **Subpunto «p.s»:**
  - Va a la nota p si p es la nota abierta y tiene signo, o si s es la subnota que sigue y hay `parrafo`.
  - Si no, abre una nota p sin texto propio (lista que empieza en «1.1.»): con signo y sin nota previa, o con p = la anterior + 1 y s = 1.
- **Número entero n:** abre una nota si está en la columna de los números (`x0 <= col_num + 1.5·hx`) y se cumple una de dos condiciones:
  - tiene signo;
  - es el número esperado y, además, no hay nota previa o hay `col_num` y `parrafo`.
- **Corchetes leídos por OCR** (`CORCHETE_OCR`, con `parrafo` y en la columna):
  - Lecturas posibles: `{d, d[:-1]}` si d tiene 2 cifras, termina en «1» y no hay cierre.
  - Vale si alguna lectura es el número esperado, o si no hay dígitos pero sí cierre. En ese caso la nota queda con `inferido` (cuando no hay dígitos).
  - Desde ahí la numeración se trata como con signo.
- **Renglón sin número:**
  - Antes de la primera nota, va a `previas`.
  - Si cumple `DEFINICION` y la nota termina en «:» o ya es lista, se agrega y la nota se marca `lista`.
  - Cierra la nota si su texto más bajo mide más de `1.6 ×` la altura típica (OCR) o `1.25 ×` (otros orígenes).
  - También la cierra si hay sangría (`x_texto − x_num > hx`) y el renglón empieza antes de `x_texto − hx`.
  - Si no, se agrega al texto y a las cajas de la nota abierta.

**D. Listas sin cabecera**

1. **Arranque.** Recorre los candidatos por (cy, cx). Busca textos que cumplan `\s*(?:\[\s*1\s*\]|1\s*[.)\-,»;])` y no estén dentro de la caja de una tabla de `hoja.tablas`. El renglón debe tener número «1» con signo y texto.
2. **`_titulo_lista`.**
   - **Ascenso.** Sube por renglones en la banda de `t0.x0 − 3·hx` a `t0.x0 + 12·hx`, por encima de `t0.cy − 0.5h`, hasta un blanco mayor que `3·max(h, alto)`.
   - **`cerca`.** El renglón de justo encima no sirve si está usado, si tiene número, si mide más de 90 caracteres o si empieza a más de `t0.x0 + 1.5·hx`.
   - **Subtítulo.** `cerca` es subtítulo si cumple `SUBTITULO_LETRA` o termina en «:» o «;».
   - **`tope`.** El renglón más alto es el título si mide `1.2·h` o más o termina en «:». Si además hay subtítulo, el título es «tope / cerca».
   - **Renglón suelto.** Si no, `cerca` es el título si es subtítulo o está suelto (`filas[0].cy − filas[1].cy > 1.5·(t0.cy − filas[0].cy)`). Lleva delante «tope / » si `tope` mide `1.1·h` o más.
3. **Con título.** Ejecuta `_bloque(…, exigir_numeros=True, titulo=nombre)`.
   - Si no es lista y `exigir_titulo` está activo, se descarta.
   - Si no, se vuelve a leer desde la nota 1 (`desde_nota=True`, `titulo=""`).
4. **`es_lista`.** Los números empiezan en [1, 2] y la caja de la nota 2 cae dentro de la primera columna. Así se descartan títulos de vista numerados lado a lado.

**E. `_notas_sueltas`**

1. Busca textos no usados que empiezan con «NOTE» o «NOTA» y cuyo renglón cumple `NOTA_SUELTA`.
2. **Referencia partida.** Se descarta si hay un texto pegado a la izquierda (hueco de `−hx` a `2·hx`, `|Δcy| <= 0.5h`), como en «SEE» «NOTE 2».
3. **Continuación.** Sigue con `_columna(…, primer_hueco=2.0, hueco=2.0)` y toma los renglones al ras (`x0` entre `t.x0 − hx` y `t.x0 + 3·hx`). Se detiene ante otro número o otra `NOTA_SUELTA`.
4. **Duplicados.** La misma nota en dos detalles se lee una vez; la clave es (número, texto normalizado sin `\W`).
5. **Salida.** El título es «NOTE» o «NOTA» en mayúsculas. La caja del bloque es la de la primera nota si hay varias. Los ítems se ordenan por número.

**F. Tolerancias**

**`tolerancias(hoja)`:**

1. Para cada cabecera de `_cabeceras_tolerancia`, salta las de varias palabras que caen dentro de la caja de una nota de `hoja.notas`.
2. **Bloque.** `bloque_bajo(hoja, cab, 2.4)` (debajo de «TOLERANCES ARE AS FOLLOWS:» suele quedar un renglón en blanco), sin las palabras sueltas de la cabecera.
3. **Recorte por ancho.** Si no es un grupo «SM» y hay medidas en mm:
   - `h_x = alto(cab) · alto_mm / ancho_mm`;
   - los textos alineados a `1.5·h_x` o menos dan el borde derecho;
   - el límite es ese borde `+ 2·h_x`; lo de más a la derecha (el cajetín) se descarta.
4. **Validación.** El texto debe cumplir `TOLERANC|ISO\s*2768|DECIMAL|±|\+/-`.
5. **Decimales**, por renglón:
   - `\b(ONE|TWO|THREE|FOUR|UN|UNA|DOS|TRES|CUATRO|\d)\s+(DECIMAL(ES)?)\b.*?(±|\+/-|\+-)\s*([\d.]+)`; la clave sale de `PALABRAS_NUM` o del dígito.
   - `\bX\.(X{1,4})\s*(±|\+/-)\s*([\d.]+)`; la clave es el número de X.
6. **Fracciones:** `(FRACCION(ES)?|FRACTIONS?)\b\s*:?\s*(±|\+/-)\s*(\d+/\d+)`.
7. **Ángulos:** `(ANGLES?|ANGULOS?|ANGULAR\s+DIMENSIONS?)\b\s*:?\s*(±|\+/-)\s*([\d.]+\s*O?)`. La «O» se vuelve «°», porque `normalizar` convirtió «°» en «O».
8. **ISO:** `ISO\s*2768\s*[-:]?\s*-?\s*([FMCV][HKL]?)\b`.
9. **Fundición:** `CASTING\s+TOLERANCES|TOLERANCIAS\s+DE\s+FUNDICION`.
10. Devuelve el primer bloque válido. Si no hay ninguno, devuelve `_tolerancia_cajetin(hoja)`.

**`_tolerancia_cajetin(hoja)`:**

1. Busca un texto horizontal que cumpla `ISO2768`.
2. **Vecinos.** Encadena hasta 3 vecinos a la izquierda, con `|Δcy| <= 0.8h` y un hueco de `−1h` a `3h`.
3. **Contexto.** Exige `\b(TOL\w*|GEN\w*|ISO)\b` en el contexto, o «ISO» dentro del propio texto.
4. **Clase.**
   - Primero la del texto original, con `2768\s*[-:]?\s*-?\s*([FMCVfmcv])\s*([HKLhkl])?`; conserva mayúsculas y minúsculas («mK»).
   - Si no, la de los grupos de `ISO2768`.
   - Si no, la del texto siguiente (`|Δcy| <= 0.8h`, hueco de 0 a `4h`) con `\s*-?\s*([FMCVfmcv])([HKLhkl])?\b`.
5. **Restitución.** Aplica `_restituir_iso`.
6. Devuelve el primer resultado, o `{}` si no hay.

##### Entradas y salidas

- **`notas(hoja)`:**
  - Entrada: `Hoja` (`textos`, `marco`, `tablas`, que ya deben estar leídas, y las medidas en mm o px).
  - Salida: `list[dict]` de bloques: `{titulo: str, items: list, texto: str, caja: Caja, cajas: list[Caja], caja_titulo: Caja}`.
  - Cada ítem: `{numero: int, texto: str, inferido: bool, caja: Caja, subnotas: [{numero: str (p. ej. "1.1"), texto: str, caja: Caja}]}`.
- **`tolerancias(hoja)`:**
  - Entrada: `Hoja` (usa `hoja.notas`, que ya deben estar leídas).
  - Salida: `{texto: str, filas: list[str], decimales: {int: str}, fracciones: str, angulos: str, iso2768: str, caja: Caja, fundicion: bool}`.
  - En la variante del cajetín, además `iso_restituido: bool`, con `decimales = {}`, `fracciones = ""`, `angulos = ""` y `fundicion = False`.
  - Si no encuentra nada, devuelve `{}`.

##### Versiones

No consta ninguna mención de versión («2.4», «2.7.3», «2.7.4» ni otra) en docstrings ni comentarios. La única norma citada es ISO 2768, y también DIN, EN y UNE en `_restituir_iso`.

##### Quién lo llama

- `zonas.py` importa `ENCABEZADO_NOTAS`, `ISO2768`, `PALABRAS_NUM`, `notas` y `tolerancias`.
- `zonas.analizar(hoja)` ejecuta en orden `hoja.tablas = tablas(hoja)`, `hoja.notas = notas(hoja)` y `hoja.tolerancias = tolerancias(hoja)`. Lo llama `reglas_dm.preparar_hoja`.
- El orden importa: `_listas_sin_cabecera` usa `hoja.tablas` y `tolerancias` usa `hoja.notas`.
- **Quién usa la salida:**
  - `motor.py`, `partes.py` y `reporte.py` usan `items`, `inferido` y `subnotas`.
  - `reglas_dm.py` usa `subnotas` y la tolerancia general. Su docstring en la línea 2131 dice: «el bloque leído (notas.py)».
- Ningún otro módulo importa `notas` directamente.

---


#### `rvp/vistas.py`

##### Responsabilidad
Detecta las vistas de cada hoja y lee de cada una el tipo, el subtipo, la letra, el identificador, la escala declarada (o «sin escala»), el plano de referencia, la leyenda y si el título está subrayado. Trabaja de dos maneras:
- **Con `.idw`:** parte de las vistas que ya trae Inventor, con su escala real y su etiqueta.
- **Con PDF vectorial u OCR:** reconoce las vistas por su título, sumando varias señales: palabra de vista, escala debajo o en el mismo renglón, subrayado, letra mayor que la típica de la hoja y círculo con número o letra.

El docstring del módulo (l. 1-14) dice, en resumen:
- Los títulos se reconocen por la palabra de vista al comienzo («SECTION A-A», «DETAIL 'B'», «VISTA DE PLANTA», «ISO VIEW»), por la escala en el renglón de abajo aunque empiece con otro texto, por el subrayado, por la letra grande o por el círculo a la izquierda. En otro formato el círculo va al final del subrayado, partido en dos, con la hoja de referencia abajo; ahí la descripción en letra menor sobre el título es el nombre de la vista.
- En las etiquetas de Inventor del formato institucional de 2025, cada renglón del título va subrayado aparte: la pieza y su nombre, el tipo de vista y, en letra menor, el plano de referencia, la escala («ESCALA 3/4"=1'», «SIN ESCALA») y una leyenda («PESO APROXIMADO: 150 LB»).
- No son vistas: el título del cajetín, las tablas, las notas (tampoco el último renglón de una nota que el bloque de notas no abarcó) ni un texto de varios renglones que el PDF entrega como uno solo.
- Con OCR se corrigen las palabras de vista mal leídas («DETAL A»).

##### Dependencias
- **Biblioteca estándar:** `re`, `bisect` (`bisect_left`, `bisect_right`) y `dataclasses.replace`. El módulo no usa directamente fitz, cv2 ni numpy.
- **Módulos internos:**
  - `base_texto`: `_alto`, `_unir`, `agrupar_filas`, `altura_tipica`, `horizontal`, `valor_escala`.
  - `documento.normalizar`: pasa a mayúsculas, quita tildes, cambia «º/°» por «O», colapsa espacios y une letras separadas.
  - `extraccion.TODAS_ETIQUETAS`: rótulos del cajetín más `DESCRIPCION`, `DISENAD`, `CONTRATO`, `SELLO`, `FIRMA` y `NOTAS?`.
  - `globos.identificadores_vista`.
  - `vision`: `contiene`, `expandir`, `union`.
- **Dependencias indirectas:** `vision.py` y `globos.py` importan cv2 y numpy; `documento.py` importa cv2, fitz y numpy.

##### Entradas
La entrada es `hoja`, de tipo `modelos.Hoja` (dataclass). Campos que usa el módulo:
- `vistas`: lista. En un `.idw` la llena `inventor.py` con dicts `{nombre, escala, caja, etiqueta: [str], caja_etiqueta, fuera, origen: "idw"}`.
- `textos`: lista de `Texto`.
- `lineas`: `[(x0, y0, x1, y1, categoría, grupo)]` normalizadas.
- `circulos`: `[(cx, cy, radio/ancho, categoría, grupo)]`.
- `detecciones`: `Optional[list]` de dicts `{clase, caja}`.
- `tablas`: lista de dicts `{tipo, caja, …}`.
- `notas`: lista de dicts `{caja, cajas}`.
- `tolerancias`: dict `{caja, …}`.
- `celdas`: lista de cajas.
- `anotaciones`.
- `ancho_mm`, `alto_mm`: `Optional[float]`.
- `ancho_px`, `alto_px`: `int`.

El dataclass `modelos.Texto` tiene estos campos:
- `texto`: `str`
- `caja`: tupla normalizada `(x0, y0, x1, y1)` en 0..1, con y hacia abajo
- `altura_mm`: `float = 0.0`
- `origen`: `str = "pdf"` (pdf, ocr, dxf o idw)
- `norm`: `str`
- `fuente`: `str`
- `rotacion`: `float`, en grados antihorarios
- `grupo`: `str`
- `vista`: `str`
- `fuera`: `bool`
- `palabras`: `list`
- Propiedades `cx`, `cy` y `alto`.

##### Salidas
No hay dataclass: `vistas(hoja)` devuelve una lista de dicts.

**PDF/OCR** (`_Lector.vista`, l. 929-939):

| Clave | Contenido |
|---|---|
| `nombre`, `titulo` | str |
| `tipo` | «seccion», «detalle», «vista», «isometrico» o «explosion» |
| `subtipo` | «planta», «elevacion», «esquema» o «» |
| `letra`, `identificador`, `referencia` | str |
| `escala` | siempre `None`: la escala real solo existe en `.idw` |
| `escala_texto` | str |
| `escala_declarada` | float o None |
| `sin_escala` | bool |
| `etiqueta` | [str] |
| `caja` | None |
| `leyenda` | str, renglones unidos con « / » |
| `caja_etiqueta` | unión de las cajas |
| `cajas_etiqueta` | [caja], un renglón por caja |
| `caja_identificador` | caja del círculo o None |
| `subrayada` | bool |
| `rotacion` | 0, o el giro 90/270/180 que pone `_HojaGirada.devolver` |
| `origen` | «texto» |
| `escala_inferida` | bool |

**`.idw`** (`_vistas_idw`, l. 471-475): el dict de Inventor más `tipo`, `letra`, `escala_texto`, `escala_declarada`, `sin_escala`, `subrayada` (bool o None), `titulo`, `identificador`, `subtipo` y `referencia`. Se conserva `escala`, la real de Inventor.

##### Constantes y expresiones regulares (transcritas)

**Piezas base**
- `_C = r"['\"‘’“”]?"`: comillas opcionales alrededor de la letra.
- `_NUM = r"\d+(?:[.,]\d+)?"`
- `_FIN = r"(?=\s*(?:$|[(\[,:]|SCALE\b|ESCALA\b|ESC\b))"`: después de la letra solo puede venir la escala o nada; «DETAIL OF …» no cuenta.
- `LETRAS_SECCION = rf"^{_C}([A-Z]{{1,2}}){_C}\s*-\s*{_C}\1{_C}(?=\s*(?:$|\())"`: «A-A» sin palabra de vista. El comentario advierte que también puede ser «C-C» (centro a centro) y que sin escala al lado necesita otra señal.

**`ETIQUETA_VISTA`** (l. 35-55): lista ordenada de 11 pares `(tipo, patrón)`.
- Índices 0-4, con letra:
  0. `seccion`: `^(?:HALF\s+)?(?:SECTION|SECCION|CORTE)\s+{_C}([A-Z]{1,2}){_C}\s*-\s*{_C}([A-Z]{1,2}){_C}(?![A-Z])`
  1. `detalle`: `^(?:DETAIL|DETALLE)\s+{_C}([A-Z]{1,2}){_C}{_FIN}`
  2. `vista`: `^(?:VIEW|VISTA)\s+{_C}([A-Z]{1,2}){_C}(?:\s*-\s*{_C}([A-Z]{1,2}){_C})?{_FIN}`
  3. `seccion`: `LETRAS_SECCION`, la etiqueta de Inventor «A-A ( 1 : 2 )»
  4. `detalle`: `^{_C}([A-Z]{1,2}){_C}\s*\(\s*{_NUM}\s*:\s*{_NUM}\s*\)$`, la etiqueta de Inventor «B ( 2 : 1 )»
- Índices 5-10, sin letra:
  5. `isometrico`: `\b(ISOMETRIC|ISOMETRIC[OA]|ISO\s+VIEW|MODELO\s+3D|3D\s+MODEL|3D\s+VIEW|VISTA\s+(?:EN\s+)?3D)\b`
  6. `explosion`: `\b(EXPLODED|EXPLOSIONAD[OA]|(?<!PRUEBA DE )(?<!ANTI-)(?<!ANTI )EXPLOSION(?![\s-]*PROOF))\b`. Excluye «EXPLOSION PROOF» y «A PRUEBA DE EXPLOSIÓN».
  7. `vista`:
     ```
     \b(?:(?:LEFT|RIGHT)\s+)?(TOP|FRONT|SIDE|BOTTOM|RIGHT|LEFT|REAR|BACK|END|PLAN|GENERAL|AUXILIARY)\s+(VIEW|ELEVATION)\b
     |^VISTA\s+(FRONTAL|SUPERIOR|LATERAL|INFERIOR|POSTERIOR|EN\s+PLANTA|DE\s+PLANTA|GENERAL|AUXILIAR)\b
     |^ELEVACION\s+(FRONTAL|LATERAL|POSTERIOR|PRINCIPAL)\b
     ```
  8. `vista`: `^(PLANTA|ELEVACION|ELEVATION)\b(?!\s*[:=]?\s*[+-]?\s*\d)`. Es una palabra sola que necesita subrayado, letra grande o escala; «ELEVATION 28.7M» es una cota de nivel.
  9. `seccion`: `\b(SECTION|SECCION|CORTE)\b`
  10. `detalle`: `\b(DETAIL|DETALLE)\b`
- `_CON_LETRA = 5`: los 5 primeros patrones traen la letra.
- `_ESTRICTAS = 8`: los índices 5-7 bastan al comienzo del título; isométrico y explosión cuentan en cualquier lugar, con condiciones.

**Otras palabras de vista**
- `PALABRA_VISTA`:
  ```
  ^(?:HALF\s+|TYPICAL\s+|TOP\s+|FRONT\s+|SIDE\s+)?(SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW\d*|VISTA\d*|ELEVATION|ELEVACION|PLAN|PLANTA|ISOMETRIC\w*|ESQUEMA|SCHEMATIC|DIAGRAM\w*)\b
  ```
  «VIEW1» es como nombra Inventor.
- `NIVEL = r"^(?:EL|ELEV|ELEVATION|ELEVACION|NIVEL|LEVEL|N\.?P\.?T)\.?\s*[:=]?\s*[+-]?\s*\d"`: cota de nivel, no título.
- `PALABRA_EN_TITULO = r"\b(SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA|ELEVATION|ELEVACION|ISOMETRIC\w*|ISOMETRIC[OA])\b"`
- `SUBTIPO`:
  - `planta`: `\b(TOP|PLAN)\s+(VIEW|ELEVATION)\b|^PLAN\b|\bPLANTA\b|\bVISTA\s+SUPERIOR\b`
  - `elevacion`: `\bELEVATION\b|\bELEVACION\b|\b(FRONT|SIDE|REAR|RIGHT|LEFT|END)\s+VIEW\b|\bVISTA\s+(FRONTAL|LATERAL|POSTERIOR)\b`
  - `esquema`: `\b(SCHEMATIC|DIAGRAM|ESQUEMA|DIAGRAMA)\b`

**Escala escrita**
- `_PULG = r"(?:\"|''|”|″|IN\b\.?)"`
- `_PIE = r"(?:'|’|′|FT\b\.?)"`
- `_FRACCION = r"(?:\d+\s+)?\d+(?:/\d+)?"`
- `VALOR_ESCALA` tiene tres alternativas, en este orden:
  1. pulgada por pulgada: `{_FRACCION}\s*{_PULG}\s*=\s*{_FRACCION}\s*{_PULG}`. Va primero porque el OCR escribe «''» como pulgada.
  2. pulgada por pie: `{_FRACCION}\s*{_PULG}\s*=\s*\d+\s*{_PIE}\s*-?\s*(?:{_FRACCION}\s*{_PULG}?)?`
  3. `{_NUM}\s*[:/]\s*{_NUM}|FULL(?:\s+SIZE)?|HALF(?:\s+SIZE)?|NATURAL`
- `ESCALA = \b(?:SCALE|ESCALA|ESC\b\.?)\s*[:=]?\s*({VALOR_ESCALA})`
- `ESCALA_PARENTESIS = \(\s*({_NUM}\s*:\s*{_NUM})\s*\)`: la escala de Inventor «A-A ( 1 : 2 )».
- `ESCALA_PUNTO_OCR = \b(?:SCALE|ESCALA|ESC\b\.?)\s*[:=]?\s*(\d{1,3})\s*[.;,]\s*(\d{1,4})\b(?![.,:/]?\d)`: «SCALE: 1.100» o «1;100» se leen como 1:100.
- `ESCALA_SIN_UNO_OCR = \b(?:SCALE|ESCALA|ESC\b\.?)\s*:\s*(\d{1,4})\b(?![.,:/]?\d)`: «Escala : 10» se lee como 1:10.
- `SIN_ESCALA_VISTA`:
  ```
  \b(?:SCALE|ESCALA)\s*:?\s*(NONE|NINGUNA)\b|\b(NOT\s+TO\s+SCALE|NO\s+SCALE|N\.?\s?T\.?\s?S\b\.?|SIN\s+ESCALA|S\s?/\s?E\b)
  ```
- `ESCALA_ILEGIBLE = "(ilegible)"`

**Número de plano**
- `CODIGO_PLANO`:
  ```
  \b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*\d{3}|[A-Z0-9]+(?:-[A-Z0-9]+){2})[A-Z0-9]+(?:-[A-Z0-9]+)+\b
  ```
  Exige al menos una cifra y un guion, y además tres cifras seguidas o tres grupos. Así quedan fuera una rosca «4-40», una fracción «2-1/2» y un material «A-36».

**Palabras que no son letra**
- `NO_LETRA = {"OF","AT","IN","ON","TO","BY","DE","EN","LA","EL","AL"}`: palabras cortas que no son la letra de una vista cuando cierran el renglón.

**Errores de OCR**
- `OCR_PALABRAS`:
  - `\bDETA[1L|]?L\b` → DETAIL
  - `\bSECT[1L|]?ON\b` → SECTION
  - `\bV[1L|]?EW\b` → VIEW
  - `\bSECC[1L|]?ON\b` → SECCION
  - `\bISOMETR[1L|]?C\b` → ISOMETRIC

**Letras, numeración y medidas**
- `LETRA_SUELTA = r"['\"‘’“”]?[A-Z]{1,2}['\"‘’“”]?(?:\s*-\s*['\"‘’“”]?[A-Z]{1,2}['\"‘’“”]?)?"`
- `NUMERACION = r"\(?(?:\d{1,2}|[A-Z])\s*[.)]\s*-?\)?"`: «2.-», «1.», «(3)», «A)».
- `NUMERADO = r"^(\d{1,2}[A-Z]?|[A-Z])[.)]-?\s+(?:(Y|AND|E|&)\s+(\d{1,2}[A-Z]?)[.)]-?\s+)?\S"`: «1. Refuerzo 1», «24D. ESPACIADOR», «6A. y 7A. POSTE».
- `PIEZA_EN_TITULO = r"(?<![\w.,/])(\d{1,2}[A-Z]?)\.\s+(?=[A-Z]{2})"`
- `MEDIDA = r"[⌀Ø]?\d*[.,]\d+|[⌀Ø]?\d+(?:\s+\d+)?/\d+"`
- `PALABRA_INICIAL = r"^(?:HALF\s+)?(?:SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA)\b"`

**Pieza y vista (cambio de 2.7.3)**
- `PIEZA_Y_VISTA` (l. 294-295, compilada):
  ```
  ^(?P<pieza>[A-Z0-9][A-Z0-9 .()/-]{1,40}?)\s*:\s*(?P<vista>(?:HALF\s+)?(?:SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA|ELEVATION|ELEVACION|PLANTA|PLAN|ISOMETRIC\w*)\b.*)$
  ```
  Comentario: en Inventor 2025, con el formato institucional, el nombre de la pieza va antes de la vista separado por dos puntos («Yoke Plate B: Vista Lateral», «Bearing Plate: Vista Frontal»). No se debe confundir con un dato y su valor («PESO: 60 LB»), porque lo que sigue a los dos puntos es una vista.

**Rótulos que no son esquema**
- `_Lector.NO_ESQUEMA`:
  ```
  \b(NOTES?|NOTAS?|LEGENDS?|LEYENDAS?|TABLES?|TABLAS?|LISTS?|LISTAS?|REVISIONS?|REVISION(ES)?|REFERENCES?|REFERENCIAS?|ABBREVIATIONS?|ABREVIATURAS?|SYMBOLS?|SIMBOLOS?|INDEX|INDICE|DRAWINGS|PLANOS)\b
  ```

##### Funciones de escala, letra, tipo y referencias

**`_limpiar_escala(texto)`**
Quita los espacios alrededor de `= : / ' " -` y colapsa los espacios.

**`_numero(texto)`**
Convierte «1 1/2», «1/4» y «3» en float. Devuelve None si el denominador es 0 o el texto no es número.

**`_valor(texto)`**
Pasa la escala a número. Cambia «,» por «.» y usa `base_texto.valor_escala`, que reconoce:
- `FULL`, `FULLSIZE`, `NATURAL`, `1:1` y `1/1` → 1.0
- `HALF` → 0.5
- `a:b` o `a/b` → a/b, si b ≠ 0
Si no la reconoce, prueba:
- pulgada por pulgada: papel/real;
- pulgada por pie y pulgadas: papel / (pies·12 + pulgadas).

Observación mía, sacada del código y no probada: `valor_escala` quita los espacios y no incluye «HALFSIZE», así que «HALF SIZE» parece quedar con `escala_declarada = None`.

**`_buscar_escala(n, inferir=True)`** (l. 129-156)
Devuelve una 7-tupla `(texto, valor, sin_escala, inicio, fin, entre_parentesis, inferida)` o None. Orden de búsqueda:
1. `SIN_ESCALA_VISTA` → `(palabras, None, True, …, False, False)`.
2. `ESCALA`; si no aparece, `ESCALA_PARENTESIS`, marcada como `entre_parentesis=True`. Una razón solo entre paréntesis puede ser una pendiente («SLOPE (1:12)») y basta como señal solo si va junto a una palabra o letra de vista.
3. Solo con `inferir`: `ESCALA_PUNTO_OCR` con los dos números distintos de 0 → «a:b», `inferida=True`.
4. Solo con `inferir`: `ESCALA_SIN_UNO_OCR` con valor ≥ 2 → «1:n», `inferida=True`.
5. `\b(SCALE|ESCALA)\b\D{0,4}\d` → `ESCALA_ILEGIBLE` (la palabra está pero el OCR perdió una cifra), con `fin = len(n)`.

Según el docstring, con `inferir=False` (texto del archivo, no del OCR) «SCALE 1.5» está escrito así y la escala queda ilegible.

**`_escala_en(lineas)`**
Lee la escala de las líneas de una etiqueta del `.idw`:
- Agrega la concatenación «línea + siguiente» cuando una línea termina en `SCALE:`, `ESCALA:` o `ESC`.
- Busca con `inferir=False`.
- Se queda con la primera escala que no sea «(ilegible)»; si no la hay, con la primera encontrada.
- Devuelve `(texto, valor, sin_escala)`, o `("", None, False)`.

**`_letra(titulo)`** (l. 174-187)
Recorre `ETIQUETA_VISTA[:5]` y devuelve `(tipo, letra, identificador)`.
- La letra es el primer grupo no vacío.
- `pareja` indica que hay segundo grupo.
- Descarta la coincidencia si la letra está en `NO_LETRA`, el tipo no es «seccion», no hay pareja y no hay nada después de la letra.
- «VIEW D» (flecha de vista con una sola letra) devuelve letra «» pero identificador «D». Según el docstring, las reglas buscan las dos letras del corte en la hoja (`reglas_dm.v_cortes`).
- Si nada coincide, devuelve `(None, "", "")`.

**`_clasificar_etiqueta(lineas)`**
- El tipo es el del primer patrón de `ETIQUETA_VISTA` que aparece en el texto unido; por defecto, «vista».
- La letra sale de `_letra` sobre la primera línea.

**`_subtipo(titulo, tipo)`**
Devuelve «» para isométrico y explosión («ISOMETRIC TOP VIEW» no es planta). En los demás casos, el primer `SUBTIPO` que coincide.

**`_referencias(texto)`**
Junta los `CODIGO_PLANO` únicos. Entre dos códigos conserva la unión escrita en el plano si es `/ & Y E AND O OR`, con espacios alrededor; una coma o un punto y coma se escribe «, ».

**`_sin_escala(n)`**
Devuelve el texto sin la porción de escala, para buscar la referencia en el mismo renglón.

**`_corregir_ocr`, `_con_ocr_corregido`, `_texto_original`**
- Aplican `OCR_PALABRAS` solo a los textos con `origen == "ocr"`.
- `_con_ocr_corregido` corrige solo `norm`, en una copia hecha con `replace`.
- `_texto_original` corrige el texto original sin distinguir mayúsculas («DOWEL PIN DETAL» → «… DETAIL»), para que el título mostrado coincida con su tipo.

**`_pieza(numerado, t)`**
Identificador de la pieza que numera el título («24D», «6A y 7A»), con el conector tal como está escrito en el original o, si no aparece, en minúscula.

**`_piezas_en_titulo(n, texto)`**
Números de pieza dentro de un título que no empieza por ellos («EXPLOSIÓN DEL 2. BARANDAL CORTO Y 3. BARANDAL LARGO» → «2 Y 3»):
- Quita duplicados.
- Con un solo número, lo devuelve.
- Si la palabra antes del último número es Y, E, AND o &, devuelve «a, b Y c» con la conjunción escrita.
- En otro caso, los separa con coma.

**`_texto_titulo(t, escala)`** (l. 942-950)
Texto original sin la escala del mismo renglón («DETAIL B SCALE 2:1» → «DETAIL B»):
- Corta en `escala[3]`.
- Si el corte normalizado no coincide con `t.norm[:inicio]`, usa `t.norm`.
- Quita `" -–:,;("` de los extremos.

##### Renglones: `_renglones(textos, subrayada=None)` (l. 298-329)
Une los textos contiguos de una fila (`agrupar_filas`, factor 0.6 de `base_texto.agrupar_filas`).
- `exactas`: al menos el **80 %** de los textos tiene altura exacta (`origen != "ocr"` y `altura_mm > 0`).
- Se separan dos textos vecinos si se cumple cualquiera de estas condiciones:
  - el hueco horizontal es mayor que **1,5 ×** el máximo de las alturas normalizadas (`_alto` usa como mínimo 1e-4);
  - `a` es una `MEDIDA` y `b` empieza con `PALABRA_INICIAL` (la cota «1.25» junto a «DETAIL C»);
  - **otro tamaño**: hay alturas exactas y una es mayor que **1,3 ×** la otra, salvo que `b` sea la letra suelta después de una palabra de vista («SECTION» y «A-A»);
  - **otro subrayado**: uno está subrayado y el otro no, salvo la letra que sigue o una `NUMERACION` delante.
- Con OCR no se comparan alturas, porque la altura varía con las letras.

##### Subrayado
- **`_Indice(hoja)`:** segmentos de `hoja.lineas` cuyo desnivel |ya−yb| es ≤ **0,004** (normalizado), guardados como `(y_media, x_min, x_max, desnivel)` y ordenados por y para buscar con `bisect`. Se saltan los elementos cuyo primer valor es str.
- **`_dentro_caja(t)`:** devuelve **0,3** si `origen == "pdf"` y **0,1** en otro caso. Es la fracción del alto, desde abajo, en que el subrayado puede caer dentro de la caja: la caja del PDF incluye los trazos descendentes y la del OCR termina en la tinta.
- **`_subrayada(hoja, caja, indice, dentro=0.1)`:** busca segmentos con y en `[y1 − alto·dentro, y1 + 0.9·alto]`, desnivel ≤ **0,05·alto** y solape horizontal ≥ **0,5 ×** el ancho del texto. Devuelve True o False, o None si no hay caja o no hay líneas.
- **`_linea_bajo(indice, caja, dentro)`:** con los mismos criterios, devuelve `(y, izquierda, derecha)` del subrayado que llega más a la derecha.

##### Punto de entrada `vistas(hoja)` (l. 380-398) y hojas giradas
1. Si `hoja.vistas` ya tiene datos (`.idw`), llama a `_vistas_idw(hoja)`.
2. `ids = globos.identificadores_vista(hoja)`: círculos con el número de la vista y su título. Devuelve `[]` si la hoja tiene `anotaciones`.
3. `_Lector(hoja, ids).leer()` sobre el texto horizontal.
4. Para cada giro en `(90, 270, 180)`: si hay **≥ 3** textos que no están `fuera` con esa rotación (`_con_giro`: |((rot − giro + 180) mod 360) − 180| < **3°**), crea `_HojaGirada(hoja, giro)`, gira las cajas de los ids, lee con otro `_Lector` y devuelve cada vista a la hoja con `devolver`.
5. Si no salió ninguna vista, usa `principal.titulos_de_esquema()`.

**Giro de coordenadas**
- **`_girar_punto(x, y, giro)`:** 90 → (1−y, x); 270 → (y, 1−x); 180 → (1−x, 1−y).
- **`_girar_caja(c, giro)`:** gira las dos esquinas y toma su mínimo y su máximo.

**`_HojaGirada`** contiene solo lo que usa `_Lector`:
- intercambia ancho y alto (mm y px) si el giro es 90 o 270;
- textos de ese giro con `rotacion=0.0`;
- líneas y círculos girados; el radio se reescala por `ancho/nuevo_ancho` porque va en fracciones del ancho;
- detecciones, tablas (solo la caja), notas (`caja` y `cajas`), caja de tolerancias y celdas, todas giradas.

`devolver(v)` gira `caja_etiqueta`, `caja_identificador` y `cajas_etiqueta` con el giro inverso ({90: 270, 270: 90}; 180 queda en 180) y pone `rotacion = giro`.

##### `_vistas_idw(hoja)` (l. 454-476)
Para cada vista de Inventor:
1. `etiqueta` = líneas normalizadas. `tipo, letra = _clasificar_etiqueta(etiqueta)`; sin etiqueta, `("vista", "")`.
2. Sin etiqueta, si `nombre` tiene 1-2 letras mayúsculas, esa es la letra.
3. Escala: `_escala_en(etiqueta)`, sin inferencias de OCR.
4. `primera`: el texto de la hoja con `t.vista == nombre` y `t.norm == etiqueta[0]`. Sirve para medir el subrayado, con `dentro` = 0,1 por defecto.
5. Si una línea (no la última) es solo la numeración, `^\(?\d{1,2}\s*(?:[.)]\s*-?|\))$` («2.-»), el título es esa línea más la siguiente y `numero` son sus cifras.
6. `ident = _letra(etiqueta[0])[2]`; `identificador = letra or ident or numero`.
7. `subtipo = _subtipo(etiqueta[0], tipo)`.
8. `referencia = _referencias(...)` sobre las líneas 2 y siguientes, sin la escala.

En esta ruta no se usa `PIEZA_Y_VISTA`.

##### Clase `_Lector` (PDF/OCR)

**`__init__`** (l. 482-504)
- `W`, `H` = medidas de la hoja en mm; si no las hay, en px; si tampoco, 1.0.
- Textos de partida: los que no están `fuera`, son horizontales (±3°, `base_texto.horizontal`) y pasan por `_con_ocr_corregido`.
- Descarta los textos que no son de OCR cuya caja mide más de **2,5 ×** su `altura_mm`: son varios renglones entregados como uno solo o las letras del marco unidas. Su caja cubriría media hoja y quitaría cotas a acotado.
- `_circulos` y `_con_identificadores`.
- `renglones`: `_renglones` sin los textos que están dentro de un círculo, ordenados por (cy, cx).
- `tipica = altura_tipica(textos)`: mediana de `altura_mm`.
- `en_bloque`: renglones cuyo centro cae dentro de una tabla, de cualquier columna de las notas o de la caja de tolerancias, ampliadas **0,002** (normalizado).

**`_circulos(textos)`**
- Toma los círculos de la hoja (radio × W) y, en escaneos, las detecciones `clase == "globo"` (centro de la caja y radio = máx(ancho, alto)/2).
- Descarta los de r ≤ 0 o r > **0,05 × máx(W, H)**.
- Busca textos cortos `[A-Z0-9]{1,3}` a |dx| y |dy| ≤ **0,6·r** del centro. Si hay **exactamente 1**, el círculo queda con ese texto.

**`_con_identificadores(ids, textos, en_circulo)`**
- Para cada id con caja y título, busca un círculo existente con centro a ≤ **0,3·r**.
- Si no lo hay, busca el texto igual a `normalizar(numero)` a ≤ **0,6·r** y crea el círculo.
- Devuelve `forzados[id(círculo)] = título normalizado`.

**`circulo_junto(t)`** (h = alto del título en mm)
1. Primero, un círculo forzado no usado cuyo título está contenido en `t.norm`, con centro x < x0 + h y |cy − centro del título| ≤ **2·r**.
2. Si no, un círculo con **0,4·h ≤ r ≤ 2,2·h**, a la izquierda: **−0,5·h ≤ x0 − (cx + r) ≤ 2,5·h** y **y1 − 0,6·h ≤ cy ≤ y1 + 0,9·h**. Gana el más cercano a x0.
3. Si no lo hay, el que cierra el subrayado por la derecha (`_linea_bajo`): mismo rango de r, **x1 − 0,5·h ≤ cx − r ≤ fin_línea + 0,5·h** y |cy − y_línea| ≤ **0,6·r**. Gana el más a la izquierda.

**`referencia_en_circulo(c)`**
Busca, en la mitad inferior del círculo partido, renglones con |dx| ≤ r y cy > centro − **0,2·r** que coincidan con `CODIGO_PLANO` o con `[A-Z]{1,3}\d{3,}` («S-0002», «M0001»). Toma el primero.

**`ocupado(t)`, `en_celda(t)`, `subrayada(t)`**
`ocupado`: el renglón está en `en_bloque`. `en_celda`: su centro cae en una celda. `subrayada`: `_subrayada` con `_dentro_caja(t)`.

**`en_parrafo(t)`**
Detecta la continuación de una nota no abarcada. Busca un renglón arriba, en `[cy − 2,5·h, cy]`, que:
- no termine en `[.:;!?]`;
- tenga un hueco entre **−0,3·h y 0,8·h**;
- tenga el borde izquierdo a ≤ **0,5·h**;
- tenga alto a ±**0,25·h**;
- sea más largo que t.

**`entre(desde, hasta)`**
Renglones con el centro entre dos alturas normalizadas, buscados con `bisect`.

**`columna(t)`**
Límites [izq, der) de lo que cuelga del título. Otros títulos de la misma fila (cy ±**0,6·h**), de alto ±**0,3·h** y con letra de vista o `[A-Z]{3,}` cierran la columna por la izquierda o por la derecha. Se ignoran los que empiezan con una escala (`e[3] == 0`).

**`filas_debajo(t)`**
- Renglones en `(cy, cy + 3,2·h]`, no usados ni ocupados.
- Inicio en `[x0 − 3·h, x1 + 3·h]` y dentro de la columna.
- Agrupados por fila si |Δcy| ≤ **0,6 ×** el mínimo de los altos.
- Se queda con las filas cuyo primer texto empieza en ≤ x0 + **0,75·(x1 − x0)**.

**`continuacion(t)`**
Segundo renglón de un título partido.
- Solo se busca si el título es `grande` (altura ≥ **1,3 × típica**) o está subrayado.
- Toma el renglón más cercano en `(cy, cy + 2,5·h]` que se solape en x.
- Lo rechaza si:
  - hay otro texto en esa fila (|Δcy| ≤ 0,6 × el mínimo de los altos);
  - no está alineado (borde izquierdo o centro a > **1,5·h**);
  - su alto difiere en más de **0,25·h**;
  - el hueco vertical es > **0,6·h**;
  - está ocupado o contiene una escala.
- Acepta si:
  - `grande` y el título termina en «corte»: `[,\-–/&+]$` o `\b(AND|OF|FOR|WITH|THE|Y|DE|DEL|PARA|CON|LA|EL|LOS|LAS)$`;
  - `grande` y el renglón de abajo está subrayado y el de arriba no;
  - los dos renglones están subrayados (etiquetas de Inventor con cada renglón subrayado aparte).

**`titulo_mayor_debajo(t)`**
Hasta **3** iteraciones:
- Busca el renglón más cercano en `(cy, cy + 5·h]` que se solape en x, con −**0,2·h** ≤ hueco ≤ máx(**1,6·h**, **0,8** × su alto).
- Si su altura es ≥ **1,3 ×** la de t y tiene letra de vista o `PALABRA_VISTA`, devuelve ese título y los intermedios, siempre que esté alineado: el borde izquierdo del renglón anterior queda a ≤ **0,5** × su alto a la derecha del suyo.
- Se corta si el alto difiere > **0,25** o si hay una escala.

**`con_descripcion(v, lineas)`**
Pone los renglones de arriba como `nombre` y `titulo` de la vista, los antepone a `etiqueta` y a `cajas_etiqueta`, y une las cajas. Si el tipo era «vista», lo reclasifica con la descripción.

**`parece_titulo(n)`** (estático)
Devuelve False si:
- tiene más de **70** caracteres, no tiene `[A-Z]{3,}`, termina en «:» o coincide con `NIVEL`;
- coincide con `^[A-Z][A-Z0-9 .()/-]{2,40}:\s*\S` («ESTIMATED WEIGHT: 60LB.») y **no** con `PIEZA_Y_VISTA`;
- empieza con `^\(?\s*(SEE|VER|REF|NOTE|NOTA|TYP|TIP)\b`.

**`leer()`**
Aplica `vista(t)` a cada renglón no usado y no ocupado.

**`titulos_de_esquema()`**
Para hojas sin vistas rotuladas.
- Si alguna tabla tiene `tipo == "lista_planos"`, devuelve `[]`.
- Considera renglones no usados, no ocupados y fuera de celdas, con **≥ 2** palabras `[A-Z]{3,}` y sin `NO_ESQUEMA`.
- Los pasa por `vista(t, esquema=True)`; el `subtipo` por defecto es «esquema».

**`escala_debajo(ultima, filas)`**
- Revisa las **3** primeras filas. Acepta la escala si existe y la altura del título es ≥ **0,9 ×** la menor de la fila: un título no es más chico que su escala.
- Se corta si en la fila hay un texto ≥ **0,95 ×** la altura del título, porque es otro título.
- Si no encuentra, busca a la derecha en el mismo renglón: **0 ≤ a0 − x1 ≤ 3·h**, |b1 − y1| ≤ **0,35·h**, altura ≤ la del título y antes del límite derecho de la columna («DETAIL B  (2:1)»).

**`filas_referencia(filas, fila_escala)`** (estático)
Textos con `CODIGO_PLANO` en las filas anteriores a la de la escala («VER NUMERACIÓN EN PLANOS … Y …» sobre «SIN ESCALA»).

**`filas_leyenda(t, filas, fila_escala)`**
Hasta **2** filas después de la escala.
- Se corta si el paso vertical es > **1,8 ×** el alto de la fila anterior o el borde izquierdo queda a > **0,6 ×** ese alto del borde del título.
- Se descarta si:
  - algún texto mide > **1,1 ×** la altura de la escala;
  - no tiene `[A-Z]{3,}`;
  - tiene más de **70** caracteres;
  - contiene una escala;
  - empieza con `\d{1,2}\s*[.)]\s` (nota numerada);
  - está ocupado;
  - coincide con `[⌀Ø±]|\+/-|\b\d+\s*X\b|\bX\s*\d|\bUN[CF]\b|\bNPT\b|\bTYP\b|\bTIP\b`, que corresponde a cotas o llamadas.

##### Algoritmo de `_Lector.vista(t, esquema=False)` (l. 825-939), paso a paso
1. `propia = _buscar_escala(n, inferir = origen == "ocr")`: la razón sin dos puntos solo se deduce en lo leído por OCR.
2. **Pieza y vista (2.7.3):** `pieza_vista = PIEZA_Y_VISTA.match(n)`. Si coincide, `n_vista` es el texto desde el grupo `vista`; si no, es `n`.
3. `tipo_letra = _letra(n_vista)[0]`.
4. `titulo_n` = n sin la escala del mismo renglón, con `" -–:,;("` quitados de los extremos.
5. Sin `tipo_letra`, rechaza si no hay `[A-Z]{3,}` o si `parece_titulo` es falso.
6. `parrafo = en_parrafo(t)`: si es párrafo y no tiene letra de vista, rechaza.
7. Agrega continuaciones (`continuacion`) hasta **4** renglones en total.
8. `filas = filas_debajo(ultima)`. La escala es `propia` o, si no hay, `escala_debajo(...)`.
9. `circulo = circulo_junto(ultima)`; si hay varios renglones, también prueba con el primero. `subrayado = subrayada(ultima)`. `grande = altura(t) ≥ 1,4 × típica`; aquí el factor es 1,4 y en `continuacion` es 1,3.
10. Sin escala ni círculo pero subrayado: busca un `titulo_mayor_debajo`. Si ese renglón es una vista, devuelve `con_descripcion`: la descripción en letra menor pasa a ser el nombre.
11. Con letra de vista, si es párrafo o es `LETRAS_SECCION` sin escala propia, rechaza cuando no hay escala, subrayado, letra grande ni círculo («C-C» suelto, «SECTION A-A.» al final de una nota).
12. `clase_n` = `titulo_n` desde la vista (sin «PIEZA:»). `estricta` = la letra de vista o el primer patrón de `ETIQUETA_VISTA[5:8]` que coincide en la posición 0. Isométrico y explosión pueden estar en cualquier lugar si el texto tiene ≤ **4** palabras o hay escala, subrayado, letra grande o círculo.
13. Si no es estricta, se necesita una **señal**. Antes se calculan:
    - `sin_valor`: no hay escala, hay subrayado y la primera fila de abajo es solo `^(SCALE|ESCALA)\b\s*:?$`;
    - `palabra = PALABRA_VISTA.match(clase_n)`;
    - `debil`: la escala es solo una razón entre paréntesis, sin palabra de vista, subrayado, letra grande ni círculo.

    Cuenta como señal cualquiera de estas condiciones:
    - escala no débil;
    - `sin_valor`;
    - círculo con subrayado o con letra grande;
    - palabra de vista con subrayado o con letra grande;
    - letra grande y `PALABRA_EN_TITULO`;
    - modo esquema con subrayado y letra grande.

    Rechaza si no hay señal, si el renglón está en una celda, si `parece_titulo` es falso o si coincide con algún `TODAS_ETIQUETAS` (rótulos del cajetín). Con `sin_valor`, `fila_escala = filas[0][:1]`.
14. `tipo, letra = _clasificar_etiqueta(...)` sobre `[n_vista] + continuaciones` si hay letra de vista, o sobre `[clase_n]` si no.
15. `titulo` = `_texto_titulo(t, propia si len(titulo_n) > 2)` más los textos originales de las continuaciones. El título conserva «Pieza: Vista» completo.
16. `numerado = NUMERADO` sobre `titulo_n`. `numero` usa este regex («DETALLE 2», «CORTE 1-1», «DETAIL NO. 3»):
    ```
    ^(?:HALF\s+)?(?:SECTION|SECCION|CORTE|DETAIL|DETALLE|VIEW|VISTA)\s+(?:N[O°º]?\.?\s*)?{_C}(\d{1,2}){_C}(?:\s*-\s*{_C}\1{_C})?{_FIN}
    ```
17. `identificador` = el texto del círculo (normalizado) o, en este orden, `_letra(renglones_n[0])[2]`, `numero`, `_pieza(numerado, t)` y `_piezas_en_titulo(titulo_n, titulo)`. Si hay círculo, no hay letra y el identificador es `[A-Z]{1,2}`, ese identificador pasa a ser la letra.
18. Referencia:
    - Toma de la fila de la escala los textos con escala o con `CODIGO_PLANO`.
    - Si no hay referencia ni escala y la primera fila de abajo son solo códigos de plano, esa fila es la referencia («M-xxxx» bajo un título sin escala).
    - Si sigue sin referencia, usa `filas_referencia`.
    - Si aún no hay, usa `referencia_en_circulo`.
19. Leyenda: `filas_leyenda`. Se marcan como usados los renglones del título, la referencia, la escala, el círculo y la leyenda.
20. La caja del círculo se normaliza recortada a [0, 1]. `etiqueta` = [título] + el texto de la fila de referencia + el de la fila de escala. `cajas_etiqueta` lleva cada renglón por separado, porque la unión de un título de renglones de distinto largo abarcaría también una cota vecina. `escala_inferida` se toma del elemento [6] de la tupla de escala.

##### Versiones mencionadas en el código
`vistas.py` no tiene comentarios ni docstrings con número de versión.
- **En el código:** el comentario de `PIEZA_Y_VISTA` («Inventor 2025 (formato «…»): el nombre de la pieza antes de la vista, separado por dos puntos…») describe el cambio, pero sin número.
- **En `README.md` (l. 23), no en el código:** la 2.7.3 incorporó «títulos de vista con la pieza antes de los dos puntos («Yoke Plate B: Vista Lateral»: en la hoja 2 se reconocían 3 de 9 vistas y la escala «1/8» de una vista pasaba por la del cajetín)». Su prueba es `pruebas/probar_yoke.py` (18 comprobaciones).
- **Cómo se ve en el código:** el cambio actúa en dos puntos.
  - `parece_titulo` exime a `PIEZA_Y_VISTA` del rechazo «dato: valor».
  - `vista()` clasifica con `n_vista`/`clase_n` sin la pieza. Por eso «VISTA LATERAL» queda al comienzo y lo reconoce el patrón estricto `^VISTA\s+(…LATERAL…)`.

##### Quién la llama
- `zonas.py:16` re-exporta `ESCALA_ILEGIBLE`, `ETIQUETA_VISTA` y `vistas`. `zonas.analizar` (l. 24) hace `hoja.vistas = vistas(hoja)` y la llama `reglas_dm.py:210`.
- `reglas_dm.py` usa `zonas.ESCALA_ILEGIBLE` (l. 1280, 1354, 1645-1647) y lee `subrayada` y `referencia`.
- `acotado.py` excluye `caja_etiqueta` de las vistas al buscar cotas (l. 213) y usa `hoja.vistas` (l. 159).
- Serializan o muestran los campos de vista: `motor._vista` (l. 99-115), `partes.py`, `reporte.py` e `ia.py`.

---

#### `rvp/cotas.py`

##### Responsabilidad
Lee cada cota completa y la comprueba. Según el docstring (l. 1-16):
- **Lectura:** con objetos de Inventor la cota trae sus textos agrupados; en PDF y escaneos se lee de un solo texto. Obtiene:
  - valor principal y prefijo (⌀, R, SR, ⌴⌀, ↧);
  - cantidad («4X», «4 AGUJEROS ⌀12»);
  - rosca («5/8-11 UNC - 2B»);
  - notas («MIN.», «TÍP.», «CORE DRILL DEPTH»);
  - unidad escrita con su equivalente («145.00mm [5.71]»);
  - tolerancias: apiladas con signo («77.750 +.000/-.015»), simétricas («±.062») o límite (apiladas sin signo, o en un renglón «15.00/15.50»);
  - variable de una tabla en lugar del valor («"A"», «L1 - 80.00 REF»).
- **Comprobaciones:** formato del valor y de la tolerancia (ASME Y14.5 §4.3, §5.3), símbolo de diámetro y de grado y, con `.idw`, coincidencia con la longitud dibujada.
- **Comparación con lo dibujado (solo `.idw`):** la distancia entre las puntas de flecha de una cota lineal o de diámetro, dividida entre la escala real de la vista, debe dar el valor escrito con la precisión con que está escrito. Si no coincide, la cota pudo sobrescribirse o la geometría quedó desactualizada (ASME Y14.5 §4.4.9). En escaneos no se mide nada.

##### Dependencias
- **Biblioteca estándar:** `math`, `re` y `fractions.Fraction`.
- **Módulos internos:** ninguno. No usa fitz, cv2 ni numpy.
- **Entradas por duck typing:** espera objetos `Texto` (`texto`, `caja`, `altura_mm`, `origen`, `rotacion`, `grupo`) y crea copias con `type(t)(texto=…, caja=…, altura_mm=…, origen=…)`. Usa `hoja` con `ancho_mm`, `alto_mm`, `vistas` y `cotas`.

##### Estructura de salida: dict de cota (`_cota`, l. 498-504)

| Clave | Contenido |
|---|---|
| `id` | str |
| `tipo` | «cota», «cota_lineal», «cota_diametro», «cota_radio», «cota_angular», «chaflan», «nota_agujero» o «cota_nivel» |
| `valor` | str |
| `numero` | float o None |
| `prefijo`, `tol_sup`, `tol_inf` | str |
| `limites` | [str, str] o None |
| `cantidad`, `rosca` | str |
| `otros` | [str] |
| `texto` | str |
| `caja` | caja |
| `altura_mm` | float |
| `referencia` | bool: texto entre paréntesis o que contiene `\bREF\b` |
| `flechas` | [[x, y], [x, y]] |
| `corregida` | bool |

Claves que se agregan según el caso:
- `unidad`: «mm», «in» o «m».
- `nivel`, `coma_decimal`, `limites_en_renglon`, `ajuste`.
- `geometria`, que pone `medir`: `{estado: "coincide"|"distinta"|"no_medible", motivo, vista, escala, medido, unidad, diferencia}`.
- `fuera`, que pone `acotado`.

`NOMBRES_TIPO` traduce el tipo a etiqueta de pantalla: `cota_lineal` → Lineal, `cota_diametro` → Diámetro, `cota_radio` → Radio, `cota_angular` → Ángulo, `chaflan` → Chaflán, `nota_agujero` → Nota de agujero, `cota` → Cota y `cota_nivel` → Nivel.

##### Constantes y expresiones regulares (transcritas)

**Números y prefijos**
- `NUM = r"(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)"`
- `PIES`, para pies y pulgadas como «5'-2 1/4"», «29' 3/4"», «2'-4"», «12'». Con guion la marca de pulgada puede faltar.
  ```
  \d+'(?:\s*-\s*(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)\"?|\s*(?:\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+)\")?
  ```
- `SIGNOS = {"+", "-", "±", "−", "+/-"}`
- `PREFIJOS = ("S⌀", "SØ", "SR", "Ø", "⌀", "R", "□", "⌴", "⌵", "↧", "CR")`
- `RE_NUMERO = [+\-±−]?\s*(?:{PIES}|{NUM}(?:\s*°(?:\s*\d+')?|\")?)`
- `RE_CANTIDAD = ^(\d+)\s*[X×]\b`
- `_NOTAS = (?:(?:[,;]\s*|\s+(?=[^\d\s]))(?P<resto>.+))?$`

**Chaflanes y radios**
- `CHAFLAN = ^(?:(?P<cant>\d+)X\s+)?(?P<val>NUM)\s*\"?\s*[X×]\s*(?P<ang>\d+(?:\.\d+)?)\s*°$` (sin distinguir mayúsculas)
- `CHAFLAN_NOTAS`: igual, con `\s*X\s+` en la cantidad, `(?:MM)?` opcional y `_NOTAS` al final.
- `_NOTA_CHAFLAN = (?:TYP|T[IÍ]P|ALL\b|BOTH|AMB[OA]S|TOD[OA]S?|M[AÁ]X|M[IÍ]N|REF|EQ|\()`
- `CHAFLAN_C = ^(?:(?P<cant>\d+)\s*X\s+)?C\s?(?P<val>\d+\.\d+|\d+(?=\s+_NOTA_CHAFLAN))_NOTAS`. Es el chaflán a 45° con «C» (ISO 13715, ASME Y14.5). Con valor entero exige una nota de chaflán, para no confundirlo con «C4 AND D5» (zonas), «C1 CYLINDER» o «C10 X 15.3» (perfil canal).
- `RADIO_SIN_VALOR = ^(?P<cant>\d+)X\s+(?P<pre>S?R)$`

**Roscas y tornillería**
- `RE_ROSCA`:
  ```
  \b\d+(?:\s+\d+/\d+|/\d+|\.\d+)?\s*-\s*\d+\s*(?:UNC|UNF|UNEF|UNS|UN|NPTF?|NPS|BSPT?)\b(?:\s*-\s*\d[AB])?|\bM\d+(?:\.\d+)?(?:\s*[X×]\s*\d+(?:\.\d+)?)?\b
  ```
- `TORNILLERIA`: palabras como SCREWS, BOLTS, NUTS, WASHERS, STUDS, RIVETS, PLUGS, ANCHORS, LONG, LG, HEX, SOCKET, SOC, TORNILLOS, PERNOS, TUERCAS, ARANDELAS, ESPÁRRAGOS, REMACHES, TAPONES, ANCLAS, LARGO, HEXAGONAL, INSTALL\w*, TORQUE, TIGHTEN\w*, INSTAL\w*, APRIET\w* y APRET\w*. Una rosca seguida del largo y de estas palabras es la descripción de un tornillo, no la cota de un agujero. La usa `acotado.py:668`; `cotas.py` no.

**Ajustes y desviaciones**
- Ajuste ISO 286:
  - `_LETRA_AGUJERO = (?:JS|CD|EF|FG|Z[ABC]|[A-HJKMNPR-VX-Z])\d{1,2}`: excluye las letras I, L, O, Q y W.
  - `AJUSTE = (?-i:{agujero}(?:\s*/\s*{eje en minúscula})?|{eje en minúscula})(?![\w.])`: mayúscula para el agujero, minúscula para el eje.
- `_CERO = 0(?:\.0+)?(?![\d.])`
- `_DESV = {NUM}(?:\s*°(?:\s*\d+(?:\.\d+)?')?|')?`: la tolerancia de un ángulo lleva grados o minutos.
- `_DESVIOS`: «+a/−b», «+a +b», «+0.2/0» y «0/-0.02» (la desviación nula en mm sin signo, ASME Y14.5 §5.3.1).
  ```
  (?P<s1>[+\-])\s*(?P<t1>_DESV)(?![\d.])\s*/?\s*(?:(?P<s2>[+\-])\s*(?P<t2>_DESV)|(?<=[\s/])(?P<z2>_CERO°?))|(?<=[\s(])(?P<z1>_CERO°?)\s*/?\s*(?P<s3>[+\-])\s*(?P<t3>_DESV)
  ```

**Cota en un solo texto**
- `_COTA`, en este orden:
  1. cantidad opcional `(?P<cant>\d+)\s*[X×]\s+`;
  2. prefijo `(?P<pre>[⌴⌵][⌀Ø]|S⌀|SØ|SR|Ø|⌀|R|□)?`;
  3. valor `(?P<val>{PIES}|{NUM}(?:\s*°(?:\s*\d+')?)?)`;
  4. límite opcional: `\s*[/\\]\s*(?P<lim>NUM)` o `-(?P<lim_guion>\d*\.\d+)`;
  5. ajuste opcional `(?P<ajuste>AJUSTE)`;
  6. tolerancia opcional, entre paréntesis o no: `(?P<pm>±|\+/-)\s*(?P<tol>_DESV)` o `_DESVIOS`;
  7. unidad: `(?P<unidad>MM|IN|\")`, o bien `\s+(?P<unidad_mm>MM)\b`, o bien `\s+(?P<unidad_in>IN|\")(?=\s*(?:\[|$))`. «IN» solo cuenta pegado al valor o al final, no en «IN LINE»;
  8. equivalente opcional `\[\s*(?P<alt>NUM)\s*(?:MM|IN|\")?\s*\]`.

  «↧» y «CR» están en `PREFIJOS` pero no en el grupo `pre` de `_COTA`.
- `RE_COTA_TEXTO = _COTA + \s*(?P<resto>(?:\(?REF\.?\)?|TYP\.?|T[IÍ]P\.?|M[IÍ]N\.?|M[AÁ]X\.?)?)$`
- `RE_COTA_NOTAS = _COTA + _NOTAS`

**Variables, cantidades y referencias**
- `RE_EXPRESION = ^(?P<val>[A-Z]\d{0,2}\s+[-+]\s+(?:\d*\.\d+|\d{2,})|\"[A-Z]\d{0,2}\")\s*(?P<resto>…REF/TYP/TÍP/MÍN/MÁX…)?$`. El signo va entre espacios y el número lleva decimales o dos cifras: «B-4» es una zona, no una cota.
- `CANTIDAD_PALABRA = ^\(?(?P<cant>\d+)\)?\s*(?P<palabra>AGUJEROS?|TALADROS?|ROSCAS?|HOLES?)\b[\s,:]*(?P<resto>.+)$`
- `CANTIDAD_ANGULO = ^(?P<cant>\d+)[X×]\s+\d+(?:\.\d+)?\s*°(?:\s*\d+')?(?P<resto>\s.*)?$`: «4X 90°» frente al chaflán «2 X 45°».
- `REFERENCIA = ^\(\s*(?P<dentro>[^()=]+?)\s*\)$`: cota de referencia (ASME Y14.5 §4.4.6), no «(=90°)».

**Niveles y corchetes**
- `NIVEL = ^(?P<pre>EL|ELEV|NIV|N\.\s?P\.\s?T)\.?\s*(?P<val>[+\-−±]?\s*\d+\.\d+|[+\-−±]\s*\d+)\s*(?P<unidad>MTS?\.?|M)?$`. Sin decimales ni signo («EL 5») no se toma, porque en español puede ser el artículo.
- `NIVEL_SIN_PUNTO = ^((?:EL|ELEV|NIV)\.?\s*[+\-−±]?\s*\d+)\s(\d{1,3}\s*(?:M|MTS?\.?)?)$`: «EL -11 55» se lee como −11.55.
- `CORCHETE_OCR = \[\s*(\d*\.\d+?|\d+?)[1lI|](?=\s|$)(?![^\[]*\])`

##### Funciones numéricas
- **`numero(valor)`:** convierte en float:
  - «45°» y «30°15'» (minutos/60);
  - pies y pulgadas → pulgadas (12·pies + pulgadas: «5'-2 1/4"» → 62.25);
  - «9 7/16», «1/2», «.500».
  Devuelve None si no es número.
- **`denominador(valor)`:** denominador de la fracción final, aunque lleve «"»; 0 si no hay fracción.
- **`decimales(valor)`:** cantidad de cifras después del punto.
- **`precision(valor, denominador_hoja=0)`:** media unidad del último dígito escrito.
  - Con fracción (o si la hoja usa fracciones y el valor no tiene punto): **0,5 / máx(den, den_hoja, 16)**, por ejemplo 1/32.
  - Con d decimales: **0,5·10⁻ᵈ**.
  - Entero: **0,5**.
- **`rosca_ocr(s)`:** corrige la clase de rosca leída por el OCR con «8» en lugar de «B»: `(\b(?:UNC|UNF|UNEF|UNS|UN)\s*-\s*[123])8\b` → «\1B» (las clases van de 1A a 3B).

##### Lectura de una cota de varios textos: `armar(tipo, textos, caja, ident="", hoja_mm=(1000.0, 1000.0), flechas=None)`
1. Si queda **un solo texto** sin `grupo`, prueba `de_texto` y lo devuelve si funciona.
2. **`_ejes(textos, hoja_mm)`** pasa cada texto a ejes de la cota en mm:
   - u va a lo largo del texto y v hacia el renglón siguiente.
   - La rotación es la del primer texto numérico (o la del primero): u = x·cos − y·sen y v = x·sen + y·cos.
   - Si el texto está inclinado (|cos| > **0,02** y |sen| > **0,02**, con `altura_mm`), usa grueso = **1,38 × altura_mm** y recalcula el largo real: máx(grueso, (ancho − grueso·s)/c) si c ≥ s, o (alto − grueso·c)/s en otro caso.
   - `h = máx(0,3, alto)` en mm.
3. `numeros`: textos que, sin prefijo (`_sin_prefijo`), coinciden con `RE_NUMERO` y no son un signo suelto.
4. **`_signo(n)`:** el signo escrito en el propio texto, o un texto-signo a la izquierda con **u0 − 1,3·h ≤ u1(signo) ≤ u0 + 0,3·h** y |Δv| < **0,6·h**. «−» se convierte en «-» y «+/-» en «±».
5. Dos textos están **alineados** si el mínimo de |Δu0|, |Δu1| y |Δcentro| es < **0,6·h**. Un texto está **apilado** si tiene otro número alineado con **0,5·h < |Δv| < 1,8·h**.
6. **Principal:**
   - Entre los números libres (sin signo y no apilados), el de mayor `round(h, 1)` y, si empatan, el de menor u0.
   - Si no hay libres pero hay **≥ 2** apilados sin signo, es una **cota límite**: el de arriba es el principal y `limites = (arriba, abajo)`.
   - Si tampoco, el primer número.
7. **Tolerancias** (si no es cota límite): números con u0 ≥ u1 del principal − **0,5·h** y |Δv| < **1,3·h** que tengan signo o estén apilados.
   - Con 2, la de arriba es `tol_sup` y, sin signo, toma «+»; la de abajo es `tol_inf` y toma «−». La nula «0» o «0.0» sin signo queda así (`_desviacion`, ASME Y14.5 §5.3.1).
   - Con 1, es `tol_sup` = su signo o «±», más el valor.
8. **Prefijo:** textos de `PREFIJOS` (o «⌴⌀», «⌵⌀») pegados a la izquierda, con u1 ≤ u0 del principal + **0,6·h** y |Δv| < **0,8·h**. También se extrae del inicio del valor `(⌴⌀|⌵⌀|S⌀|SØ|SR|Ø|⌀|R|↧|⌴|⌵)`, salvo en un chaflán. Del valor se quita «^\d+\s*[X×]\s+».
9. **Unidad:** «in» si el valor termina en cifra + «"» o coincide con `PIES`. Con «"» y sin «'» se quita la marca del valor.
10. **Cantidad y rosca:** la primera coincidencia de `RE_CANTIDAD` y de `RE_ROSCA`. Si no hay principal pero sí rosca, el valor es la rosca.
11. **`texto`:** se arma en orden de lectura (renglón = round(Δv / (**1,2**·h_ref)), luego u0).
    - El principal se escribe con los dos límites («arriba abajo») y la tolerancia.
    - El prefijo se pega al número siguiente.
    - Se limpian los espacios después de ⌀, Ø, ↧, ⌴, ⌵ y □, entre ⌴/⌵ y ⌀, y junto a los paréntesis.
12. `otros` = los textos restantes que no son signos ni prefijos. `altura_mm` = la máxima.

##### Lectura de un solo texto: `de_texto(t, tipo="cota", caja=None, ident="", notas=False)`
**Coma decimal (`_coma_decimal`):**
- Cambia `(?<![\d.,])(\d+),(\d+)(?![\d.,])` por punto, salvo cuando tiene 3 cifras tras la coma y la parte entera no es «0» («1,500» puede ser 1.5 o 1500). Si después queda `\d,\d`, devuelve None.
- Si el texto es de OCR, marca `corregida=True`, porque la coma suele ser el punto mal leído.
- Si no, el texto vuelve a escribirse con la coma original y se marca `coma_decimal=True`.

**`_de_texto`, en este orden:**
1. Junta «⌴ ⌀» y «⌵ ⌀».
2. **Solo OCR:** aplica `NIVEL_SIN_PUNTO` y `_corchete_ocr`. Si cambió algo, relee y marca `corregida`.
3. **`NIVEL`:** cota de nivel en metros: tipo «cota_nivel», `numero` = float del valor con signo, `nivel=True` y `unidad="m"` si está escrita. No se le aplican las reglas de formato en mm.
4. **`REFERENCIA` «( … )»:** lee lo de adentro. Un solo dígito sin prefijo, cantidad ni tolerancia no es cota («(2)»). Si lo es, `referencia=True`.
5. **`CANTIDAD_PALABRA`** (solo con `notas`): lee el resto. Exige prefijo (⌀ o R) y que el resto no traiga cantidad propia; en otro caso es un renglón de nota («4 HOLES 12 MM APART»). La palabra va al principio de `otros`.
6. **Solo OCR, «°» leído como 0:** `^((?:\d+\s*[X×]\s+)?(NUM)\s*[X×]\s*)([1-8]\d)0$` se corrige a «…45°» si el ángulo es 45 o el primer número no es entero («1/8 x 450» → 1/8 X 45°). «2 X 100» sería una cantidad.
7. **`CANTIDAD_ANGULO`:** si la cantidad es > 1 y no aparece «CHAM» o «CHAF», es una repetición y no un chaflán.
8. **`CHAFLAN`** o **`CHAFLAN_NOTAS`** → «chaflan», con valor «v X a°». **`CHAFLAN_C`** → «v X 45°» con prefijo «C». En los dos casos se exige `_resto_valido`.
9. **`RADIO_SIN_VALOR`** («16X R») → «cota_radio» con valor vacío.
10. «(\d+) X » pasa a «\1X ».
11. **Solo OCR**, correcciones de símbolos (la cota resultante queda `corregida` salvo la «x» minúscula):
    - «x» minúscula de la cantidad;
    - «@», «ø», «Φ», «φ», «"» o un «0» seguido de 1-9 al inicio → «⌀»;
    - «RI», «Rl», «R|» → «R1»;
    - «o», «º», «*» o «'» al final de 1-3 cifras → «°»;
    - «WP.» al final → « TYP.».
12. `RE_COTA_TEXTO`, o `RE_COTA_NOTAS` con `notas`. Si no coincide y hay `notas`, prueba `RE_EXPRESION`: cota con variable de tabla, de tipo «cota».
13. **Rechazos:**
    - `_resto_valido` falso: el resto empieza con `:\s*\d` (es una escala «1 : 5») o no tiene `[A-Za-z0-9ÁÉÍÓÚÑáéíóúñ@&#%(\[⌀Ø±°]`;
    - valor con «/» que no es número («4/0» de un símbolo de soldadura);
    - una tolerancia que empieza con `0\d` (una fecha como «2011-09-08»);
    - ajuste junto a un ángulo («45° C2»);
    - ajuste que empieza con «M» sin «⌀» («4 M6» es una rosca métrica);
    - límites no verosímiles (`_limites_verosimiles`: con «/», no numéricos, máximo 0 o |a−b| > **0,2 × máx**);
    - límite con guion y distintos decimales («25-0.5»).
14. **Tipo:** si el tipo era «cota», pasa a «cota_diametro» si el prefijo lleva ⌀ (Ø se normaliza a ⌀), a «cota_radio» con R o SR, a «cota_angular» si el valor lleva «°», o queda «cota».
15. **Tolerancias:** «±t»; «s1t1 / s2t2» (o la nula z2); «z1 / s3t3».
16. `otros` = [unidad, «[alt]», resto]. Se marcan `limites_en_renglon`, `unidad` («mm», o «in» para IN, «"» o PIES) y `ajuste` sin espacios.

**`_corchete_ocr(s)`**
Corrige el «]» leído como «1», «l», «I» o «|».
- Si el carácter final es «1» y el valor principal trae unidad, compara con la conversión (÷ **25,4** para MM, × **25,4** para IN o «"»).
- Se queda con la lectura más cercana. Ejemplo del docstring: 145.00 mm son 5,709 in.

##### Comparación con lo dibujado: `medir(hoja, unidades=None)` (solo `.idw`)
1. W y H en mm. Toma las vistas con `escala` y `caja` que no están `fuera`; si no hay, devuelve None.
2. `den` = el mayor denominador de fracción entre las cotas de la hoja.
3. Cada cota se marca `no_medible` con su motivo si:
   - no es `cota_lineal` ni `cota_diametro`, no tiene número o lleva «°» (motivos «radio, ángulo o nota» o «sin valor numérico»);
   - está fuera de la hoja;
   - no tiene exactamente **2** flechas.
4. `largo` = distancia entre flechas en mm. Vistas candidatas: las de distancia del punto medio a la caja ≤ **50 mm** (`_distancia_caja`); si no hay, la más cercana.
5. `valor_dibujado = largo / escala / (25,4 si es «in», o 1)`. Hay coincidencia si |dibujado − número| ≤ `precision(valor, den)` + **0,002 × número** + **1e-3**.
6. Cuenta los aciertos para «in» y para «mm». La unidad es la indicada si es válida o la de más aciertos. Sin unidad dada, si los aciertos son < **50 %** de las medibles, la unidad queda None y cada cota es `no_medible` («no se determinaron las unidades del plano»).
7. Por cota:
   - `coincide` con vista, escala, medido (4 decimales) y unidad;
   - si no, `distinta` con la vista más cercana y `diferencia` (4 decimales).
8. Devuelve la unidad con más aciertos si alcanza el **50 %** de las medibles; si no, None.

**`formato_medido(c)`**
Escribe lo medido como fracción `limit_denominator(64)` si el valor escrito es fracción o un entero en pulgadas. En otro caso usa máx(decimales del valor, 1) decimales.

**`escala_corta(e)`**
- None o 0 → «?».
- e ≥ 1 → «e:1».
- e < 1 → «1:round(1/e)» si la diferencia con el entero es < **0,02**; si no, «1:x» con 3 cifras significativas.

##### Comprobaciones: `revisar(c, unidades=None)` → [(nombre, estado, detalle, código)]
- **Nivel:** devuelve solo («Nivel», «No verificable», …, «»).
- **Formato** (valor numérico sin «°», sin «/» y sin rosca):
  - **mm:**
    - «.5» → Revisar E-04: lleva cero antes del punto;
    - `\d+\.0+` (si no es cota límite) → Revisar E-04: un entero se escribe sin punto ni ceros;
    - `\d+\.\d*[1-9]0+` sin tolerancia ni límite → Revisar E-04: sobran ceros;
    - en otro caso, Correcto E-04.
  - **in:** `0\.\d+` → Revisar E-05 (sin cero); en otro caso, Correcto E-05.
- **Tolerancia:**
  - Cota límite:
    - superior < inferior y no escrita en un renglón → Revisar F-04 (mm) o F-05 (in): el límite superior va arriba;
    - distintos decimales → Revisar F-05;
    - en otro caso, Correcto F-05.
  - Con tolerancias:
    - **in:** decimales distintos de los de la cota (salvo 0), §5.3.2; cero unilateral sin signo y decimales (+.000).
    - **mm:** nula con signo «+0» o «−0.0», §5.3.1; dos tolerancias con distintos decimales (salvo la «0»), §5.3.1.
    - En ambos casos, la superior escrita con «−» y la inferior con «+» es un error de orden.
    - Código F-05 en pulgadas y F-04 en los demás casos.
- **Diámetro** sin ⌀ ni Ø (y sin rosca) → Revisar E-12.
- **Radio:**
  - sin número → «Valor», «Con dudas»;
  - con número: «R» antes del valor, buscada con `(?<![A-Z])S?R(?=\s*[\d.]|\s*$)` → Correcto; si falta → Revisar (ASME Y14.5 §4.5.3), sin código.
- **Ángulo** sin «⌒» ni «^»: con «°» → Correcto; sin «°» → Revisar, E-13.
- **«REF»** → Revisar E-08: ASME Y14.5-2018 usa paréntesis.
- **Geometría:** «coincide» → Correcto E-14; «distinta» → Revisar E-14 («cota sobrescrita o geometría desactualizada»).

**`estado(comprobaciones)`**
Devuelve «Revisar», «Correcto» o «Sin comprobaciones». No encontré quien la llame dentro de rvp: `verificacion.revisar_cotas` calcula su propio estado, que también incluye «Con dudas».

##### Versiones mencionadas
`cotas.py` no tiene ninguna mención de versión; el «12.7» de la l. 329 es un ejemplo numérico. Fuera del módulo, `lista_dm.py:302` dice: «2.3: cotas frente a lo dibujado en el .idw», que corresponde a `medir` y al código E-14.

##### Quién la llama
- **`acotado.py`** (`from . import cotas as lectura_cotas`):
  - `armar` para las anotaciones de `.idw` (l. 76) y para grupos de textos (l. 734 y 772);
  - `de_texto` (l. 609, 622, 733-741);
  - `numero` (l. 300-301) y `rosca_ocr` (l. 725);
  - las constantes `RE_ROSCA`, `RE_EXPRESION`, `CHAFLAN`, `TORNILLERIA`, `AJUSTE` y `PREFIJOS`.
- **`reglas_dm.py`:** `medir` (l. 225), cuyo resultado sirve de unidad «geometría de las cotas» si no había otra; `escala_corta` y `formato_medido` (l. 3413).
- **`verificacion.revisar_cotas`:** `revisar` (l. 497) y `NOMBRES_TIPO` (l. 508).
- **`reporte.py:27`:** importa `RE_ROSCA`.

---


**Convenciones del código** (de `modelos.py`, comentario de `Caja`):
- Una **caja** es `(x0, y0, x1, y1)` en fracciones de 0 a 1 del ancho y del alto de la hoja, con y hacia abajo.
- Salvo que se diga otra cosa, las distancias de cajetin.py están en **altos de texto**: `h = _alto(etiqueta)` = `caja[3]-caja[1]`, con un mínimo de `1e-4`.
- Algunas están en mm. Para eso se usa `hoja.ancho_mm` / `hoja.alto_mm`, y si no hay dato, 1000 mm.

Los nombres de la organización, sus dependencias, las personas y los números de plano reales que aparecen en los comentarios se cambiaron por marcadores como ‹ORG›. Los valores reales están al final, en «Datos internos (no publicar)».

---

#### `rvp/cajetin.py`: lectura del cajetín (cuadro de rótulo)

##### Responsabilidad
Lee el cajetín de cada hoja y llena `hoja.datos_rotulo`, `hoja.rotulo` (la caja del cajetín) y `hoja.rotulo_confianza`. Para cada campo empareja el rótulo con su valor:
- número de plano, título, escala, fecha, revisión;
- dibujado, diseñado, verificado, revisado, presentado y aprobado;
- tamaño, proyecto y hoja.

Cuando el número de plano, el título, el proyecto, la hoja, el tamaño o la revisión no tienen rótulo, los deduce. El módulo docstring dice que «Mejora la lectura de la versión 1 para los planos de ‹dependencia› (formatos ‹ORG› en inglés y en español)».

##### Dependencias
- **Biblioteca estándar:** solo `re`.
- **Módulos internos:** `from . import estructura, vision`; `from .documento import normalizar`; `from .extraccion import CAMPOS, PATRON_FECHA, PATRON_PERSONA, bloque_revisiones, orden_revision`; `from .modelos import Texto`; `from .vision import contiene, expandir, union`. Dentro de `leer()` importa en diferido `from .marco import marco_lineas`.
- **Dependencias indirectas:** OpenCV y NumPy, a través de `vision.densidad_tinta`, `vision.detectar_rotulo`, `vision.detectar_marco` y `estructura.celdas_grandes`.
- **Funciones auxiliares que usa:**
  - `normalizar` pasa a mayúsculas, quita tildes y espacios repetidos, cambia «º/°» por «O» y une las letras sueltas (`documento.normalizar`).
  - `contiene(caja,x,y)` comprueba si el punto está dentro de la caja.
  - `union(cajas)` devuelve la caja que envuelve a todas (None si no hay ninguna).
  - `expandir(caja,dx,dy)` agranda la caja y la recorta a [0,1].

##### Entradas y salidas

**Entrada de `leer(hoja, img=None, patron_numero=PATRON_NUMERO)`:**
- `hoja` es la dataclass `modelos.Hoja`. Se usan estos campos: `textos`, `texto_vectorial`, `rotulo`, `marco`, `tablas`, `notas`, `tolerancias`, `celdas`, `bloques`, `vistas`, `lectura["imagenes"]`, `ancho_mm`, `alto_mm` y `lineas` (a través de estructura y marco).
- `img` es una `vision.ImagenHoja` o None.
- `patron_numero` es una regex.

**Dataclass `Texto`** (modelos.py, para referencia):

| Campo | Tipo | Valor por defecto / contenido |
|---|---|---|
| `texto` | str | |
| `caja` | Caja | |
| `altura_mm` | float | 0.0 |
| `origen` | str | "pdf"; valores: pdf, ocr, dxf, idw |
| `norm` | str | |
| `fuente` | str | |
| `rotacion` | float | grados, sentido antihorario |
| `grupo` | str | |
| `vista` | str | |
| `fuera` | bool | |
| `palabras` | list | |

Propiedades: `cx`, `cy`, `alto`.

**Salida:** `leer` devuelve `datos`, que también queda en `hoja.datos_rotulo`. Es un diccionario `{clave_campo: dict}`. Cada dict puede tener estas claves:

| Clave | Tipo | Significado |
|---|---|---|
| `valor` | str | Valor leído; "" si el rótulo no tiene valor |
| `etiqueta` | str | Texto del rótulo; "" si no tiene rótulo |
| `caja_etiqueta` | Caja | Caja del rótulo |
| `caja` | Caja | Unión de la caja del rótulo y la del valor |
| `sin_etiqueta` | True | El valor se dedujo sin rótulo |
| `compuesto` | True | El valor vino de un rótulo con barras |
| `valores` | list[str] | Varias personas en un mismo campo |
| `firma` | True | Firma manuscrita |
| `origen` | "tabla de revisiones" | Solo en `revision`, si salió de la tabla |

La clave interna `_original` se borra antes de devolver.

**Efectos sobre `hoja`:** cambia `hoja.marco`, `hoja.rotulo` y `hoja.rotulo_confianza`.

##### Rótulos reconocidos (`extraccion.CAMPOS`, importado por cajetin)

Las regex se aplican sobre `norm`. El orden de las filas es el del diccionario, y en ese orden se prueban los campos en `_rotulo_de` y `_asignar`.

| Clave | Nombre | Regex de rótulos (`etiquetas`) | Regex del valor | Opciones |
|---|---|---|---|---|
| `numero_plano` | Número de plano | `\bPLANO\s*(N\s*O\|NUMERO\|NUM\|#)`, `\b(N\s*O\|NUMERO)\.?\s*(DE\s+)?(PLANO\|DIBUJO)\b`, `\bDWG\.?\s*(NO\|#)`, `\bDRAWING\s+(NO\|NUMBER)\b`, `^PLANO\s*:?$`, `\bDIBUJO\s+(N\s*O\|NUMERO\|NUM)` | `(?=[A-Z0-9\-_./]*\d)[A-Z0-9][A-Z0-9\-_./]{2,}` | |
| `titulo` | Título del plano | `\bTITULO\b`, `\bTITLE\b`, `\bNOMBRE DEL PLANO\b`, `^CONTENIDO\s*:?$` | `[A-Z0-9][^\n]{3,}` | `valor_completo` |
| `escala` | Escala | `\bESCALA\b`, `\bSCALE\b` | escala en pulgadas `n/n"=n'-n"` (va primero); `\d+\s*[:/]\s*\d+`; `\bS\s*/\s*E\b`; SIN ESCALA, `\bNTS\b`, INDICADA, SE INDICA, COMO SE MUESTRA, VARIAS, AS SHOWN, AS NOTED, NOT TO SCALE, FULL SIZE, `\bHALF\b`, `\bN\s*/\s*A\b`, `\bNONE\b` | |
| `fecha` | Fecha | `\bFECHA\b`, `\bDATE\b`, `^ISSUED\s*:?$`, `^(EMITIDO\|EMISION)\s*:?$` | `PATRON_FECHA` (= `fechas.PATRON`) | |
| `revision` | Revisión | `^(N\s*O\.?\s*)?(DE\s+)?REV(\.\|ISION)?\s*(N\s*O\.?)?\s*:?$`, `\bREV(\.\|ISION)?\s*(N\s*O\|#)?\s*:`, `^REVISION\s+(N\s*O\|ACTUAL\|VIGENTE)` | `^[A-Z0-9]{1,3}$` | `valor_en_linea`: `^[A-Z0-9]{1,3}\b` |
| `disenado` | Diseñado por | `\bDISENAD[OA]\b`, `^DIS\.?\s*:?$`, `^DIS\.\s*:`, `\bDESIGNED\b`, `^DISENA[A-Z]{0,2}\s*:?$`, `^AUTHOR\s*:?$`, `^AUTOR\s*:?$`, `^DISENO\s*:` (comentario: «DISEÑÓ:»; el cargo «DISEÑO DE MÁQUINAS» no cuenta) | `PATRON_PERSONA` | `valor_completo` |
| `dibujado` | Dibujado por | `\bDIBUJAD[OA]\b`, `\bDIBUJO\s*:`, `\bDIBUJO\s*$`, `\bDRAWN\b`, `^DIB\.?\s*:?$`, `^DIB\.\s*:`, `^DRN\.?(\s*BY)?\s*:?$`, `^DRAFTED(\s+BY)?\s*:?$`, `^ELABOR(ADO\|O)(\s+POR)?\s*:?$`, `^PREPARED(\s+BY)?\s*:?$` (comentario: «ELABORÓ», «PREPARED BY») | `PATRON_PERSONA` | `valor_completo` |
| `verificado` | Verificado por | `\bVERIFICAD[OA]\b`, `^VERIF\.?\s*:?$`, `^VERIF\.\s*:`, `\bCHECKED\b`, `^VERIFIC[A-Z]{0,3}\s*:?$`, `^CHK['’]?D?\.?(\s*BY)?\s*:?$` | `PATRON_PERSONA` | `valor_completo` |
| `revisado` | Revisado por | `\bREVISAD[OA]\b`, `\bREVISO\b`, `\bREVIEWED\b`, `\bREV\.?\s*POR\b` | `PATRON_PERSONA` | `valor_completo` |
| `presentado` | Presentado por | `\bPRESENTAD[OA]\b`, `\bSUBMITTED\b`, `^PRESENT[A-Z]{0,3}\s*:?$` (comentario: una firma tapa el resto) | `PATRON_PERSONA` | `valor_completo` |
| `aprobado` | Aprobado por | `\bAPROBAD[OA]\b`, `\bAPROBO\b`, `\bAPPROVED\b`, `\bAPROB\.?\s*POR\b`, `^APROBA\w{0,2}\s*:?$`, `^APP(R\|['’]?D)\.?(\s*BY)?\s*:?$` | `PATRON_PERSONA` | `valor_completo` |
| `tamano` | Tamaño de hoja | `\bTAMANO\b`, `^SIZE\s*:?$`, `\bSHEET SIZE\b`, `^FORMATO\s*:?$` | `\b(A[0-4]\|ARCH\s*[A-E]\|ANSI\s*[A-E]\|[A-E]\|B2\|CARTA\|TABLOIDE\|LETTER\|TABLOID)\b` | |
| `proyecto` | Proyecto | `^PROYECTO\s*:?$`, `\bPROYECTO\s*:`, `^PROJECT(\s+(NAME\|TITLE))?\s*:?$`, `\bPROJECT(\s+(NAME\|TITLE))?\s*:`, `\bNOMBRE DEL PROYECTO\b` | `[A-Z0-9][^\n]{3,}` | `valor_completo` |
| `hoja` | Hoja | `\bH\s?OJA\b`, `\bSHEET\b`, `\bLAMINA\b` | `\b\d+\s*(DE\|/\|OF)\s*\d+\b\|^\d+$` | |

- `PATRON_PERSONA = r"[A-Z]{2,}|(?:[A-Z]\.\s?){2,}"` (extraccion.py).
- Con `valor_completo`, el valor es el texto entero del candidato. Sin esa opción, es solo lo que coincide con la regex, escrito con las mayúsculas del plano (`_como_en_plano`).
- Los rótulos bilingües («FECHA/DATE») nombran dos veces el mismo campo y `rotulos_compuestos` no los parte (ver 1.6).

`vision.PALABRAS_ROTULO` también se usa en `_es_rotulo` para contar rótulos al buscar el cajetín: `\bPLANO\b`, `\bDIBUJ`, `\bREVISAD`, `\bREVISO\b`, `\bAPROB`, `\bESCALA\b`, `\bFECHA\b`, `\bPROYECTO\b`, `\bHOJA\b`, `\bTITULO\b`, `\bDISEN`, `\bCONTRATO\b`, `\bREV\b`, `\bSCALE\b`, `\bDRAWN\b`, `\bCHECKED\b`, `\bAPPROVED\b`, `\bSHEET\b`, `\bDATE\b`, `\bLAMINA\b`.

##### Constantes del módulo (transcritas)

| Constante | Valor / regex | Uso |
|---|---|---|
| `PATRON_NUMERO` | `^(?:[A-Z]{1,3}\s*[-–]\s*){0,4}[A-Z]{0,3}\d{2,5}\s*[-–]\s*[A-Z0-9]{1,6}(?:\s*[-–]\s*[A-Z0-9]{1,6}){0,3}$` | Número de plano sin rótulo: hasta 4 prefijos de 1-3 letras; luego 0-3 letras y 2-5 cifras; guion y 1-6 alfanuméricos; hasta 3 grupos más. Se puede cambiar con `config["patron_numero"]` (reglas_dm.preparar_hoja) |
| `CODIGO_PLANO` | `^[A-Z0-9]{1,8}(?:\s*[-–/_]\s*[A-Z0-9]{1,8}){1,5}$` | Código con barras o guiones bajos. `_es_codigo_plano` exige además al menos una letra, un grupo `\d{3}` y largo ≥ 8 (para no tomar «1/4» ni «1/2») |
| `INSTITUCIONAL` | `\b(AUTORIDAD\|DEPARTAMENTO\|DIVISION\|EDIFICIO\|REPUBLICA\|GERENTE\|VICEPRESIDENTE\|VICEPRESIDENCIA\|INGENIERIA\|MECANICA\|ELECTRICA\|SUPERVISOR\|‹ORG_ES›)\b` | Descarta textos como valor de persona |
| `ENCABEZADO` | `\b(AUTORIDAD\|DEPARTAMENTO\|DIVISION\|EDIFICIO\|REPUBLICA\|GERENTE\|VICEPRESIDENTE\|VICEPRESIDENCIA\|SUPERVISOR\|‹ORG_ES›\|‹ORG_EN›\|DE\s+INGENIERIA)\b\|^INGENIERIA\b` | Renglón institucional o de cargo que no es título. Según el comentario, «MECÁNICA» o «ELÉCTRICA» sueltas sí pueden ser título |
| `_CARGOS` | `GERENTE\|SUBGERENTE\|VICEPRESIDENTE\|PRESIDENTE\|SUPERVISORA?\|JEF[EA]\|SUBJEF[EA]\|DIRECTORA?\|SUBDIRECTORA?\|COORDINADORA?\|ESPECIALISTA\|ADMINISTRADORA?\|ASESORA?\|ANALISTA\|INGENIER[OA]\|ARQUITECT[OA]\|DIBUJANTE\|PROYECTISTA\|INSPECTORA?\|MANAGER\|ENGINEER\|SUPERINTENDENT\|CHIEF\|DESIGNER\|DRAFTSMAN\|DRAFTER\|CHECKER\|SPECIALIST\|COORDINATOR\|ADVISOR\|CONSULTANT\|REPRESENTATIVE\|OFFICER\|LEADER` | Base de CARGO y CARGO_INICIO |
| `CARGO` | `\b(<_CARGOS>\|ENCARGAD[OA]\|INTERIN[OA]\|TECNIC[OA]\|EQUIPO\s+DE\|SECCION\s+DE\|UNIDAD\s+DE\|OFICINA\s+DE)\b` | Un cargo no es un nombre (`_candidatos`, `_nombres_partidos`) |
| `CARGO_INICIO` | `^(<_CARGOS>)\b` | Un renglón que empieza por cargo no es título. Según el comentario, «UNIDAD DE POTENCIA» o «EQUIPO DE BOMBEO» sí pueden ser título |
| `EMPRESA` | `\b(INC\|LTD\|LLC\|CORP\|CORPORATION\|COMPANY\|ENGINEERS\|INGENIEROS\|CONSULTORES\|CONSULTANTS\|CONSTRUCTORA\|SUITE\|AVENUE\|AVENIDA\|STREET\|CALLE\|TEL\|FAX)\b\|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b\|^(GRUPO\|GROUP)$` | Logotipo, dirección o teléfono. «GRUPO» solo cuenta si está suelto |
| `ESTADO` | `\b(RELEASED\|LIBERADO\|PRELIMINAR[YE]?\|FOR\s+CONSTRUCTION\|PARA\s+CONSTRUCCION\|NOT\s+FOR\s+CONSTRUCTION\|AS[-\s]BUILT\|FOR\s+(REVIEW\|APPROVAL\|BID\|INFORMATION)\|PARA\s+(REVISION\|APROBACION\|LICITACION)\|SIN\s+FIRMA\|SOLO\s+(PARA\s+)?REFERENCIA\|(FOR\s+)?REFERENCE\s+ONLY\|COPIA\s+NO\s+CONTROLADA\|UNCONTROLLED\s+COPY\|BORRADOR)\b` | Sello de estado o marca de agua; no es título. «DRAFT» suelto no está (comentario: «DRAFT TUBE» es una pieza) |
| `PROYECTO_EN_TITULO` | `^(PROYECTO\|PROJECT)\b\|\b(PROYECTO\|PROJECT)$` | Renglón del proyecto dentro del bloque del título |
| `CONECTOR` | `(DE\|DEL\|LA\|LAS\|LOS\|EL\|Y\|E\|EN\|PARA\|CON\|OF\|THE\|AND\|FOR\|TO\|AT\|IN)` | Renglón que continúa en el siguiente |
| `TAMANOS` | `(A[0-4]\|ARCH\s*[A-E]1?\|ANSI\s*[A-E]\|B2\|TABLOIDE\|TABLOID\|CARTA\|LETTER)` | Tamaño sin rótulo (fullmatch) |
| `FIRMA` | `"(firma manuscrita)"` | Valor que se pone a una persona firmada a mano en un escaneo |
| `SELLO_PROFESIONAL` | `\bSELLO\b`, `\bIDONEIDAD\b`, `\bLICENCIA\b`, `\bLIC\.\s*\d`, `\bJ\.?\s?T\.?\s?I\.?\s?A\b`, `\bFIRMA\b`, `\bLEY\s+\d+`, `\bJUNTA\s+TECNICA\b` | Recuadro del sello profesional («Anexo 33»). Según el comentario, «SEAL» no está porque en inglés también es una pieza («CYLINDER SEAL») |
| `HOJA_SIN_ETIQUETA` | `(\d{1,3})\s*(?:/\|DE\|OF)\s*(\d{1,3})` | Hoja «n/N» sin rótulo |
| `REFERENCIA_ANTES` | `\b(SEE\|VER\|REFER(ENCE)?(\s+TO)?\|REF\.?\|SEGUN\|PER\|USE\|USAR)\b[\s.,:]*$\|\b(SEE\|VER\|REFER(ENCE)?(\s+TO)?\|SEGUN\|PER)\b[\s.,:]*(PLANO\|DWG\.?\|DRAWING\|DIBUJO)\b[^;]*$` | Si el texto antes del rótulo coincide, el rótulo cita otro plano y se descarta (`_opciones`) |
| `TOLERANCIA_MM` | `3.0` | Separación máxima en mm entre celdas vecinas del cajetín (`_celdas_del_cajetin`) |
| `SIGUE_ROTULO` | `(BY\|POR\|NO\|NUM\|NUMERO\|NR)` | Palabra que completa un rótulo |
| `HUECO_PALABRA` | `0.35` | Hueco máximo entre palabras, en altos de caja. Comentario: «Inventor: 0,15 a 0,2» |
| `ROTULO_EN_RENGLON` | `(?<![A-Z0-9])(ESCALA\|SCALE\|FECHA\|DATE\|DIS\|DIB\|VERIF\|DISENADO\|DIBUJADO\|VERIFICADO\|REVISADO\|PRESENTADO\|APROBADO\|DRAWN\|CHECKED\|APPROVED\|HOJA\|SHEET\|TAMANO\|SIZE\|PLANO\s+N[O.]*)\s*\.?\s*:` (compilada) | Parte renglones que traen varios campos (`partir_rotulos`) |
| `PERSONAS` | `("dibujado", "disenado", "verificado", "revisado", "presentado", "aprobado")` | Campos de persona |
| `CONFUSIONES_OCR` | pares `CG, OD, OQ, O0, D0, I1, IL, L1, S5, B8, Z2, UV, EF` (como frozenset) | `_consenso` |
| `TITULO_TABLA` | `\b(LISTA\s+DE\s+(PARTES\|PLANOS\|MATERIALES)\|PARTS\s+LIST\|BILL\s+OF\s+MATERIALS?\|DRAWING\s+LIST)\b` | Título de una tabla vecina; no es título del plano |

##### Funciones, en el orden del archivo

**Utilidades geométricas y de texto**
- `_alto(t)`: alto de la caja, con mínimo `1e-4`.
- `_horizontal(t)`: devuelve `|((rotacion+180) % 360) - 180| < 3` (grados).
- `_area(c)`: área de la caja.
- `_celda(t, celdas)`: la celda más pequeña que contiene el centro del texto y tiene área mayor que **1.2 ×** el área del texto. None si no hay.
- `_solapa_x(a, b)`: las dos cajas se solapan en x.
- `_como_en_plano(original, valor)`: busca el valor en el texto original sin distinguir mayúsculas (los espacios cuentan como `\s+`) y devuelve el tramo tal como está escrito («27-Ago-2024», no «27-AGO-2024»).
- `_valor(etq, textos, patron, completo, persona, celdas)`: devuelve el primer candidato `{valor, caja}`. **No consta ninguna llamada a `_valor` en rvp\** (definida y sin usar).

**Reconocer rótulos**
- `_rotulo_de(norm)` → clave o None. Prueba los rótulos de CAMPOS en orden. Al primero que coincide, quita la coincidencia y limpia el resto con `strip(" :.-#=/")`. Es rótulo puro si quedan **≤ 2 caracteres** o si el resto es `SIGUE_ROTULO + r"[\s:.#]*"`.
- `_es_etiqueta(t)`: el texto es un rótulo, o varios separados por «/» en los que cada parte, no vacía, es un rótulo («DESIGNED/CHECKED»).
- `_es_rotulo(t)`: coincide con `vision.PALABRAS_ROTULO` o con algún rótulo de CAMPOS. Sirve para contar rótulos.
- `_es_codigo_plano(norm)`: ver CODIGO_PLANO.
- `_revision_ocr(valor)`: cambia `I→1` y `O→0`, porque esas letras no se usan como revisión («ABI» → «AB1»). tablas.py tiene su propia `_revision_ocr` (línea 85).

**Excluir tablas, notas y tolerancias**
- `caja_tabla(tabla, textos, celdas)`: recorta a lo ancho de su encabezado la caja de una tabla que **no** es de revisiones. Si falta `caja`, `encabezado_caja` o `celdas`, o si la tabla es `tipo == "revisiones"`, devuelve la caja sin cambios.
  1. Toma las «propias»: las celdas de los textos cuyo centro está en `expandir(encabezado, 0.001)` y que miden de ancho menos de **0.6 ×** el ancho de la tabla.
  2. Si hay menos de 2, devuelve la caja sin cambios.
  3. Calcula la mediana de los bordes de arriba y de abajo, con tolerancia `tol = 0.25 × (abajo − arriba)`.
  4. «Alineadas» son las celdas con los dos bordes dentro de `tol`. Si hay menos de 2, devuelve la caja sin cambios.
  5. Devuelve `(max(caja.x0, x0−0.001), caja.y0, min(caja.x1, x1+0.001), caja.y1)`.
- `_excluidas(hoja, textos, celdas)` → `(filas, bloques)`.
  - `filas`: lista de `(caja, ancho de su tabla)` con el encabezado y cada `fila["_caja"]` de cada tabla. El ancho es `caja_tabla(...)` o `(0,0,1,1)`.
  - `bloques`: las `n["cajas"]` (o `n["caja"]`) de cada nota, más `hoja.tolerancias["caja"]`.
- `_libres(textos, filas, bloques)`: textos que se usan como rótulo o valor.
  - Descarta los textos con el centro en un bloque (expandido 0.001).
  - Descarta los textos dentro de una fila (expandida 0.001) **y** dentro del ancho de su tabla. Un texto de una fila que cae fuera del ancho de la tabla vuelve al cajetín.

**Unir palabras sueltas: `unir_palabras(textos, celdas=())`**

Une las palabras escritas como textos separados (comentario: PDF de Inventor 2023).
1. Separa los textos horizontales (`_horizontal`) de los demás. Los demás pasan sin cambios.
2. Ordena los horizontales por `(cy, x0)` y arma renglones. Un texto entra en uno de los **últimos 6 renglones** si su centro difiere en ≤ **0.25 × min(altos)**.
3. Dentro de cada renglón, ordenado por x0, une `actual` con `b` si se cumplen las tres condiciones:
   - los altos difieren en ≤ **0.2 × max(ha, hb)**;
   - el hueco está en `−0.2·min(ha,hb) ≤ hueco ≤ max(HUECO_PALABRA·max(ha,hb), 0.6·letra)`, donde `letra = (ancho_a + ancho_b) / max(1, len_a + len_b)`. El comentario explica que un espacio mide unos 0,3 em;
   - están en la misma celda, o alguno no tiene celda.
4. El nuevo `Texto` une los textos con un espacio y usa la unión de las cajas. Toma `altura_mm` = máx., `origen`, `fuente` y `rotacion` de `actual`, y `norm=normalizar(...)`. Conserva `grupo` y `vista` solo si son iguales en los dos; si no, quedan "".
5. Excepción: si `actual` es un rótulo, solo se une cuando lo unido también es rótulo **y** `_continua_rotulo(actual, b, junto)` es verdadero. Así no se une el rótulo con el comienzo de su valor («SCALE:» + «AS», «DRAWN:» + «JY …»).
- `_continua_rotulo(actual, b, junto)`: es verdadero si la palabra siguiente, sin « .:#», queda vacía o es `SIGUE_ROTULO`. También si algún rótulo de CAMPOS coincide en `junto.norm` y termina más allá de `len(actual.norm.rstrip(" .:#")) + 1` («SHEET» + «SIZE»).

**Partir renglones y rótulos compuestos**
- `partir_rotulos(t)`: solo para `origen` "ocr" o "pdf" y cuando `len(norm) == len(texto)`.
  - Toma como cortes los comienzos de `ROTULO_EN_RENGLON`.
  - Parte el renglón si hay ≥ 2 cortes, o 1 corte que empieza después de la posición 2. En ese último caso agrega el corte 0.
  - La caja de cada parte se reparte en proporción a la posición de sus caracteres.
- `rotulos_compuestos(libres)` → `({clave: dato}, [textos usados])`. Sirve para «AUTHOR/CHECKED/REVIEWED  FR/NB/GL».
  1. Parte el texto por «/» (≥ 2 partes, ninguna vacía). Cada parte debe ser un rótulo; se corta en la primera que no lo es.
  2. Se descarta si alguna parte no es rótulo **o si hay claves repetidas** (un rótulo bilingüe «FECHA/DATE» no se parte).
  3. Busca un texto libre que no sea rótulo, con el mismo número de partes por «/», y en el que cada parte coincida con `CAMPOS[k]["valor"]` (sobre `normalizar(v)`).
  4. Costo a la derecha, si `−0.5h ≤ dx ≤ 30h` y `|dy| ≤ 1.8h`: `dx + 4|dy|`.
  5. Costo debajo, si `0 < dy ≤ 3.2h` y se solapan en x: `40h + 3dy`.
  6. Se queda el de menor costo. Escribe `{valor, etiqueta, caja_etiqueta, caja: unión, compuesto: True}`.

**Buscar valores de un rótulo**
- `_valor_de_otro(c, etq, rotulos, celdas)`: el texto `c` es el valor de **otro** rótulo `o` que tiene a su izquierda en el mismo renglón.
  - Condiciones: `|o.cy − c.cy| ≤ 0.6·max(ho, alto_c)`, `−ho ≤ c.x0 − o.x1 ≤ 12·ho`, y que estén en la misma celda (o que no haya celdas).
  - No cuenta si el rótulo del campo está en el mismo renglón de `c` y queda entre `o` y `c`. Para eso: `|etq.cy−c.cy| ≤ 0.6·max` y `etq.x1 ≤ c.x0 + h_etq`.
- `_candidatos(etq, textos, patron, persona, celdas, celdas_rotulo, rotulos)` → `[(costo, texto, valor)]` ordenado por costo. Con `dx = c.x0 − etq.x1` y `dy = c.cy − etq.cy`:

  **Descartes:**
  - `|dy| > 8h`, `dx > 31h` o `c.x1 < etq.x0 − 2h`.
  - `c` es un rótulo o es solo `[_\-\s.]+`.
  - Si es una persona: `c` coincide con INSTITUCIONAL, CARGO o PATRON_FECHA.
  - `c` está en otra celda que es la celda de otro rótulo (`celdas_rotulo`). Si es una persona, también cuando esa celda es más alta que **2.5 ×** la celda del rótulo (el recuadro del título).
  - `_valor_de_otro(...)`.

  **Costos** (se usa la primera fila que cumple):

  | Posición | Condición | Costo |
  |---|---|---|
  | A la derecha, mismo renglón | `−0.5h ≤ dx ≤ 30h` y `|dy| ≤ 1.8h` | `dx + 4·|dy|` |
  | Debajo, alineado a la izquierda | `0 < dy ≤ 3.2h` y `−2h ≤ c.x0−etq.x0 ≤ 12h` | `40h + 3·dy + |c.x0−etq.x0|` |
  | Misma celda, bajo la línea de firma, a la derecha | misma celda, `0 < dy ≤ 4.5h`, `dx ≥ −0.5h` | `50h + dx + 4·dy` |
  | Misma celda, encima del rótulo (nombre sobre la línea) | misma celda, `−5h ≤ dy < 0`, solapa en x | `70h + 3·|dy|` |
  | Encabezado de columna con el valor más abajo (no persona) | `0 < dy ≤ 7h`, solapa en x, ningún texto entre medio | `80h + 3·dy` |

  Después aplica `patron` sobre `c.norm.strip(" .:-")`.

  **Regla para personas:** se aplica si el mejor candidato está **debajo** del rótulo con costo < **40h**. Si hay otro candidato con costo < 40h, **encima** del centro del rótulo, solapado en x con el primero, con `origen != "ocr"`, de altura ≥ la del primero y en la misma situación de celda, ese pasa al primer lugar. Es el nombre escrito sobre la línea de firma frente al nombre impreso debajo. Con OCR no se aplica, porque lo leído sobre la línea puede ser la firma.

**Asignar textos a los campos**
- `_opciones(libres, zona, celdas, ajenas)` → `(opciones, primeras)`. Para cada campo de CAMPOS:
  1. Reúne sus rótulos: el primer patrón que coincide, siempre que el texto anterior a la coincidencia no coincida con `REFERENCIA_ANTES`.
  2. Si alguno está dentro de `zona`, se quedan solo los de dentro.
  3. Si algunos, no todos, están en títulos de vistas (`ajenas`), esos se quitan.
  4. Los ordena por `(0 si está en la zona, si no 1, −(cx+cy))`, es decir, hacia la esquina inferior derecha. `primeras[clave]` es el primero.
  5. Para cada rótulo, revisa lo que sigue en el mismo texto: quita «:.-#=» y `^(POR|BY)\b[\s:.\-#=]*`. Si queda algo que no es otro rótulo y coincide con `valor_en_linea` (o `valor`), y no es solo `POR|DE|NO|BY`, se toma como valor con costo `0.0` y `texto=None`, con las mayúsculas originales.
  6. Si no, agrega los `_candidatos`.
- `_asignar(opciones)`: cada texto queda como valor de **un solo** campo.
  - Recorre los campos en una cola; cada uno toma su opción actual.
  - Si la opción es un valor en la misma línea (`texto is None`), termina.
  - Si el texto está libre, lo toma.
  - Si ya es de otro campo y el costo propio es **menor** que el de ese campo, se lo quita; el otro pasa a su siguiente opción y vuelve a la cola.
  - Si no, avanza a su siguiente opción.
- `_varios_verifican(datos, opciones, elegidas, zona)`: para las PERSONAS, cada rótulo adicional del mismo campo, dentro de la zona, aporta su valor más cercano que no sea dato de otro campo. `d["valores"]` lleva todos los nombres sin repetir, ordenados por `(round(cy, 2), cx)` del rótulo, cuando hay más de 1.

**Corregir lecturas con OCR (solo hojas no vectoriales)**
- `_nombre_ocr(valor, original)` → `(valor, es_firma)`.
  - Si el original tiene ≥ **3** letras y todas son minúsculas, devuelve `(FIRMA, True)`.
  - `(?<=[A-Za-z]{3})[01]{1,3}\b` → cambia `1→l` y `0→o` (cero o uno al final de un apellido).
  - `(?<![A-Za-z])([A-Z]),(?=\s*[A-Z])` → `\1.` (coma leída en lugar del punto de una inicial).
- `_letras(valor)`: `[(posición, carácter normalizado)]` de las letras y cifras.
- `_consenso(valor, cuentas)`: con clave de ≥ **4** caracteres, si otra lectura del mismo largo aparece **más** veces en la hoja y difiere en **un solo** carácter de `CONFUSIONES_OCR`, se cambia ese carácter. Una letra nunca se cambia por una cifra.
- `_consenso_nombres(datos, textos)`: cuenta las claves de letras de todos los textos y aplica `_consenso` a `valor` y a `valores` de las PERSONAS (salvo firmas). Si `valores` queda con un solo nombre, se quita.
- `_separadores_fecha(valor, caja, textos)`: aplica a un valor con la forma `(\d{1,2})\s+([^\W\d_]{3,10}\.?)\s+(\d{2,4})`. Si hay un texto suelto «-», «–», «—» o «/» con `cx` dentro de la caja y `cy` entre `y0 − 0.3·alto` e `y1 + 0.3·alto`, rearma la fecha como «d - MES - aaaa» (o con «/»).

**Ubicar el cajetín**
- `rotulo_por_bloques(hoja, textos, grandes=None)` → `(caja, confianza)` o None.
  - Excluye las celdas de las tablas `lista_partes` y `lista_planos`: centro en `expandir(caja_tabla, 0.002)`.
  - En hojas vectoriales usa como piezas `hoja.bloques` más `grandes` (por defecto `estructura.celdas_grandes`), sin las de esas listas.
  - Para cada bloque, toma la unión de sus celdas propias y la amplía hasta **4** veces con `_celdas_del_cajetin(..., alineadas_solo=True)`.
  - Cuenta los textos `_es_rotulo` que caen dentro y gana el bloque con más.
  - Devuelve `(mejor, min(95, 60 + 5·puntos))` solo si **puntos ≥ 3**.
  - Para referencia: `estructura.celdas_grandes` toma recuadros de **más de 40 mm** hasta `ALTO_MAXIMO_GRANDE = 150` mm de alto, ancho ≥ 2.5 mm, ≤ **8 %** de la hoja y relleno ≥ 80 %.
- `_logotipos(textos, hoja, celdas=())` → conjunto de `id()` de los textos de un logotipo.
  - Parte de los textos que coinciden con EMPRESA y se extiende a los textos pegados.
  - Pegado significa solapar en x con hueco vertical `gy ≤ 0.8·h`, o solapar en y con hueco horizontal `gx ≤ 1.5·h`. Los huecos están en mm, `h` = máx. de las alturas en mm.
  - Si los dos textos tienen celda, tiene que ser la misma.
  - También lo usa `reglas_dm.textos_de_logotipos`, con `getattr`.
- `_celdas_del_cajetin(usadas, celdas, hoja, alineadas_solo=False)`: celdas cuyo centro cae en la unión de las usadas (expandida `tx = 3.0/ancho_mm`, `ty = 3.0/alto_mm`). También las pegadas arriba o abajo con el mismo ancho, y, sin `alineadas_solo`, las pegadas a los lados con el mismo alto.
- `_rotulo_por_celdas(hoja, usadas, datos, textos, celdas)`: cajetín de una hoja vectorial. Es la unión de las celdas usadas, ampliada hasta **4** veces con los `hoja.bloques` alineados que no se solapan con otras tablas (`caja_tabla`), más la caja del número de plano.

**Título y proyecto**
- `_titulo_posible(t, numero, valores, zona_sello, patron_numero, tablas)`: un texto puede ser parte del título si no cumple ninguna de estas condiciones:
  - es TITULO_TABLA dentro de una tabla expandida 0.015 (o en cualquier lugar si no se leyeron tablas);
  - es un rótulo;
  - está en la zona de un sello;
  - coincide con ENCABEZADO, CARGO_INICIO, EMPRESA o ESTADO;
  - es el número de plano o el valor de otro campo, o coincide entero con `patron_numero`;
  - tiene la forma `\d{1,2}[-/]\w{2,3}[-/]\d{2,4}`, o es solo `[_\-\s.]+`;
  - `len(norm) ≤ 3`;
  - es una inicial con apellido `(?:[A-Z]\.\s?)+[A-Z]+`;
  - contiene `\b(ESCALA|SCALE)\b` o `\b(ING|ARQ|LIC|DR|SR)\.\s*[A-Z]{2,}`;
  - empieza (re.match) con un rótulo de CAMPOS que no empieza por «^».
- `_continuaciones(excluidos, textos)`: renglones que siguen a un renglón excluido (encabezado o cargo) que termina en CONECTOR. El renglón siguiente cumple `0 < dy ≤ 2.2·ha` y `|alto − ha| ≤ 0.3·ha`, y además va centrado (`|Δcx| ≤ 0.25·ancho`) o alineado a la izquierda (`|Δx0| ≤ 2·ha`). Se encadena mientras siga terminando en conector.
- `_n_renglones(textos)`: empieza un renglón nuevo si `Δcy > 0.5·alto`.
- `_grandes(textos, factor)`: textos con altura ≥ `factor ×` la mayor, en orden de lectura `(round(cy, 3), cx)`.
- `_centrados(textos, celda)`: quita los textos apartados (`|cx − centro| > 0.2·ancho`) que además comparten renglón con otro (`|Δcy| < 0.6·max alto`). Es el lugar y el país a los costados del título.
- `_separar_proyecto(renglones)` → `(proyecto, titulo)`. El proyecto es el primer renglón con PROYECTO_EN_TITULO más los que lo continúan por CONECTOR al final o al comienzo. El título es lo que sigue (o lo de antes, si después no hay nada).
- `_titulos_de_vistas(hoja, celdas)`: cajas de los títulos de vistas (expandidas 0.002) con `escala_texto`, `sin_escala` o `identificador`, sin `origen=="idw"`. No cuentan los que están en una celda de área < **0.03**.
- `_cajas_ajenas_al_titulo(hoja, celdas)` → `(títulos de vistas, imágenes pegadas de área < 0.02)`. De las imágenes solo se descarta lo leído con OCR.
- `_titulo(hoja, datos, libres, region, usadas, celdas, patron_numero)`: solo se ejecuta si el título no tiene valor y hay región.
  1. **Sellos:** textos con SELLO_PROFESIONAL. La zona de cada sello es la unión de los sellos con `|Δcx| < 0.06`, expandida `(0.004, 0.025)`.
  2. **Logotipos:** `_logotipos` sobre los textos de `expandir(region, 0.02)`.
  3. **Posibles:** `_titulo_posible`, sin logotipos ni títulos de vistas, y sin lo leído con OCR dentro de imágenes chicas. Se quitan además las `_continuaciones`.
  4. **Con ≥ 2 celdas usadas:** para cada celda de `_celdas_del_cajetin` toma `(alto máx., n.º de renglones)`. Entre las celdas con alto ≥ **0.8 ×** el mayor, gana la de más renglones (y luego la de más alto). Título = `_grandes(_centrados(renglones), 0.45)`.
  5. **Sin celdas:** `_grandes` de los posibles dentro de `expandir(region, 0.005)` con factor **0.55** (vectorial) o **0.7** (escaneo).
  6. `_separar_proyecto`. Si el proyecto no tenía valor, se llena con los renglones unidos por espacio y `sin_etiqueta: True`. Si ya tenía valor, el título es todo el bloque.
  7. `datos["titulo"]` es la unión de los renglones con `" / "` y `sin_etiqueta: True`. Devuelve la celda del título.

**Personas partidas y revisión desde la tabla**
- `_nombres_partidos(datos, textos)`: solo en hojas vectoriales. Une un nombre partido en dos renglones (ejemplo del comentario: «PRESENTADO: ING. ‹NOMBRE›» / «‹APELLIDO›», formato ‹ORG› 2025).
  - Solo aplica si el valor está a la derecha en el mismo renglón: `|caja.y0 − e.y0| ≤ 0.3h` y `caja.x1 > e.x1`.
  - El renglón siguiente cumple `0.8h ≤ t.y0 − e.y0 ≤ 1.6h` y empieza bajo el rótulo, con `|x0 − e.x0| ≤ 0.5h`.
  - Las palabras se encadenan si están separadas por ≤ **0.8h**.
  - No puede ser rótulo, CARGO ni INSTITUCIONAL. Debe coincidir con `[A-Z][A-Z.\s'\-]*` y tener largo ≥ 3.
  - Solo se une si el resto **no cabía** en el primer renglón: el espacio libre hasta el siguiente texto de la derecha es ≤ `ancho + h`.
- `_revision_de_tabla(hoja, datos, textos, usados)`: solo aplica si la revisión no tiene valor.
  1. Toma la primera tabla `revisiones` con filas. Si no hay, usa `extraccion.bloque_revisiones` (lectura por la columna REV).
  2. Se quedan las filas con `[A-Z0-9]{1,3}`.
  3. Si hay un rótulo REV y su centro **no** está en `expandir(caja_tabla, 0.005)`, termina: es una casilla del cajetín y se deja vacía. El docstring dice que completarla ocultaría la casilla vacía (B-03) y haría coincidir a la fuerza la comparación con la tabla (B-11).
  4. Si no, toma la fila máxima según `orden_revision` y escribe `{valor, etiqueta, caja_etiqueta, caja, sin_etiqueta: not previo, origen: "tabla de revisiones"}`.
- `orden_revision` (extraccion.py) es la clave de orden. Una revisión numérica da `(1, int, "")` y una de letras `(0, 0, v.rjust(3))`, así que las numéricas van por encima de las de letras.

##### Algoritmo principal: `leer(hoja, img=None, patron_numero=PATRON_NUMERO)`
1. `textos` = los textos de la hoja sin `fuera`.
2. En hojas vectoriales: `marcos = marco_lineas(hoja)` y `grandes = estructura.celdas_grandes(hoja)`. En las demás, `grandes = []`.
3. Con `img`:
   - `hoja.marco` = el que ya tenía, o `marcos[0]`, o `vision.detectar_marco(img)`.
   - `hoja.rotulo` y su confianza salen de `rotulo_por_bloques(...)`, o si no de `vision.detectar_rotulo(img, textos)`. Este último da confianzas de `min(95, 55+6n)`, `min(92, 50+4n)`, `min(90, 50+6n)`, `min(70, 35+5n)` o 40.
4. `celdas = hoja.celdas + grandes`. Aplica `_excluidas` y `_libres`, y luego `unir_palabras` y `partir_rotulos` a cada texto.
5. `zona = expandir(hoja.rotulo, 0.03)`.
6. `rotulos_compuestos`. Lo usado ahí se quita de `libres_simples`.
7. `_opciones(libres_simples, zona, celdas, _titulos_de_vistas(...))` y luego `_asignar`.
8. Arma `datos` con el primer rótulo de cada campo:
   - sin valor asignado: `valor ""`;
   - con valor: `{valor, etiqueta, caja_etiqueta, caja, _original}`;
   - en la fecha de hojas no vectoriales se aplica `_separadores_fecha`.
9. Los compuestos llenan los campos que quedaron sin valor.
10. `_varios_verifican`.
11. **Número de plano sin rótulo:**
    - Cerca: textos con `cx > 0.4 y cy > 0.5`, o dentro de la zona, que no tengan forma de fecha.
    - Candidatos: los que coinciden enteros con `patron_numero`. Si no hay ninguno y el patrón es el de por defecto, los que cumplen `_es_codigo_plano`.
    - Gana el máximo por `(altura_mm o alto, cx+cy)`. Queda con `sin_etiqueta: True`.
12. **Hoja sin rótulo** (con zona): un texto que coincide entero con `HOJA_SIN_ETIQUETA`.
    - Debe estar dentro de `expandir(hoja.rotulo, 0.004)` y cumplir `0 < n ≤ N ≤ 200`.
    - Si hay celdas, debe tener una de área < **0.03** (una fracción de cota junto al cajetín no es la hoja).
13. **Tamaño sin rótulo:** un texto que coincide entero con TAMANOS dentro de la zona.
14. Hojas no vectoriales:
    - a las personas con rótulo se les aplica `_nombre_ocr` (marca `firma`) y también a `valores`;
    - después, `_consenso_nombres`.
15. **Firma por tinta** (con `img` y hoja no vectorial): para cada persona sin valor, mide la tinta a la derecha del rótulo.
    - Caja revisada: `(e.x1 + 0.2h, e.y0 − 1.2h, min(1, e.x1 + 22h), e.y1 + 0.6h)`, recortada al rótulo.
    - Si el ancho es > h y `vision.densidad_tinta` (sin las cajas de texto ni las líneas) es > **0.025**, pone `valor = FIRMA` y `firma = True`.
16. Hojas vectoriales: `_nombres_partidos`.
17. `_revision_de_tabla`. En hojas no vectoriales, la revisión pasa además por `_revision_ocr`.
18. `usadas` = celdas de área < **0.03** de los textos usados por los campos con valor, sin el número de plano.
19. `region` = unión de `hoja.rotulo` y las cajas de los campos con valor. Si no había rótulo, `hoja.rotulo = region` con confianza **60**.
20. `_titulo(...)`. En hojas vectoriales con ≥ **3** celdas usadas, `hoja.rotulo = _rotulo_por_celdas(...)`.
21. Guarda `hoja.datos_rotulo = datos` y lo devuelve.

##### Quién lo usa
- `reglas_dm.preparar_hoja` (línea 211): `cajetin.leer(hoja, ctx.img(hoja), ctx.config.get("patron_numero") or cajetin.PATRON_NUMERO)`.
- `reglas_dm.textos_de_logotipos` (líneas 2977-2983): `cajetin._logotipos`, por `getattr`, y `cajetin.EMPRESA` como reserva.
- `reglas_dm._persona` (línea 3246): `cajetin.FIRMA`. Una firma manuscrita no identifica a la persona.
- Consumidores de `hoja.datos_rotulo`:
  - `revisiones.ubicar`, el campo `revision`;
  - `verificacion.revisar_fechas`, el campo `fecha`;
  - `reglas_dm.cargos_de_firmas`, las cajas de revisado, presentado y aprobado;
  - la interfaz y los reportes.
- No se encontraron otros usos externos de `unir_palabras`, `partir_rotulos`, `caja_tabla`, `rotulo_por_bloques` ni `rotulos_compuestos`.

##### Versiones
- **cajetin.py no tiene ningún número de versión en comentarios ni docstrings.** La única referencia es «Mejora la lectura de la versión 1».
- El archivo tiene fecha de modificación **23/11/2026 17:52**, anterior a 2.7.3 y 2.7.4.
- Otras referencias en los comentarios: «formato ‹ORG› 2025», «Anexo 33» (sello), «Anexos 32-33», «PDF de Inventor 2023» y los criterios B-03 y B-11.
- **Rótulos bilingües «DISEÑÓ:», «ELABORÓ», «PREPARED BY»:**
  - No están en cajetin.py, sino en `extraccion.CAMPOS`: `^DISENO\s*:` en `disenado`, y `^ELABOR(ADO|O)(\s+POR)?\s*:?$` y `^PREPARED(\s+BY)?\s*:?$` en `dibujado`.
  - Los comentarios del código no citan versión. extraccion.py tiene fecha **03/12/2026 12:48**.
  - El README los atribuye a la **2.7.4**: «los rótulos se leen en los dos idiomas (se agregaron «DISEÑÓ:», «ELABORÓ» y «PREPARED BY»)».
- **Sello, cargos y pesos de 2.7.4:**
  - No se calculan en cajetin.py. `motor.py` (líneas 188-189) los guarda por hoja: `"sello": _sello_hoja(h)`, `"cargos": reglas_dm.cargos_de_firmas(h)`, `"pesos": reglas_dm.pesos_escritos(h)`.
  - `cargos_de_firmas` lee las cajas de revisado, presentado y aprobado que produce `cajetin.leer` y toma hasta 3 renglones debajo.
  - Dentro de cajetin, los cargos y el sello solo intervienen como filtros: CARGO, CARGO_INICIO e INSTITUCIONAL excluyen cargos de los nombres y del título; SELLO_PROFESIONAL excluye el recuadro del sello del título.
- **Según el README (no el código), la 2.7.0** agregó en el cajetín:
  - recuperar «n DE N» y «A3» cuando «HOJA» y «TAMAÑO:» ya no se toman como columnas de la tabla de revisiones;
  - unir un nombre partido en dos renglones, lo que corresponde a `_nombres_partidos`.

---

#### `rvp/revisiones.py`: espacio de las revisiones de cada hoja

##### Responsabilidad
Ubica dónde registra el plano su revisión: la tabla de revisiones, aunque esté vacía y con sus filas vacías, y/o la casilla «REV.» del cajetín. También dice cuál es la revisión vigente. Según el docstring, así distingue «la tabla está vacía» (el plano no registra revisiones) de «no se encontró» (falló la lectura o el plano no la tiene). Con la tabla vacía y sin casilla no se supone ninguna revisión: que sea la emisión inicial es solo una inferencia.

##### Dependencias
- Ninguna externa.
- Internas: `from .extraccion import orden_revision` y `from .vision import union`.

##### Constantes
- `_HUECO = 0.002`: separación máxima, en fracción de la hoja, entre dos tramos de una misma línea vertical (un PDF la parte en un tramo por fila).
- `_MAXIMO = 0.35`: la tabla no se extiende más allá de esta fracción del alto de la hoja.

##### Funciones
- `_verticales(lineas, x0, x1)` → `{x redondeada: [[ya, yb], ...]}`.
  - Usa los segmentos de `hoja.lineas` con formato `(x0, y0, x1, y1, categoría, grupo)` que no empiezan con un str.
  - Deben ser verticales (`|x0−x1| ≤ 1e-4`) y estar estrictamente entre x0 y x1.
  - Los agrupa por `round(x / 0.0015)` y une los tramos separados por ≤ `_HUECO`.
- `caja_bloque(hoja, tabla)`: caja de la tabla de revisiones con sus filas vacías.
  1. Sin `caja`, encabezado o `hoja.lineas`, o con la tabla girada (`tabla["giro"]`), devuelve `tabla["caja"]`.
  2. `margen = 0.03 × ancho`. Toma las verticales interiores entre `x0+margen` y `x1−margen`.
  3. De cada x toma el tramo que cruza el centro vertical del encabezado (±`_HUECO`).
  4. Con menos de **2** tramos devuelve la caja: una sola línea interior puede ser de un dibujo.
  5. Toma la **mediana** de los extremos de arriba y de abajo, para que una línea más larga no la estire.
  6. Si `y1 − y0 > _MAXIMO`, devuelve la caja.
  7. Si no, devuelve `union([caja, (x0, min(y0, caja.y0), x1, max(y1, caja.y1))])`.
- `ubicar(hoja)` → dict. También escribe `tabla["caja_bloque"]`.
  1. `tabla` = la primera de `hoja.tablas` con `tipo == "revisiones"`.
  2. `casilla = hoja.datos_rotulo["revision"]`. `de_casilla` es verdadero si existe y su `origen != "tabla de revisiones"` (es decir, no la completó `cajetin._revision_de_tabla`).
  3. `filas` = las de `hoja.revisiones` con revisión no vacía.
  4. `ultima` = la máxima por `orden_revision`.
  5. Vigente:
     - si hay casilla con valor: el valor de la casilla, fuente «casilla REV. del cajetín»;
     - si no, la última fila, fuente «fila más reciente de la tabla de revisiones»;
     - si no, "".
  6. Estado:
     - «con revisiones» si hay filas;
     - «tabla vacía» si hay tabla sin filas;
     - «solo casilla» si no hay tabla pero sí casilla;
     - si no, «no encontrado».
  7. `texto` según el estado (transcrito):
     - «Tabla de revisiones con {n} revisión(es): {lista}; vigente {v} ({fuente}).»
     - «Tabla de revisiones ubicada[ (columnas …)], sin revisiones registradas» seguido de «; la casilla REV. del cajetín indica {v}.» o de «: el plano no escribe una revisión (emisión inicial, por inferencia).»
     - «Casilla REV. del cajetín: {v o «(vacía)»}. El plano no tiene tabla de revisiones.» Solo si hay vigente o rótulo; si no, "".
     - «No se encontró la tabla de revisiones ni la casilla REV. del cajetín.»

**Salida de `ubicar`:**

| Clave | Tipo |
|---|---|
| `estado` | str |
| `encontrado` | bool |
| `vigente` | str |
| `fuente` | str |
| `tabla` | bool |
| `columnas` | list[str] |
| `filas` | int |
| `caja_tabla` | list o None |
| `casilla` | bool |
| `caja_casilla` | list o None |
| `caja` | list o None (unión de la tabla y la casilla) |
| `texto` | str |

**Entradas:**
- `hoja.tablas[*]`: claves `tipo`, `caja`, `encabezado_caja`, `giro`, `columnas`.
- `hoja.datos_rotulo["revision"]`: claves `valor`, `origen`, `caja`, `etiqueta`.
- `hoja.revisiones`: lista de `{revision, fecha, descripcion, responsables, caja}`. La arma `reglas_dm.preparar_hoja` a partir de las filas de la tabla.
- `hoja.lineas`.

##### Quién lo usa
- `reglas_dm.preparar_hoja` (línea 235): `hoja.espacio_revisiones = revisiones.ubicar(hoja)`. Se ejecuta después de `cajetin.leer`.
- `tabla["caja_bloque"]` se usa en reglas_dm.py (líneas 947 y 2898).
- `espacio_revisiones` se usa en:
  - `motor.py` (líneas 159-162), que lo guarda con `caja`, `caja_tabla` y `caja_casilla`;
  - `verificacion.revisar_espacio_revisiones` (línea 399, códigos B-07 y L-01);
  - `reglas_dm.py` (líneas 941, 1170, 2901), `reporte.py` (525), `referencia.py` (237) y `ui/hallazgos.py` (465-490).

##### Versiones
- El docstring del módulo dice «(2.6.2)».
- El README, en cambio, dice «La 2.7.0 ubica en cada hoja el espacio de las revisiones (`rvp/revisiones.py`)…». **No coinciden**: el código dice 2.6.2 y el README 2.7.0.
- Comentarios que citan formatos: «formato ‹ORG› 2025: Anexos 32-33, ‹proyecto›» y «Cocolí "UA"» (casilla REV.).
- Fecha del archivo: 23/11/2026 18:01.

---

#### `rvp/fechas.py`: reconocimiento, corrección y comparación de fechas

##### Responsabilidad
Lee fechas de forma tolerante a errores del OCR, las valida contra el calendario y un rango de años, y decide el orden día/mes. También da estilos comparables para detectar formatos mezclados en una hoja. Según el docstring, solo corrige dentro de algo con forma de fecha y solo si la lectura corregida es una fecha real.

##### Dependencias
- Solo la biblioteca estándar: `datetime`, `difflib`, `re`, `unicodedata` y `dataclasses`.
- No importa ningún módulo de rvp.

##### Formatos aceptados (docstring y patrones)
- Día, mes en letras y año, en español o inglés: «27-Ago-2024», «16 NOV 2016», «25 de junio de 2012», «24-JUN-09», «25 - JUNIO - 2012» (con espacios y guiones, también la raya «–»), «1ST MAY 2015».
- Mes en letras, día y año: «AUG. 27, 2009», «June 24 2009», «Junio 25 de 2012».
- Numéricas: «27/08/2024», «27.08.24», «2024-08-27».
- Mes y año: «Agosto 2024», «AUG 2009». La fecha queda con precisión de mes.
- Orden día/mes en las numéricas: lo decide la propia fecha (un valor de 13 o más es el día), o las otras fechas de la hoja. Si no, se usa día/mes («costumbre en Panamá», según el docstring) y la fecha queda marcada como ambigua.

##### Constantes
- `NOMBRES_MES`: enero … diciembre.
- `ABREVIATURA_MES`: Ene, Feb, Mar, Abr, May, Jun, Jul, Ago, Sep, Oct, Nov, Dic.
- `MESES` (palabra → número):

| N.º | Palabras |
|---|---|
| 1 | ENE, ENERO, JAN, JANUARY |
| 2 | FEB, FEBRERO, FEBRUARY |
| 3 | MAR, MARZO, MARCH |
| 4 | ABR, ABRIL, APR, APRIL |
| 5 | MAY, MAYO |
| 6 | JUN, JUNIO, JUNE |
| 7 | JUL, JULIO, JULY |
| 8 | AGO, AGOSTO, AUG, AUGUST |
| 9 | SEP, SEPT, SET, SEPTIEMBRE, SETIEMBRE, SEPTEMBER |
| 10 | OCT, OCTUBRE, OCTOBER |
| 11 | NOV, NOVIEMBRE, NOVEMBER |
| 12 | DIC, DICIEMBRE, DEC, DECEMBER |

- `COMPLETOS`: las claves de `MESES` con ≥ 5 letras.
- `MES` (regex estricta): `(?:ENE(?:RO)?|FEB(?:RERO|RUARY)?|MAR(?:ZO|CH)?|ABR(?:IL)?|APR(?:IL)?|MAY(?:O)?|JUN(?:IO|E)?|JUL(?:IO|Y)?|AGO(?:STO)?|AUG(?:UST)?|SEPT?(?:IEMBRE|EMBER)?|SET(?:IEMBRE)?|OCT(?:UBRE|OBER)?|NOV(?:IEMBRE|EMBER)?|DIC(?:IEMBRE)?|DEC(?:EMBER)?|JAN(?:UARY)?)`
- `PATRON`: regex estricta sobre texto normalizado (mayúsculas sin tildes). Según el comentario, la usan el cajetín y las tablas para ubicar la fecha; es `extraccion.PATRON_FECHA`.
  ```
  \b\d{1,2}\s*[/\-–—.]\s*\d{1,2}\s*[/\-–—.]\s*\d{2,4}\b
  |\b\d{4}\s*[/\-–—.]\s*\d{1,2}\s*[/\-–—.]\s*\d{1,2}\b
  |\b\d{1,2}(?:ST|ND|RD|TH)?(?:\s*[-–—/.,]\s*|\s+)(?:DE\s+)?{MES}\.?(?:\s*[-–—/.,]\s*|\s+)(?:DEL?\s+)?\d{2,4}\b
  |\b{MES}\.?\s+\d{1,2}(?:ST|ND|RD|TH)?\s*,?\s*(?:DEL?\s+)?\d{4}\b
  |\b{MES}\.?\s*(?:DE\s+|[-–—/]\s*|\s+)\d{4}\b
  ```
- **Lectura tolerante** (texto original, sin distinguir mayúsculas):
  - `_C = [0-9OoIl|iSsBZzDQ]`: caracteres que valen como cifra.
  - `_PALABRA_MES = [A-Za-zÁÉÍÓÚáéíóúÑñ0-9]{3,11}`.
  - `_SEP = (?:\s*[-–—/.,]\s*(?:de\s+)?|\s+(?:de\s+)?)`.
  - `_SEP_ANIO = (?:\s*[-–—/.,]\s*(?:del?\s+)?|\s+(?:del?\s+)?)`.
- `_PATRONES`, en este orden de prueba:
  1. `dma`: `(?<![A-Za-z0-9])(_C{1,2})(?:st|nd|rd|th)?_SEP(_PALABRA_MES)\.?_SEP_ANIO(_C{2,4})(?![A-Za-z0-9])`
  2. `mda`: `(?<![A-Za-z0-9])([A-Za-z]{3,10})\.?\s+(_C{1,2})(?:st|nd|rd|th)?\s*,?\s*(?:del?\s+)?(_C{4})(?![A-Za-z0-9])`
  3. `num`: `(?<![A-Za-z0-9.])(_C{1,4})\s*([-–—/.])\s*(_C{1,2})\s*\2\s*(_C{2,4})(?![A-Za-z0-9])`. Los dos separadores tienen que ser iguales.
  4. `ma`: `(?<![A-Za-z0-9])([A-Za-z]{3,10})\.?\s*(?:de\s+|[-–—/]\s*|\s+)(_C{4})(?![A-Za-z0-9])`
- `_CIFRAS` (letra → cifra): O, o, D, Q → 0; I, l, |, i → 1; S, s → 5; B → 8; Z, z → 2.
- `_LETRAS_DE_CIFRA` (cifra → letras): 0→O, 1→IL, 2→Z, 3→B, 4→A, 5→S, 6→G, 7→T, 8→BG.

##### Dataclass `Fecha`

| Campo | Tipo | Contenido |
|---|---|---|
| `texto` | str | Como se leyó |
| `inicio` | int | Posición en el texto |
| `fin` | int | Posición en el texto |
| `dia` | int \| None | |
| `mes` | int | |
| `anio` | int | |
| `formato` | str | «DD-MMM-AAAA», «MMM DD, AAAA», «DD{sep}MM{sep}AAAA», «MM{sep}DD{sep}AAAA», «AAAA{sep}MM{sep}DD», «MMMM AAAA» |
| `corregida` | str | "" si no hubo corrección |
| `ambigua` | bool | False |
| `anio_corto` | bool | False |
| `problema` | str | "" si la fecha es válida |

Propiedades y métodos:
- `valida`: `not problema`.
- `fecha`: `datetime.date(anio, mes, dia or 1)`, o None si hay problema.
- `legible()`: «27 de agosto de 2024» o «agosto de 2024».
- `corta()`: «27-Ago-2024» o «Ago-2024». Según el docstring, «como en los Anexos 32-33».

##### Algoritmos
- `mes_de(palabra, tolerante=True)` → `(mes, corregido)` o `(None, False)`.
  1. Quita tildes, pasa a mayúsculas y quita el «.» final. Si la palabra está en `MESES`, devuelve `(n, False)`.
  2. Si es tolerante, arma las variantes cambiando cada cifra por sus letras de `_LETRAS_DE_CIFRA`. Deja de expandir cuando hay más de **64** opciones.
  3. Si las variantes dan **un solo** mes y la palabra tenía una cifra, devuelve `(mes, True)`. Ejemplo: «480» → AGO.
  4. Si la palabra tiene ≥ **5** letras y ninguna cifra, usa `difflib.get_close_matches(p, COMPLETOS, n=3, cutoff=0.8)`. Si da un solo mes, devuelve `(mes, True)`. Ejemplo: «AGOSTQ».
- `_anio(s)`:
  - 4 cifras: `(n, False)`;
  - 2 cifras: `2000+n` si `n ≤ (año actual % 100) + 1`, si no `1900+n`, con corto = True. En 2026: 00–27 → 20xx y 28–99 → 19xx;
  - otro largo: `(None, False)`.
- `_problema(dia, mes, anio)`:
  - año fuera de **1900 ≤ año ≤ año actual + 5**: «año {a} fuera de rango», o «año ilegible» si es None;
  - mes fuera de 1–12: «mes {m} inexistente»;
  - día que no existe: «el día {d} no existe en {mes} de {año}».
- `_armar(m, tipo, orden)`: arma la `Fecha` o devuelve None.
  - **dma:** el mes pasa por `mes_de` tolerante. Si el mes está escrito en cifras, solo se acepta con exactamente 3 caracteres. Día y año pasan por `_cifras`.
  - **mda** y **ma:** el mes debe ser exacto (`tolerante=False`). En **ma** el día es None y el formato «MMMM AAAA».
  - **num:**
    - exige al menos **4 cifras** reales en el original («I-O-II» no es fecha);
    - con el primer grupo de 4 cifras: AAAA-MM-DD, y el último grupo de ≤ 2 cifras;
    - con el primer grupo de ≤ 2 cifras: si `x > 12 ≥ y` es día/mes; si `y > 12 ≥ x` es mes/día; si no, mes/día cuando `orden == "MDA"` y día/mes en los demás casos;
    - `ambigua = x != y y x ≤ 12 y y ≤ 12`;
    - un primer grupo de 3 cifras devuelve None;
    - la corrección se escribe como `"{a}{sep}{b}{sep}{c}"`.
  - Si hubo corrección, `corregida` se arma con `_reescribir`, salvo en num.
- `_reescribir(m, tipo, mes)`: conserva separadores y estilo. Cambia las cifras con `_CIFRAS`. Un mes mal leído se escribe con el nombre completo si el original tenía ≥ 5 caracteres, o con la abreviatura si no, en mayúsculas si el original lo estaba.
- `buscar(texto, orden=None)`:
  1. Prueba los 4 patrones en orden y descarta las coincidencias que se solapan con fechas ya halladas.
  2. Si `_armar` falla, vuelve a buscar desde `m.start()+1`. Ejemplo del comentario: «15 del 26 de Enero de 1959».
  3. Devuelve las fechas ordenadas por `inicio`. **Incluye las fechas con `problema`**, que no son válidas.
- `leer(texto, orden=None)`: la primera fecha, o None.
- `corregir(texto)`: cambia en el texto solo las fechas con `corregida` **y** `valida` («27-480-2024» → «27-Ago-2024»).
- `orden_de(textos)` → «DMA», «MDA» o None.
  - Vota con las fechas numéricas no ambiguas con día > 12: formato DD… → DMA, formato MM… → MDA.
  - Devuelve el voto solo si es único; si hay contradicción o no hay votos, None.
- `estilo(f)`: el formato con los separadores `[-–—/.]` cambiados por «-».

##### Quién lo usa
- `extraccion.py`: `PATRON_FECHA = fechas.PATRON`. Lo usan el campo `fecha` de CAMPOS, los filtros de cajetin y `bloque_revisiones`.
- `documento.corregir_ocr` (línea 115): `return fechas.corregir(t)`.
- `verificacion.orden_fechas` (línea 121) usa `fechas.orden_de`. Si da None, usa «MDA» cuando el texto tiene «DRAWN…CHECKED» o «DATE:» sin «FECHA», y «DMA» en los demás casos.
- `verificacion.revisar_fechas` (líneas 129-183) usa `fechas.leer`, `fechas.buscar`, `fechas.estilo` y `Fecha.fecha/.corta()/.valida` (criterio B-10). Hace tres comprobaciones:
  - revisión con fecha anterior a la del cajetín (gravedad «Baja»);
  - fechas que no siguen el orden de las revisiones (gravedad «Media»);
  - formatos distintos en la misma hoja (gravedad «Baja»).

##### Versiones
No consta ninguna mención de versión en fechas.py. Fecha del archivo: 05/11/2026 05:53.

---


#### Cambios de 2.7.3 y 2.7.4 en los módulos de lectura

En los módulos de lectura no hay comentarios de versión. La atribución sale del README (línea 23) y la cotejé con el código.

**2.7.3.** El motivo fue un plano de ejemplo de Inventor 2025 de dos hojas (ver Datos internos).

| Cambio | Dónde está | Qué hace |
|---|---|---|
| «Pieza: Vista» | `vistas.PIEZA_Y_VISTA` (vistas.py:294) | `^(?P<pieza>[A-Z0-9][A-Z0-9 .()/-]{1,40}?)\s*:\s*(?P<vista>(?:HALF\s+)?(?:SECTION\|SECCION\|CORTE\|DETAIL\|DETALLE\|VIEW\|VISTA\|ELEVATION\|ELEVACION\|PLANTA\|PLAN\|ISOMETRIC\w*)\b.*)$`. Reconoce títulos como «Yoke Plate B: Vista Lateral». Según el README, en la hoja 2 se reconocían 3 de 9 vistas y la escala «1/8» se confundía con la del cajetín. Ver D5 |
| Ajuste entre paréntesis | `acotado._ajuste_entre_parentesis` (acotado.py:455) | «⌀8.68 H11 (+.01/-.00)» queda como una sola cota con tolerancia. Ver D3 |
| Soldadura apilada | `simbolos._pila_vertical` (simbolos.py:961) | Los «1/2», «1/4» y «45°» de una soldadura apilada ya no se leen como cotas. Ver D2 |
| Abreviaturas en la nota | `notas.py:324-326` | La lista bajo «6. Abreviaturas:», al ras del número, es parte de la nota (`DEFINICION`) |
| Recorte del contraste | `contraste.releer_recortes` (contraste.py:168) | Un dato que el OCR de la hoja entera lee distinto se relee en su recorte, ampliado ×2. Antes los nombres subrayados del cajetín se perdían por la raya. Ver D1 |
| Revisiones en el contraste | contraste | La tabla de revisiones se compara por los encabezados de sus columnas |

Resultado según el README: las dos hojas al 100 % en las partes medidas (9 y 42 cotas, 0 de más). Prueba: `pruebas/probar_yoke.py`, con 18 comprobaciones.

**2.7.4.**
- **Rótulos bilingües:** se añadieron `^DISENO\s*:` («DISEÑÓ:») en `disenado`, y `^ELABOR(ADO|O)(\s+POR)?\s*:?$` y `^PREPARED(\s+BY)?\s*:?$` en `dibujado`, dentro de `extraccion.CAMPOS` (extraccion.py modificado el 03/12/2026). El README añade que los datos del cajetín se muestran en español y en inglés.
- **Sello, cargos y pesos:** se calculan en `reglas_dm.bloque_sello`, `cargos_de_firmas` y `pesos_escritos`, con `referencia.PESO`, y se guardan con cada análisis (`motor.datos_hoja`). Ver A12.
- Los demás cambios de 2.7.4 son de verificación y no de lectura: plano modelo en `referencia.py`, `PRACTICAS_MODELO`, F-08 (ISO 286-1, `ingenieria.py`), E-17 y N-01 (tildes).
- Fechas de modificación coherentes con esto:
  - acotado.py, notas.py, simbolos.py, vistas.py y contraste.py: 25/11/2026;
  - cajetin.py, tablas.py y revisiones.py: 23/11/2026;
  - extraccion.py: 03/12/2026.


#### Observaciones finales

**Discrepancias entre docstring y código** que encontramos:
- `documento`: dice que se usan mosaicos con más de 10 000 px, pero las imágenes y escaneos se reducen a ≤ 9800 px.
- `relectura`: dice «tres tamaños», pero usa cinco.
- `inventor.convertir`: dice que devuelve tres valores, pero devuelve dos.
- `marco._rectangulos`: dice «media hoja», pero usa 0.4.
- `acotado._ruido_ocr`: dice «media letra» y «4/5», pero usa 0.55 y 0.8.
- `acotado.escala_grafica`: dice «3 o más números», pero acepta 2 con la unidad.

**Otras observaciones:**
- `contraste.releer_recortes` siempre usa «es-MX» y ninguna función lee su marca `recorte`.
- `inventor.cargar_segmentos` usa FreeCAD solo si falla la importación de `rvp.idw`.

**No consta en el código:**
- lectura de .dwg;
- ONNX Runtime (se usa OpenCV DNN);
- reconocimiento de rugosidad como símbolo;
- tabla de tamaños de hoja en marco.py;
- idiomas de OCR distintos de «es-MX» por defecto (es configurable);
- comentarios de versión dentro de los módulos de lectura.

### 5.3 Detector de símbolos: red neuronal, datos, entrenamiento y métricas

Fuentes: `entrenamiento/*.py`, `entrenamiento/LEEME.md`, `entrenamiento/modelos/*`, `rvp/recursos/detector/clases.json` y `rvp/detector.py`.

#### Contenido de `entrenamiento\` (primer nivel)

| Elemento | Contenido verificado |
|---|---|
| `LEEME.md`, `entrenar.py`, `red.py`, `etiquetas.py`, `muestras.py`, `sinteticos.py`, `evaluar.py`, `copia_trabajo.py` | Código y documentación (todo leído completo) |
| `datos\hojas` | 30 PNG (15 212 237 B), una por hoja, a 10 px/mm |
| `datos\cache_npy` | 30 `.npy` (651 486 408 B), las mismas hojas en memoria mapeada (`muestras.preparar_cache`) |
| `datos\etiquetas.json` | 38 680 B, 30 registros de hoja |
| `modelos\` | `validado.pt` (3 487 959 B), `validado.onnx` (3 446 399 B), `entrenamiento_validado.log`, `informe_validacion.json`; subcarpetas `intento1\` e `intento2\` (4 archivos cada una) |
| `control\` | `LEEME.md`; `reales\` (4 PDF); `verdad\` (4 JSON); `mediciones\` (8 archivos: 4 `.json` y 4 `.log`) |
| `copias\` | `base\` (copia de `rvp\` y `pruebas\` con enlaces a `Planos` y a «Nuevo visor artificial»); `_antes\` (8 áreas, 2026-11-11); `_antes_ronda1\` (7 áreas, 2026-11-05). Son respaldos de código de `copia_trabajo.py`, no datos del detector |
| `tmp\` | 1 911 subcarpetas y 86 archivos (40 `.log`, 22 `.png`, 11 `.py`, 10 `.json`, 2 `.onnx`, 1 `.txt`). Casi todo son carpetas temporales de las pruebas: `rvp_cotas*` 501, `rvp_reales*` 420, `rvp_censo*` 134, etc. |
| `.venv` | Entorno de PyTorch (no enumerado) |

**`copia_trabajo.py`**
- Hace copias aisladas del código: `crear`, `traer` (guarda antes la versión del proyecto en `copias\_antes\<nombre>`) y `borrar`.
- Enlaza con *junctions* `Planos`, «Nuevo visor artificial», `pruebas\verdad` y `pruebas\reales`.
- No interviene en el entrenamiento.

#### Clases

Hay 6 clases, en este orden (`sinteticos.CLASES`; `rvp\recursos\detector\clases.json`): `globo`, `marco_gdt`, `simbolo_dato`, `soldadura`, `proyeccion_tercer`, `proyeccion_primer`.

Qué encierra cada caja (`etiquetas.py`, `LEEME.md`):
- **globo:** cada círculo, sin la guía. Un globo de Inventor con varios ítems da una caja por círculo; solo cuentan los círculos con radio ≥ 0,8 × el radio mayor del objeto.
- **marco_gdt:** el recuadro del marco.
- **simbolo_dato:** el recuadro de la letra, sin triángulo.
- **soldadura:** el símbolo completo (referencia, flecha, símbolo y cola).
- **proyección:** círculos y cono, sin ejes.
  - Tercer ángulo = círculos junto al extremo angosto del cono.
  - Las dos de proyección forman un par excluyente en la supresión de no máximos (`rvp\detector.py`, `PARES_EXCLUYENTES`).

#### Datos reales: etiquetas desde los `.idw`

**Procedimiento (`etiquetas.py`)**
- Lee cada `.idw` con el lector de la app (`rvp.inventor`), salvo los que empiezan por «copy of».
- Escribe un PDF temporal y rasteriza cada hoja en gris a 10 px/mm con PyMuPDF.
- Toma las cajas de los objetos de Inventor cuyo `src` empieza por `SM`. Las clases salen de `inventor.TIPOS_SM`, limitadas a globo, marco_gdt, simbolo_dato y soldadura.
- Cajas en mm, con y hacia abajo. Descarta los objetos cuyo centro cae fuera del papel.
- Marco y dato: segmentos horizontales y verticales cerca de los textos; exige ≥ 8 puntos.
- El conteo de «sin caja fiable» que imprime el script no quedó registrado en ningún log: no consta.

**Contenido de `datos\etiquetas.json` (calculado)**
- 30 hojas de 30 planos 5029-200 a 5029-229, una hoja por plano.
- Formatos:
  - 4 hojas de 1117,6 × 863,6 mm;
  - 2 de 558,8 × 431,8 mm;
  - 12 de 431,8 × 279,4 mm;
  - 12 de 279,4 × 215,9 mm.
- 13 hojas no tienen ningún objeto etiquetado: 200, 210, 211, 212 y 221 a 229.
- Totales: globo 126 cajas (100 objetos de Inventor), marco_gdt 62, simbolo_dato 47, soldadura 7, proyección 0. Coincide con la tabla de `LEEME.md`: «126 círculos (100 objetos)», 62, 47, 7, 0.
- Por plano:

  | Plano | Objetos |
  |---|---|
  | 5029-201 | 102 globos |
  | 5029-202 | 9 marcos, 8 datos |
  | 5029-203 | 11 marcos, 7 datos |
  | 5029-204 | 9 marcos, 5 datos |
  | 5029-205 | 11 marcos, 5 datos |
  | 5029-206 | 3 marcos, 1 dato |
  | 5029-207 | 3 marcos, 1 dato |
  | 5029-208 | 22 globos, 7 soldaduras |
  | 5029-209 | 3 marcos, 2 datos |
  | 5029-213 | 2 globos, 1 marco, 2 datos |
  | 5029-214 | 3 marcos, 2 datos |
  | 5029-215 | 3 marcos, 2 datos |
  | 5029-216 | 2 marcos, 2 datos |
  | 5029-217 | 1 marco, 3 datos |
  | 5029-218 | 1 marco, 3 datos |
  | 5029-219 | 1 marco, 2 datos |
  | 5029-220 | 1 marco, 2 datos |

- Tamaño de las cajas (mediana [mín–máx], calculado):

  | Clase | Ancho (mm) | Alto (mm) |
  |---|---|---|
  | globo | 7,6 [6,3–7,6] | 7,6 [6,3–7,6] |
  | marco_gdt | 20,4 [15,2–38,4] | 4,8 [4,8–12,2] |
  | simbolo_dato | 4,8 [4,6–10,6] | 4,9 [4,8–7,7] |
  | soldadura | 38,9 [22,1–43,8] | 18,7 [12,3–25,5] |

**División entrenamiento/validación (`entrenar.py`, `VALIDACION`)**
- Validación: 5029-201, 204, 214, 219, 211 y 229 (6 hojas). Entrenamiento: las otras 24.
- Objetos (`modelos\entrenamiento_validado.log`, líneas 1-3):

  | Conjunto | Globo | Marco GD&T | Dato | Soldadura | Proyección |
  |---|---|---|---|---|---|
  | Entrenamiento (24 hojas) | 24 | 49 | 38 | 7 | 0 |
  | Validación (6 hojas) | 102 | 13 | 9 | 0 | 0 |

- 5029-211 y 5029-229 no tienen objetos: sirven solo como negativos.
- Las 7 soldaduras reales salen todas del 5029-208 (calculado).

#### Datos sintéticos y armado de muestras

**`sinteticos.py`**
- Dibuja con sobremuestreo ×2 en un lienzo de 120 × 90 mm, a la escala de la muestra. Grosor de línea U(0,18; 0,5) mm.
- Fuentes:
  - 11 TTF: arial, ARIALN, isocpeur, isocp___, romans__, simplex_, isoct___, tahoma, GOTHIC, verdana, calibri. Hoy las 11 están en `C:\Windows\Fonts`; si estaban al entrenar, no consta.
  - 4 fuentes Hershey de OpenCV.
  - AIGDT desde `%LOCALAPPDATA%\RevisionPlanos\fuentes\AIGDT_unicode.ttf` (hoy existe).
- **Globo:**
  - Suelto: diámetro U(5,5; 14) mm; número 1-99 con sufijo de letra en el 20 %; 12 % partido (ítem y cantidad); guía con flecha llena, abierta o punto; 30 % de las guías con quiebre.
  - Agrupado: 35 % de los globos pedidos; diámetro U(5,5; 11) mm; 2 a 4 círculos que se tocan; 75 % en fila; una sola guía.
- **Marco GD&T:**
  - Alto U(4,2; 8,0) mm; 15 % con dos renglones.
  - 14 características geométricas, dibujadas con líneas o, el 50 % si AIGDT existe, con la fuente AIGDT.
  - Tolerancia con ⌀ en el 45 %; modificadores Ⓜ/Ⓛ; 0 a 3 referencias de dato; 50 % con guía.
- **Símbolo de dato:** cuadro U(4,2; 9) mm; triángulo relleno en el 70 %; 4 direcciones; superficie de apoyo en el 60 %.
- **Soldadura:**
  - Línea de referencia U(14; 40) mm.
  - Tipos: filete (3 de cada 7), V, bisel, recto, tapón.
  - Lados: abajo 50 %, arriba 30 %, ambos 20 %. Tamaño en el 80 %; longitud-paso en el 40 %.
  - Todo alrededor 20 %; de campo 20 %; cola 55 % (con texto en el 70 %).
- **Proyección:** D U(5; 14); d = D × U(0,42; 0,62); L = D × U(0,9; 1,4); extremo angosto a la izquierda en el 80 %; ejes en el 60 %.
- **Distractores sin etiqueta (7 tipos):** cota básica en recuadro, triángulo de revisión, marca de centro, hexágono, círculo pequeño con texto, letra suelta, recuadro con número.

**Cada muestra (`muestras.py`)**
- Recorte de 384 px de una hoja real de entrenamiento:
  - escala log-uniforme entre 3,5 y 9 px/mm;
  - el 60 % centrado cerca de un objeto real (±0,4 del ancho);
  - hoja elegida con probabilidad ∝ √(ancho × alto).
- Objetos con < 75 % visible: zona sin pérdida («ignorar»).
- Se pegan 0, 1, 1, 2, 2 o 3 símbolos sintéticos (al azar) y 0, 1 o 2 distractores.
  - Peso por clase: soldadura 1,6, las demás 1,0 (`PESO_SINTETICO`). Es decir, 24,2 % soldadura y 15,2 % cada otra clase (calculado).
  - Hasta 12 intentos de ubicación sin cruzarse (margen 3 px).
  - 50 % con halo (dilatación 5 × 5) que tapa lo de abajo.
- Giro U(−2°; 2°) en el 30 % de las muestras.
- Degradación «fuerte» (`degradar`):

  | Efecto | Probabilidad | Parámetros |
  |---|---|---|
  | Dilatación o erosión 2 × 2 | 0,3 | dilata el 60 % de las veces |
  | Pérdida de resolución | 0,25 | factor 0,45–0,8 |
  | Tinta pálida | siempre | × U(0,55; 1) |
  | Desenfoque gaussiano | 0,6 | σ U(0,3; 1,3) |
  | Papel gris | siempre | U(0; 0,18) |
  | Iluminación desigual | 0,4 | gradientes ±0,15, tope 0,35 |
  | Ruido gaussiano | siempre | σ U(0; 0,08) |
  | Sal y pimienta | 0,3 | densidad 0,0005–0,003 |
  | Binarizado | 0,2 | umbral U(0,3; 0,6) |
  | JPEG | 0,5 | calidad 30–94 |

- Los procesos generadores no importan PyTorch y comparten las hojas como `.npy` mapeados (`LEEME.md`).
- Cantidad: se generan sobre la marcha, `muestras_por_epoca` × épocas.
  - Modelo incluido: 4 000 × 45 = 180 000 muestras.
  - 4 000 sale del comando de `LEEME.md` (`--epocas 45 --muestras 4000 --procesos 7`) y de `intento2\informe_validacion.json`. El informe del modelo incluido no guarda ese dato.

**Objetivos (`muestras.codificar`)**
- Malla de salida de 96 × 96 (384 / 4).
- Por objeto: gaussiana con σ = max(0,7; 0,1 × lado en celdas) y celda del centro = 1.
- Tamaño = (ln w, ln h) con w y h en unidades de 4 px. Desplazamiento = parte fraccionaria del centro.
- Máscara en el centro; peso 0 en las zonas «ignorar».

#### Arquitectura exacta (`red.py`)

Codificador convolucional con pirámide de rasgos (FPN) y detección por centros, con salida cada 4 px (`STRIDE = 4`).
- `cbr(ci, co, s)` = Conv 3 × 3 (stride s, padding 1, sin sesgo) + BatchNorm2d + ReLU.

| Bloque | Capas | Canales | Stride acumulado | Parámetros (calculado) |
|---|---|---|---|---|
| e1 | cbr s2, cbr | 1→16→16 | 2 | 2 512 |
| e2 (c2) | cbr s2, cbr | 16→32→32 | 4 | 13 952 |
| e3 (c3) | cbr s2, cbr | 32→64→64 | 8 | 55 552 |
| e4 (c4) | cbr s2, cbr | 64→96→96 | 16 | 138 624 |
| e5 (c5) | cbr s2, cbr, cbr | 96→128→128→128 | 32 | 406 272 |
| Laterales 1 × 1 con sesgo | l5 128→64, l4 96→64, l3 64→64, l2 32→64 | 64 | — | 20 736 |
| Camino descendente | p = s4(sube×2(l5(c5)) + l4(c4)); p = s3(sube×2(p) + l3(c3)); p = s2(sube×2(p) + l2(c2)). s4, s3 y s2 son cbr 64→64; «sube» = Upsample ×2 vecino | 64 | 16 → 8 → 4 | 110 976 |
| Cabeza «calor» | cbr 64→64 + Conv 1 × 1 64→6 (sesgo inicial −2,19) | 6 | 4 | 37 382 |
| Cabeza «tam» | cbr 64→64 + Conv 1 × 1 64→2 | 2 | 4 | 37 122 |
| Cabeza «desp» | cbr 64→64 + Conv 1 × 1 64→2 | 2 | 4 | 37 122 |

- Total: **860 250 parámetros entrenables** (calculado de `red.py`). `LEEME.md` y `README.md` dicen «0,86 millones».
- 17 BatchNorm con 1 184 canales.
- Operaciones: solo las que ejecuta OpenCV DNN (Conv, BatchNorm, ReLU, Resize vecino, Add, Sigmoid, Concat), según el encabezado de `red.py`.

**Exportación ONNX (`entrenar.exportar`)**
- `torch.onnx.export(..., opset_version=13, dynamo=False)`, entrada fija 1 × 1 × 1536 × 1536 (`detector.MOSAICO`), nombres `imagen` y `salida`.
- La envoltura `Exportable` concatena [sigmoid(calor), tam, desp] → [1, C+4, H/4, W/4].
- Lo verifiqué en `rvp\recursos\detector\simbolos.onnx`:
  - opset 13, IR 7, productor pytorch 2.14.1;
  - entrada `imagen` [1, 1, 1536, 1536]; salida `salida` [1, 10, 384, 384];
  - nodos: 24 Conv, 17 Relu, 3 Resize, 3 Add, 1 Sigmoid, 1 Concat, 3 Constant;
  - 48 inicializadores con 859 066 valores (la BatchNorm quedó fusionada en las convoluciones).
- `simbolos.onnx` es idéntico a `modelos\validado.onnx`. Su SHA-256 empieza por 1d9ecd7a860ea3ba, igual que `"sha256"` en `clases.json`.

#### Entrada, escala y normalización

- **Entrenamiento:**
  - imagen de 1 canal, 384 × 384 px;
  - tinta = 1 sobre fondo 0: escala de grises invertida, `tinta/255`, sin media ni desviación (`entrenar.lotes`);
  - escala de la muestra 3,5–9 px/mm.
- **Aplicación (`rvp\detector.py`):**
  - lleva la hoja a 6 px/mm, unos 150 ppp (`clases.json` `px_mm` 6,0), con INTER_AREA al reducir y LINEAR al ampliar;
  - tinta = (255 − gris)/255;
  - mosaicos de 1536 px con 320 px de solape (paso 1216); solo conserva los centros del núcleo de cada mosaico (margen 160 px); cada mosaico se completa a 1536 × 1536 porque la entrada es fija.
- **Decodificación:**
  - picos con máximo local 3 × 3 sobre el umbral;
  - hasta 200 picos por clase y mosaico;
  - centro = (celda + desp) × 4; lado = exp(min(8, tam)) × 4;
  - supresión de no máximos con IoU 0,5 y «contenida» 0,7.
- `detectar(..., candidatos)` devuelve también detecciones bajo el umbral, marcadas `debil`.

#### Función de pérdida (`red.perdida`)

- **Mapa de calor:** focal de CenterNet con α = 2 y β = 4.
  - p = sigmoid recortada a [1e-4, 1 − 1e-4];
  - positivos donde el objetivo = 1; negativos ponderados por (1 − y)⁴ y por el peso de zona;
  - normalizada por el número de positivos.
- **Tamaño y desplazamiento:** L1 solo en los centros (máscara), normalizada por el número de centros.
- **Total:** calor + 1,0 × tam + 1,0 × desp.

#### Configuración del entrenamiento (`entrenar.py`)

| Parámetro | Valor en el código | Valor usado en el modelo incluido |
|---|---|---|
| Optimizador | AdamW, lr 2e-3, weight_decay 1e-4 | igual |
| Programa de tasa | OneCycleLR, max_lr 2e-3, pct_start 0,05, total_steps = épocas × (muestras // lote) | 45 × 250 = 11 250 pasos (calculado) |
| Precisión | `torch.autocast("cuda")` + GradScaler (mixta) en CUDA | CUDA |
| Recorte de gradiente | norma 10,0 | igual |
| Épocas | 60 por defecto | 45 (`entrenamiento_validado.log`) |
| Muestras por época | 3 200 por defecto | 4 000 (`LEEME.md`) |
| Lote | 16 | 16 |
| Procesos generadores | 6 por defecto | 7 (`LEEME.md`; el log no lo dice) |
| Validación | cada 5 épocas y en la última | 9 evaluaciones |
| Selección de época | media de AP50: clases con ≥ 5 objetos reales en las hojas (globo, marco, dato) + las 6 sintéticas, − 0,01 × falsas ≥ 0,5 de clases ausentes; si hay casi empate (≤ 0,003), gana la más reciente | época 15, media 0,943 |
| Semillas | muestras `default_rng([semilla, i])` con semilla 0 (1 en `--final`) e i = época × 1 000 000 + k; degradación de las hojas de validación 7; recortes sintéticos de validación 11 | no se fija semilla de PyTorch (`manual_seed` no aparece); `cudnn.benchmark = True` |
| Dispositivo | `cuda` si existe | «Dispositivo: cuda» (log); GPU Quadro RTX 4000 (`LEEME.md`) |

- Entorno, según `tmp\pip_torch.log`:
  - `.venv` con Python 3.12 y `--system-site-packages`;
  - torch 2.14.1+cu130 (rueda de 1 990,6 MB), onnx 1.23.2, numpy 2.5.4;
  - pip avisó conflictos con contourpy, matplotlib y pandas (piden numpy < 2) y con streamlit (pillow < 12).
- Tiempo:
  - 21–25 s por época; suma de las 45 épocas = 995 s, sin contar la validación (calculado del log);
  - `LEEME.md`: «45 épocas de 4000 muestras tardan unos 25 minutos».
- `--final` (entrenar también con las 30 hojas): no existen `final.pt` ni `final.onnx`. El modelo instalado es «validado» (`clases.json`).

#### Validación y umbrales

- **Hojas de validación:** las 6 hojas reducidas a 6 px/mm y degradadas en modo suave (`degradar(fuerte=False)`, semilla 7).
- **Recortes sintéticos:** 400 recortes de esas hojas, con 2 símbolos sintéticos y 1 distractor cada uno.
  - Se evalúan a su propia escala, sin pasar a 6 px/mm.
  - Su «verdad» incluye también los objetos reales visibles en el recorte.
- **Emparejamiento:** voraz por puntaje, con IoU ≥ 0,5 (soldadura ≥ 0,3).
- **AP50:** interpolada de 11 puntos.
- **Umbral por clase (`elegir_umbrales`):**
  - recorre 0,15 a 0,85 de 0,05 en 0,05 y maximiza F1 sobre hojas + recortes juntos;
  - en una meseta toma el punto medio;
  - en clases ausentes de las hojas, queda por encima de la falsa de mayor puntaje + 0,05;
  - se limita a [0,25; 0,9].
- **Las mismas hojas y recortes eligen la época y los umbrales** (código de `entrenar.py` y `evaluar.py`).
- **`evaluar.py`:**
  - mide la paridad OpenCV/PyTorch en un mosaico real (falla si > 1e-3);
  - vuelve a medir con OpenCV DNN y vuelve a elegir los umbrales;
  - con `--instalar` copia `simbolos.onnx` y escribe `clases.json`.

#### Resultados del modelo incluido (validado, 2026-10-30)

**Umbrales instalados**, medidos con OpenCV (`rvp\recursos\detector\clases.json` = `modelos\informe_validacion.json`):

| Clase | OpenCV (instalado) | PyTorch (`entrenamiento_validado.log`) |
|---|---|---|
| globo | 0,40 | 0,60 |
| marco_gdt | 0,40 | 0,30 |
| simbolo_dato | 0,55 | 0,55 |
| soldadura | 0,32 | 0,32 |
| proyeccion_tercer | 0,35 | 0,30 |
| proyeccion_primer | 0,50 | 0,50 |

**Métricas con OpenCV** (`modelos\informe_validacion.json`, idénticas en `clases.json` → `validacion`). Columnas: Verdad, aciertos (VP), falsas (FP), omitidos (FN), precisión, sensibilidad, AP50, F1 (calculado).

| Conjunto / clase | Verdad | VP | FP | FN | Precisión | Sensibilidad | AP50 | F1 (calc.) |
|---|---|---|---|---|---|---|---|---|
| Hojas · globo | 102 | 101 | 1 | 1 | 0,99 | 0,99 | 0,999 | 0,990 |
| Hojas · marco_gdt | 13 | 12 | 1 | 1 | 0,923 | 0,923 | 0,994 | 0,923 |
| Hojas · simbolo_dato | 9 | 9 | 1 | 0 | 0,9 | 1,0 | 1,0 | 0,947 |
| Hojas · soldadura / proyección | 0 | 0 | 0 | 0 | — | — | — | — |
| Sintético · globo | 281 | 250 | 19 | 31 | 0,929 | 0,89 | 0,897 | 0,909 |
| Sintético · marco_gdt | 194 | 175 | 11 | 19 | 0,941 | 0,902 | 0,893 | 0,921 |
| Sintético · simbolo_dato | 195 | 177 | 3 | 18 | 0,983 | 0,908 | 0,908 | 0,944 |
| Sintético · soldadura | 162 | 73 | 3 | 89 | 0,961 | **0,451** | 0,871 | 0,613 |
| Sintético · proy. tercer | 124 | 119 | 0 | 5 | 1,0 | 0,96 | 0,909 | 0,979 |
| Sintético · proy. primer | 117 | 116 | 1 | 1 | 0,991 | 0,991 | 0,996 | 0,991 |

- Agregados (calculado):
  - hojas: VP 122, FP 3, FN 2 → precisión 0,976, sensibilidad 0,984, F1 0,980; AP50 media de las 3 clases 0,998;
  - sintético: VP 910, FP 37, FN 163 de 1 073 → precisión 0,961, sensibilidad 0,848, F1 0,901; AP50 media de las 6 clases 0,912.
- Paridad OpenCV/PyTorch: diferencia máxima 3,0517578125e-05 (`informe_validacion.json`). `LEEME.md` lo redondea a «3·10⁻⁵».
- Métricas con PyTorch al cerrar el entrenamiento, con los umbrales de PyTorch (`entrenamiento_validado.log`, líneas 87-88):
  - hojas: globo 101/102 sin falsas (precisión 1,0); marco 13/13 con 1 falsa (precisión 0,929); dato 9/9 con 1 falsa;
  - sintético: globo sensibilidad 0,765 y precisión 0,986; marco 0,923 / 0,891; dato 0,908 / 0,994; soldadura 0,457 / 0,987; proyección tercer 0,96 / 0,992; proyección primer 0,991 / 0,991.
- `LEEME.md` resume los mismos resultados con OpenCV:
  - hojas: globo 101 de 102 y 1 falsa; marco 12 de 13 y 1 falsa; dato 9 de 9 y 1 falsa; soldadura y proyección sin falsas;
  - sintético: globo 0,93 / 0,89; marco 0,94 / 0,90; dato 0,98 / 0,91; soldadura 0,96 / 0,45; proyección tercer/primer, sensibilidad 0,96 / 0,99.

**Historial de pérdidas y validación** (`modelos\entrenamiento_validado.log`)
- Pérdida total:
  - época 1: 16,161 (calor 13,460, tam 2,048, desp 0,653);
  - época 5: 1,462; época 15: 0,954;
  - mínima en la época 43: 0,575;
  - época 45: 0,586 (calor 0,252, tam 0,092, desp 0,242).
- Media de selección y falsas de clases ausentes ≥ 0,5 por época evaluada:

  | Época | 5 | 10 | **15** | 20 | 25 | 30 | 35 | 40 | 45 |
  |---|---|---|---|---|---|---|---|---|---|
  | Media | 0,808 | 0,922 | **0,943** | 0,924 | 0,923 | 0,936 | 0,934 | 0,935 | 0,933 |
  | Falsas ausentes | 5 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |

- Época 15:
  - AP50 en hojas: globo 1,00, marco 0,99, dato 1,00;
  - AP50 sintético: globo 0,90, marco 0,90, dato 0,91, soldadura 0,88, proyección tercer 0,91, proyección primer 1,00.
- Mejor época: 15.

#### Intentos anteriores (`modelos\intento1`, `modelos\intento2`; `LEEME.md` §Intentos)

| | Intento 1 | Intento 2 | Incluido (intento 3) |
|---|---|---|---|
| Etiqueta del globo | un círculo por objeto (validación: 76 globos) | igual (76) | cada círculo (102) |
| Cambio | — | + grupos de globos sintéticos | etiquetas corregidas |
| Épocas / mejor época | 70 / 20 (media 0,929) | 45 / 45 (0,896), 4 000 muestras, lote 16 | 45 / 15 (0,943) |
| Hojas · globo (OpenCV en 1, PyTorch en 2) | 65 de 76, 5 falsas, sensibilidad 0,855, AP 0,95 | 76 de 76, **27 falsas**, precisión 0,738, AP 0,742 | 101 de 102, 1 falsa |
| Falsas en las hojas de clases ausentes | soldadura 2, proyección primer 2 | 0 | 0 |
| Sensibilidad de la soldadura (sintético) | 0,841 | 0,86 | 0,451 |
| Umbrales | 0,7 / 0,55 / 0,5 / 0,3 / 0,65 / 0,4 | 0,4 / 0,5 / 0,45 / 0,34 / 0,3 / 0,53 | ver A.10 |

- El orden de los umbrales es globo / marco / dato / soldadura / proyección tercer / proyección primer.
- El entrenamiento del intento 1 terminó con `TypeError: Object of type int64 is not JSON serializable` al escribir el informe. Su `informe_validacion.json` lo escribió `evaluar.py` (paridad 2,93e-05).
- `tmp\entrenamiento.log`, `entrenamiento2.log` y `entrenamiento3.log` son copias idénticas (mismo SHA-256) de los logs de los intentos 1, 2 y 3.
- `tmp\humo\` es una prueba de humo: 1 época de 640 muestras, umbrales 0,25 y todas las métricas en 0.

#### Escaneos reales (`LEEME.md`; conteo visual propio, sin revisión del senior)

- **Anexo 32 (SK-55-17):** se esperaban 9 globos y tercer ángulo. El detector dio 9 globos y tercer ángulo (0,84).
- **Anexo 33 (4005-0040-M-0001):** se esperaban 3 globos, «unas 5» soldaduras y tercer ángulo. El detector dio 3 globos y tercer ángulo (0,37), ninguna soldadura y 1 falso símbolo de dato en la cota girada «585».
- Límites que declara `LEEME.md`: la soldadura es conservadora; el dato se confunde con cotas giradas en recuadro; no hay más escaneos reales de la División.

#### Mediciones de control (`entrenamiento\control`)

**Qué son (`control\LEEME.md`)**
- 4 hojas del juego 5184-0002-M: 0002, 0006, 0010 y 0014.
  - PDF vectorial ARCH D de 914 × 610 mm, español, pulgadas.
  - Verdad transcrita el 2026-11-05 (una lectura y una revisión independiente, sin el senior).
- No se usaron para ajustar el código.
- Comando: `probar_reales.py --verdad entrenamiento\control\verdad --reales entrenamiento\control\reales`.
- Miden la lectura de toda la aplicación, no el detector solo.

**Resultados** (`control\mediciones\*.log` y `.json`)

| Parte | base (2.3.1) | principal (1.ª ronda) | r2 = final (2.4.0) |
|---|---|---|---|
| Cajetín | 12,8/40 (31,9 %) | 11,8/40 (29,5 %) | 40/40 |
| Lista de partes | 51/55 (92,7 %) | 49/55 (89,1 %) | 54/55 (98,2 %) |
| Notas | 23/23 | 23/23 | 23/23 |
| Tolerancia | 0/3 | 0/3 | 3/3 |
| Vistas / escalas | 6/34 y 4/34 | 6/34 y 4/34 | 34/34 y 34/34 |
| Cotas | 53/138 (38,4 %) | 55/138 (39,9 %) | 138/138 |
| Cotas de más | 174/227 leídas (76,7 %) | 154/209 (73,7 %) | 0/139 |
| Globos | 55/60 (91,7 %) | 55/60 | 60/60 |
| Zonas | 36/36 | 36/36 | 36/36 |
| Símbolos | 11/16 (68,8 %) | 13/16 (81,2 %) | 14/16 (87,5 %) |
| Unidades | 4/4 | 4/4 | 4/4 |

- `r_control_r2.json` y `r_control_final.json` tienen el mismo SHA-256.
- Lo que falta en r2:
  - el ítem «23D» de la lista de partes del 0006;
  - una soldadura en el 0010 y otra en el 0014 (verdad 1, leídos 0), según `r_control_r2.log`.

---


### 5.4 Lista completa de verificaciones (103 puntos)

Fuentes:
- `rvp/lista_dm.py` (`PUNTOS`): datos de cada punto;
- `rvp/reglas_dm.py`: reglas;
- `rvp/juego.py`: puntos M;
- se cotejó con `Nuevo visor artificial/05_conocimiento/LISTA_VERIFICACION_DM.md` v0.1 y con el manual, págs. 5-8.

#### Recuentos (del código)

**Total: 103 puntos.**

| Sección | Puntos | Automático | Asistido | Guarda |
|---|---|---|---|---|
| A. Identificación | 5 | 2 | 3 | 0 |
| B. Hoja y cajetín | 11 | 10 | 1 | 0 |
| C. Vistas y cortes | 9 | 4 | 5 | 0 |
| D. Escalas | 6 | 3 | 2 | 1 |
| E. Cotas y unidades | 17 | 11 | 5 | 1 |
| F. Tolerancias | 8 | 7 | 0 | 1 |
| G. Soldadura | 5 | 2 | 2 | 1 |
| H. Lista de partes | 8 | 6 | 2 | 0 |
| I. Notas | 7 | 6 | 1 | 0 |
| J. Pintura | 3 | 2 | 0 | 1 |
| K. Hidráulica | 7 | 2 | 5 | 0 |
| L. Revisiones | 3 | 3 | 0 | 0 |
| N. Calidad del texto | 5 | 5 | 0 | 0 |
| M. Juego de planos | 8 | 8 | 0 | 0 |
| Inteligencia artificial (IA-01) | 1 | 0 | 1 | 0 |
| **Total** | **103** | **71** | **27** | **5** |

**Por clasificación:**
- RP: 31
- AX: 25
- CP: 23
- NA: 20
- RT: 2
- HP: 1
- PP: 1

Los significados de cada sigla están en `modelos.CLASIFICACIONES`:
- RP: Requisito de proyecto (Guía ACP)
- AX: Práctica del anexo de referencia
- NA: Norma aplicable
- RT: Referencia técnica
- HP: Hipótesis pendiente
- CP: Criterio del piloto
- PP: Preferencia de presentación
- CV: Criterio interno validado (ningún punto la usa)

**Por prioridad de la lista:**
- Media: 53
- Baja: 47
- Alta: 3 (F-01, H-01, M-02)

**Tipos de verificación:**
- Hay 81 tipos distintos.
- `reglas_dm.VERIFICACIONES` tiene 73 claves. Una de ellas, `dm_notas_contradictorias`, no la usa ningún punto: es el tipo anterior de N-05 y apunta a la misma función.
- `juego.VERIFICACIONES` tiene 8 claves.
- El tipo `ia` no tiene función en esas tablas: lo maneja `motor.py`.

**Perfiles** (`criterios(perfil)`; `"activo": 0 if tipo == "ia"`):

| Perfil | Clave | Activos | Inactivos | Activos por nivel |
|---|---|---|---|---|
| «Diseño de Máquinas · Guía ACP 2025 (planos nuevos)» | `guia2025` | 101 | I-02, IA-01 | 70 Automático, 26 Asistido, 5 Guarda |
| «Diseño de Máquinas · Planos históricos» | `historico` | 95 | B-06, C-07, D-02, E-02, H-08, I-02, I-06, IA-01 | 66 Automático, 24 Asistido, 5 Guarda |

#### Estructura de cada punto y parámetros por perfil

**Forma de la tupla:**
`(código, sección, descripción, aplica, fuente, clasificación, nivel, tipo, prioridad, parámetros comunes, {perfil: {"activo", "parametros"}})`

- `aplica`: letras E/P/H (ensamble/partes/hidráulico).
- `fuente`: abreviaturas G = Guía ACP 2025 (página del PDF), Y = ASME Y14.5-2018 (§, página impresa), ESC = «Escalas métricas y pulgadas».

**Niveles** (docstring de `lista_dm.py`):
- **Automático:** regla sobre datos extraídos.
- **Asistido:** la aplicación señala y el senior decide.
- **Guarda:** límite de la revisión. `v_guarda` devuelve `[]`.

**Constantes de escalas en `lista_dm.py`:**

| Constante | Valores |
|---|---|
| `ESCALAS_TABLA2` | 1:20, 1:25, 1:33.333, 1:50, 1:80, 1:100, 1:2.5, 1:5, 1:10, 1:15 |
| `ESCALAS_FUERA_TABLA2` (conflicto C-04) | 1:1, 1:2, 2:1, 3:1, 4:1, 5:1, 10:1 |
| `ESCALAS_PULGADAS` (ESC p. 29) | 1:1, 1:2, 3:8, 1:4, 1:8, 1:16 |
| `ESCALAS_COMUNES` (histórico) | 33 escalas: 1:1, 1:2, 1:3, 1:4, 1:5, 1:6, 1:8, 1:10, 1:12, 1:15, 1:16, 1:20, 1:24, 1:25, 1:30, 1:40, 1:48, 1:50, 1:60, 1:75, 1:80, 1:96, 1:100, 3:8, 3:16, 3:4, 2:1, 3:1, 4:1, 5:1, 10:1, 1:2.5, 1:33.333 |

**Parámetros que cambian según el perfil (Guía → Histórico):**
- **A-03 `patron`:** `^\d{4}-\d{4}-M-\d{4}$` (ejemplo `4005-0040-M-0001`) → vacío.
- **B-01 `permitidos`:** [ARCH D, ARCH C, ANSI B (Tabloide), A3], conflicto C-01 → [] y sin conflicto.
- **B-03 `requeridos`:**
  - Guía (9): numero_plano, titulo, escala, fecha, dibujado, disenado|verificado, revisado|presentado, aprobado, hoja.
  - Histórico (6): numero_plano, titulo, escala, fecha, dibujado, aprobado.
- **B-05:** el histórico fija `certeza: Inferencia`.
- **B-09 `exigir`:** True → False.
- **D-01:** Tabla 2 con lista en conflicto → `ESCALAS_COMUNES` sin conflicto.
- **E-06:** el histórico agrega `aceptar_si_tolerancia: True`.
- **H-02:** el histórico agrega `solo_columnas: True`.
- **I-07:** `fuente` Calibri, `minimo_mm` 1.5, conflicto C-03 → `fuente` vacía, `minimo_mm` 1.5.

**`MIGRACIONES`** (`{"E-14": "dm_no_verificable", "B-09": "dm_no_verificable", "N-05": "dm_notas_contradictorias"}`):
- `datos._completar_lista_dm` actualiza `tipo`, `descripcion`, `prioridad`, `nivel` y `parametros` solo si la base conserva el tipo anterior. Si el usuario editó el punto, se respeta.
- Los puntos nuevos se insertan.

#### Tabla maestra de los 103 puntos

«Perf. G/H» indica si el punto está activo en los perfiles Guía / Histórico. «Función» es `tipo → función` de `reglas_dm` (o de `juego`).

| ID | Descripción (texto de `lista_dm.py`) | Nivel | Aplica | Perf. G/H | Función | Prior. | Clas. | Fuente citada |
|---|---|---|---|---|---|---|---|---|
| A-01 | Identificar el tipo de plano: ensamble/mecanismo, partes o hidráulico/neumático. | Asistido | EPH | Sí/Sí | dm_tipo_plano → v_tipo_plano | Baja | RP | G p. 27-28 |
| A-02 | Indica en qué equipo, instalación o lugar se instalará o utilizará. | Asistido | EPH | Sí/Sí | dm_ubicacion → v_ubicacion | Media | RP | G p. 28 (a.1, a.2), p. 29 (b) |
| A-03 | Número de plano con la estructura raíz-consecutivo-disciplina-hoja (disciplina M). | Automático | EPH | Sí/Sí | dm_numero → v_numero | Media | RP | G p. 36-37, Fig. 21; Anexo 33 |
| A-04 | Hoja «n de N» indicada y coherente en todo el juego. | Automático | EPH | Sí/Sí | dm_hoja → v_hoja | Baja | AX | Anexos 32, 33, 34 |
| A-05 | Si hay relación con un sistema existente o un reemplazo: lista de planos de referencia. | Asistido | EH | Sí/Sí | dm_planos_referencia → v_planos_referencia | Media | RP | G p. 28 (a.1), p. 29 (b); Anexo 33 nota 5; Anexo 34 nota 1 |
| B-01 | Tamaño de hoja identificado y justificado (Arch D oficial; Arch C / ANSI B para SK o taller; los anexos DM usan A3). Conflicto C-01. | Automático | EPH | Sí/Sí | dm_tamano_hoja → v_tamano_hoja | Baja | RP | G p. 32 Tabla 4; Anexos 32-33 |
| B-02 | Marco con zonas de referencia (cuadrícula de letras y números) para ubicar vistas. | Automático | EPH | Sí/Sí | dm_zonas_referencia → v_zonas_referencia | Baja | AX | Anexos 32, 33, 34, 37 |
| B-03 | El cajetín contiene: proyecto/título, contenido, escala, fecha, dibujado/diseñado/verificado, revisado/presentado/aprobado y número de hoja. | Automático | EPH | Sí/Sí | dm_campos_cajetin → v_campos_cajetin | Media | RP | G p. 34 §5.1; Anexos 32-33 |
| B-04 | El cajetín o las notas declaran la tolerancia general. | Automático | EP | Sí/Sí | dm_tolerancia_general → v_tolerancia_general | Media | AX | Anexos 32, 33 («Gen. ISO 2768: -mK») |
| B-05 | Símbolo de proyección (tercer ángulo) en el cajetín de cada hoja. | Automático | EP | Sí/Sí | dm_simbolo_proyeccion → v_simbolo_proyeccion | Media | RP | G p. 28 |
| B-06 | Tamaño de hoja declarado en el cajetín (Anexo 33 «Tamaño: A3»). | Automático | EP | Sí/No | dm_tamano_declarado → v_tamano_declarado | Baja | AX | Anexos 32-33 |
| B-07 | Tabla de revisiones con Rev., fecha, descripción, dib./ver. y pres./aprob. | Automático | EPH | Sí/Sí | dm_tabla_revisiones → v_tabla_revisiones | Media | RP | G p. 35 §5.2; Anexos 32-34 |
| B-08 | Sello o licencia del profesional responsable cuando corresponda (aplicabilidad pendiente). | Asistido | EPH | Sí/Sí | dm_sello → v_sello | Media | AX | Anexo 33 (Ley 15 de 1959, JTIA) |
| B-09 | Hoja y cajetín con los elementos del plano modelo 25119 - Yoke Panquiaco 2 (formato vigente «Canal de Panamá», Inventor 2025). | Automático | EPH | Sí/Sí (exigir solo G) | dm_plano_modelo → v_plano_modelo | Baja | HP | CONFIGURACION §6; plano modelo indicado por el usuario (2026-12-03) |
| B-10 | Fechas del cajetín y de la tabla de revisiones reales (existen en el calendario y no son futuras), en el orden de las revisiones y con un mismo formato. | Automático | EPH | Sí/Sí | dm_fechas → v_fechas | Media | CP | G p. 34 §5.1 (escala y fecha), p. 35 §5.2; criterio del piloto |
| B-11 | Datos del cajetín coherentes entre sí: consecutivo de hoja del número igual a la hoja, revisión del cajetín igual a la última de la tabla, escala y tamaño reconocibles y coincidentes con la hoja, clase de ISO 2768 válida y bloque de tolerancias ordenado. | Automático | EPH | Sí/Sí | dm_coherencia_cajetin → v_coherencia_cajetin | Media | CP | G p. 36-37 §B.6; Anexos 32-33; criterio del piloto |
| C-01 | Vistas y secciones en tercer ángulo; disposición coherente con el símbolo. | Asistido | EP | Sí/Sí | dm_disposicion_vistas → v_disposicion_vistas | Media | RP | G p. 28 |
| C-02 | Ensamble: vistas, secciones, detalles, isométricos o explosión suficientes para entender acoplamiento e instalación. | Asistido | E | Sí/Sí | dm_vistas_suficientes → v_vistas_suficientes | Media | RP | G p. 28 (a.1); Anexo 32 |
| C-03 | Partes: vistas, secciones, detalles e isométricos suficientes para definir la geometría. | Asistido | P | Sí/Sí | dm_vistas_suficientes → v_vistas_suficientes | Media | RP | G p. 28 (a.2); Anexo 33 |
| C-04 | Cada vista lleva título subrayado y su escala debajo. | Automático | EPH | Sí/Sí | dm_titulos_vista → v_titulos_vista | Baja | AX | Anexos 32, 33, 34 |
| C-05 | Cortes: línea de corte con letras y flechas; la sección se rotula con las mismas letras. | Automático | EP | Sí/Sí | dm_cortes → v_cortes | Media | AX | Anexo 33 |
| C-06 | Detalles: contorno identificado con letra y vista de detalle rotulada con su escala. | Automático | EP | Sí/Sí | dm_detalles → v_detalles | Baja | AX | Anexo 33 |
| C-07 | Isométrico o modelo 3D marcado «Sin escala»; en partes puede indicar peso estimado. | Automático | EPH | Sí/No | dm_isometrico → v_isometrico | Baja | AX | Anexo 33; G p. 28 |
| C-08 | Sin vistas redundantes ni ocultamientos que impidan acotar. | Asistido | EP | Sí/Sí | dm_no_verificable → v_no_verificable (mostrar=vistas) | Media | NA | CLAUDE.md §7; Y §4.1(h) p. 12 |
| C-09 | Hojalatería: plano de partes con plan de desarrollo. | Asistido | P | Sí/Sí | dm_hojalateria → v_hojalateria | Media | RP | G p. 28 (a.2) |
| D-01 | Escalas de vistas y detalles dentro de la Tabla 2 DM. Conflicto C-04 para 1:1, 1:2 y ampliaciones. | Automático | EP | Sí/Sí | dm_escalas → v_escalas | Baja | RP | G p. 31 Tabla 2 |
| D-02 | 1:1, 1:2 o ampliaciones para piezas pequeñas: justificar (fuera de la Tabla 2). | Asistido | P | Sí/No | dm_no_verificable (mostrar=escalas) | Baja | RT | ESC p. 30 |
| D-03 | Planos en pulgadas: escalas de ingeniero mecánico (tamaño natural, 1/2, 3/8, 1/4). | Automático | P | Sí/Sí | dm_escalas_pulgadas → v_escalas_pulgadas | Baja | RT | ESC p. 29 |
| D-04 | Escala de cada vista declarada y coherente con la escala real; «Indicada» en el cajetín cuando varían. | Automático | EPH | Sí/Sí | dm_escala_declarada → v_escala_declarada | Media | AX | Anexos 32-34 |
| D-05 | La escala permite una acotación clara (legibilidad), no solo encajar el objeto. | Asistido | EP | Sí/Sí | dm_no_verificable (mostrar=escalas) | Baja | RP | G p. 30 §B.2 |
| D-06 | No se miden cotas sobre el dibujo (no se escala el plano). | Guarda | EP | Sí/Sí | guarda → v_guarda | Baja | NA | Y §4.1(b) p. 12 |
| E-01 | Nota de unidades («Todas las medidas están en milímetros, a menos que se indique lo contrario»). | Automático | EP | Sí/Sí | dm_nota_unidades → v_nota_unidades | Media | NA | Y §4.2.3 p. 13; Anexos 32-33 |
| E-02 | Sistema métrico preferente; pulgadas solo si el diseño lo justifica. | Automático | EPH | Sí/No | dm_sistema_unidades → v_sistema_unidades | Baja | RP | G p. 27-28 |
| E-03 | Valores en otra unidad identificados (IN en plano en mm; mm en plano en pulgadas). | Automático | EP | Sí/Sí | dm_unidades_mixtas → v_unidades_mixtas | Media | NA | Y §4.2.4 p. 13 |
| E-04 | mm: cero antes del punto si < 1; enteros sin punto ni ceros; sin ceros a la derecha. | Automático | PE | Sí/Sí | dm_formato_mm → v_formato_mm | Baja | NA | Y §4.3.1 p. 13 |
| E-05 | Pulgadas: sin cero a la izquierda (.500); mismos decimales que la tolerancia. | Automático | PE | Sí/Sí | dm_formato_pulgadas → v_formato_pulgadas | Baja | NA | Y §4.3.2 p. 13 |
| E-06 | Acotación decimal; fracciones solo para tamaños nominales comerciales. | Automático | PE | Sí/Sí | dm_fracciones → v_fracciones | Baja | NA | Y §4.3 p. 13 |
| E-07 | Cada cota necesaria presente, sin duplicadas ni sobreacotación. | Asistido | P | Sí/Sí | dm_cotas_duplicadas → v_cotas_duplicadas | Media | NA | Y §4.1(c) p. 12 |
| E-08 | Cotas de referencia entre paréntesis. | Automático | PE | Sí/Sí | dm_cotas_referencia → v_cotas_referencia | Baja | NA | Y §4.4.6 p. 15 |
| E-09 | Si hay cota total, una intermedia se omite o se marca de referencia. | Asistido | P | Sí/Sí | dm_no_verificable (mostrar=cotas) | Baja | NA | Y §4.4.7 p. 15 |
| E-10 | Cotas elegidas según función y ajuste, con una sola interpretación. | Asistido | P | Sí/Sí | dm_no_verificable (mostrar=cotas) | Media | NA | Y §4.1(d) p. 12 |
| E-11 | El plano no impone el método de fabricación, salvo que sea esencial. | Guarda | P | Sí/Sí | guarda | Baja | NA | Y §4.1(e) p. 12 |
| E-12 | El símbolo de diámetro precede a todo valor de diámetro. | Automático | PE | Sí/Sí | dm_simbolo_diametro → v_simbolo_diametro | Baja | NA | Y §4.5.1 p. 15 |
| E-13 | Ángulos con símbolo de grado. | Automático | PE | Sí/Sí | dm_angulos → v_angulos | Baja | NA | Y §4.2.5 p. 13 |
| E-14 | El valor de cada cota coincide con la geometría dibujada (dato del CAD, .idw); una cota fuera de escala se subraya. | Automático | PE | Sí/Sí | dm_cotas_escala → v_cotas_escala | Media | NA | Y §4.4.9 p. 15 |
| E-15 | Ensamble: medidas generales y dimensiones para fabricación, manejo, traslado e instalación. | Asistido | E | Sí/Sí | dm_medidas_generales → v_medidas_generales | Media | RP | G p. 28 (a.1) |
| E-16 | Unidades coherentes con el estilo de Inventor usado (ISO = mm; B = pulgadas). | Asistido | EP | Sí/Sí | dm_estilo_unidades → v_estilo_unidades | Baja | RP | REGLAS_PLANTILLAS.md |
| E-17 | El espesor de cada plancha de la lista de partes («Plancha de 3" A36») aparece en las cotas de la pieza (en un anillo, la pared: (⌀ exterior − ⌀ interior)/2). | Automático | EP | Sí/Sí | dm_espesores_lista → v_espesores_lista | Media | CP | Criterio del piloto (revisión mecánica) |
| F-01 | Cada característica está tolerada (directa, FCF, nota o tolerancia general). | Automático | P | Sí/Sí | dm_tolerancia_cotas → v_tolerancia_cotas | **Alta** | NA | Y §4.1(a) p. 12 |
| F-02 | Tolerancias según ISO 2768 o ASME Y14.5 sin mezclar convenciones sin declararlo. | Automático | EP | Sí/Sí | dm_sistema_tolerancias → v_sistema_tolerancias | Media | RP | G p. 28 |
| F-03 | Declara la norma de acotación con su edición (ASME Y14.5-2018) en el plano o documento referenciado. | Automático | EP | Sí/Sí | dm_declaracion_asme → v_declaracion_asme | Media | NA | Y §1.3 p. 1 |
| F-04 | Tolerancias en mm: unilateral con «0» sin signo; bilateral con igual número de decimales. | Automático | P | Sí/Sí | dm_formato_tolerancias → v_formato_tolerancias (unidades=mm) | Baja | NA | Y §5.3.1 p. 34 |
| F-05 | Tolerancias en pulgadas: cota y tolerancias con igual número de decimales. | Automático | P | Sí/Sí | dm_formato_tolerancias (unidades=in) | Baja | NA | Y §5.3.2 p. 34 |
| F-06 | Piezas recubiertas o pintadas: indica si las dimensiones aplican antes o después del recubrimiento. | Automático | P | Sí/Sí | dm_recubrimiento → v_recubrimiento | Media | NA | Y §5.4.1 p. 35 |
| F-07 | No se inventan ajustes ni tolerancias funcionales sin requisitos. | Guarda | P | Sí/Sí | guarda | Baja | CP | CLAUDE.md §7 |
| F-08 | Desviaciones de cada ajuste (H11, h6, JS7…) iguales a las de su clase ISO 286 para el tamaño nominal (en pulgadas, convertido a mm). | Automático | EP | Sí/Sí | dm_ajustes_iso286 → v_ajustes_iso286 | Media | CP | ISO 286-1:2010 Tabla 1 (grados IT) |
| G-01 | Cotas y notas de soldadura donde se requiera. | Asistido | EP | Sí/Sí | dm_soldadura (aspecto=presencia) → v_soldadura | Media | RP | G p. 28 (a.1, a.2) |
| G-02 | Nota: los trabajos de soldadura cumplen AWS D1.1. | Automático | EP | Sí/Sí | dm_soldadura (aws) | Media | AX | Anexos 32 (nota 6), 33 (nota 4) |
| G-03 | Proceso y electrodo cuando aplique. | Automático | EP | Sí/Sí | dm_soldadura (electrodo) | Baja | AX | Anexo 32 nota 7 |
| G-04 | Símbolos de soldadura legibles, con flecha a la junta, tamaño y tipo; «Típ.» cuando se repite. | Asistido | EP | Sí/Sí | dm_soldadura (simbolos) | Baja | AX | Anexo 33 (HP: AWS A2.4 no disponible) |
| G-05 | No se dimensiona ni se valida la resistencia de las soldaduras sin datos y análisis. | Guarda | EP | Sí/Sí | guarda | Baja | CP | CLAUDE.md §7 |
| H-01 | El ensamble incluye lista de partes, ferretería y componentes. | Automático | E | Sí/Sí | dm_lista_partes → v_lista_partes | **Alta** | RP | G p. 28 (a.1) |
| H-02 | Columnas Ítem / Cant. / Componente / Descripción y título «Lista de partes para …». | Automático | EP | Sí/Sí | dm_encabezados_lista → v_encabezados_lista | Baja | AX | Anexos 32-33; estilos ISO español |
| H-03 | Descripción con material y especificación. | Automático | EP | Sí/Sí | dm_descripcion_material → v_descripcion_material | Media | AX | Anexos 32-33 |
| H-04 | Partes con plano propio referenciadas («Ver hoja…», «See drawing…»). | Automático | E | Sí/Sí | dm_referencia_partes → v_referencia_partes | Baja | AX | Anexo 32 |
| H-05 | Comerciales identificados por modelo o número de inventario ACP. | Asistido | EH | Sí/Sí | dm_no_verificable (mostrar=tablas) | Baja | AX | Anexos 32, 34 |
| H-06 | Partes existentes identificadas como «Parte existente». | Asistido | EP | Sí/Sí | dm_partes_existentes → v_partes_existentes | Baja | AX | Anexo 33 (ítem 3) |
| H-07 | Cada globo corresponde a un ítem y viceversa, sin faltantes ni duplicados. | Automático | E | Sí/Sí | dm_globos → v_globos | Media | CP | CLAUDE.md §7 |
| H-08 | Ítems numerados de abajo hacia arriba, con la lista sobre el cajetín. | Automático | EP | Sí/No | dm_orden_items → v_orden_items | Baja | PP | Anexos 32-33 |
| I-01 | Bloque «Notas generales» numerado de forma consecutiva. | Automático | EPH | Sí/Sí | dm_notas_numeradas → v_notas_numeradas | Baja | AX | Anexos 32-34 |
| I-02 | Nota de unidades (ver E-01). | Automático | EP | No/No | dm_nota_unidades (referencia E-01) | Baja | AX | Anexos 32-33 |
| I-03 | Nota de aristas: «Biselar y redondear todas las aristas y cantos vivos». | Automático | EP | Sí/Sí | dm_nota_aristas → v_nota_aristas | Baja | AX | Anexos 32-33 |
| I-04 | Verificación de dimensiones en campo cuando se interviene un equipo existente. | Automático | EP | Sí/Sí | dm_verificacion_campo → v_verificacion_campo | Media | AX | Anexo 32 (notas 4-5), Anexo 33 (nota 1) |
| I-05 | Notas de instalación, operación y especificación técnica (ensamble). | Automático | E | Sí/Sí | dm_notas_instalacion → v_notas_instalacion | Media | RP | G p. 28 (a.1) |
| I-06 | Abreviaturas coherentes con la Tabla 5 de la Guía y listadas en las notas. | Asistido | EPH | Sí/No | dm_abreviaturas → v_abreviaturas | Baja | AX | Anexos 32-34; G pp. 38-46 Tabla 5 |
| I-07 | Fuente Calibri y alturas impresas según la Tabla 3 (notas 2.5 mm; títulos 6.0 mm; escala 3.0 mm). Conflicto C-03. | Automático | EPH | Sí/Sí | dm_fuente_altura → v_fuente_altura | Baja | RP | G p. 32 Tabla 3; Anexo 36 |
| J-01 | Procedimiento de preparación de superficie y sistema anticorrosivo según notas técnicas de INOA-AI. | Automático | E | Sí/Sí | dm_pintura (presencia) → v_pintura | Media | RP | G p. 28 (a.1) |
| J-02 | Estructura: preparación de superficie, aplicación (capas, espesores), equipo y colores. | Automático | EP | Sí/Sí | dm_pintura (estructura) | Baja | AX | Anexo 33 |
| J-03 | No se inventan espesores, productos ni colores: se confirman con INOA-AI. | Guarda | EP | Sí/Sí | guarda | Baja | CP | CLAUDE.md §1, §7 |
| K-01 | Simbología según la última versión de ISO 1219. | Asistido | H | Sí/Sí | dm_no_verificable (mostrar="") | Media | RP | G p. 28 (b) |
| K-02 | Esquema lógico del funcionamiento del circuito y diagrama. | Asistido | H | Sí/Sí | dm_hidraulica → v_hidraulica | Media | RP | G p. 29 |
| K-03 | Lista de partes con cantidades y descripción técnica. | Automático | H | Sí/Sí | dm_lista_partes → v_lista_partes | Media | RP | G p. 29 |
| K-04 | Notas de instalación, preparación y operación. | Automático | H | Sí/Sí | dm_notas_instalacion → v_notas_instalacion | Media | RP | G p. 29; Anexo 34 |
| K-05 | Isométrico para instalación; vistas, secciones, detalles o explosión si se requiere. | Asistido | H | Sí/Sí | dm_vistas_suficientes | Media | RP | G p. 29 |
| K-06 | Mejora de equipo existente: lista de planos de referencia de las piezas modificadas. | Asistido | H | Sí/Sí | dm_planos_referencia | Media | RP | G p. 29 |
| K-07 | Valores de ajuste y componentes con modelo/fabricante «o similar aprobado». | Asistido | H | Sí/Sí | dm_hidraulica | Baja | AX | Anexo 34 |
| L-01 | La tabla de revisiones refleja los cambios (descripción, fecha, responsables) y coincide con la revisión indicada en el nombre del archivo. | Automático | EPH | Sí/Sí | dm_revisiones → v_revisiones | Media | RP | G p. 35 §5.2 |
| L-02 | La revisión del plano coincide con la revisión declarada al registrarlo. | Automático | EPH | Sí/Sí | dm_revision_declarada → v_revision_declarada | Media | CP | CLAUDE.md §10 |
| L-03 | Cambios entre revisiones del mismo plano declarados en la tabla de revisiones. | Automático | EPH | Sí/Sí | dm_comparar_revision → v_comparar_revision → comparar.hallazgos | Media | CP | CLAUDE.md §9 |
| N-01 | Ortografía de notas, títulos y tablas. | Automático | EPH | Sí/Sí | dm_ortografia → v_ortografia (+ _ortografia_espanol) | Baja | CP | Criterio del piloto |
| N-02 | Sin marcas de borrador, texto preliminar ni notas internas de revisión. | Automático | EPH | Sí/Sí | dm_texto_borrador → v_texto_borrador | Media | CP | Criterio del piloto |
| N-03 | Sin contenido fuera del área de la hoja (no se imprime y puede confundir). | Automático | EPH | Sí/Sí | dm_fuera_hoja → v_fuera_hoja | Baja | CP | Criterio del piloto |
| N-04 | La verificación la firma una persona distinta de quien dibujó. | Automático | EPH | Sí/Sí | dm_misma_persona → v_misma_persona | Media | CP | Criterio del piloto |
| N-05 | Sin bloques de notas duplicados ni piezas con un nombre en la lista de partes y otro en su vista. | Automático | EPH | Sí/Sí | dm_notas_duplicadas → v_notas_contradictorias | Media | CP | Criterio del piloto |
| M-01 | La lista de planos coincide con los planos del juego (número y título). | Automático | EPH | Sí/Sí | juego_lista_planos → juego.m_lista_planos | Media | CP | G §B; criterio del piloto |
| M-02 | El material de la lista coincide con la nota de material de cada plano (con equivalencias). | Automático | EPH | Sí/Sí | juego_materiales → m_materiales | **Alta** | CP | Criterio del piloto |
| M-03 | Los planos referenciados («See drawing…», «Ver plano…») existen en el juego. | Automático | EPH | Sí/Sí | juego_referencias → m_referencias | Media | CP | Criterio del piloto |
| M-04 | Revisión coherente entre el nombre del archivo, la tabla de revisiones y la lista. | Automático | EPH | Sí/Sí | juego_revisiones → m_revisiones | Media | RP | G p. 35 §5.2 |
| M-05 | Datos comunes del cajetín coherentes en el juego (proyecto, fechas, firmantes). | Automático | EPH | Sí/Sí | juego_cajetin → m_cajetin | Baja | CP | Criterio del piloto |
| M-06 | Tablas sin valores autoincrementados por error al copiar filas. | Automático | EPH | Sí/Sí | juego_autoincremento → m_autoincremento | Media | CP | Criterio del piloto |
| M-07 | Las listas de partes de los ensambles coinciden con los planos de partes referenciados. | Automático | E | Sí/Sí | juego_partes → m_partes | Media | CP | Criterio del piloto |
| M-08 | Errores de ortografía repetidos en varios planos (posible error de plantilla). | Automático | EPH | Sí/Sí | juego_ortografia → m_ortografia | Baja | CP | Criterio del piloto |
| IA-01 | Revisión visual complementaria con IA de los puntos asistidos (solo si está configurada y autorizada). | Asistido | EPH | No/No (`activo=0` por tipo «ia») | ia → motor + ia.revisar_hoja | Media | CP | CLAUDE.md §2, §7 |

#### Mecanismos comunes a todas las reglas (`reglas_dm.py`, `motor.py`)

**Tipo de hoja (`tipo_plano`).** Se evalúa en este orden:
1. **H** si `es_hidraulico` se cumple por alguna de estas vías:
   - el título tiene `HIDRAUL|HYDRAUL|OLEOHIDRAUL|NEUMAT|PNEUMAT`;
   - hay un texto de ≤ 8 palabras con «esquema» y fluido;
   - aparece «ISO 1219»;
   - una vista se llama «esquema» y el texto nombra un fluido.
2. **L** si hay una tabla `lista_planos` y la hoja no tiene vistas.
3. **E** si el título dice ENSAMBLE, ASSEMBLY, SUBENSAMBLE, CONJUNTO, MECANISMO o ARMADO, sin palabras de piezas.
4. **P** si el título dice DETALLE(S), DETAILS, PIEZAS o PLANO DE PARTES, sin palabras de ensamble.
5. **P** si hay ≥ 2 «vistas de piezas» numeradas (`^\d{1,3}[A-Z]{0,2}\.\s+[A-Z]`, por ejemplo «24C. BASE…»).
6. **E** si hay lista de partes, globos o la palabra de ensamble.
7. **P** en cualquier otro caso. Un título leído con dudas no cuenta.

**Aplicabilidad (`aplica`).**
- En hojas **L** solo se evalúan los códigos que empiezan por B (salvo B-04), J, L o N, más `PARA_LISTAS` = A-03, A-04, I-01, I-06 e I-07.
- `dm_globos` (H-07) también se evalúa en hojas P que tienen lista de partes.
- En los demás casos, el tipo de la hoja tiene que estar entre las letras de `aplica` del punto.
- Si no aplica: `no_aplica()` devuelve «No aplica» con certeza «Inferencia».
- Lo aplican `@por_hoja`, `v_no_verificable` y `v_formato_tolerancias`. **No** lo aplican E-17 (`v_espesores_lista`), L-03 (`v_comparar_revision`), `v_guarda` ni los M-xx.

**Fábrica de hallazgos `h()`.**
- Confianza por certeza: Observable 85, Inferencia 60, No verificable 30.
- Prioridad: la del hallazgo o, si no la trae, la del punto.
- Una caja que cubre más del 30 % de la hoja se descarta (`> 0.3`).
- Con `hoja=0` la ubicación es «Documento completo».
- Con varias zonas, la ubicación dice «N zonas señaladas en la hoja».
- `fundamento` = fuente del punto; `clasificacion` y `nivel` se copian del punto.

**Después de todas las reglas (`motor.ejecutar`):**
1. `referencia.aceptar_practicas_del_modelo(resultados)`. Se aplica en **ambos perfiles** (ver §2).
2. En hojas escaneadas o mixtas (`not texto_vectorial` o `fuente_ocr == "mixta"`), todo «Hallazgo» «Observable» pasa a «Inferencia» con confianza ≤ 60.
3. Si una regla lanza una excepción, se registra «No verificable», hoja 0, «Error interno en la verificación: …».
4. Orden de la lista (`ORDEN_RESULTADO`): Hallazgo 0, No verificable 1, No aplica 2, Cumple 3; luego prioridad, hoja y código. Los resultados se numeran.
5. `zona` = nombre de la parte del plano (`partes.NOMBRES[parte_de(código)]`) cuando hoja > 0.

**Reglas con más de un resultado por hoja.**
- C-04, C-05, C-06, C-07, D-01, D-04, E-17, I-01, N-01, N-02 (hasta 10), N-05, H-02 y F-04/F-05 pueden devolver varios resultados.

#### Lógica y umbrales por punto

Salvo que se diga otra cosa:
- un «Hallazgo» sin certeza explícita es «Observable» (y en escaneos baja a «Inferencia»);
- la prioridad es la de la tabla.

##### A. Identificación

- **A-01 `v_tipo_plano`:** siempre devuelve «Cumple», certeza Inferencia. La evidencia lleva el tipo y sus motivos: N vistas de piezas, lista de partes, N globos, «lista de planos sin vistas». Recomienda confirmar el tipo. En hojas L da «No aplica» (A-01 no está en `PARA_LISTAS`).
- **A-02 `v_ubicacion`:**
  - «Cumple» (Inferencia) si encuentra en el texto `SEE ASSEMBLY`, `VER ENSAMBLE`, `ALL LOCKS`, `INSTALLED IN|ON|AT …`, `SE INSTALA …`, `UBICACION:`, `LOCATION:`, `EQUIPO:` (salvo «DE DISEÑO»), `ESCLUSAS …` o `LOCKS`.
  - También «Cumple» (Inferencia) si el título tiene ≥ 3 renglones « / » y es legible. Legible = texto vectorial, o en OCR la primera línea tiene una palabra de ≥ 4 letras que está en el diccionario.
  - En otro caso, «Hallazgo» (Inferencia).
- **A-03 `v_numero`:**
  - Número leído fuera del cajetín → «No verificable».
  - Sin número → «Hallazgo» **Alta**.
  - No cumple el patrón (solo en el perfil Guía) → «Hallazgo».
  - Archivo de una sola hoja cuyo nombre no contiene el número → «Hallazgo» **Baja**.
  - Además, solo en vectorial o .idw: referencias a planos del juego escritas sin la disciplina (`\d{4}-\d{4}-\d{4}`) donde la raíz aparece ≥ 2 veces con disciplina o es la del propio número → «Hallazgo» **Baja**.
- **A-04 `v_hoja`:**
  - En OCR con rótulo y sin valor → «No verificable».
  - Sin «n de N» pero con consecutivo de la Guía (`GUIA_NUMERO ^\d{4}-\d{4}-([A-Z])-(\d{4})$`) → «Hallazgo» **Baja**.
  - Sin hoja → «Hallazgo».
  - El valor no encaja con `(\d+)\s*(DE|/|OF)\s*(\d+)` → «Hallazgo» (Inferencia).
  - n > N, o archivo multihoja con N ≠ número de hojas → «Hallazgo».
- **A-05 / K-06 `v_planos_referencia`:**
  - Hay «REFERENCE DRAWING(S)» o «PLANO(S) DE REFERENCIA» → «Cumple».
  - Hay EXISTING, EXISTENTE, REEMPLAZ…, REPLACE… o MODIFICA… sin referencias (`(DWG|DRAWING|PLANO) N° [A-Z]?\d{3,5}-…`) → «Hallazgo» (Inferencia).
  - Hay referencias → «Cumple» (Inferencia).
  - Si no → «No verificable».

##### B. Hoja y cajetín

- **B-01 `v_tamano_hoja`:**
  - Formato: lados medidos a **±6 mm** de `criterios.FORMATOS`. Son 17 formatos: A0 a A4; ANSI A (Carta), B (Tabloide), C, D y E; ARCH A, B, C, D, E y E1; Oficio/Legal.
  - Copia a escala: formato declarado ≠ medido con la misma proporción (diferencia ≤ 0.02). Da «Cumple» (Inferencia) con el factor, o «Hallazgo» (Inferencia) si el formato declarado no está permitido.
  - Medida no estándar → «Hallazgo».
  - Formato no permitido → «Hallazgo» «…; la Guía indica …», Inferencia si hay conflicto C-01. **En 2.7.4 lo neutraliza `PRACTICAS_MODELO`.**
  - Sin tamaño real → «No verificable».
- **B-02 `v_zonas_referencia` (`marco.rotulos_zona`):**
  - ≥ 2 letras y ≥ 2 números → «Cumple» (Observable en vectorial, Inferencia en OCR).
  - Lectura parcial con OCR → «No verificable».
  - Si no → «Hallazgo» «El marco no tiene cuadrícula de zonas», que **siempre** pasa a «No aplica» por `PRACTICAS_MODELO`.
- **B-03 `v_campos_cajetin`:**
  - Cada requisito admite alternativas («a|b»). Solo cuentan los datos que `dato_cajetin` acepta. Se descartan:
    - una cota junto al cajetín;
    - la escala del título de una vista;
    - una palabra de una nota precedida de VER, SEE, SIN, EN, IN, ON…;
    - un título profesional suelto (`NO_ES_NOMBRE`);
    - un título que cubre ≥ 25 % de dos o más casillas de nombres.
  - «Hoja» se da por cumplida con el consecutivo del número.
  - Faltantes o vacíos → «Hallazgo» (Observable en vectorial, Inferencia en OCR).
  - Solo lecturas dudosas → «No verificable».
  - En OCR, nombres no plausibles → «Cumple» (Inferencia).
- **B-04 `v_tolerancia_general`:**
  - Bloque leído (`hoja.tolerancias`) o «ISO 2768» en el texto → «Cumple».
  - Frase `DECLARA_TOLERANCIA` (UNLESS OTHERWISE…, A MENOS QUE…, SALVO…, EXCEPTO…, GENERAL TOLERANCES, TOLERANCIAS GENERALES/DIMENSIONALES) seguida de «±», «+/-» o «+-» en ≤ 200 caracteres → «Cumple» (Inferencia).
  - Hoja sin cotas, en vectorial o .idw → «No aplica».
  - Si no → «Hallazgo».
- **B-05 `v_simbolo_proyeccion`:**
  - Un símbolo de primer ángulo de origen vector, detector o imagen que esté **lejos del cajetín** (fuera de la zona del cajetín ampliada un 5 %) no se toma como símbolo.
  - Primer ángulo → «Hallazgo» **Alta**.
  - Símbolo hallado → «Cumple».
  - Sin símbolo → «Hallazgo»: certeza del parámetro (Histórico: Inferencia), o Observable si es vectorial y no hubo figura dudosa, o Inferencia.
- **B-06 `v_tamano_declarado`:** casilla «tamano» con valor → «Cumple»; si no → «Hallazgo».
- **B-07 `v_tabla_revisiones`:**
  - Sin tabla → «Hallazgo»; menciona la casilla REV. si existe.
  - Columnas requeridas: Rev.{revision}, fecha, descripción, dib./ver.{dibujado, disenado, verificado}, pres./aprob.{aprobado, revisado, presentado}.
  - Falta alguna y en OCR hay columnas sin título → «No verificable».
  - Falta alguna → «Hallazgo» **Baja**.
- **B-08 `v_sello`:**
  - Recuadro del sello: renglones con `LICENCIA N`, `LIC. N`, `IDONEIDAD`, `JUNTA TECNICA`, `J.T.I.A.`, `LEY 15` o `LICENSE N`.
  - Rótulo de firma: «FIRMA» o «SIGNATURE» con similitud ≥ 0.65 (difflib), a ≤ 0.08 bajo la licencia.
  - Tinta en el espacio de la firma: densidad > **0.004**, con un espacio de al menos 0.004 de alto. En escaneos, «sin tinta» pasa a «no medible».
  - Marca «SIN FIRMA», «NO FIRMADO», «UNSIGNED» o «NOT SIGNED», o espacio vacío → «Hallazgo». Observable solo si la marca es texto de una hoja vectorial; si no, Inferencia. Origen «Visión» si solo se midió la tinta.
  - Firmado → «Cumple» (Inferencia, Visión).
  - Si no se puede medir → «No verificable».
  - Sin recuadro: marca SIN FIRMA → «Hallazgo» (Inferencia); sello estampado (visión) a ≤ 0.06 del rótulo → «Cumple» (Inferencia, Visión); si no → «No verificable».
  - «SOLO REFERENCIA» o «FOR REFERENCE ONLY» se agrega como copia de consulta.
- **B-09 `v_plano_modelo`:** ver §2.
- **B-10 `v_fechas`:**
  - Usa `verificacion.revisar_fechas` (§4).
  - El hallazgo toma la prioridad del problema más grave (Alta < Media < Baja). Es Observable si la hoja es vectorial y ningún problema es «Baja»; si no, Inferencia.
  - Sin fechas → «No verificable».
  - Problemas solo «No verificable» → «No verificable».
  - Si no → «Cumple» (Inferencia si hubo lecturas «Con dudas»).
- **B-11 `v_coherencia_cajetin`:**
  - Usa `revisar_cajetin(ctx, hoja)` **sin patrón** (no revisa la estructura A-03) y `revisar_tolerancia`.
  - Prioridad y certeza igual que en B-10.
  - Sin datos → «No verificable».
  - «Cumple» es Inferencia si hay dudas o la hoja es OCR.

##### C. Vistas y cortes

- **C-01 `v_disposicion_vistas`:** siempre «No verificable». Informa cuántas vistas hay y si se detectó el símbolo.
- **C-02 / C-03 / K-05 `v_vistas_suficientes`:**
  - OCR sin vistas → «No verificable».
  - Sin vistas → «Hallazgo» **Alta**.
  - Una vista → «No verificable» (Inferencia).
  - Dos o más → «No verificable».
- **C-04 `v_titulos_vista`:**
  - Escala «(ilegible)» → «No verificable».
  - «Hallazgo» si hay vistas sin título, sin escala (la busca hasta 5 renglones bajo el título, alineada a ≤ 3 alturas) o sin subrayar.
  - Subrayado en vectorial: recta horizontal (|Δy| ≤ 0.0005) dentro de la etiqueta (margen 0.15·alto + 0.002) que empieza a ≤ 15 % del ancho y mide entre 0.4 y 1.4 veces el ancho.
  - Dos vistas con el mismo título e identificador → «Hallazgo».
  - Sin vistas → «No aplica».
- **C-05 `v_cortes`:**
  - Letras de corte: anotaciones `linea_corte` del .idw o, sin .idw, letras sueltas (1–2 mayúsculas aisladas) que se repiten ≥ 2 veces.
  - Se excluyen las letras de detalle y las de secciones llamadas desde otro plano (la referencia de la vista ≠ el número actual).
  - Hallazgos:
    - sección sin línea de corte (Observable con .idw, si no Inferencia);
    - línea de corte sin sección (Inferencia);
    - letra repetida en lugares distintos (centros separados ≥ 0.01);
    - nota «VER SECCIÓN X» sin la sección en la hoja y sin indicar otro plano (Inferencia; solo vectorial o .idw).
  - En OCR → «No verificable».
- **C-06 `v_detalles`:**
  - Hallazgos: detalle sin contorno con su letra (Inferencia; en OCR «No verificable»), detalle sin escala, letra repetida, nota que remite a un detalle ausente.
  - Sin detalles → «No aplica».
- **C-07 `v_isometrico`:**
  - Escala ilegible, o sin texto en OCR → «No verificable».
  - «Isométrico(s) con escala» → «Hallazgo» Observable, **neutralizado por `PRACTICAS_MODELO`**.
  - Sin leyenda «Sin escala» → «Hallazgo» (Inferencia). No se neutraliza.
- **C-08 `v_no_verificable`:** «No verificable», con la lista de vistas (hasta 10).
- **C-09 `v_hojalateria`:**
  - Sin `SHEET METAL`, `HOJALATER…`, `LAMINA DOBLADA`, `BENT PLATE` ni `BEND LINE` → «No aplica».
  - Con `FLAT PATTERN`, `DESARROLLO` o `DEVELOPED VIEW` → «Cumple».
  - Si no → «Hallazgo» (Inferencia).

##### D. Escalas

- **D-01 `v_escalas`:**
  - Se excluyen isométricos, explosiones y vistas sin escala.
  - Pertenencia a la lista: |e − v| ≤ **0.4 %**·max(e, 0.01).
  - Plano en pulgadas con lista de conflicto (perfil Guía) → «No aplica».
  - Escala fuera de lista → «Hallazgo» Observable.
  - Escala en la lista de conflicto → «Hallazgo» (Inferencia, C-04).
- **D-02 / D-05:** «No verificable», con las escalas usadas.
- **D-03 `v_escalas_pulgadas`:**
  - Solo si la hoja está en «in»; si no → «No aplica».
  - Escalas fuera de `ESCALAS_PULGADAS` → «Hallazgo» (Inferencia) «Escalas que no son de ingeniero mecánico», **siempre neutralizado**.
  - Sin vistas con escala no devuelve nada (`None`).
- **D-04 `v_escala_declarada`:**
  - Escala real ≠ declarada (> 0.4 %) → «Hallazgo» **Alta**.
  - Título sin escala → «Hallazgo».
  - Cajetín numérico con varias escalas en las vistas → «Hallazgo» **Baja**.
  - Cajetín ≠ escala de la vista única → «Hallazgo» Media.
  - Casilla en blanco (vectorial) con varias escalas → «Hallazgo» **Baja** («Indicada»).
- **D-06:** Guarda, sin resultado.

##### E. Cotas y unidades

- **Origen de las unidades (`unidades.unidades_y_origen`).** Se toma la primera fuente que da resultado:
  1. «nota de unidades»;
  2. «escala gráfica»;
  3. «unidad de las cotas»;
  4. «magnitud de las cotas (valores de 1000 o más…)»;
  5. «evidencia del texto: roscas y medidas con unidad» (no se usa en .idw).
  - En .idw también puede salir de la «geometría de las cotas» (`cotas.medir`).
  - Certeza: Observable si sale de la nota o del .idw; si no, Inferencia.
  - `unidades_poco_apoyadas`: en OCR, con origen «unidad de las cotas», hace falta al menos una cota con la unidad escrita o ≥ 2 fracciones de pulgada.
- **E-01 / I-02 `v_nota_unidades`:**
  - En hojas L → «No aplica».
  - Busca `ALL DIMENSIONS ARE IN …`, `DIMENSIONS IN INCHES|MILLIMET…`, `(TODAS LAS) MEDIDAS|DIMENSIONES|COTAS (ESTAN) EN MILIMETROS|PULGADAS|METROS`, `NOTA_MM` o `NOTA_PULGADAS`.
  - Sin cotas → «No aplica» (vectorial) o «No verificable» (OCR).
  - Si no → «Hallazgo».
- **E-02 `v_sistema_unidades`:**
  - mm → «Cumple».
  - Pulgadas con poco apoyo → «No verificable».
  - Pulgadas → «Hallazgo» «Plano en pulgadas…» (Inferencia), **siempre neutralizado en 2.7.4**.
- **E-03 `v_unidades_mixtas`:** nunca da «Hallazgo». Da «Cumple» (enumera las cotas escritas con la otra unidad) o «No verificable».
- **E-04 `v_formato_mm`:**
  - Solo hojas en mm; se excluyen las cotas de nivel.
  - Errores: `^\.\d+$` (falta el cero); coma decimal; `\d+\.0+` (entero con decimales); `\d+\.\d*[1-9]0+` sin tolerancia (ceros a la derecha).
  - Las cotas límite se omiten.
- **E-05 `v_formato_pulgadas`:** «Hallazgo» si un valor, una tolerancia de cota o el bloque de tolerancias (`±0.xx`) lleva `0.xx`.
- **E-06 `v_fracciones`:**
  - Cuenta como fracción de pulgada la que tiene denominador 2, 4, 8, 16, 32, 64 o 128. Se excluyen notas de agujero y roscas.
  - Con fracciones → «Hallazgo» Observable.
  - Histórico con tolerancia de fracciones declarada → «Cumple» (Inferencia).
- **E-07 `v_cotas_duplicadas`:** siempre «No verificable». Lista los valores repetidos (prefijo y valor) de cotas lineales, de diámetro y de radio; en ese caso la certeza es Inferencia.
- **E-08 `v_cotas_referencia`:** cotas con «REF» → «Hallazgo».
- **E-09 / E-10:** «No verificable», con el número de cotas.
- **E-12 `v_simbolo_diametro`:**
  - «Hallazgo» si una cota de diámetro no lleva Ø, ⌀ ni ∅ (salvo roscas UNC, UNF, NPT, BSP, M\d…), o si tiene «DIA»/«DIAM» sin el símbolo.
  - Sin cotas de diámetro → «No aplica».
- **E-13 `v_angulos`:** cota angular (que no sea de arco ⌒/^) sin «°» → «Hallazgo».
- **E-14 `v_cotas_escala`:**
  - Solo .idw; si no → «No verificable».
  - Mismatch → «Hallazgo» (Inferencia). Umbral en §4.
  - Sin cotas medibles → «No aplica».
- **E-15 `v_medidas_generales`:** ensamble sin cotas (vectorial o .idw) → «Hallazgo» (Inferencia); si no → «No verificable».
- **E-16 `v_estilo_unidades`:** siempre «No verificable» («El estilo de Inventor no se lee del archivo en esta versión»).
- **E-17 `v_espesores_lista`:** ver §3.

##### F. Tolerancias

- **F-01 `v_tolerancia_cotas`:**
  - No necesitan tolerancia: cotas de referencia, de nivel, roscas y notas de agujero.
  - Tolerancia propia: `tol_sup`, límites, ajuste, o las palabras MAX, MIN, MAXIMO o MINIMO.
  - Con tolerancia general declarada → «Cumple» (Observable si hay bloque; Inferencia si sale de la frase).
  - Sin general y con cotas sin tolerancia → «Hallazgo» **Alta**.
- **F-02 `v_sistema_tolerancias`:**
  - ISO 2768 y ASME Y14.5 a la vez → «Hallazgo» (Inferencia, C-05).
  - Marcos GD&T sin norma declarada → «Hallazgo» Media (Inferencia si los ubicó el detector). Cuentan los marcos o los caracteres ⌖⏥⌭↗⌰◎⌯∠⊥∥. Se excluyen los del detector que parecen globos partidos `\d{1,3}[A-Z]{0,2}/[A-Z]{1,2}-\d{3,5}` o coinciden con un globo.
- **F-03 `v_declaracion_asme`:**
  - Patrón `ASME\s*Y\s*14\.5\s*(M)?\s*[-–]?\s*((?:19|20)\d\d)?`.
  - En hojas L, o sin cotas → «No aplica».
  - Sin mención → «Hallazgo», **neutralizado**.
  - Sin edición → «Hallazgo» **Baja**. No se neutraliza.
  - Edición ≠ 2018 → «Cumple» (Inferencia).
- **F-04 / F-05 `v_formato_tolerancias`:**
  - **mm (§5.3.1):** la desviación nula con signo (`[+-]0(.0+)?`) está mal; dos desviaciones no nulas con distintos decimales, mal.
  - **in (§5.3.2):** las desviaciones no nulas llevan los decimales de la cota; la nula se escribe con signo y n decimales, n = máx. de decimales.
  - Cotas límite con decimales distintos → mal.
  - Sin tolerancias → «No aplica».
- **F-06 `v_recubrimiento`:**
  - Sin `PINTURA` → «No aplica».
  - BEFORE, AFTER, ANTES o DESPUES a ≤ 40 caracteres de COAT, PLAT, PAINT, PINTUR, RECUBR o METALLIZ → «Cumple» (Inferencia).
  - Si no → «Hallazgo» (Inferencia).
- **F-07:** Guarda.
- **F-08 `v_ajustes_iso286`:** ver §3.

##### G. Soldadura (`v_soldadura`)

- Sin símbolos y sin `WELD…|SOLDAD…|SOLDAR` → «No aplica».
- **G-02** (`AWS\s*D\s*[1IL]\s*\.\s*[1IL]`, tolera las confusiones 1/I/l): sin cita → «Hallazgo». Inferencia si los símbolos son del detector o la hoja es OCR; si no, Observable.
- **G-03** (E70xx/E60xx, ELECTRODES, LOW HYDROGEN, BAJO HIDROGENO, ARCO ELECTRICO, GMAW, SMAW, FCAW, GTAW, SAW): sin coincidencia → «Hallazgo» (Inferencia).
- Si no hay símbolos y solo hay texto → «No verificable».
- **G-04:** «No verificable», con la lista de símbolos.
- **G-01:** «Cumple» (Inferencia). **Nunca da «Hallazgo».**

##### H. Lista de partes

- **H-01 / K-03 `v_lista_partes`:**
  - Con lista → «Cumple».
  - ≥ 80 % de globos con plano de referencia → «No verificable» (Inferencia).
  - Renglón que remite a otro plano (`REMITE_LISTA` + plano o ≥ 3 dígitos) → «No verificable».
  - Si no → «Hallazgo».
- **H-02 `v_encabezados_lista`:**
  - Columnas requeridas: item, cantidad, parte, descripcion.
  - El título tiene que decir `LISTA(DO) DE PARTES` o `PARTS LIST`; en el histórico no se exige.
  - En OCR con columnas sin título → «No verificable».
- **H-03 `v_descripcion_material`:**
  - Cada fila (sin ítem ni cantidad) tiene que cumplir la expresión `MATERIAL`, que incluye entre otras:
    - normas: ASTM, AISI, SAE, UNS, ASME, ANSI, ISO, DIN, JIS, AS/BS/EN/CSA/API/MSS/AWWA/IEC/NEMA + número;
    - materiales: acero, steel, inox, bronce, nylon, EPDM, PTFE, HDPE, UHMW…;
    - remisiones: SEE DRAWING, VER PLANO;
    - EXISTENTE, COMERCIAL, INVENTARIO, CATÁLOGO, MODEL(O), P/N, PART NO.
  - Filas que no cumplen → «Hallazgo» (Inferencia).
- **H-04 `v_referencia_partes`:** «Cumple» si ≥ 1 fila remite a un plano (o tiene `\d{3,5}-\d{1,4}`); si no, «No verificable». Nunca «Hallazgo».
- **H-05:** «No verificable».
- **H-06 `v_partes_existentes`:** «Cumple» o «No aplica» (Inferencia). Nunca «Hallazgo».
- **H-07 `v_globos`:**
  - Ítems y números de globo se normalizan a A–Z0–9.
  - Globos sin número leído (detector) → «No verificable».
  - Hallazgos:
    - lista sin globos (Observable en vectorial);
    - ítems sin globo (Observable con .idw, si no Inferencia). En hojas P se excusan los ítems identificados por el título de su vista;
    - globos sin ítem (no cuentan los que remiten a otro plano).
  - En OCR → «No verificable».
- **H-08 `v_orden_items`:** filas con caja; la coordenada y tiene que decrecer. Si no → «Hallazgo» «numerada de arriba hacia abajo», **siempre neutralizado**.

##### I. Notas

- **I-01 `v_notas_numeradas`:**
  - Sin bloque → «Hallazgo» en hojas E/P/H; «No aplica» en las demás.
  - La numeración tiene que ser exactamente 1..n. Se informan repetidos, faltantes u orden.
  - Los subpuntos tienen que llevar el prefijo de su nota y ser 1..n.
- **I-03 `v_nota_aristas`:** busca DEBURR…, BREAK (ALL) SHARP EDGES/CORNERS, BISELAR, REDONDEAR TODAS LAS ARISTAS, ARISTAS, CANTOS VIVOS, REMOVE (ALL) BURRS o ELIMINAR REBABAS. Si no hay → «Hallazgo».
- **I-04 `v_verificacion_campo`:**
  - VERIFY/VERIFICAR…FIELD/CAMPO, IN (THE) FIELD, «MEDIDAS…VERIFICAD…ANTES», REVISADO EN CAMPO → «Cumple» (Inferencia).
  - Sin EXISTING/EXISTENTE → «No aplica».
  - Si no → «Hallazgo» (Inferencia).
- **I-05 / K-04 `v_notas_instalacion`:** cinco intentos sucesivos (todos «Cumple», Inferencia):
  1. Palabras de instalación u operación en las notas.
  2. `NOTA_OPERACION_O_ESPECIFICACION`.
  3. Bloque propio «PROCEDIMIENTO DE INSTALACIÓN/MONTAJE/OPERACIÓN».
  4. Notas con flecha en imperativo (`INSTRUCCION_MONTAJE`).
  5. La instrucción en el texto de la hoja.
  - Si ninguno → «Hallazgo» (Inferencia).
- **I-06 `v_abreviaturas`:**
  - Candidatas: `\b([A-Z]{1,6})\.` y los tokens fijos TYP, MIN, MAX, DIA, REF, NTS, THD, EQ y CL.
  - Exclusiones:
    - rótulo y encabezados de tablas, logotipos y sello;
    - «GRADE/TYPE X.»;
    - iniciales de nombre;
    - siglas al final de una oración en texto con minúsculas;
    - palabras de ≥ 3 letras que están en el diccionario;
    - las de 1 letra.
  - Tampoco se marcan:
    - el conjunto de la Guía, que salen del JSON: 430 formas;
    - las definidas por el propio plano (en los 600 caracteres tras «ABREVIATURAS/ABBREVIATIONS», o «X.: …» en las notas);
    - `UNIDADES_Y_DESIGNACIONES` (64 entradas).
  - **En un plano en inglés** (`ortografia.es_espanol` falso) se quitan además las `ABREVIATURAS_ASME` (84, Y14.38).
  - Resultado: «Hallazgo» (Inferencia), hasta 15 abreviaturas y 15 zonas.
- **I-07 `v_fuente_altura`:**
  - Se excluyen los textos de plantilla: cajetín, tabla de revisiones, sello, logotipos y lo que queda fuera del marco interior.
  - Fuente ≠ Calibri (solo vectorial; se excluyen «aigdt» y «gdt») → «Hallazgo» (Inferencia) «Fuentes distintas de…», **neutralizado**.
  - Altura × factor de copia < mínimo − 0.05 (es decir, < 1.45 mm) → «Hallazgo», o «No verificable» en OCR. No se neutraliza.

##### J. Pintura (`v_pintura`)

- **J-01:** con `PINTURA` → «Cumple» (Inferencia); sin ella → «Hallazgo» (Inferencia), **siempre neutralizado**.
- **J-02:**
  - Sin pintura → «No aplica».
  - Requisitos:
    - preparación: SSPC, BLAST, CHORRO, LIMPIEZA, SA 2 o CLEAN;
    - espesores (`espesor_de_recubrimiento`): DFT, MICRON, MICRAS o MICROMET; «n MIL(S)» que no sea norma «MIL-»; o ESPESOR/THICK en la misma oración, a ≤ 80 caracteres de un término de pintura;
    - colores: solo si hay `CAPA_DE_PINTURA`. Un recubrimiento metálico (galvanizado, metalizado, zincado…) no exige color.
  - Resultado: «Hallazgo» o «Cumple», ambos Inferencia.
- **J-03:** Guarda.

##### K. Hidráulica

- **K-01:** «No verificable».
- **K-02 / K-07 `v_hidraulica`:** buscan el parámetro `buscar`:
  - K-02: `ESQUEMA|SCHEMATIC|DIAGRAMA|DIAGRAM|CIRCUITO|CIRCUIT`;
  - K-07: `PSI|BAR|MPA|AJUSTE|SETTING|SIMILAR|EQUIVALENT`.
  - Con coincidencia → «Cumple»; sin ella → «Hallazgo» (ambos Inferencia).
- **K-03, K-04, K-05, K-06:** usan las funciones indicadas en la tabla.

##### L. Revisiones

- **L-01 `v_revisiones`:**
  - Revisión del nombre: `\s-\s*(\d{1,3}|[A-Z])\s*$` sobre el nombre base; si no, `extraccion.revision_en_nombre`.
  - Sin tabla → «No verificable».
  - Filas sin fecha o descripción → «Hallazgo».
  - Nombre ≠ última revisión (se ignoran ceros a la izquierda) → «Hallazgo».
  - Nombre con revisión y tabla vacía → «Hallazgo» (Inferencia).
  - Tabla vacía sin revisión en el nombre → «Cumple» (Inferencia, emisión inicial).
- **L-02 `v_revision_declarada`:**
  - Compara con `opciones["revision"]` del registro («Nuevo análisis»).
  - Sin declarar → «No verificable».
  - Difiere de la última fila de la tabla o del nombre → «Hallazgo».
- **L-03:** ver §6.

##### N. Calidad del texto

- **N-01 `v_ortografia`:** ver §7.
- **N-02 `v_texto_borrador`:**
  - Los 13 patrones del parámetro: PRELIMINAR(Y), BORRADOR, DRAFT, REVISAR, POR DEFINIR, TBD, XXX+, ???, PENDIENTE, NOT FOR CONSTRUCTION, NO PARA CONSTRUCCION, CHECK THIS, VERIFICAR ESTO.
  - Excepto el uso en prosa: tras un artículo; antes de una cifra («PENDIENTE 2 %»); «DRAFT ANGLE».
  - Hasta 10 hallazgos por hoja.
- **N-03 `v_fuera_hoja`:**
  - Solo .idw o PDF vectorial; si no → «No aplica».
  - Textos o vistas fuera del papel → «Hallazgo». No cuentan las marcas de ploteo (`MARCA_PLOTEO`).
- **N-04 `v_misma_persona`:**
  - Verificadores: «verificado» o, si falta, «revisado».
  - Compara nombres reducidos a A–Z; una firma (`cajetin.FIRMA`) no identifica a nadie.
  - Falta un nombre → «No verificable».
  - Coinciden → «Hallazgo».
- **N-05 `v_notas_contradictorias`:**
  - Bloques con el mismo título ≥ 2 veces → «Hallazgo».
  - Solo vectorial o .idw: pieza con un nombre en la lista y otro en el título de su vista → «Hallazgo» (Inferencia, **Baja**). Condiciones:
    - los dos nombres comparten una palabra (de ≥ 2 caracteres, fuera de `NO_ES_NOMBRE_DE_PIEZA`, 41 palabras);
    - ninguno contiene al otro;
    - el nombre del título no es el de otra fila.
  - **2.7.4: ya no opina del material de las notas.**

---


### 5.5 Plano modelo, ingeniería, verificación de cada dato, partes, juego, ortografía y estructura del hallazgo

#### `rvp\referencia.py`: plano modelo

**Constantes:**
- `PLANO_MODELO = "25119 - Yoke Panquiaco 2"`
- `FORMATO_MODELO = "Inventor 2025, cajetín «Canal de Panamá», hoja ANSI B"`

**Docstring:** el modelo aporta la forma de la hoja y del cajetín, no sus valores. Sus casillas de escala, fecha y verificado están en blanco (B-03 y D-04 lo siguen señalando). No tiene casilla de número de plano, así que el número no entra en la comparación (lo revisa A-03).

##### `ELEMENTOS_MODELO`: 17 elementos y cómo se detecta cada uno (`reglas_dm.elementos_del_modelo`)

| # | Clave | Nombre ES / EN | Ejemplo del modelo | Presente si… |
|---|---|---|---|---|
| 1 | titulo | Título del plano / Drawing title | 3 renglones (ver «Datos internos») | `datos_rotulo["titulo"].valor` |
| 2 | encabezado | Encabezado de la ACP en el cajetín | «AUTORIDAD DEL CANAL DE PANAMÁ / …» | algún renglón cumple `AUTORIDAD DEL CANAL DE PANAMA \| PANAMA CANAL AUTHORITY \| CANAL DE PANAMA` |
| 3 | dibujado | Casilla Dibujado | (nombre) | casilla con valor **o etiqueta** |
| 4 | disenado | Casilla Diseñado | (nombre) | ídem |
| 5 | verificado | Casilla Verificado | «Verificado» | ídem |
| 6 | escala | Casilla Escala | «Escala» | ídem |
| 7 | tolerancia | Tolerancia general en el cajetín | «Gen. ISO 2768: -mK» | `hoja.tolerancias["texto"]` |
| 8 | fecha | Casilla Fecha | «Fecha» | casilla con valor o etiqueta |
| 9 | hoja | Hoja «n de N» | «1 de 2» | valor cumple `\d+\s*(DE\|OF\|/)\s*\d+`; con casilla sin total el detalle dice «sin el total de hojas» |
| 10 | tamano | Casilla Tamaño | «Tamaño: B» | casilla con valor o etiqueta |
| 11 | revisado | Revisado (nombre y cargo) | (nombre) | ídem |
| 12 | presentado | Presentado (nombre y cargo) | (nombre) | ídem |
| 13 | aprobado | Aprobado (nombre y cargo) | (nombre) | ídem |
| 14 | tabla_revisiones | Tabla de revisiones (Rev., Fecha, Descripción, Dis./Ver., Pres./Aprob.) | «Rev. / Fecha · …» | `espacio_revisiones.estado` ∈ {tabla vacía, con revisiones} **y** columnas con `\bREV`, `FECHA\|DATE`, `DESCRIP`, `DIS\|DIB\|DRN\|DRAWN\|DESIGN\|VER\|CHK\|CHECK`, `PRES\|SUBM\|APROB\|APP\|APPR` |
| 15 | proyeccion | Símbolo de proyección en tercer ángulo | «en el cajetín» | algún símbolo de tipo «proyeccion» (no aplica el filtro de B-05) |
| 16 | notas | Bloque «Notas Generales» numerado | «Notas Generales 1 a 6» | algún bloque de notas con ítems |
| 17 | lista_partes | Lista de partes con ITEM, CANTIDAD, PARTE, MATERIAL y DESCRIPCIÓN (si la hoja la lleva) | «LISTA DE PARTES, 4 ítems» | **se omite si la hoja no tiene lista** (entonces son 16 elementos); si la tiene, sus claves deben incluir `COLUMNAS_LISTA_MODELO` = item, cantidad, parte, material, descripcion |

Observaciones:
- B-09 usa `datos_rotulo` directamente, sin el filtro de dato dudoso.
- Los rótulos se reconocen en español y en inglés (`extraccion.CAMPOS`).

##### Comparación de cada hoja (`v_plano_modelo`, una por hoja)

- **Todo presente:** «Cumple» (Inferencia), «Tiene los N elementos…».
- **Faltan elementos:** el texto dice «tiene X de N elementos; le falta: nombre ES (nombre EN): detalle».
  - **Perfil Guía** (`exigir=True`): «Hallazgo» (Inferencia, prioridad Baja) con recomendación y consecuencia.
  - **Perfil Histórico** (`exigir=False`): «No aplica» (Inferencia), «Plano histórico: no se le exige el formato…; como referencia, …».

##### `PRACTICAS_MODELO`: 9 entradas

`aceptar_practicas_del_modelo` pasa un «Hallazgo» del código indicado a «No aplica» si su evidencia contiene el texto indicado. La evidencia queda como «Práctica del plano modelo 25119…: {motivo}. Lo observado: …», la recomendación se vacía y se cuentan los cambios. Se llama en `motor.ejecutar` para **todos los perfiles**, antes de bajar la certeza en escaneos.

| Código | Texto buscado en la evidencia | Motivo | Efecto real |
|---|---|---|---|
| E-02 | «Plano en pulgadas» | las pulgadas se aceptan, como en el plano modelo | E-02 ya no da hallazgos |
| D-03 | «Escalas que no son de ingeniero mecánico» | el modelo usa 1:2, 1:10, 1:12, 1:14, 1:18 y 1/8 | D-03 ya no da hallazgos |
| I-07 | «Fuentes distintas de» | el modelo usa Calibri, Tahoma e ISOCPEUR | queda solo el hallazgo de altura |
| B-02 | «El marco no tiene cuadrícula de zonas» | el modelo no lleva cuadrícula | B-02 ya no da hallazgos |
| H-08 | «numerada de arriba hacia abajo» | el modelo numera de arriba hacia abajo | H-08 ya no da hallazgos |
| C-07 | «Isométrico(s) con escala» | la vista 3D del modelo lleva escala | queda «sin la leyenda Sin escala» |
| F-03 | «El plano no declara la norma de acotación» | el modelo no declara la edición de ASME Y14.5 | queda «sin edición» (Baja) |
| J-01 | «El ensamble no incluye el procedimiento de preparación» | el modelo no lleva notas de pintura | J-01 ya no da hallazgos |
| B-01 | «la Guía indica» | el tamaño de hoja no es un error: el modelo es ANSI B y la Guía deja el formato pendiente (C-01) | quedan «Tamaño no estándar» y la copia «no está en la lista de la Guía» |

##### Otras funciones del módulo

- `informacion_general()`: resumen bilingüe en cuatro grupos (Plano/Drawing, Responsables, Contenido, Revisión). Incluye la fila «Frente al plano modelo 25119…» con la evidencia de B-09.
- `INGLES`: tabla de traducciones de los nombres de dato.
- `RESPONSABLES`: 6 roles.
- `NORMAS` y `PESO`: expresiones para citar normas y pesos.
- El sello y si está firmado salen de lo guardado (2.7.4) o de la evidencia de B-08.

---

#### `rvp\ingenieria.py`, F-08 y E-17

##### Tabla ISO 286-1 (`RANGOS_MM`, `GRADOS_IT`)

Valores en µm. Grados IT5 a IT16 (12 grados), 21 rangos hasta 3150 mm. La regla es «hasta el tope inclusive»: `grado_it` toma el primer rango con nominal ≤ tope y exige 0 < nominal ≤ 3150.

| Rango (mm) | IT5 | IT6 | IT7 | IT8 | IT9 | IT10 | IT11 | IT12 | IT13 | IT14 | IT15 | IT16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ≤3 | 4 | 6 | 10 | 14 | 25 | 40 | 60 | 100 | 140 | 250 | 400 | 600 |
| >3–6 | 5 | 8 | 12 | 18 | 30 | 48 | 75 | 120 | 180 | 300 | 480 | 750 |
| >6–10 | 6 | 9 | 15 | 22 | 36 | 58 | 90 | 150 | 220 | 360 | 580 | 900 |
| >10–18 | 8 | 11 | 18 | 27 | 43 | 70 | 110 | 180 | 270 | 430 | 700 | 1100 |
| >18–30 | 9 | 13 | 21 | 33 | 52 | 84 | 130 | 210 | 330 | 520 | 840 | 1300 |
| >30–50 | 11 | 16 | 25 | 39 | 62 | 100 | 160 | 250 | 390 | 620 | 1000 | 1600 |
| >50–80 | 13 | 19 | 30 | 46 | 74 | 120 | 190 | 300 | 460 | 740 | 1200 | 1900 |
| >80–120 | 15 | 22 | 35 | 54 | 87 | 140 | 220 | 350 | 540 | 870 | 1400 | 2200 |
| >120–180 | 18 | 25 | 40 | 63 | 100 | 160 | 250 | 400 | 630 | 1000 | 1600 | 2500 |
| >180–250 | 20 | 29 | 46 | 72 | 115 | 185 | 290 | 460 | 720 | 1150 | 1850 | 2900 |
| >250–315 | 23 | 32 | 52 | 81 | 130 | 210 | 320 | 520 | 810 | 1300 | 2100 | 3200 |
| >315–400 | 25 | 36 | 57 | 89 | 140 | 230 | 360 | 570 | 890 | 1400 | 2300 | 3600 |
| >400–500 | 27 | 40 | 63 | 97 | 155 | 250 | 400 | 630 | 970 | 1550 | 2500 | 4000 |
| >500–630 | 32 | 44 | 70 | 110 | 175 | 280 | 440 | 700 | 1100 | 1750 | 2800 | 4400 |
| >630–800 | 36 | 50 | 80 | 125 | 200 | 320 | 500 | 800 | 1250 | 2000 | 3200 | 5000 |
| >800–1000 | 40 | 56 | 90 | 140 | 230 | 360 | 560 | 900 | 1400 | 2300 | 3600 | 5600 |
| >1000–1250 | 47 | 66 | 105 | 165 | 260 | 420 | 660 | 1050 | 1650 | 2600 | 4200 | 6600 |
| >1250–1600 | 55 | 78 | 125 | 195 | 310 | 500 | 780 | 1250 | 1950 | 3100 | 5000 | 7800 |
| >1600–2000 | 65 | 92 | 150 | 230 | 370 | 600 | 920 | 1500 | 2300 | 3700 | 6000 | 9200 |
| >2000–2500 | 78 | 110 | 175 | 280 | 440 | 700 | 1100 | 1750 | 2800 | 4400 | 7000 | 11000 |
| >2500–3150 | 96 | 135 | 210 | 330 | 540 | 860 | 1350 | 2100 | 3300 | 5400 | 8600 | 13500 |

**Desviaciones (`desviaciones_iso286`).**
- Clase: `CLASE = ^(H|h|JS|js)(\d{1,2})$`. Distingue mayúsculas: «Js» no vale.
- **H:** superior +IT, inferior 0.
- **h:** superior 0, inferior −IT.
- **JS / js:** ±IT/2.
- Devuelve `None` (sin comprobar) para otras letras, para grados fuera de 5–16 y para tamaños fuera de 0–3150 mm.
- `MM_POR_PULGADA = 25.4`.

**Utilidades.**
- `numero()`: entiende «3», «.50», «1/4», «1 3/4» y «12,7».
- `decimales()`: cuenta los decimales escritos.
- `desviacion_escrita()`: «+.01» → 0.01; «-.00» → −0.0; acepta «±»; cambia «−» por «-».

##### Algoritmo de F-08 (`reglas_dm.v_ajustes_iso286`)

1. Toma las cotas de `hoja.cotas` con `ajuste` y que no están fuera del papel. Si no hay → «No aplica».
   - `cotas.AJUSTE` reconoce letras de agujero y de eje y pares «H7/g6».
2. Unidad = la de la cota o la de la hoja. Nominal = `numero(valor)`; si está en pulgadas, × 25.4.
3. Si la clase tiene «/» (ajuste de par) o la unidad no es in/mm → «sin comprobar».
4. Calcula `(sup, inf, IT)`. En pulgadas, las desviaciones esperadas se dividen entre 25.4.
5. Lee las desviaciones escritas (`tol_sup`/`tol_inf`; «±x» → ±x).
   - Si no hay ninguna escrita, se acepta: «la clase define las desviaciones».
6. **Margen = 0.5 × 10^−(máximo de decimales escritos en tol_sup y tol_inf) + 1e‑9.** Es decir, se compara a la precisión escrita (2 decimales → ±0.005).
7. Hay error si |escrita − esperada| > margen en cualquiera de las dos desviaciones → «Hallazgo» **Observable**, prioridad Media. Texto: ««txt»: H11 para X in (Y mm) es +a/−b in (ITn = m µm)».
8. Si todo concuerda → «Cumple», con la lista de las que no se comprobaron. Si solo hubo clases no comprobables → «No verificable».

Ejemplo del docstring: «⌀8.68 H11 (+.01/-.00)». 8.68 in = 220.5 mm → IT11 = 290 µm = .0114 in. Con dos decimales se acepta.

##### E-17 (`reglas_dm.v_espesores_lista`; `ingenieria.espesor`)

- **Expresión `ESPESOR`** (sin distinguir mayúsculas):
  - palabra clave `PLANCHA(S)|PLACA(S)|PL.|PLATE(S)|LAMINA(S)|LÁMINAS|SHEET|CHAPA`;
  - luego «DE»/«OF» opcional;
  - luego un número: mixto «1 1/2», fracción, decimal o entero;
  - luego una marca opcional `"`, `”`, `''`, `IN`, `PULG…` o `MM`.
  - Unidad: «mm» si la marca es MM; «in» con cualquier otra marca; «» sin marca.
- **Filas:** las de todas las listas de partes del documento, sin repetir por (ítem, parte/descripción normalizada). Se busca el espesor en descripción, parte y material.
- **Vista de la pieza:** la que tiene en su etiqueta el nombre de la parte normalizado, de **≥ 4 caracteres**.
  - Sin vista → la parte queda en la lista «sin vista»; no es hallazgo.
- **Comparación:** en cada hoja donde está la vista, en la unidad de esa hoja (convierte in↔mm si difieren).
  - Tolerancia: **±0.0051 in**, **±0.15 mm**, o **±1 %** si no hay unidad.
  - (a) Una cota de tipo «cota» o «cota_lineal» igual al espesor; o
  - (b) un par de cotas de diámetro con |(|a − b|/2) − espesor| ≤ tolerancia. Primero se prueban los diámetros sin ajuste.
- **Resultados:**
  - Sin coincidencia → «Hallazgo» (Inferencia, Media) en la hoja de la primera vista, con la caja de su etiqueta.
  - Sin listas de partes → «No aplica», hoja 0.
  - Sin espesores con vista → «No aplica», hoja 0.
  - Si todo coincide → «Cumple», hoja 0.
- E-17 no pasa por `aplica()`, así que se evalúa en cualquier tipo de hoja.

---

#### `rvp\verificacion.py`: verificación de cada dato

**Estados** (`ESTADOS`, del más grave al más leve): «Revisar», «Con dudas», «Sin dato», «Correcto». Cada dato toma el peor estado de sus comprobaciones.
- Correcto: se leyó y pasa las comprobaciones.
- Revisar: tiene un problema de formato, fecha, coherencia o dibujo.
- Con dudas: viene del OCR y la lectura no es segura.
- Sin dato: vacío o no encontrado.
- Las cotas tienen además un quinto estado, «Sin comprobaciones».

**Fila:** `{grupo, dato, valor, lectura, estado, comprobaciones[{texto, estado}], caja, codigos}`.

**`de_hoja`** devuelve `{"datos": cajetín + tabla de revisiones + fechas + tolerancia, "cotas": […], "orden_fechas"}`. Se guarda con el análisis.

##### Campos del cajetín (`revisar_cajetin`)

- `ORDEN_CAMPOS` tiene 14 campos: numero_plano, titulo, proyecto, escala, fecha, hoja, tamano, revision, dibujado, disenado, verificado, revisado, presentado, aprobado.
  - La fecha se trata aparte (§ Fechas).
  - `SIEMPRE` = 7 campos que se listan aunque falten: numero_plano, titulo, escala, fecha, hoja, dibujado, aprobado.
- Un dato dudoso (`reglas_dm.motivo_dato_dudoso`) queda «Con dudas» y no se compara.

Comprobaciones por campo:
- **numero_plano:**
  - patrón de A-03 (solo con el parámetro);
  - archivo de una hoja: el número debe estar en el nombre;
  - con `GUIA_NUMERO` y hoja «n de N»: consecutivo = n. Si no, «Revisar» y problema **Baja** para B-11;
  - raíz distinta entre hojas del mismo archivo → «Revisar».
- **titulo:**
  - número de líneas;
  - en OCR, `ortografia.calidad` < 0.5 × (palabras de ≥ 3 letras) → «Con dudas».
- **escala:**
  - numérica (`escala_numerica`: «1:20», «2:1», «1/2», pies y pulgadas «3/4"=1'-0"» y «1/2"=1"»);
  - o texto reconocido (`ESCALA_TEXTO`: INDICADA, SE INDICA, COMO SE MUESTRA, VARIAS, AS SHOWN, AS NOTED, AS INDICATED, SIN ESCALA, S/E, NTS, NOT TO SCALE, NONE, FULL SIZE, HALF, N/A, NO APLICA, NOT APPLICABLE);
  - si no → «Revisar» y problema **Baja**;
  - numérica con más de una escala en las vistas → «Revisar» (D-04);
  - numérica ≠ la escala de la vista única (> 0.4 %) → «Revisar».
- **hoja:** sin «n de N» → «Revisar»; 0 < n ≤ N; si el total ≠ número de hojas del archivo → «Revisar» (A-04).
- **tamano:**
  - formato desconocido → «Con dudas»;
  - coincide con la medida, o es copia a escala → «Correcto»;
  - si no → «Revisar» y problema **Media**. Se marca «copia reducida» si los dos lados son > 6 mm menores.
- **revision:**
  - tomada de la tabla → «Correcto»;
  - igual a la última de la tabla → «Correcto»;
  - igual salvo una confusión típica del OCR (I/L→1, O→0, S→5) → «Con dudas»;
  - distinta → «Revisar» y problema **Media**;
  - revisión del nombre del archivo → «Correcto» o «Revisar».
  - Sin revisión: `_revision_sin_casilla`: «con revisiones» → «Con dudas»; tabla vacía → «Correcto»; casilla vacía o nada → «Sin dato»; revisión en el nombre → «Revisar».
- **personas:**
  - firma manuscrita → «Correcto»;
  - `NO_ES_NOMBRE` (ING, ARQ, LIC, DR…, DE, DEL…) → «Con dudas»;
  - en OCR, `nombre_plausible` falso → «Con dudas». Plausible = solo letras, espacios, «.», «,» y «-»; al menos una palabra de ≥ 3 letras; ≥ 2 palabras o una de ≥ 5; todas de ≥ 2 letras o en mayúscula.
- **proyecto:** «leído».
- Si la misma persona dibujó y verificó, las filas Dibujado y Verificado pasan a «Revisar» (N-04).
- Algunas comprobaciones «Revisar» **no** crean problema para B-11 y solo marcan el dato: número fuera del nombre, raíz cambiante, escala vs. vistas, total de hojas, revisión del nombre.

##### Fechas (`revisar_fechas`, `fechas.py`)

**Orden día/mes:**
1. Por votos de fechas numéricas sin ambigüedad (día > 12).
2. Si no hay, «MDA» si hay rótulos en inglés (DRAWN…CHECKED o DATE:) sin FECHA.
3. Si no, «DMA» (costumbre en Panamá).

**Formatos que reconoce:**
- DD-MMM-AAAA en español o inglés, con ordinal;
- MMM DD, AAAA;
- numéricos DD/MM/AAAA, MM/DD/AAAA y AAAA-MM-DD;
- MMMM AAAA (precisión de mes).
- Corrige confusiones del OCR (O, D o Q→0; I, l, | o i→1; S→5; B→8; Z→2; «480»→AGO) solo si el resultado es una fecha real.

**Validez:**
- año entre **1900 y el año actual + 5**;
- mes 1–12;
- el día existe en el calendario;
- año de 2 cifras → 2000+n si n ≤ (año actual mod 100) + 1; si no, 1900+n.

**Problemas** (gravedad → prioridad del hallazgo de B-10):

| Problema | Gravedad |
|---|---|
| Fecha del cajetín no reconocida | Media |
| Fecha no real | **Alta** |
| Fecha posterior a hoy | Media |
| Fecha ambigua (día y mes ≤ 12 y distintos) | Baja |
| Revisión anterior a la fecha del cajetín | Baja |
| Revisión anterior a la revisión previa | Media |
| Formatos distintos en la hoja (`estilo`) | Baja |
| Fecha del cajetín no leída (OCR) | No verificable |

**Estados de la fila:**
- «Con dudas»: corregida por OCR, ambigua o año de 2 cifras.
- «Correcto»: sin día.
- Las revisiones se ordenan con `orden_revision`.

##### Tabla de revisiones (`revisar_espacio_revisiones`; estados de `revisiones.ubicar`)

| Estado de `revisiones.ubicar` | Estado de la fila |
|---|---|
| «con revisiones» | Correcto |
| «tabla vacía» | Correcto |
| «solo casilla» | Revisar (B-07) |
| «no encontrado» | Sin dato |

##### Tolerancia general (`revisar_tolerancia`)

- Clase ISO 2768: `^-?([FMCV])([HKL])?$`.
  - Sin clase leída → «Con dudas» en OCR o «Revisar» en vectorial.
  - Clase inválida → «Revisar» y problema **Media**.
- Bloque por decimales: tiene que estrecharse. Si una tolerancia con más decimales es más holgada que otra con menos → «Revisar» y problema **Media**.

##### Cotas (`revisar_cotas`, que llama a `cotas.revisar`)

Comprobaciones por cota y punto asociado:
- **Formato:** E-04 en mm (`.x`, `n.0`, ceros a la derecha); E-05 en pulgadas (`0.x`).
- **Tolerancia:** F-04/F-05. Decimales; signo de la nula; superior arriba (+) e inferior abajo (−); en cotas límite, el límite superior arriba y los mismos decimales.
- **Símbolo:** ⌀ (E-12); «R» en radios (ASME §4.5.3, sin código); grado (E-13).
- **Referencia:** «REF» → «Revisar» (E-08).
- **Dibujo:** coincide / distinta / no medible (E-14).
- **Lectura:** en OCR, «Con dudas» si se corrigió un símbolo o si el valor es un solo carácter.
- **Nivel:** «No verificable».
- Estado de la cota: el primero que aparezca de Revisar, Con dudas, Correcto; si ninguno, «Sin comprobaciones».

##### Umbral de E-14 (`cotas.medir`, solo .idw)

- **Cotas medibles:** lineales o de diámetro, numéricas, sin «°», dentro de la hoja y con **2 flechas**.
- **Longitud:** distancia entre flechas en mm. Se compara con las vistas a ≤ **50 mm** del punto medio (o la más cercana).
- **Valor dibujado** = largo / escala de la vista / (25.4 si es in).
- **Tolerancia = `precision(valor, den) + 0.002 × valor + 0.001`:**
  - `precision` = media unidad del último dígito escrito (0.5 × 10^−d). Si no hay decimales: 0.5.
  - Fracciones: 0.5 / max(denominador, denominador de la hoja, 16).
- **Unidad:** la del análisis; si no, la que explique más cotas. Sin unidad dada y < 50 % de aciertos → «no medible».
- **Resultado:** «coincide» o «distinta» (con `medido` y `diferencia`).

---

#### `rvp\partes.py`: inventario de partes por hoja

**Estados** (`ESTADOS`): «Leída», «Leída con dudas», «No encontrada», «No aplica». Describen la lectura, no el cumplimiento.

**Orígenes:**
- «Escrito en el plano» (pdf/dxf, vector, texto, celdas);
- «Extraído del CAD» (idw);
- «Inferido (OCR)», «Inferido (visión)» (detector/imagen), «Inferido (deducción)», «Inferido (forma de los trazos)».
- Un dato es OCR si **≥ 1/3** de sus textos son OCR.

**Las 13 partes (`NOMBRES`), en orden de inventario:**
1. marco
2. cajetín
3. revisiones
4. lista
5. tablas (solo si existen)
6. notas
7. tolerancias
8. vistas
9. cotas
10. globos
11. símbolos
12. unidades
13. orientación (solo hojas OCR)

| Parte | No encontrada / No aplica | Leída con dudas | Puntos asociados (`parte_de`) |
|---|---|---|---|
| Marco y zonas | sin marco ni rótulos | OCR con < 2 letras o < 2 números | B-02 |
| Cajetín | sin rótulo ni campos | OCR, o falta número o título, o hay etiqueta sin valor (`ESPERADOS_CAJETIN`: número, título, escala, fecha, hoja) | A-01, A-03, A-04, B-01, B-03, B-06, B-08, B-09, B-10, B-11, N-04 (11) |
| Tabla de revisiones | sin tabla | columnas sin título | B-07, L-01, L-02, L-03 (4) |
| Lista de partes | «No aplica» si el tipo no es E ni H; si no, «No encontrada» | fila sin ítem, sin cantidad o columna sin título | H-01, H-02, H-03, H-04, H-05, H-06, H-08 (7) |
| Otras tablas | solo se lista si existe | columna sin título | ninguno |
| Notas | sin bloque dentro de la hoja | número de nota deducido por el orden | A-02, A-05, F-03, I-01…I-07, J-01…J-03, K-01…K-07, N-01, N-02, N-03, N-05 e IA-01 (25; IA-01 por su letra inicial «I») |
| Tolerancia general | sin bloque | cita ISO 2768 sin clase | B-04, F-01…F-08 (8) |
| Vistas | ninguna | escala ilegible o deducida | C-01…C-09, D-01…D-06 (15) |
| Cotas | ninguna | OCR (siempre) | E-03…E-17 (15) |
| Globos | «No aplica» si el tipo no es E; si no, «No encontrada» | ubicados por el detector | H-07 |
| Símbolos | ninguno | detector, o proyección sin ángulo | B-05, G-01…G-05 (6) |
| Unidades | sin determinar | sin nota de unidades, escala gráfica ni geometría | E-01, E-02 |
| Orientación | — | el segundo puntaje es ≥ 0.8 × el primero | ninguno |

- Los M-xx no tienen parte (`parte_de` = None).
- La columna «puntos» muestra «código resultado», con el peor resultado por código (orden Hallazgo, No verificable, Cumple) y sin los «No aplica».
- Mapeo: `POR_CATEGORIA` por letra y `POR_CODIGO` con 11 excepciones.

---

#### Juego de planos (`juego.py`, M-01 a M-08) y comparación de revisiones (`comparar.py`, L-03)

**Cuándo se ejecuta.** Solo en `motor.ejecutar_juego`:
- requiere ≥ 2 planos analizados del mismo lote, con `modelo.json`;
- toma solo los criterios `juego_*` activos;
- cada plano es una «hoja» del juego, y el hallazgo lleva el campo `plano`.
- Los M-xx no se ejecutan en el análisis plano por plano. **No se aplica `aplica` (M-07 «E»).**

**Utilidades:**
- `NUMERO_PLANO`: `[A-Z]?\d{3,5}-\d{1,4}(?:-[A-Z]{1,2}-\d{1,4})?[A-Z]?`.
- `familia()`: el prefijo de la numeración y el largo del consecutivo. La familia del juego es la más común.

**Puntos:**
- **M-01 `m_lista_planos`:**
  - Tablas `lista_planos`; las de un mismo plano se unen.
  - Planos de la familia en la lista que no están en el juego → «Hallazgo» Observable.
  - Planos del juego que no están en la lista → «Hallazgo».
  - Título de la lista ≠ cajetín: las palabras de ≥ 3 letras de la descripción (sin AND, THE, CON, DEL) no están todas en el título → «Hallazgo» (Inferencia, **Baja**).
  - Sin discrepancias → «Cumple»; con discrepancias se agrega un resumen «No verificable».
  - Ningún plano tiene lista → «No verificable».
- **M-02 `m_materiales`:**
  - Reconoce designaciones ASTM, AISI, SAE, ASME, ANSI, JIS, DIN, ISO, MONEL y QQ; listas «B505/584»; `UNS` (con «N°4400» → N04400); `GRADE x`; `CLASS x`.
  - Pasa las designaciones a su forma canónica con `equivalencias_materiales.json`.
  - Compara el material de la lista de planos (columnas material, especificación, observaciones) con las notas de material del plano. Nota de material: «MATERIAL», o designación + palabra de material, o una subnota de una nota de materiales.
  - Faltan designaciones → **2 hallazgos**, uno en la lista y otro en el plano. Observable si difieren en **una unidad** en el número final («posible error de copia»); si no, Inferencia.
  - Sin nota de material → «No verificable».
- **M-03 `m_referencias`:**
  - Busca `REFERENCIA_PLANO` (SEE DRAWING/DWG, VER PLANO, DWG NO., DRAWING) en textos, filas, notas y rótulos de vista.
  - Referencia a un plano de la familia que no está en el juego → «Hallazgo». Inferencia si todas las lecturas son OCR; si no, Observable.
  - Referencia sin disciplina (`raíz-\d-\d`) → «Hallazgo» **Baja**.
  - Referencias externas → «No verificable».
  - Todas internas → «Cumple».
  - Ninguna → «No verificable».
- **M-04 `m_revisiones`:**
  - Revisión del nombre del archivo ≠ última de la tabla → «Hallazgo».
  - Planos con revisión en el nombre y tabla vacía → un «Hallazgo» (Inferencia).
  - Sin datos → «No verificable».
  - *La comparación con «la lista» que menciona la descripción no consta en el código.*
- **M-05 `m_cajetin`:**
  - Toma las palabras `[A-Z0-9]{3,}` de los dos primeros renglones del título.
  - Palabras comunes = las que están en **≥ 80 %** de los planos. Hace falta ≥ 3 planos con título.
  - Falta una palabra común → «Hallazgo» Observable.
  - *Fechas y firmantes (en la descripción) no se comparan: no consta en el código.*
- **M-06 `m_autoincremento`:**
  - En cualquier tabla, filas vecinas con material, especificación u observaciones.
  - Si los valores solo difieren en grupos de dígitos que suben exactamente +1 → «Hallazgo» (Inferencia).
  - Se excluyen los valores con SEE, VER, NOTE, NOTA, ASSEMBLY, ENSAMBLE, DRAWING, DWG, PLANO, HOJA, SHEET, WT, PESO o LB.
- **M-07 `m_partes`:**
  - Filas «SEE DRAWING/VER PLANO n» con n en el juego.
  - Se acepta si `muestra_item` lo confirma: hay una vista con la pieza en el título, o subítems «24A»… en la lista de ese plano.
  - Si no, palabras del nombre (≥ 3 letras, sin AND/THE) que no están en el título → «Hallazgo» (Inferencia, **Baja**).
- **M-08 `m_ortografia`:** el mismo par (palabra, sugerencia) de `ortografia.errores` en **≥ 2 planos** → un «Hallazgo» (Inferencia) por par. Se excluyen los nombres de personas de los cajetines.

**`recursos\equivalencias_materiales.json`** (estado «Candidata: pendiente de validación del senior»). 10 grupos:
1. AISI 4140 / SAE 4140 / UNS G41400
2. AISI 4137 / UNS G41370
3. AISI 1026 / SAE 1026 / UNS G10260
4. AISI 1018 / SAE 1018 / UNS G10180
5. AISI 1045 / SAE 1045 / UNS G10450
6. AISI 304 / UNS S30400
7. AISI 316 / UNS S31600
8. MONEL 400 / UNS N04400 / UNS N4400
9. C86100 / UNS C86100
10. ASTM A126 CLASS B / ASTM A126 B

**L-03 (`v_comparar_revision` → `comparar.hallazgos`):**
- **Revisión anterior:** `db.anterior` busca un análisis previo del mismo número de plano con otro archivo. Si no hay → un «No verificable» (hoja 0).
- **Comparación de imágenes (`diferencias`):**
  - Imagen reducida a lado máximo **2400 px**; tinta = gris < **160**.
  - Alineación por correlación de fase solo si el desplazamiento es < **5 %**.
  - Dilatación **3×3** (tolerancia de 1–2 px); el cambio se dilata **15×15**.
  - Área mínima de zona **0.00002** del área de la imagen; zonas ordenadas por área.
  - Imagen de comparación: lo quitado en rojo, lo agregado en azul, hasta 40 recuadros.
- **Comparación de textos:** `Counter` de los textos normalizados, nuevos frente a quitados.
- **Resultados:**
  - Hoja que no existía antes → «No verificable».
  - Sin cambios → «Cumple» Observable.
  - Cambios con filas de revisión nuevas → «Cumple» (Inferencia).
  - Cambios sin revisión nueva → «Hallazgo» Observable.
  - Además, hasta **8** «Zona modificada»: «Hallazgo», o «No verificable» si hay revisión nueva. Prioridad **Baja**, origen «Visión»; Observable si hay texto en la zona, si no Inferencia; zona «Comparación de revisiones».

---

#### `rvp\ortografia.py` (N-01 y M-08)

**Diccionarios** (`recursos\ortografia\`):

| Archivo | Tamaño | Palabras únicas | Con tilde |
|---|---|---|---|
| `en.txt.gz` | 242 822 bytes | 87 950 | 0 |
| `es.txt.gz` | 1 382 929 bytes | 587 208 | 0 |

- `diccionario()` = unión de los dos + `TECNICOS` = **670 792** palabras.
- `disponible()` comprueba solo que exista `en.txt.gz`.

**Listas técnicas:**
- `TECNICOS`: 146 términos, 145 únicos («typ» está repetido). Normas, marcas, abreviaturas y lugares.
- `TERMINOS_PLANO`: 66 términos de taller y de esclusas. Solo evitan que se marquen; no entran en `calidad()`.

**Regla de error (`errores` → `sugerencia`):**
- Se revisan palabras de **≥ 5 letras** que no terminan pegadas a un carácter alfanumérico.
- Se omiten si van **seguidas de «.»** (abreviaturas).
- Se omiten las que están en el diccionario, en `TERMINOS_PLANO` o en `TECNICOS` (sin tildes), las que no son alfabéticas y los plurales (+s, +es).
- Solo se marca si hay una palabra conocida (de ≥ 4 letras) a **una edición** de distancia: borrado, transposición, cambio o inserción, con el alfabeto a–z más «ñ».
- Entre las candidatas se prefiere la que conserva la primera letra, luego la última, luego la de menor diferencia de largo.

**Exclusiones en N-01 (`v_ortografia`):**
- nombres de personas: campos de persona del cajetín, responsables de revisiones, columnas de personas;
- nombres tras iniciales («A. APELLIDO») o tras un título (ING., ARQ., LIC., DR., SR., MR., ENG.…);
- textos de logotipos;
- zonas del sello (recuadro y sellos estampados).

**Resultados de N-01:**
- Hoja **OCR:** «No verificable», Baja, hasta 10 palabras («posibles errores de lectura»). Sin palabras → «Cumple» (Inferencia).
- Hoja **vectorial:** un «Hallazgo» por par único (palabra, sugerencia), hasta **15**, Inferencia, Baja.
- Además, `_ortografia_espanol` (2.7.4, solo vectorial):
  - **Tildes y eñes** (`tildes()`): solo si `es_espanol` es verdadero (más palabras de `PALABRAS_ES` (27) que de `PALABRAS_EN` (20)).
    - Fuentes: `TILDES` = **122** pares; palabras terminadas en -cion/-sion de ≥ 5 letras → «-ción/-sión»; «Tip.» → «Típ.».
    - No se revisan los nombres, las palabras que ya llevan tilde, ni las -sion en texto inglés o que están en el diccionario inglés sin palabras españolas («TENSION ROD»).
    - Resultado: «Hallazgo» **Observable**, Baja, hasta 12 palabras y 30 zonas. Conserva las mayúsculas («LAMINAS» → «LÁMINAS»).
  - **Nota sin espacio tras el número** (`^\s*\d{1,2}\.(?=[letras]{3})` dentro de un bloque de notas) → «Hallazgo» Baja.
  - **Palabra repetida** en notas (`\b(\w{2,})\s+\1\b`, sin distinguir mayúsculas) → «Hallazgo» Baja.
  - **Pieza con mayúsculas distintas** en la lista y en el título de su vista (parte antes de «:»; ninguno de los dos en mayúsculas completas) → «Hallazgo» Observable, Baja.

**`calidad()`:** puntaje para elegir entre dos lecturas OCR; no mide si el texto es correcto.

---

#### Objeto «Hallazgo» (`modelos.py`) y clasificación

**Campos del `@dataclass Hallazgo` (24):**
- criterio_codigo, categoria, criterio, prioridad, resultado;
- hoja (0 = documento completo);
- evidencia, ubicacion, caja, recomendacion;
- confianza (por defecto 80);
- origen (Regla | Visión | IA);
- validacion (por defecto «Pendiente»), comentario, id;
- certeza (por defecto «Observable»);
- fundamento (= fuente del punto), clasificacion, consecuencia, aprendizaje;
- nivel, plano (en juegos), zona, cajas (zonas precisas).

Al guardar, `motor` agrega `numero`. La base guarda además `validado_por` y `fecha_validacion` (columnas que exporta `reporte.py`).

**Vocabulario** (docstring de `modelos.py`):
- **Resultado:** Hallazgo | No verificable | No aplica | Cumple. **«Hallazgo» es el error.**
  - El filtro por defecto de `ui\hallazgos.py` es «Solo hallazgos (errores)».
  - Los demás filtros: «Hallazgos y no verificables», «Solo no verificables», «Cumple», «No aplica», «Todas las verificaciones».
  - Las imágenes anotadas del reporte marcan solo los «Hallazgo» no descartados.
- **Prioridad:**
  - Alta: puede afectar función, fabricación, montaje o seguridad.
  - Media: dificulta la interpretación.
  - Baja: presentación.
  - «La prioridad no demuestra que el hallazgo sea correcto.»
- **Certeza** (`reglas_dm`):
  - Observable: dato leído del plano.
  - Inferencia: conclusión que el senior debe confirmar.
  - No verificable: la aplicación no puede decidirlo.
- **Validación:** Pendiente | Confirmado | Descartado | **Requiere datos**.
  - «Requiere datos» lo pone el revisor. `datos.py` lo cuenta y `reporte.py` lo muestra («, requiere datos»).
  - `conteo()` solo excluye «Descartado».
- **Resumen (`resumen`):** «Con hallazgos de prioridad alta» / «Con hallazgos» / «Sin hallazgos detectados». Cuenta Alta, Media, Baja, No verificable y No aplica. «No es un dictamen de conformidad».
- **Equivalencias con la versión 1:** Crítico → Alta, Mayor → Media, Menor/Informativo → Baja; «No cumple» → Hallazgo.

**IA (`ia.py`):** resultados «Hallazgo» o «No verificable», origen «IA», certeza «Inferencia», confianza 0–100 (por defecto 50). Solo se ejecuta si IA-01 está activo, la configuración tiene `ia.activa` y la opción `usar_ia` está marcada; como máximo `max_hojas` hojas (10 por defecto).

---


### 5.6 Cambios por versión en las reglas y cotejo con la lista documental

#### Comentarios con versión y qué cambió

**Versión de la app:** `rvp\__init__.py`: `VERSION = "2.7.4"`.

**2.7.4** (decisiones del usuario del 2026-12-03 en `referencia.py`):
- **B-09:** pasa de «no se ha recibido la plantilla» (`dm_no_verificable`) a la comparación con el plano modelo 25119 (`lista_dm` y `MIGRACIONES`).
- **E-17** («cotas que concuerdan con la lista de partes») y **F-08** («la tolerancia escrita de un ajuste es la de su clase»). En `reglas_dm` están en la sección «cotas que concuerdan (ingeniería mecánica, 2.7.4)».
- **N-05:** «sin opinar del material de las notas (indicación del usuario)». El tipo pasa de `dm_notas_contradictorias` a `dm_notas_duplicadas`. El comentario en `v_notas_contradictorias` dice que las notas se revisan por escritura (N-01), presencia (E-01, I-01 a I-04, G-02) y repetición.
- **N-01:** `_ortografia_espanol`, «Errores de escritura que el diccionario no ve (2.7.4)».
- **`PRACTICAS_MODELO`:** «la lista de hallazgos muestra solo errores», con las citas del usuario: «básate como prioridad en el panquiaco» y «el tema de las pulgadas, que permita colocarlas sin verlo como algo malo».
- **Información general:** el sello se guarda en 2.7.4 (`referencia._sello`).
- **I-06 y `ABREVIATURAS_ASME`:** el código no tiene marca de versión. Solo dice «abreviaturas de ASME Y14.38 (planos en inglés): no son un error aunque no estén en la Tabla 5».

**2.3:** `MIGRACIONES` E-14 pasa de `dm_no_verificable` a la comparación con lo dibujado en el .idw. Según `LISTA_VERIFICACION_DM.md` y `CONFIGURACION.md`, en 2.3 entran también B-10 y B-11 («propuesto 2026-11-02, aplicación 2.3») y la verificación de cada dato (`verificacion.py`).

**Versión 2 en general:** `modelos.py` («Vocabulario de la versión 2») y `motor.py` («reanalice el plano con la versión 2»).

**Historial en `CONFIGURACION.md`** (llega hasta la 2.6):
- 2.0: lectura .idw.
- 2.1–2.2: 2026-10-30.
- 2.3 y 2.3.1: 2026-11-02.
- 2.4.0, 2.5.0 y 2.6.0: 2026-11-11.
- No menciona 2.7.x.

---

#### Cotejo con `LISTA_VERIFICACION_DM.md` (v0.1) y `CONFIGURACION.md`, y discrepancias

**Contenido de cada fuente:**
- El MD tiene **87 puntos** (A5, B11, C9, D6, E16, F7, G5, H8, I7, J3, K7, L3).
- El código agrega **16**: E-17, F-08, N-01 a N-05, M-01 a M-08 e IA-01. 87 + 16 = 103.

**Diferencias de contenido:**
- **B-09:** el MD dice «NO VERIFICABLE hasta recibir la plantilla» y `CONFIGURACION.md` §6 dice «Plantilla… no recibida». El código (2.7.4) compara con el plano modelo y lo clasifica HP.
- **L-02:** el MD lo compara con `INDICE.md`; el código, con la revisión declarada al registrar el plano.
- **L-01:** el código agrega la coincidencia con el nombre del archivo.
- **E-04:** el MD incluye «sin separadores de miles»; el código no lo revisa (en cambio revisa la coma decimal).
- **E-13:** el MD incluye «< 1° llevan 0°»; el código no lo revisa.
- **E-07 y F-01:** el MD tiene matices que la descripción del código no conserva. En F-01 el código sí excluye cotas de referencia, MAX/MIN y roscas.
- **Clasificaciones simplificadas en el código:**
  - B-01 RP/AX → RP; B-04 «AX (HP…)» → AX; E-01 NA/AX → NA; C-07 AX/RP → AX; I-06 AX/RP → AX;
  - H-08 «AX (preferencia)» → PP; K-01 «RP (HP)» → RP; G-02/G-04 con notas HP → AX;
  - J-01 «E (P si aplica)» → E.

**Incoherencias internas del código:**
- El docstring de `v_ajustes_iso286` dice «**F-07**», pero el punto es **F-08** (F-07 es Guarda).
- El docstring de E-17 dice «±.005 in»; el código usa **0.0051**.
- Las descripciones de **M-04** y **M-05** prometen más de lo que hace el código (lista de planos; fechas y firmantes): no consta.
- **I-02** está inactivo en los dos perfiles (duplica E-01).
- `TECNICOS` tiene «typ» repetido.
- `parte_de("IA-01")` devuelve «notas» por la letra inicial.
- **B-11** no recibe el patrón de A-03.

**Conflictos C-01 a C-07** (CONFIGURACION §5, todos «PENDIENTE»):
- C-01 tamaño, C-02 unidades, C-03 Calibri frente a ISOCPEUR, C-04 escalas, C-05 ISO 2768 frente a ASME, C-06 cajetín, C-07 ediciones.
- El código los cita en B-01, D-01, I-07 y F-02, con certeza «Inferencia» en esos hallazgos.
- `CONFIGURACION.md` está desactualizado respecto de la versión 2.7.4.


---

## 6. Formatos de entrada y cómo se procesa cada uno

Extensiones aceptadas (`documento.EXTENSIONES`): `.pdf`, `.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.dxf` y `.idw`.

- Desde una carpeta, la línea de comandos omite los archivos «copy of…»; la interfaz no los omite.
- Se leen como máximo `max_hojas` = 60 hojas por archivo (`rutas.CONFIG_PREDETERMINADA`).

| Formato | Cómo se procesa | Qué se obtiene | Certeza | Fuentes |
|---|---|---|---|---|
| **Inventor `.idw`** (sin Inventor) | Se abre el contenedor OLE (`olefile`) con InventorLoader vendorizado y los sustitutos de FreeCAD. `inventor.py` reconstruye la hoja a partir de los segmentos (DL: marco, rótulo, geometría y rayados; SM: anotaciones) y genera un PDF vectorial y el modelo del plano. | Texto exacto; vistas con su escala real; cotas con tolerancias y flechas, que permiten comparar cada cota lineal o de diámetro con la longitud dibujada (E-14); globos, marcos GD&T, símbolos de dato, líneas de corte, soldaduras y tablas. | Alta: datos del CAD | `README.md`; manual pág. 5; `rvp/idw`; `inventor.py` |
| **PDF vectorial** (AutoCAD, Inventor) | Cada texto se toma tal como está escrito, por tramos de `get_texttrace` (desde la 2.3.1), y solo se unen los tramos pegados. Los glifos sin Unicode (U+FFFD) de AutoCAD se recuperan con el orden estándar de Macintosh (`fuentes.ORDEN_MAC`). Los símbolos AIGDT pasan a Unicode («n» → ⌀, «`» → ±). Las celdas salen de las líneas (`estructura.py`). Las cotas se arman como en el `.idw`. **Contraste OCR**: el OCR de Windows lee la hoja impresa, incluido el texto vertical e inclinado (recortado y enderezado), y compara cada dato. Si la capa de texto no corresponde a lo impreso, la hoja se lee con OCR. Si hay ≥ 8 renglones impresos sin capa y el 10 % de los textos (fuentes SHX), se agregan como «Inferido (OCR)». | Todo lo del `.idw` salvo la escala real y la comparación con lo dibujado. Las vistas se identifican por su título. | Alta; lo leído con OCR es Inferencia | `README.md` («Qué hace», 2.5); manual pág. 5 |
| **PDF sin capa de texto, escaneo o imagen** (PNG, JPG, TIF, BMP) | Se rasteriza. Se buscan los giros de la hoja: muestras en 4 orientaciones (`orientacion.py`). Lee el OCR de Windows en dos resoluciones, en mosaicos de hasta 9 800 px y con hasta 3 procesos persistentes (`ocr.py`). Sigue la segunda lectura (`relectura.py`): líneas, marco y celdas desde la imagen; relectura de celdas sin líneas a tamaño real y al doble; textos cortos en filas de recortes con votación; hoja girada ±90° y ampliada. Si un PDF escaneado trae la capa de otro OCR, se usa la lectura con más palabras reconocibles. El detector de símbolos ONNX busca globos, GD&T, datos, soldaduras y proyección. Una copia a escala (A3 impreso en A4) corrige las alturas de texto. | Cajetín, tablas, notas, vistas, cotas (sin medir nada) y símbolos detectados. | Media: todo es Inferencia y ningún hallazgo es «Observable» | `README.md`; manual pág. 5 |
| **DXF ASCII** | Lector propio (`dxf.py`): rechaza el DXF binario y decodifica en utf-8, cp1252 o latin-1. Lee capas, bloques y xrefs, atributos de INSERT, encabezado (`$INSUNITS`, `$ACADVER`) y 17 tipos de entidad, y renderiza a imagen. | Entidades, capas, bloques y atributos. | Alta | manual pág. 5; §3.6 |

En los tres primeros formatos, la estructura (cajetín, tablas, notas, vistas, cotas, globos, zonas y unidades) se extrae con los mismos módulos (§5.2).

---

## 7. Interfaz de usuario

### 7.1 Framework y estructura

- **Framework:** Qt 6 con **PySide6** (Qt Widgets), estilo «Fusion» y hoja de estilos propia (`rvp/ui/estilo.py`, fuente Segoe UI 10 pt, azul #003E6C).
- **Ventana principal** (`VentanaPrincipal`, 1440 × 900 al abrir, mínimo 1100 × 700):
  - barra lateral azul de 180 px con «Revisión de Planos / Planos de Diseño de Máquinas»;
  - navegación «Analizar planos», «Hallazgos» y «Configuración»;
  - «Versión 2.7.4» al pie;
  - las páginas van en un `QStackedWidget`.
- **Inicio:** abre en «Hallazgos» si hay análisis guardados; si no, en «Analizar».
- **Trabajo en segundo plano:** `QThread` con progreso y cancelación.

### 7.2 Pantallas, pestañas y controles (manual y código)

| Pantalla / pestaña | Controles y función |
|---|---|
| **Analizar planos** | Zona «Planos»: arrastrar y soltar archivos o carpetas. Botones:<br>• «Agregar planos» y «Agregar carpeta»;<br>• «Quitar seleccionados» y «Limpiar».<br>Combo «Lista de verificación»: «Diseño de Máquinas · Guía ACP 2025 (planos nuevos)» o «… · Planos históricos».<br>Casilla «Revisar también el juego completo (cruces entre los planos)», activa con más de un plano.<br>Barra de progreso, «Cancelar», «Analizar los N planos» y registro del resultado de cada plano.<br>Al terminar se abre «Hallazgos». |
| **Hallazgos**, panel izquierdo | «Planos analizados» con búsqueda por archivo o número. Tabla Plano, A, M, B y Pend.; un juego aparece como fila propia en azul y negrita. Botones «Analizar planos» y «Eliminar», que pide confirmación y deja la copia en la carpeta de datos. |
| **Hallazgos**, encabezado | Archivo; plano, hojas, lista, fecha y estado; resultado («Con hallazgos…»); Alta, Media, Baja y No verificables; «Por validar x de y · resumen, no dictamen». Botones «Abrir plano original» (abre la copia), «Reanalizar» (avisa que se pierden las validaciones y pide la lista), «Excel» y «Reporte PDF». |
| **Hallazgos**, hoja | Selector «Hoja» («n de N», o el plano dentro de un juego). Zoom «−» y «+» (×1,25), «Ajustar» y casilla «Marcas». Visor con los números de los hallazgos en el color de su prioridad, recuadros finos y franja superior para los que no tienen zona. Un clic en un número elige su hallazgo; la rueda acerca ×1,2. |
| Pestaña **Hallazgos** | Filtro de resultado: «Solo hallazgos (errores)» por omisión desde la 2.7.4, «Hallazgos y no verificables», «Solo no verificables», «Cumple», «No aplica» o «Todas las verificaciones». Filtros de prioridad y de hoja. Tabla #, Hoja, Código, Prioridad, Resultado, Evidencia y Validación. Tarjeta de detalle: punto, prioridad, resultado, certeza, evidencia, ubicación, consecuencia, corrección, aprendizaje y fundamento. Campo «Motivo de la decisión», obligatorio para descartar o pedir datos. Botones **Confirmar**, **Descartar**, **Requiere datos** y **Pendiente**. |
| Pestaña **Información general** (2.7.4) | Tabla Grupo, Dato / Item y Valor / Value, en español e inglés. Grupos: Plano / Drawing, Responsables, Contenido y Revisión. Incluye la comparación con el plano modelo. |
| Pestaña **Cajetín y fechas** | Tabla Hoja, Dato (bilingüe), Valor leído, Origen (escrito, extraído del CAD o inferido), OCR, Estado y Comprobaciones. Tarjeta del dato elegido y tabla de revisiones: Hoja, Rev., Fecha, Descripción, Responsables y OCR. La fila elegida se marca en la hoja con un recuadro azul discontinuo. Deshabilitada en un juego. |
| Pestaña **Cotas** | Filtro «Todas las cotas», «Para revisar», «Con dudas», «Correctas» o «Sin comprobaciones». Resumen frente a lo dibujado en el `.idw`. Tabla Hoja, Cota, Tipo, Estado, OCR y Comprobaciones, con la comprobación «Fracción» (E-06) desde la 2.7.2. |
| **Configuración** | «Usuario revisor» y «Carpeta de datos» con «Examinar…»; esta se aplica al reiniciar. Casillas:<br>• «Leer con OCR las hojas escaneadas o sin texto vectorial»;<br>• «Comparar cada dato de los PDF vectoriales con lo que el OCR lee impreso»;<br>• «Buscar globos, marcos GD&T, símbolos de dato, soldaduras y símbolo de proyección en escaneos y PDF (detector propio)».<br>Combo editable «Idioma del OCR» (es-MX, es-ES, en-US). Nota «El OCR de Windows y el detector se ejecutan en este equipo; no se envía nada fuera de él». Botón «Guardar configuración». |

### 7.3 Capturas (`docs/capturas/*.png`)

Las 6 capturas son del 03/12/2026 y miden 1440 × 900 px. Las genera `docs/generar_manual.py` con los planos 5029-200, -206, -211 y -218 analizados con «Planos históricos».

| Captura | Qué muestra | Datos sensibles |
|---|---|---|
| `analizar.png` | «Analizar planos» con 4 `.idw` del juego 5029 en la lista, la lista «Guía ACP 2025 (planos nuevos)» elegida, la casilla de juego marcada, «Analizar los 4 planos» y 0 %. | **Sí:** cada fila muestra la ruta absoluta del archivo, y esa ruta contiene el identificador de una persona en el nombre de la carpeta del proyecto. |
| `hallazgos.png` | «Hallazgos» del 5029-206 (LARGE WEDGE): «Con hallazgos», Alta 0 · Media 4 · Baja 4 · No verificables 11; hoja con los números 1 a 7; pestaña «Hallazgos» con «Solo hallazgos (errores)». Ocho hallazgos pendientes: B-03, B-05, E-14, L-01, A-04, C-04, E-05 y N-03. El detalle es el #1 B-03 («no se encontró Aprobado por»). La lista de la izquierda incluye «Juego LOTE-2026120…». | El cajetín se ve muy pequeño; no se leen nombres. |
| `datos.png` | La leyenda del manual dice «Cajetín y fechas», pero la imagen muestra la pestaña **Información general** del 5029-206 (Archivo, Número, Título, Equipo o proyecto, Hojas, Tipo «Partes», Formato «sin declarar … 432 × 279 mm, ANSI B», Unidades «pulgadas / inches»). La hoja aparece acercada al cajetín, con la fecha «24-JUN-2009» resaltada. | **Sí:** en el cajetín ampliado se leen los apellidos e iniciales de tres personas (diseñó, dibujó y verificó). |
| `cotas.png` | La leyenda dice «Cotas para revisar», pero la imagen muestra la pestaña **Cajetín y fechas** del 5029-206: «Fecha del cajetín 24-JUN-2009, Extraído del CAD, Correcto», con «fecha real: 24 de junio de 2009; formato DD-MMM-AAAA; Puntos de la lista: B-10»; tabla de revisiones ubicada y sin revisiones. La hoja muestra la cota «1 5/8» resaltada con el #3, la del hallazgo E-14. | No se ven nombres. |
| `juego.png` | Juego «LOTE-20261203-181835 (4 planos)»: «Con hallazgos de prioridad alta», Alta 2 · Media 9 · Baja 0 · No verificables 2. Hoja 5029-200 (DRAWING LIST) con marcas. Hallazgos M-02 (alta), M-04, M-01, M-03 y M-06, todos pendientes. | No se ven nombres. |
| `configuracion.png` | Configuración con Usuario revisor «Revisor», OCR y contraste activos, idioma es-MX y detector activo. | **Sí:** la carpeta de datos muestra una ruta absoluta con el identificador de una persona. |

**Captura adicional:** `CONSULTA.png`, en la raíz (25/11/2026), muestra la pestaña «Cotas» de una versión anterior a la 2.7.2. Se ve el 5029-207 con la cota «1 3/4» en estado «Sin comprobaciones» y el tooltip del contraste OCR. La lista de la izquierda incluye análisis del usuario: 5184-0002-M-0009, 1225-0017-M-0001, 5806-A-I-M-3829 y otros 5029.

### 7.4 Detalle de la interfaz (código)

#### `ventana.py`: `VentanaPrincipal(QMainWindow)`

- Título «Revisión de Planos por Visión Artificial 2.7.4» e ícono `rvp.ico`.
- Tamaño inicial 1440×900; mínimo 1100×700.
- Barra lateral de 180 px fijos, fondo #003E6C:
  - «Revisión de Planos» (`#marca`) y «Planos de Diseño de Máquinas» (`#marcaSub`);
  - `QListWidget#navegacion` con íconos de 18×18: «Analizar planos» (`SP_FileDialogNewFolder`), «Hallazgos» (`SP_FileDialogContentsView`) y «Configuración» (`SP_FileDialogInfoView`);
  - abajo, «Versión 2.7.4» en #7F9FBF a 8 pt, con el tooltip del lector .idw (InventorLoader, GPL-2.0).
- Las páginas van en un `QStackedWidget`. Abre en «Hallazgos» si hay análisis guardados; si no, en «Analizar».
- Barra de estado: «Usuario: … · Datos: <carpeta>».
- `mostrar_analisis(aid)` limpia la búsqueda y selecciona el análisis. Al terminar un análisis abre el primer id: el del juego, si lo hubo.
- `closeEvent`: si hay un trabajo en curso, pregunta «Hay un análisis en curso. ¿Desea cancelarlo y salir?», cancela y espera hasta 15 000 ms.

#### `analizar.py`: `PaginaAnalizar`

- Márgenes 20/16/20/16; espaciado 12.
- Encabezado «Analizar planos» con su subtítulo.
- **Grupo «Planos»**: `ListaArchivos(QListWidget#zonaArchivos)`:
  - arrastrar y soltar archivos o carpetas (las carpetas se recorren con `rglob`); selección múltiple; alto mínimo 220;
  - cada elemento se ve como «nombre — carpeta»;
  - no repite rutas;
  - a diferencia del CLI, **no excluye «copy of»**.
- Botones del grupo:
  - «Agregar planos»: `QFileDialog` con el filtro «Planos (*.bmp *.dxf *.idw …)»;
  - «Agregar carpeta»;
  - «Quitar seleccionados»;
  - «Limpiar».
- **Opciones**:
  - combo «Lista de verificación» (ancho mínimo 300) con las listas activas; queda elegida la predeterminada. Tooltip «Guía ACP 2025… / Planos históricos…»;
  - casilla «Revisar también el juego completo (cruces entre los planos)», marcada por omisión y habilitada solo con más de un plano. Tooltip «…M-01 a M-08».
- **Ejecución**:
  - `QProgressBar`;
  - «Cancelar» (peligro), habilitado solo durante el análisis;
  - «Analizar» (primario, ancho mínimo 220); con varios planos dice «Analizar los {n} planos».
- Etiqueta de estado y registro (`QPlainTextEdit` de solo lectura, alto máximo 120) con «✔ nombre: n de prioridad alta, … no verificables.» o «✖ nombre: detalle».
- Opciones que se envían: `proyecto_id=None`, `lista_id`, `disciplina="Diseño de Máquinas"`, `numero=""`, `revision=""`, `notas=""`, **`usar_ia=False`** y `lote` (con varios planos).

#### `trabajador.py`: `TrabajoAnalisis(QThread)`

- Señales: `progreso(str, int)`, `archivo_listo(int, str)`, `archivo_error(str, str)` y `juego_listo(int)`.
- `run()` abre **su propia** `BaseDatos` y la cierra al terminar.
- Avance por archivo: `min(95, int(95·i/total) + int(95·avance/100/total))`, con el texto «[i/total] nombre: …».
- Cancelación: la bandera `_cancelado` se consulta en cada `avisar` → `motor.Cancelado`.
- Juego (si se pidió, no se canceló y hay al menos 2 resultados): «Cruzando los planos del juego…» al 96 %.
- Final: «Análisis finalizado.» o «Análisis cancelado.» al 100 %.
- Los errores se envían con `traceback.format_exception_only`.

#### `hallazgos.py`: `PaginaHallazgos`

Divisor horizontal de [290, 1130].

**Panel izquierdo**
- Título «Planos analizados».
- Búsqueda «Buscar por archivo o número de plano».
- Tabla Plano | A | M | B | Pend. (anchos 150/30/30/30/44, filas de 30 px, sin ajuste de texto), con tooltips por columna.
  - En un juego, el nombre va en azul y negrita.
  - «Pend.» = hallazgos pendientes; si es 0, «—» en verde.
- Botones «Analizar planos» (primario) y «Eliminar» (peligro). Eliminar confirma con «La copia del plano permanece en la carpeta de datos.»

**Panel derecho**
- Tarjeta de encabezado (alto mínimo 74):
  - título = archivo;
  - subtítulo «Plano {n} · {h} hoja(s) · {perfil corto} · {fecha[:16]} · {estado}»;
  - a la derecha, el resultado y «Alta · Media · Baja · No verificables · Por validar x de y · resumen, no dictamen».
- Botones:
  - «Abrir plano original»: `os.startfile` sobre la copia;
  - «Reanalizar»;
  - «Excel»;
  - «Reporte PDF» (primario). Llama a `anotar_validados`, `generar_pdf` y `registrar("Reporte", "PDF generado: …")`, y abre el archivo.
- Divisor vertical [360, 440]:
  - arriba, la barra «Hoja» (combo de ancho mínimo 150: «n de N», o el nombre del plano en un juego), «−» (zoom ÷1.25), «+» (×1.25), «Ajustar» y la casilla «Marcas» (marcada); debajo, el `Visor`;
  - abajo, `QTabWidget` con 4 pestañas.

**Pestaña «Hallazgos»**
- Filtros:
  - resultado (`FILTROS_RESULTADO`): «Solo hallazgos (errores)» (por omisión, 2.7.4), «Hallazgos y no verificables», «Solo no verificables», «Cumple», «No aplica», «Todas las verificaciones»;
  - prioridad: «Todas las prioridades», Alta, Media, Baja;
  - hoja: «Todas las hojas» / «Hoja n», visible solo con más de una hoja.
- El filtro de resultado también decide qué se marca en el visor.
- Tabla # | Hoja | Código | Prioridad | Resultado | Evidencia | Validación (anchos 32/44/48/60/86/260/84; estira Evidencia; filas de 28 px). La columna Hoja se oculta con una sola hoja.
- Tarjeta de detalle desplazable con: #/código/criterio; prioridad, resultado y certeza; plano; evidencia; ubicación; dónde está su número en la hoja; consecuencia; corrección; aprendizaje; fundamento; validación.
- Comentario y los 4 botones de validación (divisor [700, 360]).
- Al hacer clic en un número de la hoja se elige su fila. Si el filtro no la muestra, se pasa a «Todas las verificaciones».

**Pestaña «Información general»**
- Texto con el plano modelo y su formato.
- Tabla Grupo | Dato / Item | Valor / Value (150 / 250 / estira). El grupo va en #1F4E79 y negrita; «—», «en blanco» y «no tiene casilla» van en gris #6B6B6B.

**Pestaña «Cajetín y fechas»** (deshabilitada en un juego)
- Tabla Hoja | Dato (bilingüe) | Valor leído | Origen | OCR | Estado | Comprobaciones (45/125/170/125/85/80 / estira).
- Tarjeta con las comprobaciones del dato elegido.
- Rótulo con el resumen de revisiones.
- Tabla Hoja | Rev. | Fecha | Descripción | Responsables | OCR (45/45/95/250/200). Sin revisiones escritas lista el espacio (tabla vacía o casilla REV.).
- Al elegir una fila se muestra su zona en la hoja: recuadro azul discontinuo.

**Pestaña «Cotas»** (deshabilitada en un juego o sin cotas)
- Filtro: «Todas las cotas», «Para revisar», «Con dudas», «Correctas», «Sin comprobaciones».
- Resumen (`resumen_cotas` y «Frente a lo dibujado en el .idw»).
- Tabla Hoja | Cota | Tipo | Estado | OCR | Comprobaciones (45/180/95/125/85 / estira).
- Tarjeta de detalle. Aplica `reporte.con_fracciones`.

Celdas OCR: «—» en #9AA5B1 cuando no hay contraste; si lo hay, el estado en color y, en el tooltip, lo que el OCR lee.

#### `visor.py`: `Visor(QGraphicsView)`

- Escena `QGraphicsScene`; `Antialiasing` y `SmoothPixmapTransform`; arrastre `ScrollHandDrag`; ancla del zoom `AnchorUnderMouse`; fondo #5A6570.
- **Pluma cosmética (2.7.1):** `QPen.setCosmetic(True)`, con grosores en píxeles de pantalla:
  - `LINEA = 1.5`;
  - `LINEA_FINA = 1.0`;
  - `LINEA_RESALTADA = 2.0`.
- **Números de 12 px (2.7.1):** `LETRA_NUMERO = 12`, Segoe UI en negrita, con `ItemIgnoresTransformations`: no crecen al acercarse.
- `cargar()`:
  - `holgura = max(2.0, ancho/2500)` px de la hoja;
  - escala de la hoja entera (`_escala_ajustada`): viewport − 4 px; si el visor mide menos de 300×200, usa 1200×800; mínimo 0.02;
  - `medir` traduce los píxeles de pantalla a píxeles de la hoja;
  - con franja, se recalcula la escala y se vuelve a llamar a `disponer`.
- Recuadros (`_Clicable`):
  - tamaño mínimo 6 px más la holgura;
  - relleno del color con opacidad 28 (sin relleno si es fino);
  - descartados con línea discontinua y opacidad 120;
  - tooltip «#n código · resultado · prioridad / evidencia».
- Etiquetas: cada fila se ancla al punto de su recuadro más cercano; fondo del color (opacidad 120 si está descartado), sin borde, z = 2.
- Franja: fondo blanco con borde #9AA5B1 de 1 px, z = −1.
- `alternar_marcas` muestra u oculta las marcas.
- `ajustar()` hace `fitInView` con `KeepAspectRatio`.
- `zoom(f)`; la rueda del ratón usa ×1.2 o ÷1.2.
- `mostrar_zona()`: recuadro #0F5C99 discontinuo de 2.0 px, relleno con opacidad 22, sus partes con línea fina y z = 3. Se acerca con un margen de `max(w, h)·0.25 + 60`.
- `resaltar(id)`: pluma de 2.0 y z = 1 en su recuadro; borde #003E6C de 2.0 en su etiqueta. Se acerca con un margen de `max(w, h)·0.6 + 150`. Si el hallazgo está en la franja, ajusta la hoja entera.

#### `configuracion.py`: `PaginaConfiguracion`

- **Grupo «General»**:
  - «Usuario revisor» (`QLineEdit`, texto de ayuda «Nombre que se registra en las validaciones y los reportes»);
  - «Carpeta de datos» con «Examinar…» y la nota «El cambio de carpeta de datos se aplica al reiniciar la aplicación.»
- **Grupo «Lectura del plano»**:
  - «Leer con OCR las hojas escaneadas o sin texto vectorial»;
  - «Comparar cada dato de los PDF vectoriales con lo que el OCR lee impreso», habilitada solo con el OCR activo;
  - «Idioma del OCR»: combo editable con es-MX, es-ES y en-US;
  - «Buscar globos, marcos GD&T, símbolos de dato, soldaduras y símbolo de proyección en escaneos y PDF (detector propio)», habilitada solo si `detector.disponible()`;
  - nota «El OCR de Windows y el detector se ejecutan en este equipo; no se envía nada fuera de él.»
- «Guardar configuración» (primario):
  - si la carpeta queda vacía, vuelve a `CARPETA_BASE\datos`; si el idioma queda vacío, a «es-MX»;
  - `guardar_config`, `config_cambiada()` y el aviso «Configuración guardada.»
- **No expone** la IA, `carpeta_resultados`, `patron_numero`, `dpi_*` ni `max_hojas`.

#### `comunes.py` y `estilo.py`

**`comunes.py`**
- `boton(texto, al_clic, tipo, tooltip)` (propiedad `tipo`, cursor de mano), `etiqueta`, `encabezado`, `fila_botones` (espaciado 8; «estirar»).
- `tabla()`: sin edición, selección por fila única, colores alternos y sin encabezado vertical.
- `celda()`, `llenar()`, `dato_fila()` (dato en `Qt.UserRole`).
- `informar`, `error`, `confirmar` (Sí/No; por omisión No) y `abrir` (`os.startfile`).

**`estilo.py`: colores**
- `AZUL` #003E6C, `AZUL_MEDIO` #0F5C99, `AZUL_CLARO` #E8F0F8, `FONDO` #F3F4F6, `BORDE` #D5D9DE, `TEXTO` #262626, `TEXTO_SUAVE` #5F6B76.
- `COLOR_PRIORIDAD`: igual que en el reporte.
- `COLOR_HALLAZGO`: Cumple #38761D, Hallazgo #C00000, No verificable #6B6B6B, No aplica #9AA5B1.
- `COLOR_VALIDACION`: Pendiente #6B6B6B, Confirmado #C00000, Descartado #38761D, Requiere datos #2F75B5.
- `COLOR_CERTEZA`: Observable #262626, Inferencia #7F4F00, No verificable #6B6B6B.
- `COLOR_LECTURA`, `COLOR_DATO` (agrega «No verificable» #6B6B6B) y `COLOR_OCR`.
- `COLOR_ORIGEN`: Escrito #262626, Extraído #0F5C99, Inferido #7F4F00.

**`estilo.py`: hoja de estilos (QSS)**
- Fuente general: Segoe UI 10 pt.
- Navegación: fondo azul; elementos #DCE6F0 con relleno 11/14 px; el elegido en #0B4F86 con borde izquierdo #6CB4F0 de 4 px; al pasar el ratón, #08487B.
- `#marca` 13 pt (peso 600); `#marcaSub` 8.5 pt #A9C3DB; `#titulo` 16 pt (600, azul).
- Tarjetas blancas con radio de 8 px; zona de archivos con borde discontinuo de 2 px #9DB4CC.
- Botones: blancos con borde azul y radio de 6 px; `primario` azul con letra blanca; `peligro` #C00000; `exito` #38761D.
- Encabezados de tabla en azul con letra blanca; pestañas #E4E8EC; barra de progreso #0F5C99.

---

### 7.5 Marcas de los hallazgos sobre la hoja (`marcas.py`)

Lo usan tanto el visor como `vision.anotar` (PDF). El README lo atribuye a la 2.5; en el código no tiene fecha.

**Constantes**
- `MARCADOS = ("Hallazgo", "No verificable")`.
- `MAX_ZONAS = 15`: zonas precisas por hallazgo que se marcan.
- Títulos de la franja: «Hallazgos sin zona en la hoja:» y «No verificables sin zona en la hoja:».

**`zonas(h)`**
- Toma `cajas[:15]` o, si no hay, `[caja]`.
- Ordena las coordenadas.
- Descarta las cajas que quedan fuera del papel (`x1 ≤ 0`, `y1 ≤ 0`, `x0 ≥ 1` o `y0 ≥ 1`) y recorta el resto a [0, 1].

**`de_la_hoja(hallazgos, numero, primera, resultados)`**
- Devuelve los hallazgos de la hoja y, en la primera hoja, también los del documento completo (`hoja = 0`).
- Los ordena por `numero`.

**`disponer(hallazgos, ancho, alto, medir, relleno, separacion)`**

Todo se mide en píxeles de la imagen.

1. Medidas:
   - `alto_texto` = alto de `medir("0")`;
   - `relleno = max(2, round(alto_texto·0.25))`;
   - `separacion = max(2, round(alto_texto·0.2))`;
   - alto de la etiqueta = `alto_texto + 2·relleno`; ancho = ancho del texto + `2·relleno`.
2. Agrupa las zonas iguales, redondeadas a 3 decimales: un recuadro con varias etiquetas. Una zona repetida dentro del mismo hallazgo da una sola etiqueta.
3. **Franja** (se arma primero):
   - los que no tienen zona, separados en «Hallazgo» y los demás, cada grupo con su título;
   - números en renglones que saltan cuando `x + w > ancho − separacion`;
   - después se desplaza a y negativa, de `−alto_franja` a 0.
4. **Orden de los recuadros**: por el menor número de sus hallazgos y, a igualdad, por el área más chica.
5. **Recuadro «fino»**: cuando todos sus hallazgos tienen más de una zona. Se dibuja delgado y sin relleno.
6. **Posición de la fila de etiquetas** (ancho de la fila = suma de anchos + separaciones). Candidatos, en orden:
   - (x0, y0 − alto − s): arriba a la izquierda;
   - (x1 − fila, y0 − alto − s): arriba a la derecha;
   - (x0, y1 + s): abajo;
   - (x1 + s, y0): a la derecha;
   - (x0 − fila − s, y0): a la izquierda;
   - (x0 + s, y0 + s): dentro;
   - 24 posiciones a lo largo del borde superior: x0 + n·(ancho de la primera etiqueta + s), n = 1…24;
   - 11 posiciones hacia arriba: y0 − (alto + s)·(n + 1), n = 1…11.
7. Cada candidato se recorta a la hoja. Se prueba primero sin chocar con las etiquetas ya puestas ni con los recuadros ajenos (excepto los que **contienen** a este recuadro, con 1 px de tolerancia), y después sin chocar solo con etiquetas. Si nada sirve, se usa el primer candidato recortado.
8. Salida: `{recuadros: [{rect, hallazgos, fino}], etiquetas: [{rect, hallazgo, texto, grupo}], franja: [...], alto_franja}`.

`union(cajas)` devuelve el recuadro que las abarca a todas.

**Dibujo en el reporte (`vision.anotar`)**
- Reduce la hoja a `ancho_max = 2400` px como máximo.
- Letra Segoe UI Bold (`segoeuib.ttf`), luego `arialbd.ttf`, luego `DejaVuSans-Bold.ttf` o la de PIL. Tamaño `max(14, ancho // 110)` px; métricas por omisión 11 y 3.
- Lienzo blanco con la franja arriba; línea de la franja color (154, 165, 177).
- Grosor `max(1, ancho // 1200)` (2.7.1: la línea va **por fuera**, a `w + 1` px del borde). En un recuadro fino, `max(1, grosor // 2)`. Tamaño mínimo 4 px.
- Etiquetas rellenas del color de la prioridad con el número en blanco. Colores `COLOR_MARCA` (RGB): Alta (192, 0, 0), Media (217, 100, 10), Baja (179, 134, 0); no verificable `GRIS_MARCA` (107, 107, 107).
- Los títulos de la franja van en (38, 38, 38).
- Se guarda en JPEG de calidad 85.

---

### 7.6 Línea de comandos

#### `main()`

Usa `argparse.ArgumentParser(description="Revisión de Planos por Visión Artificial")` con `parse_known_args()`, así que los argumentos desconocidos se ignoran. Argumentos exactos:

| Argumento | Tipo | Ayuda |
|---|---|---|
| `--analizar` | texto | «Archivo o carpeta a analizar sin abrir la interfaz» |
| `--salida` | texto | «Carpeta para los reportes (modo línea de comandos)». Es **opcional**: si falta, se usa `Path.cwd()` |
| `--lista` | texto | «Nombre (o parte) de la lista de verificación a aplicar» |
| `--juego` | `store_true` | «Cruzar los planos como un juego al terminar» |
| `--numero` | texto | «Número de plano declarado» |
| `--revision` | texto | «Revisión declarada» |

El docstring del módulo muestra la sintaxis `RevisionPlanos.exe --analizar <archivo|carpeta> [--salida <carpeta>] [--lista "<nombre o parte>"] [--juego] [--numero 5029-211] [--revision B]`.

Con `--analizar` se llama a `_cli(args)`. Sin él arranca la interfaz:
- `QApplication.setHighDpiScaleFactorRoundingPolicy(PassThrough)`;
- `setApplicationName("Revisión de Planos")`, `setStyle("Fusion")` y `setStyleSheet(ui.estilo.QSS)`;
- ícono `recurso("rvp.ico")`;
- `VentanaPrincipal(cargar_config())`. Si falla, muestra `QMessageBox.critical(... "No fue posible iniciar la aplicación:\n{exc}")` y devuelve 1.

#### `_cli(args)`, paso a paso

1. Carga `config = cargar_config()` y abre `db = BaseDatos(carpeta_datos(config))`.
2. Arma la lista de archivos:
   - si es una carpeta: `sorted(p for p in origen.rglob("*") if p.suffix.lower() in EXTENSIONES and not p.name.lower().startswith("copy of"))`;
   - si es un archivo: `[origen]`.
   - `documento.EXTENSIONES` = `.pdf`, `.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp`, `.dxf`, `.idw`.
3. Crea la carpeta de salida (`mkdir(parents=True, exist_ok=True)`).
4. `--lista`: toma la primera lista **activa** cuyo nombre contiene el texto, sin distinguir mayúsculas. Si no hay ninguna, escribe en stderr «No existe una lista que contenga «…».» y devuelve **2**.
5. Lote: `db.nuevo_codigo("LOTE")` si hay `--juego` o más de un archivo; si no, `""`.
6. `opciones = {"numero", "revision", "lista_id", "lote"}`. No incluye `usar_ia`, así que `motor` toma `True` por omisión (ver §9.5).
7. Por cada archivo:
   - `aid = motor.ejecutar(db, config, ruta, opciones)`;
   - después escribe, con base `Revision_{stem}`, los tres reportes en la salida: `reporte.generar_pdf` → `.pdf`, `generar_excel` → `.xlsx` y `generar_markdown` → `.md`.
8. Si hay `--juego` y al menos 2 archivos sin error:
   - `motor.ejecutar_juego(db, config, lote, opciones)`;
   - reportes `Revision_juego_{lote}.pdf/.xlsx/.md`.
9. Escribe `resumen_analisis.json` (UTF-8, `indent=2`) y lo imprime si hay `stdout`.
   - Claves por plano: `archivo`, `codigo`, `numero_plano`, `resumen`, `alta`, `media`, `baja`, `no_verificables`, `reporte_pdf`, `reporte_excel`, `informe_md`.
   - Claves del juego: `juego`, `codigo`, `resumen`, `alta`, `media`, `baja` y las tres rutas.
   - Ante un error: `{"archivo" | "juego", "error"}`.
10. Código de salida: 0 si no hubo errores y 1 si hubo alguno.

El modo CLI **no** llama a `motor.anotar_validados`: usa las hojas anotadas que ya generó `motor.ejecutar`.

---

---

## 8. Datos y persistencia

### 8.1 Resumen

- **Configuración:** archivo JSON en `%LOCALAPPDATA%\RevisionPlanos\configuracion.json` (`rvp/rutas.py`). Los valores por omisión son:
  - `dpi_render` 150, `max_hojas` 60;
  - OCR activo, contraste activo, idioma es-MX;
  - detector activo, usuario vacío;
  - IA desactivada.
- **Base de datos:** SQLite en `<carpeta de datos>\revision_planos.db`, con esquema versión 2 (`rvp/datos.py`).
  - Tiene 8 tablas: `meta`, `proyectos`, `listas`, `criterios`, `analisis`, `hallazgos`, `historial` y `base_verdad`.
  - Tiene 4 índices.
  - Al abrirse se migra sola desde la v1 y entre versiones.
- **Modelo del plano por análisis:** `modelo.json` (`rvp/modelo_plano.py`, `VERSION = 2`) con todo lo leído de cada hoja. Además, el JSON por hoja en la columna `analisis.datos_rotulo`, donde la 2.7.4 agrega `sello`, `cargos` y `pesos`: son claves del JSON, **no columnas** de SQL.
- **Diccionarios y recursos** (`rvp/recursos/`):
  - listas de palabras en español e inglés (`ortografia/*.txt.gz`), generadas de Hunspell;
  - abreviaturas de la Tabla 5 de la Guía (`abreviaturas_guia_acp.json`, 29 870 B);
  - equivalencias de materiales (`equivalencias_materiales.json`, 1 067 B);
  - modelo del detector (`detector/simbolos.onnx` y `clases.json`).

  Los conteos de palabras y entradas están en §5.4 (ortografía) y en el inventario de reglas.
- **Aprendizaje y retroalimentación:**
  - la validación del revisor (Confirmar, Descartar con motivo, Requiere datos con motivo, Pendiente) se guarda en `hallazgos` y en `historial`, con usuario y fecha;
  - **no reentrena nada**: las reglas se ajustan en versiones nuevas a partir de los motivos de los descartes (manual pág. 2);
  - el módulo `aprendizaje.py` (exportar decisiones y base de verdad del senior, con cálculo de sensibilidad y precisión) y la tabla `base_verdad` siguen en el código, pero **ningún módulo los llama desde la 2.6**.

### 8.2 Detalle: configuración, esquema de la base de datos, JSON y carpetas

Fuente: inventario del código de `rutas.py`, `datos.py`, `modelos.py`, `motor.py` y `modelo_plano.py`.

#### Rutas y configuración (`rutas.py`)

- `CARPETA_BASE = %LOCALAPPDATA%\RevisionPlanos`; sin la variable, `Path.home()\RevisionPlanos`.
- `ARCHIVO_CONFIG = CARPETA_BASE\configuracion.json`. Se guarda en UTF-8 con `indent=2`.

`CONFIG_PREDETERMINADA` y quién usa cada clave:

| Clave | Valor por omisión | Uso |
|---|---|---|
| `carpeta_datos` | `CARPETA_BASE\datos` | base SQLite y análisis |
| `dpi_render` | 150 | resolución del render de las hojas (`documento`) |
| `dpi_rotulo` | 300 | **ningún módulo la lee** |
| `max_hojas` | 60 | tope de hojas por archivo (`documento`) |
| `ocr_activo` | True | OCR de escaneos |
| `ocr_contraste` | True | lectura OCR de contraste de los PDF vectoriales |
| `ocr_idioma` | `"es-MX"` | idioma del OCR de Windows |
| `detector_simbolos` | True | detector propio (`simbolos.py`) |
| `usuario` | `""` | quien revisa |
| `carpeta_resultados` | `""` | carpeta sugerida al guardar el PDF o el Excel (si está vacía, `~\Documents`) |
| `carpeta_conocimiento` | `""` | **ningún módulo la lee** |
| `patron_numero` | `""` | expresión regular del número de plano (`reglas_dm` → `cajetin`) |
| `ia` | `{activa: False, proveedor: "Azure OpenAI", endpoint: "", modelo: "", version_api: "2024-10-21", clave_cifrada: "", max_hojas: 10, tiempo_espera: 120}` | §9.5 |

Funciones:
- `cargar_config()` mezcla en profundidad los valores por omisión con el JSON (`_mezclar`); si el archivo falla, usa los valores por omisión.
- `carpeta_datos()` crea la carpeta si no existe.
- `usuario_actual(config)` = `config["usuario"]`, o la variable `USERNAME`, o `"usuario"`.
- `recurso(nombre)` = `<_MEIPASS o raíz>\rvp\recursos\<nombre>` (PyInstaller).

#### Base de datos: SQLite (`datos.py`)

- Archivo: `<carpeta_datos>\revision_planos.db`.
- Conexión: `sqlite3.connect(..., check_same_thread=False)`, `row_factory = sqlite3.Row` y `PRAGMA foreign_keys = ON`.
- `ESQUEMA_VERSION = 2`.

**Esquema completo (constante `ESQUEMA`)**

**`meta`**

| Columna | Tipo |
|---|---|
| `clave` | TEXT PRIMARY KEY |
| `valor` | TEXT |

Filas usadas: `esquema` = `'2'` y `predeterminada_dm` = `'1'`.

**`proyectos`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `nombre` | TEXT NOT NULL |
| `codigo` | TEXT DEFAULT '' |
| `descripcion` | TEXT DEFAULT '' |
| `activo` | INTEGER DEFAULT 1 |

**`listas`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `nombre` | TEXT NOT NULL |
| `descripcion` | TEXT DEFAULT '' |
| `activa` | INTEGER DEFAULT 1 |
| `predeterminada` | INTEGER DEFAULT 0 |

**`criterios`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `lista_id` | INTEGER NOT NULL REFERENCES listas(id) ON DELETE CASCADE |
| `codigo` | TEXT NOT NULL |
| `tipo` | TEXT NOT NULL |
| `categoria` | TEXT NOT NULL |
| `descripcion` | TEXT NOT NULL |
| `prioridad` | TEXT NOT NULL |
| `activo` | INTEGER DEFAULT 1 |
| `parametros` | TEXT DEFAULT '{}' (JSON) |
| `orden` | INTEGER DEFAULT 0 |
| `fuente` | TEXT DEFAULT '' |
| `clasificacion` | TEXT DEFAULT '' |
| `nivel` | TEXT DEFAULT 'Automático' |
| `aplica` | TEXT DEFAULT 'EPH' |

**`analisis`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `codigo` | TEXT UNIQUE |
| `proyecto_id` | INTEGER |
| `lista_id` | INTEGER |
| `lote` | TEXT DEFAULT '' |
| `archivo_nombre` | TEXT |
| `archivo_ruta` | TEXT |
| `carpeta` | TEXT |
| `tipo` | TEXT |
| `hojas` | INTEGER |
| `numero_declarado` | TEXT DEFAULT '' |
| `revision_declarada` | TEXT DEFAULT '' |
| `disciplina` | TEXT DEFAULT '' |
| `notas` | TEXT DEFAULT '' |
| `usuario` | TEXT |
| `fecha` | TEXT |
| `duracion` | REAL |
| `estado` | TEXT DEFAULT 'Pendiente de validación' |
| `resultado` | TEXT |
| `puntaje` | INTEGER |
| `criticos` | INTEGER |
| `mayores` | INTEGER |
| `menores` | INTEGER |
| `no_verificables` | INTEGER |
| `total` | INTEGER |
| `datos_rotulo` | TEXT DEFAULT '{}' (JSON) |
| `capas` | TEXT DEFAULT '[]' (JSON) |
| `advertencias` | TEXT DEFAULT '[]' (JSON) |
| `resumen_ia` | TEXT DEFAULT '' |
| `ia_usada` | INTEGER DEFAULT 0 |
| `comentario` | TEXT DEFAULT '' |
| `altas` | INTEGER DEFAULT 0 |
| `medias` | INTEGER DEFAULT 0 |
| `bajas` | INTEGER DEFAULT 0 |
| `no_aplica` | INTEGER DEFAULT 0 |
| `numero_plano` | TEXT DEFAULT '' |
| `tipo_plano` | TEXT DEFAULT '' |
| `anterior_id` | INTEGER |

**`hallazgos`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `analisis_id` | INTEGER NOT NULL REFERENCES analisis(id) ON DELETE CASCADE |
| `numero` | INTEGER |
| `hoja` | INTEGER |
| `criterio_codigo` | TEXT |
| `categoria` | TEXT |
| `criterio` | TEXT |
| `prioridad` | TEXT |
| `resultado` | TEXT |
| `evidencia` | TEXT |
| `ubicacion` | TEXT |
| `caja` | TEXT (JSON de 4 números) |
| `recomendacion` | TEXT |
| `confianza` | INTEGER |
| `origen` | TEXT |
| `validacion` | TEXT DEFAULT 'Pendiente' |
| `comentario` | TEXT DEFAULT '' |
| `validado_por` | TEXT DEFAULT '' |
| `fecha_validacion` | TEXT DEFAULT '' |
| `certeza` | TEXT DEFAULT 'Observable' |
| `fundamento` | TEXT DEFAULT '' |
| `clasificacion` | TEXT DEFAULT '' |
| `consecuencia` | TEXT DEFAULT '' |
| `aprendizaje` | TEXT DEFAULT '' |
| `nivel` | TEXT DEFAULT 'Automático' |
| `plano` | TEXT DEFAULT '' |
| `zona` | TEXT DEFAULT '' |
| `cajas` | TEXT DEFAULT '' (JSON: lista de cajas redondeadas a 5 decimales) |

**`historial`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `analisis_id` | INTEGER |
| `fecha` | TEXT |
| `usuario` | TEXT |
| `accion` | TEXT |
| `detalle` | TEXT |

Acciones que se registran: «Análisis», «Reanálisis», «Validación», «Estado» y «Reporte» (solo el PDF desde la interfaz).

**`base_verdad`**

| Columna | Tipo |
|---|---|
| `id` | INTEGER PRIMARY KEY |
| `numero_plano` | TEXT NOT NULL |
| `hoja` | INTEGER DEFAULT 0 |
| `criterio_codigo` | TEXT NOT NULL |
| `resultado` | TEXT NOT NULL |
| `descripcion` | TEXT DEFAULT '' |
| `zona` | TEXT DEFAULT '' |
| `autor` | TEXT DEFAULT '' |
| `fecha` | TEXT DEFAULT '' |
| `archivo` | TEXT DEFAULT '' |

**Índices:**
- `ix_hallazgos_analisis` sobre `hallazgos(analisis_id)`;
- `ix_criterios_lista` sobre `criterios(lista_id)`;
- `ix_analisis_numero` sobre `analisis(numero_plano)`;
- `ix_verdad_numero` sobre `base_verdad(numero_plano)`.

**Orden de arranque de `BaseDatos.__init__`**
1. `_migrar_columnas_v1()`:
   - renombra `severidad` → `prioridad` en `criterios` y `hallazgos`;
   - agrega las columnas de `COLUMNAS_NUEVAS` que falten:
     - `criterios`: `fuente`, `clasificacion`, `nivel`, `aplica`;
     - `hallazgos`: `certeza`, `fundamento`, `clasificacion`, `consecuencia`, `aprendizaje`, `nivel`, `plano`, `zona`, `cajas`;
     - `analisis`: `altas`, `medias`, `bajas`, `no_aplica`, `numero_plano`, `tipo_plano`, `anterior_id`.
2. `executescript(ESQUEMA)`.
3. `_migrar()`:
   - versión: `meta.esquema`; si falta, 2 si la base está vacía y 1 si no;
   - si la versión es menor que 2, aplica `PRIORIDAD_V1` (Crítico → Alta, Mayor → Media, Menor → Baja, Informativo → Baja) y `RESULTADO_V1` («No cumple» → «Hallazgo»), vuelve a contar cada análisis y escribe `esquema = 2`.
4. Si `listas` está vacía, `crear_lista_predeterminada()` (lista v1, `predeterminada = 0`, IA-01 inactivo).
5. `_asegurar_listas_dm()`. A una lista DM existente la completa `_completar_lista_dm`:
   - inserta los puntos que faltan (por ejemplo B-10 y B-11);
   - actualiza `tipo`, `descripcion`, `prioridad`, `nivel` y `parametros` de un punto de `lista_dm.MIGRACIONES` **solo si conserva el tipo anterior**, es decir, si el usuario no lo editó.
6. `_retirar_lista_general()` (2.6.1): la lista v1 «Verificación general de planos» queda con `activa = 0` y `predeterminada = 0`; si no queda ninguna lista predeterminada activa, marca la de la Guía.

**Migraciones por versión: qué consta en el código**

| Versión | Cambio | Dónde |
|---|---|---|
| 2.0 | Esquema 2 (`ESQUEMA_VERSION`) y migración desde la v1 | docstring de `datos.py` |
| 2.3 | E-14: `dm_no_verificable` → `dm_cotas_escala` | comentario de `lista_dm.MIGRACIONES` |
| 2.7.4 | B-09: `dm_no_verificable` → `dm_plano_modelo` | comentario de `lista_dm.MIGRACIONES` |
| sin fecha | N-05: `dm_notas_contradictorias` → `dm_notas_duplicadas` | `lista_dm.MIGRACIONES` |
| 2.6.1 | Se retira la lista general de la v1 | `datos._retirar_lista_general` |

- B-10 y B-11 se agregan con el mecanismo general de «punto nuevo»; el código no dice en qué versión (el README dice 2.3).
- La columna `cajas` está en `COLUMNAS_NUEVAS`, sin versión en el código (el README dice 2.5).
- **2.7.4 `sello`, `cargos` y `pesos` no son columnas de SQL.** Son claves nuevas del JSON por hoja dentro de `analisis.datos_rotulo` (`motor.datos_hoja`). `referencia._sello` reconstruye el sello de los análisis anteriores con la evidencia del punto B-08.

**Funciones de `BaseDatos`**
- Códigos: `nuevo_codigo(prefijo="RVP")` → `PREFIJO-AAAAMMDD-HHMMSS`, con `-n` si se repite. Prefijos usados: RVP, JUEGO y LOTE (la interfaz arma el lote con `nuevo_codigo().replace("RVP","LOTE")`).
- Análisis:
  - `guardar_analisis` hace un INSERT dinámico con las claves de `datos`, inserta los hallazgos y registra «Análisis»;
  - `_insertar_hallazgos` guarda `CAMPOS_HALLAZGO` (24 campos), `caja` y `cajas` como JSON y, por omisión, `validacion = 'Pendiente'`;
  - `hallazgos()` devuelve `caja` como tupla y `cajas` como lista de tuplas, y agrega `severidad = prioridad` por compatibilidad con la v1;
  - `analisis(filtro)` busca con LIKE en `codigo`, `archivo_nombre`, `numero_declarado`, `numero_plano`, `proyecto` y `lote`, y ordena por `id DESC`;
  - `obtener_analisis` decodifica `datos_rotulo`, `capas` y `advertencias`;
  - `eliminar_analisis` borra la fila (los hallazgos caen en cascada) y su historial; **no borra la carpeta**.
- Revisiones anteriores:
  - `versiones(numero)` busca por `numero_plano` o `numero_declarado`, sin juegos;
  - `anterior(numero, archivo_nombre)` devuelve la primera versión con otro archivo.
- Conteos:
  - `pendientes_por_analisis()` cuenta los «Hallazgo» con validación «Pendiente»;
  - `estadisticas()`, `metricas_criterios()` y `validados()` sirven al aprendizaje.
- Listas: `listas`, `lista_predeterminada` (la activa con mayor `predeterminada` y menor `id`; si no hay, crea la v1), `criterios` (decodifica `parametros`), `guardar_lista`, `duplicar_lista`, `eliminar_lista`, `marcar_predeterminada`, `guardar_criterio`, `eliminar_criterio`, `exportar_lista`, `importar_lista` (JSON) y `restaurar_lista_dm`.
- Proyectos: `proyectos` y `guardar_proyecto`.
- Base de verdad: `guardar_verdad`, `borrar_verdad` y `verdad`.

#### Vocabulario y clases de datos (`modelos.py`)

**Valores permitidos**
- `PRIORIDADES` = Alta, Media, Baja.
- `RESULTADOS` = Hallazgo, No verificable, No aplica, Cumple.
- `CERTEZAS` = Observable, Inferencia, No verificable.
- `VALIDACIONES` = Pendiente, Confirmado, Descartado, Requiere datos.
- `NIVELES` = Automático, Asistido, Guarda.
- `CLASIFICACIONES`: RP, AX, NA, RT, HP, CP, PP, CV (con su descripción).
- `CATEGORIAS`: 23, de «A. Identificación» a «N. Calidad del texto», más las categorías de la v1 y «Inteligencia artificial».
- `DISCIPLINAS`: 8.
- `TIPOS_DIBUJO`: E, P, H.
- `ESTADOS` = «Pendiente de validación», «Validado», «Cerrado». **El código nunca asigna «Cerrado».**

**Caja:** `(x0, y0, x1, y1)` en fracciones de 0 a 1 de la hoja, con la y hacia abajo.

**Clases (`@dataclass`)**
- `Texto`: texto, caja, altura_mm, origen (pdf|ocr|dxf|idw), norm, fuente, rotacion, grupo, vista, fuera, palabras. Propiedades `cx`, `cy` y `alto`.
- `Hoja`: numero, ancho_mm, alto_mm, imagen, ancho_px, alto_px, textos, texto_vectorial, rotulo, rotulo_confianza, marco, datos_rotulo, revisiones, espacio_revisiones, vistas, anotaciones, lineas, circulos, tablas, notas, tolerancias, simbolos, cotas, globos, imagen_ocr, capa_ocr, celdas, bloques, lectura, detecciones, partes y ocr_contraste.
- `Documento`: ruta, nombre, tipo (pdf|imagen|dxf|idw), hojas, capas, info_dxf, advertencias, fuentes, pdf_generado.
- `Hallazgo`: los mismos campos que la tabla. Por omisión `confianza = 80`, `origen = "Regla"`, `certeza = "Observable"` y `nivel = "Automático"`.

**Funciones**
- `conteo()` suma por prioridad los «Hallazgo» y cuenta aparte «No verificable», «No aplica» y «Cumple», **sin contar los descartados**.
- `resumen()` devuelve:
  - «Con hallazgos de prioridad alta» si hay altas;
  - «Con hallazgos» si hay alguno;
  - «Sin hallazgos detectados» si no hay ninguno.

#### JSON por hoja en `analisis.datos_rotulo` (`motor.datos_hoja`)

Claves:
- Cajetín: `campos` (clave → valor), `cajetin` (cada campo con su origen), `revisiones`, `espacio_revisiones`.
- Hoja: `tamano` («A × B mm»), `texto` («Inventor (.idw)», «vectorial», «OCR» o «sin texto»), `origen_texto`, `rotulo_confianza`, `tipo_plano`, `unidades`, `unidades_origen`, `unidades_lectura`.
- Contenido: `vistas`, `tablas`, `notas`, `tolerancias`, `cotas` (cantidad), `globos` (cantidad), `globos_lista` (más los del detector con `detector: True` y `confianza`), `simbolos` (conteo por tipo), `simbolos_lista`.
- Lectura: `zonas`, `orientacion`, `partes`, `lectura`, `capa_ocr`.
- Verificación: `verificacion` (`{datos, cotas}` de `verificacion.de_hoja`).
- **2.7.4:** `sello` (`{texto, caja}`), `cargos` (`reglas_dm.cargos_de_firmas`: `{revisado | presentado | aprobado: cargo}`) y `pesos` (`reglas_dm.pesos_escritos`).
- `contraste.anotar_datos` agrega `ocr` (`{texto, estado, parecido}`) a cada dato y `contraste` (`{hecho, total, partes, complemento}` o `{hecho: False, motivo}`).

En un juego, cada miembro guarda solo `{campos: {numero_plano, titulo}, revisiones: [], tamano: "", texto: nombre, rotulo_confianza: 0}`.

#### `modelo.json` (`modelo_plano.py`, `VERSION = 2`)

Estructura general: `{"version": 2, "nombre", "tipo", "fuentes", "hojas": [...]}`.

Cada hoja lleva:
- `numero`, `ancho_mm`, `alto_mm`, `imagen` (solo el nombre), `texto_vectorial`, `rotulo`;
- `textos` como `[texto, caja, altura, fuente, grupo, vista, fuera, origen, giro]`;
- `vistas` (con `pieza` y `escala_equivalente`), `cotas`, `tablas`, `notas`, `tolerancias`, `datos_rotulo`, `revisiones` (sin caja), `simbolos`, `globos`, `marco`, `capa_ocr`, `lectura`, `partes`;
- además lo que agrega `motor` (`tipo_plano`, `zonas`, `unidades`, `orientacion`, `cajetin`).

`a_json` redondea a 5 decimales, convierte numpy a tipos nativos y NaN a `null`.

#### Estructura de carpetas

```
%LOCALAPPDATA%\RevisionPlanos\
  configuracion.json
  certificados_windows.pem        (solo si se usa la IA: ia._certificados_windows)
  datos\                          (carpeta_datos, configurable)
    revision_planos.db
    analisis\
      RVP-AAAAMMDD-HHMMSS[-n]\
        <copia del archivo original>      (shutil.copy2; «Abrir plano original» abre esta copia)
        modelo.json
        hojas\hoja_NNN.png                (render en gris; documento._render, dpi_render)
        hojas\ocr_NNN.png                 (imagen de mayor resolución para el OCR, si se usa)
        hojas\<stem>.pdf                  (PDF reconstruido de un .idw)
        hojas\ampliado_NNN\<campo>.png    (solo con la lista v1: criterios._ocr_ampliado)
        anotadas\hoja_NNN.jpg             (vision.anotar; JPEG de calidad 85)
        simbolos\hoja_NNN.png             (solo con lista DM y símbolos del detector o soldaduras vectoriales)
        comparacion\hoja_NNN.png          (L-03, comparar.py, si hay una revisión anterior)
      JUEGO-AAAAMMDD-HHMMSS\
        hojas\hoja_NNN.png                (primera hoja de cada miembro)
        anotadas\hoja_NNN.jpg
```

Reportes:
- Interfaz: el diálogo propone `Revision_{stem}_{codigo}.pdf` o `.xlsx` en `carpeta_resultados`, o en `~\Documents` si está vacía. La interfaz **no genera Markdown**.
- CLI: `Revision_{stem}.pdf/.xlsx/.md`, `Revision_juego_{lote}.*` y `resumen_analisis.json`.

---


### 8.3 Validación del revisor y aprendizaje

#### Validación en la interfaz (`ui\hallazgos.py`, `_validar`)

- Botones:
  - **Confirmar**: estilo «peligro», tooltip «El hallazgo es correcto y debe atenderse».
  - **Descartar**: estilo «exito», tooltip «…indique el motivo: sirve para mejorar la regla».
  - **Requiere datos**: tooltip «No se puede decidir sin información adicional».
  - **Pendiente**: tooltip «Deshace la decisión».
- El comentario (`QLineEdit` con el texto «Motivo de la decisión (obligatorio para descartar o pedir datos)») es **obligatorio para «Descartado» y «Requiere datos»**. Sin él aparece el error «Indique el motivo en el comentario: queda en el registro de decisiones y ayuda a mejorar la regla.»
- `db.validar(id, validacion, comentario, usuario)`:
  - actualiza `validacion`, `comentario`, `validado_por` y `fecha_validacion` (`%Y-%m-%d %H:%M:%S`). También lo hace al volver a «Pendiente»;
  - registra en `historial` la acción «Validación» con el detalle «Hallazgo {numero}: {validacion} — {comentario}».
- Después:
  - `motor.recalcular`;
  - si no quedan «Hallazgo» pendientes y el estado es «Pendiente de validación», `cambiar_estado(..., "Validado", "Todos los hallazgos fueron validados.")`, que registra «Estado». Volver un hallazgo a «Pendiente» **no** devuelve el estado anterior: no hay código para eso;
  - se refrescan el encabezado, la lista, las cotas (la comprobación «Fracción» sigue a la validación del E-06), la hoja y la lista de planos.
- Los descartados:
  - no cuentan en el resumen;
  - en el visor se dibujan con línea discontinua y opacidad 120;
  - no aparecen en las hojas anotadas del reporte;
  - van en la sección «Descartados en la validación» con su motivo.

#### `aprendizaje.py`: inactivo

Ningún módulo lo importa. El README dice que la pantalla «Aprendizaje» se quitó en la 2.6. Funciones:
- `exportar_decisiones(db, ruta)`: Markdown «DECISIONES PROPUESTAS…» a partir de `db.validados()`.
  - Tabla de 10 columnas: ID `DP-###` | Caso/rev | Hallazgo (evidencia[:200]) | Propuesta (recomendación[:160]) | Decisión del senior | Motivo | Fuente | Cambio realizado («PENDIENTE») | Criterio afectado | Responsable y fecha.
  - Fichas candidatas `CC-###`: con 2 o más descartados propone ajustar la regla (hasta 5 motivos); con 2 o más confirmados y 0 descartados, propone un criterio validado.
- `plantilla_verdad(ruta, criterios, planos)`:
  - Excel con la hoja «Base de verdad» y `COLUMNAS_VERDAD`: Número de plano, Hoja, Código, Punto de la lista, Nivel, Resultado del senior, Descripción del hallazgo, Zona (vista, detalle, tabla), Revisor, Fecha;
  - lista desplegable en F con `RESULTADOS_VERDAD` (Hallazgo, Cumple, No aplica, No verificable);
  - anchos 16, 6, 8, 70, 11, 18, 60, 24, 16, 12, y una hoja «Instrucciones».
- `importar_verdad`: lee la plantilla y, si `reemplazar`, borra los datos previos de cada plano antes de guardar.
- `comparar_verdad`: por plano y su análisis más reciente cuenta detectados, omisiones, falsas alarmas, coincidencias y hallazgos «sin evaluar por el senior».
  - sensibilidad = d/(d+o) y precisión = d/(d+f), redondeadas a 3 decimales.
- `exportar_comparacion`: Excel «Comparación» con anchos 16, 24, 22, 30, 30, 30, 18, 40.

La tabla `base_verdad` y las funciones de `BaseDatos` siguen existiendo, pero en 2.7.4 nadie las llama.

---


---

## 9. Reportes generados

### 9.1 Resumen

| Formato | Quién lo genera | Contenido |
|---|---|---|
| PDF (A4 apaisado, PyMuPDF `fitz.Story`) | Botón «Reporte PDF» y línea de comandos | Lleva aviso, resumen sin dictamen, información general bilingüe, partes del plano, cajetín y fechas, cotas para revisar o con dudas, hallazgos activos, «lo que aprende el autor», no comprobado, aciertos, no aplica, descartados, lista aplicada y datos leídos por hoja. Siguen el método y los límites, el historial y una imagen por hoja con los hallazgos numerados (y la comparación con la revisión anterior, si la hay). |
| Excel (openpyxl) | Botón «Excel» y línea de comandos | Hasta 14 hojas: Resumen, Información general, Hallazgos (24 columnas, todos los resultados), Partes del plano, Lectura de las hojas, Cajetín y fechas, Revisiones, Cotas (todas), Tablas, Notas, Vistas, Globos y símbolos, Contraste OCR e Historial. |
| Markdown | **Solo la línea de comandos** | Sigue la plantilla `06_resultados/_plantilla/REVISION_PLANTILLA.md` de la base de conocimiento: alcance, información general, entrada con SHA-256, fuentes consultadas, método, datos del cajetín, hallazgos, «lo que aprende el autor», aciertos, no comprobado, preguntas al senior, lista aplicada y anexo de descartados. |
| `resumen_analisis.json` | Línea de comandos | Una entrada por plano y por juego con conteos y rutas de los reportes. |
| Hojas anotadas (`anotadas/hoja_NNN.jpg`) | Cada análisis | JPEG de calidad 85 con los recuadros y números de los «Hallazgo» no descartados (`vision.anotar` + `marcas.disponer`). |

### 9.2 Detalle de cada formato: secciones, tablas y columnas

Fuente: inventario del código de `reporte.py` y `referencia.informacion_general`.

Bibliotecas: **PyMuPDF (`fitz`)** para el PDF (`fitz.Story`, `fitz.DocumentWriter`, `fitz.Archive`, `paper_rect`), **openpyxl** para el Excel (`Workbook`, estilos, `get_column_letter`, `ILLEGAL_CHARACTERS_RE`) y la biblioteca estándar (`hashlib`, `html`, `json`, `re`, `collections`). El Markdown se escribe como texto plano.

#### Constantes

**Colores**
- `COLOR_PRIORIDAD`: Alta #C00000, Media #D9640A, Baja #B38600.
- `COLOR_RESULTADO`: alta #C00000, «Con hallazgos» #B38600, «Sin hallazgos» #38761D.
- `COLOR_LECTURA`: Leída #38761D, Con dudas #D9640A, No encontrada #C00000, No aplica #9AA5B1.
- `COLOR_DATO`: Correcto #38761D, Revisar #C00000, Con dudas #D9640A, Sin dato #6B6B6B, Sin comprobaciones #9AA5B1.
- `COLOR_OCR`: Coincide #38761D, Parecido #7F4F00, Difiere #C00000, Sin lectura #6B6B6B.
- `AZUL = "#003E6C"`.

**Textos fijos:** `AVISO`, `LIMITES` (5 viñetas), `NOTA_PARTES`, `NOTA_GENERAL`, `NOTA_DATOS`, `NOTA_COTAS` y `ORIGENES`.

**Página**
- `ANCHO_PAGINA = 770` pt (A4 apaisado menos márgenes de 36 pt).
- `RELLENO_CELDA = 12`, `ANCHO_DATOS = 430`, `ANCHO_RESUMEN = 770 − 430 − 36 = 304`.
- `_ancho()` pasa los porcentajes a puntos y les resta 12 pt; el mínimo es 8 pt.

**Paginador**
- `SEPARACION_BLOQUES = 4` pt.
- `LIBRE_BAJO_TITULO = 60` pt.
- `MAX_FILAS_PAGINA = 90`.
- `MAX_PAGINAS_BLOQUE = 30`.
- `MIN_ESPACIO = 12` pt.
- `CSS_BLOQUE = "body {margin-top:0; margin-bottom:0} p, ul, ol, table {margin-top:0}"`.

**Tablas leídas:** `PESO_COLUMNA` = item 5, revision 5, cantidad 6, fecha 9, parte 18, descripcion 40, observaciones 28, material 14, especificacion 18, plano 14, titulo 30; las demás, 12.

**Tipografía:** cuerpo `sans-serif` 9 pt #262626; tablas 7.5 pt; h1 16 pt; h2 12 pt. Las celdas no llevan fondo, para evitar las franjas que MuPDF dibuja mal; el encabezado va en azul con raya de 1.5 px y cada fila con una raya gris #D9D9D9.

#### Qué filtra cada formato

- `separar()` arma cinco grupos:
  - activos = «Hallazgo» no descartados;
  - no verificables no descartados;
  - todos los «No aplica»;
  - «Cumple» no descartados;
  - descartados.
- **Sección Hallazgos del PDF y del MD**: solo los activos. El Excel trae **todos** los resultados.
- **Cotas**: el PDF y el MD listan solo «Revisar» y «Con dudas»; el PDF corta en 200 filas. El Excel las trae todas.
- **Contraste OCR**: el PDF y el MD muestran por hoja solo «Difiere» y «Parecido». El Excel trae todos los datos comparados de las hojas con contraste hecho.
- **Hojas anotadas**: solo los «Hallazgo» no descartados (`motor._anotar`).
- **Tablas leídas en el PDF**: hasta `max_filas = 300` filas por tabla («…y N filas más (el Excel trae todas)»).
- **Advertencias**: hasta 40.
- **Notas fuera del papel** (`fuera`): no se listan.

`con_fracciones(cotas, hallazgos)` (el README lo atribuye a la 2.7.2; el código no lo fecha) agrega a cada cota en fracciones de pulgada la comprobación «Fracción» del punto E-06 de su hoja:
- `es_fraccion` excluye las notas de agujero, los niveles y las roscas (`RE_ROSCA`); los denominadores válidos están en `reglas_dm.fraccion_de_pulgada`;
- E-06 «Cumple» con «fracciones» en la evidencia → «Correcto»;
- E-06 «Hallazgo» descartado → «Correcto»;
- E-06 «Hallazgo» vigente → «Revisar», con el número del hallazgo.

El estado de la cota pasa a ser el peor según `ORDEN_ESTADO_COTA` = (Revisar, Con dudas, Correcto, Sin comprobaciones). Se calcula al mostrar o reportar y no cambia lo guardado.

#### PDF (`generar_pdf`)

**Página**
- `fitz.paper_rect("a4-l")`; área útil = página + (36, 40, −36, −36).
- Encabezado en (36, 24), 7 pt, gris 0.35: «{codigo} · {archivo}».
- Pie en (ancho−90, alto−16): «Página i de N».
- Metadatos: title «Revisión de plano {codigo}», subject = archivo, creator = `NOMBRE_COMPLETO`, author = usuario.
- Se guarda con `garbage=3` y `deflate=True`.
- La clase `Paginador` coloca cada bloque solo si cabe entero y busca por bisección el tramo de filas más largo que entra en la página. Repite el encabezado en cada página y evita las páginas repetidas sin fin de `fitz.Story`.

**Secciones, en orden** (`_html`)

1. **Encabezado**
   - «Revisión de plano»; línea «{NOMBRE_COMPLETO} {VERSION} · {codigo} · emitido el dd/mm/aaaa HH:MM · Estado: …»; recuadro `AVISO` (borde #D9640A).
   - Tabla «Dato / Valor» (40/60 %), con 13 filas: Archivo; Número de plano (cajetín); Título; Tipo de plano (E/P/H/L/juego); Unidades; Revisión declarada; Proyecto; Lista de verificación (perfil); Hojas; Formato de entrada; SHA-256 (16 hexadecimales y «…», leído por bloques de 1 MiB); Fecha de análisis; Analizado por.
   - Columna «Resumen (no es un dictamen)»: resultado en 15 pt; «Prioridad alta / Media / Baja»; «No verificables / No aplica / Cumple»; «Validados por el revisor: x de y»; Comentario.
2. **«Información general del plano / General drawing information»**: `NOTA_GENERAL` y la tabla Grupo | Dato / Item | Valor / Value (16/26/58 %). El grupo se escribe una sola vez.
3. **«Partes del plano: qué se leyó»** (si hay): `NOTA_PARTES` y la tabla Hoja | Parte | Estado | Cantidad | Origen | OCR (contraste) | Lectura | Qué se leyó | No se pudo leer | Puntos de la lista (4/8/6/6/8/9/8/26/11/14 %).
4. **«Cajetín y fechas: cada dato verificado»**: `NOTA_DATOS` y la tabla Hoja | Dato (bilingüe) | Valor leído | Origen | OCR (contraste) | Estado | Comprobaciones (5/13/18/10/13/8/33 %).
5. **«Cotas»**: `NOTA_COTAS` y `resumen_cotas`. Si hay cotas para revisar, la tabla Hoja | Cota | Tipo | Estado | Origen | Comprobaciones (5/18/10/8/11/48 %).
6. **«Hallazgos (n)»**: # | Ubicación | Evidencia observada | Consecuencia | Fundamento | Corrección propuesta | Prioridad | Certeza | Validación (3/12/27/13/10/15/6/7/7 %). Si no hay: «Sin hallazgos activos.»
7. **«Lo que aprende el autor»**: viñetas, sin repetir, tomadas de los activos.
8. **«No comprobado y revisión manual (n)»**: # | Ubicación | Punto | Qué falta o qué revisar | Certeza (4/14/30/44/8 %).
9. **«Aciertos y verificaciones que cumplen (n)»**: Hoja | Punto | Evidencia (6/40/54 %).
10. **«No aplica (n)»** (si hay): Punto | Motivo (10/90 %).
11. **«Descartados en la validación (n)»** (si hay): # | Punto | Evidencia | Motivo | Validado por.
12. **«Lista de verificación aplicada»**: Bloque | Cumple | Hallazgo | No verificable | No aplica (por `categoria`).
13. **Por cada hoja** (salvo en un juego), «Datos leídos · hoja n»:
    - líneas de `lineas_lectura`: tamaño y texto; unidades con su origen; zonas del marco; orientación; lo leído (cotas, globos y los del detector, símbolos); lectura OCR (fuente, ppp, celdas, textos girados, imágenes pegadas, capa de otro OCR); «Lectura OCR de contraste…» con el resumen por parte, o el motivo por el que no se hizo;
    - **Cajetín**: Campo | Valor | Origen (22/48/30 %);
    - párrafo «Revisiones:» con el espacio de revisiones;
    - **Tabla de revisiones**: Rev. | Fecha | Descripción | Responsables | Origen (6/12/40/27/15 %);
    - cada tabla leída con sus propias columnas (anchos de `anchos_tabla`), o «…: sin filas (columnas: …)»;
    - **Notas**: Bloque | N.º | Nota | Origen (15/6/64/15 %), con las subnotas sangradas;
    - **Tolerancia general**;
    - **Vistas**: Vista (y lo escrito debajo del título) | Tipo | N.º / pieza | Referencia | Escala escrita | Equivale a | Escala real (CAD) | Origen | Fuera de la hoja (29/10/7/10/11/7/8/12/6 %);
    - **Globos y símbolos**: Objeto | Número / dato | Veces | Referencia | Origen | Confianza (25/22/7/18/18/10 %). Las filas iguales se agrupan con «Veces» y se queda la confianza menor (`filas_objetos_agrupadas`);
    - **«Contraste con el OCR: n dato(s)…»**: Parte | Dato | Texto del PDF | Lo que lee el OCR | Resultado (13/17/30/30/10 %);
    - párrafo «Cotas leídas (n; origen…)».
14. **«Método de lectura y límites de la revisión»**: método según el tipo (idw, pdf, imagen, dxf o juego) y los 5 `LIMITES`. Luego «Observaciones del procesamiento» (hasta 40).
15. **«Revisión complementaria con IA»**, solo si hay `resumen_ia`.
16. **«Historial»**: Fecha | Usuario | Acción | Detalle (14/14/12/60 %).
17. **Imágenes**, cada una en una página nueva:
    - «Hoja n — hallazgos señalados» (en un juego, el nombre del plano), con ancho `min(740, 430·ancho/alto)`;
    - «Comparación con la revisión anterior · hoja n», con «Rojo: eliminado. Azul: agregado.» y ancho 740.

#### Excel (`generar_excel`)

Formato común de cada hoja (`_libro_hojas`):
- encabezado en negrita blanca sobre #003E6C, con ajuste de texto;
- celdas alineadas arriba con ajuste de texto y borde inferior delgado #D9D9D9;
- `freeze_panes = "A2"` y `auto_filter` si hay filas;
- `_celda_excel` quita los caracteres ilegales y pasa listas y diccionarios a texto.

Hojas, en orden:

| # | Hoja | Columnas | Anchos | ¿Siempre? |
|---|---|---|---|---|
| 1 | Resumen | Dato, Valor. Filas: Código, Archivo, Número de plano, Tipo de plano, Proyecto, Revisión declarada, Lista de verificación, Hojas, Fecha de análisis, Analizado por, Estado, Resumen, Prioridad alta, Prioridad media, Prioridad baja, No verificables, No aplica, Comentario, Aviso | 28, 90 | sí |
| 2 | Información general | Grupo, Dato, Item, Valor / Value | 24, 30, 30, 110 | sí |
| 3 | Hallazgos | #, Plano, Hoja, Zona, Código, Bloque, Punto, Resultado, Prioridad, Certeza, Nivel, Evidencia, Consecuencia, Fundamento, Clasificación, Corrección, Aprendizaje, Ubicación, Confianza, Origen, Validación, Comentario, Validado por, Fecha validación (24 columnas, todos los resultados) | 5, 22, 9, 14, 8, 18, 40, 13, 9, 12, 11, 60, 30, 26, 8, 36, 30, 22, 9, 8, 12, 30, 14, 18 | sí |
| 4 | Partes del plano | Hoja, Parte, Estado, Cantidad, Origen, OCR (contraste), Lectura, Qué se leyó, No se pudo leer, Puntos de la lista | 6, 18, 16, 16, 22, 30, 30, 80, 36, 40 | si hay |
| 5 | Lectura de las hojas | Hoja, Lectura | 6, 140 | si no es un juego |
| 6a | Cajetín y fechas | Hoja, Grupo, Dato, Valor leído, Todos los valores, Origen, OCR (contraste), Estado, Lectura, Comprobaciones, Puntos de la lista | 6, 16, 22, 34, 30, 20, 30, 12, 34, 80, 14 | si hay datos verificados |
| 6b | Cajetín (alternativa para análisis anteriores) | Hoja, Campo, Valor, Todos los valores, Origen | 8, 22, 60, 30, 20 | si no |
| 7 | Revisiones | Hoja, Rev., Fecha, Descripción, Responsables, Origen | 6, 8, 14, 60, 40, 20 | si no es un juego |
| 8 | Cotas | Hoja, Cota, Tipo, Tolerancia, Estado, Frente a lo dibujado (Coincide / No coincide / No se compara), Origen, OCR (contraste), Comprobaciones | 6, 30, 14, 14, 12, 16, 20, 30, 90 | si hay |
| 9 | Tablas | Hoja, Tipo, Título, Ítem/Rev., Cant., Parte/Plano, Descripción, Material, Especificación, Revisión, Fecha, Otros datos, Origen | 6, 12, 30, 8, 6, 18, 40, 20, 30, 8, 12, 60, 20 | sí |
| 10 | Notas | Hoja, N.º, Nota, Subnota de la nota, Bloque, Origen | 6, 8, 100, 10, 24, 20 | si hay |
| 11 | Vistas | Hoja, Vista, Rótulo leído, Leyenda, Tipo, N.º / pieza, Plano de referencia, Escala escrita, Equivale a, Escala real (CAD), Lectura de la escala, Origen, Fuera de la hoja | 6, 36, 40, 24, 16, 9, 18, 14, 10, 12, 20, 20, 10 | sí |
| 12 | Globos y símbolos | Hoja, Objeto, Número / dato, Referencia, Origen, Confianza (uno por uno, sin agrupar) | 6, 30, 20, 18, 20, 10 | si hay |
| 13 | Contraste OCR | Hoja, Parte, Dato, Texto del PDF, Lo que lee el OCR en su zona, Resultado, Parecido (%) | 6, 18, 30, 60, 60, 12, 10 | si hay contraste hecho |
| 14 | Historial | Fecha, Usuario, Acción, Detalle | 20, 16, 14, 80 | sí |

El estado del contraste lo da `contraste.py`: «Coincide» con un parecido de 0.88 o más y «Parecido» con 0.68 o más (`MINIMO_COINCIDE`, `MINIMO_PARECIDO`).

#### Markdown (`generar_markdown`; solo lo usa el CLI)

Sigue la estructura de la plantilla de revisión del proyecto, en este orden:

1. Título `# REVISIÓN: {numero o archivo} · rev {rev o PENDIENTE} · {fecha[:10]}`.
2. Línea «Modo: REVISAR · Estado del informe: pendiente de validación del senior / validado · Generado por …» y el `> AVISO`.
3. **## 1. Alcance**: plano y hojas, tipo de dibujo, lista aplicada y «NO APLICA» (hasta 40).
4. **## Información general del plano / General drawing information**: `NOTA_GENERAL` y la tabla Grupo | Dato / Item | Valor / Value.
5. **## 2. Entrada**: Archivo | Revisión | SHA-256 | Hojas | Formato.
6. **## 3. Fuentes consultadas**: Fuente | Edición | Secciones/páginas consultadas, detectadas con los patrones de `DOCUMENTOS` sobre el `fundamento` (máx. 400 caracteres).
7. **## 4. Método de lectura y limitaciones**.
8. **## 5. Datos del cajetín (solo información técnica)**: Dato | Valor observado | Consistencia, con las filas Unidades (ver E-01), Escala (D-04), Proyección (B-05), Tolerancia general (B-04, 120 caracteres) y Revisión (L-01).
9. **### Partes del plano: qué se leyó**: 9 columnas, sin «OCR (contraste)».
10. **### Cajetín y fechas: cada dato verificado**: Hoja | Dato | Valor leído | Origen | Estado | Comprobaciones (sin OCR).
11. **### Datos leídos · hoja n**, por hoja salvo en un juego:
    - lectura;
    - Campo del cajetín | Valor | Origen;
    - revisiones;
    - tablas completas;
    - notas (las subnotas con «↳»);
    - vistas (8 columnas, sin las de fuera de la hoja);
    - globos y símbolos (6 columnas);
    - contraste (5 columnas).
12. **### Cotas**: Hoja | Cota | Tipo | Estado | Comprobaciones, solo «Revisar» y «Con dudas».
13. **## 6. Hallazgos**: ID | Hoja/vista/zona | Evidencia observada | Problema o duda | Consecuencia | Fundamento y referencia | Corrección propuesta | Prioridad | Certeza | Validación, más una línea de leyenda.
14. **## 7. Lo que aprende el autor**.
15. **## 8. Aciertos reutilizables** (hasta 40 «Cumple»).
16. **## 9. No comprobado**.
17. **## 10. Preguntas para el responsable / senior** (hasta 15 activos con certeza «Inferencia»).
18. **## 11. Lista de verificación aplicada**.
19. **## Anexo. Hallazgos descartados por el revisor**: ID | Punto | Evidencia | Motivo | Validado por.

#### «Información general» (`referencia.informacion_general`, la usan el PDF, el Excel, el MD y la pestaña)

Cada fila es `(grupo, español, inglés, valor)`. Un valor vacío se escribe «—».

**Plano / Drawing**
- Archivo / File
- Número de plano / Drawing No.
- Título / Title
- Equipo o proyecto / Equipment or project
- Hojas / Sheets
- Tipo de plano / Drawing type
- Formato de hoja / Sheet size: lo declarado y la medida, contra `criterios.FORMATOS` con ±6 mm
- Unidades / Units
- Escala del cajetín / Title block scale
- Escalas de las vistas / View scales
- Tolerancia general / General tolerance
- Fecha / Date
- Revisión vigente / Current revision

**Responsables / Responsible persons**
- Dibujado, Diseñado, Verificado, Revisado, Presentado y Aprobado por, con su cargo de `cargos` y «(firma)», o «en blanco / blank», o «no tiene casilla / no box»
- Sello de idoneidad / Professional seal
- Firmado / Signed

**Contenido / Content**
- Lista de partes / Parts list
- Materiales / Materials
- Peso / Weight: expresión `PESO` sobre notas, tablas, tolerancia, vistas y `pesos`
- Vistas / Views
- Cotas / Dimensions, con «n con tolerancia propia»
- Soldaduras / Welds
- Notas generales / General notes
- Normas citadas / Standards cited: expresión `NORMAS` (ISO, ASTM, AWS, ASME, ANSI, AISI, SAE, DIN, API, NEMA)

**Revisión / Review**
- Resultado / Result
- Hallazgos / Findings
- «Frente al plano modelo {PLANO_MODELO}» / Against the model drawing: la evidencia del punto B-09

Si todas las hojas coinciden se da un solo valor; si no, «Hoja 1: …; Hoja 2: …». En un juego solo aparecen Archivo y Análisis («Juego de planos: vea la información general de cada plano.»).

#### Funciones sin llamador en 2.7.4

- `generar_json`: JSON con `aplicacion`, `exportado`, `aviso`, `origenes`, `analisis` (24 claves), `advertencias`, `hojas` y `hallazgos`, con `indent=1`.
- `exportar_listado`: hoja «Análisis» con 17 columnas: Código, Fecha, Archivo, Número, Tipo, Proyecto, Lista, Rev., Hojas, Resumen, Alta, Media, Baja, No verif., Estado, Usuario, Lote.

---


---

## 10. Empaquetado y despliegue

### 10.1 Compilación (`build.ps1`)

`powershell -ExecutionPolicy Bypass -File build.ps1 [-SinRegresion]` hace siete pasos con `py -3.12`:

| Paso | Acción |
|---|---|
| 1/7 | Genera el ícono (`assets/crear_icono.py`: `rvp.ico` en tamaños 16 a 256 px y `rvp.png`) y los planos de ejemplo (`pruebas/generar_muestras.py`). |
| 2/7 | Corre `probar_motor.py` y `probar_fechas.py`. Si alguna falla, la compilación se detiene. |
| 3/7 | Corre `probar_idw.py` (31 planos contra la referencia). Si falla, **solo avisa**. |
| 4/7 | Corre la regresión completa `pruebas/regresion.py`, salvo con `-SinRegresion`. Si falla, la compilación se detiene. |
| 5/7 | Genera el manual (`docs/generar_manual.py`) con `QT_QPA_PLATFORM=offscreen` y `QT_QPA_FONTDIR=%WINDIR%\Fonts`. |
| 6/7 | Crea el ejecutable: `py -3.12 -m PyInstaller RevisionPlanos.spec --noconfirm --clean`. |
| 7/7 | Crea el instalador con `ISCC.exe instalador\RevisionPlanos.iss`. Busca Inno Setup 6 en `%LOCALAPPDATA%\Programs`, `Program Files (x86)` y `Program Files`. |

### 10.2 PyInstaller (`RevisionPlanos.spec`)

- **Modo:** ejecutable de ventana en una carpeta (`dist/RevisionPlanos`).
  - `console=False`, `upx=False`, `strip=False`;
  - ícono `rvp/recursos/rvp.ico`;
  - recurso de versión `instalador/version_info.txt`.
- **Punto de entrada:** `RevisionPlanos.py`, que llama a `multiprocessing.freeze_support()` y a `rvp.app.main()`.
- **Datos incluidos:** `rvp/recursos` (detector ONNX, OCR, diccionarios, ícono…) y `rvp/idw/inventorloader`, este como código fuente `.py` con su LICENSE GPL-2.0.
- **`hiddenimports`:**
  - módulos de `rvp` que se importan dentro de funciones: `ui.ventana`, `ui.analizar`, `ui.hallazgos`, `idw`, `reglas_dm`, `juego`, `aprendizaje`, `relectura`, `partes`, `fechas`, `cotas`, `verificacion`;
  - los de la lectura por partes v2.4: `base_texto`, `tablas`, `notas`, `vistas`, `acotado`, `globos`, `estructura`, `marco`, `unidades`, `orientacion`, `ocr`, `simbolos`, `detector`, `fuentes`;
  - los de la v2.5: `marcas`, `contraste`, `ortografia`;
  - además `rvp.idw.shims.*`, `fontTools.ttLib.tables.*`, `fontTools.ttLib`, `olefile` y `openpyxl.worksheet.datavalidation`.
  - `rvp.referencia` e `rvp.ingenieria` (2.7.4) **no** figuran. Si se importan de forma estática, PyInstaller los detecta igual; no consta que falten en el ejecutable.
- **`excludes`:** PyQt6, PyQt5, PySide2, tkinter, matplotlib, scipy, pandas, IPython, jupyter y los módulos de PySide6 WebEngine, 3D, Quick, Qml, Multimedia, Charts y DataVisualization.

### 10.3 Instalador (Inno Setup 6, `instalador/RevisionPlanos.iss`)

| Clave | Valor |
|---|---|
| AppName / AppVersion | «Revisión de Planos» / 2.7.4 |
| AppPublisher | Autoridad del Canal de Panamá |
| Carpeta de instalación | `{autopf}\Revision de Planos` |
| Privilegios | `PrivilegesRequired=lowest`, sin administrador. `PrivilegesRequiredOverridesAllowed=dialog` |
| Arquitectura y sistema | `x64compatible` (instala en modo de 64 bits); `MinVersion=10.0` |
| Compresión | `lzma2/max`, sólida; `WizardStyle=modern` |
| Idioma | Español (`Spanish.isl`) |
| Archivos | Todo `dist\RevisionPlanos\*`; `pruebas\muestras\*` → `{app}\Ejemplos`; `docs\Manual_de_usuario.pdf`; `rvp\idw\inventorloader\LICENSE` → `{app}\Licencias\InventorLoader_GPL-2.0.txt` |
| Accesos directos | En el menú Inicio: la aplicación, «Manual de usuario», «Planos de ejemplo» y «Desinstalar». En el escritorio, como tarea opcional |
| Al terminar | Ofrece abrir la aplicación (`postinstall`) |
| Salida | `salida\RevisionPlanos_Setup_2.7.4.exe` |

El instalador **no está firmado**: Windows muestra el aviso de SmartScreen. Firmarlo con el certificado de la ACP es el paso 12 del plan (`docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf`).

### 10.4 Lo que hay en `dist/` y `salida/`

- **`dist/RevisionPlanos/`:**
  - `RevisionPlanos.exe`: 9 931 585 B, 03/12/2026 18:19:55;
  - `_internal/`: bibliotecas y datos de PyInstaller. No se inventaría su contenido.
- **`salida/`:** 15 instaladores, uno por versión.

| Instalador | Tamaño (B) | Fecha |
|---|---|---|
| RevisionPlanos_Setup_1.0.0.exe | 87 336 468 | 12/10/2026 16:07 |
| RevisionPlanos_Setup_2.0.0.exe | 89 857 194 | 29/10/2026 17:39 |
| RevisionPlanos_Setup_2.1.0.exe | 93 841 980 | 30/10/2026 09:49 |
| RevisionPlanos_Setup_2.2.0.exe | 94 094 526 | 30/10/2026 13:26 |
| RevisionPlanos_Setup_2.3.0.exe | 94 435 652 | 02/11/2026 09:10 |
| RevisionPlanos_Setup_2.3.1.exe | 94 467 879 | 02/11/2026 10:13 |
| RevisionPlanos_Setup_2.4.0.exe | 93 420 514 | 11/11/2026 08:19 |
| RevisionPlanos_Setup_2.5.0.exe | 93 506 613 | 11/11/2026 13:54 |
| RevisionPlanos_Setup_2.6.0.exe | 92 828 839 | 11/11/2026 14:56 |
| RevisionPlanos_Setup_2.6.1.exe | 92 806 543 | 12/11/2026 08:46 |
| RevisionPlanos_Setup_2.7.0.exe | 92 816 275 | 23/11/2026 18:35 |
| RevisionPlanos_Setup_2.7.1.exe | 92 816 459 | 24/11/2026 13:16 |
| RevisionPlanos_Setup_2.7.2.exe | 92 827 899 | 25/11/2026 10:41 |
| RevisionPlanos_Setup_2.7.3.exe | 92 840 146 | 25/11/2026 15:52 |
| **RevisionPlanos_Setup_2.7.4.exe** | **92 902 452** | **03/12/2026 18:20** |

### 10.5 Requisitos

- **Para usar la aplicación:**
  - Windows 10 u 11 de 64 bits;
  - no hace falta administrador ni Python (`README.md`, «Instalación»; `docs/Manual_de_usuario.pdf` pág. 1);
  - el OCR usa el motor de Windows con el idioma configurado (por omisión es-MX, §8).
- **Para compilar:**
  - Python 3.12 con PySide6, PyMuPDF, OpenCV, NumPy, openpyxl, Pillow, olefile, fontTools y PyInstaller;
  - Inno Setup 6 (`README.md`, «Compilación y pruebas»).
- **Actualización:**
  - los análisis viven en `%LOCALAPPDATA%\RevisionPlanos\datos` y se conservan al actualizar (manual pág. 1);
  - la base de datos se migra sola: 2.3 agrega B-10 y B-11 y actualiza E-14; 2.5 agrega la columna `cajas`; 2.6.1 retira la lista v1; 2.7.4 cambia B-09 y N-05 (§8).
- **Licencia:** InventorLoader es GPL-2.0. Distribuir la aplicación fuera de la ACP obliga a cumplir esa licencia (`README.md`).

### 10.6 Respaldos (solo listado del contenido)

**`respaldo_v1.0.0_2026-10-29.zip`** (437 391 B; 73 entradas; 965 142 B sin comprimir; archivos del 12/10/2026). Contiene el código de la versión 1:
- `rvp/`: 15 módulos (`app`, `criterios`, `datos`, `documento`, `dxf`, `extraccion`, `ia`, `imagenes`, `modelos`, `motor`, `ocr`, `reporte`, `rutas`, `vision`, `__init__`) más 14 `.pyc`;
- `rvp/recursos/`: `ocr_windows.ps1`, `rvp.ico`, `rvp.png`;
- `rvp/ui/`: `comunes`, `configuracion`, `detalle`, `estilo`, `listas`, `nuevo`, `panel`, `proyectos`, `trabajador`, `ventana`, `visor`, `__init__`;
- `pruebas/`: `generar_muestras.py`, `probar_interfaz.py`, `probar_motor.py` y 5 muestras;
- `instalador/`: `.iss` y `version_info.txt`;
- en la raíz: `assets/crear_icono.py`, `RevisionPlanos.py`, `RevisionPlanos.spec`, `build.ps1`, `requirements.txt`, `README.md` y `generar_manual.py`.

**`respaldo_v2.3.1_2026-11-04.zip`** (5 234 070 B; 123 entradas; 7 210 262 B sin comprimir). Contiene:
- `rvp/`: 33 módulos, entre ellos `aprendizaje`, `cajetin`, `comparar`, `cotas`, `detector`, `fechas`, `fuentes`, `inventor`, `juego`, `lista_dm`, `modelo_plano`, `ortografia`, `partes`, `reglas_dm` (106 946 B), `relectura`, `simbolos`, `verificacion` y `zonas` (50 700 B);
- `rvp/idw/`: 51 entradas;
- `rvp/recursos/`: 8 entradas;
- `rvp/ui/`: 13 entradas, entre ellas `aprendizaje.py`, `detalle.py`, `listas.py`, `nuevo.py`, `panel.py`, `proyectos.py`;
- `pruebas/`: 12 scripts;
- además `docs/generar_manual.py`, `build.ps1`, `RevisionPlanos.spec`, `README.md` (19 349 B) y `RevisionPlanos.py`.

Al comparar los respaldos con la versión actual se ve cuánto creció el código. Por ejemplo, `reglas_dm.py` pasa de 106 946 B en la 2.3.1 a 223 653 B en la 2.7.4 (calculado de los tamaños).

---

## 11. Pruebas

### 11.1 Resumen

- **Organización:** las pruebas están en `pruebas/`. `pruebas/regresion.py` agrupa **18 pruebas**, cada una en su propio proceso. Con `--rapido` omite las 5 largas: interfaz, contraste, detector, PDF y escaneos frente al `.idw`.
- **Integración con la compilación:** `build.ps1` corre antes el motor y las fechas, que cortan la compilación si fallan, y `probar_idw.py`, que solo avisa. Después corre la regresión, que también corta.
- **Verdades usadas:**
  - transcripción a mano de 20 hojas de PDF reales (`pruebas/verdad`);
  - 4 hojas de control que no se usaron para ajustar (`entrenamiento/control/verdad`);
  - el `.idw` como referencia exacta de los PDF y de los escaneos simulados del juego 5029;
  - la lectura de FreeCAD como referencia del lector `.idw`.
- **Resultados registrados:**
  - la última corrida completa con log es `entrenamiento/tmp/build_261.log` (12/11/2026, versión 2.6.1): 14 pruebas, «TODO PASA», unos 820 s en total;
  - «Siguientes pasos» 2.7.0 (23/11/2026) informa «15 de 15 pruebas pasan»;
  - de la 2.7.4 hay carpetas temporales de pruebas del 03/12/2026 entre 18:04 y 18:18, justo antes del instalador de las 18:20. Su salida **no quedó guardada**, así que los números de `probar_yoke.py` (31) y `probar_ingenieria.py` (22) constan solo en el README y en el conteo del código.

### 11.2 Detalle por script

Fuente: inventario del código de `pruebas/` y de los registros en `entrenamiento/tmp/`.

#### `regresion.py`

**Funcionamiento**
- Corre cada prueba en un proceso propio (`sys.executable`, cwd = raíz).
- Entorno: `PYTHONIOENCODING=utf-8`, `TEMP` y `TMP` = `entrenamiento\tmp`, `QT_QPA_PLATFORM=offscreen`.
- Una prueba pasa si su código de salida es 0. Muestra sus N últimas líneas.
- Termina con 1 si alguna falla.

**Las 18 pruebas (en orden), con las líneas que muestra y si son largas**

| # | Prueba | Script | Líneas | Larga |
|---|---|---|---|---|
| 1 | fechas | `probar_fechas.py` | 1 | no |
| 2 | marcas de los hallazgos sobre la hoja | `probar_marcas.py` | 1 | no |
| 3 | títulos del cajetín y de la lista de partes | `probar_titulos.py` | 1 | no |
| 4 | número y espacio de las revisiones (6 formatos) | `probar_revisiones.py` | 1 | no |
| 5 | cotas (30 .idw) | `probar_cotas.py` | 2 | no |
| 6 | comprobación de fracción en las cotas (E-06) | `probar_fracciones.py` | 1 | no |
| 7 | juego 5029 (11 hallazgos) | `probar_dm.py` | 2 | no |
| 8 | Yoke Panquiaco (Inventor 2025, 2 hojas) | `probar_yoke.py` | 1 | no |
| 9 | ingeniería y ortografía | `probar_ingenieria.py` | 1 | no |
| 10 | Anexos 32-34 («45 comprobaciones») | `probar_partes.py` | 1 | no |
| 11 | PDF reales frente a su verdad | `probar_reales.py` | 17 | no |
| 12 | motor de punta a punta (muestras) | `probar_motor.py` | 2 | no |
| 13 | comparación de revisiones (L-03) | `probar_comparacion.py` | 1 | no |
| 14 | interfaz (capturas offscreen) | `probar_interfaz.py` | 1 | **sí** |
| 15 | lectura OCR de contraste (control 5184) | `probar_contraste.py --reales entrenamiento/control/reales --minimo 95` | 1 | **sí** |
| 16 | detector de símbolos | `probar_detector.py` | 2 | **sí** |
| 17 | PDF frente al .idw (10 planos) | `probar_pdf.py` | 6 | **sí** |
| 18 | escaneos frente al .idw (8 planos) | `probar_escaneo.py` | 6 | **sí** |

- `--rapido` omite las 5 largas (14 a 18) y corre las 13 restantes.
- Fuera de la regresión quedan `probar_idw.py`, `hallazgos_reales.py`, `pdf_sinteticos.py` y `generar_muestras.py`.
- `build.ps1` corre en este orden: `generar_muestras.py`, luego `probar_motor.py` y `probar_fechas.py` (cortan la compilación si fallan), luego `probar_idw.py` (solo da aviso) y por último `regresion.py` (corta la compilación si falla; se puede saltar con `-SinRegresion`).

**Corridas de regresión registradas** (en `entrenamiento\tmp\`)

| Archivo | Fecha | Pruebas | Resultado |
|---|---|---|---|
| `regresion_fusion1.log` y `regresion_fusion2.log` | 2026-11-05 | 7 | «TODO PASA» |
| `regresion_final.log` | 2026-11-11 08:16 | 11 | «TODO PASA» |
| `regresion_r2.log` | 2026-11-11 | — | vacío (0 B) |
| `regresion_261.log` | 2026-11-12 08:29 | — | pasó hasta «contraste» y se cortó con `UnicodeEncodeError` (cp1252) en el `print` de la propia regresión |
| `build_261.log` | 2026-11-12 08:46 | 14 | «TODO PASA»; suma de tiempos 820 s (calculado) |

- **No hay ningún log de una corrida con las 18 pruebas actuales.** revisiones, fracciones, yoke e ingeniería se agregaron después del 12/11.
- En `tmp` hay carpetas temporales de pruebas creadas el 2026-12-03 entre 18:04 y 18:18: cotas, dm, yoke, partes, reales, cmp, capturas, contraste, det, pdf, esc y prueba. El instalador 2.7.4 es de las 18:20. Esto sugiere una corrida justo antes de compilar (inferencia), pero su salida no quedó guardada.
- `README.md`: «~15 min» para la regresión completa.

#### Cada script

**`probar_fechas.py`**
- Qué valida: `rvp/fechas.py`, `documento.corregir_ocr` y `extraccion.PATRON_FECHA`.
- Cómo:
  - 20 casos con (día, mes, año) esperado y condiciones: corregida, ambigua, no ambigua, año corto, formato. Dos son fechas inválidas (31-SEP-2015, 29-FEB-2023).
  - 11 textos que no son fecha.
  - 3 correcciones de OCR dentro del texto.
  - 5 patrones estrictos.
- **39 comprobaciones** (20 + 11 + 3 + 5, conteo del código). Coincide con «39» de README.
- Pasa si ninguna falla.
- Resultado: «PASA» en `regresion_fusion1/2`, `final`, `261` y `build_261.log`; el detalle no se registra.

**`probar_marcas.py`**
- Qué valida: `rvp/marcas.py` (`de_la_hoja`, `disponer`) con 17 hallazgos simulados en una hoja de 2400 × 1600.
- Escenario: zonas iguales, zonas que se tocan, varias zonas, sin zona, de documento, de otra hoja, «Cumple», fuera del papel.
- 9 condiciones:
  - no marca los de otra hoja ni los «Cumple»;
  - marca el del documento;
  - todos los números tienen etiqueta;
  - no hay etiquetas encimadas;
  - ninguna etiqueta queda fuera de la hoja;
  - un solo recuadro del cajetín con [2, 3, 5, 7, 16];
  - el n.º 11 tiene 2 etiquetas;
  - la franja lleva {6, 13, 14, 15};
  - la franja queda sobre la hoja.
- Resultado (`regresion_261.log`): «15 hallazgos marcados, 7 recuadros, 12 etiquetas, 4 en la franja: todo correcto».

**`probar_titulos.py`**
- Qué valida (2.6.1):
  - la lista «general» inactiva y la predeterminada «Guía ACP 2025», en base nueva y en base anterior (4);
  - `tablas.TITULO_LISTA` acepta 4 títulos y rechaza «LISTA DE PLANOS» (5);
  - título y número del 5806-A-I-M-3828 (2).
- **11 comprobaciones.** Resultado: «PASA» en `build_261.log`, sin detalle.

**`probar_revisiones.py`**
- Qué valida (2.7.0): número de plano con su caja, espacio de revisiones ubicado, estado, revisión vigente.
  - Si la tabla está vacía, que su caja mida > 2,5 veces el encabezado.
  - En Draga AAZ, además, hoja «n DE 5», tamaño «A3» y que esas columnas no sean de la tabla.
- 6 formatos:

  | Archivo | Estado esperado |
  |---|---|
  | 5184-0002-M-0001 | tabla vacía |
  | 5029-201 | tabla vacía |
  | 5806-A-I-M-3828 | rev. 0 |
  | A-I-M-1000-3810 | AB1 |
  | Cocolí | solo casilla «UA» |
  | Draga AAZ | 5 hojas, tabla vacía |

- **62 comprobaciones** (calculado: 5 + 5 + 4 + 4 + 4 + 5 × 8). Las páginas las conté con PyMuPDF.
- No hay resultado registrado. README solo dice «seis formatos».

**`probar_cotas.py`**
- Qué valida:
  - 7 cotas de un texto (incluidas confusiones de OCR) y 3 textos que no son cota;
  - 6 cotas del 5029-203;
  - en los 30 `.idw`, la comparación con lo dibujado: pasa si las distintas son exactamente {206 «1 5/8», 207 «1 3/4», 210 «2 3/8»} y hay ≥ 300 que coinciden.
- **17 comprobaciones.**
- Resultado (`regresion_fusion1/2`, `final`, `261`): «319 coinciden, 3 no coinciden, 224 no se comparan».
- El encabezado del script y README dicen 318 coinciden.

**`probar_fracciones.py`**
- Qué valida (2.7.2): `reporte.con_fracciones`, `resumen_cotas` y `filas_cotas` con 9 cotas sintéticas.
- Estados del punto E-06: pendiente, confirmado, descartado, aceptado; roscas, notas de agujero, hoja sin E-06.
- **16 condiciones.** Sin resultado registrado.

**`probar_dm.py`**
- Qué valida:
  - analiza los 30 `.idw` de `Planos\Planos.zip` (excluye la copia) con la lista «Planos históricos» a 110 ppp, más el juego;
  - exige **11 hallazgos esperados**: M-02, M-06 ×2, M-05 y M-08 del juego; N-01 del 211; N-05 del 202; N-02 del 208 y del 200; N-04 del 201; B-04 del 218.
- Genera reportes del 5029-218 y del juego.
- Resultado: «11/11» en `build.log` (2026-10-30), `dm_estr.log`, `regresion_fusion1/2`, `final` y `261`.

**`probar_yoke.py`**
- Qué valida: análisis completo del «25119 - Yoke Panquiaco 2» (2 hojas) con la lista «Guía ACP 2025».
- Contenido de las **31 comprobaciones** (conteo del código; README dice 31 en la 2.7.4 y 18 en la 2.7.3):
  - hallazgos A-03, D-04, C-04, F-01, G-04;
  - ausencia de falsos en E-06, E-13, A-02, I-06;
  - 9 vistas en la hoja 2; 42 cotas en la hoja 2 y 9 en la hoja 1;
  - B-09 «Cumple»; información general bilingüe;
  - los hallazgos solo pueden ser {A-03, B-03, B-08, D-04, C-04, N-01};
  - F-08, E-17, N-05.
- Sin log de resultado: **solo README**.

**`probar_ingenieria.py`**
- Qué valida, sin analizar planos:
  - IT7 / IT11 / IT12;
  - desviaciones ISO 286 (H7, h6, JS7, H11 en pulgadas, g6 sin comprobar);
  - espesores de plancha (5);
  - tildes (6);
  - español o inglés;
  - prácticas del plano modelo «No aplica» y errores que siguen siendo «Hallazgo».
- **22 comprobaciones** (conteo del código, = README). Sin log: **solo README**.

**`probar_partes.py`**
- Qué valida: lectura por partes de los Anexos 32, 33 y 34 de la Guía (pp. 112-114), extraídos como PDF, a 150 ppp con la lista «Guía».
- El código tiene **42 comprobaciones**: Anexo 32 → 17, Anexo 33 → 15, Anexo 34 → 10.
- `README.md` y la etiqueta de `regresion.py` dicen **45**.
- Resultado: `tmp\partes_estr.log` (2026-11-04) registra 42 OK y 0 FALLA; «PASA» en todas las regresiones registradas.

**`probar_reales.py`**
- Qué mide: la lectura parte por parte de cada PDF de `pruebas\reales` frente a `pruebas\verdad\*.json`.
- Partes: cajetín, revisiones, responsables, lista de partes, tablas, notas, tolerancia, vistas, escalas, cotas, cotas de más, globos, zonas, símbolos, unidades.
- **No tiene criterio de aprobado: siempre devuelve 0.**
- Totales de `regresion_final.log` (2026-11-11, 18 PDF, antes del Yoke). Desarrollo «2.4.0»:

  | Parte | Resultado |
  |---|---|
  | Cajetín | 193/201 (96,0 %) |
  | Revisiones | 10/10 |
  | Responsables | 10/10 |
  | Lista de partes | 73/73 |
  | Tablas | 4/4 |
  | Notas | 162/162 |
  | Tolerancia | 6,8/7 |
  | Vistas | 120/120 |
  | Escalas | 118/118 |
  | Cotas | 812/816 (99,5 %) |
  | Globos | 175/175 |
  | Zonas | 188/188 |
  | Símbolos | 72/72 |
  | Unidades | 17/17 |
  | Cotas de más | 0/815 |

- Mediciones anteriores en `tmp`:
  - `reales_base.log` (12 PDF): cotas 242/544 y cajetín 63,4/141;
  - `reales_fusion1/2`, `reales_r2.log` (cotas 800/816, de más 24/826);
  - `r_5184dev*_*.log` (hojas 5184).
- Resultados del Yoke (dos hojas al 100 %, 9 y 42 cotas, 0 de más): **solo README**.

**`probar_motor.py`**
- Qué hace: corre las 5 muestras de `pruebas\muestras` con la lista «general» y genera PDF, Excel y Markdown.
- No tiene aserciones: pasa si no hay excepción.
- `tmp\probar_motor.log` (2026-11-05):

  | Muestra | Resultado |
  |---|---|
  | E-101 | baja 2 |
  | E-101 escaneado | sin hallazgos |
  | E-102 | media 7, baja 4 |
  | E-110 (DXF) | media 5, baja 11 |
  | Juego E-100 | media 1 |

**`probar_comparacion.py`**
- Qué hace: crea la revisión «B» del 5029-211 cambiando «9 7/16» por «9 1/2» y analiza las dos.
- Pasa si encuentra la revisión anterior y hay un L-03 «Hallazgo» con «9 1/2».
- `tmp\probar_comparacion.log`: anterior encontrada; 3 hallazgos L-03; OK.

**`probar_interfaz.py`**
- Qué hace, en PySide6 sin pantalla:
  - recorre las 3 pantallas;
  - analiza el 5029-206 y el 5029-218 como juego;
  - valida hallazgos (Descartado, Confirmado, Requiere datos);
  - recorre las pestañas;
  - abre el Anexo 32 escaneado y el 5184-0002-M-0003 (contraste);
  - abre análisis con formato de versiones anteriores (2) y genera sus 4 reportes;
  - elimina un análisis.
- 20 sentencias `assert`, que se evalúan 28 veces; 15 capturas.
- Resultado: «PASA» en `regresion_final` y `261`.

**`probar_contraste.py`**
- Qué mide: coincidencia del OCR de contraste por dato: Coincide, Parecido, Difiere, Sin lectura.
- Sin `--minimo` no tiene criterio. En la regresión: control 5184 con `--minimo 95` (falla si «Coincide» + «Parecido» < 95 %).
- «PASA» en `build_261.log`.
- Cifras: **solo README**:
  - desarrollo: 1 337 datos, 1 298 coinciden, 7 parecidos, 0 difieren, 32 sin lectura;
  - control: 353 datos, 337 coinciden, 5 parecidos, 1 difiere, 10 sin lectura.

**`probar_detector.py`**
- Qué hace:
  1. Escaneo simulado a 150 ppp del 5029-201 y del 5029-204 (desenfoque σ 0,7, ruido σ 8, contraste ×0,92 + 14, JPEG 70, semilla 0).
     - Cuenta las detecciones cuyo centro cae dentro de un objeto de Inventor del mismo tipo, con ±1,5 mm.
     - Mínimos de sensibilidad: globo 0,85, marco 0,7, dato 0,6.
     - Máximo de «sin objeto»: globo 0,1, marco 0,2, dato 1,0 (este último no se exige).
  2. Proyección dibujada en el 5029-211 (tercer/primer, vectorial y escaneada con semilla 1). Exige ángulo, origen y B-05 correctos (4 casos).
  3. Anexos 32 y 33: tercer ángulo y B-05 «Cumple» (2 casos).
- Resultado (`tmp\probar_detector.log`, 2026-11-05):

  | Caso | Resultado |
  |---|---|
  | 5029-201 globo | 75 de 76 (99 %); 102 detecciones, 1 sin objeto; 44 globos con número para H-02 |
  | 5029-204 marco | 9/9; 9 detecciones, 0 sin objeto |
  | 5029-204 dato | 5/5; 8 detecciones, 3 sin objeto (38 %) |
  | Proyección tercer | vector «Cumple» (Observable); detector 0,94 «Cumple» (Inferencia) |
  | Proyección primer | vector «Hallazgo»; detector 0,90 «Hallazgo» |
  | Anexo 32 | tercer 0,84; globo 9 |
  | Anexo 33 | tercer 0,37; globo 3, soldadura 4 |

- En las compilaciones del 30/10 el Anexo 33 daba globo 3 + simbolo_dato 1; en las del 2/11, globo 3.
- «PASA» en `regresion_final` y `build_261`.

**`probar_pdf.py`**
- Qué compara: el PDF vectorial frente a su `.idw`, en 10 planos de muestra (30 con `--todos`).
- Mínimos: campos 95 %, puntos 93 %, cotas 85 %. Excluye E-14 y L-03.
- `regresion_final.log`:
  - campos 90/90;
  - puntos 762/777 (98 %);
  - cotas 261/262 (100 %), el PDF leyó 265;
  - estructura 31/40.
- Antes, con `--todos` (2026-11-02):

  | Log | Campos | Puntos | Cotas | Resultado |
  |---|---|---|---|---|
  | `pdf1.log` | 213/270 | 2179/2389 | 335/530 | FALLA |
  | `pdf2.log` | 270/270 | 2234/2329 | 436/530 | FALLA |
  | `pdf3.log` | 270/270 | 2270/2329 | 471/530 (89 %) | OK |

**`probar_escaneo.py`**
- Qué compara: escaneo simulado a 200 ppp (semilla = longitud del nombre) frente al `.idw`, en 8 planos.
- Mínimos: campos 90 %, título 80 %, cotas 40 %.
- `regresion_final.log`:
  - campos 48/48;
  - título 65/65;
  - fechas reales 8/8;
  - cotas 132/184 (72 %), el escaneo leyó 159.
- Antes, `esc1/esc2.log` (2026-11-02, con mínimos 85/80/60): FALLA, con cotas 76 y 78 de 184.

**`probar_idw.py`** (no está en la regresión)
- Qué compara: `rvp.idw.leer_segmentos` frente a JSON de referencia hechos con FreeCAD.
  - Igualdad profunda; flotantes con tolerancia relativa 1e-9.
  - Exige además que FreeCAD sea el sustituto de `rvp.idw` y que no aparezcan archivos nuevos.
- Sus carpetas por defecto están en un *scratchpad* temporal.
- Resultado «31/31»: **solo README**.
- En las compilaciones del 2026-10-30 al 2026-11-12 hay tiempos de lectura (medio 1,16–1,33 s; total 36–41 s), sustituto «sí» y «sin archivos nuevos: sí», sin aviso. Por la lógica de `build.ps1`, eso implica código de salida 0 (inferencia).
- En `tmp\compilar\build*.log` (2026-11-24): «No hay archivos .idw en …» y WARNING. **Ya no puede correr con sus rutas por defecto.**

**`hallazgos_reales.py`**
- Vuelca los hallazgos de la lista «Guía» sobre `pruebas\reales`. Sin criterio (devuelve 0).
- Salidas en `tmp`: `hallazgos_fusion2.json/.log` (2026-11-05) y `hallazgos_final.json/.log` (2026-11-11: 18 PDF, 86-87 registros por PDF, incluidos «Cumple»).
- README: en el 5184-0002-M-0001 los hallazgos bajaron de 18 a 11.

**`pdf_sinteticos.py`**
- Genera, a partir de los PDF reales con capa de texto:
  - `mixto\`: todo el texto en trazos salvo el cajetín (x ≥ 0,62 y y ≥ 0,72 de la hoja), que queda en una capa invisible;
  - `capa_ilegible\`: capa invisible con las letras desplazadas 7 y las cifras 3.
- Salida en `tmp\sinteticos` (original, mixto y capa_ilegible: 12 cada una; mixto3: 4).
- Resultados (cajetín 136 → 130,8 → 108, etc.): **solo README**.

**`generar_muestras.py`**
- Genera las 5 muestras sintéticas:
  - `E-101_RevB.pdf`: A1, correcta, capas E-ELEC-TABLEROS y DEFPOINTS;
  - `E-102_RevB.pdf`: errores sembrados (sin aprobó, sello ni firmas; revisión B sin fecha; REV C; «BORRADOR»; «POR DEFINIR»; texto de 1,2 mm);
  - `E-101_RevB_escaneado.png`: 200 ppp;
  - `Juego_E-100_RevB.pdf`: 2 hojas; la lista cita E-103, que falta;
  - `E-110_RevA.dxf`: AC1015, capas, ATTRIB APROBO vacío, XREF.
- Los nombres de las muestras son ficticios.

**`herramientas\ver_pdf.py`**
- Herramienta para transcribir la verdad: comandos `info`, `texto`, `recorte` y `mosaico`.
- No modifica el PDF. No es una prueba.

#### Planos de prueba por carpeta

| Carpeta | Cantidad y tipo |
|---|---|
| `Planos\Planos.zip` | 31 `.idw`: los 30 del juego 5029 (Inventor 2009) + 1 «Copy of 5029-209» que las pruebas excluyen |
| `Planos\PDF` | 32 PDF: 30 reconstruidos desde los `.idw` + 1 juego completo de 30 planos + 1 Yoke Panquiaco |
| `pruebas\reales` (desarrollo) | 19 PDF (README habla de 18, antes del Yoke) |
| `pruebas\revisiones` | 1 PDF: Draga AAZ 1225-0017-M-0001 REV4 (5 hojas, ACP 2025); sin verdad JSON |
| `pruebas\muestras` | 5 sintéticas: 3 PDF, 1 PNG, 1 DXF (regeneradas el 2026-12-03 18:18) |
| `entrenamiento\control\reales` (control) | 4 PDF vectoriales del juego 5184-0002-M: 0002, 0006, 0010, 0014 |
| Guía ACP (PDF de la base de conocimiento) | pp. 112-114 = Anexos 32-34, extraídas al vuelo por `probar_partes`, `probar_detector` y `probar_interfaz` |

Detalle de los 19 PDF de `pruebas\reales`:
- 1 Yoke Panquiaco: vectorial, 2 hojas, ANSI B, español, pulgadas.
- 6 del juego 5184-0002-M (0001, 0003, 0007, 0009, 0011, 0013): vectoriales, ARCH D, español, pulgadas.
- 6 de la serie 5806-A-I-M-3828 a 3833: vectoriales, ANSI E, inglés, mm.
- A-I-M-1000-3810 y G-I-M-1000-3840: texto en trazos, contenido girado 270°, ANSI E.
- Plano de Cocolí: texto en trazos, carta, girado 90°.
- 3 escaneos:
  - Anexo 32: A3 escaneado a 300 ppp, binarizado;
  - Anexo 33: A3 impreso en A4, escaneado en color a 150 ppp;
  - Anexo 34: ARCH E1, con una capa de texto de otro OCR.

#### JSON de verdad

**`pruebas\verdad`**
- Contiene 20 JSON, más `PLANTILLA.json` y `LEEME.md`.
- `LEEME.md`: transcripción a mano; un asistente leyó y otro revisó, sin el senior; reglas de transcripción por parte.
- Archivos:
  - `25119 Yoke Panquiaco hoja 1.json`, `25119 Yoke Panquiaco hoja 2.json`;
  - `5184-0002-M-0001`, `-0003`, `-0007`, `-0009`, `-0011`, `-0013`;
  - `5806-A-I-M-3828-55_0` a `3833-55_0`;
  - `A-I-M-1000-3810_AB1`;
  - `Anexo 32 SK-55-17`, `Anexo 33 4005-0040-M-0001`, `Anexo 34 5807-421`;
  - `G-I-M-1000-3840_AB1`;
  - `Plano de ubicacion de equipos en Cocoli`.
- Totales (calculado): revisiones 10, ítems de lista 81, tablas 4, notas 174, vistas 136, cotas 867, globos 183, dudas registradas 337.
- Símbolos en la verdad:
  - proyección de tercer ángulo: Yoke (2 hojas) y Anexos 32 y 33;
  - soldaduras: Yoke hoja 1: 3; 5184-0003: 6; -0007: 6; -0009: 7; -0011: 1; -0013: 14; Anexo 33: 4;
  - 4 marcos GD&T y 4 datos en el 5806-3829;
  - rugosidad 28 a 44 en cuatro hojas 5806.

**`entrenamiento\control\verdad`**
- 4 JSON.
- Totales: lista 55, notas 23, vistas 34, cotas 138, globos 60, soldaduras 5, dudas 72.

#### Inconsistencias encontradas

1. **`probar_partes.py`:** el código tiene 42 comprobaciones (17 + 15 + 10, confirmado por `partes_estr.log`). README y la etiqueta de `regresion.py` dicen 45.
2. **`probar_cotas`:** el encabezado del script y README dicen 318 coinciden; los logs de la regresión, 319 (319 + 3 + 224 = 546).
3. **Con qué se entrenó el modelo:**
   - `rvp\detector.py` y `probar_detector.py` dicen que se entrenó con «las 30 hojas 5029»;
   - el modelo instalado es «validado», entrenado sin 6 hojas (`clases.json`), y el 5029-201 que usa `probar_detector` es una de las 6 de validación;
   - esas mismas 6 hojas eligieron la época y los umbrales.
4. **Umbrales:** los de PyTorch (log) no son los instalados (OpenCV). El `informe_validacion.json` actual lo sobrescribió `evaluar.py` y ya no guarda épocas, muestras ni historial.
5. **Corridas sin registro:** no hay registro de una regresión con las 18 pruebas actuales; `probar_idw.py` ya no tiene sus datos por defecto.
6. **Soldaduras del Anexo 33:** `LEEME.md` espera «unas 5»; la verdad JSON tiene 4. El detector por sí solo no halló ninguna (`LEEME.md`), pero `probar_detector.log` del 11/05 cuenta 4 soldaduras en la hoja. No consta si vienen de las detecciones `debil` confirmadas por `simbolos.py`.

---


---

## 12. Métricas cuantitativas

Cada cifra lleva su archivo de origen.
- «Solo README» = no hay un registro de ejecución que la respalde.
- «Log» = consta en un registro de ejecución.

En ninguna de estas mediciones intervino el revisor senior. Las verdades las transcribió a mano el desarrollo, con una lectura y una revisión independiente (`pruebas/verdad/LEEME.md`).

### 12.1 Lectura de PDF reales frente a la verdad transcrita (versión 2.4.0)

Fuentes:
- `README.md`, «Medición con planos reales»;
- desarrollo 2.4.0: log `entrenamiento/tmp/regresion_final.log` (11/11/2026);
- control: `entrenamiento/control/mediciones/*.log`;
- también `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` §1.

| Parte | Desarrollo 2.3.1 | Desarrollo 2.4.0 (18 PDF) | Control 2.3.1 | Control 2.4.0 (4 hojas 5184) |
|---|---|---|---|---|
| Cajetín (campos) | 80 de 201 (40 %) | **193 de 201 (96 %)** | 12,8 de 40 | **40 de 40** |
| Revisiones y responsables | 0 de 10 | 10 de 10 | — | — |
| Lista de partes (ítems) | 66 de 73 | 73 de 73 | 51 de 55 | 54 de 55 |
| Notas | 65 de 162 | 162 de 162 | 23 de 23 | 23 de 23 |
| Tolerancia general | 1,2 de 7 | 6,8 de 7 | 0 de 3 | 3 de 3 |
| Vistas / escalas | 42 / 19 de 120 / 118 | 120 / 118 | 6 / 4 de 34 | 34 / 34 |
| Cotas | 381 de 815 (47 %) | **812 de 816 (99,5 %)** | 53 de 138 | **138 de 138** |
| Cotas leídas de más | 619 de 1 000 | **0 de 815** | 174 de 227 | 0 de 139 |
| Globos | 136 de 175 | 175 de 175 | 55 de 60 | 60 de 60 |
| Zonas del marco | 90 de 188 | 188 de 188 | 36 de 36 | 36 de 36 |
| Símbolos | 44 de 72 | 72 de 72 | 11 de 16 | 14 de 16 |
| Unidades | 8 de 17 | 17 de 17 | 4 de 4 | 4 de 4 |

Del plano modelo «25119 - Yoke Panquiaco 2» (versión 2.7.3) solo hay datos del README: las dos hojas al 100 % en todas las partes medidas, con 9 y 42 cotas y 0 de más. No hay log.

### 12.2 Lectura OCR de contraste (2.5) — solo README

| PDF vectoriales | Datos | Coinciden | Parecidos | Difieren | Sin lectura |
|---|---|---|---|---|---|
| Desarrollo (12 hojas 5184 y 5806) | 1 337 | 1 298 (97 %) | 7 | 0 | 32 |
| Control (4 hojas 5184) | 353 | 337 (95 %) | 5 | 1 | 10 |

- **Hojas 5806 de AutoCAD:** con texto inclinado coinciden en el 99,9 %. El contraste suma de 4 a 8 s por hoja.
- **«Siguientes pasos» 2.7.0:** 96,9 % coincide o se parece.
- **Umbrales:** «Coincide» desde un parecido de 0,88 y «Parecido» desde 0,68 (`contraste.py`, `MINIMO_COINCIDE` y `MINIMO_PARECIDO`).

**PDF sintéticos** (`pruebas/pdf_sinteticos.py`; cifras solo del README):

| Parte | Original | Mixto | Capa ilegible |
|---|---|---|---|
| Cajetín | 136 / 136 | 130,8 / 136 | 108 / 136 |
| Lista de partes | 62 / 62 | 32 / 62 | 28 / 62 |
| Cotas | 773 / 774 | 466 / 774 | 482 / 774 |
| Globos | 139 / 139 | 116 / 139 | 120 / 139 |
| Zonas | 114 / 114 | 72 / 114 | 104 / 114 |
| Vistas | 95 / 95 | 69 / 95 | 69 / 95 |
| Notas | 119 / 119 | 34 / 119 | 40 / 119 |

### 12.3 PDF y escaneos frente al `.idw` (juego 5029)

| Dato | PDF vectorial (10 planos) | Escaneo simulado a 200 ppp (8 planos) | Fuente |
|---|---|---|---|
| Campos del cajetín | 90 / 90 (100 %) | 48 / 48 (100 %; 98 % en la 2.3.1) | log `regresion_final.log`; `README.md` |
| Puntos de la lista con el mismo resultado | 762 / 777 (98 %) | — | ídem |
| Cotas del `.idw` leídas igual | 261 / 262 (89 % en la 2.3.1) | 132 / 184 (72 %; 42 % en la 2.3.1) | ídem |
| Título / fechas reales | — | 65 / 65 palabras; 8 / 8 | log `regresion_final.log` |

### 12.4 Cotas frente a lo dibujado (E-14, 30 `.idw`)

- **Log de `probar_cotas.py`** (`regresion_final.log` y otros): **319 coinciden, 3 no coinciden y 224 no se comparan**, de 546 cotas.
- **`README.md`** dice «318 coinciden» y «318 + 3 de 546», y el encabezado del script también dice 318. Hay una diferencia de una cota entre el log y el README.
- **Manual (pág. 3):** 319 y 3.
- **Las 3 que no coinciden:**

  | Plano | Cota escrita | Dibujada | Escala |
  |---|---|---|---|
  | 5029-206 | «1 5/8» | 1 1/4 | 1:4 |
  | 5029-207 | «1 3/4» | 1 3/8 | 1:4 |
  | 5029-210 | «2 3/8» | 2 1/2 | 1:2 |

### 12.5 Detector de símbolos (red neuronal)

Fuentes: `rvp/recursos/detector/clases.json` (igual a `entrenamiento/modelos/informe_validacion.json`) y `entrenamiento/LEEME.md`.

- **Parámetros:** 860 250 entrenables, calculado de `red.py`. README y LEEME dicen «0,86 M».
- **Hojas de validación** (6 hojas 5029 degradadas):

  | Clase | Detectados | Falsas | AP50 |
  |---|---|---|---|
  | Globo | 101 / 102 | 1 | 0,999 |
  | Marco GD&T | 12 / 13 | 1 | 0,994 |
  | Símbolo de dato | 9 / 9 | 1 | 1,0 |

  Agregado (calculado): precisión 0,976, sensibilidad 0,984, F1 0,980.
- **Recortes sintéticos:** sensibilidad media 0,848, precisión 0,961, AP50 media 0,912 (calculado). La **soldadura** tiene sensibilidad **0,451**.
- **Hojas 5029 no vistas** (`README.md`): 101 de 102 globos, 12 de 13 marcos GD&T y 9 de 9 datos.
- **Anexos 32 y 33** (`entrenamiento/LEEME.md`): 12 globos y 2 símbolos de tercer ángulo; ninguna soldadura del Anexo 33.
- **Paridad OpenCV / PyTorch:** diferencia máxima 3,05 × 10⁻⁵.

### 12.6 Estado medido en la 2.7.0 (`docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` §1)

- **Número de plano:** 88 de 88 hojas. El censo de 88 hojas reúne 30 PDF y 31 `.idw` del juego 5029, 18 PDF reales, 4 de control 5184 y 5 de la Draga AAZ.
- **Espacio de revisiones ubicado:** 88 de 88.
  - 79 tablas vacías, 8 con revisiones y 1 con solo la casilla.
- **Análisis guardados del usuario:** 35 análisis con 38 hojas, 38 de 38 correctos.
- **Revisión vigente:** 10 de 10 hojas que la escriben.
- **Regresión:** 15 de 15 pruebas pasan.
- **Validación:** 0 hallazgos validados. En 35 análisis hay 502 hallazgos y 517 «no verificables», todos pendientes.
- **Rendimiento:**
  - 10 s por plano en promedio y hasta 26 s;
  - unos 5 min por un juego de 30 planos;
  - la hoja 1 de la Draga tiene 8 004 trazos.

### 12.7 Efecto de los cambios recientes (`README.md`)

- **2.7.1:** la tinta tapada por las marcas bajó 99 % a ×2 y 100 % a ×4 en las 8 zonas más chicas. Ningún número pisa a otro en 35 análisis.
- **2.7.2:** en 37 análisis del usuario, las cotas con la comprobación «Fracción» son exactamente las que cuenta E-06 en sus 48 hojas.
- **2.7.4:**
  - en 29 archivos del usuario, los hallazgos bajan de **866 a 718**;
  - en el plano modelo quedan **12 hallazgos**, todos errores.
- **2.4:** en el 5184-0002-M-0001, los hallazgos que nacían de malas lecturas bajaron de 18 a 11.
- **Piloto 5029 (2.0, 29/10/2026)** (`…/informes_aplicacion/LEEME.md`): el juego tuvo prioridad alta 2, media 5 y baja 3. Hay 30 planos con entre 0 y 1 alta, entre 3 y 8 medias y entre 3 y 7 bajas cada uno.

### 12.8 Tamaño del código y del producto (calculado de los tamaños de archivo)

| Elemento | Tamaño |
|---|---|
| `rvp/` (48 módulos) | 1 466 496 B |
| `rvp/ui/` (9 módulos) | 85 916 B |
| `reglas_dm.py` | 223 653 B; 3 454 líneas, según el inventario de reglas |
| Ejecutable | 9,9 MB |
| Instalador 2.7.4 | 92,9 MB |
| Lista DM | 103 puntos: 71 automáticos, 27 asistidos y 5 de guarda (`rvp/lista_dm.py`, conteo del inventario de reglas) |

---

## 13. Limitaciones conocidas y siguientes pasos

### 13.1 Limitaciones declaradas

Fuentes: `README.md` «Limitaciones conocidas» y manual §8.

**Generalidad de la lectura**
- Está medida con 18 PDF de desarrollo de cinco orígenes y con 4 hojas de control de uno de ellos (juego 5184).
- Otro formato de cajetín, otro dibujante u otro CAD pueden leerse peor. Conviene transcribir la verdad de algunas hojas de cada formato nuevo.
- La lista es de Diseño de Máquinas: en otras disciplinas sus hallazgos no aplican.

**Contraste OCR**
- Solo funciona en PDF con texto vectorial.
- Un «Difiere» pide mirar el plano; no prueba un error.
- Los PDF mixtos y con capa ilegible se probaron con PDF sintéticos.

**Lector `.idw`**
- Se hizo por ingeniería inversa y se validó con 30 planos de un solo origen (Inventor, 2009). Conviene recibir también el PDF oficial.
- Hoy `probar_idw.py` ya no encuentra sus datos de referencia con sus rutas por defecto (log `entrenamiento/tmp/compilar/build*.log`, 24/11/2026; ver §11).

**Puntos asistidos y conflictos**
- La suficiencia de vistas, el tercer ángulo, la sobreacotación y la soldadura requieren el juicio del senior.
- Los conflictos C-01 a C-07 (`CONFIGURACION.md` §5) siguen sin decidir. Los puntos afectados salen con certeza «Inferencia».

**Escaneos**
- El OCR de Windows confunde «⌀», «°» y las barras de fracción: 72 % de cotas en un escaneo simulado frente a 99,5 % en PDF vectorial.
- Pierde caracteres en celdas de menos de 30 px. Ejemplo: «1 de 2» leído «I del» en el Anexo 33.
- En una hoja escaneada ningún hallazgo es «Observable».
- Lo que no se pudo leer queda «No verificable», no como ausencia.

**Detector**
- Se entrenó sin marcas manuales: 30 planos 5029 y símbolos sintéticos.
- Detecta las soldaduras con poca sensibilidad: 0,451 en sintéticos y ninguna en el Anexo 33.
- Confunde las cotas giradas dentro de un recuadro con símbolos de dato.

**Cotas frente a lo dibujado:** solo con `.idw`, y solo cotas lineales y de diámetro con dos flechas. Radios, ángulos y notas no se comparan.

**Fechas:** «03/04/2024» se lee día/mes salvo indicación de otra fecha, y queda marcada como ambigua.

**Validación**
- Ningún punto de la lista está validado por el senior.
- 0 hallazgos validados en 35 análisis (Siguientes pasos 2.7.0).
- La validación no entrena la aplicación y «Reanalizar» la borra (manual pág. 2).

**Licencia:** InventorLoader es GPL-2.0.

**Instalador:** no está firmado; aparece el aviso de SmartScreen.

### 13.2 Inconsistencias encontradas al documentar

1. **Recurso de versión del `.exe`:** `instalador/version_info.txt` tiene `filevers` y `prodvers` = (2, 7, 2, 0), pero las cadenas dicen 2.7.4.
2. **OpenCV:** `requirements.txt` fija 4.13.0.92, pero el entorno tiene 4.11.0.86. `requirements.txt` no incluye olefile ni fontTools.
3. **Capturas del manual:** `datos.png` y `cotas.png` muestran otra pestaña que la de su leyenda, porque se agregó «Información general» (§14).
4. **`probar_partes.py`:** tiene 42 comprobaciones en el código y en su log (`entrenamiento/tmp/partes_estr.log`: 42 OK). README y `regresion.py` dicen 45.
5. **`probar_cotas.py`:** 319 coinciden en los logs; 318 en README y en el encabezado del script.
6. **Detector:**
   - `rvp/detector.py` y `probar_detector.py` dicen que se entrenó con «las 30 hojas 5029»;
   - el modelo instalado es «validado», entrenado con 24 hojas;
   - las 6 hojas de validación también eligieron la época y los umbrales, y una de ellas (5029-201) la usa `probar_detector.py`.
7. **Regresión:** no hay registro de una corrida con las 18 pruebas actuales. La última registrada completa es `build_261.log` (12/11/2026, 14 pruebas, «TODO PASA»). Las de yoke, ingeniería, revisiones y fracciones solo tienen el respaldo del README.
8. **Código** (según el inventario de reglas):
   - el docstring de `v_ajustes_iso286` dice F-07 pero el punto es F-08;
   - E-17 usa 0.0051 in y el docstring dice ±.005;
   - M-04 y M-05 prometen en su descripción más de lo que comprueban;
   - `CONFIGURACION.md` no llega más allá de la 2.6.
9. **Configuración sin efecto** (según el inventario de orquestación):
   - `dpi_rotulo` y `carpeta_conocimiento` no se leen;
   - el estado «Cerrado» nunca se asigna;
   - devolver un hallazgo a «Pendiente» no devuelve el análisis a «Pendiente de validación»;
   - «Eliminar» no borra la carpeta del análisis.
10. **Interfaz y línea de comandos:**
    - la interfaz no genera Markdown; solo lo genera la línea de comandos;
    - en la línea de comandos `--salida` es opcional (por omisión, la carpeta actual).

### 13.3 Siguientes pasos (plan de la 2.7.0)

Fuente: `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` §3-§4. Es el plan más reciente en `docs/`. Varias propuestas de la 2.7.x atienden partes del paso 2 (perfil según la época) y del paso 10, pero el documento no se actualizó.

| # | Prior. | Paso | Problema observado | Criterio de aceptación | Esfuerzo |
|---|---|---|---|---|---|
| 1 | P1 | Validación del senior: medir la precisión real de cada regla | 0 hallazgos validados (502 hallazgos + 517 no verificables en 35 análisis) | ≥ 150 validados; precisión por regla publicada; ninguna regla activa por debajo de 70 % | 2-3 semanas |
| 2 | P1 | Lista propuesta según la época del plano | 16 análisis 5029 (de 2009) hechos con la Guía 2025 dan 80 hallazgos de prácticas que no regían | 5029 → «históricos»; 5184, Draga y Anexos → Guía | 2-3 días |
| 3 | P1 | Versión de la aplicación guardada con cada análisis | La tabla `analisis` no registra la versión | Cada análisis muestra su versión; aviso y reanálisis en lote | 2 días |
| 4 | P1 | Hallazgos repetidos por hoja: uno por documento | Draga: 28 de 36 hallazgos repiten 6 problemas | Draga: 14 hallazgos en vez de 36 | 2-3 días |
| 5 | P2 | Escaneos: relectura de las casillas chicas del cajetín | «1 de 2» → «I del» en celdas < 30 px | Hoja y revisión ≥ 95 %; 0 valores fuera de patrón | 1 semana |
| 6 | P2 | Cotas en escaneos | 132/184 (72 %) en escaneo simulado | ≥ 85 % sin cotas inventadas (fracciones apiladas como clase nueva del detector) | 2-3 semanas |
| 7 | P2 | L-02 sin revisión declarada | L-02 «No verificable» en 38 hojas | L-02 verificable donde haya revisión escrita o en el nombre | 1-2 días |
| 8 | P2 | Comparación entre revisiones (L-03) | L-03 «No verificable» en 32 análisis | L-03 lista los cambios no declarados | 1-2 semanas |
| 9 | P2 | Verdad a mano más amplia y control ciego por formato | Verdad solo de 18 PDF + 4 de control | ≥ 40 hojas con verdad; control por formato ≥ 95 % en el cajetín | 1-2 semanas |
| 10 | P2 | Errores residuales | 8/201 del cajetín; ítem 23D; 2 de 16 símbolos | Cajetín ≥ 98 %; control 55/55 y 16/16 | 1 semana |
| 11 | P3 | Rendimiento en juegos grandes | 10 s por plano en promedio; 30 planos ≈ 5 min | 30 planos ≤ 2 min | 1 semana |
| 12 | P3 | Registro de errores e instalador firmado | Los errores no quedan registrados; aviso de SmartScreen | Traza local de cada error; instalador sin advertencia | 2-3 días + certificado |
| 13 | P3 | Pruebas sobre todo el corpus en cada versión | El censo de 88 hojas se corrió a mano | Número, título y espacio de revisiones en 100 % de las hojas, o la compilación falla | 1-2 días |

**Secuencia recomendada:**
1. Semanas 1-2: pasos 3, 2, 4 y 7.
2. Semanas 2-4: paso 1 y paso 9.
3. Semanas 4-8: pasos 5, 6 y 10, y después el 8.
4. De forma continua: pasos 11 a 13.

**Pendientes de la base de conocimiento** (`COBERTURA.md`, `CONFIGURACION.md`):
- Normas sin fuente disponible: ISO 2768, ISO 1219, ISO 5455, AWS D1.1, AWS A2.4, ASME Y14.3, Y14.34 e Y14.35, y las notas técnicas de pintura.
- Falta la plantilla de hoja de Inventor. Hoy la reemplaza el plano modelo de la 2.7.4.
- Los casos «yoke» y «boya» tienen solo su `CONTEXTO.md`.
- La base de verdad del senior para el juego 5029 está pendiente (`Base_de_verdad_senior.xlsx`).

---

## 14. Resumen del manual de usuario

Datos del archivo `docs/Manual_de_usuario.pdf`:
- versión 2.7.4, 9 páginas, 880 002 B, 03/12/2026 18:18;
- título «Manual de usuario» y asunto «Revisión de Planos por Visión Artificial»;
- lo genera `docs/generar_manual.py` con PyMuPDF a partir de HTML, con capturas reales hechas en Qt sin pantalla.

| Sección | Págs. | Contenido |
|---|---|---|
| 1. Para qué sirve | 1 | Revisa planos DM de la ACP y entrega hallazgos con evidencia, consecuencia, fundamento, corrección, prioridad y certeza. No aprueba ni certifica. Todo se procesa en el equipo. Dos pantallas de trabajo más la Configuración. |
| 2. Instalación | 1 | `RevisionPlanos_Setup_2.7.4.exe`, sin administrador ni Python. Windows 10/11 de 64 bits. Datos en `%LOCALAPPDATA%\RevisionPlanos\datos`, que se conservan al actualizar. |
| 3. Analizar planos | 1 | Arrastrar planos o carpetas (.idw, PDF, DXF, PNG, JPG, TIF) o usar «Agregar planos» y «Agregar carpeta». Elegir la lista «Guía ACP 2025» o «Planos históricos»; esta no exige prácticas que no regían, como idioma, Calibri o numeración nueva. «Revisar también el juego completo» activa M-01 a M-08. «Analizar» compara con otra revisión del mismo número (L-03). Captura «Analizar planos: una carpeta con cuatro planos .idw». |
| 4. Hallazgos | 2 | Lista de planos con A, M, B y Pend. Hoja con los números del mismo color que su prioridad: rojo alta, naranja media, ocre baja, gris no verificable. La franja guarda los que no tienen zona. Detalle del hallazgo. Botones Confirmar, Descartar (motivo obligatorio), Requiere datos (motivo obligatorio) y Pendiente; sin pendientes, el análisis pasa a «Validado». Qué cambia al validar: la validación no entrena la aplicación y «Reanalizar» la borra. Filtros, Reanalizar y Eliminar. Captura de hallazgos del 5029-206. |
| 4.1 Cajetín y cotas | 2-4 | Pestañas «Cajetín y fechas» y «Cotas». Estados Correcto, Revisar, Con dudas, Sin dato y Sin comprobaciones. Contraste OCR. Fracción E-06 (2.7.2). Fechas B-10 y coherencia B-11. Revisiones (2.7). E-14 solo en `.idw` (319 coinciden y 3 no en el juego 5029). Inventor 2025 (2.7.3). Plano modelo, Información general, solo errores, F-08 y E-17, y N-01 ampliado (2.7.4). Capturas de «Cajetín y fechas» y de «Cotas» (ver la observación de abajo). |
| 4.2 Juego de planos | 4 | M-01 lista de planos, M-02 materiales, M-03 referencias, M-04 revisiones, M-05 proyecto, M-06 autoincrementos, M-07 listas de partes de los ensambles, M-08 ortografía repetida. Captura «Hallazgos del juego 5029». |
| 4.3 Reportes | 4-5 | PDF: resumen sin dictamen, hallazgos, lo no comprobado, datos leídos y hojas señaladas. Excel: todos los campos y todo lo leído, incluido el contraste OCR. |
| 5. Qué se lee de cada formato | 5 | Tabla de formato, lectura y certeza: `.idw` alta; PDF vectorial alta, aunque lo leído con OCR es inferencia; imagen o escaneo media (inferencia); DXF ASCII alta. |
| 6. Configuración | 5 | Usuario revisor; carpeta de datos (se aplica al reiniciar); OCR, contraste e idioma del OCR; detector de símbolos. Captura. |
| 7. Lista de verificación DM | 5-8 | Explica los niveles Automático, Asistido y Guarda. Tabla con código, punto, nivel y fuente de los **103 puntos**, de A-01 a IA-01. |
| 8. Límites | 8-9 | No mide cotas sobre imágenes ni inventa tolerancias. E-14 solo con `.idw` y cotas de dos flechas. El OCR confunde «⌀», «°» y las barras de fracción. El lector `.idw` se hizo por ingeniería inversa y se validó con 30 planos. Los puntos asistidos requieren al senior. |
| 9. Línea de comandos | 9 | `RevisionPlanos.exe --analizar <archivo o carpeta> --salida <carpeta> [--lista "históricos"] [--juego]`. Genera PDF, Excel y Markdown por plano, el análisis del juego y `resumen_analisis.json`. |

**Observación sobre las capturas.** En la 2.7.4 se insertó la pestaña «Información general» en la posición 1. `docs/generar_manual.py`, en `capturas()`, sigue eligiendo las pestañas por índice: `pestanas.setCurrentIndex(1)` para «datos» y `setCurrentIndex(2)` para «cotas». Por eso:
- `datos.png` muestra la pestaña **Información general**, pero su leyenda dice «Cajetín y fechas…»;
- `cotas.png` muestra la pestaña **Cajetín y fechas**, pero su leyenda dice «Cotas para revisar…».

Lo comprobé al mirar las imágenes, en la §7.3.

**Documento complementario: `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf`** (5 págs., 23/11/2026; generador `docs/generar_siguientes_pasos.py`). No hay una versión posterior de este documento.

| Sección | Págs. | Contenido |
|---|---|---|
| §1 Estado medido | 1 | Censo de 88 hojas y las métricas de la 2.7.0 (§12). |
| §2 Qué se corrigió en la 2.7.0 | 1 | Ver §2.2. |
| §3 Plan priorizado | 2 | 13 pasos en tres prioridades: P1 confianza, P2 lectura, P3 operación. |
| §4 Detalle | 2-4 | Cada paso con problema, propuesta, criterio de aceptación y esfuerzo (§13). |
| §5 Principios | 5 | Los que no cambian. |
| §6 Secuencia | 5 | Recomendada por semanas: 1-2, 2-4, 4-8 y continuo. |

---

## 15. Archivos fuente relevantes

Rutas relativas a la raíz del proyecto.

### 15.1 Raíz

| Archivo | Tamaño (B) | Fecha | Contenido |
|---|---|---|---|
| `README.md` | 40 074 | 03/12/2026 | Descripción, cambios por versión, mediciones, limitaciones y comandos |
| `requirements.txt` | 152 | 12/10/2026 | Dependencias fijadas |
| `RevisionPlanos.py` | 229 | 12/10/2026 | Punto de entrada |
| `RevisionPlanos.spec` | 2 160 | 11/11/2026 | PyInstaller |
| `build.ps1` | 2 555 | 05/11/2026 | Compilación en 7 pasos |
| `CONSULTA.png` | 71 666 | 25/11/2026 | Captura de la pestaña Cotas antes de la 2.7.2 |
| `respaldo_v1.0.0_2026-10-29.zip` | 437 391 | 29/10/2026 | Respaldo del código v1 |
| `respaldo_v2.3.1_2026-11-04.zip` | 5 234 070 | 04/11/2026 | Respaldo del código v2.3.1 |

### 15.2 Paquete `rvp/` (tamaños y fechas de modificación)

| Módulo | B | Fecha | Módulo | B | Fecha |
|---|---|---|---|---|---|
| `__init__.py` | 481 | 03/12 | `marcas.py` | 8 677 | 03/12 |
| `acotado.py` | 94 177 | 25/11 | `marco.py` | 26 779 | 05/11 |
| `app.py` | 4 950 | 12/11 | `modelo_plano.py` | 4 223 | 05/11 |
| `aprendizaje.py` | 12 087 | 29/10 | `modelos.py` | 8 879 | 23/11 |
| `base_texto.py` | 4 743 | 04/11 | `motor.py` | 25 212 | 03/12 |
| `cajetin.py` | 64 670 | 23/11 | `notas.py` | 44 607 | 25/11 |
| `comparar.py` | 7 040 | 29/10 | `ocr.py` | 25 543 | 05/11 |
| `contraste.py` | 23 354 | 25/11 | `orientacion.py` | 10 909 | 05/11 |
| `cotas.py` | 42 009 | 05/11 | `ortografia.py` | 14 779 | 03/12 |
| `criterios.py` | 36 508 | 29/10 | `partes.py` | 44 992 | 05/11 |
| `datos.py` | 29 743 | 12/11 | `referencia.py` | 18 370 | 03/12 |
| `detector.py` | 7 414 | 05/11 | `reglas_dm.py` | 223 653 | 03/12 |
| `documento.py` | 63 948 | 11/11 | `relectura.py` | 68 265 | 11/11 |
| `dxf.py` | 11 837 | 12/10 | `reporte.py` | 81 177 | 03/12 |
| `estructura.py` | 4 152 | 04/11 | `revisiones.py` | 6 085 | 23/11 |
| `extraccion.py` | 14 424 | 03/12 | `rutas.py` | 2 746 | 11/11 |
| `fechas.py` | 13 280 | 05/11 | `simbolos.py` | 79 553 | 25/11 |
| `fuentes.py` | 5 300 | 05/11 | `tablas.py` | 75 740 | 23/11 |
| `globos.py` | 24 843 | 05/11 | `unidades.py` | 7 885 | 05/11 |
| `ia.py` | 16 513 | 05/11 | `verificacion.py` | 32 223 | 25/11 |
| `imagenes.py` | 2 669 | 04/11 | `vision.py` | 13 216 | 24/11 |
| `ingenieria.py` | 4 985 | 03/12 | `vistas.py` | 58 531 | 25/11 |
| `inventor.py` | 33 175 | 02/11 | `zonas.py` | 1 545 | 04/11 |
| `juego.py` | 29 851 | 05/11 | | | |
| `lista_dm.py` | 30 754 | 03/12 | | | |

Hay 48 archivos `.py` directamente en `rvp/`, que suman 1 466 496 B. Los 9 de `rvp/ui/` suman 85 916 B (calculado de los tamaños listados).

**`rvp/ui/`** (todos los archivos son de 2026):

| Archivo | B | Fecha |
|---|---|---|
| `analizar.py` | 9 456 | 11/11 |
| `comunes.py` | 3 597 | 11/11 |
| `configuracion.py` | 4 238 | 11/11 |
| `estilo.py` | 4 922 | 11/11 |
| `hallazgos.py` | 42 510 | 03/12 |
| `trabajador.py` | 2 933 | 29/10 |
| `ventana.py` | 5 019 | 11/11 |
| `visor.py` | 13 241 | 24/11 |
| `__init__.py` | 0 | — |

**`rvp/idw/`:** `__init__.py` (16 560 B), `inventorloader/` (GPL-2.0) y `shims/`.

**`rvp/recursos/`:**

| Archivo | B |
|---|---|
| `abreviaturas_guia_acp.json` | 29 870 |
| `equivalencias_materiales.json` | 1 067 |
| `ocr_windows.ps1` | 4 624 |
| `rvp.ico` | 20 024 |
| `rvp.png` | 2 332 |

Además tiene las carpetas `detector/` (`simbolos.onnx`, `clases.json`) y `ortografia/` (listas de palabras).

### 15.3 Entrenamiento, pruebas, documentos y otros

| Ruta | Contenido |
|---|---|
| `entrenamiento/LEEME.md`, `entrenar.py`, `red.py`, `etiquetas.py`, `muestras.py`, `sinteticos.py`, `evaluar.py`, `copia_trabajo.py` | Detector de símbolos: datos, red, entrenamiento, evaluación y copias de trabajo |
| `entrenamiento/modelos/` | `validado.pt`, `validado.onnx`, `entrenamiento_validado.log`, `informe_validacion.json`, `intento1/`, `intento2/` |
| `entrenamiento/datos/` | `hojas/` (30 PNG), `cache_npy/` (30 `.npy`), `etiquetas.json` |
| `entrenamiento/control/` | `LEEME.md`, `reales/` (4 PDF), `verdad/` (4 JSON), `mediciones/` (4 `.json` + 4 `.log`) |
| `entrenamiento/tmp/` | Registros de regresión, de compilación y de pruebas (`regresion_final.log`, `build_261.log`, `probar_detector.log`, `pip_torch.log`…) |
| `pruebas/*.py` | `regresion.py`, `probar_*.py` (19 scripts), `hallazgos_reales.py`, `pdf_sinteticos.py`, `generar_muestras.py`, `herramientas/ver_pdf.py` |
| `pruebas/reales/`, `pruebas/verdad/`, `pruebas/revisiones/`, `pruebas/muestras/` | PDF reales de desarrollo, verdad transcrita (JSON), plano de varias hojas con revisiones y muestras sintéticas |
| `docs/Manual_de_usuario.pdf`, `docs/generar_manual.py`, `docs/capturas/*.png` | Manual 2.7.4 y su generador |
| `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf`, `docs/generar_siguientes_pasos.py` | Estado medido y plan (2.7.0) |
| `instalador/RevisionPlanos.iss`, `instalador/version_info.txt` | Instalador y recurso de versión |
| `assets/crear_icono.py`, `assets/generar_diccionarios.py` | Ícono y diccionarios |
| `conversor_idw/` | `LEEME.txt`, `convertir.py`, `convertir.sh`, `exportar.py`, `fc_idw_dump.py`, `idw_render.py`, `fonts/AIGDT_unicode.ttf` |
| `Planos/Planos.zip` | 31 `.idw`: juego 5029 más una copia |
| `Planos/PDF/` | 32 PDF (20,6 MB): 30 reconstruidos, el juego completo y el plano modelo «25119 - Yoke Panquiaco 2» (2 hojas de 432 × 279 mm, Autodesk Inventor Professional 2025) |
| `Nuevo visor artificial/` | `CLAUDE.md`, `README.md`; `00_control/` (CONFIGURACION, INDICE, documentos base); `01_casos/` (cv2010_5029 con el PDF del juego y 30 renders a 60 ppp; yoke y boya, solo CONTEXTO); `02_referencias_validadas/`; `03_normas_y_bibliografia/` (Guía ACP 2025, ASME Y14.5-2018, Escalas, extractos y REGISTRO_NORMAS); `04_plantillas_vigentes/` (6 estilos `.styxml` de Inventor y REGLAS_PLANTILLAS); `05_conocimiento/` (LISTA_VERIFICACION_DM v0.1, CRITERIOS, DECISIONES, COBERTURA); `06_resultados/` (plantilla REVISION_PLANTILLA.md e informes 2.0 del juego 5029 del 29/10/2026: 30 `REVISION_5029-2xx.md` + juego en MD, PDF y XLSX, `Base_de_verdad_senior.xlsx`); `07_herramientas/` (`registrar_plano.py`, `render_pdf.py`, `resumen_styxml.py`); `99_archivo_original/` (paquetes recibidos) |

---

## Datos internos (no publicar)

Esta sección reúne los datos personales y de la organización que aparecen en las fuentes. **No debe copiarse al informe ni al documento técnico.**

### Rutas

- **Raíz del proyecto:** `D:\Proyectos práctica JFUMAROLA\Planos visión artificial\`. El nombre de la carpeta contiene el identificador de una persona.
  - Aparece en las capturas `docs/capturas/analizar.png` (ruta de cada plano) y `configuracion.png` (carpeta de datos), en temporales `entrenamiento\tmp\rvp_manual_*`.
- **Cuenta de Windows del equipo de desarrollo:** `FABLAB`.
  - `C:\Users\FABLAB\AppData\Local\Programs\Python\Python312`, en trazas de error.
  - Carpeta temporal en `pruebas/probar_idw.py`: `C:\Users\FABLAB\AppData\Local\Temp\claude\…\scratchpad\idw_src\Planoas CV`.
  - «equipo FABLAB» en `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf`, paso 11.
- **Herramientas anteriores:** `D:\project_pasamanos\tools\FreeCAD_1.1.3-Windows-x86_64-py311\bin\freecadcmd.exe` y `D:\project_pasamanos\tools\InventorLoader`, en `conversor_idw/convertir.sh` y `fc_idw_dump.py`.
- **ProjectWise:** `IA-02\Documents\Plantillas\Version 2024`, plantilla de hoja Arch D (`Nuevo visor artificial/00_control/CONFIGURACION.md` §6).
- **Configuración local:** `%LOCALAPPDATA%\RevisionPlanos\fuentes\AIGDT_unicode.ttf`.

### Correos

- Usuario operador del piloto: `jlmunoz@pancanal.com` (`CONFIGURACION.md` §2).

### Nombres de personas

- **Plano modelo** (`rvp/referencia.py`, `ELEMENTOS_MODELO`; `entrenamiento\tmp\yoke\v274.txt`):
  - «Edgar Vásquez» (Dibujado y Diseñado);
  - «Ing. Carlos Jaen» (Revisado);
  - «Ing. E. Barahona» (Presentado);
  - «Ing. Raúl R. Rojas» (Aprobado).
- **Autor en los metadatos del PDF del plano modelo:** «emvasquez» (`Planos/PDF/25119 - Yoke Panquiaco 2.pdf`).
- **`rvp/reglas_dm.py`:**
  - docstring de `cargos_de_firmas`: «Revisado: Ing. Carlos Jaen» / «Supervisor Interino, Equipo de Diseño de Máquinas»;
  - comentario de `v_abreviaturas`: «EDGAR MAURICIO VÁSQUEZ TREJOS.»;
  - en `SELLO_RENGLON`: «LICENCIA No. 200-016-006».
- **README y 2.7.0:** «ING. EMERSON» / «BARAHONA», nombre partido en dos renglones (`README.md`; `docs/Siguientes_pasos_RevisionPlanos_2.7.0.pdf` pág. 1). También «TREJOS.» como sello (`README.md`, 2.7.3).
- **Pruebas:**
  - `pruebas/probar_yoke.py`: apellido del sello «TREJOS» y «LICENCIA No. 2023-024-051»;
  - `pruebas/probar_fechas.py`: «LICENCIA No. 2018-016-004»;
  - `pruebas/probar_reales.py`: «A.GERDES, M. CARNEY»;
  - `pruebas/probar_partes.py`: «AVILA».
- **Mediciones de control** (`entrenamiento\control\mediciones\r_control_base.log` y `r_control_principal.log`): OMAR ORTEGA / O. ORTEGA, ERIKA C. DE AVILA, ALEX D. MEDINA, RAÚL ROJAS, ING. JORGE LUIS VÁSQUEZ, CARLOS JAÉN / C. JAÉN.
- **Cajetín del 5029-206** visible en `docs/capturas/datos.png`: «O.ORTEGA» (diseñó), «F.DRI» (dibujó), «C.MURCIA» (verificó).
- **Nombres de archivo del juego 5029** que pueden ser apellidos o iniciales: «5029-202 - BODY (BARRIOS)» y el sufijo «(DRI)» de varios planos.
- **Verdades:** los JSON de `pruebas\verdad` y `entrenamiento\control\verdad` contienen, por diseño, los nombres de los responsables del cajetín y de las revisiones.
- **Ejemplos en el código** que podrían ser reales:
  - en `verificacion.py`, `reglas_dm.py` y `ortografia.py`: «ING. JUAN A. PÉREZ», «M. C. DE LEÓN», «LUIS GÓMEZ», «ING. JUAN GÓMEZ»;
  - en `v_abreviaturas`: «JY. LEE», «MH. PARK».
- **Ficticios** (se pueden publicar): «A. RÍOS», «J. PÉREZ», «M. GÓMEZ», «R. DÍAZ», «JP», «LIC. 0000» (`pruebas/generar_muestras.py`) y «Revisor de prueba» (`probar_interfaz.py`).

### Estructura, cargos y proyectos de la organización

- **Encabezado del plano modelo:** «AUTORIDAD DEL CANAL DE PANAMÁ / VICEPRESIDENCIA DE INFRAESTRUCTURA E INGENIERÍA / DIVISIÓN DE INGENIERÍA».
- **Cargos:** «Supervisor Interino», «Gerente, División de Ingeniería», «Ingeniería Electromecánica», «Equipo de Diseño de Máquinas».
- **Unidad:** «INOA-AI», en el texto de J-01 y J-03.
- **Título del plano modelo:** «Aparejo de Compuertas K 32 / Nuevo Yoke 250 Ton / Ensamble General».
- **Números de plano y juegos citados:**
  - 5029-200 a 5029-229 (válvulas cilíndricas CV2010);
  - 5184-0002-M-…;
  - 5806-A-I-M-3828 a 3833;
  - A-I-M-1000-3810, G-I-M-1000-3840;
  - 1225-0017-M-0001 (Draga AAZ);
  - Anexo 32 SK-55-17, Anexo 33 4005-0040-M-0001, Anexo 34 5807-421;
  - plano de ubicación de equipos en Cocolí.
- **Plano modelo:** 25119 «Yoke Panquiaco 2» (`Planos/PDF/`, Autodesk Inventor Professional 2025, creado el 08/10/2026 según sus metadatos).
- **Análisis del usuario** visibles en `CONSULTA.png`: 5184-0002-M-0009, 1225-0017-M-0001, 5806-A-I-M-3829 y planos 5029.

### Valores reales de los marcadores usados en §5.2

Los apartados de `tablas.py` y de `cajetin.py`, `revisiones.py` y `fechas.py` reemplazan algunos valores por marcadores.

**Marcadores de la organización**
- ‹SIGLA› y ‹ORG› = «ACP».
- ‹ORG_ES› = `CANAL\s+DE\s+PANAMA`.
- ‹ORG_EN› = `PANAMA\s+CANAL\s+AUTHORITY`.
- `reglas_dm.ENCABEZADO_ACP` = `\b(AUTORIDAD\s+DEL\s+CANAL\s+DE\s+PANAMA|PANAMA\s+CANAL\s+AUTHORITY|CANAL\s+DE\s+PANAMA)\b`.
- `tablas.COLUMNAS["stock"]` = `^(ACP\s*STOCK\s*N.?|STOCK\s*N.?|N.?\s*DE\s*INVENTARIO|INVENTARIO)$`.
- ‹dependencia› = «Diseño de Máquinas».
- ‹proyecto› = «Draga AAZ».

**Dependencias, cargos y dirección** (comentarios de `cajetin.py`)
- «VICEPRESIDENCIA DE INGENIERÍA Y SERVICIOS», «DIVISIÓN DE INGENIERÍA».
- «EDIFICIO 721, COROZAL OESTE…».
- «SUPERVISOR, EQUIPO DE DISEÑO DE MÁQUINAS», «GERENTE INTERINO DE INGENIERÍA», «GERENTE INTERINO, DIVISIÓN DE INGENIERÍA», «GERENTE DE INGENIERÍA MECÁNICA Y ELÉCTRICA».

**Empresas, direcciones y logotipos** (comentarios de `cajetin.py`, `reglas_dm.py` y `documento.py`)
- «HYUNDAI», «SAMHO HEAVY INDUSTRIES CO., LTD.», «GRUPO UPC», «UNIDOS POR EL CANAL», «ENGINEERS INC.».
- «400 112th Avenue NE, Suite 400», teléfono «425-635-1000».

**Proyectos y lugares**
- «THIRD SET OF LOCKS PROJECT», «PROYECTO DE ELEVACIÓN DEL … LAGO GATÚN», «ALL LOCKS … PANAMÁ», «TODAS LAS ESCLUSAS … PANAMÁ», «Entrenamiento de Pasacables en el Atlántico».

**Personas en comentarios o docstrings de `cajetin.py`**
- «R. REIS», «V.GAJERA», «JY KIM», «CC. SHIN» / «CG. SHIN», «A. LI».
- «OMAR ORTEGA» / «O.ORTEGA», «F.DRI», «M.CARNEY».
- «ALEX D. MEDINA», «N.R.Barsa110», «R,Rojas», «D, AVILA», «Raúl Rojas», «ING. LUIS ALFARO».
- «PRESENTADO: ING. EMERSON» / «BARAHONA».

**Personas en otros módulos**
- `tablas.py`, docstring de `_firmas_del_cajetin`: «REVISADO: ING. CARLOS JAEN … APROBADO: ING. RAÚL R. ROJAS».
- `contraste.releer_recortes`: «Ing. Carlos Jaen», con su lectura OCR errónea.

**Ejemplos genéricos:** «J. PÉREZ», «A. GÓMEZ» y "A. PÉREZ", en `tablas.py` y `ortografia.py`.

**Piezas de un plano real** (`vistas.py`, README): «Yoke Plate B», «Bearing Plate», «Filler Ring B».

**Atribución pública de InventorLoader** (exigida por la GPL): Jens M. Plonka.
