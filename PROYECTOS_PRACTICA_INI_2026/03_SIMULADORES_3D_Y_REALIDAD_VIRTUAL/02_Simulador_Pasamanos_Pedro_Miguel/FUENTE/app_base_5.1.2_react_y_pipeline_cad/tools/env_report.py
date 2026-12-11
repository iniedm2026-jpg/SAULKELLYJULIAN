# -*- coding: utf-8 -*-
"""env_report.py - FASE 1: inspeccion del entorno -> 08_logs/environment_report.json"""
import glob
import json
import os
import platform
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=isinstance(cmd, str))
        return (p.stdout or p.stderr).strip().splitlines()[0] if (p.stdout or p.stderr) else ''
    except Exception as e:  # herramienta ausente
        return None


def reg_query(key):
    try:
        import winreg
        root, sub = key.split('\\', 1)
        h = getattr(winreg, root)
        with winreg.OpenKey(h, sub) as k:
            return winreg.QueryValue(k, None)
    except Exception:
        return None


def main():
    rep = {'os': {'system': platform.system(), 'release': platform.release(), 'version': platform.version(),
                  'machine': platform.machine()}}
    # Autodesk Inventor
    inv_dirs = glob.glob(r'C:\Program Files\Autodesk\Inventor*')
    clsid = reg_query(r'HKEY_CLASSES_ROOT\Inventor.Application\CLSID')
    com = {'progid_registered': bool(clsid), 'dispatch_ok': False, 'error': None, 'version': None}
    try:
        import win32com.client  # noqa: F401
        com['pywin32'] = True
        if clsid:
            app = win32com.client.Dispatch('Inventor.Application')
            com['dispatch_ok'] = True
            com['version'] = str(app.SoftwareVersion.DisplayVersion)
    except ImportError:
        com['pywin32'] = False
        com['error'] = 'pywin32 no instalado'
    except Exception as e:
        com['error'] = str(e)[:200]
    rep['autodesk_inventor'] = {'installed': bool(inv_dirs) or bool(clsid), 'install_dirs': inv_dirs, 'com': com,
                                'note': 'Sin Inventor: se usa lectura directa de los contenedores OLE (UFRxDoc, segmentos RSe, cache OGS).'}
    other = [os.path.basename(p) for p in glob.glob(r'C:\Program Files\Autodesk\*')]
    rep['autodesk_other'] = other
    # Blender
    bl = sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe'))
    rep['blender'] = {'paths': bl, 'version': run([bl[-1], '--version']) if bl else None}
    # Python / Node / npm / Git / PowerShell
    rep['python'] = {'executable': sys.executable, 'version': sys.version.split()[0]}
    rep['node'] = {'path': shutil.which('node'), 'version': run('node -v')}
    rep['npm'] = {'path': shutil.which('npm'), 'version': run('npm -v')}
    rep['git'] = {'path': shutil.which('git'), 'version': run('git --version')}
    rep['powershell'] = {'path': shutil.which('powershell'), 'version': run(['powershell', '-NoProfile', '-Command', '$PSVersionTable.PSVersion.ToString()'])}
    fc = glob.glob(os.path.join(ROOT, 'tools', 'FreeCAD*', 'bin', 'freecadcmd.exe'))
    rep['freecad'] = {'paths': fc, 'note': 'FreeCAD portable descargado en tools/ (InventorLoader); no requerido por el pipeline final.'}
    rep['admin'] = run(['powershell', '-NoProfile', '-Command',
                        '([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)'])
    rep['disk_free_gb'] = {d: round(shutil.disk_usage(d).free / 1e9, 1) for d in ('C:\\', 'D:\\') if os.path.exists(d)}
    rep['network_notes'] = ('Proxy con inspeccion TLS: git usa schannel; npm/node usan NODE_OPTIONS=--use-system-ca; '
                            'descargas con curl.exe de Windows.')
    out = os.path.join(ROOT, '08_logs', 'environment_report.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
