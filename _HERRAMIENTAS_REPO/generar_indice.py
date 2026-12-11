"""Genera la tabla de proyectos del README.md raíz a partir del README de cada proyecto.

Toma de cada proyecto: el primer párrafo de «Qué es», si tiene MANUAL y su tamaño. Reemplaza el bloque entre las
marcas <!-- indice --> y <!-- /indice --> del README raíz.
Uso: py -I generar_indice.py
"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MADRE = os.path.join(RAIZ, 'PROYECTOS_PRACTICA_INI_2026')
NOMBRES = {
    '01_POWER_PLATFORM_Y_FLUJOS': 'Power Platform y flujos',
    '02_APLICACIONES_DE_ESCRITORIO_Y_WEB': 'Aplicaciones de escritorio y web',
    '03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL': 'Simuladores 3D y realidad virtual',
    '04_MANUALES_DE_IMPRESORAS_3D': 'Manuales de impresoras 3D',
    '05_MODELOS_3D_PARA_IMPRESION': 'Modelos 3D para impresión',
    '06_DASHBOARDS_POWER_BI': 'Dashboards de Power BI',
    '07_REDES_Y_HARDWARE': 'Redes y hardware',
    '08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS': 'Documentación, presentaciones y videos',
}


def tam(p):
    t = 0
    for d, _, fs in os.walk('\\\\?\\' + p):          # prefijo de Windows para rutas de más de 260 caracteres
        for f in fs:
            try: t += os.path.getsize(os.path.join(d, f))
            except OSError: pass
    return t


def resumen(readme):
    try: txt = open(readme, encoding='utf-8').read()
    except OSError: return '(sin README)'
    m = re.search(r'^#+\s*Qu[ée] es[^\n]*\n+(.+?)(?:\n\s*\n|\n#)', txt, re.S | re.M)
    if not m:                                   # primer párrafo después del título
        m = re.search(r'^#\s[^\n]*\n+(.+?)(?:\n\s*\n|\n#)', txt, re.S | re.M)
    s = re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
    s = re.sub(r'^[-*]\s+', '', s)
    s = s.replace('|', '/')
    return (s[:230].rsplit(' ', 1)[0] + '…') if len(s) > 230 else s


def main():
    filas, total, n = [], 0, 0
    for cat in sorted(os.listdir(MADRE)):
        pc = os.path.join(MADRE, cat)
        if not os.path.isdir(pc): continue
        filas.append(f'\n### {cat[:2]} · {NOMBRES.get(cat, cat)}\n')
        filas.append('| Proyecto | Qué es | Manual | Tamaño |')
        filas.append('|---|---|:---:|---:|')
        for pr in sorted(os.listdir(pc)):
            pp = os.path.join(pc, pr)
            if not os.path.isdir(pp): continue
            t = tam(pp); total += t; n += 1
            ruta = f'PROYECTOS_PRACTICA_INI_2026/{cat}/{pr}'.replace(' ', '%20')
            man = 'Sí' if os.path.isdir(os.path.join(pp, 'MANUAL')) else '—'
            filas.append(f'| [{pr}]({ruta}/README.md) | {resumen(os.path.join(pp, "README.md"))} | {man} | {t / 1048576:,.0f} MB |')
    bloque = '<!-- indice -->\n' + f'**{n} proyectos** · {total / 1073741824:,.1f} GB en la copia local completa.\n' + '\n'.join(filas) + '\n<!-- /indice -->'
    rd = os.path.join(RAIZ, 'README.md')
    base = open(rd, encoding='utf-8').read()
    base = re.sub(r'<!-- indice -->.*?<!-- /indice -->', lambda _: bloque, base, flags=re.S)
    open(rd, 'w', encoding='utf-8', newline='\n').write(base)
    print(f'Índice actualizado: {n} proyectos, {total / 1073741824:.2f} GB')


if __name__ == '__main__':
    main()
