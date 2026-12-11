import sys, os, re, html, urllib.request, json, time
from html.parser import HTMLParser
UA = "s5-manual-research/1.0 (python-urllib)"
BASE = "https://support.ultimaker.com"
out = sys.argv[1]
ids = sys.argv[2:]
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.geturl()

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.imgs=[]; self.skip=0; self.links=[]
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script","style"): self.skip+=1
        if tag=="img" and "rtaImage" in (a.get("src") or ""):
            self.imgs.append(html.unescape(a["src"])); self.parts.append(f"\n[IMG{len(self.imgs)}]\n")
        if tag=="img" and a.get("src","").startswith("http"):
            self.imgs.append(a["src"]); self.parts.append(f"\n[IMG{len(self.imgs)}]\n")
        if tag in ("p","br","tr","li","h1","h2","h3","h4","div","table"): self.parts.append("\n")
        if tag=="li": self.parts.append("- ")
        if tag in ("h1","h2","h3","h4"): self.parts.append("## ")
        if tag=="td": self.parts.append(" | ")
        if tag=="a" and a.get("href"): self.links.append(a["href"])
        if tag=="iframe" and a.get("src"): self.parts.append(f"\n[IFRAME {a['src']}]\n")
    def handle_endtag(self, tag):
        if tag in ("script","style"): self.skip-=1
    def handle_data(self, d):
        if not self.skip: self.parts.append(d)

for aid in ids:
    d = os.path.join(out, aid); os.makedirs(d, exist_ok=True)
    try:
        raw, final = get(f"{BASE}/articles/Knowledge/{aid}")
    except Exception as e:
        print(aid, "ERR", e); continue
    t = raw.decode("utf-8","replace")
    m = re.search(r'document.title = "Knowledge: ([^"]*)"', t)
    title = m.group(1) if m else "?"
    # body: try to cut main article area
    p = P(); p.feed(t)
    text = "".join(p.parts)
    text = re.sub(r"[ \t]+"," ",text); text = re.sub(r"\n\s*\n+","\n\n",text)
    open(os.path.join(d,"text.txt"),"w",encoding="utf-8").write(f"TITLE: {title}\nURL: {final}\n\n{text}")
    json.dump({"title":title,"imgs":p.imgs,"links":p.links}, open(os.path.join(d,"meta.json"),"w"), indent=1)
    n=0
    for i,src in enumerate(p.imgs,1):
        url = src if src.startswith("http") else BASE+src
        try:
            b,_ = get(url)
            ext = "png" if b[:4]==b"\x89PNG" else ("jpg" if b[:2]==b"\xff\xd8" else ("gif" if b[:3]==b"GIF" else "bin"))
            open(os.path.join(d,f"img{i:02d}.{ext}"),"wb").write(b); n+=1
        except Exception as e:
            print(" img err", url, e)
    print(aid, "|", title, "| imgs", n, "| chars", len(text))
