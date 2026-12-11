# Especificación de contenido — Manual Formlabs Form 3+ (v1.0)

Documento interno de trabajo. Define cómo se escribe el contenido para que un solo origen
genere el **manual HTML interactivo** y el **PDF**. Todo autor (persona o agente) debe seguirlo.

- Proyecto: `D:\manual formlabs3\Formlabs_Form3Plus_Manual\`
- Contenido de capítulos: `_herramientas\fuente\capitulos\capNN.html` (NN con dos dígitos: `cap01.html` … `cap41.html`)
- Datos estructurados: `_herramientas\fuente\datos\*.json` (UTF-8, JSON válido, sin comentarios)
- Notas de investigación: `_herramientas\fuente\investigacion\<tema>.md`
- Fotografías descargadas: `03_Recursos_Visuales\...` (ver §6)
- Fuente oficial principal ya descargada (texto completo, leer antes de escribir):
  `D:\manual formlabs3\_investigacion\manual_form3plus_es_REV01.txt`
  (Manual de la Form 3+ en español, REV 01, septiembre de 2023;
  URL: https://media.formlabs.com/m/3ad60074ac39cfc0/original/-ES-Form-3-manual.pdf)

Institución: Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D.
Elaborado por: Kelly Reyes. Versión 1.0. Fecha de elaboración: 2026-12-03. Fecha de consulta de fuentes: 2026-12-03.

---

## 1. Reglas técnicas (obligatorias)

1. **Equipo único: Formlabs Form 3+.** Si una fuente habla de la «generación Form 3» (Form 3, Form 3+, Form 3B, Form 3B+),
   confirme que aplica a la Form 3+ y dígalo («aplica a toda la generación Form 3, incluida la Form 3+»).
   No use datos, imágenes ni procedimientos de Form 4, Form 4B, Form 3L/3BL, Form 2 ni impresoras FDM como si fueran de la Form 3+.
2. **No invente** especificaciones, tiempos, temperaturas, códigos de error, rutas de menú, precios, números de parte, enlaces ni vídeos.
   Cada dato técnico debe tener una fuente que usted haya abierto y leído. Si no se puede confirmar, escriba
   `<span class="tag verificar">Pendiente de confirmar</span>` y explique qué falta y dónde se confirma.
3. **Distinga siempre** lo oficial (Formlabs) de las recomendaciones complementarias del laboratorio
   (`<span class="tag acp">Recomendación del laboratorio</span>` o callout `acp`).
4. **Seguridad:** no enseñe a desactivar sensores, interbloqueos ni protecciones láser; no enseñe a abrir la LPU ni la carcasa,
   ni a intervenir fuentes de alimentación o placas. Esas tareas se derivan a **Servicio especializado** (soporte de Formlabs o
   distribuidor autorizado). No recomiende verter resina ni solventes al desagüe, ni asumir que todo residuo se elimina tras exponerlo al sol.
   Siga las FDS (SDS) de cada producto.
5. **Niveles de intervención** (úselos en cada procedimiento):
   `<span class="tag nivel-op">Operador</span>`, `<span class="tag nivel-tec">Técnico capacitado</span>`,
   `<span class="tag nivel-srv">Servicio especializado</span>`.
6. **Menús de la pantalla y de PreForm:** están en inglés. Escriba el nombre exacto en inglés dentro de
   `<span class="ui">…</span>` y la traducción entre paréntesis: `<span class="ui">Settings</span> (Ajustes)`.
   Si dos fuentes oficiales dan rutas distintas, indíquelo y marque «Pendiente de confirmar en la pantalla del equipo».
7. **Parámetros de lavado y curado:** siempre por material, versión del material y generación del equipo
   (Form Wash 1.ª/2.ª generación; Form Cure 1.ª/2.ª generación). Nunca extrapole entre resinas.
8. **Precios:** solo los publicados en la tienda oficial u otra fuente verificable, con moneda, fecha de consulta y URL.
   Si no hay precio público: «Precio no publicado; solicitar cotización».

## 2. Estilo de redacción

- Español neutro de Panamá, tratamiento de **usted** («Retire el tanque…»). Frases cortas, voz activa, verbos al inicio de cada paso.
- Humanizado y claro para quien nunca usó la impresora; preciso para el técnico experimentado.
- Punto decimal (uso en Panamá): `0.5 mm`, `2.5 L`. Unidades SI; espacio entre número y unidad; `°C`; `×` para dimensiones.
- Nombres comerciales en inglés tal como los escribe Formlabs (Grey Resin, Resin Tank V2.1, Build Platform 2, Form Wash, Form Cure, PreForm, Dashboard).
  La primera vez, añada una explicación en español.
- Sin relleno, sin repeticiones entre capítulos: si otro capítulo ya desarrolla algo, enlácelo (ver §4.10).
- No use emojis.

## 3. Formato del archivo de capítulo (`capNN.html`)

Fragmento HTML (sin `<html>`, `<head>` ni `<body>`). Primera línea: metadatos en un comentario JSON:

```html
<!--meta {"n": 8, "id": "tanque", "titulo": "Tanque de resina", "resumen": "Una o dos frases que describen el capítulo.", "nivel": "Operador", "icon": "tank"} -->
```

Campos: `n` (número), `id` (slug ascii), `titulo`, `resumen`, `nivel` («Todos», «Operador», «Técnico capacitado»),
`icon` (uno de: book, info, shield, alert, power, screen, cartridge, tank, mixer, platform, swap, flask, layers, flame,
software, cursor, cube, gauge, play, hand, wash, sun, scissors, target, wrench, calendar, tool, pulse, list, code, wifi,
cart, box, inventory, calc, star, clipboard, video, book-open, link).

Después, una o más secciones:

```html
<section class="sec" id="s8-1">
  <h2>8.1 Qué es el Resin Tank</h2>
  <p>…</p>
  <h3>Partes del tanque</h3>
  …
