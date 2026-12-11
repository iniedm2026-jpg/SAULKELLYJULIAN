# Replicar o continuar el modelo 3D del remolcador CERRO PANDO con Claude Code

## Contexto mínimo
Modelo 3D exterior del remolcador CERRO PANDO de la ACP. Se genera de forma **reproducible** con scripts de Blender
(bpy):
- `Scripts\generar_cerro_pando.py` arma el modelo con el paquete `Scripts\cp\`, que tiene un módulo por sistema: casco,
  defensas, superestructura, equipos, propulsión, rótulos, materiales y vistas.
- Todas las cotas están en `Scripts\cp\params.py`, etiquetadas por procedencia: `[OF]` dato oficial, `[PL]` plano
  calibrado, `[FO]` fotos, `[GE]` gemelo CERRO JEFE y `[ES]` estimación.

A partir del `.blend` maestro salen:
- los GLB, FBX, LOD y la colisión;
- los STL de impresión 1:200, con tres scripts `stl_1/2/3` y manifold3d;
- el OBJ y el STL a escala real (`exportar_escala_real.py`).

Todo está en `ENTREGABLE\CERRO_PANDO_3D`, con rutas relativas.

## Requisitos del equipo
- **Blender 4.2 LTS o posterior:** solo se probó con 5.0.1, instalado en
  `C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`. Los `.bat` buscan Blender de la 4.2 a la 5.1, o lo
  toman de la variable `BLENDER_EXE` o de un argumento.
- **Python 3 (`py -3`):**
  - para las láminas comparativas: NumPy y Pillow;
  - para los STL de impresión: NumPy y **manifold3d**.

  En este PC están instalados en las site-packages del usuario (`%APPDATA%\Python\Python312`). Con `py -I` no se ven:
  los `.bat` usan `py -3`, sin `-I`. Si hay que instalarlos y el proxy corporativo bloquea pip, pide ayuda a TI o usa
  ruedas descargadas.
- **Disco C: casi lleno:** trabaja en D:.

## Pasos para reconstruir, ejecutar y probar
Trabaja en una copia de `ENTREGABLE\CERRO_PANDO_3D` en D:, por ejemplo `D:\ClaudeTemp\CerroPando\CERRO_PANDO_3D`:
```bat
:: Modelo, .blend, GLB/FBX, LOD, colisión, validación, renders y láminas (de 40 s a 3 min)
GENERAR_MODELO_WINDOWS.bat "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"
GENERAR_MODELO_WINDOWS.bat /sinrender

:: STL de impresión 1:200 (simplificado). Otra escala: un número. Todo el detalle: /detallado
GENERAR_STL_IMPRESION.bat
GENERAR_STL_IMPRESION.bat 150

