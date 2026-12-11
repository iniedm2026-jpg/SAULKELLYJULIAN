# Entrenamiento del detector de símbolos

El detector ubica símbolos en hojas sin objetos de Inventor: escaneos, imágenes y PDF exportados. La aplicación lo ejecuta con OpenCV (`rvp/detector.py`), sin PyTorch ni servicios externos. Esta carpeta es solo para desarrollo y no se incluye en el instalador.

## Qué detecta

| Clase | Caja | Datos reales (5029) | Datos sintéticos |
|---|---|---|---|
| `globo` | Cada círculo del globo, sin la guía | 126 círculos (100 objetos) | Sí, sueltos y en grupos |
| `marco_gdt` | Recuadro del marco de tolerancia geométrica | 62 | Sí (símbolos con líneas o con AIGDT) |
| `simbolo_dato` | Recuadro de la letra de dato, sin triángulo | 47 | Sí |
| `soldadura` | Símbolo completo: referencia, flecha, símbolo y cola | 7 | Sí |
| `proyeccion_tercer` / `proyeccion_primer` | Círculos y cono | 0 | Solo sintéticos |

El símbolo de proyección es de tercer ángulo cuando los círculos están junto al extremo angosto del cono. En la forma habitual eso deja los círculos a la izquierda, como en los cajetines de los Anexos 32 y 33 de la Guía ACP (pp. 112-113). El de primer ángulo pone los círculos junto al extremo ancho.

## Datos sin etiquetado manual

1. `etiquetas.py` lee los `.idw` con el lector de la aplicación. Guarda cada hoja a 10 px/mm y las cajas de los objetos de Inventor, ajustadas a su geometría (círculos del globo, recuadro del marco). En Inventor, un globo con varios ítems es un solo objeto con varios círculos que se tocan, así que cada círculo se etiqueta como un globo. El primer intento etiquetaba solo un círculo por objeto, y el modelo aprendió a ignorar los globos agrupados.
2. `sinteticos.py` dibuja los símbolos con tamaños, grosores y tipografías variados: Arial, ISOCPEUR, RomanS, Simplex, fuentes de trazo Hershey y AIGDT. También dibuja distractores sin etiqueta: cotas básicas, triángulos de revisión, marcas de centro y hexágonos.
3. `muestras.py` arma cada muestra:
   - un recorte de 384 px de una hoja real, a una escala al azar entre 3,5 y 9 px/mm;
   - símbolos sintéticos y distractores pegados encima;
   - un giro leve;
   - degradación de escaneo: desenfoque, ruido, JPEG, binarizado, papel gris, iluminación desigual y grosor de línea.

## Red

`red.py` define la red: un codificador convolucional con pirámide de rasgos y detección por centros, con salida cada 4 px. Tiene 0,86 millones de parámetros. Se exporta a ONNX con entrada fija de 1536 × 1536, porque OpenCV DNN no admite ejes dinámicos con `Resize`. La aplicación recorre la hoja en mosaicos de 1536 px con 320 px de solape, a 6 px/mm (unos 150 ppp).

## Validación

Se usan los planos 5029-201, 204, 214, 219, 211 y 229, que no entran al entrenamiento. Suman 102 círculos de globo, 13 marcos GD&T y 9 símbolos de dato. Cada hoja se degrada como un escaneo a 6 px/mm. Además hay 400 recortes de esas hojas con símbolos sintéticos; son la única validación posible para proyección y soldadura. Los umbrales por clase maximizan F1 sobre ambos conjuntos, tomando el punto medio cuando hay empate. Para proyección y soldadura, que no aparecen en esas hojas, el umbral queda además por encima de su falsa detección de mayor puntaje en ellas.

## Resultados del modelo incluido (2026-10-30, medidos con OpenCV)

