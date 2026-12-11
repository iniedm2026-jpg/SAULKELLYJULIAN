# COBERTURA

Actualizado: 2026-11-11 (aplicación 2.5.0). Juegos analizados por la aplicación: cv2010_5029 (30 planos), más los PDF reales de `../pruebas/reales` y las hojas de control de `../entrenamiento/control` (ver B3). Ninguno revisado todavía por el senior.

## A. Tipos de plano de Diseño de Máquinas

| Tipo | Ejemplo de referencia disponible | Casos revisados | Criterios validados | Estado |
|---|---|---|---|---|
| Ensamble / mecanismo (E) | Anexo 32 (SK-55-17, 1 hoja de 4) | 0 (3 analizados por la aplicación: 5029-201, -208, -213) | 0 | Sin revisión del senior |
| Partes (P) | Anexo 33 (4005-0040-M-0001, 1 hoja de 2) | 0 (26 analizados por la aplicación, fundición, mecanizado, sellos y tornillería) | 0 | Sin revisión del senior |
| Lista de planos y notas | Ninguno de la Guía | 0 (5029-200 analizado por la aplicación) | 0 | Tipo no previsto en la lista DM; la aplicación aplica solo identificación, cajetín, texto y pintura |
| Fabricación soldada | Anexos 32-33 (notas y símbolos) | 0 (5029-208 tiene símbolos de soldadura) | 0 | Sin norma AWS en biblioteca |
| Hojalatería (plan de desarrollo) | Ninguno | 0 | 0 | Sin ejemplo |
| Hidráulico / neumático (H) | Anexo 34 (5807-421, 1 hoja de 2) | 0 | 0 | Sin ISO 1219 en biblioteca |
| Pieza mecanizada con tolerancias geométricas | Ninguno | 0 | 0 | Solo ASME Y14.5 disponible |

## B. Familias de equipo

| Familia | Casos | Estado |
|---|---|---|
| Yoke de grúa flotante | 0 (archivos no recibidos) | Pendiente |
| Boya | 0 (archivos no recibidos) | Pendiente |
| Válvulas cilíndricas CV2010 (juego 5029, 2009, pulgadas, inglés) | 1 juego de 30 planos `.idw` (`01_casos/cv2010_5029`) | Analizado por la aplicación 2.0 el 2026-10-29 con el perfil «Planos históricos»; pendiente la base de verdad del senior (`06_resultados/cv2010_5029/rev_PENDIENTE/2026-10-29/Base_de_verdad_senior.xlsx`) |
| Operador de válvula de conducto, Tercer Juego de Esclusas (5806-A-I-M-3828 a 3833, AutoCAD 2010, mm, inglés) | 6 hojas PDF vectoriales (`../pruebas/reales`) | Verdad transcrita a mano por el asistente (sin senior); usadas para desarrollar la lectura 2.4 |
| Válvula de conducto y ánodos (A-I-M-1000-3810, G-I-M-1000-3840, PDF sin capa de texto, dibujo girado) y diagrama de Cocolí | 3 hojas (`../pruebas/reales`) | Ídem; se leen con OCR después de enderezar la hoja |
| Pasamanos con contrapeso, compuerta de inglete (juego 5184-0002-M, 2025, Inventor 2023, formato ACP 2025, pulgadas, español) | 14 hojas PDF: 6 de desarrollo (`../pruebas/reales`) y 4 de control (`../entrenamiento/control`); 0004, 0005, 0008 y 0012 sin transcribir | Verdad transcrita a mano (sin senior). Las 4 de control no se usaron para ajustar la aplicación: miden si la lectura generaliza dentro del mismo formato. No prueban otros dibujantes ni otros juegos |

## B2. Criterios del piloto aún sin caso de validación

Los criterios N (calidad del texto) y M (juego de planos) de la aplicación nacieron con el juego 5029, y B-10 (fechas) y B-11 (coherencia del cajetín) con el juego 5029 y los Anexos 32-34 (sin hallazgos en ellos); según CLAUDE.md §9.6 deben probarse en un caso distinto (yoke, boya o un juego reciente en mm) antes de validarse.

## B3. Formatos de entrada probados en la aplicación

