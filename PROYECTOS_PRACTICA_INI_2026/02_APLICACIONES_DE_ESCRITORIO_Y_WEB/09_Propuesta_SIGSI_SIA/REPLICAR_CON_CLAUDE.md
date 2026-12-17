# Replicar o continuar con Claude: propuesta SIGSI del SIA

## Contexto mínimo
Kelly Reyes preparó la **propuesta funcional y visual del SIGSI**, el Sistema Integrado de Gestión de Servicios de Ingeniería. Es un PDF (v0.1, 01/10/2026, 145 páginas) que describe un sistema único: cada solicitud de servicio de ingeniería conserva un solo número (SOL-XXXXXX) durante todo su ciclo de vida.

La carpeta solo tiene el PDF. El `.docx` fuente y el prototipo navegable que muestran sus capturas no están en el PC.

## Requisitos del equipo
- Para leer o extraer páginas del PDF: PyMuPDF, ya instalado (`py -I`).
- Para construir un prototipo: Edge o Chrome. Si se hace con Power Apps, el entorno de Power Platform de la división.
- El disco C: está casi lleno: trabaje en `D:\ClaudeTemp\SIGSI`.

## Pasos para reconstruir, ejecutar y probar
1. Extraiga el texto del PDF con PyMuPDF a `D:\ClaudeTemp\SIGSI\sigsi.txt`. Así Claude puede leer los requisitos, los estados, los roles y la matriz de permisos sin abrir 145 páginas.
2. Las pantallas del prototipo (páginas 58 a 122) son imágenes: extráigalas con `page.get_images()` si necesita reproducirlas.
3. Para cambiar el documento hay que rehacerlo en Word, porque el `.docx` no está, o pedírselo a Kelly.

## Prompt sugerido
```text
Lee README.md de 02_APLICACIONES_DE_ESCRITORIO_Y_WEB\09_Propuesta_SIGSI_SIA y el texto del PDF
«01_Propuesta_Funcional_Visual SIA.pdf» (SIGSI v0.1, propuesta de Kelly Reyes, práctica INI 2026).
Trabaja en D:\ClaudeTemp\SIGSI. No uses datos reales del personal ni de solicitudes: solo datos ficticios.
Necesito: <p. ej. un prototipo HTML navegable de las pantallas por rol / el modelo de datos en listas de
SharePoint / un resumen ejecutivo de 2 páginas / las historias de usuario en Excel>.
Respeta el flujo de estados y la matriz de permisos del documento. Indica qué partes del PDF usaste y qué probaste.
```

## Decisiones de diseño y lecciones aprendidas
No hay notas de la autora sobre sus decisiones. Esto es lo que se ve en el documento:
- **La solicitud es la entidad central.** Su número no cambia al aprobarse ni al convertirse en trabajo. SAA/MAXIMO y SIA quedan solo como antecedentes.
- **Pantallas por rol:** cliente, ingeniero, supervisor o gerente, administrador y dirección, con indicadores y bandejas propias.
- **Trazabilidad:** historial, auditoría y registro de horas ligados a cada solicitud.
- El documento marca su contenido como hecho con apoyo de IA (TD-NCI-013, num. 5.2) y deja la autoría por confirmar.

## Cómo verificar que quedó bien
- El PDF abre con sus 145 páginas y el índice de las páginas 2 a 4 coincide con las secciones.
- Si se construye un prototipo, cada pantalla de las páginas 58 a 122 tiene su equivalente y los permisos coinciden con la matriz del documento.