:: OBJ y STL completos a escala real, en mm (como «Final Jocedeno»)
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b Blender\Cerro_Pando_Master.blend --python Scripts\exportar_escala_real.py -- "D:\salida" Cerro_Pando_escala_real_mm
```
Registros: `Documentacion\log_generacion.txt` debe terminar en «FIN OK», y `Documentacion\log_blender.txt`. La
validación queda en `Documentacion\validacion.json`. Los STL de impresión dejan `*_verificacion.json` en
`Export\Impresion_3D`.

## Prompt sugerido
```
Trabaja en el modelo 3D del remolcador CERRO PANDO (ACP). La copia está en <ruta de esta carpeta>; lee README.md,
REPLICAR_CON_CLAUDE.md y ENTREGABLE\CERRO_PANDO_3D\Documentacion\README.md e INFORME_FIDELIDAD.md. Copia
CERRO_PANDO_3D a D: y regenera con GENERAR_MODELO_WINDOWS.bat (Blender 5.0) antes de cambiar nada; las cotas están en
Scripts\cp\params.py. Respeta las medidas oficiales de la ficha ACP (eslora 28,90 m, manga 13,50 m, calado 6,18 m,
puntal 5,17 m, hélice Ø 2800 mm) y verifica en los archivos exportados, no solo en el .blend. Si el resultado es para
imprimir en resina, ningún saliente debe bajar de 0,6 mm a la escala elegida. No cambies los archivos existentes si
pido una versión «extra»: guárdala aparte. Respóndeme en español.
Lo que quiero: <describir aquí>.
```

## Decisiones de diseño
- **Generador paramétrico:** el modelo se rehízo desde cero con un generador en lugar de editar un modelo de
  terceros. Así cada medida se puede rastrear y regenerar.
- **Calibración del casco:** es automática, con cálculo analítico y dos pasadas medidas sobre la malla. La envolvente
  sobre defensas da exactamente 28,90 × 13,50 m.
- **Plano lateral:** calibrado anisótropo (27,99 / 23,14 px/m).
- **Fotos oficiales:** cámara estenopeica ajustada por Levenberg-Marquardt en NumPy, sin scipy. Sirve para
  superponer el modelo y medir alturas, como la de los escapes.
- **Hélices:** serie Ka con tobera Kort, secciones helicoidales reales, espesor NACA, distribución coseno y tapas
  hechas con tiras de cuadriláteros. La punta da exactamente Ø 2800 mm.
- **Impresión:**
  - un solo cuerpo cerrado, obtenido con unión booleana en manifold3d;
  - espesor mínimo incorporado (perfiles de canto redondeado de `t_min`) en vez de engrosar y voxelizar;
  - las puntas de las palas se fusionan con la tobera;
  - el STL se orienta con el fondo hacia la plataforma, inclinado de 15 a 30°.
- **Ejes:** el asset usa +X proa, +Y babor y +Z arriba, con origen en el centro de la eslora y en la flotación. El OBJ
  se escribe con Y arriba, con la rotación `(x, z, -y)`.

## Lecciones aprendidas y errores a evitar
- **Precisión del OBJ:** escribir con `%.5f` creó 2 triángulos degenerados. Usa float32 con `%.9g`.
- **Texturas del OBJ:** el exportador OBJ de Blender no copia las texturas empaquetadas. Hay que copiarlas desde
  `Texturas\`; los scripts ya lo hacen.
- **Hélice del STL de impresión:** engrosar palas curvas finas y luego voxelizar se autointersecaba y daba una hélice
  grumosa (+137 000 triángulos). Por eso se usa el perfil con `t_min` incorporado.
- **Tapas de la hélice:** hubo normales incoherentes en 296 aristas; las tapas se invirtieron y los n-gonos se
  cambiaron por tiras de cuadriláteros.
- **Escapes:** quedaban 1,05 m más altos que en el barco real. Se corrigieron con la proyección de la cámara calibrada
  sobre la foto oficial 2026.
- **Archivos nuevos en `Oficial_ACP`:** revisa la carpeta completa antes de trabajar. Una vez se pasó por alto el PDF
  «CERRO PANDO.pdf» (ficha 2026).
- **Boceto de IA:** `Designer (20).png` es un boceto de Microsoft Designer, sin escala y que contradice al barco real.
  No lo uses como referencia.
- **Rótulos en relieve:** el usuario pidió 2 mm, pero se dejaron en 0,6 mm porque las letras a 1:200 miden de 1,4 a
  1,8 mm y un relieve de 2 mm se rompería. Si pide algo inviable, explícalo y ofrece la alternativa.

## Cómo verificar que quedó bien
1. **Generación:** `log_generacion.txt` termina en «FIN OK» y `validacion.json` da eslora 28,900 m, manga 13,4997 m,
   calado 6,180 m y puntal 5,170 m.
2. **Reimportación:** al importar el GLB y el FBX en una escena limpia salen 44 mallas, 28 materiales y 5 texturas,
   con z entre −6,18 y +15,15 m y la proa en +X.
3. **STL de impresión:** `*_verificacion.json` indica un único sólido cerrado, cada arista en dos triángulos y ningún
   triángulo degenerado.
4. **Escala real:** el OBJ y el STL miden en mm las cotas de la tabla de `Final Jocedeno\LEEME.txt`.
