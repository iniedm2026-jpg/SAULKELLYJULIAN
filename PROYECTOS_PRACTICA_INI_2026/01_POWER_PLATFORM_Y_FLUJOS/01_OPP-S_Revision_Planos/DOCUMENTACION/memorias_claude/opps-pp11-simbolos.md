---
name: opps-pp11-simbolos
description: "PP-11 OPP-S (24/11/2026): símbolos del editor administrables (lista OPPSsimbolos + pantalla scrSimbolos); códigos s|forma|letra|colorLetra|marca"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T16:24:03.459Z
---

Pedido 2026-11-24: una página para crear y editar los símbolos del editor, que admita tamaños de pocos px y que todos los usuarios OPPS puedan usar. Preparado sobre la app publicada 20261124T184641Z (ya incluye PP-10). El usuario lo publicó el 24/11 (20261124T221611Z). En esa versión btnSimbolosInicio sigue sin Visible: INI también lo ve. Los símbolos estándar llegaron en [[opps-pp12-simbolos-estandar]].

**Entrega**
- Carpeta: D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-11_24-11
  - scrSimbolos.pa.yaml (pantalla nueva)
  - scrEditorImagenFinal_2.pa.yaml
  - scrInicio.pa.yaml (botón btnSimbolosInicio, visible con varEsOPPS || varEsAdmin)
  - OPPSsimbolos.csv (ListSchema con los 8 símbolos de siempre)
- Orden de instalación: crear la lista desde el CSV en el sitio OPPS, agregarla como fuente de datos en Studio, pegar las pantallas y publicar.
- Ningún flujo cambia.
- La publicada 184641Z se respaldó en 06_Respaldo_24-11-2026\app\OPP-S.

**Diseño**
- Lista OPPSsimbolos: Title, Codigo, Forma, Color, Letra, ColorLetra, Orden (número) y Estado (Activo/Inactivo, texto).
- El editor arma colSimbolos (Cod, Nom, Col, Icono) en OnVisible a partir de la lista. Si la lista está vacía usa colSimBase, que son los 8 de siempre. Una fila sin Codigo recibe "s|forma|letra|color|sp<ID>".
- Los códigos nuevos tienen la forma "s|forma|letra|colorLetra|marca" y describen el dibujo, así que los archivos no dependen de la lista. scrSimbolos genera un código nuevo cuando cambian el nombre o el dibujo; lo ya colocado no cambia.
- Los 8 códigos antiguos siguen con sus ramas de dibujo intactas. Las 34 listas fijas aceptan además `StartsWith(x, "s|")`. El valor por omisión de los 4 Switch de dibujo usa simbolo_pfx.generico.
- Formas: cuadrado, círculo, triángulo, rombo, pentágono, hexágono, estrella y anillo. Las coordenadas llevan 1 decimal. El borde es proporcional, igual que bw. Giran en sldRot_3 el triángulo, el rombo, el pentágono, el hexágono y la estrella.
- En scrSimbolos, el botón «Cargar los 8 símbolos de siempre» aparece si la lista quedó sin filas.

**Generadores** (D:\ClaudeTemp\OPPS-final\pp11)
- generar.py, simbolo_pfx.py, pantalla_simbolos.py y csv_simbolos.py.
- Pruebas en pp11/prueba:
  - Corpus de 67 archivos: idéntico byte a byte entre la versión anterior y la nueva, también en ida y vuelta.
  - Archivo sintético de 64 formas: se reabre idéntico.
  - Vistas previas en sint/*.png.
- pfx_bind ahora modela OPPSsimbolos y las variables gblSim*, y pasa ThisItem a TemplateFill. Su respaldo es Program.cs.antes_pp11.

**Primer intento de pegado (24/11 tarde)**
- scrInicio se pegó bien.
- scrSimbolos dio el error PA1011 "Variant is required" en ctnFormSim. Se corrigió: todo GroupContainer y Gallery debe llevar Variant.
- El editor (762 mil caracteres) dio PA1001 YamlInvalidSyntax "Exception during deserialization". No se pudo reproducir: lo aceptan PyYAML, YamlDotNet y el PaYaml oficial de pac.
  - Arnés del lector oficial: D:\ClaudeTemp\OPPS-final\payaml48\run\payaml48.exe <yaml...>. Es net48 y corre dentro de una copia de pac/tools.
  - Sospecha: el tamaño. Los editores pegados con éxito tenían 682 y 690 mil caracteres. La publicada (720 mil) es la primera con Container12, que el usuario agregó en Studio.
- Se reemplazó el dibujo por una plantilla compacta (pp11/generico.pfx, polígonos por vértices). El editor quedó en 739 mil caracteres y pasa todas las pruebas.

**Why:** pedido explícito del usuario. Los archivos ya editados deben seguir viéndose igual.
**How to apply:** si se toca el editor, partir de la versión publicada y conservar los códigos antiguos. Ver [[opps-entrega-final]], [[opps-forma-de-trabajo]] y [[opps-pp10]]. Las capturas del manual ([[opps-manual-usuario]]) quedarán sin la pantalla Símbolos.
