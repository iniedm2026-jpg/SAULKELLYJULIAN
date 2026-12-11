# -*- coding: utf-8 -*-
"""Incorpora al manual el paquete oficial de macros «V3-V4 IDEX Macros» de Modix como archivos descargables.

- Lee el ZIP original (no lo modifica), descarta desktop.ini y los archivos EXCLUIDOS (ver motivo abajo).
- Copia cada macro, sin cambios, a 02_Manual_Interactivo/descargas/modix-v3-v4-idex-macros/<carpeta original>/.
- Crea el ZIP «Modix_V3-V4_IDEX_Macros_ACP.zip» con las mismas macros y un LEEME.txt.
- Genera data/descargas.js (MDX.descargas): ficha de cada archivo con descripción, nivel, tamaño, SHA-256 y contenido
  (para verlo en el manual sin abrir el archivo).

Uso:  py -I construir_descargas.py --fuente "<ruta>/V3-V4 IDEX Macros.zip"
"""
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
APP = os.path.normpath(os.path.join(AQUI, '..', '02_Manual_Interactivo'))
CARPETA = 'descargas/modix-v3-v4-idex-macros'
ZIP_NOMBRE = 'descargas/Modix_V3-V4_IDEX_Macros_ACP.zip'
PAQUETE = 'V3-V4 IDEX Macros (Modix)'

# Excluidos: contienen o activan la red inalámbrica propia de la impresora con nombre, contraseña y dirección IP
# predeterminados de Modix. El manual no publica credenciales ni direcciones y no promueve crear redes no autorizadas.
EXCLUIDOS = {
    'Network/04_Create Access Point network': 'Contiene el nombre de red, la contraseña y la dirección IP predeterminados del punto de acceso.',
    'Network/05_Network Mode Toggle': 'Cambia el arranque de la impresora a modo punto de acceso (red inalámbrica propia).',
}

GRUPOS = {'': 'Pantalla principal', 'General Macros': 'General Macros', 'Calibration Macros': 'Calibration Macros',
          'Comissioning': 'Comissioning (puesta en marcha)', 'Heaters PID Autotune macros': 'Heaters PID Autotune macros', 'Network': 'Network'}

