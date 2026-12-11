# Investigación técnica — Manual Formlabs Form 4

Versión 1.0 · diciembre de 2026 · División de Ingeniería, Autoridad del Canal de Panamá · Material de consulta interna.

## 1. Alcance y método

- Equipo: impresora de resina **Formlabs Form 4** (tecnología Low Force Display™, MSLA), con Form Wash, Form Cure y PreForm. La Form 4B solo se menciona cuando el artículo oficial indica que aplica.
- Se excluyó contenido de Form 2, Form 3 y Form 4L presentado como Form 4. Los códigos de error exclusivos de la Form 4L se descartaron (sección 31.10).
- Fuentes: exclusivamente documentación oficial de Formlabs (artículos de soporte, páginas de producto y especificaciones, SDS, TDS y videos de sus canales oficiales), consultada en diciembre de 2026.
- Cada afirmación del manual lleva una etiqueta de origen: oficial, SDS, TDS, recomendación ACP (propuesta pendiente de aprobación), opcional, por verificar o técnico autorizado.
- No se inventaron procedimientos, parámetros, códigos, frecuencias ni compatibilidades; donde la fuente no es concluyente, el dato queda «por verificar».

## 2. Fuentes consultadas

| Grupo | Referencias |
|---|---|
| Artículos de soporte de Formlabs | 168 |
| Hojas de datos de seguridad (SDS) | 29 |
| Hojas de datos técnicos (TDS) | 22 |
| Páginas oficiales de producto y especificaciones | 2 |
| Videos oficiales | 49 |

Detalle en `06_Fuentes_y_Referencias/Referencias.md`. Textos de los artículos en `06_Fuentes_y_Referencias/Documentacion_Oficial/`.

## 3. Especificaciones técnicas oficiales

Fuente: https://formlabs.com/3d-printers/resin/tech-specs/ (diciembre de 2026). Valores anunciados por el fabricante; el desempeño real depende del material, la geometría y la configuración.

### Tecnología

| Característica | Valor |
|---|---|
| Tecnología | Estereolitografía enmascarada (MSLA) |
| Motor de impresión | Low Force Display™ (LFD) |
| Componentes clave | Unidad de retroiluminación (Backlight Unit), Light Processing Unit 4 (LPU 4), Release Texture, tanque de película flexible, sistemas de control inteligente y manejo automático de resina |
| Fuente de luz | 60 LED de longitud de onda uniforme con matriz de lentes plano-convexas y refrigeración por aire integrada; 405 nm; 16 mW/cm² en el plano de curado; píxel de 50 µm |
| Sensor de fuerza | Sensor de fuerza del eje Z: optimiza la calidad y la velocidad según la geometría y el material |
| Soportes | Generación automática; retiro con poco esfuerzo (light-touch) |

### Impresión

| Característica | Valor |
|---|---|
| Volumen de impresión (an × pr × al) | 20,0 × 12,5 × 21,0 cm (5,3 L) |
| Área de impresión | 250 cm² |
| Longitud máxima de pieza | 27,3 cm |
| Resolución XY | 50 µm, con antialiasing preajustado para resolución subpíxel |
| Grosor de capa | 25–200 µm (depende del material) |
| Velocidad | Hasta 100 mm/h como máximo; 45 mm/h de media con resinas de uso general; 30–40 mm/h típico con materiales funcionales |
| Tolerancias dimensionales típicas (XY) | 1–30 mm: ±0,15 % (mín. ±0,02 mm); 31–80 mm: ±0,2 % (mín. ±0,06 mm); 81–150 mm: ±0,3 % (mín. ±0,15 mm) |
| Fiabilidad | 99 %, medida por un laboratorio externo independiente |
| Materiales | 23 materiales Formlabs, o de terceros mediante Open Material Mode (el catálogo de la tienda puede listar más; ver capítulo 9) |
| Materiales biocompatibles | No (disponibles en la Form 4B) |

### Resina y tanque

| Característica | Valor |
|---|---|
| Cartuchos | 1 cartucho, tipo Resin Cartridge V2 |
| Calentamiento de resina | Por conducción de alta velocidad con medición de temperatura por infrarrojos; calienta la resina a 25–45 °C según el material |
| Vida útil estimada del tanque | Más de 75 000 capas con cualquier material Formlabs (p. ej., unas 190 impresiones de un modelo de 39 mm de altura media a 100 µm). Es una estimación del fabricante, no una vida útil garantizada |

### Sensores y control

