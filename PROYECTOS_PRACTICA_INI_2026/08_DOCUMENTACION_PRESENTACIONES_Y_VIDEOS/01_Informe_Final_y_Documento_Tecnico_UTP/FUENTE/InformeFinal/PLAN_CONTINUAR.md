# ESTADO 04/12/2026: TERMINADO
- Informe final: D:\Proyectos práctica JFUMAROLA\Proyecto\Informe final - Fumarola Julián - Práctica profesional.docx (+ .pdf). 108 págs.; cuerpo 81 (Cap. I a Recomendaciones); 41 tablas, 18 figuras, 63 referencias IEEE automáticas.
- Documento técnico: D:\Proyectos práctica JFUMAROLA\Proyecto\Documento técnico de las soluciones - Fumarola Julián.docx (+ .pdf). 76 págs.; 47 tablas, 9 figuras.
- Reconstruir: py construir_informe.py <salida.docx> y py construir_tecnico.py <salida.docx>; después actualizar_word.ps1 -Docx ... -Pdf ...
- Partes: informe_parte1, informe_p2_marc, informe_p2_opps, informe_p2_planos, informe_p2_cierre, informe_p3 (+ datos_planos); tecnico_parte0, tecnico_marc, tecnico_opps, tecnico_planos, tecnico_cierre. Referencias {tab+1}/{fig+1} relativas.
- Subproyecto 2 (Entregables): espacios reservados en 3.3.2, 4.2.2, Anexo F y cap. 4 del técnico.
- Inventarios: inventario\marcaciones.md, opps.md, revision_planos.md (2.7.4).

# Informe final + documento técnico — estado al 04/12/2026 y cómo continuar

## Pedido del usuario (03/12/2026)
- Con el reglamento FISC 2018 y el anteproyecto (D:\Proyectos práctica JFUMAROLA\Proyecto\), más la versión «con informe de avance»:
  1. **Informe final** del trabajo de graduación (práctica profesional), siguiendo el Plan de Contenido del anteproyecto y el reglamento, con todas las referencias (generadas por Word).
  2. **Documento técnico aparte**: cómo se hizo exactamente cada app, con frameworks, modelos de datos y todo lo necesario.
- Incluir 3 de los 4 subproyectos en su última versión: 1 Marcaciones, 3 OPP-S y 4 Revisión de planos con visión artificial. El 2, Gestión de entregables, va con ESPACIO RESERVADO.
- Ser preciso y extenso; no importa el tamaño. Cuerpo del informe de 75 páginas o más (Art. 54: no cuentan los preliminares, la introducción, las referencias ni los anexos).

## Ya hecho (D:\ClaudeTemp\InformeFinal\)
- fuentes\: avance.txt, oct.txt y reglamento.txt. El avance del usuario es igual al de octubre; solo se corrigió un «}».
- scripts\ooxml.py: generador WordprocessingML con:
  - márgenes izq. 1.5" y demás 1", Arial 12, interlineado 1.5, tamaño carta;
  - preliminares en romanos; cuerpo en arábigos con portadillas de capítulo sin número (titlePg);
  - SEQ Tabla/Figura y TOC automáticos; citas `{cite:Tag}` como campos CITATION y BIBLIOGRAPHY en IEEE;
  - marcas ligeras **negrita**, *cursiva* y `código`.
- scripts\fuentes.py: unas 66 fuentes. Las URL se verificaron con 200 (ISO sin URL). xml_fuentes(tags) incluye solo las citadas, con LCID 2058.
- scripts\actualizar_word.ps1: Word COM. Fija IEEE, actualiza campos, TOC y TOF, ensancha la columna de números de la bibliografía, cuenta las páginas del cuerpo con los marcadores InicioCuerpo y FinCuerpo y exporta el PDF.
- scripts\construir_informe.py: une informe_parte1, informe_parte2 e informe_parte3.
- scripts\informe_parte1.py (HECHO): portada y primera hoja (Anexo 5), dedicatoria, agradecimiento, índices, resumen y abstract, introducción, Cap. I (incluye 1.9 Área y puesto), Cap. II y Cap. III. En el Cap. III, 3.3.2 (entregables) queda reservado.
- scripts\tecnico_parte0.py (HECHO): portada, control, índices, cap. 1 Introducción y cap. 2 Entorno común (servicios, lenguajes, herramientas, respaldos, despliegue, pruebas, convenciones).
- figuras\: fig01–09 de octubre y fig_asis_planos.png y tec_despliegue.png (figuras_final.py usa fig_util.py).
- Prueba: prueba\prueba1.docx/.pdf (50 págs., Cap. I–III). Se ve bien.

