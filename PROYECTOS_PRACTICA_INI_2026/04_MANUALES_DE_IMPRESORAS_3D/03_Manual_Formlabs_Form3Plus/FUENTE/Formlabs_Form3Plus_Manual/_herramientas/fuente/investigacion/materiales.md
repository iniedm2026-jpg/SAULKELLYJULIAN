# Investigación — Materiales y resinas (capítulos 12, 13 y 14)

Autor: bloque «Materiales y resinas». Fecha de consulta de todas las fuentes: 2026-12-03.
Equipo: Formlabs Form 3+. Resinas del laboratorio: Grey Resin y Flame Retardant Resin.

## 1. Archivos entregados

| Archivo | Contenido |
|---|---|
| `capitulos/cap12.html` | Catálogo de resinas compatibles con la Form 3+ |
| `capitulos/cap13.html` | Guía especial de Grey Resin (con ficha rápida imprimible) |
| `capitulos/cap14.html` | Guía especial de Flame Retardant Resin (ficha técnica y ficha operativa) |
| `datos/materiales.json` | 25 materiales (24 con compatibilidad confirmada + Clear Cast en «verificar») |
| `datos/posprocesado.json` | 55 filas de lavado, 55 de curado y 29 de secado, cada una con su URL |
| `datos/fotos_materiales.json` | 25 imágenes oficiales y 6 fotografías pendientes del laboratorio |
| `datos/referencias_materiales.json` | 104 referencias (soporte, manuales, tienda, TDS y SDS) |

Las 132 URL distintas de los archivos JSON y todas las URL de los capítulos se comprobaron el 2026-12-03 (HTTP 200 o 206).

## 2. Fuentes principales y qué se tomó de cada una

| Fuente | URL | Datos usados |
|---|---|---|
| Choosing the right resin | https://formlabs.com/support/Choosing-the-Right-Material/ | Lista de resinas con «Form 3/3+»; tanques compatibles por resina; alturas de capa por versión e impresora; vida útil recomendada |
| Resin version history | https://formlabs.com/support/Resin-version-history/ | Códigos (FLGPGR04, FLGPGR41, FLFRGR01…), fechas de lanzamiento, versiones descontinuadas, «no se puede mezclar» (Grey V4.1) |
| Form Wash/Form Wash L time settings | https://formlabs.com/support/Form-Wash-Time-Settings/ | Tiempos de lavado en IPA y notas por material |
| Form Cure time and temperature settings | https://formlabs.com/support/Form-Cure-Time-and-Temperature-Settings/ | Form Cure V1 (1.ª gen.) |
| Form Cure (2nd Gen.) time and temperature settings | https://formlabs.com/support/Form-Cure-2nd-Generation-time-and-temperature-settings/ | Form Cure V2 (2.ª gen.), precalentamiento |
| Resin tank lifetime (Form 3/Form 3B) | https://formlabs.com/support/Resin-tank-lifetime-Form-3-Form-3B/ | Categorías de resinas agresivas, moderadas y no agresivas; vida máxima por tanque |
| Resin care | https://formlabs.com/support/Resin-Care/ | Almacenamiento 10–25 °C; lote y vencimiento; agitar; no devolver resina al cartucho |
| Washing prints with TPM | https://formlabs.com/support/Washing-prints-with-TPM/ | TPM compatible con todas las resinas en la Form Wash; enjuague; cera en resinas estándar; secar antes de la Form Cure |
| Formlabs Resin Washing Solution | https://formlabs.com/support/Formlabs-Resin-Washing-Solution/ | Equipos compatibles (Form Wash 2.ª gen. y Form Wash L); resinas incompatibles; enjuague y secado; daño a la Form Cure |
| Using Flame Retardant Resin | https://formlabs.com/support/Using-Flame-Retardant-Resin/ | Agitación 2 min; cebado del tanque; soportes y BP2; lavado de cavidades; secado con aire; poscurado con soportes; lija 600; aceite mineral invalida UL |
| TDS Flame Retardant V1 (ES/EN, Rev. 02, 26/07/2023) | https://media.formlabs.com/m/f2c7b38d49f6fba/original/-ES-Flame-Retardant-TDS.pdf | Certificaciones, espesores, proceso validado (nota 1), propiedades por ciclo de poscurado |
| TDS Grey Resin V4.1 (ES/EN, Rev. 01, 21/03/2025) | https://media.formlabs.com/m/6a3a9087233e74f5/original/-ES-Grey-Resin-V4-1-TDS.pdf | Propiedades verde/poscurada 30 min a 60 °C; condiciones de ensayo (Form 3, Form Wash 2.ª gen.) |
| SDS Grey V4.1 y FR (ES) | ver `referencias_materiales.json` | Palabra de advertencia, frases H, EPP y almacenamiento |
| Páginas de producto /products/<slug>/ | ver `materiales.json` | Precio de lista USD, SKU, tanque y plataforma compatibles, propiedades sin condiciones |
| Manual Form 3 (ES, REV 01) | https://media.formlabs.com/m/3ad60074ac39cfc0/original/-ES-Form-3-manual.pdf | Secado ≥ 30 min tras IPA; agitar cartucho; cambiar tanque y cartucho al cambiar de resina |

## 3. Decisiones de contenido

