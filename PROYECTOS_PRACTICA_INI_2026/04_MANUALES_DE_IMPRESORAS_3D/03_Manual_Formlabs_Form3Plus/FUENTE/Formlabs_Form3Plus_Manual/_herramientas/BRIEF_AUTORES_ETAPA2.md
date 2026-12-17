# Instrucciones comunes para los autores de la etapa 2 (2026-12-14)

Manual Formlabs **Form 3+** para la Autoridad del Canal de Panamá (División de Ingeniería, Laboratorio de impresión 3D).
Un solo origen genera el manual HTML interactivo y el PDF. Ya existen 23 de 41 capítulos; usted escribe solo los archivos
que le asignaron. Otros autores trabajan en paralelo en otros capítulos y datos.

## Lea antes de escribir (obligatorio)

1. `_herramientas/ESPECIFICACION_CONTENIDO.md` — formato, componentes HTML permitidos, reglas técnicas y de estilo. Cúmplala al pie de la letra.
2. `D:/manual formlabs3/_investigacion/solicitud_capitulos.md` — lo que el usuario pidió para cada capítulo (copia literal). Cubra cada punto que aplique.
3. `_herramientas/INDICE_PARA_AUTORES.md` — secciones, procedimientos, listas e imágenes que ya existen. Enlace a ellos en lugar de repetir contenido.
4. Las notas de investigación de su tema en `_herramientas/fuente/investigacion/*.md` (hechos ya verificados, discrepancias y pendientes).
5. El manual oficial en texto: `D:/manual formlabs3/_investigacion/manual_form3plus_es_REV01.txt` (Form 3+ ES REV 01; busque con grep las partes de su tema).
6. Un capítulo existente como modelo de formato y tono: `cap08.html` (capítulo principal con procedimientos) o `cap13.html` (guía de material).

Todas las rutas relativas parten de `D:/manual formlabs3/Formlabs_Form3Plus_Manual/`.

## Reglas clave (resumen; manda la especificación)

- Equipo único: Form 3+. Lo de la «generación Form 3» se aclara como tal. Nada de Form 4, Form 3L, Form 2 o FDM presentado como Form 3+.
- No invente datos (tiempos, temperaturas, rutas de menú, códigos, precios, números de parte, URL, vídeos). Lo no confirmado:
  `<span class="tag verificar">Pendiente de confirmar</span>` con qué falta y dónde se confirma.
- Oficial (Formlabs) separado de las recomendaciones del laboratorio (`tag acp` o `callout acp`).
- Seguridad: nunca enseñe a desactivar sensores/interbloqueos ni a abrir LPU/carcasa; no verter resina ni solventes al desagüe.
- Usted, voz activa, punto decimal (`0.5 mm`), sin emojis. Menús en inglés dentro de `<span class="ui">…</span>` con traducción.
- Cada procedimiento con nivel de intervención (Operador / Técnico capacitado / Servicio especializado) y fuente.
- **Toda URL externa que cite debe responder hoy.** Compruébela: `curl -sIL -o /dev/null -w "%{http_code} %{url_effective}\n" "URL"`
  (si HEAD falla, pruebe GET con `-r 0-0`). Fecha de consulta de lo que usted verifique: **2026-12-14**.
- Lea la página antes de citarla (WebFetch o curl). Si una página no carga, no la cite.

## Imágenes

- Reutilice imágenes registradas (lista en el índice) por su `id` con `<figure class="fig" data-img="ID"></figure>`.
- Los archivos que ya están en `03_Recursos_Visuales/` pero aún no figuran en el índice (carpetas `Fotografias/Impresora`,
  `Componentes`, `Pantalla`, `Mantenimiento`, `Accesorios`, y los `eq-*` de otras carpetas) los está registrando otro autor
  **con id = nombre del archivo sin extensión** (por ejemplo `eq-pantalla-firmware`). Puede usarlos con ese id; ábralos antes con la herramienta Read para saber qué muestran.
- Si descarga imágenes nuevas: solo de fuentes oficiales de Formlabs, ábralas con Read, confirme que son generación Form 3 (o Form Wash/Cure),
  guárdelas en la carpeta de §6.1 y regístrelas en su propio `fuente/datos/fotos_<bloque>.json` (no edite los de otros).
- Fotos que debe tomar el laboratorio: entradas `tipo: "pendiente"` con id `lab-…` en su `fotos_<bloque>.json`; úselas solo si son de verdad necesarias.
- Ilustraciones SVG propias: solo esquemas simples e identificados como «Ilustración propia» (paleta de la especificación).

## Referencias

Registre cada fuente externa que cite en `fuente/datos/referencias_<bloque>.json` (esquema en la especificación §5, `fecha` = fecha en que la verificó).