</section>
```

- `id` de sección: `s<cap>-<sec>` (p. ej. `s25-7` para 25.7). Numeración continua 8.1, 8.2… Use `<h3>` para subapartados
  (sin numerar o como 8.4.1 si conviene). Nunca `<h1>`.
- Extensión orientativa: un capítulo principal entre 2 500 y 7 000 palabras; uno breve, 800–2 000. Prima la utilidad, no la longitud.

## 4. Componentes permitidos

### 4.1 Texto
`<p>`, `<ul>`, `<ol>`, `<li>`, `<strong>`, `<em>`, `<code>`, `<kbd>`, `<br>` (evítelo), `<span class="ui">`.

### 4.2 Avisos (callouts)
```html
<div class="callout warning" data-t="Título opcional"><p>Texto del aviso.</p></div>
```
Tipos: `danger` (PELIGRO: riesgo grave inmediato), `warning` (ADVERTENCIA), `caution` (PRECAUCIÓN), `notice` (AVISO: daño al equipo),
`tip` (CONSEJO), `verificar` (PENDIENTE DE CONFIRMAR), `acp` (RECOMENDACIÓN DEL LABORATORIO), `oficial` (INDICACIÓN OFICIAL, cita textual o casi textual de Formlabs).
La palabra de señal y el icono se insertan al generar; no los escriba.

### 4.3 Etiquetas
`<span class="tag oficial">Oficial</span>` · `<span class="tag acp">Recomendación del laboratorio</span>` ·
`<span class="tag verificar">Pendiente de confirmar</span>` · niveles (§1.5) · `<span class="tag opcional">Opcional</span>`.

### 4.4 Figuras (fotografías e ilustraciones)
```html
<figure class="fig" data-img="tanque-v21-vista-superior"></figure>
<figure class="fig" data-img="tanque-v21-vista-superior"><figcaption>Pie específico para este uso (opcional).</figcaption></figure>
<div class="fig-row"> <figure …></figure> <figure …></figure> </div>   <!-- 2 o 3 figuras lado a lado -->
```
`data-img` es el `id` de una entrada del registro de imágenes (§6). El pie y el crédito salen del registro.
Ilustraciones propias: `<figure class="fig diagram" data-t="Ilustración: …"><svg viewBox="…">…</svg><figcaption>Ilustración propia: …</figcaption></figure>`.
SVG limpio, sin scripts, colores de la paleta: azul `#0B4F8C`, azul claro `#E8F1FA`, naranja Form 3+ `#F26B1D`, gris `#48515C`,
gris claro `#E0E4E9`, verde `#0B8F61`, rojo `#C0392B`, ámbar `#B26A00`; texto en `font-family="Segoe UI, Arial"`. Toda ilustración se identifica como «Ilustración propia».
No dibuje procedimientos mecánicos o químicos críticos como si fueran fotografías.