- **Compatibilidad:** solo se incluyeron materiales que «Choosing the right resin» lista con «Form 3/3+». Clear Cast Resin aparece solo con «Form 3» y «Form 3B»: se dejó con `compatible: "verificar"`.
- **Versiones:** se registró la versión de la generación Form 3, no la de Form 4 (Grey V4/V4.1, no V5; Tough 1500/2000 V1, no V1.1 ni V2; Flexible 80A V1, no V1.1 ni V2; Rigid 10K V1, no V1.1; Durable V2, no V2.1).
- **Propiedades:** se dieron con su fuente y condición. Para Black V4.1 se omitió la HDT porque la página de producto muestra 65 °C a 1.8 MPa y 55 °C a 0.45 MPa (incoherente). Para Tough 2000 V1 se usaron los valores de la tabla comparativa de «Using Flame Retardant Resin», porque el TDS en línea presenta datos obtenidos en Form 4.
- **Posprocesado:** la tabla oficial de lavado no distingue generación de Form Wash; se duplicó cada fila para 1.ª y 2.ª generación con esa aclaración. Resin Washing Solution solo se registró para Grey en la Form Wash (2.ª gen.), única combinación que el capítulo necesita y que la fuente permite. No se registraron combinaciones no publicadas (p. ej., FR en Finish Kit, FR con Resin Washing Solution).
- **Campos añadidos** a los esquemas (compatibles con el integrador): `precio.presentacion` y `precio.nota` en materiales; `ciclos` en lavado; `ajuste` y `precalentamiento_min` en curado. `tiempo_min` del lavado es el tiempo total (p. ej., 20 = dos ciclos de 10 min). `temp_c: null` significa «sin calor».
- **Imágenes:** la etiqueta oficial del cartucho (Resin Care) ya estaba registrada por otro autor como `res-cartucho-lote-aaaammdd`; se reutiliza ese id y se eliminó el duplicado propio. También se reutilizan `res-tanque-v21-etiqueta`, `res-tanque-v2-etiqueta`, `res-tanque-vida-pantalla` y `res-cartucho-cubierta-valvula`.
- `mat-grey-v41-piezas` procede de la página de Grey Resin (V5), pero el nombre del archivo de Formlabs la identifica como fotografía del TDS de Grey V4.1; se usa solo como ilustración de acabado.

## 4. Discrepancias encontradas entre fuentes oficiales

1. **Tanque para Flame Retardant Resin.** «Choosing the right resin» indica Form 3 Resin Tank V2/V2.1. La tabla de «Resin tank lifetime» no incluye FR en la lista de resinas agresivas y dice que las demás resinas son compatibles con todas las versiones (lo que incluiría V1). La tienda indica V2.1. El manual recomienda V2.1 y marca la diferencia como «Pendiente de confirmar».
2. **Clear Cast Resin y Form 3+.** Sin mención explícita de la Form 3+ (solo Form 3 y Form 3B); la tienda la vende para «Form 3».
3. **Model Resin.** «Choosing the right resin» indica tanque «Form 3 V2.1»; la tabla de vida de tanques la clasifica como moderadamente agresiva para todas las versiones.
4. **High Temp Resin, propiedades.** La página de producto da HDT 238 °C a 0.45 MPa; la tabla comparativa de «Using FR» da 142 °C. Dependen del poscurado; se indican ambas con su fuente.
5. **75 000 capas (página de FR).** Se refiere al tanque de Form 4; no se usó.
6. **Black V4.1 HDT** incoherente en la página de producto (ver §3).

## 5. Datos «Pendiente de confirmar»

| Dato | Qué falta | Dónde se confirma |
|---|---|---|
| Clasificación UL 94 de FR con la Form Cure (2.ª gen.), ciclo 5 min de precalentamiento + 10 min a 100 °C | El TDS (2023) solo documenta 70 °C/60 min en «Form Cure» | Soporte de Formlabs o distribuidor |
| Tanque V1 con FR | Discrepancia entre artículos (§4.1) | Soporte de Formlabs |
| Compatibilidad de Clear Cast con la Form 3+ | Mención explícita | Soporte de Formlabs |
| Versión de Grey Resin del laboratorio (V4 o V4.1) | Foto de la etiqueta del cartucho real (`lab-cartucho-grey`) | Etiqueta del cartucho y pantalla de la impresora |
| Ruta exacta en la pantalla táctil para ver material y versión del cartucho | No hay artículo verificado con la ruta | Pantalla del equipo (`lab-pantalla-cartucho-grey`) |
| Nombre del material Flexible 50A en versiones antiguas de PreForm | Puede figurar como «Elastic 50A Resin V2» | PreForm del laboratorio |
| Precio de PU Rigid 650/1000 y Castable Wax 40 | No están en la tienda (páginas 404) | Cotización con distribuidor |
| Precio en Panamá | La tienda publica precios de EE. UU. | Distribuidor autorizado |
| Efecto de pintura o recubrimientos sobre la clasificación UL de FR | Formlabs solo advierte sobre aceite mineral y lubricantes inflamables | Soporte de Formlabs / UL |
| Equipos de posprocesado del laboratorio (generación de Form Wash y Form Cure) | No consta en las fuentes | Inventario del laboratorio |

## 6. URL que respondieron con error (no se citan)

- https://formlabs.com/support/Post-Curing-Prints/ (404)
- https://formlabs.com/support/Removing-supports/ (404)
- https://formlabs.com/products/pu-rigid-650-resin/, …/pu-rigid-1000-resin/, …/castable-wax-40-resin/ (404)
- https://formlabs.com/support/Form-3-Resin-Tank-V2-1/ (404)

## 7. Dudas abiertas para el laboratorio

1. ¿Qué generación de Form Wash y de Form Cure tiene el laboratorio? Cambia los tiempos de curado de Grey y, sobre todo, la validez del proceso UL de FR.
2. ¿Las piezas de FR del laboratorio se usan donde se exige una clasificación UL 94 o FAR concreta? Si es así, conviene un registro de trazabilidad por lote (propuesto en el capítulo 14).
3. ¿Qué versión de Grey Resin hay en el cartucho actual?
4. ¿Se dispone de TPM o solo IPA? Para FR, el proceso validado admite ambos (IPA ≥ 99 % o TPM ≥ 99 %).
