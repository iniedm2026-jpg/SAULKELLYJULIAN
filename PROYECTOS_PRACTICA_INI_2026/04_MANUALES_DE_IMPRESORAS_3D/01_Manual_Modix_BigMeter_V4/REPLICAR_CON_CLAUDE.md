# Replicar o continuar con Claude Code: Manual Modix BIG-Meter V4

## Contexto mínimo
Este proyecto es el manual interactivo (HTML sin conexión) y la guía resumida en PDF de la impresora Modix BIG-Meter V4 del laboratorio de la ACP. La impresora tiene IDEX, Duet 2 WiFi + Duex 5 y RRF 3.5.3. La v1.0 está terminada y la publicó el responsable en GitHub Pages:
https://sbarria1209-droid.github.io/MODIX_BIGMETER_V4_MANUAL/Manual-Modix-BigMeter-V4.html

El contenido está en datos JavaScript (`02_Manual_Interactivo/data/`). Los scripts de `_herramientas/` validan esos datos y generan el índice, los documentos, el PDF, el DOCX y los ZIP.

## Requisitos del equipo
- **Windows 10.** El disco C: está casi lleno, así que conviene trabajar en `D:\ClaudeTemp\<proyecto>`.
- **Node.js 18 o superior.** El PC tiene la v26.4.0.
- **Python 3.12**, ejecutado como `py -I`. Necesita estos paquetes, que ya están instalados en este PC:
  - Pillow
  - PyMuPDF (`fitz`)
  - opencv-python (`cv2`), para decodificar el QR
  - numpy
  - python-docx

  `pip` puede estar bloqueado por el proxy corporativo.
- **Google Chrome o Microsoft Edge** en sus rutas estándar. Se usan en modo headless para imprimir el PDF y para las pruebas.
- **Importante:** los scripts calculan la raíz como la carpeta padre de `_herramientas`. Por eso `_herramientas` tiene que estar dentro de `MODIX_BIGMETER_V4_MANUAL\`, junto a `02_Manual_Interactivo\` y `03_Imagenes_Modix\`.

## Pasos para reconstruir, ejecutar y probar
1. Arme la carpeta de trabajo juntando las dos mitades (PowerShell). `<RAIZ>` es esta carpeta del repositorio:
   ```powershell
   $R = "<RAIZ>\04_MANUALES_DE_IMPRESORAS_3D\01_Manual_Modix_BigMeter_V4"
   $W = "D:\ClaudeTemp\Modix-BigMeter-V4\MODIX_BIGMETER_V4_MANUAL"
   robocopy "$R\MANUAL\MODIX_BIGMETER_V4_MANUAL" $W /E
   robocopy "$R\FUENTE\MODIX_BIGMETER_V4_MANUAL" $W /E
   ```
2. Edite el contenido en `02_Manual_Interactivo\data\...`. El formato está en `_herramientas\FORMATO_DATOS.md` y los identificadores en `INDICE_IDS.md`.
3. Regenere y valide desde `_herramientas`:
   ```bash
   node validar_datos.mjs --estricto
   node construir_index.mjs
   node construir_documentos.mjs
   cd pdf_resumen && py -I generar_pdf.py && py -I verificar_acceso_pdf.py && cd ..
   py -I generar_docx.py
   node qa_navegador.mjs --anchos 1440,1024,768,390
   node evaluar_en_navegador.mjs pruebas/funcional_1.js
   py -I empaquetar.py
   ```
   `empaquetar.py` crea los ZIP en `..\ENTREGA`.
4. Si agrega imágenes, ejecute `node construir_imagenes.mjs --fuente <carpeta>`, que asigna códigos `MDX-###` y optimiza con `redimensionar.py`.
5. Si cambia las macros, ejecute `py -I construir_descargas.py --fuente <zip>`. Este script excluye las macros de red, que pueden llevar credenciales.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\Modix-BigMeter-V4\MODIX_BIGMETER_V4_MANUAL (si no existe, ármala juntando
MANUAL\ y FUENTE\ de 04_MANUALES_DE_IMPRESORAS_3D\01_Manual_Modix_BigMeter_V4 como indica REPLICAR_CON_CLAUDE.md).
Es el manual interactivo v1.0 de la Modix BIG-Meter V4 (IDEX, Duet 2 WiFi + Duex 5, RRF 3.5.3) de la ACP.
Lee LEEME.md y _herramientas\FORMATO_DATOS.md. Quiero este cambio puntual: <describe el cambio>.
No reescribas el manual: edita solo data/ o las plantillas JS, corre validar_datos.mjs, construir_index.mjs,
pdf_resumen\generar_pdf.py + verificar_acceso_pdf.py, generar_docx.py y empaquetar.py, y revisa el PDF página a página.
No cambies el nombre Manual-Modix-BigMeter-V4.html ni la estructura (la URL publicada debe seguir igual).
No publiques nada en GitHub: lo hace el responsable. Responde en español, breve, con las rutas exactas.
```

## Decisiones de diseño y lecciones aprendidas
- **URL fija.** La dirección publicada no debe cambiar. `URL_MANUAL_WEB` en `pdf_resumen\generar_pdf.py` apunta a ella.
  - El QR de 22 mm va solo en la portada.
  - En las demás páginas solo aparece el texto enlazado «Manual completo en línea» a la derecha del pie, con el número de página al centro.
  - La dirección nunca aparece escrita.
- **`.nojekyll`.** Sin este archivo, GitHub Pages omite `data/_base.js` y el manual no carga.
- **Datos de la máquina:**
  - No inventar datos. Lo que no viene de Modix se marca como recomendación general o «POR VERIFICAR».
  - Hechos confirmados por el usuario: T0 adelante (eje Y) y T1 atrás (eje U).
  - La herramienta IDEX se conecta en E2_STOP de la Duex 5 y se usa con la cama fría.
  - El firmware soportado es 3.5.3. No actualizar a 3.6.x.
- **Imágenes:**
  - La portada es la foto oficial de Shopify `BIG-Meter-1024x660`, recortada.
  - No dejar recuadros en blanco ni textos de «foto pendiente». Las etiquetas «POR VERIFICAR» sí se mantienen.
- **Acceso y publicación:**
  - No usar ni copiar el perfil de navegador `_perfil_edge`.
  - Al área de clientes de Modix (support.modix3d.com) entra el usuario con su sesión. Nunca se le pide la contraseña.
  - No publicar en GitHub por cuenta propia.
  - No tocar el proyecto H2S (`D:\manual BAMBULAB H2S`), que solo se usó como referencia de diseño.
- **Forma de trabajo:**
  - El usuario pide cambios puntuales sin reescribir.
  - Revisar el PDF página a página y evitar páginas casi vacías.
  - Al terminar, dar un aviso corto con la ruta exacta.

## Cómo verificar que quedó bien
- `node validar_datos.mjs --estricto` termina sin errores.
- `qa_navegador.mjs` recorre todas las rutas sin errores de JavaScript. Los resultados quedan en `_herramientas\salida\qa_navegador.json` y las capturas en `07_Control_de_Calidad\capturas\`.
- `verificar_acceso_pdf.py` decodifica el QR de la portada y comprueba que el enlace del pie lleve a la URL publicada en todas las páginas. El resultado queda en `07_Control_de_Calidad\resultados\verificacion_qr_pdf.txt`.
- Al abrir `02_Manual_Interactivo\Manual-Modix-BigMeter-V4.html` con doble clic, el manual carga sin el aviso «Faltan los archivos del manual».