### 4.5 Procedimientos
```html
<div class="proc" id="proc-instalar-tanque" data-t="Instalar el tanque de resina">
  <dl class="proc-meta">
    <dt>Objetivo</dt><dd>…</dd>
    <dt>Cuándo</dt><dd>…</dd>                      <!-- frecuencia o situación -->
    <dt>Quién</dt><dd><span class="tag nivel-op">Operador</span></dd>
    <dt>Herramientas</dt><dd>…</dd>
    <dt>EPP</dt><dd>Guantes de nitrilo, gafas de seguridad…</dd>
    <dt>Preparación</dt><dd>…</dd>
    <dt>Tiempo</dt><dd>… (solo si una fuente lo indica; si no, omita la fila)</dd>
  </dl>
  <ol class="steps">
    <li><p><strong>Abra la cubierta.</strong> Detalle del paso…</p><figure class="fig" data-img="…"></figure></li>
    …
  </ol>
  <div class="verify"><p>Cómo comprobar que quedó bien…</p></div>
  <div class="stop"><p>Detenga el trabajo y pida asistencia si…</p></div>
  <p class="fuente">Fuente: <a href="URL">Formlabs — Título del artículo</a> (consultado 2026-12-03).</p>
</div>
```
`id` único con prefijo `proc-`. Cada paso empieza con un verbo en `<strong>`. Un paso = una acción.

### 4.6 Listas de verificación
```html
<ul class="checklist" id="cl-antes-de-imprimir" data-t="Antes de imprimir">
  <li>Tanque instalado y sin residuos curados.</li>
</ul>
```
En HTML se marcan y se guardan; en PDF se imprimen con casillas. `id` único con prefijo `cl-`.

### 4.7 Tablas
```html
<div class="table-wrap"><table class="t">
  <caption>Título de la tabla</caption>
  <thead><tr><th>…</th></tr></thead>
  <tbody><tr><td>…</td></tr></tbody>
</table></div>
```
Máximo 6 columnas (página carta vertical). Celdas breves. Cite la fuente debajo con `<p class="fuente">`.

### 4.8 Tarjetas y fichas
```html
<div class="grid c3"><div class="card"><h4>Título</h4><p>Texto</p></div> …</div>     <!-- c2, c3 o c4 -->
<div class="spec-grid"><div class="spec"><span class="k">Volumen de impresión</span><span class="v">14.5 × 14.5 × 18.5 cm</span></div> …</div>
<dl class="kv"><dt>Clave</dt><dd>Valor</dd></dl>
```

### 4.9 Módulos interactivos (solo marcadores; el código lo escribe el integrador)
`<div class="module-embed" data-mod="ID"></div>` con ID de esta lista:
`visor-componentes`, `simulador-lfs`, `selector-resinas`, `asistente-posprocesado`, `matriz-materiales`, `diagnostico`,
`codigos-error`, `galeria-defectos`, `calendario-mantenimiento`, `registro-mantenimiento`, `control-tanques`, `control-cartuchos`,
`control-solventes`, `catalogo-accesorios`, `kit-laboratorio`, `calculadora-costos`, `biblioteca-videos`, `glosario`, `referencias`,
`tabla-lavado` (tabla de lavado desde `posprocesado.json`), `tabla-curado` (tabla de curado desde `posprocesado.json`),
`tabla-vida-tanques` (desde `tanques.json`), `tabla-mantenimiento` (desde `mantenimiento.json`).
Opcionalmente filtre por material: `<div class="module-embed" data-mod="tabla-curado" data-material="grey,flame-retardant"></div>`.
En el PDF se sustituyen por una versión estática generada desde los datos.

