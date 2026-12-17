# -*- coding: utf-8 -*-
"""
Genera la documentación de apoyo en 04_Documentacion a partir de los datos compilados:
  Referencias.md              todas las fuentes, por tipo, con capítulos y fecha de consulta
  Fotografias_Pendientes.md   fotos que debe tomar el laboratorio (nombre, capítulo, ángulo, seguridad)
  Inventario_de_Recursos.md   imágenes oficiales, vídeos, datos y archivos del paquete

Uso:  py "_herramientas/generar_documentacion.py"   (después de compilar.py)
"""
import json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / '02_Prototipo_Navegable' / 'data'
DOC = RAIZ / '04_Documentacion'


def J(n, d):
    try:
        return json.loads((DATA / n).read_text(encoding='utf-8'))
    except Exception:
        return d


def celda(s):
    return str('' if s is None else s).replace('|', '\\|').replace('\n', ' ').strip()


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    cfg = J('config.json', {})
    caps = {c['n']: c['titulo'] for c in J('chapters.json', [])}
    refs = J('references.json', [])
    fotos = J('photos.json', [])
    vids = J('videos.json', [])
    DOC.mkdir(exist_ok=True)
    cab = f"{cfg.get('titulo', 'Manual Formlabs Form 3+')} · versión {cfg.get('version', '1.0')} · {cfg.get('institucion', '')} · {cfg.get('division', '')}"

    # ---------------------------------------------------------------- Referencias
    tipos = [('manual', 'Manuales'), ('soporte', 'Artículos de soporte'), ('producto', 'Páginas de producto'), ('sds', 'Fichas de datos de seguridad (SDS)'),
             ('tds', 'Fichas técnicas (TDS)'), ('video', 'Vídeos'), ('tienda', 'Tienda y precios'), ('otro', 'Otras fuentes')]
    L = ['# Referencias técnicas', '', cab, '',
         f'Total: {len(refs)} fuentes. Cada una se abrió y respondió en la fecha de consulta indicada. '
         'La misma lista está en el capítulo 41 del manual (HTML y PDF).', '']
    for k, t in tipos:
        xs = [r for r in refs if (r.get('tipo') or 'otro') == k]
        if not xs:
            continue
        L += [f'## {t} ({len(xs)})', '', '| Título | Autor | Capítulos | Consulta | URL |', '|---|---|---|---|---|']
        for r in sorted(xs, key=lambda r: str(r.get('titulo', '')).lower()):
            L.append(f"| {celda(r.get('titulo'))} | {celda(r.get('autor'))} | {celda(', '.join(str(n) for n in r.get('caps') or []))} | {celda(r.get('fecha'))} | {celda(r.get('url'))} |")
        L.append('')
    (DOC / 'Referencias.md').write_text('\n'.join(L), encoding='utf-8')

    # ---------------------------------------------------------------- Fotografías pendientes
    pen = sorted([p for p in fotos if p.get('tipo') == 'pendiente'], key=lambda p: (int(p.get('cap') or 0), p.get('archivo', '')))
    L = ['# Fotografías que tomará el laboratorio', '', cab, '',
         f'Total: {len(pen)} fotografías. Guarde cada foto con el **nombre de archivo indicado** en',
         '`02_Prototipo_Navegable/assets/images/laboratorio/`. El manual interactivo la muestra automáticamente en lugar del',
         'espacio reservado, y el PDF la incluye al volver a ejecutar `generar_pdf.py`.', '',
         '## Recomendaciones generales', '',
         '- Equipo en reposo (sin impresión en curso), cubierta cerrada salvo que la foto requiera verla abierta.',
         '- Guantes de nitrilo y gafas de seguridad si hay resina o piezas sin curar a la vista.',
         '- No abra carcasas, no retire cubiertas ni acceda a la LPU para fotografiar: si el componente es interno, use la imagen oficial.',
         '- Fondo neutro, buena iluminación difusa, sin reflejos sobre la cubierta naranja; JPG de 1600 px o más de ancho.',
         '- No fotografíe pantallas o etiquetas con datos personales o de red (contraseñas, direcciones IP) visibles.', '',
         '| # | Archivo | Cap. | Componente y objetivo | Ángulo · distancia | Elementos visibles | Seguridad |', '|---|---|---|---|---|---|---|']
    for i, p in enumerate(pen, 1):
        L.append(f"| {i} | `{celda(p.get('archivo'))}` | {celda(p.get('cap'))} | **{celda(p.get('componente'))}**. {celda(p.get('objetivo'))} | "
                 f"{celda(p.get('angulo'))} · {celda(p.get('distancia'))} | {celda(p.get('elementos'))} | {celda(p.get('seguridad'))} |")
    L += ['', '## Lista de control', ''] + [f"- [ ] `{p.get('archivo')}` — cap. {p.get('cap')}: {p.get('descripcion') or p.get('componente')}" for p in pen]
    (DOC / 'Fotografias_Pendientes.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    # ---------------------------------------------------------------- Inventario de recursos
    ofi = [p for p in fotos if p.get('tipo') != 'pendiente']
    por_carpeta = {}
    for p in ofi:
        carpeta = '/'.join(str(p.get('archivo', '')).split('/')[1:-1]) or '(raíz)'
        por_carpeta.setdefault(carpeta, []).append(p)
    datos = [('materials.json', 'Materiales compatibles'), ('postprocessing.json', 'Lavado, secado y curado por material'), ('resin_tanks.json', 'Versiones y vida útil de tanques'),
             ('errors.json', 'Códigos de error y mensajes'), ('defects.json', 'Biblioteca de defectos'), ('diagnostics.json', 'Árboles de diagnóstico'),
             ('maintenance.json', 'Programa de mantenimiento'), ('accessories.json', 'Catálogo de accesorios'), ('kit.json', 'Kit del laboratorio'),
             ('components.json', 'Mapa de componentes'), ('videos.json', 'Biblioteca de vídeos'), ('glossary.json', 'Glosario'), ('references.json', 'Referencias'),
             ('photos.json', 'Registro de imágenes'), ('chapters.json', 'Capítulos (contenido HTML)')]

    def n(x):
        d = J(x, None)
        if isinstance(d, list):
            return len(d)
        if isinstance(d, dict):
            for k in ('actividades', 'arboles', 'componentes', 'lavado', 'versiones'):
                if k in d:
                    return len(d[k])
        return 0
    L = ['# Inventario de recursos', '', cab, '',
         '## Contenido', '',
         f'- Capítulos: {len(caps)}',
         f'- Imágenes oficiales registradas: {len(ofi)} · fotografías pendientes del laboratorio: {len(pen)}',
         f'- Vídeos: {len(vids)} · referencias: {len(refs)}', '',
         '## Datos estructurados (02_Prototipo_Navegable/data)', '', '| Archivo | Contenido | Elementos |', '|---|---|---|']
    L += [f'| `{a}` | {b} | {n(a)} |' for a, b in datos]
    L += ['', 'Los mismos datos se incluyen en `data/datos.js` para abrir el manual con doble clic (sin servidor).',
          'Se generan desde `_herramientas/fuente/` con `compilar.py`: no edite `data/` a mano.', '',
          '## Imágenes oficiales por carpeta (03_Recursos_Visuales)', '']
    for carpeta in sorted(por_carpeta):
        xs = sorted(por_carpeta[carpeta], key=lambda p: p['id'])
        L += [f'### {carpeta} ({len(xs)})', '', '| Id | Descripción | Modelo | Capítulos | Página de origen |', '|---|---|---|---|---|']
        L += [f"| `{x['id']}` | {celda(x.get('descripcion'))} | {celda(x.get('modelo'))} | {celda(', '.join(str(c) for c in x.get('caps') or []))} | {celda(x.get('pagina') or x.get('origen_url'))} |" for x in xs]
        L.append('')
    L += ['## Vídeos', '', '| Título | Canal | Duración | Capítulos | URL |', '|---|---|---|---|---|']
    L += [f"| {celda(v.get('t'))} | {celda(v.get('canal'))} | {celda(v.get('dur'))} | {celda(', '.join(str(c) for c in v.get('caps') or []))} | {celda(v.get('url'))} |" for v in vids]
    (DOC / 'Inventario_de_Recursos.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    # ---------------------------------------------------------------- Pendientes de confirmar
    import lxml.html as LH
    import re
    BLOQUES = {'li', 'p', 'td', 'dd', 'figcaption', 'div'}
    # Secciones que solo explican cómo se usan las marcas (1.1, 2.1, 41.1)
    EXPLICATIVAS = {'s1-1', 's2-1', 's41-1'}
    L = ['# Datos pendientes de confirmar', '', cab, '',
         'Lista generada desde las marcas «Pendiente de confirmar» de los capítulos. Compruebe cada dato en el equipo del laboratorio',
         '(pantalla, etiquetas, firmware) o con Formlabs; luego corrija el capítulo en `_herramientas/fuente/capitulos/`, quite la marca',
         'y vuelva a generar el manual. Marque aquí lo resuelto.', '']
    total = 0
    for c in sorted(J('chapters.json', []), key=lambda c: c['n']):
        raiz = LH.fragment_fromstring('<div>' + c['html'] + '</div>')
        items, vistos = [], set()
        for el in raiz.iter():
            cl = (el.get('class') or '').split()
            if not (('tag' in cl or 'callout' in cl) and 'verificar' in cl):
                continue
            # Un aviso «Pendiente de confirmar» se lista completo una sola vez
            caja = next((a for a in el.iterancestors() if {'callout', 'verificar'} <= set((a.get('class') or '').split())), None)
            b = caja if caja is not None else (el if 'callout' in cl else el.getparent())
            while b is not None and b.tag not in BLOQUES:
                b = b.getparent()
            if b is None:
                continue
            # Leyendas que explican las tres marcas (no son datos pendientes)
            marcas = {m for t in b.iter() for m in ('oficial', 'acp', 'verificar') if m in (t.get('class') or '').split() and 'tag' in (t.get('class') or '').split()}
            if marcas == {'oficial', 'acp', 'verificar'}:
                continue
            sec = next((a.get('id') for a in b.iterancestors() if a.tag == 'section' and a.get('id')), '')
            if sec in EXPLICATIVAS:
                continue
            txt = re.sub(r'\s+', ' ', b.text_content()).strip()
            txt = re.sub(r'^Pendiente de confirmar[:.]?\s*', '', txt)
            txt = txt[:1].upper() + txt[1:]
            if txt in vistos:
                continue
            vistos.add(txt)
            items.append((sec, txt[:400] + ('…' if len(txt) > 400 else '')))
        if items:
            L += [f"## Capítulo {c['n']}. {c['titulo']} ({len(items)})", '']
            L += [f"- [ ] {('[' + s[1:].replace('-', '.') + '] ') if s else ''}{t}" for s, t in items]
            L.append('')
            total += len(items)
    L.insert(4, f'Total: {total} puntos.')
    L.insert(5, '')
    (DOC / 'Pendientes_de_Confirmar.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'Referencias {len(refs)} · fotos pendientes {len(pen)} · imágenes oficiales {len(ofi)} · vídeos {len(vids)} · pendientes de confirmar {total}')


if __name__ == '__main__':
    main()
