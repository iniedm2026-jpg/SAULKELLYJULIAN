# Planos a 3D (edición local 2.1, logo ACP actualizado)

## Qué es

Aplicación web *offline* en un solo archivo HTML. Abre un plano 2D (PDF vectorial o DXF) y reconstruye un modelo 3D aproximado de la pieza. Se abre con doble clic en Edge o Chrome: no se instala nada, no usa servidor ni Internet, y los planos no salen del equipo.

- **Vínculo entre plano y modelo:** al hacer clic en una cara del modelo se resalta su línea en el plano, y al revés.
- **Proyectos:** se guardan como `.p3d`, con el plano, los ajustes y las anotaciones.
- **Exporta:** GLB, STL y OBJ en milímetros, capturas PNG y reportes JSON o PDF.

Es una reconstrucción aproximada: no certifica cotas, roscas, tolerancias ni fabricación.

## Autores y fechas

- Practicantes: **Saúl Barría y Julián Fumarola** (carpeta «Saúl y julian» de la presentación; `repartición de archivos.txt`: «Prototipo de planos 3d - carpeta saul y julian»).
- Fechas, tomadas del paquete:
  - módulos del motor del 29/10/2026;
  - nueva interfaz y verificación del 02/11/2026 (`VERIFICACION.txt`);
  - logo vigente del Canal de Panamá, en blanco, puesto el 09/12/2026 en una sesión de Claude Code.
- No se pudo confirmar en qué sesión o herramienta se construyó la edición 2.1. Su transcripción no está en este equipo.

## Versión incluida

- **Edición local 2.1 con logo ACP actualizado (09/12/2026).**
- Rutas originales:
  - carpeta: `C:\Users\FABLAB\Downloads\Presentación viernes\Saúl y julian\Planos_a_3D_ACP\`;
  - ZIP: `...\Saúl y julian\PLANOS_A_3D_logo_ACP_actualizado.zip`.
- El ZIP y la carpeta son idénticos: se compararon archivo por archivo, 36 archivos.

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\PLANOS_A_3D_logo_ACP_actualizado.zip` | Paquete final tal como se distribuye. |
| `ENTREGABLE\Planos_a_3D_ACP\ABRIR_PLANOS_A_3D.html` | La aplicación (HTML autocontenido, 3,6 MB). |
| `ENTREGABLE\Planos_a_3D_ACP\ORIGINAL_SIN_CAMBIOS.html` | Respaldo de la aplicación original antes de la nueva interfaz. |
| `ENTREGABLE\Planos_a_3D_ACP\fuente\` | **Código fuente:** `construir.py` (genera el HTML), `src\app\*.js` (motor: extracción PDF/DXF, análisis, geometría, modelado, CSG, vínculo, visor), `src\*.css`, `src\dialogos.html` y `vendor\` (three.js 0.170.0 y pdfjs-dist 6.3.289 sin modificar). |
| `ENTREGABLE\Planos_a_3D_ACP\LEEME.txt`, `VERIFICACION.txt`, `SHA256.json`, `motor_original_sha256.json`, `LICENCIAS\` | Uso, verificación de la entrega, huellas de integridad y licencias de Three.js (MIT) y PDF.js (Apache-2.0). |
| `ANTECEDENTES\planos_modelos_3D_v1.0.0\` | Herramienta antecesora «Planos y modelos 3D» 1.0.0 (26/10/2026), hecha para el proyecto del pasamanos (ver abajo). |
| `DOCUMENTACION\Explicación técnica - librerías y cómo se hizo.txt` | Explicación para la presentación del 09/12/2026 (sección 5: Planos a 3D). |

**Sobre la antecesora.** Es distinta de Planos a 3D:

- **Planos a 3D** reconstruye el sólido automáticamente desde las vistas.
- **Planos y modelos 3D**:
  - modela a mano sobre el plano, por extrusión o revolución;
  - adjunta modelos CAD (GLB, OBJ, STL, STEP…);
  - vincula cada pieza con su globo o su fila de la lista de partes;
  - trae el ejemplo del pasamanos MG 57.

Se incluye completa (65 MB). Su ruta original es `D:\Pasamanos versión 7\planos modelos 3D\`, y se construye con Node (`fuente\LEEME_FUENTE.txt`).

## Cómo abrir o usar

1. Abrir `ENTREGABLE\Planos_a_3D_ACP\ABRIR_PLANOS_A_3D.html` con Microsoft Edge o Google Chrome. Si se envía a otra persona, mandar el ZIP completo.
2. Pulsar «Abrir plano…» y elegir un PDF vectorial o un DXF. Los escaneos sin vectores no sirven.
3. Controles:
   - arrastrar: girar; rueda: zoom; botón derecho: desplazar;
   - F: encuadrar; X: rayos X; Esc: quitar la selección;
   - Re Pág / Av Pág: cambiar de hoja; Ctrl+O: abrir; F1: ayuda.
4. «Guardar proyecto» descarga un `.p3d`; «Exportar 3D» genera GLB, STL u OBJ.

## Manual

No hay manual en PDF. La ayuda está dentro de la aplicación (F1), y el uso se explica en `ENTREGABLE\Planos_a_3D_ACP\LEEME.txt`.

## Tecnologías y librerías

- HTML, CSS y JavaScript (módulos ES) en un solo archivo, con un Web Worker para el cálculo pesado.
- Three.js 0.170.0 (visor 3D y exportación GLB, STL y OBJ) y PDF.js 6.3.289 (lectura de líneas y textos del PDF).
- Motor propio: análisis de vistas y tipos de línea, regiones cerradas, revolución y extrusión con intersección de siluetas, CSG y vínculo entre caras y líneas.
- Python 3, solo para regenerar el HTML con `fuente\construir.py`.

## Archivos no incluidos

| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\Presentación viernes\Saúl y julian\PLANOS_A_3D cambiar logo y mejorar y abrir.zip` | Versión anterior: el ZIP recibido antes de cambiar el logo. |
| Los PDF usados en las pruebas (cilindro 5029-203 y otros) | El propio paquete no los incluye. Los planos 5029 están en el proyecto 01 (`FUENTE\Planos\PDF`). |

No se encontraron secretos.

## Archivos solo en la copia local (>100 MB)

Ninguno.

## Estado y pendientes

- **Entregado y verificado el 02/11/2026.** La prueba del cilindro 5029-203 dio los mismos 134 600 triángulos que el original, con la misma huella SHA-256 de los vértices.
- **Logo actualizado el 09/12/2026:**
  - estrella y logotipo «Canal de Panamá» en blanco;
  - «Canal de Panamá» en lugar de «ACP» en la barra lateral;
  - solo cambiaron `construir.py`, `src\interfaz.css` y el HTML, y se actualizó `SHA256.json`.
- **Limitaciones:**
  - reconstrucción aproximada;
  - no lee escaneos;
  - algunos conjuntos y fundiciones requieren revisión;
  - las cotas que no se comprobaron aparecen como «Sin contrastar».
