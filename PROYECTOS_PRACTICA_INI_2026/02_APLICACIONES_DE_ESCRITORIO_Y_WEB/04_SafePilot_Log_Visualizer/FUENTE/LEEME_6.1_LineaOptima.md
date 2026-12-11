# SafePilot 6.1 `a129db6619f5` — la línea óptima del recorrido

Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).

Este documento es **insumo técnico**. Su validación y cualquier decisión
operativa derivada corresponden al usuario y a los roles competentes de la ACP.

```
D:\SafePilot_LineaOptima\SafePilot_Portable\SafePilot_Log_Visualizer.exe
```

Respaldo anterior, por si hay que volver:
`D:\SafePilot_BACKUP_c1721f6da8ad\`

---

## Qué se cambió

Los parches anteriores se retiraron y se sustituyeron por lo que pediste: en
vez de corregir el ruido con reglas sueltas, la aplicación **analiza la
trayectoria y dibuja la línea óptima más próxima a los puntos**.

### El planteamiento

De todas las líneas posibles se elige la que minimiza

```
Σ wᵢ·|qᵢ − pᵢ|²   +   λ·Σ|qᵢ₋₁ − 2qᵢ + qᵢ₊₁|²
```

El primer término mide cuánto se aparta de lo registrado; el segundo mide la
curvatura, que es grande justo donde hay un quiebro. No es un promedio móvil:
un promedio redondea por igual una esquina y una curva, y retrasa el
recorrido. Aquí se penaliza **exactamente lo que molesta** —el cambio brusco
de dirección—, de modo que una curva real sobrevive y un pico se borra.

Tiene solución única y exacta: la condición de mínimo es un sistema lineal
pentadiagonal que se resuelve de un tirón, en tiempo proporcional al número de
puntos. Sin iteraciones.

### Tres detalles que hubo que medir para acertar

**La curvatura se mide en el TIEMPO, no entre índices.** Con muestras cada
1,4 segundos y la penalización por índice, el suavizado era brutal: llegó a
aplanar 112 metros de avance hasta dejarlos en 0,4. Midiendo contra el reloj,
el resultado no depende de cada cuánto llegaron las muestras.

**La serie se corta en los huecos y en los saltos imposibles.** La traza de
JAG AANCHAL da un paso de **1.194 m sin que pase el tiempo**: no es
movimiento, es la posición que se reinicia. Suavizar a través de eso arrastraba
la línea **1.954 m**. Cortando por encima de 30 m/s —casi sesenta nudos—, el
desplazamiento máximo bajó a 17 m.

**λ se eligió barriendo valores y midiendo**, no a ojo:

| λ | desviación media | serpenteo | cambios de sentido |
|---|---:|---:|---:|
| 1 | 0,16 m | 38,2 m | 2 |
| **5** | **0,26 m** | **36,3 m** | **0** |
| 20 | 0,35 m | 34,5 m | 0 |
| 60 | 0,43 m | 32,3 m | 0 |

Se fijó **λ = 5**: el primero que elimina los cambios de sentido sin empezar a
despegarse de los datos.

---

## Resultado medido

MUHUT SILVER, 2.756 tramos de más de un metro:

| | puntos registrados | sin la capa | **con la línea óptima** |
|---|---:|---:|---:|
| Quiebro entre tramos, mediana | 0,1° | 0,1° | **0,0°** |
| Quiebro, p95 | 1,1° | 0,5° | **0,3°** |
| Quiebro, máximo | 21,5° | 13,7° | **13,6°** |
| Esquinas de más de 30° | 0 % | 0 % | **0 %** |
| Salto de paso, p95 | 0,12 m | 0,15 m | **0,09 m** |
| Radio de giro mínimo | 6,2 m | 6,3 m | 6,3 m |

El salto entre tramos consecutivos baja un 40 %, que es lo que se percibe
como tirones.

Y un dato que conviene decir: **la versión anterior introducía quiebros de
172° y radios de giro de 4 metros** para un buque de 183. Eso ya no ocurre.

---

## Ningún dato cambia

- Coordenadas, horas y medidas del archivo intactas.
- Los índices se conservan: el punto i de la línea es el punto i del archivo,
  de modo que tablas, CSV y selección siguen apuntando a la muestra real.
- **Apagando el suavizado se ve el recorrido tal cual se registró**, para
  comparar.
- La línea ajustada se queda **dentro de la nube de puntos medidos**: está
  comprobado, no es una afirmación.

Un cambio de contrato que conviene saber: la versión anterior dibujaba siempre
una muestra real del buque. La línea óptima es, por definición, una curva
ajustada y no una de las muestras. La garantía pasa a ser que no se sale de
donde el buque estuvo.

---

## Comprobaciones

Once baterías, todas pasan:

| | |
|---|---|
| `pruebas_orientacion`, `pruebas_suavizado` | de la versión 6.0 |
| `test_fast5`, `test_replay5`, `test_concordance5`, `smoke_diseno` | de la 6.0 |
| `pruebas_aceptacion` | 62 pasan, 0 fallan |
| `test_referencia_lateral` | 15 comprobaciones |
| `test_contraste` | 6 comprobaciones |
| `test_realismo` | 8 comprobaciones |
| `linea_optima` | 7 comprobaciones, nueva |

Las de `linea_optima` fijan lo esencial: una recta se devuelve intacta
(desviación 2,6·10⁻¹²), una curva real conserva el 100 % de su recorrido, un
pico aislado se absorbe en un 89 % sin arrastrar a los puntos lejanos, y con
poca penalización se respeta el dato.

Autoprueba del ejecutable, MUHUT SILVER a 1920×1080, 90 s de reproducción: sin
errores, dibujo p95 **8,09 ms**, RSS 223 MiB.

---

## Qué sigue sin estar

1. **El serpenteo dentro de la esclusa apenas mejora** (38 → 36 m). La causa
   está medida: el equipo repite la misma posición cuando el buque está
   amarrado —el rango intercuartílico mediano es 0,00 m—, así que el serpenteo
   no es temblor continuo sino unos pocos picos grandes. Suavizar más empezaría
   a borrar movimiento real.

2. **Queda el desfase de ~13 m** entre la traza registrada y el eje
   cartográfico de las cámaras, que sigue necesitando la geometría autorizada.

3. **Nadie ha visto la ventana real**: este entorno no tiene pantalla ni
   fuentes instaladas, así que todo se midió sobre los datos.

4. **No se midieron** con esta compilación los 20 minutos continuos, el
   registro de 620 MB, el MP4 ni la cancelación repetida.
