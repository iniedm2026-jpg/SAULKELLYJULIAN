# Replicar o continuar con Claude Code: Manual Bambu Lab H2S

## Contexto mínimo
Este proyecto es el manual interactivo de la Bambu Lab H2S para la División de Ingeniería de la ACP. Es la Fase 1, v0.2. Se trata de un prototipo HTML sin conexión, con documentos de planificación y una guía resumida en PDF de 16 páginas. Sirvió de modelo de diseño para los manuales de la Form 3+, la Form 4, la UltiMaker S5 y la Modix.

La Fase 2, con el contenido técnico completo, el PDF y el Word, está pendiente de la verificación de los datos V01–V63 y de la revisión de las guías.

## Requisitos del equipo
- **Windows 10.** Use `D:\` para trabajar, porque C: está casi lleno.
- **Node.js 18 o superior.** El PC tiene la v26.4.0.
- **Windows PowerShell 5.1.** Lo usa `convertir_imagenes.ps1` para decodificar WebP y GIF con WIC.
- **Python 3.12**, ejecutado como `py -I`, con PyMuPDF y Pillow. `pip` puede estar bloqueado por el proxy corporativo.
- **Google Chrome** en `C:\Program Files\Google\Chrome\Application\chrome.exe`. Esa ruta está fija en `pdf_resumen\generar_pdf.py`.
- **Rutas fijas:** `pdf_resumen\preparar_imagenes.py` tiene escrita `D:/manual BAMBULAB H2S/H2S_Manual_Fase1/`. Ajuste la variable `R` si trabaja en otra carpeta.

## Pasos para reconstruir, ejecutar y probar
1. Arme la carpeta de trabajo. `_herramientas` tiene que quedar dentro de `H2S_Manual_Fase1`:
   ```powershell
   $R = "<RAIZ>\04_MANUALES_DE_IMPRESORAS_3D\02_Manual_BambuLab_H2S"
   $W = "D:\ClaudeTemp\H2S\H2S_Manual_Fase1"
   robocopy "$R\MANUAL\H2S_Manual_Fase1" $W /E
   robocopy "$R\FUENTE\H2S_Manual_Fase1" $W /E
   ```
2. Regenere desde `H2S_Manual_Fase1`:
   ```bash
   node _herramientas/descargar_imagenes.js        # solo si faltan imágenes; necesita internet
   node _herramientas/importar_guias.js --sin-red  # guías desde _herramientas/guias_fuente/*.json
   node _herramientas/generar.js                   # documentos de 01_Documentos_Fase1 (fuente: fuente_fotografias.js + data/*.js)
   cd _herramientas/pdf_resumen && py -I preparar_imagenes.py && py -I generar_pdf.py
   ```
   La lista maestra se genera en este orden: `fuente_fotografias.js` → `descargar_imagenes.js` → `convertir_imagenes.ps1` → `generar.js`.
3. Para probar, abra `02_Prototipo_Navegable\index.html` en Chrome o Edge y revise la consola. El arnés automático original estaba en un scratchpad temporal: si lo necesita, rehágalo con Chrome headless.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\H2S\H2S_Manual_Fase1 (ármala juntando MANUAL\ y FUENTE\ de
04_MANUALES_DE_IMPRESORAS_3D\02_Manual_BambuLab_H2S según REPLICAR_CON_CLAUDE.md).
Es el manual interactivo Bambu Lab H2S (Fase 1, v0.2) de la División de Ingeniería de la ACP.
Lee LEEME.md y 01_Documentos_Fase1\06_Datos_Tecnicos_Por_Verificar.csv. Quiero: <cambio o inicio de la Fase 2>.
Reglas: no inventes componentes, procedimientos, frecuencias, rutas ni códigos; no uses imágenes de otros modelos
(X1, A1, H2D); nada de IDEX, BLTouch ni Duet; no puentees sensores; el módulo láser es opcional y no comprado.
Regenera con los scripts de _herramientas y no publiques nada (la identidad ACP no va a Artifacts).
Responde en español.
```

## Decisiones de diseño y lecciones aprendidas
- **Estilo pedido por el usuario:** no quiere tomar fotos y pidió un manual al estilo de la wiki de Bambu Lab, pero con la interfaz ACP: segmentado, sin aspecto recargado, con QR, videos y pasos interactivos.
- **Guías oficiales:**
  - No hay enlaces a la wiki. Las guías se tradujeron y se integraron con su imagen.
  - La guía «no enciende» se recortó a los 3 pasos de observación, porque el resto abre conexiones internas.
  - Se excluyó «prueba de primera capa», porque usa imágenes de la X1 y la A1.
  - «Precisión de movimiento» lleva una nota para verificar el Vision Encoder.
  - Algunas capturas tienen la interfaz en chino. Está anotado en el documento 09.
- **PDF:**
  - El índice se calcula en dos pasadas: se imprime, se leen los marcadores y se vuelve a imprimir.
  - El 03/12 el usuario pidió quitar la URL visible junto al QR. Solo cambió eso; no se tocó nada más.
- **Dictado por voz:** es opcional y avisa que el audio sale a servicios externos.
- **Otros proyectos:** no modificar este proyecto desde los de otras impresoras. Los manuales Form 4 y Modix lo usaron solo como referencia.

## Cómo verificar que quedó bien
- `index.html` abre sin errores de JavaScript en la consola. Las 40 guías muestran imagen en cada paso, y el buscador y el asistente responden.
- `generar.js` y `importar_guias.js` terminan sin avisos de imágenes faltantes.
- El PDF tiene 16 páginas, el índice coincide con las páginas y el QR de la portada abre la URL publicada.
