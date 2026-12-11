# CERRO PANDO: modelo 3D

Réplica digital exterior del remolcador **CERRO PANDO**, un tractor azimutal de la Autoridad del Canal de Panamá.
- Construcción: Astilleros Armon, 2013, casco 723.
- Escala real: 1 unidad = 1 m.
- Método: se reconstruyó desde cero con un generador paramétrico en Python (bpy) para Blender.

Las fuentes, los criterios, las estimaciones y las pruebas se detallan en `INFORME_FIDELIDAD.md`.

**Actualización del 2026-11-26:**
- **Hélices:** palas tipo Ka con secciones helicoidales; la punta da exactamente el Ø 2800 mm de la ficha (antes, 2822 mm).
- **Escapes:** su altura se midió sobre la foto de la ficha ACP 2026 con cámara calibrada; la boca bajó ≈ 1 m.
- **Referencias:** se añadió la ficha ACP 2026 (plano y foto con más resolución) y la lámina `Renders/comparacion_plano_oficial_2026.png`.
- Todo lo demás es idéntico, vértice a vértice. Todas las exportaciones y los STL de impresión se regeneraron.

## Contenido

| Ruta | Qué es |
|---|---|
| `Blender/Cerro_Pando_Master.blend` | Modelo maestro editable, con texturas empaquetadas. Incluye las referencias como Image Empties, cámaras de presentación y una animación de demostración. |
| `Blender/Cerro_Pando_Optimizado.blend` | Colecciones `LOD0`, `LOD1`, `LOD2` y `COLISION`, cada una con su propio Empty raíz. |
| `Export/Cerro_Pando.glb` / `.fbx` | Modelo maestro sin referencias, cámaras ni luces. |
| `Export/Cerro_Pando_LOD0/1/2.glb` | Niveles de detalle (aproximadamente 154 k, 49 k y 16 k triángulos). |
| `Export/Cerro_Pando_Colision.glb` | Colisión simplificada: 10 cascos convexos `UCX_*`. |
| `Blender/Cerro_Pando_Master.stl` | Modelo maestro completo en un STL, en centímetros (1 unidad = 1 cm), con todas las piezas tal como están en el `.blend`. |
| `Export/Impresion_3D/` | STL para impresión en resina a escala 1:200, versión simplificada: barco completo y versión cortada en la flotación, con su informe de verificación. En `Sin_nombre/`, la misma versión sin «Pamela Aguilar», en STL y OBJ. Ver «Impresión 3D». |
| `GENERAR_STL_IMPRESION.bat` | Regenera los STL de impresión y sus vistas previas (`Renders/Impresion_3D/`). |
| `Texturas/` | Texturas procedurales horneadas: casco, caucho, cubierta antideslizante, escapes dorados y bandera de Panamá. |
| `Renders/` | Vistas de estudio, comparación con los planos (incluido el de la ficha ACP 2026), con la foto 01 y de los escapes, y una hoja con todas las vistas. |
| `Scripts/` | `generar_cerro_pando.py`, el paquete `cp/` (módulos por sistema), `renders_cerro_pando.py`, `comparativas.py` `exportar_escala_real.py` (STL y OBJ completos a escala real) y los tres pasos de impresión 3D: `stl_1_preparar_piezas.py`, `stl_2_unir_y_exportar.py` y `stl_3_vistas_previas.py`. |
| `GENERAR_MODELO_WINDOWS.bat` | Regenera todo: modelo, exportaciones, LOD, renders y láminas. |
| `Referencias/` | Copia íntegra del paquete de referencias, más las fuentes complementarias del gemelo CERRO JEFE. |
| `Documentacion/` | Este README, `INFORME_FIDELIDAD.md`, `validacion.json` y los registros de la última ejecución. |

## Cómo abrir y usar

