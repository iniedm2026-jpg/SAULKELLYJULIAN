import json, sys, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
ids = sys.argv[1:]
for v in ids:
    if v.startswith('PL'):
        url = 'https://www.youtube.com/playlist?list=' + v
    else:
        url = 'https://www.youtube.com/watch?v=' + v
    q = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote(url, safe='')
    try:
        with urllib.request.urlopen(q, timeout=20) as r:
            j = json.load(r)
        print(v, '|', j.get('title'), '|', j.get('author_name'), '|', j.get('author_url'))
    except Exception as e:
        print(v, '| ERROR', e)