### 4.11 Identificadores únicos
Los `id` de imágenes, procedimientos (`proc-`), listas (`cl-`) y secciones son globales. Prefije los de imágenes con su tema:
`eq-` (equipo), `res-` (sistema de resina), `mat-` (materiales), `pos-` (posprocesado y seguridad), `sw-` (software), `mant-` (mantenimiento),
`diag-` (diagnóstico), `cat-` (catálogo); las fotos pendientes con `lab-`. Para enlazar capítulos de otros autores use `#cap-N`.

### 4.10 Enlaces
- A otra sección: `<a href="#s8-4">sección 8.4</a>`; a un procedimiento: `<a href="#proc-instalar-tanque">…</a>`; a un capítulo: `<a href="#cap-8">capítulo 8</a>`.
- Externos: `<a href="https://…">texto descriptivo</a>`. **Solo URL que usted abrió y respondieron** (HTTP 200 o redirección válida).
- Fuente de procedimientos críticos: `<p class="fuente">Fuente: <a href="…">Formlabs — …</a> (consultado 2026-12-03).</p>`.

## 5. Datos estructurados (`_herramientas/fuente/datos/`)

Cada archivo es un arreglo JSON o un objeto según su esquema. Campos de texto en español. Campos de URL solo con enlaces verificados.
Cada autor crea **solo** los archivos asignados. Esquemas:

- `componentes.json` — `{ "vistas": [{"id","t","img"}], "componentes": [{"id","vista","x","y","nombre","en","cap","funcion","ubicacion","importancia","problemas":[],"mantenimiento","precauciones","img"}] }`
  `x`,`y` = posición del punto en % sobre la imagen de la vista (mida sobre la imagen real descargada).
- `materiales.json` — arreglo: `{"id","nombre","version","familia":"general|ingenieria|especial","compatible":"si|verificar","descripcion","aplicaciones":[],"propiedades":[{"k","v"}],"ventajas":[],"limitaciones":[],"alturas_capa_um":[],"tanque","plataforma","preform","solventes":[],"secado","almacenamiento","vida_util","precio":{"valor","moneda","fecha","url"}|null,"compra_url","tds_url","sds_url","img","color":"#hex","fuentes":[]}`
- `posprocesado.json` — `{ "lavado": [{"material","version","equipo","solvente","tiempo_min","notas","fuente"}], "curado": [{"material","version","equipo","temp_c","tiempo_min","notas","fuente"}], "secado": [{"material","indicacion","fuente"}] }`
  `equipo` ∈ «Form Wash (1.ª gen.)», «Form Wash (2.ª gen.)», «Form Wash L», «Finish Kit / manual», «Form Cure (1.ª gen.)», «Form Cure (2.ª gen.)», «Form Cure L».
- `tanques.json` — `{ "versiones": [{"id","nombre","compatibilidad","caracteristicas":[],"vida_util","notas","fuente"}], "vida_por_material": [{"material","tanque","indicacion","fuente"}] }`
- `errores.json` — arreglo: `{"id","codigo","mensaje":"texto en inglés tal como aparece","titulo_es","descripcion","causas":[],"componente","gravedad":"info|aviso|critico","comprobaciones":[],"solucion":[],"detener":"…","soporte":"…","url"}`
- `defectos.json` — arreglo: `{"id","t","alias":[],"cat":"impresion|lavado|curado|diseno","sev":1|2|3,"desc","reconocer","causas":[],"preform":[],"inspeccionar":[],"solucion":[],"prevencion":[],"prueba","img","ref"}`
- `diagnostico.json` — `{ "categorias":[{"id","t","icon"}], "arboles":[{"id","titulo","categoria","sintomas":[],"inicio":"n1","nodos":{"n1":{"q":"¿…?","op":[{"t":"Sí","go":"n2"},{"t":"No","go":"r1"}]},"r1":{"tipo":"ok|accion|stop|escalar","causa","gravedad":"baja|media|alta","txt","siguiente","proc":"#proc-…|#sN-M","herr","adv","videos":[],"soporte"}}}] }`
  Todo árbol empieza con una pregunta de seguridad (humo, olor a quemado, derrame sobre la electrónica, daño de cables) que termina en `stop`.