- **Abrir:** `Blender/Cerro_Pando_Master.blend` con Blender 4.2 LTS o posterior. Se generó y probó con la 5.0.1.
- **Mover el barco entero:** mueva el Empty `CERRO_PANDO_ROOT` (colección `12_RIG`). Sus propiedades personalizadas guardan los datos oficiales de la ficha ACP.
- **Ejes del asset:**
  - origen en el centro de la eslora (sobre defensas), en el plano de flotación de calado máximo;
  - **+X proa**, **+Y babor**, **+Z arriba**.
- **Colecciones:**

  | Colección | Contenido |
  |---|---|
  | `00_REFERENCIAS` | Referencias; no se renderiza ni se exporta. |
  | `01_CASCO` | Casco. |
  | `02_DEFENSAS` | Defensas. |
  | `03_CUBIERTA` | Cubierta. |
  | `04_SUPERESTRUCTURA` | Superestructura. |
  | `05_PUENTE` | Puente. |
  | `06_CHIMENEAS` | Chimeneas. |
  | `07_EQUIPOS_POPA` | Equipos de popa. |
  | `08_EQUIPOS_PROA` | Equipos de proa. |
  | `09_PROPULSION` | Propulsión. |
  | `10_BARANDAS_DETALLES` | Barandas y detalles. |
  | `11_ROTULOS` | Rótulos. |
  | `12_RIG` | Empty raíz `CERRO_PANDO_ROOT`. |
  | `90_PRESENTACION` | Cámaras `CAM_*`, sol de estudio. |

### Piezas móviles

| Pieza | Pivote | Movimiento |
|---|---|---|
| `Azimutal_Babor_Pivote` y `Azimutal_Estribor_Pivote` (Empties) | Eje vertical de giro, a la altura del eje de la hélice | Girar en Z. Arrastra la unidad (columna, góndola y tobera) y la hélice. |
| `Azimutal_*_Helice` | Cubo | Girar en su X local. |
| `Chigre_*_Tambor` | Eje del tambor (eje Y) | Girar en Y. |
| `Radar_Antena` | Eje vertical | Girar en Z. |

La animación de 240 fotogramas solo demuestra estos giros; no representa velocidades operativas verificadas.

## Regenerar

**Windows:** doble clic en `GENERAR_MODELO_WINDOWS.bat`, o:

```bat
GENERAR_MODELO_WINDOWS.bat "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"
GENERAR_MODELO_WINDOWS.bat /sinrender
```

- **Cómo encuentra Blender:**
  1. el argumento de la línea de comandos;
  2. la variable de entorno `BLENDER_EXE`;
  3. las carpetas estándar de Blender 4.2 a 5.1;
  4. `where blender`.
- **Duración:** entre 40 s y 3 min en la PC de prueba, renders incluidos.
- **Códigos de salida:**

  | Código | Significado |
  |---|---|
  | 0 | Correcto |
  | 1 | No se encontró Blender |
  | 2 | Falló la generación |
  | 3 | Fallaron los renders |

- **Registros:** `Documentacion/log_generacion.txt` y `Documentacion/log_blender.txt`.

**Línea de comandos:**

```bash
blender -b --factory-startup --python Scripts/generar_cerro_pando.py -- [--salida <carpeta>] [--sin-lod]
blender -b Blender/Cerro_Pando_Master.blend --python Scripts/renders_cerro_pando.py -- [--salida <carpeta>] [--vistas proa,popa] [--escala 0.5] [--muestras 64]
py -3 Scripts/comparativas.py [carpeta_base]
```

- **Rutas:** son relativas a la carpeta del proyecto; `--salida` cambia la base.
- **Referencias obligatorias:** el generador aborta con un mensaje claro si falta alguna de las referencias oficiales en `Referencias/`.
- **Requisito de las láminas:** `comparativas.py` necesita Python 3 con numpy y Pillow. El resto solo necesita Blender.

### Cambiar dimensiones o formas

Todas las cotas están en `Scripts/cp/params.py`, etiquetadas por procedencia:

