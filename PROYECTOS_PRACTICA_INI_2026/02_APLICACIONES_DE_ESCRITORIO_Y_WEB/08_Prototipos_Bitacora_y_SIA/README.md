# Prototipo de la Bitácora INI

## Qué es
Propuesta de Kelly Reyes para mejorar la herramienta de seguimiento de trabajos de la División de Ingeniería: un **prototipo funcional de la Bitácora INI**, en un solo archivo HTML que se abre con doble clic y usa datos de demostración.

**Bitácora INI** (`ENTREGABLE/Bitacora_INI_prototipo.html`). Es una bitácora más visual para seguir los trabajos del equipo:
- **Mi trabajo**: tarjetas con semáforo (verde, amarillo, rojo o sin datos), avance declarado, fecha objetivo, horas reales frente a estimadas y alertas. Se puede buscar por título, SIA o SR y filtrar por estado.
- **Mi Gantt**: plazos, avances y reuniones agrupados por coordinador, por año, trimestre o mes, en gráfico o en agenda.
- **Bandeja del equipo**, **Personas y competencias**, **Novedades**, **Reportes y exportaciones** (PDF y Excel) y **Configuración**.
- Cada trabajo registra hitos con peso, reuniones, riesgos, horas e historial de cambios.
- Hay tres perfiles de demostración: Ingeniero, Supervisor y Administrador. Solo cambian los permisos visuales.
- Las personas y los trabajos son ficticios. La página dice «MODO DEMOSTRACIÓN» y «No hay conexión con SIA ni con Power Apps».

![Bitácora INI: Mi trabajo](DOCUMENTACION/capturas/kelly_bit_01.png)

![Bitácora INI: Mi Gantt](DOCUMENTACION/capturas/kelly_bit_02_gantt.png)

**SIGSI**: la propuesta funcional y visual del SIA (PDF de 145 páginas) es un proyecto aparte desde el 17/12/2026, en [09_Propuesta_SIGSI_SIA](../09_Propuesta_SIGSI_SIA/README.md).

## Autores y fechas
- **Kelly Reyes**, según la presentación (diapositivas 23 y 24) y la repartición de archivos: «Prototipo de mejora de bitácora», en la carpeta de Kelly.
- **Fechas:**
  - el HTML es del 07/12/2026, 15:09;
  - llegó el 09/12/2026 en `kelly.zip`, junto con la propuesta SIGSI, para la presentación.
- Claude Code tomó las capturas el 09/12/2026 para la presentación. En este PC no hay sesiones de Claude Code sobre la construcción del prototipo.

## Versión incluida
Viene de `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\Bitácora y SIA\kelly.zip` (carpeta `KELLY/`):
- `ENTREGABLE/Bitacora_INI_prototipo.html` es `KELLY/index.html` (4,5 MB, 07/12/2026). Se renombró para que se entienda qué es; el contenido es idéntico (mismo SHA-256).
- `DOCUMENTACION/capturas/kelly_bit_01.png` (Mi trabajo) y `kelly_bit_02_gantt.png` (Mi Gantt) son las capturas de la presentación, del 09/12/2026.
- El otro archivo del ZIP, la propuesta SIGSI, está en [09_Propuesta_SIGSI_SIA](../09_Propuesta_SIGSI_SIA/README.md) desde el 17/12/2026.

## Estructura de la carpeta
```text
ENTREGABLE/
  Bitacora_INI_prototipo.html            prototipo de la Bitácora INI (abrir con doble clic)
DOCUMENTACION/capturas/
  kelly_bit_01.png                       Bitácora: Mi trabajo
  kelly_bit_02_gantt.png                 Bitácora: Mi Gantt
```

## Cómo abrir o usar
- **En línea:** [Bitacora_INI_prototipo.html](https://iniedm2026-jpg.github.io/SAULKELLYJULIAN/PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/08_Prototipos_Bitacora_y_SIA/ENTREGABLE/Bitacora_INI_prototipo.html).
- **En el PC:** doble clic en `ENTREGABLE/Bitacora_INI_prototipo.html`, con Edge o Chrome.
  - Funciona sin Internet: el logo y las imágenes van dentro del archivo.
  - Solo las exportaciones a PDF y Excel necesitan Internet, porque descargan sus librerías (jsPDF y SheetJS) de cdnjs o jsDelivr al usarlas.
  - Los cambios se guardan en el navegador (localStorage). Para empezar de cero, use **Reportes y exportaciones** > **Restaurar datos iniciales**.
  - El perfil (Ingeniero, Supervisor o Administrador) se cambia arriba a la derecha.

## Manual
No existe. La Bitácora explica cada vista en pantalla.

## Tecnologías y librerías
- HTML, CSS y JavaScript sin frameworks, en un solo archivo, con imágenes en base64.
- Datos en `localStorage`.
- jsPDF 2.5.2 + jsPDF-AutoTable 3.8.4 y SheetJS (xlsx) 0.18.5, que se cargan solo al exportar.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\Bitácora y SIA\kelly.zip` | Ya extraído: el HTML está en `ENTREGABLE/` y la propuesta SIGSI, en `09_Propuesta_SIGSI_SIA/` |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Bitácora INI\BITACORA INI 1.zip` | Un acceso directo reciente de Windows (09/12/2026) apunta ahí, pero ya no existe. Probablemente es el mismo material de `kelly.zip`; no se puede confirmar |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Es un prototipo: no se conecta con SIA, Power Apps ni SharePoint, y no consta que se haya adoptado.
- Para usarlo de verdad, falta conectarlo a una fuente de datos real, por ejemplo listas de SharePoint, y definir los permisos por perfil.
