# Formato de los datos del manual interactivo Modix BIG-Meter V4

Todos los archivos de `02_Manual_Interactivo/data/` son JavaScript plano (sin módulos ni dependencias) que se cargan con
`<script>` antes del núcleo. `data/_base.js` crea `window.MDX` y las funciones de registro. Cada archivo solo llama a
esas funciones. Codificación UTF-8, comillas simples, sin comas colgantes problemáticas (se permiten en arreglos).

```js
/* Capítulo 25 · Husillos de bolas del eje Z — fuentes: ver «fuentes». */
MDX.cap({ ... });
```

## 1. Capítulos — `MDX.cap({...})` (un archivo por capítulo en `data/caps/NN-slug.js`)

```js
MDX.cap({
  id: 'mant-husillos',            // slug único, usado en la ruta #/cap/mant-husillos
  n: 25,                          // número de capítulo (1–35)
  t: 'Husillos de bolas del eje Z',
  icon: 'screw',                  // nombre de icono de assets/js/icons.js (ver lista al final)
  resumen: 'Una o dos frases para el índice, el buscador y las tarjetas.',
  aut: 'OPERADOR',                // nivel predominante: 'OPERADOR' | 'TECNICO' | 'MIXTO'
  portada: 'C8',                  // clave de imagen de portada (opcional)
  secs: [
    { id: 'identificacion', t: 'Identificación de los cuatro husillos', aut: 'OPERADOR', b: [ /* bloques */ ] },
  ],
  fuentes: [ // referencias del capítulo (se agregan a Referencias y al PDF)
    { cat: 'Modix', t: 'Maintenance (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/maintenance/', v: 'Gen4' },
  ],
});
```

Categorías de `fuentes.cat`: `Modix`, `Ensamblaje`, `IDEX`, `Duet`, `RepRapFirmware`, `BLTouch`, `Mecánica`, `Laminadores`,
`Filamentos`, `Mantenimiento`, `Videos`, `Fotografías`, `Otras`.

Los `id` de sección son slugs cortos (sin el id del capítulo). Ruta directa: `#/cap/<idcap>/<idsec>`.

### 1.1 Bloques (`b`)

Cada bloque es un arreglo cuyo primer elemento es el tipo.

| Bloque | Forma | Uso |
|---|---|---|
| Párrafo | `['p', 'texto']` | Texto con marcado en línea (ver 1.2). |
| Subtítulo | `['h', 'texto']` | Subtítulo dentro de la sección. |
| Lista | `['ul', ['a', 'b']]` / `['ol', ['a', 'b']]` | Viñetas / numerada. |
| Definiciones | `['dl', [['término', 'definición'], ...]]` | Glosarios, especificaciones cortas. |
| Tabla | `['tabla', ['Col1','Col2'], [['a','b'], ...], 'Título opcional']` | Celdas aceptan marcado en línea. |
| Procedimiento | `['pasos', [{ t: 'Título del paso', d: 'Explicación', img: 'C8', av: ['precaucion','texto'] }, ...]]` | Pasos numerados; `img` y `av` opcionales. |
| Aviso | `['av', nivel, 'texto', 'Título opcional']` | Niveles: `peligro` (rojo intenso), `advertencia` (naranja), `precaucion` (amarillo), `info` (azul), `ok` (verde), `opcional` (morado), `nota` (gris). |
| Figura | `['fig', 'C8', 'Pie de figura']` | Una imagen. |
| Galería | `['figs', [['C8','pie'], ['E51','pie']]]` | 2–6 imágenes. |
| Foto pendiente | `['pendiente', 'Qué debe fotografiarse en el equipo de la ACP']` | Marca «Fotografía institucional pendiente». |
| Ilustración | `['ilus', 'id-ilustracion', 'Pie']` | Diagrama SVG propio (data/ilustraciones.js). Se rotula «Ilustración educativa». |
| Comando | `['cmd', 'M119', 'Para qué se usa aquí']` | Tarjeta con enlace a la biblioteca y botón copiar. |
| Guía | `['guia', 'id-guia']` | Tarjeta que abre una guía paso a paso. |
| Video | `['video', 'idYouTube']` | Tarjeta de video (solo ids de data/videos.js). |
| Módulo | `['mod', 'nombre']` | Módulo interactivo incrustado: `heightmap`, `dwc`, `idex-modos`, `finales`, `materiales`, `defectos`, `componentes`, `comandos`, `calendario`, `bitacora`, `diagnostico`, `herramientas`. |
| Checklist | `['check', 'id-unico', ['ítem', 'ítem']]` | Lista marcable que se guarda en el navegador. |
| Diagnóstico | `['diag', 'id-arbol']` | Tarjeta que abre un árbol de diagnóstico. |
| Código | `['code', 'texto literal', 'Etiqueta']` | Bloque monoespaciado (ejemplos educativos). |