| Característica | Valor |
|---|---|
| Sensores | Calentamiento con sensor infrarrojo, nivel de resina por ultrasonido, sensor de fuerza del eje Z, celda de carga del cartucho, sensor de nivelación de la impresora y cámara |
| Cámara | Integrada, 2592 × 1944 (5 MP); monitoreo remoto, historial y timelapses; puede desactivarse, cubrirse o retirarse |
| Pantalla | Táctil interactiva de 7" (1280 × 800). Idiomas: inglés, alemán, francés, español, italiano, japonés y chino simplificado |
| Alertas | En pantalla, SMS o correo vía Dashboard, altavoz y notificaciones de Form Mobile App |

### Equipo e instalación

| Característica | Valor |
|---|---|
| Dimensiones de la impresora (an × pr × al) | 39,8 × 36,7 × 55,4 cm |
| Espacio mínimo de acceso (an × pr × al) | 40,7 × 47,8 × 84,4 cm |
| Peso | 18,3 kg |
| Entorno de funcionamiento | 18–28 °C |
| Alimentación | 100–240 V CA, 4,8 A, 50/60 Hz, 480 W |
| Conectividad | Wi-Fi (2,4 y 5 GHz; IEEE 802.11 b/g/n/ac; WPA/WPA2), Ethernet (1000 Mbit) y USB-C 2.0. La conexión institucional debe definirla Tecnología de la Información (POR VERIFICAR) |

### Software

| Característica | Valor |
|---|---|
| Programas | PreForm, Dashboard y Form Mobile App |
| Requisitos de PreForm | Windows 10 de 64 bits o posterior (ARM no compatible) o macOS 13 o posterior; OpenGL 2.1; 4 GB de RAM (8 GB recomendados) |
| Archivos de PreForm | STL, OBJ, 3MF, otros formatos de malla y formatos CAD nativos; salida en archivo FORM |
| Dashboard | Gestión de impresiones e impresoras en la nube; su uso institucional requiere autorización (recomendación ACP) |

## 4. Contenido resultante

| Elemento | Cantidad |
|---|---|
| Capítulos | 35 |
| Secciones | 312 |
| Guías paso a paso | 46 (37 oficiales traducidas, 9 compuestas por la ACP a partir de varias fuentes oficiales) |
| Pasos de guía | 489 |
| Materiales | 32 |
| Combinaciones de lavado y curado (tabla oficial) | 69 |
| Mensajes de error | 90 |
| Defectos de impresión | 24 |
| Casos de diagnóstico | 30 |
| Componentes | 31 |
| Herramientas, consumibles y repuestos | 62 |
| Tareas de mantenimiento | 75 (14 propuestas ACP) |
| Datos institucionales por verificar | 57 |
| Afirmaciones del contenido marcadas «por verificar» | 239 |

### Materiales por familia

| Familia | Materiales |
|---|---|
| Uso general | 12 |
| Resistente al impacto | 6 |
| Elastomérica | 4 |
| Especial | 3 |
| Fundición (casting) | 3 |
| Alta rigidez | 2 |
| Uso general (también Dental) | 1 |
| Resistente a la temperatura | 1 |

### Materiales con verificación específica solicitada

- **Grey Resin V5** (V5 (FLGPGR05)): Impresoras (tienda): Form 4, Form 4B, Form 4L, Form 4BL. Tanque: Form 4 Resin Tank. Plataformas: Form 4 Build Platform, Form 4 Flex Build Platform.
  - Verificada para Form 4: la TDS de Grey Resin V5 declara datos obtenidos en Form 4. No use cartuchos de Grey Resin V4 o V4.1 (FLGPGR04/FLGPGR41) suponiendo que son la misma formulación: la V5 es la generación Form 4 y no se mezcla con versiones anteriores. En Form 4L hay además ajuste de 150 µm (no aplica a la Form 4). Vida útil recomendada: 24 meses
- **Flame Retardant Resin** (V1 (FLFRGR01)): Impresoras (tienda): Form 4, Form 4B, Form 4L, Form 4BL. Tanque: Form 4 Resin Tank. Plataformas: Form 4 Build Platform, Form 4 Flex Build Platform.
  - Compatibilidad con Form 4/4B confirmada por la tienda y por Choosing the right material (50 y 100 µm). La clasificación UL 94 V-0 (Blue Card) y los ensayos FAR 25.853 se obtuvieron en impresoras Form 3; no se encontró documentación que extienda la certificación a la Form 4. Antes de usar piezas con requisito de resistencia al fuego, confirme con Formlabs o con el fabricante la validez en Form 4 (POR VERIFICAR) El artículo de uso menciona Build Platform 2, propia de Form 3. Vida útil recomendada: 18 meses

