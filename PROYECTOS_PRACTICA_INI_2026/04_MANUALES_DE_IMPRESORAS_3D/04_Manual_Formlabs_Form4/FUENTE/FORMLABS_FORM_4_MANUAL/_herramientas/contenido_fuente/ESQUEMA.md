# Esquema de contenido — Manual interactivo Formlabs Form 4 (ACP)

Raíz de investigación: `C:\Users\FABLAB\AppData\Local\Temp\claude\s\654068557655\scratchpad\` (en adelante `R\`).

## Fuentes disponibles (todas oficiales, ya descargadas)
- `R\research\md\<slug>.md`: 246 artículos oficiales del centro de soporte de Formlabs convertidos a Markdown.
  Cada uno empieza con `URL: https://formlabs.com/global/support/<slug>/`. Las imágenes aparecen como
  `[IMG] <url> — <pie> (alt: ...)` y los videos como `[VIDEO] <url>`. Las tablas se convirtieron a Markdown.
- `R\research\index.json`: índice (url, slug, title, imgs[{u,alt}], vids).
- `R\research\pdf\*.txt`: texto de fichas TDS (propiedades, lavado y curado con los que se obtuvieron los datos) y SDS
  (primeros auxilios, EPP, derrames, eliminación). Hay SDS en español: `ES-*Grey*`, `ES-*Clear*`, `ES-*Flame*`, `ES-*Washing*`.
- `R\web\form4_specs.txt`: especificaciones técnicas oficiales de la Form 4. `R\web\*.json`: productos y materiales de la tienda.
- `R\materials_form4.json`: 32 materiales compatibles con la Form 4 según la tienda oficial (compatibilidad, categorías, descripción, imágenes).
- `R\spec.txt`: requisitos completos del cliente (secciones numeradas).

## Reglas de contenido (obligatorias)
1. Escriba en **español** neutro y formal, con tildes y eñes correctas. Use imperativo de cortesía («Retire», «Verifique»).
2. **Solo información verificable en las fuentes anteriores.** No invente procedimientos, parámetros, tiempos, códigos de error, frecuencias ni compatibilidades.
   Si un dato no aparece en las fuentes, márquelo `[verificar]` o no lo incluya.
3. Solo Form 4 (y Form 4B cuando el artículo diga que aplica). No presente procedimientos de Form 3, Form 2 ni Form 4L como si fueran de la Form 4.
   Si un artículo genérico SLA aplica a todas las impresoras, indíquelo. Nada de láser, FDM, filamento, boquillas, extrusor, AMS, Bambu Lab ni H2S.
4. Seguridad: nunca recomiende IPA para limpiar la piel (la SDS indica agua y jabón). Nunca recomiende verter resina, IPA contaminado
   o soluciones de lavado al desagüe, suelo o fregadero. La resina curada no es automáticamente residuo ordinario: remita a la normativa local
   y al procedimiento institucional. No use espátulas metálicas sobre la película del tanque. No indique una vida útil universal del tanque.
   No dé tiempos universales de lavado o curado: use las tablas oficiales por material. No lubrique nada salvo que Formlabs lo indique
   (existe el artículo oficial del husillo del eje Z). No recomiende destilar IPA en casa ni fuentes de calor domésticas para secar piezas.
   No recomiende habilitar acceso remoto, nube ni Wi-Fi sin autorización de seguridad informática. No incluya IP, contraseñas, nombres de red ni números de serie.
   No afirme aprobación institucional ni del fabricante. Las recomendaciones institucionales se marcan como propuestas `[ACP]`.
5. Cada dato importante lleva una **etiqueta** al final del texto, entre corchetes:
   - `[oficial]` = OFICIAL FORMLABS (artículo, manual o especificación oficial)
   - `[SDS]` = DOCUMENTACIÓN SDS · `[TDS]` = DOCUMENTACIÓN TDS
   - `[ACP]` = RECOMENDACIÓN ACP PROPUESTA (buena práctica institucional sugerida, no aprobada)
   - `[opcional]` = accesorio o función opcional
   - `[verificar]` = POR VERIFICAR en el equipo institucional o con documentación adicional
   - `[tecnico]` = solo TÉCNICO AUTORIZADO (reparaciones, sustitución de LPU, placa base, etc.)
