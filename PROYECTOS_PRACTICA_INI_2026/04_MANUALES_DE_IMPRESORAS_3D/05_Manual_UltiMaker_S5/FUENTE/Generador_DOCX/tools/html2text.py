import sys, re, html
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0; self.links=[]
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script","style","noscript","svg"): self.skip+=1
        if tag in ("p","br","tr","li","h1","h2","h3","h4","h5","div","table","dt","dd","section"): self.parts.append("\n")
        if tag in ("td","th"): self.parts.append(" | ")
        if tag=="a" and a.get("href"): self.links.append(a["href"])
    def handle_endtag(self, tag):
        if tag in ("script","style","noscript","svg"): self.skip-=1
    def handle_data(self, d):
        if not self.skip: self.parts.append(d)
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8", errors="replace").read()
p = P(); p.feed(t)
text = "".join(p.parts)
text = re.sub(r"[ \t\xa0]+", " ", text); text = re.sub(r"\n\s*\n+", "\n", text)
open(dst, "w", encoding="utf-8").write(text + "\n\n=== LINKS ===\n" + "\n".join(sorted(set(p.links))))
print(len(text))
