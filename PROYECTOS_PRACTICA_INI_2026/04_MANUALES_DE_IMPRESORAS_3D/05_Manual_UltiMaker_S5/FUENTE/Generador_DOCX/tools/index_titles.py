import sys, os, re, html, urllib.request, json, time
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
UA = "s5-manual-research/1.0 (python-urllib)"
BASE = "https://support.ultimaker.com"
idsfile, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
ids = [l.strip() for l in open(idsfile, encoding="utf-8") if l.strip()]

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style"): self.skip+=1
        if tag in ("p","br","tr","li","h1","h2","h3","h4","div","table"): self.parts.append("\n")
        if tag=="td": self.parts.append(" | ")
    def handle_endtag(self, tag):
        if tag in ("script","style"): self.skip-=1
    def handle_data(self, d):
        if not self.skip: self.parts.append(d)

def one(aid):
    fn = os.path.join(outdir, aid + ".txt")
    if os.path.exists(fn):
        return aid, open(fn, encoding="utf-8").readline().strip()[7:]
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"{BASE}/articles/Knowledge/{aid}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                t = r.read().decode("utf-8", "replace")
            break
        except Exception as e:
            err = e; time.sleep(2)
    else:
        return aid, f"ERR {err}"
    m = re.search(r'document.title = "Knowledge: ([^"]*)"', t)
    title = html.unescape(m.group(1)) if m else "?"
    p = P(); p.feed(t)
    text = "".join(p.parts)
    text = re.sub(r"[ \t]+", " ", text); text = re.sub(r"\n\s*\n+", "\n\n", text)
    i = text.find("Answer")
    body = text[i:] if i >= 0 else text
    open(fn, "w", encoding="utf-8").write(f"TITLE: {title}\nID: {aid}\n\n{body}")
    time.sleep(0.3)
    return aid, title

with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, ids))
with open(os.path.join(outdir, "_titles.tsv"), "w", encoding="utf-8") as f:
    for aid, title in res:
        f.write(f"{aid}\t{title}\n")
print(len(res), "done;", sum(1 for _, t in res if t.startswith("ERR")), "errors")