### 1.2 Marcado en línea

- `**negrita**`, `` `G28` `` (código; si es un comando de la biblioteca se enlaza solo), `[texto](#/cap/idex/zc0-zc1)` enlace interno, `[texto](https://…)` enlace externo.
- Etiquetas de fuente/autorización (se muestran como insignias de color):
  `{MODIX}` oficial Modix · `{DUET}` oficial Duet3D · `{COMP}` oficial del fabricante del componente ·
  `{ACP}` recomendación ACP propuesta (no es política aprobada) · `{OPC}` opcional/accesorio ·
  `{VERIFICAR}` por verificar en el equipo · `{TEC}` solo técnico autorizado · `{SIM}` simulación educativa · `{ILUS}` ilustración.

## 2. Imágenes

Claves (no rutas) en `img`, `fig`, `figs`, `portada`, etc.:

- `C<n>` → imagen oficial n de `scratchpad/hojas_cal/_mapa.json` (calibración, mantenimiento, DWC, IDEX…).
- `E<n>` → imagen oficial n de `scratchpad/hojas_ens/_mapa.json` (ensamblaje, cableado, sensores, seguridad…).
- `W:<archivo>` → imagen del sitio público modix3d.com en `scratchpad/img_web/` (ej. `W:BIG-Meter-V4_web.jpg`).

`_herramientas/construir_imagenes.mjs` recorre los datos, asigna códigos `MDX-###`, copia y optimiza las imágenes
a `03_Imagenes_Modix/<carpeta>/` y `02_Manual_Interactivo/assets/img/fotos/`, y genera `data/photos.js` y la lista
maestra. El pie de figura de su primer uso es el título de la imagen. Nunca usar imágenes de otras impresoras ni de
la generación 5 como si fueran de la V4.

## 3. Otros registros

