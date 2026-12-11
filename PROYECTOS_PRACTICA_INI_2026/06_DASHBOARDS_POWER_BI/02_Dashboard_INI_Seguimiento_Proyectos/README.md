# Dashboard INI: seguimiento de proyectos (AF26)

## Qué es
Tablero de Power BI de la División de Ingeniería (INI) para seguir sus proyectos y solicitudes. Tiene 6 páginas: **GENERAL**, **EQUIPO**, **SEGUIMIENTO**, **PROYECTOS**, «Page 2» y «Page 1». Muestra:
- las solicitudes SAA (SR) por estado (CLOSED / INPROG / QUEUED) y por año fiscal;
- las solicitudes SIA por sección y por cuenta;
- la clasificación de las SR y el top 10 de clientes;
- el detalle por equipo e ingeniero, y las horas por proyecto.

Tiene filtros por sección (INIC, INIE, INIG, INIO), rol y equipo.

Las tablas que usan los visuales son: `TablaConsolidada`, `SR AF22 TO AF25`, `Table1`, `ProyectosCoordinador`, `Bitácora De Proyectos INIE-DM`, `SIA Registro Filtrado`, `SIA-REGISTRO`, `tblIP_NombreUnico`, `tblProyectos`, `TICKETS` y `TICKETS_2023`.

Su diseño es la referencia visual de los demás tableros de la práctica:
- encabezado azul marino con el logo del Canal y la sigla INI;
- tarjetas blancas redondeadas;
- el tema personalizado incluido en `FUENTE/Tema`.

## Autores y fechas
- **Saúl Barría y Julián Fumarola**, según la repartición de la presentación del 09/12/2026. El archivo lleva el sufijo «sbarríaF».
- Versiones en el PC: 21/10/2026, 28/10/2026 y **09/12/2026** (la incluida).
- No hay sesiones de Claude Code que editaran este `.pbix`. Claude solo lo usó como referencia de estilo, el 28/10/2026, para el dashboard de asignaciones RMCID.

## Versión incluida
- `INI - DASHBOARD AF26 sbarríaF (1).pbix`, del 09/12/2026 13:51 (53,9 MB).
- Ruta original: `C:\Users\FABLAB\Downloads\Presentación viernes\Saúl y julian\`.
- Está vinculado a un informe publicado en el servicio de Power BI. El archivo `Connections` del `.pbix` guarda los ID del conjunto de datos y del informe remotos.

## Estructura de la carpeta
```
ENTREGABLE/INI - DASHBOARD AF26 sbarríaF (1).pbix                    tablero (informe + modelo con datos)
FUENTE/Tema/Tema_Personalizado_Power_BI08077577412984793.json        tema personalizado (extraído del .pbix)
FUENTE/Tema/logotipo-canal-panama-blanco29607129283065103.png        logo usado en el encabezado (extraído del .pbix)
DOCUMENTACION/Capturas/Dashboard INI.png                             página GENERAL en el servicio de Power BI
DOCUMENTACION/Capturas/dashboard INI equipo.png                      página EQUIPO
```

## Cómo abrir o usar
- Abre el `.pbix` con Power BI Desktop y pulsa **Actualizar**, con una cuenta de la ACP con acceso a los orígenes de datos.
- Para reutilizar el estilo en otro informe: **Vista > Temas > Buscar temas** y elige `FUENTE/Tema/Tema_Personalizado_Power_BI08077577412984793.json`. El tema base es `CY24SU10`.

## Manual
No existe un manual. Las capturas están en `DOCUMENTACION/Capturas/`.

## Tecnologías y librerías
- Power BI Desktop: informe en formato PBIR dentro del `.pbix` y modelo importado.
- Power BI Service: informe publicado.
- Tema base `CY24SU10` + tema personalizado: #03405c principal, #ff7c44 naranja.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\INI - DASHBOARD AF26 sbarríaF.pbix` (28/10/2026, 53,9 MB) | Versión anterior |
| `D:\Downloads\INI - DASHBOARD AF26 sbarríaF.pbix` (21/10/2026, 60,0 MB) | Versión anterior |
| `C:\Users\FABLAB\Microsoft\Power BI Desktop Store App\TempSaves\INI - DASHBOARD AF26 sbar….pbix` (21/10/2026) | Copia temporal de Desktop |

No se encontraron secretos en el material copiado.

## Archivos solo en la copia local (>100 MB)
Ninguno. El `.pbix` pesa 53,9 MB.

## Estado y pendientes
- Terminado; se mostró en la presentación del 09/12/2026.
- Sin pendientes registrados.