# (descripción, nivel, riesgo)
FICHAS = {
    '01_Enclosure LED Toggle': ('Enciende o apaga la iluminación del cerramiento.', 'OPERADOR', 'bajo'),
    '02_Hotend LED Toggle': ('Enciende o apaga la luz LED de los cabezales.', 'OPERADOR', 'bajo'),
    '03_Filament Change': ('Cambio de filamento guiado: calienta, retrae 100 mm, pide cargar el nuevo filamento y extruye para purgar.', 'OPERADOR', 'medio'),
    '04_Move head to the front': ('Estaciona el cabezal adelante a la izquierda para inspeccionarlo o limpiarlo.', 'OPERADOR', 'medio'),
    '05_Preheat Hotends': ('Precalienta los cabezales a 200 °C (T0, y T1 si la máquina es IDEX).', 'OPERADOR', 'medio'),
    'General Macros/Allow cold extrusion': ('Permite extruir con el cabezal frío (M302 P1). Solo para pruebas y mantenimiento; se anula al reiniciar.', 'TECNICO', 'alto'),
    'General Macros/Allow unhomed moves (!)': ('Quita la protección de movimientos sin referencia y de límites (M564 H0 S0). Peligro de choque; para volver: reiniciar o M564 H1 S1.', 'TECNICO', 'alto'),
    'General Macros/BLTouch self-test': ('Despliega y retrae el pin del BLTouch diez veces para comprobar que funciona.', 'OPERADOR', 'bajo'),
    'General Macros/Enable Continuous Filament Change': ('Activa o desactiva el cambio continuo de filamento (variable global de Modix).', 'OPERADOR', 'bajo'),
    'General Macros/Move bed down by 50mm': ('Baja la cama 50 mm.', 'OPERADOR', 'medio'),
    'General Macros/Power out recovery': ('Reanuda una impresión tras un corte de energía (calienta a 200 °C y ejecuta M916).', 'OPERADOR', 'medio'),
    "General Macros/Print's status report": ('Muestra un informe de estado de la impresión (M36, M27) en Duet Web Control.', 'OPERADOR', 'bajo'),
    'General Macros/Toggle filament sensing': ('Activa la detección de atascos de los sensores de filamento (M591) y reinicia el contador de cambios.', 'OPERADOR', 'bajo'),
    'General Macros/Verify firmware version': ('Muestra la versión del firmware instalado.', 'OPERADOR', 'bajo'),
    'General Macros/WiFi reset': ('Reinicia el módulo WiFi si la interfaz web deja de responder; ofrece además un restablecimiento del firmware WiFi.', 'TECNICO', 'medio'),
    'Calibration Macros/01_Z-Offset Calibration': ('Calibración manual del Z offset del cabezal principal con hoja de papel; guarda el valor en config_probe.g.', 'TECNICO', 'medio'),
    'Calibration Macros/02_Primary Auto-Z': ('Z offset automático del cabezal principal con el «puck» (herramienta de offset); guarda en config_probe.g.', 'TECNICO', 'medio'),
    'Calibration Macros/03_Tilt calibration': ('Corrección de inclinación de la cama con los motores Z (G32).', 'OPERADOR', 'medio'),
    'Calibration Macros/04_Bed Compensation': ('Mapa de compensación de la cama (G29).', 'OPERADOR', 'medio'),
    'Calibration Macros/05_Z-offset Secondary Calibration': ('Calibración manual del Z offset del cabezal secundario (T1); guarda en config_probe_secondary.g.', 'TECNICO', 'medio'),
    'Calibration Macros/06_IDEX Dual Auto-Z': ('Z offset automático de ambos cabezales con el «puck»; guarda en config_probe.g y config_probe_secondary.g.', 'TECNICO', 'medio'),
    'Calibration Macros/07_IDEX X Calibration': ('Imprime el patrón de calibración X entre cabezales y explica cómo corregir config_probe_X.', 'TECNICO', 'medio'),
    'Calibration Macros/08_IDEX Y Calibration': ('Imprime el patrón de calibración Y (eje U) entre cabezales y explica cómo corregir config_probe_U.', 'TECNICO', 'medio'),
    'Comissioning/01_initialization macro': ('Puesta en marcha guiada: verifica versión, cabezal y placas según la configuración, altura de la cama, direcciones de los ejes, BLTouch y posición sobre la cama.', 'TECNICO', 'alto'),
    'Comissioning/02_Probe Calibration': ('Ajuste mecánico de la altura del BLTouch con el calibrador (aflojar y apretar el soporte).', 'TECNICO', 'alto'),
    'Comissioning/03_Primary Hotend test': ('Prueba del cabezal principal: ventilador de capa, calentamiento a 210 °C, ventilador del disipador y extrusión.', 'TECNICO', 'medio'),
    'Comissioning/04_Secondary Hotend test': ('Prueba equivalente del cabezal secundario (T1).', 'TECNICO', 'medio'),
    'Heaters PID Autotune macros/01_PID E0 220c': ('Ajuste PID automático del calentador de E0 a 220 °C; guarda el resultado.', 'TECNICO', 'alto'),
    'Heaters PID Autotune macros/02_PID E0 240c': ('Ajuste PID automático de E0 a 240 °C.', 'TECNICO', 'alto'),
    'Heaters PID Autotune macros/03_PID E0 270c': ('Ajuste PID automático de E0 a 270 °C.', 'TECNICO', 'alto'),
    'Heaters PID Autotune macros/04_PID E1 220c': ('Ajuste PID automático del calentador de E1 a 220 °C.', 'TECNICO', 'alto'),
    'Heaters PID Autotune macros/05_PID E1 240c': ('Ajuste PID automático de E1 a 240 °C.', 'TECNICO', 'alto'),
    'Heaters PID Autotune macros/06_PID E1 270c': ('Ajuste PID automático de E1 a 270 °C.', 'TECNICO', 'alto'),
    'Network/01_Disable WiFi': ('Pone el módulo WiFi en reposo y luego lo desactiva por completo.', 'TECNICO', 'medio'),
    'Network/02_Enable WiFi': ('Reactiva el módulo WiFi en el modo configurado.', 'TECNICO', 'medio'),
    'Network/03_WiFi reset': ('Igual que «WiFi reset» de General Macros.', 'TECNICO', 'medio'),
}
PROHIBIDO = re.compile(r'M587|M589|\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b|password|ssid', re.I)