| Etiqueta | Procedencia |
|---|---|
| `[OF]` | Dato oficial |
| `[PL]` | Plano calibrado |
| `[FO]` | Fotos |
| `[GE]` | Gemelo CERRO JEFE |
| `[ES]` | Estimación |

Ejemplos de parámetros: perfil de roda y quilla, arrufo, regala, defensas, caseta, puente, chimeneas, chigres y propulsores. La calibración del casco se recalcula sola para que la envolvente mida 28.90 × 13.50 m.

## Exportaciones

| Formato | Ejes | Contenido |
|---|---|---|
| GLB | Exportador glTF de Blender con `+Y arriba` (convención glTF): +X de Blender → +X glTF (proa); +Z → +Y; +Y (babor) → −Z. | Mallas, jerarquía, 28 materiales PBR y 5 texturas. El vidrio del puente usa `alphaMode BLEND`. |
| FBX | `axis_forward = -Z`, `axis_up = Y`, escala de unidades aplicada (metros). | Texturas incrustadas. |

Al reimportar ambos en una escena limpia se comprueba:
- 44 mallas, 28 materiales y 5 texturas;
- eslora y manga sobre defensas de 28.90 × 13.50 m;
- z entre −6.18 y +15.15 m;
- proa en +X.

### STL y OBJ completos a escala real

```bash
blender -b Blender/Cerro_Pando_Master.blend --python Scripts/exportar_escala_real.py -- <carpeta> <nombre> [--escala 1000] [--solo-stl] [--conservar-texto-caseta]
```

- **Contenido:** las 44 mallas tal cual, sin engrosar ni simplificar.
- **Unidades:** `--escala` son unidades por metro; 1000 = mm, el valor por defecto.
- **Ejes:** STL con Z arriba; OBJ con Y arriba y sus materiales y texturas.
- **Texto de la caseta:** por defecto se quita el «CANAL DE PANAMÁ» pequeño de la caseta; `--conservar-texto-caseta` lo mantiene.
- **Verificación:** las cotas oficiales se miden en el modelo y se guardan en `Documentacion/verificacion_escala_real.json`.
- **Ejemplo:** así se generaron `Blender/Cerro_Pando_Master.stl` (`--escala 100 --solo-stl --conservar-texto-caseta`) y la entrega «Final Jocedeno» (mm, STL + OBJ).

### Simuladores

- **Colisión:** usar `Cerro_Pando_Colision.glb`, que no es la malla de detalle. Los nombres `UCX_Cerro_Pando_NN_*` siguen la convención de Unreal.
- **LOD2:** omite barandillas, interior, rótulos y detalles finos, y conserva la silueta, el puente y las defensas.

## Impresión 3D

Preparados para Formlabs Form 3 o Form 4 (resina Grey V4, capas de 0.05 mm). Caben en las dos.

| Archivo | Medidas (mm) | Volumen | Triángulos |
|---|---|---|---|
| `Cerro_Pando_1-200_simplificado_casco_completo.stl` | 145.2 × 68.2 × 98.8 | 233 mL | 313 k |
| `Cerro_Pando_1-200_simplificado_linea_flotacion.stl` | 145.2 × 68.2 × 67.8 | 143 mL | 237 k |
| `Sin_nombre/…_sin_nombre_casco_completo.stl` / `.obj` | 145.2 × 68.2 × 98.8 | 233 mL | 288 k |
| `Sin_nombre/…_sin_nombre_linea_flotacion.stl` / `.obj` | 145.2 × 68.2 × 67.8 | 143 mL | 212 k |

Los OBJ de `Sin_nombre/` tienen las mismas coordenadas en mm, con Y arriba (convención OBJ).

