# LM_VMO — copia diaria de proyectos VMO a la lista maestra LM

La app VMO Dimensionamiento y los tableros por ola están en el proyecto
[`01_POWER_PLATFORM_Y_FLUJOS/05_VMO_Dimensionamiento`](../../05_VMO_Dimensionamiento/README.md).

## Qué es

El flujo **LM_VMO** está en el entorno **IN_DevTest**. Cada día a las 6:00 (hora de Panamá) recorre la lista **VMO**
por orden de ID y crea en **LM-Proyectos** los proyectos que todavía no están allí. Ambas listas están en el sitio
`/sites/Lista_VMO`.

- Un proyecto se considera repetido si coincide en el nombre, el NIP, el código CC (NumeroINI), el SIA o el SR.
- Solo crea registros; nunca edita.
- No espera entre creaciones (el usuario pidió quitar la pausa de 5 s).

Mapeo aprobado por el usuario:

| VMO | LM |
|---|---|
| Nombre | Title |
| NumeroINI | CodigoCC |
| NIP, SR, SIA, AF, Comentarios | NIP, SR, SIA, AF, Comentarios |
| Operacion | TipoProyecto |
| Fecha_inicio | InicioDR_Real |
| Fecha_fin_estimada | EntregaCliente_Plan |
| FechaEntrega | EntregaCliente_Real |
| Estado «Terminado» | «Completado» |

Al copiar el nombre se borra el texto «Nombre del proyecto:» en cualquier parte, en mayúsculas o minúsculas.

## Versión incluida

`ENTREGABLE\LM_VMO__792dfa4b-8daf-43a8-b68d-efd330b64b22.json`: versión viva, modificada el 20/10/2026 20:49 UTC y
descargada el 11/12/2026.

Pruebas del 20/10/2026:

- La migración completa (run `08584090791867226789487557450CU26`) creó 399 registros con 0 fallos.
- La corrida de control creó 0, como se esperaba.

## Archivos

| Archivo | Para qué |
|---|---|
| `FUENTE\construir.cjs` | Genera la definición del flujo a partir de la descargada. Uso: `node construir.cjs <entrada.json> <salida.json>` |
| `FUENTE\migracion.mjs`, `control.mjs` | Disparan el flujo y siguen su avance |
| `FUENTE\prueba30.mjs`, `revisar_prueba.mjs` | Prueba con 31 registros (IDs 10–40), que después borró el usuario |
| `FUENTE\limpieza.mjs`, `listar.mjs` | Flujo temporal que lista o borra en LM lo creado en una ventana de tiempo |
| `FUENTE\sp_probe.mjs`, `conns*.mjs`, `pa_conns.mjs` | Descubren conexiones y sondean SharePoint (solo lectura) |
| `DATOS\LM-Proyectos.csv`, `VMO_Proyectos.csv` | Exportaciones de las dos listas del 20/10/2026, usadas para diseñar el mapeo |

## Pendientes

- 3 registros de LM (VMO 111, 115 y 211) quedaron con el prefijo «Nombre del proyecto:» porque en VMO venía doble.
  Los corrige el usuario.
- LM se direcciona por título (`'LM-Proyectos'`), un supuesto sacado del nombre del CSV. Si un día falla
  `Obtener_proyectos_LM`, revise el título real de la lista.
- Conexión de SharePoint: la de la cuenta de trabajo propietaria.