- `mantenimiento.json` — `{ "grupos":[{"id","t"}], "actividades":[{"id","g","nombre","equipo","componente","frecuencia","dias":número|null,"tipo":"programada|evento|condicion","herramientas","responsable","tiempo","proc","fuente":"oficial|laboratorio","fuente_url","nota"}] }`
  Grupos: `antes`, `despues`, `semanal`, `mensual`, `trimestral`, `semestral`, `anual`, `uso`, `tanque`, `solvente`, `desgaste`.
- `accesorios.json` — arreglo: `{"id","nombre","fabricante","pn","clase":"esencial|recomendado|consumible|repuesto|mejora|especializado","grupo","funcion","beneficios","compatibilidad","caracteristicas","instalacion","dificultad":"baja|media|alta","precio":{"valor","moneda","fecha","url"}|null,"disponibilidad","original":true|false,"descontinuado":true|false,"recomendacion","docs_url","compra_url","img"}`
- `kit.json` — arreglo: `{"id","grupo":"seguridad|operacion|limpieza|repuestos","nombre","funcion","proc","frecuencia","almacenamiento","precauciones","prioridad":"alta|media|baja","accesorio":"id en accesorios.json o null"}`
- `videos.json` — arreglo: `{"id","yt","url","t":"título en español","orig":"título original","canal","dur":"m:ss","caps":[n],"tema":"una línea sobre qué enseña","modelo":"Form 3+|Generación Form 3|Genérico","verificado":"2026-12-03","thumb":"03_Recursos_Visuales/Videos_Miniaturas/<yt>.jpg"}`
- `glosario.json` — arreglo: `{"t","en","def","cap"}`
- `referencias_<autor>.json` — arreglo: `{"id","titulo","autor","descripcion","url","fecha":"2026-12-03","tipo":"manual|soporte|producto|sds|tds|video|tienda|otro","caps":[n]}`
- `fotos_<autor>.json` — registro de imágenes, ver §6.

## 6. Imágenes

### 6.1 Imágenes oficiales descargadas
Busque fotografías reales en fuentes oficiales de Formlabs (artículos de support.formlabs.com / formlabs.com/support,
páginas de producto de formlabs.com, manuales PDF) que muestren **la Form 3+ o la generación Form 3**.
- Descárguelas con `curl -L -o <ruta> <url>` a `03_Recursos_Visuales\<Carpeta>\<id>.<ext>` (Carpetas: `Fotografias\Impresora`, `Fotografias\Componentes`,
  `Fotografias\Tanque`, `Fotografias\Cartucho`, `Fotografias\Plataforma`, `Fotografias\Mezclador`, `Fotografias\Mantenimiento`, `Fotografias\Materiales`,
  `Fotografias\Seguridad`, `Fotografias\Defectos`, `Fotografias\Pantalla`, `Capturas_PreForm`, `Form_Wash`, `Form_Cure`, `Accesorios`).
- **Abra cada imagen con la herramienta Read** para confirmar qué muestra y que no es una Form 4, Form 3L, Form 2 u otro equipo. Descarte las dudosas.
- Prefiera ≥ 800 px de ancho. Evite duplicados.
- Registre cada una en `fotos_<autor>.json`:
  `{"id","tipo":"oficial","archivo":"03_Recursos_Visuales/…","origen_url","pagina","credito":"© Formlabs","descripcion":"pie de foto: lo que se ve","modelo":"Form 3+|Generación Form 3|Form Wash (2.ª gen.)|…","caps":[n]}`

### 6.2 Fotografías que tomará el laboratorio (marcadores)
Solo donde una foto propia sea realmente necesaria (equipo del laboratorio, etiquetas reales de lote, estado real del tanque, pantallas de su firmware).
`{"id","tipo":"pendiente","archivo":"F3P_<cap>_<descripcion>.jpg","cap","componente","angulo","distancia","elementos","objetivo","seguridad","descripcion"}`
Use `id` con prefijo `lab-`.

### 6.3 Ilustraciones
Inline SVG dentro de `<figure class="fig diagram">` (§4.4). Para defectos sin foto oficial, use un diagrama identificado o una imagen oficial con crédito.

## 7. Entrega de cada autor
Al terminar, devuelva un resumen breve: archivos creados, número de secciones/procedimientos/imágenes,
datos marcados como «Pendiente de confirmar», enlaces que no pudo verificar y dudas abiertas.
