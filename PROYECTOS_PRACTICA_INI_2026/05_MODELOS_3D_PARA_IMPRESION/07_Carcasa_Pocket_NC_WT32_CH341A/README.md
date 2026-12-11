# Carcasa para el router WiFi de la Pocket NC (WT32-ETH01 + CH341A)

## Qué es
Caja y tapa imprimibles que alojan juntos, uno al lado del otro:
- un **WT32-ETH01 V1.4**, que va por Ethernet a la Pocket NC y crea su red WiFi con el firmware `PocketNC_Router`;
- un **CH341A**, que solo lo alimenta a 5 V por USB.

Se partió de una carcasa existente para el WT32 (`DATOS/Case (1).stl` y `DATOS/Top Cover.stl`). Se ensanchó, se subió
de altura y se añadieron ajustes a presión para las dos placas.

## Autores y fechas
- Sesión de Claude Code del 26/11/2026 (carpeta `D:\carcasa pocket NC`). No consta qué practicante la llevó (Julián
  Fumarola, Saúl Barría o Kelly Reyes).
- Proyectos relacionados, de otra categoría: el firmware del router está en `D:\router` (sesión del 12/11/2026) y la
  carga del firmware y la prueba con la máquina se hicieron el 19/11/2026.

## Versión incluida
Última versión, del 26/11/2026 a las 16:08–16:09. Originales en `D:\carcasa pocket NC\`:
- `ENTREGABLE/Caja Pocket NC WT32+CH341A.stl`: **62 × 63 × 30,5 mm**.
- `ENTREGABLE/Tapa Pocket NC WT32+CH341A.stl`: **62 × 63 × 4,5 mm**. Es la misma tapa de la versión anterior, ensanchada
  a 62 mm y sin texto. Se imprime con la plancha abajo y los ganchos hacia arriba.

Las dos piezas son `manifold = yes` y de un solo cuerpo, comprobado con PrusaSlicer.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/` | Caja y tapa en STL, listas para imprimir sin soportes |
| `DATOS/` | Carcasa original (`Case (1).stl`, `Top Cover.stl`) y fotos de las placas (`CH341A.jfif`, `WT32-ETH01.jfif`) |
| `DOCUMENTACION/` | `haz que tenga un tope.png`: captura del usuario del 26/11 a las 16:17, posterior a la última versión (ver pendientes) |
| `FUENTE/scripts_recuperados_de_la_sesion/` | `build.py` → `build5.py` (historia de versiones; **`build5.py` es la caja final**), `stlio.py`, `check.py`, `asm.py`, `view*.py`, reconstruidos desde la transcripción |

## Cómo abrir o usar
**Caja:**
- Mide 9 mm más de ancho que la original (de 53 a 62 mm) y 8 mm más de alto (de 22,5 a 30,5 mm). La altura extra deja
  sitio para cables Dupont sobre el conector de 2 × 8 del CH341A.
- La ventana del RJ45 sigue a la misma altura (5,7–19,8 mm).
- **CH341A:**
  - Ventana cerrada para el USB, a la altura del RJ45, de 12,6 × 5,3 mm.
  - **2 pines desde la base** lo sujetan a presión, con 12,1 mm entre ellos para un USB-A de 12,0 mm.
  - El USB sobresale **12 mm** de la pared, lo justo para enchufarlo a un cargador.
  - Lleva un solo tope, en el extremo de la placa, y dos rieles bajos de apoyo.
- **WT32:**
  - **2 pines a presión** a los lados del RJ45, con 15,9 mm entre ellos para el RJ45 nominal de 16 mm.
  - Conserva la pestaña delantera original y los 2 postes para tornillos, que ahora son opcionales.

**Montaje:**
- **CH341A:** mete el USB inclinado por la ventana, pasando entre los pines, y baja la placa sobre los rieles.
- **WT32:** mete el RJ45 por su ventana, pasando entre los pines, y baja el otro extremo bajo la pestaña.

**Cableado de alimentación** (según la sesión):

| CH341A | WT32-ETH01 |
|---|---|
| **VCC**: 4.º pin de la fila del borde (GND · RXD · TXD · **VCC** …) | **5V** |
| **GND** | **GND** |

- Pon el jumper de voltaje del CH341A en 5 V y comprueba con un multímetro que hay unos 5 V antes de conectar.
- No conectes TXD ni RXD: con el jumper en 5 V pueden dañar el ESP32.
- **IO0 no va a GND**.
- Usa un cargador de 5 V y 1 A o más.

## Manual
No tiene manual.

## Tecnologías y librerías
- Python 3.12 con numpy y **manifold3d**: booleanas, `trim_by_plane`, `slice`, `extrude`, `batch_hull` y `decompose`.
- Lectura y escritura de STL con numpy (`stlio.py`).
- Cortes y vistas con matplotlib.
- Medidas de las placas sacadas de las fotos con regla, con un margen de unos ±0,3 mm.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\carcasa pocket NC\WT32-ETH01(1).jfif` | Duplicado idéntico (mismo MD5) de `WT32-ETH01.jfif` |
| `C:\Users\FABLAB\Downloads\Top & case Cover WT32+CH341A.3mf` / `.stl` (26/11, 13:19 y 13:58) | Archivos del usuario anteriores a la sesión. No forman parte de la entrega |
| Versiones intermedias (`Case WT32+CH341A.stl`, `Top Cover WT32+CH341A.stl`, `Carcasa Pocket NC WT32+CH341A.stl`) | Las borró la propia sesión al sustituirlas. Se regeneran con `build.py`…`build4.py` |
| `sess.py` de la sesión | Script para buscar sesiones anteriores. No es del proyecto |

**Secreto excluido:** la transcripción de la sesión menciona la contraseña de la red WiFi «PocketNC» que crea el
firmware. No se copió ni se escribe aquí. El original está en el firmware
`D:\router\PocketNC_Router\PocketNC_Router.ino`.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Supuestos que conviene medir con calibrador:**
  - Ancho del RJ45 (se usaron los 16 mm nominales del HR911105A).
  - Largo de la WT32-ETH01: unos 55 × 25 mm según las tiendas.
  - Medidas del CH341A sacadas de la foto: 25,8 × 45,2 mm, con una PCB de 1,6 mm.
- **Pendiente:** la captura `DOCUMENTACION/haz que tenga un tope.png` (16:17) es posterior a la última versión, pero
  en la transcripción no hay ninguna petición ni cambio asociado. Revisa con el usuario si falta añadir ese tope.
- Si el ajuste a presión queda duro o flojo, cambia 12,1 mm (USB) o 15,9 mm (RJ45) en el script y regenera.
