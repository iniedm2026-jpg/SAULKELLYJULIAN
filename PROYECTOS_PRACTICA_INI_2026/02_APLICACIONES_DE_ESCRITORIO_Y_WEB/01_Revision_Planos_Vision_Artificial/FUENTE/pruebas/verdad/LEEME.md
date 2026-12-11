# Verdad de los PDF reales

Cada archivo `<nombre del PDF>.json` describe lo que trae de verdad un PDF de `pruebas/reales/`. Se leyó a mano, del texto del PDF y de recortes ampliados. Sirve para medir la lectura de la aplicación con `pruebas/probar_reales.py`.

**Origen:** la lectura la hizo un asistente y la revisó otro, sin la revisión del senior. Es una referencia de lectura, no un juicio de cumplimiento.

## Reglas de transcripción

- **Escritura:** cada valor se copia tal como está escrito, con sus mayúsculas, puntos, guiones y símbolos (⌀, ±, °, R, «REF», «TYP.», «2X»). Los espacios repetidos se reducen a uno.
- **`orientacion_contenido`:** son los grados en sentido horario que hay que girar la página tal como se ve para leer el dibujo derecho (0, 90, 180 o 270).
  - Las hojas `A-I-M-1000-3810` y `G-I-M-1000-3840` traen el dibujo girado dentro de una hoja vertical.
- **`cajetin`:** solo los datos del cuadro de rótulo.
  - Un nombre impreso bajo una firma es el valor del campo.
  - Si solo hay firma, sin nombre impreso, el valor es `"(firma)"`.
  - Si hay varias personas que verifican («DESIGNED/CHECKED», «DRAWN/CHECKED»), van todas en la lista `verificado`.
  - Los rótulos que no tienen campo propio van en `otros` (por ejemplo «DRAWING FILE NAME», «AUTHORIZED REPRESENTATIVE», «CONTRACT No.»).
  - El renglón del proyecto («THIRD SET OF LOCKS PROJECT») va solo en `proyecto`, no en `titulo`, aunque esté en el mismo recuadro.
- **`revisiones`:** cada fila de la tabla de revisiones; `responsables` junta los nombres de esa fila.
- **Cotas de nivel:** las marcas de elevación con su valor («EL 28.7», «EL -3.20», «EL 28.7M») van en `cotas` con `"nivel": true`. Un rótulo descriptivo con el nivel («ELEVATION 28.7M UPPER WS BASIN») va en `otros_textos`.
- **Una cota por valor:** si una línea de cota lleva un texto de dos renglones con dos valores («6687.0 CYLINDER HEIGHT» / «6200.0 STROKE (REF)»), se anotan dos cotas. Un texto que solo remite a otras cotas por líneas de referencia («FOR ±25.0MM VERTICAL ADJUSTMENT, SEE M-3929») va en `notas_de_flecha`.
- **`lista_partes`:** solo listas de partes (ítem, cantidad, parte, descripción).
  - Las demás tablas, como «TABLE 1: ANODE…» o los listados, van en `tablas`, con sus columnas y filas.
- **`notas`:** las notas generales numeradas, en orden.
  - El texto de una nota que ocupa varios renglones se une en uno.
  - Los textos con flecha que señalan una pieza («INSTALL 2 EACH …») van en `notas_de_flecha`.
- **`vistas`:**
  - `titulo`: el título de cada vista, sección o detalle.
  - `identificador`: el número o la letra del círculo o del título.
  - `escala`: tal como se escribe, por ejemplo «1:5» o «1/4"=1'-0"».
  - `referencia`: el plano de referencia escrito bajo el título.
- **`cotas`:** una entrada por cota, con su valor y todo lo que la acompaña («43.0±0.5 REF», «2X ⌀12», «R5», «45°»).
  - `girada` es `true` si el texto de la cota está vertical o inclinado.
  - No son cotas: las notas, los números de globo ni los rótulos de zona.
- **`globos`:** el número del ítem y, si el globo está partido, el plano escrito en su mitad de abajo (`referencia`).
- **`zonas`:** las letras y los números de la cuadrícula del marco.
- **`simbolos`:** si hay símbolo de proyección y cuántos marcos de tolerancia geométrica, símbolos de dato, símbolos de soldadura y de rugosidad hay.
- **`dudas`:** cada lectura insegura, con su motivo. Ningún valor se completa por suposición.
