# Replicar o continuar Planos a 3D con Claude Code

## Contexto mínimo

Planos a 3D es un HTML autocontenido. Lee un plano 2D (PDF vectorial o DXF) con PDF.js y reconstruye un sólido 3D aproximado con un motor propio en JavaScript sobre Three.js. Funciona con doble clic (`file://`) en Edge o Chrome, sin servidor ni Internet. Sirve para entender y visualizar piezas de planos de la ACP, no para fabricar.

## Requisitos del equipo

- Windows con Microsoft Edge o Google Chrome actualizados (WebGL 2).
- Python 3 (`py`) solo para regenerar el HTML. `construir.py` usa la biblioteca estándar.
- No hace falta Internet: three.js y pdf.js ya están en `fuente\vendor\`. Si hubiera que actualizarlos: `npm pack three@<versión>` y `npm pack pdfjs-dist@<versión>`. En el equipo FABLAB, la salida a npm/PyPI puede estar bloqueada por el proxy.
- La antecesora (`ANTECEDENTES\planos_modelos_3D_v1.0.0`) se construye con Node 18 o superior.

## Pasos para reconstruir, ejecutar y probar

1. Copie `ENTREGABLE\Planos_a_3D_ACP\` a una carpeta de trabajo, mejor en D:.
2. Edite el código en `fuente\src\app\*.js`, `fuente\src\interfaz.css` o `fuente\construir.py`. La plantilla HTML, los íconos y el logo están dentro de `construir.py`.
3. Regenere el HTML:
   ```powershell
   py fuente\construir.py      # escribe ..\ABRIR_PLANOS_A_3D.html junto a la carpeta fuente
   ```
4. Si cambió archivos, actualice sus huellas en `SHA256.json`. No toque los módulos del motor original: su huella está en `motor_original_sha256.json`.
5. Pruebe en Edge: abra `ABRIR_PLANOS_A_3D.html` y luego un PDF vectorial, por ejemplo `5029-203 - CYLINDER (DRI) - 09.pdf` del proyecto 01. Compruebe:
   - que se ve el modelo;
   - que el clic en una cara resalta su línea del plano;
   - que funcionan la exportación STL, OBJ y GLB y el guardado `.p3d`.
6. Arme el ZIP de entrega con la misma estructura de 36 archivos.

## Prompt sugerido

```text
Trabajas en «Planos a 3D», un HTML único offline (Three.js 0.170 + PDF.js 6.3.289 + motor propio en JS) que
reconstruye un modelo 3D desde un plano PDF vectorial o DXF. Copia de trabajo: <RUTA>\Planos_a_3D_ACP
(tomada de PROYECTOS_PRACTICA_INI_2026\02_APLICACIONES_DE_ESCRITORIO_Y_WEB\02_Planos_a_3D\ENTREGABLE).
Lee README.md y REPLICAR_CON_CLAUDE.md, LEEME.txt y VERIFICACION.txt. Reglas: no cambies los módulos del motor original
(fuente\src\app: analisis, geometria, modelado, csg, vinculo, plano, extraer_pdf, dxf, trabajador, visor3d, principal)
salvo que lo pida; la interfaz está en interfaz.js / interfaz.css / construir.py. Regenera el HTML con
`py fuente\construir.py`, actualiza SHA256.json, prueba en Edge con file:// (sin servidor) y verifica con capturas a
1752×897 y 1366×768. Tarea: <DESCRIBE AQUÍ EL CAMBIO>.
```

## Decisiones de diseño y lecciones aprendidas

- **Un solo HTML y doble clic.**
  - Edge y Chrome no cargan módulos JS sueltos desde `file://`. Por eso todo va incrustado y el *worker* de pdf.js arranca como script clásico.
  - Es el mismo patrón que los simuladores del pasamanos (memoria `proyecto-esclusas-acp`).
- **El motor original se conservó intacto.** La interfaz nueva va en un módulo y una hoja de estilos aparte. `VERIFICACION.txt` comprueba que el resultado es idéntico al original: mismos triángulos y misma huella de vértices.
- **Cambios pedidos con alcance estricto.**
  - El 09/12 el usuario pidió «solo cambia el logo».
  - Se usó el logo horizontal oficial «Canal de Panamá» en SVG, primero blanco y rojo; luego, a pedido, **todo blanco**, con «Canal de Panamá» en lugar de «ACP».
  - No toque nada más sin pedirlo.
- **Las cotas no comprobadas se muestran como «Sin contrastar».** No presente la reconstrucción como medida de fabricación.

## Cómo verificar que quedó bien

- `ABRIR_PLANOS_A_3D.html` abre sin errores en la consola de Edge con `file://`.
- Con el cilindro 5029-203 da 134 600 triángulos, 109 grupos de superficies, 3 vistas y 4 avisos, como en `VERIFICACION.txt`, si no se tocó el motor.
- Las huellas de `motor_original_sha256.json` coinciden con los 11 módulos del motor de `fuente\src\app\`; `interfaz.js` no está en esa lista. `construir.py` también lee `ORIGINAL_SIN_CAMBIOS.html`: no lo borre.
- El ZIP regenerado se abre en otro equipo con solo extraerlo.
