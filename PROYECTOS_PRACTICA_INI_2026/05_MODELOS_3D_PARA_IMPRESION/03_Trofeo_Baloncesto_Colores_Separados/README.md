# Trofeo de baloncesto: colores separados en partes sólidas

## Qué es
Proyecto de Bambu Studio de un trofeo de baloncesto (aro con red y balón, cabezal, columna con franja y base), cortado
en piezas con conectores y con una placa con letras. El original (`DATOS/Baloncesto 1.3mf`) tenía el color solo como
pintura de superficie, con manchas sueltas de «Image to 3D». Cada color se convirtió en una **parte sólida independiente
con su filamento** (azul, blanco, rojo y naranja), sin tocar la placa con letras ni los conectores.

## Autores y fechas
- Sesión de Claude Code del 16/11/2026 (carpeta `D:\baloncesto`). No consta qué practicante la llevó (Julián Fumarola,
  Saúl Barría o Kelly Reyes). El 3MF lleva el mismo identificador de MakerLab (`DesignModelId FMI_179328298709045736`)
  que la maqueta de los 4 trofeos del proyecto 01. Por eso parece una versión del trofeo de baloncesto de esa serie,
  cortada en piezas.

## Versión incluida
`ENTREGABLE/Baloncesto 1 - colores separados.3mf`, del 16/11/2026 a las 09:25. Original en
`D:\baloncesto\Baloncesto 1 - colores separados.3mf` (4,8 MB).

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/` | `Baloncesto 1 - colores separados.3mf` (3 placas, listo para enviar a la PC que imprime) |
| `DATOS/` | `Baloncesto 1.3mf`: el original del usuario, sin modificar |
| `FUENTE/scripts_recuperados_de_la_sesion/` | Scripts de Python de la sesión, reconstruidos desde la transcripción (ver REPLICAR_CON_CLAUDE.md) |

## Cómo abrir o usar
- **Programa:** el archivo es de **Bambu Studio 02.09.01.70**. La PC que imprima necesita la 2.09 o una más nueva. En
  este PC está la 02.08.04.57, que solo lo abre con `--allow-newer-file`.
- **Impresora:** Bambu Lab H2S, boquilla 0,4, «0.20mm Standard», modo de impresión «por objeto».
- **AMS:** ranura 1 = azul `#0A2989`, 2 = blanco `#FFFFFF` (PLA Pure), 3 = rojo `#C12E1F`, 4 = naranja `#FF6A13`.
- **Placas:**
  - La columna (38,6 mm) se movió a una **placa 3 nueva**. En el original había dos objetos de más de 33 mm en la
    placa 1 y, en modo «por objeto», solo el último puede pasar esa altura.
  - Tiempos estimados: placa 1 unas 5,1 h; placa 2 unas 1,5 h; placa 3 unas 4,1 h.
  - La columna purga unos 79 g por la franja roja. Si molesta, activa «Purgar en el relleno» en ese objeto.
- **Resultado por pieza:**

| Pieza | Colores |
|---|---|
| Aro + red (A_A_A) | Blanco, y naranja en la mitad inferior del balón (corte por la esfera del balón) |
| Balón superior (A_A_B) | Naranja |
| Cabezal (A_B_A) | Azul, con la pestaña del aro en blanco |
| Columna (A_B_B) | Azul con la franja roja: 2,4 mm de rojo hacia dentro y 0,8 mm de azul bajo las caras azules |
| Base (B) | Azul. Se quitaron 1,6 mm² de manchas rojas |

- **Placa con letras:** idéntica byte a byte al original.
- **Conectores:** siguen siendo los 10 conectores de corte. Las clavijas 3 y 4 pasaron a blanco porque van sobre la
  pestaña blanca.

## Manual
No tiene manual.

## Tecnologías y librerías
- Python 3.12 con numpy, manifold3d (booleanas exactas, `ray_cast`), lxml y opencv.
- Rasterizador propio para las vistas previas.
- Bambu Studio CLI para laminar y validar las 3 placas («Success»).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\baloncesto\result.json` | Subproducto de una prueba de la CLI de Bambu, sin valor |
| Carpeta temporal de la sesión (`orig/`, `work/` con los pickles de las partes, `out/`, `cli_*`) | Borrada. Solo se recuperaron los scripts desde la transcripción |

No hay secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Entregado. Validado por la CLI de Bambu Studio: «Success» en las 3 placas.
- La superficie de cada parte coincide con la pintura original entre un 99,97 % y un 100 %, medido en unos 40 000
  puntos por pieza.
- Pendiente de confirmar con el usuario: si prefiere las clavijas 3 y 4 en azul.
- La advertencia de voladizos en A_B_A ya estaba en el original.