def main():
    fuente = sys.argv[sys.argv.index('--fuente') + 1]
    destino = os.path.join(APP, *CARPETA.split('/'))
    if os.path.isdir(destino):
        shutil.rmtree(destino)
    datos = open(fuente, 'rb').read()
    fichas, sin_ficha = [], []
    with zipfile.ZipFile(fuente) as z:
        for info in z.infolist():
            n = info.filename
            if n.startswith('/') or '..' in n.split('/') or ':' in n:
                raise SystemExit('Ruta no segura en el ZIP: ' + n)
            if n.endswith('/') or n.lower().endswith('desktop.ini') or n in EXCLUIDOS:
                continue
            contenido = z.read(info)
            texto = contenido.decode('utf-8', errors='replace')
            if PROHIBIDO.search(texto):
                raise SystemExit('Contenido sensible en %s: %s' % (n, PROHIBIDO.search(texto).group(0)))
            ruta = os.path.join(destino, *n.split('/'))
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            open(ruta, 'wb').write(contenido)
            carpeta = n.rsplit('/', 1)[0] if '/' in n else ''
            desc, aut, riesgo = FICHAS.get(n, ('', 'TECNICO', 'medio'))
            if n not in FICHAS:
                sin_ficha.append(n)
            ver = re.search(r'Generated by Modix - Version ([\w.]+(?: Macro \w)?)', texto)
            fichas.append({'id': re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-'), 'g': GRUPOS.get(carpeta, carpeta), 'n': n.rsplit('/', 1)[-1],
                           'f': CARPETA + '/' + n, 'b': len(contenido), 'sha': hashlib.sha256(contenido).hexdigest(),
                           'fecha': '%04d-%02d-%02d' % info.date_time[:3], 'ver': ver.group(1) if ver else '',
                           'd': desc, 'aut': aut, 'r': riesgo, 'txt': texto.replace('\r\n', '\n')})
    orden = list(GRUPOS.values())
    fichas.sort(key=lambda x: (orden.index(x['g']) if x['g'] in orden else 99, x['n'].lower()))
    # ZIP para descargar todo de una vez
    leeme = ('Macros de Modix para BIG-Meter V3-V4 IDEX (paquete «V3-V4 IDEX Macros» del centro de soporte de Modix).\r\n'
             'Copia sin cambios de %d archivos, preparada para el manual interactivo de la División de Ingeniería (ACP).\r\n\r\n'
             'NO INSTALAR sin el técnico autorizado: respalde antes la carpeta /macros (DWC > Files > Macros > Download as ZIP) y\r\n'
             'compare con las macros ya instaladas. Varias macros usan variables globales (global.idex, global.printheads, ...)\r\n'
             'definidas por los archivos de configuración de Modix de la misma versión; deben coincidir con la configuración instalada.\r\n\r\n'
             'Archivos del paquete original que NO se incluyen:\r\n' % len(fichas)
             + ''.join('  - %s: %s\r\n' % (k, v) for k, v in EXCLUIDOS.items())
             + '\r\n© Modix Modular Technologies Ltd. Uso interno de capacitación y mantenimiento; no redistribuir públicamente sin autorización de Modix.\r\n')
    zpath = os.path.join(APP, *ZIP_NOMBRE.split('/'))
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as zo:
        for f in fichas:
            zo.write(os.path.join(APP, *f['f'].split('/')), 'V3-V4 IDEX Macros/' + f['f'][len(CARPETA) + 1:])
        zo.writestr('V3-V4 IDEX Macros/LEEME.txt', leeme)
    zbytes = open(zpath, 'rb').read()
    meta = {'paquete': PAQUETE, 'zip': ZIP_NOMBRE, 'zipBytes': len(zbytes), 'zipSha': hashlib.sha256(zbytes).hexdigest(),
            'origenSha': hashlib.sha256(datos).hexdigest(), 'excluidos': [{'n': k, 'motivo': v} for k, v in EXCLUIDOS.items()]}
    js = ('/* Generado por _herramientas/construir_descargas.py — no editar a mano. */\n'
          'MDX.descargasMeta = ' + json.dumps(meta, ensure_ascii=False) + ';\n'
          'MDX.descargas = ' + json.dumps(fichas, ensure_ascii=False, indent=0) + ';\n')
    open(os.path.join(APP, 'data', 'descargas.js'), 'w', encoding='utf-8').write(js)
    print('Macros copiadas: %d | excluidas: %d | ZIP: %.1f KB | sin ficha: %s' % (len(fichas), len(EXCLUIDOS), len(zbytes) / 1024, sin_ficha or 'ninguna'))


if __name__ == '__main__':
    main()