| Clase | Hojas 5029 no vistas | Recortes sintéticos |
|---|---|---|
| Globo | 101 de 102, 1 falsa | Precisión 0,93, sensibilidad 0,89 |
| Marco GD&T | 12 de 13, 1 falsa | Precisión 0,94, sensibilidad 0,90 |
| Símbolo de dato | 9 de 9, 1 falsa | Precisión 0,98, sensibilidad 0,91 |
| Soldadura | No hay en esas hojas; ninguna falsa | Precisión 0,96, **sensibilidad 0,45** |
| Proyección tercer / primer | No hay en esas hojas; ninguna falsa | Sensibilidad 0,96 / 0,99 |

La salida de OpenCV coincide con la de PyTorch: la diferencia máxima es 3·10⁻⁵.

Escaneos reales de Diseño de Máquinas de la ACP, los Anexos 32 y 33 de la Guía. Lo esperado es mi propio conteo visual, sin revisión del senior:

| Anexo | Esperado | Detector |
|---|---|---|
| 32 (SK-55-17) | 9 globos y tercer ángulo | 9 globos y tercer ángulo (0,84) |
| 33 (4005-0040-M-0001) | 3 globos, unas 5 soldaduras y tercer ángulo | 3 globos y tercer ángulo (0,37). Ninguna soldadura. 1 falso símbolo de dato en la cota girada «585» |

Límites conocidos:
- La soldadura queda conservadora: deja pasar muchas para no dar falsas.
- El símbolo de dato se confunde con cotas giradas dentro de un recuadro. Ninguna regla lo usa todavía; solo se muestra en la capa.
- No hay más escaneos reales de la División para validar.

## Intentos

1. Etiquetas con un solo círculo por globo. Funcionaba bien en las hojas 5029, pero confundía grupos de globos con el símbolo de proyección y omitía los globos agrupados. Está en `modelos/intento1`.
2. Se agregaron grupos de globos sintéticos. Aparecieron «falsas» que en realidad eran globos agrupados sin etiquetar, lo que reveló el error de las etiquetas. Está en `modelos/intento2`.
3. Etiquetas corregidas, con cada círculo del globo. Es el modelo incluido.

## Reproducir

El entorno `.venv` está en D:, porque C: no tiene espacio. Contiene PyTorch 2.14.1 con CUDA 13.0 y ONNX, y usa además los paquetes del Python del sistema.

```powershell
py -3.12 -m venv --system-site-packages entrenamiento\.venv
$env:TEMP = "$PWD\entrenamiento\tmp"; $env:TMP = $env:TEMP
entrenamiento\.venv\Scripts\python.exe -m pip install --no-cache-dir torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
entrenamiento\.venv\Scripts\python.exe -m pip install --no-cache-dir onnx

py -3.12 entrenamiento\etiquetas.py <carpeta con los .idw>                     # datos\hojas y datos\etiquetas.json
entrenamiento\.venv\Scripts\python.exe entrenamiento\entrenar.py --epocas 45 --muestras 4000 --procesos 7   # modelos\validado.*
entrenamiento\.venv\Scripts\python.exe entrenamiento\evaluar.py --instalar      # mide con OpenCV e instala en rvp\recursos\detector
```

Con la GPU Quadro RTX 4000, 45 épocas de 4000 muestras tardan unos 25 minutos. Se guarda la mejor época según la validación; en el modelo incluido fue la 15. La aplicación incluye el modelo validado, cuyas métricas vienen de hojas que no vio. `--final` entrena además un modelo con todas las hojas; ese modelo no tiene validación independiente.

En Windows hay dos precauciones:
- Los procesos que generan muestras no importan PyTorch. Si lo hicieran, cada uno comprometería más de 1 GB de memoria, y el margen de memoria virtual de este equipo es chico.
- Las hojas se comparten como `.npy` mapeados en memoria.

## Para mejorar

- Agregar escaneos reales etiquetados de la División. Es lo que más mejoraría el detector y lo único que permitiría medirlo de verdad.
- Agregar clases como líneas de corte, acabado superficial o notas de agujero cuando haya ejemplos suficientes.
