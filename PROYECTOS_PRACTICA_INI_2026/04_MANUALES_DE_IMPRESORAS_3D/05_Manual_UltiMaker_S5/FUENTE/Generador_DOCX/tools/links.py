"""Extract every external hyperlink from a .docx and check that it opens.
Usage: py -I links.py file.docx out.tsv"""
import sys, zipfile, re, urllib.request, urllib.error, ssl, concurrent.futures as cf

doc, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(doc)
rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
urls = sorted(set(re.findall(r'Target="(https?://[^"]+)"\s+TargetMode="External"', rels)
                  + re.findall(r'TargetMode="External"[^>]*Target="(https?://[^"]+)"', rels)))
urls = [u.replace('&amp;', '&') for u in urls]
print('urls', len(urls))
ctx = ssl.create_default_context()

def check(u):
    for method in ('HEAD', 'GET'):
        try:
            req = urllib.request.Request(u, method=method)
            with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
                return u, r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == 'HEAD' and e.code in (403, 405, 400, 404, 429, 501):
                continue
            return u, e.code, ''
        except Exception as e:
            if method == 'HEAD':
                continue
            return u, 'ERR ' + type(e).__name__ + ' ' + str(e)[:80], ''
    return u, 'ERR', ''

with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(check, urls))
with open(out, 'w', encoding='utf-8') as f:
    for u, st, fin in res:
        f.write(f'{st}\t{u}\t{fin}\n')
bad = [r for r in res if r[1] != 200]
print('ok', len(res) - len(bad), 'not ok', len(bad))
for u, st, fin in bad:
    print(st, u)
