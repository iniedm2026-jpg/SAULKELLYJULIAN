# Replicar o continuar con Claude Code: Manual Formlabs Form 4

## Contexto mínimo
Paquete del manual de la Formlabs Form 4 (ACP, División de Ingeniería), versión v1.0 del 04/12/2026. Contiene el manual web sin conexión, la guía resumida en PDF y en DOCX, los imprimibles, la documentación y el control de calidad. Todo se regenera a partir de los JSON verificados de `_herramientas\contenido_fuente`. Está terminado y sin publicar.

## Requisitos del equipo
- **Windows 10.** Trabaje en `D:\`, porque C: está casi lleno.
- **Node.js.** El PC tiene la v26.4.0.
- **Python 3.12**, ejecutado como `py -I`, con:
  - Pillow y PyMuPDF;
  - python-docx y qrcode;
  - imageio-ffmpeg, para las animaciones MP4.

  `pip` puede estar bloqueado por el proxy corporativo.
- **Google Chrome y Microsoft Edge.** Word es opcional y solo sirve para actualizar el índice del DOCX.
- **Git Bash:** antes de pasar rutas `#/...` a los scripts, defina `MSYS_NO_PATHCONV=1`.
- **Edge en el control de calidad:** se elige con las variables `FL4_NAVEGADOR` y `FL4_QC_SALIDA`.

## Pasos para reconstruir, ejecutar y probar
1. Arme la carpeta de trabajo. `_herramientas` y `03_Imagenes_Formlabs` tienen que quedar dentro de `FORMLABS_FORM_4_MANUAL`:
   ```powershell
   $R = "<RAIZ>\04_MANUALES_DE_IMPRESORAS_3D\04_Manual_Formlabs_Form4"
   $W = "D:\ClaudeTemp\Form4\FORMLABS_FORM_4_MANUAL"
   robocopy "$R\MANUAL\FORMLABS_FORM_4_MANUAL" $W /E
   robocopy "$R\FUENTE\FORMLABS_FORM_4_MANUAL" $W /E
   ```
   Si el clon de GitHub no trae el MP4 de 158 MB, cópielo desde la copia local o desde `D:\manual formslabs4\`.
2. Siga la cadena de regeneración desde `_herramientas`:
   ```bash
   node importar.js contenido_fuente --sin-descarga
   py -I optimizar_imagenes.py
   py -I generar_documentos.py
   py -I pdf_guia/generar_pdf.py
   py -I pdf_guia/generar_complementos.py
   py -I docx/generar_docx.py
   node qc_navegador.js --capturas
   py -I generar_informe_qc.py && py -I qc_contenido.py && py -I generar_informe_qc.py
   py -I empaquetar.py
   ```
   `empaquetar.py` solo crea los ZIP. La carpeta extraída de la entrega hay que volver a extraerla a mano.
3. **Fotos institucionales:** primero `py -I incorporar_fotos.py --simular`, después sin `--simular`.
4. **Cuando haya URL publicada:** en PowerShell, `$env:FL4_URL_MANUAL="<URL>"; py -I pdf_guia\generar_pdf.py`.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\Form4\FORMLABS_FORM_4_MANUAL (ármala juntando MANUAL\ y FUENTE\ de
04_MANUALES_DE_IMPRESORAS_3D\04_Manual_Formlabs_Form4 según REPLICAR_CON_CLAUDE.md).
Es el manual Formlabs Form 4 v1.0 (ACP, División de Ingeniería). Lee LEEME.md y el README.md del proyecto.
Quiero: <cambio>. Parte de los scripts de _herramientas (no rehagas el manual): edita contenido_fuente/*.json,
corre importar.js → optimizar_imagenes.py → generadores (documentos, pdf_guia, docx) → QC → empaquetar.py.
Reglas: sin datos inventados; nada de Form 3 ni Bambu Lab; no recomendar IPA sobre la piel; nada de fotos
falsas generadas por IA (las ilustraciones propias llevan «no es una fotografía»); no publiques ni pongas
enlaces provisionales. No modifiques el proyecto H2S. Responde en español.
```

## Decisiones de diseño y lecciones aprendidas
- **Base y contenido:**
  - La arquitectura sale del manual H2S, que no se modificó.
  - Hay un `washcure.js` único, porque la tabla oficial combina el lavado y el curado.
- **Imágenes:**
  - Todo debe tener imagen. Quedan 23 de 312 secciones sin imagen, todas administrativas.
  - Las 253 fotos pendientes muestran una referencia oficial: 158 del mismo paso y 95 con la imagen general de la guía, rotulada «no muestra este paso».
  - La clave `excluir` de `imagenes_complementarias.json` retira imágenes revisadas sin cambiar los códigos de las demás. Por ejemplo, C04-06 era un cartucho de Form 2/3 y C16-05 estaba mal descrita.
- **Enlace al manual web:**
  - En el PDF se pone con `FL4_URL_MANUAL`, solo en la portada y en el cierre, nunca en el pie.
  - En el DOCX se pone en los marcadores `EnlaceManualWeb_Portada` y `EnlaceManualWeb_Cierre`.
- **Paleta ámbar propuesta:** `#E99A17`, `#B96808`, `#FFB42A`, `#141414` y `#25272B`. Está pendiente del manual de marca.
- **Publicación:** el usuario publica él mismo. No hay que publicar sin un pedido explícito.

## Cómo verificar que quedó bien
- `qc_navegador.js` da 139 de 139 rutas sin errores en Chrome y en Edge.
- `07_Control_de_Calidad\Informe_Control_de_Calidad.md` está actualizado y `qc_contenido.json` no tiene fallos nuevos.
- El PDF tiene 63 páginas, con índice correcto y sin enlace en el pie. El DOCX abre en Word con el índice actualizado.
- `00_LEEME.html` enlaza a todos los entregables y los enlaces funcionan con la carpeta completa.