6. Nombres de menús, botones y mensajes de la pantalla: consérvelos en inglés tal como aparecen (p. ej. «Settings › Maintenance»), con traducción entre paréntesis la primera vez.
7. Imágenes: use solo URL que aparezcan literalmente en las líneas `[IMG]` de los artículos (cópielas exactas). Describa en español qué muestra.
   No use imágenes de Form 3 para representar la Form 4. Si hace falta una foto que solo puede tomarse en el equipo institucional, indíquelo como foto pendiente.
8. Registre siempre la URL del artículo fuente.
9. Salida: **JSON válido UTF-8** (no JS). Valide al final con: `node -e "JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'));console.log('ok')" <archivo>`.

## Numeración de capítulos (fija; úsela en los campos `cap`)
| n | Título | n | Título |
|---|---|---|---|
| 1 | Introducción, objetivo y alcance | 19 | Form Cure y poscurado |
| 2 | Seguridad y manejo de productos químicos | 20 | Retiro de soportes y acabado final |
| 3 | Especificaciones técnicas | 21 | Calibración y precisión dimensional |
| 4 | Componentes y tecnología LFD | 22 | Defectos de impresión y calidad |
| 5 | Instalación y preparación inicial | 23 | Mantenimiento preventivo: programa general |
| 6 | Encendido y apagado | 24 | Limpieza general, exterior, sensores y ventilación |
| 7 | Pantalla táctil y configuración | 25 | Mantenimiento del tanque y del mezclador |
| 8 | Conexión a red, PreForm y Dashboard | 26 | Mantenimiento de la plataforma |
| 9 | Resinas y materiales | 27 | Mantenimiento del sistema óptico |
| 10 | Cartuchos de resina | 28 | Eje Z y sistema mecánico |
| 11 | Tanque de resina | 29 | Mantenimiento de Form Wash y Form Cure |
| 12 | Mezclador de resina | 30 | Derrames de resina |
| 13 | Plataforma de impresión | 31 | Mensajes de error y diagnóstico |
| 14 | Software PreForm | 32 | Firmware y actualizaciones |
| 15 | Primera impresión paso a paso | 33 | Herramientas, consumibles y repuestos |
| 16 | Monitoreo, retiro de piezas e impresiones fallidas (incluye Print Cleaning Sheet) | 34 | Registros: calendario, inventario, tanques y bitácora |
| 17 | Form Wash y lavado de piezas (incluye lavado manual) | 35 | Soporte técnico, referencias y datos por verificar |
| 18 | Secado de piezas | | |

## Identificadores de guías paso a paso (fijos; úselos en `guias`)
desembalar, instalar-impresora, encender, apagar, conectar-wifi, conectar-preform, instalar-tanque, retirar-tanque,
instalar-mezclador, retirar-mezclador, instalar-plataforma, retirar-plataforma, instalar-cartucho, cambiar-resina, primera-impresion,
inspeccionar-tanque, limpiar-tanque, imprimir-lamina-limpieza, retirar-impresion-fallida, limpiar-mezclador, limpiar-plataforma,
limpiar-release-texture, identificar-tanque-danado, sustituir-tanque, ajustar-paralelismo, limpiar-husillo-z, limpiar-filtro-malla,
derrame, derrame-extenso, actualizar-firmware, mantenimiento-preventivo, preparar-modelo-preform, orientar-modelo, generar-soportes,
piezas-huecas, retirar-piezas, usar-form-wash, cambiar-solvente, secar-piezas, usar-form-cure, retirar-soportes, diagnosticar-adhesion,
diagnosticar-mezclador, solicitar-soporte, configurar-finish-kit, fit-tuning