## 5. Discrepancias registradas en las fuentes

### 35.9 Discrepancias registradas en las fuentes

- Ruta de la versión de firmware: el artículo genérico indica Settings › System › Printer Details; el de actualización indica Settings › Firmware Updates para la Form 4, y los datos del equipo están en Settings › General › About this printer (POR VERIFICAR)
- Error 1.5.1: la fuente pide un ambiente «below 18 °C», pero el rango de funcionamiento especificado es de 18 a 28 °C (POR VERIFICAR)
- Concentración de IPA: los artículos de derrames citan IPA limpio al 70 % o más; la limpieza de la textura de liberación, al 90 % o más no reciclado; el lavado, al 90 % o más. Use al menos el 90 % en la óptica (recomendación ACP)
- Limpieza de la LPU: el programa de mantenimiento indica toallita fotográfica seca y perilla sopladora (IPA solo si hace falta); el artículo de la textura de liberación indica toallita no abrasiva empapada en IPA (POR VERIFICAR)
- Resina curada: varios artículos permiten desecharla como residuo doméstico; en la ACP, la eliminación sigue la normativa local y el procedimiento institucional (recomendación ACP)
- Error 1.6.9: «Tank missing alert» en el programa de mantenimiento y «Tank is missing» en el artículo de errores (POR VERIFICAR)
- Nombre de serie: etiqueta trasera y Settings › General › About this printer (artículo de desembalaje), frente a tocar el icono de la impresora en Home (programa de mantenimiento) (POR VERIFICAR)
- El artículo de desembalaje enlaza la configuración del Finish Kit con un artículo de la Form 2; use el artículo específico de la generación Form 4 (POR VERIFICAR)

### 31.10 Alcance de la biblioteca y discrepancias registradas

- Se excluyeron los códigos exclusivos de la Form 4L: 1.1.51 a 1.1.56 (ventiladores dobles), 1.6.4 a 1.6.7, 1.9.9 a 1.9.12, 1.22.3, 1.22.4, 1.227.2 a 1.227.4 y 1.227.6
- Los códigos 1.6.27, 1.6.28, 1.9.22, 1.9.23, 1.22.2 y 1.227.1 son exclusivos de la generación Form 4
- Discrepancia: para el error 1.5.1, el artículo pide un ambiente «below 18 °C», mientras que la especificación de la Form 4 indica de 18 a 28 °C y el error 1.3.3 usa 28 °C como límite (POR VERIFICAR)
- Discrepancia: el programa de mantenimiento llama «Tank missing alert» al error 1.6.9 y el artículo de errores, «Tank is missing» (POR VERIFICAR)
- Discrepancia: el grupo 227 se declara con subcódigos 1 a 4, pero se documentan 1.227.5 y 1.227.6 (POR VERIFICAR)
- Los códigos 1.23.3, 1.196.3, 1.225.1 y 1.240.5 se documentan sin el texto del mensaje en pantalla; compruebe el texto exacto en el equipo cuando aparezcan (POR VERIFICAR)
- Las fichas de la biblioteca reflejan el artículo consultado el 2026-12-03; revíselas cuando Formlabs actualice el artículo o el firmware (recomendación ACP)

## 6. Limitaciones

- 253 fotografías del equipo institucional están pendientes. Mientras tanto el manual muestra una imagen oficial de referencia del paso (158) o la imagen general de la guía (95), siempre con la marca de foto pendiente.
- Las posiciones de los puntos del mapa de componentes son aproximadas sobre imágenes oficiales.
- Los videos se reproducen desde YouTube y requieren internet; el resto del manual funciona sin conexión.
- Dos animaciones oficiales del cambio de solvente del Form Wash (G-cambiar-solvente-03 y -04) no pudieron descargarse (la URL devuelve una página web) y quedaron como fotografías pendientes.
- Un artículo de la Form 2 («Cleaning after a resin spill») figura como fuente secundaria de una recomendación ACP sobre la limpieza de la cubierta; no se presenta como procedimiento de la Form 4.
- Los datos de configuración institucional (red, ubicación, responsables, inventario) no se publican y deben registrarse localmente.
- Las fichas reflejan los artículos consultados en diciembre de 2026; revíselas cuando Formlabs actualice la documentación o el firmware.
