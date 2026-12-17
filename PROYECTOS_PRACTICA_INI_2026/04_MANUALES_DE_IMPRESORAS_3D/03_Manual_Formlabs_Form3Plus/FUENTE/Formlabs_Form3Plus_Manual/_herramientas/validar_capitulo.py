# -*- coding: utf-8 -*-
"""Valida uno o varios capítulos sin escribir nada (seguro de ejecutar en paralelo).

Uso:  py _herramientas/validar_capitulo.py 5 6 24
      py _herramientas/validar_capitulo.py --datos glosario.json     (valida que un JSON de datos sea legible)

Comprueba: metadatos, formato de secciones, imágenes registradas (o archivo presente en
03_Recursos_Visuales con el mismo nombre, pendiente de registrar), enlaces internos, ids
duplicados con otros capítulos, módulos conocidos, <h1>/<script> y frases a revisar.
"""
import json, re, sys, html
from pathlib import Path

R = Path(__file__).resolve().parent.parent
F = R / '_herramientas' / 'fuente'
MODULOS = {'visor-componentes', 'simulador-lfs', 'selector-resinas', 'asistente-posprocesado', 'matriz-materiales', 'diagnostico',
           'codigos-error', 'galeria-defectos', 'calendario-mantenimiento', 'registro-mantenimiento', 'control-tanques', 'control-cartuchos',
           'control-solventes', 'catalogo-accesorios', 'kit-laboratorio', 'calculadora-costos', 'biblioteca-videos', 'glosario', 'referencias',
           'tabla-lavado', 'tabla-curado', 'tabla-vida-tanques', 'tabla-mantenimiento'}
REVISAR = [(r'Form\s*4', 'menciona Form 4: confirme que no se presenta como Form 3+'),
           (r'desag[üu]e', 'menciona desagüe: confirme que no se recomienda verter'),
           (r'desactiv\w*\s+(el\s+|los\s+)?(sensor|interbloqueo|enclavamiento)', 'menciona desactivar sensores o interbloqueos'),
           (r'puente(ar|e)\b|bypass', 'menciona puentear o bypass')]


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    args = sys.argv[1:]
    if args and args[0] == '--datos':
        for a in args[1:]:
            p = F / 'datos' / a
            try:
                d = json.loads(p.read_text(encoding='utf-8-sig'))
                print(f'OK {a}: JSON válido ({len(d) if hasattr(d, "__len__") else "?"} elementos de primer nivel)')
            except Exception as e:
                print(f'ERROR {a}: {e}')
        return
    objetivo = {int(a) for a in args if a.isdigit()}
    fotos = set()
    for f in (F / 'datos').glob('fotos_*.json'):
        try:
            for p in json.loads(f.read_text(encoding='utf-8-sig')):
                if isinstance(p, dict) and p.get('id'):
                    fotos.add(p['id'])
        except Exception as e:
            print(f'AVISO: {f.name} no se pudo leer ({e})')
    stems = {p.stem for p in (R / '03_Recursos_Visuales').rglob('*') if p.is_file()}
    caps, anclas = {}, {}
    for f in sorted((F / 'capitulos').glob('cap[0-9][0-9].html')):
        t = f.read_text(encoding='utf-8-sig')
        n = int(f.stem[3:])
        caps[n] = t
        for a in re.findall(r'\bid="([^"]+)"', t):
            anclas.setdefault(a, set()).add(n)
    errores = avisos = 0
    for n in sorted(objetivo):
        t = caps.get(n)
        print(f'\n== cap{n:02d} ==')
        if t is None:
            print('ERROR: no existe el archivo'); errores += 1; continue
        m = re.match(r'\s*<!--\s*meta\s*(\{.*?\})\s*-->', t, re.S)
        if not m:
            print('ERROR: falta <!--meta {...}--> en la primera línea'); errores += 1
        else:
            try:
                meta = json.loads(m.group(1))
                if meta.get('n') != n:
                    print(f'ERROR: meta.n={meta.get("n")} no coincide con el archivo'); errores += 1
            except Exception as e:
                print(f'ERROR: metadatos no válidos: {e}'); errores += 1
        secs = re.findall(r'<section[^>]*\bid="(s\d+-\d+)"[^>]*>\s*<h2[^>]*>(.*?)</h2>', t, re.S)
        for sid, h2 in secs:
            if not sid.startswith(f's{n}-'):
                print(f'ERROR: sección {sid} no sigue s{n}-M'); errores += 1
            num = re.sub(r'<[^>]+>', '', h2).strip().split(' ')[0]
            if num != sid[1:].replace('-', '.'):
                print(f'AVISO: el título «{num}…» no coincide con el id {sid}'); avisos += 1
        for a, ns in anclas.items():
            if n in ns and len(ns) > 1:
                print(f'ERROR: id «{a}» duplicado en capítulos {sorted(ns)}'); errores += 1
        for i in sorted(set(re.findall(r'data-img="([^"]+)"', t))):
            if i not in fotos:
                if i in stems:
                    print(f'nota: imagen «{i}» existe como archivo, pendiente de registrar en fotos_*.json (la registra el bloque de imágenes)')
                else:
                    print(f'ERROR: imagen «{i}» no registrada y sin archivo'); errores += 1
        for h in re.findall(r'href="#([^"]+)"', t):
            if h.startswith('/'):
                continue
            mm = re.match(r'cap-(\d+)$', h)
            if mm:
                if not (1 <= int(mm.group(1)) <= 41):
                    print(f'ERROR: capítulo inexistente #{h}'); errores += 1
            elif h not in anclas:
                print(f'ERROR: enlace interno roto #{h}'); errores += 1
        for mod in re.findall(r'data-mod="([^"]+)"', t):
            if mod not in MODULOS:
                print(f'ERROR: módulo desconocido «{mod}»'); errores += 1
        if re.search(r'<h1\b', t):
            print('ERROR: contiene <h1>'); errores += 1
        if re.search(r'<script\b', t, re.I):
            print('ERROR: contiene <script>'); errores += 1
        plano = html.unescape(re.sub(r'<[^>]+>', ' ', t))
        for pat, msg in REVISAR:
            if re.search(pat, plano, re.I):
                print(f'REVISAR: {msg}')
        # etiquetas sin cerrar (comprobación básica)
        for tag in ('section', 'div', 'ul', 'ol', 'table', 'figure', 'p', 'li', 'dl'):
            a, c = len(re.findall(rf'<{tag}\b', t)), len(re.findall(rf'</{tag}>', t))
            if a != c:
                print(f'ERROR: <{tag}> abiertas {a} / cerradas {c}'); errores += 1
        print(f'secciones {len(secs)} · procedimientos {len(re.findall(r"class=\"proc\"", t))} · '
              f'listas {len(re.findall(r"class=\"checklist\"", t))} · palabras {len(plano.split())}')
    print(f'\nTotal: {errores} errores, {avisos} avisos')


if __name__ == '__main__':
    main()