## Formato A — Capítulos (`caps_XX-YY.json`)
```json
[
 { "n": 11, "id": "tanque", "icon": "tank", "nivel": "Operador capacitado",
   "titulo": "Tanque de resina",
   "resumen": "Una o dos frases.",
   "secciones": [
     { "id": "11.1", "t": "Título de la sección",
       "p": "Párrafo introductorio breve y claro (opcional).",
       "items": ["Viñeta con dato concreto [oficial]", "Otra viñeta [ACP]"],
       "av": [{ "nivel": "ADVERTENCIA", "txt": "Texto de la advertencia [oficial]" }],
       "tabla": { "cab": ["Col 1", "Col 2"], "filas": [["a", "b"]], "nota": "Fuente o aclaración" },
       "imgs": [{ "u": "https://... (URL exacta de una línea [IMG])", "desc": "Qué muestra, en español", "fuente": "https://formlabs.com/global/support/<slug>/" }],
       "guias": ["inspeccionar-tanque"],
       "fuentes": ["https://formlabs.com/global/support/<slug>/"] }
   ] }
]
```
- `nivel` del capítulo: «Todos», «Usuario nuevo», «Operador capacitado» o «Técnico autorizado».
- Niveles de aviso: PELIGRO, ADVERTENCIA, PRECAUCIÓN, AVISO, NOTA.
- `icon`: elija entre book, shield, chip, target, box, power, monitor, wifi, drop, cartridge, tank, mixer, platform, layers, play, eye, wash, sun, wind, tool, ruler, grid, calendar, wrench, spray, alert, refresh, package, clipboard, help.
- Entre 5 y 10 secciones por capítulo; entre 4 y 10 viñetas por sección. Contenido real y útil: cifras, nombres, pasos y criterios concretos tomados de las fuentes.
  Incluya 1–3 imágenes oficiales por sección cuando existan en los artículos de la Form 4.

## Formato B — Guías (`guias_N.json`)
```json
{
 "inspeccionar-tanque": {
  "t": "Inspeccionar el tanque de resina",
  "cap": 25, "nivel": "Básico", "autorizacion": "Operador capacitado",
  "tiempo": "No indicado",
  "objetivo": "Qué se logra.",
  "cuando": "Cuándo hacerlo (según la fuente).",
  "condiciones": "Estado inicial del equipo (p. ej., impresora encendida en reposo, sin trabajo en curso).",
  "herr": ["Herramienta o material oficial"],
  "epp": ["Guantes de nitrilo", "Gafas de seguridad"],
  "av": [{ "nivel": "PRECAUCIÓN", "txt": "..." }],
  "pasos": [
    { "t": "Título corto del paso", "txt": "Instrucción completa.", "img": "https://... URL exacta [IMG] o null",
      "desc": "Descripción de la imagen en español", "av": [{ "nivel": "NOTA", "txt": "..." }],
      "pend": "Solo si img es null: describa la foto que debe tomarse en el equipo institucional" }
  ],
  "final": ["Comprobación final 1", "Comprobación final 2"],
  "video": null,
  "fuente": ["https://formlabs.com/global/support/<slug>/"],
  "oficial": true
 }
}
```
- `nivel`: Básico, Intermedio o Avanzado. `autorizacion`: Usuario nuevo, Operador capacitado o Técnico autorizado.
- `tiempo`: solo si la fuente lo indica; si no, «No indicado».
- Cada paso necesita su propia imagen. No reutilice la misma imagen para acciones distintas: si no hay imagen oficial específica, ponga `img: null` y describa la foto pendiente en `pend`.
- `oficial: true` cuando la guía traduce un procedimiento oficial; `false` cuando es una guía compuesta por la ACP a partir de varias fuentes (indíquelo en `objetivo`).
- `video`: ID de YouTube solo si aparece en el artículo como `[VIDEO]` (copie el ID exacto); si no, null.
- Entre 4 y 20 pasos por guía.