| Formato | Material probado | Estado |
|---|---|---|
| Inventor `.idw` | 30 planos 5029 (Inventor, 2009) | Lectura comparada con FreeCAD 31/31. Desde la aplicación 2.3, el valor de cada cota lineal o de diámetro con dos flechas se compara con la distancia entre flechas a la escala de la vista (E-14): 318 coinciden y 3 no (5029-206 «1 5/8» dibujada 1 1/4; 5029-207 «1 3/4» dibujada 1 3/8; 5029-210 «2 3/8» dibujada 2 1/2). Candidatos pendientes del senior. Radios, ángulos y notas no se comparan |
| PDF vectorial | PDF reconstruidos de los 5029 | Desde la aplicación 2.3.1, cada PDF se compara con su `.idw` (`../pruebas/probar_pdf.py`): 100 % de los campos del cajetín, 97 % de los puntos con el mismo resultado y 89 % de las cotas. En la 2.3.0 el PDF perdía número, fecha, nombres y hoja porque se unían los textos de un mismo renglón. Sin PDF oficial de la División para comparar |
| Escaneo (imagen o PDF de imagen) | Escaneos simulados de los 5029 (150 ppp con desenfoque, ruido y JPEG), más los únicos escaneos reales de Diseño de Máquinas disponibles: Anexos 32, 33 y 34 de la Guía (una hoja cada uno; el 33 es un A3 impreso en A4 a 150 ppp y el 34 trae la capa de texto de otro OCR) | El detector de símbolos (2026-10-30) se entrenó y validó con planos 5029 degradados y símbolos sintéticos. En los Anexos 32 y 33 encontró los 12 globos y los 2 símbolos de tercer ángulo, pero ninguna soldadura. La aplicación 2.2 lee por partes las tres hojas: cajetín, tabla de revisiones, lista de partes, notas, tolerancia general, vistas, globos y zonas. La 2.3 agrega las cotas verticales (hoja girada), el tamaño «A3» del Anexo 33 (hoja ampliada), la validación de las tres fechas y la verificación de cada dato; 45 comprobaciones pasan (`../pruebas/probar_partes.py`). En escaneos simulados de 8 planos 5029 a 200 ppp (`../pruebas/probar_escaneo.py`, 2.3.1) se leen igual que el `.idw` el 98 % de los campos del cajetín y el 42 % de las cotas. Pendiente: el número de un ítem del Anexo 32, la hoja, las zonas, la cota 12.7 y el ángulo 98° del Anexo 33, los nombres tapados por firmas, el rótulo «Aprobado» del Anexo 34 y las letras de las líneas de corte. Los valores esperados son la lectura visual del asistente, sin revisión del senior. Hacen falta más escaneos reales de Diseño de Máquinas, con la revisión del senior, para medirlo |
| PDF reales con verdad transcrita (2.4.0) | 18 PDF de desarrollo y 4 hojas de control (ver B) | Lectura por partes igual a la verdad: en desarrollo, cajetín 193/201, cotas 812/816 sin cotas de más, lista de partes 73/73, notas 162/162, vistas 120/120, globos 175/175, zonas 188/188, símbolos 72/72, unidades 17/17; en control, cajetín 40/40, cotas 138/138, vistas 34/34, lista de partes 54/55, símbolos 14/16. La verdad la transcribió el asistente (sin senior). El control es del mismo juego que parte del desarrollo: no demuestra la lectura de otros formatos. Detalle en `../README.md` §«Medición con planos reales» |
| Lectura OCR de contraste (2.5.0) | 12 PDF vectoriales de desarrollo (5184 y 5806) y las 4 hojas de control; 12 PDF sintéticos «mixtos» (texto en trazos salvo el cajetín) y 12 con la capa de texto cambiada, hechos de los reales con `../pruebas/pdf_sinteticos.py` | Cada dato del PDF comparado con lo que el OCR lee impreso: en desarrollo coinciden 1 298 de 1 337 (ninguno difiere), en control 337 de 353 (uno difiere). En los sintéticos, lo que antes no se leía se lee con OCR (cajetín 131 y 108 de 136; cotas 466 y 482 de 774). No hay PDF reales mixtos ni con capa ilegible para medirlo; los sintéticos no reemplazan esa prueba. Detalle en `../README.md` §«Lectura OCR de contraste» |
| Símbolo de proyección | Los 30 planos 5029 no lo tienen (hallazgo B-05). Los cajetines de los Anexos 32 (SK-55-17) y 33 (4005-0040-M-0001) de la Guía sí lo muestran | Regla de orientación comprobada con esos dos cajetines (Guía pp. 112-113; la p. 28 exige tercer ángulo): tercer ángulo = círculos a la izquierda, junto al extremo angosto del cono. Coincide con la convención de ISO 128 y ASME Y14.3, normas que no están en la biblioteca |

## C. Temas sin fuente disponible

ISO 2768, ISO 1219, ISO 5455, AWS D1.1, AWS A2.4, ASME Y14.3 (proyección/vistas), ASME Y14.34 (listas asociadas), ASME Y14.35 (revisiones), plantilla de hoja de Inventor (.idw) y notas técnicas de pintura de INOA-AI.
