# Referencias usadas en la V4.3 (con fecha y uso)

Fecha de referencia del estado exterior: **24-11-2026**. Ninguna imagen de terceros se usa como textura del juego: todas sirven solo para observar y comparar.

## Paquete del usuario `PAQUETE_CLAUDE_MIRAFLORES_V4_3.zip` (24-11-2026)

La licencia de cada imagen no está auditada (según `08_FUENTES_PUBLICAS_Y_AUDIO.md`), así que solo se usan para observación y comparación.

**Capturas 01-05 y 09-10** (errores del juego): menú, calles, puertas y escaleras de la caseta, rueda de la compuerta, mirador de anillos y «roca sobre árbol». Las láminas antes/después están en `Capturas_V4_3/antes_despues/`.

**Fotos reales 06, 07 y 08**
- Actuador: tubo negro largo desde la pared del nicho hasta una cabeza gris, con horquilla sobre un soporte en «A» atornillado a la cubierta de la hoja.
- Pasarela de rejilla gris con barandas amarillas, desplazada hacia un lado.
- Rampita inclinada hasta el coronamiento, apoyada sobre placas amarillas y roja.
- Las fotos no tienen fecha ni ubicación exacta. Se cotejaron con la foto de Schmucki, que muestra la caseta: hoja cerrada, cilindro que entra en el muro bajo la chapa.

**`03_REFERENCIAS_MIRAFLORES_ORIGINALES`**
- *TORRE DE CONTROL MIRAFLORE(S)* (1 y 2): fachada este con arco ciego y dos arcos abiertos (a través de ellos se ve el pasaje y el otro lado), rótulo y logotipo. Muestra también la escalera azul en un extremo.
- *ENTRADA A TORRE DE CONTROL*: el arco abierto muestra el piso del pasaje.
- *MIRAFLORES LOCKS.jpg* (1920×1080, desde la cámara inferior de la vía Este): extremo sur de la caseta con escalera azul de acero abierta en la mitad oeste, rampas de las locomotoras con escaleras de concreto y pasamanos amarillo, y el Centro de Visitantes.
- *LOCOMOTORA SUBIENDO…*: tramos en zigzag de la escalera azul con balaustres verticales y descanso volado junto al arco.
- *VISTA DE NOCHE*: extremo norte visto desde la vía Este, con la escalera a la derecha, es decir al oeste.
- *schmucki-miraflores-856066_1920.jpg* (Pixabay, usuario «schmucki»): hoja cerrada con pasarela, cilindro bajo la chapa del nicho y visitantes en el balcón.
- *COMPUERTA*, *ABRIENDO COMPUERTAS*, *VISTA DE LAS COMPUERTAS*, *PASANDO POR LAS COMPUERTAS*: vigas, montantes, escalerilla del inglete y pasarela. En *PASANDO…* aparece el personal con casco azul y chaleco naranja.
- *LOCOMOTORA(S)*: personal de las locomotoras con camisa celeste, chaleco salvavidas naranja y casco azul (vestuario de los NPC).

**`04_REFERENCIAS_COCOLI_ORIGINALES`**
- Las vistas `cocoli_*`, `wire_*`, `2nd`, `sig` y `sq` son renders de una maqueta 3D, no mallas editables: no se importó ninguna malla.
- Lo que aportan: remolcadores a proa y popa, torre de control (fuste, cabina y base azul) y edificios de techo azul.
- *VISTA DE ABAJO COCOLI* (foto real): torre en el lado oeste, detrás de la cabeza inferior, y remolcador a popa del buque.
- *COCOLI VISTA COMPLETA* (foto aérea real): tres cámaras con tinas al este y edificios de techo azul.

## Fotos del usuario del 06-10-2026 (paquete V2)

- **20261006_110318** y **_110438**, mirador de anillos: anillos de celosía, plataforma con barandas de vidrio, escaleras y cubierta curva. También muestran la escalera azul en el extremo norte de la caseta.
- **_121844**: pasaje interior de la caseta.

## Mecanismo de las compuertas

**Bosch Rexroth (J. Krempa, L. Prieto)**, «Unlocking the Canal's potential», Power & Motion, 25-10-2005. URL: <https://powermotiontech.com/technologies/cylinders-actuators/article/21884348/unlocking-the-canals-potential>. Consultado el 24-11-2026.
- Accionamiento hidráulico en «all 80 miter gates» del Canal (~1999-2005), un cilindro por hoja.
- Muñón sobre anillo cardánico en la huella de la maquinaria original; vástago unido directamente a la hoja.
- «As a cylinder extends… the miter gates close… the cylinders retract to open».
- Diámetro interior 15,7 pulg. (0,40 m), vástago 9,5 pulg. (0,24 m), carrera de ~18 pies (5,5 m); 2 minutos por maniobra.

**ACP, «The New Arms of the Canal»** (página archivada del programa de accionamiento hidráulico). URL: <https://webarchive.library.unt.edu/web/20090506165731/http://www.pancanal.com/eng/projects/hydraulic.html>. La consulta devolvió la página vacía. Que los 80 brazos hidráulicos estén en Miraflores, Pedro Miguel y Gatún consta solo en el resumen del buscador: **no se verificó leyendo la fuente**.

La posición exacta del muñón y del soporte en cada hoja no está publicada: es una estimación.

## Centro de Visitantes

- **ACP**, «Canal de Panamá avanza con modernización del Centro de Visitantes de Miraflores…». URL: <https://pancanal.com/canal-de-panama-avanza-con-modernizacion-del-centro-de-visitantes-de-miraflores-para-mejorar-experiencia-turistica/>. Según los resultados de búsqueda del 24-11-2026, las obras se extienden hasta fines de 2026. No hay imágenes públicas de estructuras nuevas terminadas, así que **no se añadió ninguna**.
- **TVN**, nota sobre el nuevo mirador de Miraflores (inauguración del 25-02-2024). URL: <https://www.tvn-2.com/especiales/nos-fuimos/centro-visitantes-miraflores-debes-conocer-canal-de-panama_1_2112678.amp.html>.

## Cartografía

- **OpenStreetMap** (© colaboradores de OpenStreetMap, ODbL): calles y caminos. Extractos de 2026-11-20 y 2026-11-23 en `herramientas/fuentes/`. La V4.3 no inventa calles nuevas: solo prolonga hasta 25 m los extremos sueltos que quedan a esa distancia de otra calle, explanada o estacionamiento.
- **Máscara de agua del sitio** (V3-V4.2): rutas de los buques y fondeaderos (muestreo de `waterAt`, 24-11-2026).
- **Canal de acceso sur de Cocolí**: prolongación recta del eje fuera de la región de datos (z > 2400), estimada.