## Anclas reservadas (contrato entre autores)

Otros capítulos ya enlazan a estas anclas, o los autores paralelos las usarán. **Si su capítulo las tiene asignadas, deben existir con ese id exacto
y con ese contenido.** Para enlazar a capítulos que se escriben en paralelo use solo `#cap-N` o estas anclas.

| Ancla | Capítulo | Contenido esperado |
|---|---|---|
| `#s5-3` | 5 | Desembalaje, pasador de envío y traslado de la impresora |
| `#proc-retirar-pasador-envio` | 5 | Procedimiento: retirar el pasador de envío (y nota para reinstalarlo al trasladar) |
| `#proc-nivelar-impresora` | 5 | Procedimiento: nivelar la impresora desde la pantalla |
| `#s6-12` | 6 | Restablecimiento de fábrica (qué borra, cuándo; el procedimiento ya está en `#proc-restablecimiento-fabrica`, cap. 27: enlácelo) |
| `#proc-cambiar-resina` | 11 | Procedimiento completo de cambio de resina |
| `#proc-reprogramar-tanque` | 11 | Procedimiento: reprogramar (reasignar) un tanque a otro material, si Formlabs lo documenta para la generación Form 3 |
| `#s18-2` | 18 | Altura de capa |
| `#s18-3` | 18 | Orientación y altura total |
| `#s18-7` | 18 | Piezas huecas (vaciado) y drenaje para ahorrar resina |
| `#cl-antes-de-imprimir` | 19 | Lista de verificación antes de imprimir |
| `#cl-durante-impresion` | 19 | Lista de verificación durante la impresión |
| `#cl-despues-de-imprimir` | 19 | Lista de verificación después de imprimir |
| `#s21-5` | 21 | Uso del Form Wash: lavar piezas (incluye volumen de las piezas y riesgo de desbordar el solvente) |
| `#s21-6` | 21 | Secado después del lavado |
| `#s21-7` | 21 | Control, separación por material y sustitución del solvente (IPA, TPM, Resin Washing Solution) |
| `#s22-5` | 22 | Instalación y alimentación eléctrica del Form Cure |
| `#proc-retirar-soportes` | 23 | Procedimiento: retirar soportes |
| `#s24-6` | 24 | Calibración / verificación del sensor de nivel de resina (enlace al procedimiento existente `#proc-recalibrar-sensor-nivel`) |
| `#s32-9` | 32 | Dashboard: supervisión remota |
| `#s32-10` | 32 | Actualización de firmware |
| `#s32-11` | 32 | Problemas de conectividad |

Procedimientos que ya existen y NO debe duplicar (enlácelos): `#proc-subir-registros-diagnostico` y `#proc-restablecimiento-fabrica` (cap. 27),
`#proc-impresion-prueba` y `#proc-documentar-defecto` (cap. 28), `#proc-detencion-segura` (cap. 30), `#proc-recalibrar-sensor-nivel`,
`#proc-medir-solvente-form-wash`, `#proc-sustituir-solvente-form-wash`, `#proc-limpiar-form-wash-exterior`, `#proc-limpiar-form-cure` (cap. 25),
y los de tanque, cartucho, mezclador y plataforma de los caps. 7 a 10 (vea el índice).

## Módulos interactivos

Marcadores permitidos en la especificación §4.9. En el PDF cada marcador se sustituye por tablas generadas desde los datos.
**No repita un módulo grande que ya está en otro capítulo** (diagnostico, galeria-defectos, calendario y registro de mantenimiento, controles de inventario):
enlace al capítulo. Los módulos con filtro `data-material` (tablas de lavado, curado, vida de tanques) sí pueden repetirse filtrados.

## Validación y entrega

- Valide sus capítulos (no escribe nada, es seguro en paralelo): `py _herramientas/validar_capitulo.py N [N…]` hasta 0 errores.
  Las «nota: imagen … pendiente de registrar» son aceptables. Para JSON: `py _herramientas/validar_capitulo.py --datos archivo.json`.
- **No ejecute** `compilar.py` ni `generar_pdf.py` (los ejecuta el integrador). No edite archivos de otros autores; si detecta un error en otro capítulo, inclúyalo en su informe.
- Python se invoca como `py` (no `python`). Hay Git Bash y PowerShell. Archivos en UTF-8.
- Use para temporales su propia carpeta: `C:/Users/FABLAB/AppData/Local/Temp/claude/s/598832038573/scratchpad/<su-bloque>/` (nunca dentro del proyecto).
- Informe final (máx. 300 palabras): archivos creados; secciones, procedimientos, imágenes por capítulo; datos «Pendiente de confirmar»;
  URL que no pudo verificar; discrepancias entre fuentes; errores vistos en otros capítulos.
