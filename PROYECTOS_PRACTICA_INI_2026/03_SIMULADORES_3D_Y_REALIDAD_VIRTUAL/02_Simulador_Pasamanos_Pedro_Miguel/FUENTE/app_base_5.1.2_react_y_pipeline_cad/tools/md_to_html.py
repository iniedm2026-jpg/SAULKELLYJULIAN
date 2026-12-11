# -*- coding: utf-8 -*-
"""md_to_html.py - convierte GUIA_DE_USO.md en 06_web/public/guia.html (pagina autonoma, sin recursos externos)."""
import os
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '09_delivery', 'GUIA_DE_USO.md')
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, '06_web', 'public', 'guia.html')

CSS = """
:root{--bg:#f6f8fa;--fg:#1d2733;--mut:#5b6b7b;--line:#d5dde5;--acc:#b86e00;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#10171e;--fg:#e6edf3;--mut:#9fb0c1;--line:#2c3b4a;--acc:#ffb020;--card:#17212b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 'Segoe UI',system-ui,sans-serif}
main{max-width:960px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:26px;margin:0 0 12px}h2{font-size:19px;margin:30px 0 8px;color:var(--acc);border-bottom:1px solid var(--line);padding-bottom:4px}
table{border-collapse:collapse;width:100%;margin:8px 0;background:var(--card)}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:rgba(127,127,127,.08)}code{background:rgba(127,127,127,.15);padding:1px 5px;border-radius:4px;font-size:13px}
blockquote{margin:10px 0;padding:8px 14px;border-left:4px solid var(--acc);background:var(--card);color:var(--mut)}
a{color:var(--acc)}
"""


def main():
    md = open(src, encoding='utf-8').read()
    body = markdown.markdown(md, extensions=['tables', 'fenced_code'])
    html = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1"><title>Guía de uso</title><style>%s</style></head>'
            '<body><main>%s</main></body></html>' % (CSS, body))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print('guia.html', len(html), 'bytes')


if __name__ == '__main__':
    main()