```js
MDX.guia({ id, t, cap: 'mant-husillos', nivel: 'Básico'|'Intermedio'|'Avanzado', aut: 'OPERADOR'|'TECNICO',
  tiempo: '20–30 min (estimación ACP)' | 'No indicado', obj: 'Objetivo', portada: 'C8',
  herr: ['…'], epp: ['…'], av: [['peligro','…']], cond: ['Condición inicial…'],
  pasos: [{ t, d, img: 'C8', av: ['precaucion','…'], cmd: 'G28' }],
  check: ['Comprobación final…'], rel: ['otra-guia'], fuente: [{ t, u }] });

MDX.diag({ id, t, cat: 'Energía y arranque'|'Red y comunicación'|'Temperatura'|'Extrusión'|'Movimiento y ejes'|
  'Sensores y calibración'|'IDEX'|'Errores del firmware'|'Calidad',
  sint: ['síntomas/palabras clave'], ini: 'n1',
  nodos: {
    n1: { q: '¿Pregunta?', op: [['Respuesta', 'n2'], ['Otra', 'n3']] },
    n2: { fin: 'accion'|'ok'|'stop'|'tecnico', t: 'Causa probable y qué hacer', links: ['#/guia/…', '#/cap/…'], cmd: ['M119'] },
  } });   // 'stop' = detener y pedir técnico (peligro); 'tecnico' = escalar.

MDX.gcode({ c: 'M119', n: 'Consultar los finales de carrera', cat: 'Sensores', tipo: 'consulta'|'modifica'|'movimiento'|'calor'|'emergencia'|'red'|'archivo',
  riesgo: 'bajo'|'medio'|'alto'|'critico', aut: 'OPERADOR'|'TECNICO', sint: 'M119', fn: '…', params: [['P', '…']],
  ej: 'M119', res: 'Resultado esperado', av: 'Advertencias', ver: 'RepRapFirmware 3.x', u: 'URL oficial exacta', v4: 'Uso en la BIG-Meter V4' });

MDX.comp({ id, n, en, vista: 'exterior'|'cabezal'|'electronica'|'ejez', x: 52.5, y: 30, img: 'E207',
  ubic, fn, prec, mant, prob, rel: ['#/cap/…', '#/guia/…'], fuente: 'MODIX' });  // x,y en % sobre la imagen de la vista

MDX.mant({ id, n, comp, grupo: 'antes'|'despues'|'semanal'|'mensual'|'trimestral'|'semestral'|'anual'|'horas'|'desgaste'|'reparacion'|'traslado',
  dias: 90 | null, horas: 250 | null, fuente: 'MODIX'|'COMP'|'ACP', fuenteTxt: 'Modix: cada 3 meses', aut, proc: '#/guia/…', obs });

MDX.ver({ id, dato, cat: 'POR VERIFICAR'|'OFICIAL MODIX'|'OFICIAL DUET3D'|'OFICIAL DEL COMPONENTE'|'RECOMENDACIÓN ACP PROPUESTA'|'OPCIONAL'|'TÉCNICO AUTORIZADO',
  doc: 'Lo que dice la documentación', como: 'Cómo verificarlo en el equipo', cap: 'id-cap' });

MDX.video({ id: 'ytid', t: 'Título en español', orig: 'Título original', canal, dur: '1:18', lang: 'en'|'es', cat, desc, caps: ['idex'], oficial: true|false });
MDX.material({ id, n, fam, dif: 1..5, temp, cama, boq, vel, secado, vent, adh, prob, apps, fuente, nota });
MDX.defecto({ id, t, en, ilus: 'id-svg', img: 'C67', desc, sint, causas, comprobar, sol1, sol2, prev, aut, rel, videos });
MDX.herramienta({ id, n, cat: 'Herramienta'|'Lubricante y limpieza'|'Repuesto'|'Sensor'|'Calibración', img, uso, cuando, prec, inv: 'POR VERIFICAR' });
MDX.checklist({ id, t, grupo, items: ['…'] });
MDX.ilus('id', '<svg viewBox="0 0 400 240">…</svg>');   // usar currentColor y var(--…) para tema claro/oscuro
```

## 4. Reglas de redacción

1. Español formal e impersonal, claro para personal sin experiencia. Términos técnicos en inglés entre paréntesis la primera vez.
2. Solo datos verificables. Fuente principal: textos del área de clientes de Modix guardados en el scratchpad
   (`modix_sitio/`, `modix_ens/`), especificaciones Gen4 archivadas (`modix_wb/`), docs.duet3d.com y fabricantes.
   Lo no confirmado se marca `{VERIFICAR}`; las propuestas propias, `{ACP}`.
3. No mezclar: Gen3/Gen4/Gen5; Duet 2/Duet 3; BLTouch/herramienta IDEX/puck; Bed Tilt/Bed Leveling (compensación);
   nivelación/Z offset; husillos de bolas/guías lineales; sensor de filamento (atasco)/detector de choque;
   pausa/paro de emergencia; deshabilitar motores/apagar.
4. Nunca indicar conectar o desconectar conectores con la electrónica energizada.
5. Sin IP, SSID, contraseñas ni datos internos. Ejemplos de red con marcadores genéricos (`"NombreDeRed"`).
6. No recomendar actualizar el firmware a la última versión: Modix soporta 3.5.3 para la V4.
7. Ningún texto de Bambu Lab, H2S, AMS o Bambu Studio.

## 5. Iconos disponibles

home, list, shield, alert, info, check, x, plus, minus, search, chevL, chevR, chevD, menu, sun, moon, book, bookmark,
camera, image, video, play, qr, calendar, clock, wrench, screw, tool, gauge, thermo, fan, flame, bolt, plug, wifi,
monitor, touch, cpu, chip, sliders, cube, layers, nozzle, spool, filament, target, ruler, move, axes, idex, bed,
pulse, help, sparkle, graduation, clipboard, file, folder, download, upload, print, copy, terminal, code, link,
external, filter, grid, compare, user, tag, star, flag, eye, speaker, mic, trash, edit, save, refresh, lock, box,
belt, rail, sensor, stop, pause, power, history, map.
