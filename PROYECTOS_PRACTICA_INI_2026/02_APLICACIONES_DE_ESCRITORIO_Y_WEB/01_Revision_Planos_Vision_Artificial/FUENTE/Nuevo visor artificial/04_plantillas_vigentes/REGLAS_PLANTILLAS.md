# REGLAS DE PLANTILLAS: estilos de dibujo de Inventor (.styxml)

Analizado: 2026-10-13 con `07_herramientas/resumen_styxml.py` (salida completa en `_resumen_styxml_generado.md`). Los archivos originales no se modificaron.
**Estado: hechos extraídos de los archivos; la interpretación de códigos numéricos y la vigencia de cada estilo están PENDIENTES de confirmación en Inventor y por el senior.**

## 1. Inventario

| Archivo | Nombre interno del estándar | Exportado con | Unidad lineal (cotas) | Estilos de cota | Fuente de notas | Idioma de la lista de partes |
|---|---|---|---|---|---|---|
| ISO español | ISO español | Inventor v19 | mm | «Milimetros decimal» | ISOCPEUR 2.49 mm | Español: Ítem / Cant. / Componente / Descripción |
| 2021 ISO Español | 2021 ISO español | Inventor v23 | mm | «Milimetros decimal» | **Calibri** 2.49 mm (etiquetas Calibri 3.51 mm) | Español: Ítem / Cant. / Componente / Descripción |
| ISO Inglés | ISO inglés | Inventor v19 | mm (+ fracción in) | «milimetros»; «Copy of ANSI FRACTION» | ISOCPEUR 2.49 mm | Inglés: ITEM / QTY / PART NUMBER / DESCRIPTION |
| B español | **B inglés** | Inventor v19 | pulgadas | «Fraccion B español»; «Decimal pulg» | ISOCPEUR 2.49 mm | Español: Ítem / Cantidad / Componente / Descripción |
| 2021 B español | **B inglés** | Inventor v23 | pulgadas | «Fraccion B español»; «Decimal pulg» | **Calibri** 2.49 mm (etiquetas ISOCPEUR 3.51 mm) | Español: Ítem / Cantidad / Componente / Descripción |
| B inglés | B inglés | Inventor v19 | pulgadas | «Fraccion B español»; «Decimal pulg» | ISOCPEUR 2.49 mm | Inglés: ITEM / QTY / PART NUMBER / DESCRIPTION |

Todos traen: lista de partes «Parts List (ANSI)» (descripción interna "Based on ASME Y14.36M - 1989"; ver nota 4), «Weld Symbol (ANSI)», «Revision Table (ANSI)» y la misma lista de escalas: 1/4, 1/2, 1:1, 2:1, 3:1, 4:1, 5:1, 10:1. El atributo `Projection` vale "0" en los seis; su significado (1.er o 3.er ángulo) **no se puede afirmar desde el XML** y se verifica en Inventor (Administrador de estilos > Estándar > General > Tipo de proyección).

## 2. Formato numérico de las cotas (hechos del XML)

| Estilo | LengthUnit | Precisión lineal | Cero a la izquierda | Ceros a la derecha | Coherencia con ASME Y14.5-2018 |
|---|---|---|---|---|---|
| Milimetros decimal / milimetros (ISO) | 0 (mm) | 2 decimales | Sí | Suprimidos | Coincide con §4.3.1 (a)-(c), p. 13: cero inicial < 1 mm, sin ceros finales |
| Decimal pulg (B) | 3 (pulg) | 3 decimales | No | Mostrados | Coincide con §4.3.2 (a)-(b), p. 13: sin cero inicial; decimales según tolerancia |
| Fraccion B español (B) | 3 (pulg) | 4 (fracción) | No | Mostrados | ASME §4.3 exige acotación decimal salvo productos comerciales con tamaño nominal: **uso de fracciones pendiente de criterio** |

## 3. Reglas candidatas de uso (pendientes de validación)

| ID | Regla candidata | Fundamento | Estado |
|---|---|---|---|
| PL-01 | Plano métrico (preferente según Guía p. 27): usar un estilo ISO con cotas en mm | Guía §2.8 a | Pendiente |
| PL-02 | Plano en pulgadas solo cuando el diseño lo justifique: estilo B con «Decimal pulg» | Guía §2.8 a; ASME §4.3 | Pendiente |
| PL-03 | Para cumplir "Calibri" (Guía §B.4) solo los estilos "2021" lo traen en notas; definir si los "2021" son los vigentes | Guía p. 32 | **Requiere decisión (C-03)** |
| PL-04 | Las escalas de reducción de la Tabla 2 DM (1:2.5 a 1:100) no están en la lista de escalas del estilo; hay que añadirlas a la plantilla o confirmar cómo se gestionan | Guía p. 31 | **Requiere decisión (C-04)** |
| PL-05 | Lista de partes en español con encabezados Ítem / Cant. / Componente / Descripción y título "Lista de partes para …", coherente con el Anexo 33 | Anexo 33; estilos ISO español | Pendiente |
| PL-06 | Verificar en Inventor que `Projection` corresponda a **tercer ángulo** en todos los estilos | Guía p. 28 | **No verificable desde el XML** |

## 4. Observaciones

1. Los estilos "B español" y "2021 B español" se llaman internamente "B inglés"; un plano hecho con ellos mostrará ese nombre de estándar en Inventor. Es una observación de trazabilidad, no un error de dibujo.
2. La altura de nota de 2.49 mm (0.098 in) coincide en la práctica con los 2.5 mm de la Tabla 3 de la Guía. Las etiquetas de vista miden 3.51 mm, frente a 3.0 mm en la Tabla 3 (título de escala) y 6.0 mm (título). Comparación pendiente de criterio.
3. Falta la plantilla de hoja (.idw/.dwg con marco y cajetín). Sin ella, el formato de hoja y el cajetín quedan NO VERIFICABLES.
4. "ASME Y14.36M - 1989" es el texto de la descripción interna del estilo de lista de partes, tal como viene en Inventor. No se verificó a qué norma corresponde realmente: en la serie ASME, Y14.36 trata de textura superficial y las listas de partes están en Y14.34. Esa descripción no sirve como fundamento normativo.