- **Unidades:** milímetros, escala 1:200; base del modelo en z = 0 y centrado en planta.
- **Malla:** un único sólido cerrado, sin cavidades internas ni piezas sueltas. Cada arista pertenece exactamente a dos triángulos con orientación coherente, y no hay triángulos degenerados (`*_verificacion.json`).
- **Versión simplificada y robusta:** pensada para que nada se rompa al imprimir, quitar soportes, lavar o curar.
  - **Barandillas:** son paneles macizos de 0.6 mm que nacen de la cubierta, con el pasamanos superior (0.9 mm), un pasamanos intermedio y los candeleros (0.8 mm) en relieve. Siguen el mismo trazado y la misma altura que en el modelo y no tienen voladizos.
  - **Escaleras inclinadas:** son bloques escalonados macizos con el mismo panel como pasamanos.
  - **Hélices:** se generan como sólidos limpios, con la misma geometría helicoidal y el espesor mínimo dentro del perfil (cantos redondeados de 0.6 mm). La punta de pala se une a la tobera: la holgura real, 0.2 mm a 1:200, se fusionaría a medias al imprimir.
  - **Grosor mínimo:** ningún elemento saliente baja de 0.6 mm (el palo, de 0.8 mm), más grueso que la punta de un soporte. Los detalles adosados a paredes (puertas, portillos) quedan en 0.25 mm.
  - **Rótulos del costado:** «CERRO PANDO», el emblema ACP, «CANAL DE PANAMÁ» y el nombre añadido «Pamela Aguilar» sobresalen 0.6 mm, con el trazo engrosado 0.05 mm por lado. No se llevan a 2 mm porque las letras miden 1.4-1.8 mm de alto y su trazo 0.2-0.3 mm; un relieve así se rompería.
  - **Nombre añadido:** «Pamela Aguilar» va en la amurada de ambas bandas, a popa de «CANAL DE PANAMÁ», con la misma letra y el mismo cuerpo que «CERRO PANDO» (`NOMBRE_EXTRA` en `stl_1_preparar_piezas.py`).
  - **Otros rótulos:** «PD», las marcas de calado y la estrella pequeña de la caseta sobresalen 0.15 mm.
  - **Elementos quitados:** escala vertical del puente, antenas, bandera, luces, tubos auxiliares, tirantes y riostras de los escapes, tuberías contraincendios, aros salvavidas, placas de nombre y el «CANAL DE PANAMÁ» pequeño de los costados de la caseta, que tocaba un portillo.
  - **Elementos conservados:** casco, defensas, amurada, caseta, puente (ventanas y puertas rehundidas 0.35 mm), escapes con la boca hueca, chigres, bitas, gateras, balsas salvavidas, palo con radar, propulsión y rótulos.
- **Orientación al imprimir:**
  - fondo del casco (o base plana de la versión de flotación) hacia la plataforma, inclinado unos 15-30°;
  - así barandillas y superestructura crecen desde la cubierta y no necesitan soportes;
  - en PreForm, compruebe que ningún soporte toque barandillas, palo o escapes, y elimine con la edición de soportes los que aparezcan.
- **Otra escala:** `GENERAR_STL_IMPRESION.bat 150`. Los mínimos se recalculan para esa escala; no conviene reescalar el STL en el laminador hacia abajo.
- **Versión con todo el detalle:** `GENERAR_STL_IMPRESION.bat /detallado` (barandillas abiertas de 0.4 mm, no recomendable a 1:200).
- **Requisitos:** Blender 4.2 o posterior y Python 3 con `numpy` y `manifold3d` (`py -3 -m pip install numpy manifold3d`).

## Atribuciones

- **Fotografías:** conservan sus autorías originales (MarineTraffic / Darren Round, VesselFinder y otras) y solo se usan como referencia. No se proyectan sobre la geometría ni entran en las texturas.
- **Ficha y planos:** pertenecen a la Autoridad del Canal de Panamá.
- **Fuentes complementarias:** ver `INFORME_FIDELIDAD.md`.

Este asset no es un plano de construcción, certificación, mantenimiento ni simulación hidrodinámica.