## Falta
1. **Inventarios técnicos.** Los 3 agentes se cortaron por límite de uso antes de escribir sus archivos. Sus trabajos parciales:
   - inventario\_aux: Marcaciones; p1.md está a medias.
   - inventario\_trabajo_opps: OPP-S; volcados de pantallas de la app actual.
   - Planos: no dejó archivo.
   Hay que rehacerlos o continuarlos, y escribir inventario\marcaciones.md, opps.md y revision_planos.md.
   - Fuentes Marcaciones: D:\ClaudeTemp\marcaciones (correccion-2026-11-23, script-salida, inipy-2026-12-01), D:\ClaudeTemp\Anteproyecto\inventario y la memoria correctexcel-inie-dm.md.
   - Fuentes OPP-S: memorias opps-*.md, D:\FLUJOS OPPS (OPP-S entrega final) y D:\ClaudeTemp\FLUJOS-OPPS y OPPS-final.
   - Fuentes Planos: D:\Proyectos práctica JFUMAROLA\Planos visión artificial (README.md, rvp\*.py, entrenamiento, pruebas, docs\Manual_de_usuario.pdf, Siguientes_pasos_RevisionPlanos_2.7.0.pdf, docs\capturas, versión 2.7.0).
2. **informe_parte2.py:** Cap. IV.
   - 4.1 Proceso.
   - 4.2.1 Marcaciones, 4.2.2 Entregables (RESERVADO), 4.2.3 OPP-S y 4.2.4 Planos, cada uno con las 5 fases (h4).
   - 4.3 Herramientas.
   - 4.4 Actividades realizadas y grado de participación.
   - Reutilizar el texto de octubre en D:\ClaudeTemp\Anteproyecto\scripts\contenido.py y actualizarlo a la versión final:
     - Marcaciones: 14/10, 23/11 y 02/12 (script DayOff completa salidas).
     - OPP-S: PP-5 a PP-18 (símbolos, DXF, adjuntos, informes, conector Mail, manual de 37 págs.).
3. **informe_parte3.py:**
   - Cap. V (5.1 a 5.7), con indicadores actualizados y las pruebas de diciembre: flujo diario vs. AUTO, 3 semanas y 84 vs. 83 filas.
   - Conclusiones: cursos aplicados según los créditos oficiales (image4/5.jpeg del anteproyecto) y lecciones aprendidas.
   - Recomendaciones: incluir recomendaciones para la carrera.
   - Marcador FinCuerpo, REFERENCIAS (("bibliografia",)) y anexos.
4. **Figuras nuevas** (figuras_final.py):
   - arquitecturas actualizadas de Marcaciones y OPP-S, y la de Planos;
   - to-be de Planos y pipeline de visión artificial;
   - capturas de docs\capturas, después de revisarlas.
   - Documento técnico: ER de listas, secuencia de scripts de Office y módulos de Python.
5. **Documento técnico:**
   - tecnico_parte1.py: cap. 3 Marcaciones, cap. 4 reservado, cap. 5 OPP-S y cap. 6 Planos.
   - Cap. 7 Seguridad y cap. 8 Mantenimiento.
   - Anexos con código.
   - Constructor construir_tecnico.py: Arial 11, interlineado 1.15 y mismos márgenes.
6. **Construir y actualizar en Word.** Verificar que el cuerpo tenga 75 págs. o más y que las tablas y figuras se vean bien.
7. **Salida:** archivos NUEVOS en D:\Proyectos práctica JFUMAROLA\Proyecto\. No sobrescribir los del usuario.

## Reglas
- Sin GUID, URLs internas, correos ni nombres de personal operativo; usar roles. El supervisor de la ACP va como rol.
- Práctica del 11/05 al 30/10/2026, de 7:00 a 15:30, en Corozal Oeste (acuerdo de práctica). Versiones finales hasta el 02/12/2026.
- Get_Teams_TimeCards_INI-PY: no es parte de la solución; solo se usó para validar en diciembre. Nunca tocarlo.
- Al terminar: avisar corto con las rutas exactas.
