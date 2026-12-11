# Replicar o continuar con Claude: Dashboard INI (seguimiento de proyectos)

## Contexto mínimo
Tablero de Power BI de la División de Ingeniería, hecho por Saúl Barría y Julián Fumarola, para seguir las solicitudes SAA/SIA, los equipos, los ingenieros y las horas por proyecto. También es la **guía de estilo** de los demás tableros de la práctica.

## Requisitos del equipo
- Windows 10 con **Power BI Desktop** (versión de la Microsoft Store) y una cuenta de la ACP con acceso a los orígenes de datos.
- Python 3 (`py`) para inspeccionar el `.pbix` sin abrir Desktop. El `.pbix` es un ZIP: el informe está en `Report/definition/...` (PBIR) y el modelo en `DataModel` (binario, no editable como texto).
- El disco C: está casi lleno: trabaja en `D:\ClaudeTemp\<proyecto>`.
- pip puede estar bloqueado por el proxy corporativo (Fortinet). La inspección solo necesita la biblioteca estándar (`zipfile`, `json`).

## Pasos para reconstruir, ejecutar y probar
1. Abre `ENTREGABLE\INI - DASHBOARD AF26 sbarríaF (1).pbix` en Power BI Desktop y pulsa **Actualizar**.
2. Para editarlo como código, usa **Archivo > Guardar como > Proyecto de Power BI (.pbip)** en `D:\ClaudeTemp\DashboardINI\`. Así Claude puede editar los archivos PBIR y TMDL con Desktop cerrado.
3. Para inspeccionar sin Desktop:
   ```powershell
   py -I -c "import zipfile,json,sys; z=zipfile.ZipFile(sys.argv[1]); print(json.loads(z.read('Report/definition/pages/pages.json')))" "D:\ruta\INI - DASHBOARD AF26 sbarríaF (1).pbix"
   ```
4. Para aplicar el estilo a otro informe, importa `FUENTE\Tema\Tema_Personalizado_Power_BI08077577412984793.json` (**Vista > Temas > Buscar temas**).

## Prompt sugerido
```text
Tengo el tablero Power BI "INI - DASHBOARD AF26" (06_DASHBOARDS_POWER_BI\02_Dashboard_INI_Seguimiento_Proyectos).
Lee su README.md. Lo guardé como PBIP en D:\ClaudeTemp\DashboardINI (Archivo > Guardar como > .pbip).
Edita solo los archivos PBIR/TMDL con Power BI Desktop cerrado, conserva el estilo actual
(encabezado #262548 con logo del Canal y sigla INI, tarjetas blancas redondeadas con sombra,
títulos en mayúsculas #3F3E6C, tema CY24SU10 + Tema_Personalizado) y dime qué abrir para comprobarlo.
Cambio que necesito: <describe el cambio>
```

## Decisiones de diseño y lecciones aprendidas
- El estilo de este tablero se fijó como referencia el 28/10/2026:
  - tema base CY24SU10 + `Tema_Personalizado_Power_BI…json`;
  - encabezado azul marino #262548 de 680 px a la izquierda, con el logo del Canal, la sigla en blanco, un separador vertical, «División de Ingeniería» y «Dashboard de Seguimiento de Proyectos»;
  - tarjetas blancas redondeadas con sombra, montadas sobre el borde inferior del encabezado;
  - títulos en mayúsculas #3F3E6C y segmentadores desplegables con fondo #3F3E6C;
  - lienzo gris (ThemeDataColor 0, −0.1).
- El `.pbix` está vinculado a un informe publicado (archivo `Connections`). Si lo publicas de nuevo, revisa que sea en el mismo área de trabajo, para no duplicar el informe.
- No edites el `DataModel` binario. Para cambiar el modelo, guarda como PBIP (TMDL).

## Cómo verificar que quedó bien
- El informe abre con las 6 páginas y **Actualizar** termina sin errores.
- La página GENERAL se ve como `DOCUMENTACION\Capturas\Dashboard INI.png`.
- Los segmentadores de estado SAA, sección, rol y equipo filtran todas las tarjetas.
